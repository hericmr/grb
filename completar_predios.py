"""Acrescenta a dados/edificacoes.bin os prédios que faltam, com os contornos da Overture Maps.

É chamado por dados_reais.py. Em vez de descartar um prédio que não é convexo ou que
encosta em rua ou vizinho, recorta o que cabe e divide o restante em peças convexas.
"""
import math
import re
import struct
from multiprocessing import Pool

import numpy as np
import shapely as geo
from PIL import Image, ImageDraw

from edificacoes import LIMITES, obstaculos
from mapa import DADOS, ESCALA_X, ESCALA_Y, ORIGEM_LAT, ORIGEM_LON

LADO_MAXIMO = 90  # A colisão procura prédios em setores de 64 m, até dois de distância.
_dados = {}


def contornos_overture(cache):
    """Polígonos em metros do jogo, altura conhecida (ou 0) e prioridade."""
    import pyarrow.parquet as pq
    tabela = pq.read_table(cache/'edificios.parquet').to_pydict()
    formas = geo.transform(geo.from_wkb(tabela['geometry']),
                           lambda p: (p-[ORIGEM_LON, ORIGEM_LAT])*[ESCALA_X, -ESCALA_Y])
    formas, dono = geo.get_parts(formas, return_index=True)
    altura, ordem = [], []
    for h, andares, fontes, sob in zip(tabela['height'], tabela['num_floors'], tabela['sources'],
                                       tabela['is_underground']):
        osm = fontes[0]['dataset'] == 'OpenStreetMap'
        altura.append((h or (andares or 0)*3) if osm else 0)
        ordem.append(-1 if sob else 2 if osm else fontes[0]['confidence'] or .6)
    altura, ordem = np.array(altura, float)[dono], np.array(ordem)[dono]
    formas = geo.make_valid(geo.polygons(geo.get_exterior_ring(formas)))
    bom = ((ordem >= 0) & (geo.get_type_id(formas) == 3) & geo.contains(LIMITES, formas)
           & (geo.area(formas) >= 20))
    return formas[bom], altura[bom], ordem[bom]


def contornos_satelite(cache, casas, regionais, formas):
    """Prédios que o satélite vê e nenhuma base contorna. São blocos simples, no eixo da mancha."""
    import rasterio
    from rasterio.features import shapes
    from rasterio.warp import transform
    from scipy import ndimage as nd
    with rasterio.open(cache/'altura.tif') as f:
        altura, presenca = f.read()
        m = f.transform
    tapado = Image.new('1', altura.shape[::-1])
    pincel = ImageDraw.Draw(tapado)
    # Os contornos do Google ficam cerca de 3 m deslocados em relação à imagem.
    for aneis, desloca in ((casas, 0), (regionais, 3), ([geo.get_coordinates(p) for p in formas], 3)):
        x, y = np.concatenate(aneis).T
        x, y = transform('EPSG:4326', 'EPSG:32723', ORIGEM_LON+x/ESCALA_X, ORIGEM_LAT-y/ESCALA_Y)
        pontos = np.c_[np.array(x)-m.c+desloca, m.f-np.array(y)-desloca]
        for p in np.split(pontos, np.cumsum([len(a) for a in aneis])[:-1]):
            pincel.polygon([tuple(q) for q in p.tolist()], fill=1)
    livre = (presenca > 100) & (altura >= 5) & ~nd.binary_dilation(np.array(tapado))
    bloco = np.ones((6, 6), bool)
    alto = nd.binary_opening(livre & (altura > 28), bloco)
    baixo = nd.binary_opening(livre & ~alto, bloco)
    achados = []
    for mascara in (alto, baixo):
        for g, _ in shapes(mascara.astype('u1'), mask=mascara, connectivity=4):
            p = geo.Polygon(g['coordinates'][0])
            if p.area < 45:
                continue
            caixa = p.minimum_rotated_rectangle
            achados.append(caixa.buffer(-.5, join_style='mitre') if p.area > caixa.area*.72 else p.simplify(1.6))
    achados = [p for p in achados if p.geom_type == 'Polygon' and p.is_valid]

    def jogo(p):
        lon, lat = transform('EPSG:32723', 'EPSG:4326', p[:, 0]+m.c, m.f-p[:, 1])
        return np.c_[(np.array(lon)-ORIGEM_LON)*ESCALA_X, (ORIGEM_LAT-np.array(lat))*ESCALA_Y]
    achados = geo.transform(np.array(achados), jogo)
    return achados[geo.contains(LIMITES, achados)]


def limpar(p, r=1.1):
    """Tira tiras estreitas e devolve as partes que sobram."""
    p = p.buffer(-r, join_style='mitre').buffer(r, join_style='mitre')
    return [q for q in geo.get_parts(p) if q.area >= 18]


def cortar(p, a, d):
    """Divide o polígono pela reta que passa em a com direção d."""
    longe = d*1000
    lado = np.array([-d[1], d[0]])*1000
    meia = geo.Polygon([a-longe, a+longe, a+longe+lado, a-longe+lado])
    return [q for q in geo.get_parts([p.intersection(meia), p.difference(meia)]) if q.geom_type == 'Polygon']


def convexas(p, nivel=0):
    """Peças convexas de até doze lados. O casco pode passar pouco do contorno."""
    p = geo.Polygon(p.exterior).simplify(.4)
    if p.geom_type != 'Polygon' or p.area < 12:
        return []
    casco = p.convex_hull
    x, y, X, Y = p.bounds
    grande = max(X-x, Y-y) > LADO_MAXIMO
    if not grande and (casco.area < p.area*1.05+1 or nivel > 7):
        return [casco] if casco.area < p.area*1.25 else []
    c = geo.get_coordinates(geo.orient_polygons(p))[:-1]
    if grande:
        eixo = np.array([0., 1.]) if X-x > Y-y else np.array([1., 0.])
        opcoes = [(np.array([(x+X)/2, (y+Y)/2]), eixo)]
    else:
        antes, depois = c-np.roll(c, 1, 0), np.roll(c, -1, 0)-c
        giro = antes[:, 0]*depois[:, 1]-antes[:, 1]*depois[:, 0]
        k = int(np.argmin(giro/(np.hypot(*antes.T)*np.hypot(*depois.T)+1e-9)))
        opcoes = [(c[k], v[k]/np.hypot(*v[k])) for v in (antes, depois)]
    melhor = min((cortar(p, a, d) for a, d in opcoes),
                 key=lambda q: sum(geo.convex_hull(r).area for r in q))
    return [r for q in melhor for r in convexas(q, nivel+1)]


def recortar(i):
    """Peças do candidato i depois de descontar ruas, água, vizinhos e candidatos melhores."""
    formas, indice, vizinhos, posto = (_dados[k] for k in ('formas', 'indice', 'vizinhos', 'posto'))
    p = formas[i]
    outros = [j for j in vizinhos.query(p, predicate='intersects') if posto[j] < posto[i]]
    fixos = indice.geometries[indice.query(p, predicate='intersects')]
    if len(fixos):
        p = p.difference(geo.union_all(fixos))
    if outros:
        p = p.difference(geo.union_all(geo.buffer(formas[outros], .1, join_style='mitre')))
    if p.area < max(18, formas[i].area*.4):
        return i, []  # O jogo já tem este prédio. A sobra é só desencontro de contornos.
    pecas = []
    for parte in limpar(p):
        for q in convexas(parte):
            # O casco pode invadir de leve o vizinho ou a rua.
            if len(fixos) and geo.intersection(q, geo.union_all(fixos)).area > .5+q.area*.02:
                continue
            q = geo.set_precision(q.simplify(.3).buffer(-.1, join_style='mitre'), .125).convex_hull
            while q.geom_type == 'Polygon' and len(q.exterior.coords) > 13:
                q = q.simplify(.6).convex_hull if len(q.simplify(.6).exterior.coords) <= 13 else q.simplify(1.5).convex_hull
            if q.geom_type == 'Polygon' and q.area >= 12 and q.minimum_clearance > .3:
                pecas.append(geo.get_coordinates(q)[:-1])
    return i, pecas


def acessos():
    """Entrada dos monumentos e itens do editor de mapa, que precisam ficar livres."""
    livres = []
    par = r'\{([-\d.]+),([-\d.]+)\}'
    linha = re.compile(r'\{"[^"]*","[^"]*",'+par+r',([-\d.]+)\*PI/180,[-\d.]+,'+par+','+par)
    for m in linha.finditer((DADOS.parent/'marcos_gerados.h').read_text(encoding='utf-8')):
        x, y, giro, *visita = map(float, m.groups())
        e = np.array([math.cos(math.radians(giro)), math.sin(math.radians(giro))])
        base = np.array([e, [-e[1], e[0]]])  # Igual a localDe, em marcos_gerados.h.
        entrada, vaga = np.array([x, y])+np.reshape(visita, (2, 2)) @ base
        livres += [geo.LineString([(x, y), entrada]).buffer(5), geo.Point(vaga).buffer(5)]
    for p in map(str.split, (DADOS/'mapa-ajustes.txt').read_text(encoding='utf-8').splitlines()):
        if p and p[0] in ('viatura', 'policial', 'tenda', 'cone', 'cavalete'):
            livres.append(geo.Point(float(p[1]), float(p[2])).buffer(4))
    return livres


def completar(cache, locais, regionais, medir, tabela):
    """Devolve [(altura, contorno)] das peças novas.

    locais e regionais: contornos atuais; medir: função de dados_reais.py; tabela: calibração das alturas.
    """
    formas, conhecida, ordem = contornos_overture(cache)
    extras = contornos_satelite(cache, locais, regionais, formas)
    do_satelite = np.arange(len(formas)+len(extras)) >= len(formas)
    formas = np.concatenate([formas, extras])
    conhecida, ordem = (np.concatenate([v, np.zeros(len(extras))]) for v in (conhecida, ordem))
    fixos = obstaculos()
    atuais = geo.buffer(geo.make_valid(np.array([geo.Polygon(p) for p in locais+regionais])), .12, join_style='mitre')
    posto = np.empty(len(formas), int)
    posto[np.lexsort((-geo.area(formas), -ordem))] = np.arange(len(formas))
    _dados.update(formas=formas, posto=posto, vizinhos=geo.STRtree(formas),
                  indice=geo.STRtree(np.concatenate([fixos.geometries, atuais, acessos()])))
    with Pool() as fila:
        achados = [(i, q) for i, q in fila.imap_unordered(recortar, range(len(formas)), 500) if q]
    achados.sort()
    quais = np.array([i for i, _ in achados])
    aneis = [geo.get_coordinates(formas[i])[:-1] for i in quais]
    # A altura é a do prédio inteiro. Assim as peças de um mesmo prédio ficam iguais.
    area, visto = geo.area(formas[quais]), do_satelite[quais]
    m = np.zeros((len(quais), 2))
    for grupo, desloca in ((~visto, 3), (visto, 0)):
        if grupo.any():
            m[grupo] = medir(cache, [a for a, g in zip(aneis, grupo) if g], desloca)
    satelite = np.minimum(np.interp(m[:, 0], *tabela), np.where(area < 60, 10, np.where(area < 110, 16, 100)))
    visto = (m[:, 1] > .3) & (m[:, 0] >= 2)
    padrao = np.where(area < 140, 3.5, np.where(area < 500, 6.5, 8))
    h = np.where(conhecida[quais] > 0, conhecida[quais], np.where(visto, satelite, padrao))
    h = np.round(np.clip(h, 3, 100)*2)/2
    novas = [(a, p) for a, (_, pecas) in zip(h.tolist(), achados) for p in pecas]
    print(f'Prédios que faltavam: {len(quais)} em {len(novas)} peças, {do_satelite[quais].sum()} só na imagem. {visto.sum()} com altura de satélite, '
          f'{(h > 20).sum()} acima de 20 m')
    return novas


def registro(altura, p):
    """Um prédio no formato EDI1."""
    pts = np.round(p*8).astype(int)
    a, b = (int(v//64) for v in geo.Polygon(p).centroid.coords[0])
    return struct.pack('<hhBB', a, b, round(altura*2), len(pts))+(pts-[a*512, b*512]).astype('<i2').tobytes()
