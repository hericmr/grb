"""Aplica ao cenário alturas de prédios, árvores e tipos de comércio de bases abertas.

Uso: python3 dados_reais.py CACHE [--baixar]
Regrava as alturas em dados/cidade.txt, dados/ruas-sv.txt e dados/edificacoes.bin,
as árvores em dados/cidade.txt, acrescenta os prédios que faltam e gera dados/comercio.txt. Fontes e licenças em
dados/osm/LEIA-ME.txt. Requer numpy, scipy, shapely, rasterio, pyarrow e Pillow.
"""
import argparse
import gzip
import json
import math
import struct
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import shapely as geo
from PIL import Image, ImageDraw
from scipy import ndimage as nd

from completar_predios import completar, registro
from mapa import (DADOS, MIN_X, MIN_Y, MAX_X, MAX_Y, ESCALA_X, ESCALA_Y,
                  ORIGEM_LON, ORIGEM_LAT, coordenada, altura_predio)

LIMITES = (-46.47, -24.05, -46.20, -23.88)  # oeste, sul, leste, norte
ALTURAS = 'https://storage.googleapis.com/open-buildings-temporal-data/v1/'
COPAS = 'https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/'
QUADROS = ('2103111231', '2103111320')
OVERTURE = 'overturemaps-us-west-2/release/{}/theme={}/type={}/'
# Prédios ajustados à mão por fotos. A posição é a do primeiro vértice.
AJUSTADOS = [(477.59, 4198.02), (513.85, 4206.49), (791.35, 4284.74), (861.39, 4308.45),
             (879.67, 4312.32), (906.11, 4310.38), (736.2, 4100.93), (734.57, 3988.8)]
RUA, CHAO, CALCADA, PARQUE = 0x646266, 0xcdbda7, 0xdedacf, 0x85984e


def baixar(cache, versao):
    import pyarrow.dataset as ds
    import pyarrow.fs as fs
    import pyarrow.parquet as pq
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.transform import from_origin
    from rasterio.warp import transform_bounds
    from rasterio.windows import Window, from_bounds
    cache.mkdir(parents=True, exist_ok=True)

    manifesto = json.load(urllib.request.urlopen(ALTURAS+'manifests/95_EPSG_32723_2023_06_30.json'))
    fontes = [(uri, s['affineTransform'], s['dimensions']) for t in manifesto['tilesets']
              for s in t['sources'] if 'affineTransform' in s for uri in s['uris']]
    o, s, l, n = [round(v) for v in transform_bounds('EPSG:4326', 'EPSG:32723', *LIMITES)]
    saida = np.zeros((2, n-s, l-o), 'u1')

    def ler(fonte):
        uri, a, dim = fonte
        x0, y1 = int(a['translateX']), int(a['translateY'])
        x1, y0 = x0+dim['width']//2, y1-dim['height']//2
        e, d, b, c = max(o, x0), min(l, x1), max(s, y0), min(n, y1)
        if e >= d or b >= c:
            return None
        with rasterio.open('/vsicurl/'+ALTURAS+'geotiffs/9'+uri) as f:
            dados = f.read([2, 3], window=from_bounds(e, b, d, c, f.transform),
                           out_shape=(2, c-b, d-e), resampling=Resampling.nearest)
        return np.s_[n-c:n-b, e-o:d-o], np.nan_to_num(dados)

    with ThreadPoolExecutor(8) as fila:
        for parte in filter(None, fila.map(ler, fontes)):
            onde, (altura, presenca) = parte
            for k, v in enumerate((altura*2, presenca*200)):
                saida[k][onde] = np.maximum(saida[k][onde], np.clip(v, 0, 255).astype('u1'))
    with rasterio.open(cache/'altura.tif', 'w', driver='GTiff', width=l-o, height=n-s, count=2, dtype='uint8',
                       crs='EPSG:32723', transform=from_origin(o, n, 1, 1), compress='deflate', tiled=True) as f:
        f.write(saida)

    for quadro in QUADROS:
        with rasterio.open(f'/vsicurl/{COPAS}{quadro}.tif') as f:
            janela = from_bounds(*transform_bounds('EPSG:4326', f.crs, *LIMITES), f.transform)
            janela = janela.intersection(Window(0, 0, f.width, f.height)).round_offsets().round_lengths()
            dados, perfil = f.read(1, window=janela), f.profile
            perfil.update(width=dados.shape[1], height=dados.shape[0], transform=f.window_transform(janela),
                          compress='deflate', driver='GTiff')
        with rasterio.open(cache/f'copas-{quadro}.tif', 'w', **perfil) as f:
            f.write(dados, 1)

    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2')
    base = ds.dataset(OVERTURE.format(versao, 'places', 'place'), filesystem=s3, format='parquet')
    x, y = ds.field('bbox', 'xmin'), ds.field('bbox', 'ymin')
    # Sem nomes, endereços nem contatos: o jogo só precisa do ponto e do tipo.
    pq.write_table(base.to_table(columns=['taxonomy', 'basic_category', 'confidence', 'bbox', 'operating_status'],
                                 filter=(x > LIMITES[0]) & (x < LIMITES[2]) & (y > LIMITES[1]) & (y < LIMITES[3])),
                   cache/'places.parquet')
    base = ds.dataset(OVERTURE.format(versao, 'buildings', 'building'), filesystem=s3, format='parquet')
    # Aqui vale o mapa inteiro do jogo.
    pq.write_table(base.to_table(columns=['geometry', 'height', 'num_floors', 'sources', 'is_underground'],
                                 filter=(x > -46.543) & (x < -46.289) & (y > -24.051) & (y < -23.898)),
                   cache/'edificios.parquet')


def ler_texto(nome):
    """Linhas do arquivo e, para as casas, índice da linha, altura e contorno."""
    linhas = (DADOS/nome).read_text(encoding='utf-8').splitlines()
    casas = []
    for i, linha in enumerate(linhas):
        if linha.startswith('house '):
            p = linha.split()
            casas.append((i, float(p[1]), np.array(p[3:3+2*int(p[2])], float).reshape(-1, 2)))
    return linhas, casas


def ler_regionais():
    dados = bytearray((DADOS/'edificacoes.bin').read_bytes())
    casas, pos = [], 8
    for _ in range(struct.unpack_from('<I', dados, 4)[0]):
        i, j, h, n = struct.unpack_from('<hhBB', dados, pos)
        p = np.frombuffer(bytes(dados[pos+6:pos+6+4*n]), '<i2').reshape(-1, 2)*.125+[i*64, j*64]
        casas.append((pos+4, h*.5, p))
        pos += 6+4*n
    return dados, casas


def geografica(p):
    return ORIGEM_LON+p[:, 0]/ESCALA_X, ORIGEM_LAT-p[:, 1]/ESCALA_Y


def medir(cache, contornos, deslocamento):
    """Mediana da altura e fração coberta por prédio na base do Google, para cada contorno."""
    import rasterio
    from rasterio.warp import transform
    with rasterio.open(cache/'altura.tif') as f:
        alturas, presenca = f.read()
        matriz = f.transform
    x, y = transform('EPSG:4326', 'EPSG:32723', *geografica(np.concatenate(contornos)))
    pontos = np.c_[np.array(x)-matriz.c+deslocamento, matriz.f-np.array(y)-deslocamento]
    saida, pos = np.zeros((len(contornos), 2)), 0
    for k, c in enumerate(contornos):
        p = pontos[pos:pos+len(c)]
        pos += len(c)
        (a, b), (d, e) = p.min(0).astype(int), p.max(0).astype(int)+1
        if a < 0 or b < 0 or d > alturas.shape[1] or e > alturas.shape[0]:
            continue
        gx, gy = np.meshgrid(np.arange(a, d)+.5, np.arange(b, e)+.5)
        dentro = geo.contains_xy(geo.Polygon(p), gx, gy)
        validos = alturas[b:e, a:d][dentro & (presenca[b:e, a:d] > 70)]
        if len(validos) >= 4:
            saida[k] = np.median(validos)*.5, len(validos)/dentro.sum()
    return saida


def calibrar(estimadas, reais):
    """Tabela estimado -> real por faixas, sempre crescente. O satélite exagera os prédios médios."""
    faixas = np.quantile(estimadas, np.linspace(0, 1, 13))
    x, y = [0.], [0.]
    for a, b in zip(faixas, faixas[1:]):
        m = (estimadas >= a) & (estimadas <= b)
        if m.sum() > 5 and np.median(estimadas[m]) > x[-1]:
            x.append(np.median(estimadas[m]))
            y.append(max(y[-1], np.median(reais[m])))
    return np.array(x+[100.]), np.array(y+[max(100., y[-1])])


def alturas(cache, textos, regionais):
    elementos = json.loads(gzip.decompress((DADOS/'osm/camadas.json.gz').read_bytes()))['elements']
    osm = [(altura_predio(t), np.array([coordenada(p) for p in g[:-1]])) for t, g in
           ((e.get('tags', {}), e.get('geometry', [])) for e in elementos)
           if t.get('building', 'no') != 'no' and ('height' in t or 'building:levels' in t) and len(g) > 3]
    reais = np.array([h for h, _ in osm])
    m = medir(cache, [p for _, p in osm], 0)
    bom = (m[:, 1] > .3) & (m[:, 0] >= 2)
    # Metade calibra e a outra metade confere. Depois a tabela usa tudo.
    par = np.arange(len(osm)) % 2 == 0
    teste = np.interp(m[:, 0], *calibrar(m[bom & par, 0], reais[bom & par]))
    conf = bom & ~par
    print(f'OSM com altura: {len(osm)}. Erro médio no teste: {np.abs(teste-reais)[conf].mean():.1f} m, '
          f'correlação {np.corrcoef(teste[conf], reais[conf])[0, 1]:.2f}')
    tabela = calibrar(m[bom, 0], reais[bom])
    print('Calibração', [(round(a, 1), round(b, 1)) for a, b in zip(*tabela)])

    arvore = geo.STRtree([geo.Polygon(p) for _, p in osm])
    grupos = [(casas, 0) for _, casas in textos.values()]+[(regionais, 3)]
    resultado = []
    for casas, desloca in grupos:
        poligonos = geo.make_valid(np.array([geo.Polygon(p) for *_, p in casas]))
        medido = np.zeros(len(casas), bool)
        medido[arvore.query(geo.centroid(poligonos), predicate='within')[0]] = True
        for a in AJUSTADOS:
            medido |= [math.dist(p[0], a) < .2 for *_, p in casas]
        m = medir(cache, [p for *_, p in casas], desloca)
        area = geo.area(poligonos)
        nova = np.interp(m[:, 0], *tabela)
        # Os contornos pequenos ao lado de torres recebem parte da altura delas.
        nova = np.minimum(nova, np.where(area < 60, 10, np.where(area < 110, 16, 100)))
        nova = np.round(np.clip(nova, 3, 100)*2)/2
        troca = ~medido & (m[:, 1] > .3) & (m[:, 0] >= 2)
        antes = np.array([h for _, h, _ in casas])
        resultado.append(np.where(troca, nova, antes))
        print(f'{len(casas)} prédios: {troca.sum()} pelo satélite, {medido.sum()} já medidos, '
              f'{(~troca & ~medido).sum()} sem dado. Acima de 20 m: {(antes > 20).sum()} -> {(resultado[-1] > 20).sum()}')
    return resultado, tabela


def cores_do_terreno():
    """Imagem de 1 m com o índice da cor de cada camada de terreno.bin."""
    dados, cores, pos = (DADOS/'terreno.bin').read_bytes(), [], 4
    imagem = Image.new('L', (MAX_X-MIN_X, MAX_Y-MIN_Y), 255)
    pincel = ImageDraw.Draw(imagem)
    while pos < len(dados):
        i, j, cor, n = struct.unpack_from('<hhII', dados, pos)
        if cor not in cores:
            cores.append(cor)
        t = np.frombuffer(dados, '<u2', 6*n, pos+12).reshape(-1, 3, 2)/128+[i*256-MIN_X, j*256-MIN_Y]
        for tri in t.reshape(-1, 6).tolist():
            pincel.polygon(tri, fill=cores.index(cor))
        pos += 12+12*n
    return np.array(imagem), cores


def copas(cache):
    """Topos das copas com 3 m ou mais, em coordenadas do jogo."""
    import rasterio
    partes = []
    for quadro in QUADROS:
        with rasterio.open(cache/f'copas-{quadro}.tif') as f:
            partes.append(f.read(1))
            if quadro == QUADROS[0]:
                matriz = f.transform
    mapa = np.hstack(partes)
    achados = []
    for topo in range(0, mapa.shape[0], 2000):  # Em faixas, para caber na memória.
        a = max(0, topo-8)
        faixa = mapa[a:topo+2008]
        suave = nd.gaussian_filter(faixa.astype('f4'), 1.1)
        lin, col = np.nonzero((suave == nd.maximum_filter(suave, 5)) & (suave >= 2.6) & (faixa >= 3))
        h = nd.maximum_filter(faixa, 3)[lin, col]
        m = (lin+a >= topo) & (lin+a < topo+2000)
        achados.append(np.c_[lin[m]+a, col[m], h[m]])
    lin, col, h = np.concatenate(achados).T.astype(float)
    lon = (matriz.c+(col+.5)*matriz.a)/20037508.342789*180
    lat = np.degrees(2*np.arctan(np.exp((matriz.f+(lin+.5)*matriz.e)/6378137))-np.pi/2)
    return np.c_[(lon-ORIGEM_LON)*ESCALA_X, (ORIGEM_LAT-lat)*ESCALA_Y, h]


def linhas_de(textos, tipo):
    saida = []
    for linhas, _ in textos.values():
        for linha in linhas:
            if linha.startswith(tipo+' '):
                p = linha.split(maxsplit=3+2*int(linha.split(maxsplit=3)[2]))
                n = int(p[2])
                nome = p[3+2*n] if len(p) > 3+2*n else ''
                saida.append((float(p[1]), np.array(p[3:3+2*n], float).reshape(-1, 2), nome))
    return saida


def arvores(cache, textos, contornos):
    chao, cores = cores_do_terreno()
    pincel = Image.new('1', chao.shape[::-1])
    desenho = ImageDraw.Draw(pincel)
    for p in contornos:
        desenho.polygon([tuple(q) for q in (p-[MIN_X, MIN_Y]).tolist()], fill=1)
    casa = np.array(pincel)
    via = chao == cores.index(RUA)
    plantavel = np.isin(np.arange(256), [cores.index(c) for c in (CHAO, CALCADA, PARQUE)])
    viz = np.ones((3, 3), bool)
    livre = plantavel[chao] & ~nd.binary_dilation(casa, viz) & ~nd.binary_dilation(via, viz)
    perto = nd.distance_transform_edt(~(via | casa)[::4, ::4])*4
    del chao

    def filtrar(m):
        nonlocal t
        t = t[m]

    t = copas(cache)
    filtrar((t[:, 0] > MIN_X+2) & (t[:, 0] < MAX_X-2) & (t[:, 1] > MIN_Y+2) & (t[:, 1] < MAX_Y-2))
    # Acima de 5 m a mata dos morros já é uma malha contínua (morros.h).
    relevo = (DADOS/'relevo.bin').read_bytes()
    _, x0, y0, passo, nx, ny = struct.unpack_from('<6i', relevo)
    cotas = np.frombuffer(relevo, '<u2', offset=24).reshape(ny, nx)*.1
    filtrar(nd.map_coordinates(cotas, [(t[:, 1]-y0)/passo, (t[:, 0]-x0)/passo], order=1) < 4.5)
    # Longe de ruas e casas fica o mangue, que o jogo não detalha.
    filtrar(perto[((t[:, 1]-MIN_Y)//4).astype(int), ((t[:, 0]-MIN_X)//4).astype(int)] < 26)
    # A copa cobre a rua, mas o tronco vai para o ponto livre mais próximo.
    alcance = np.minimum(6, 1.5+t[:, 2]*.4)
    origem, feito = t.copy(), np.zeros(len(t), bool)
    for d2, i, j in sorted((i*i+j*j, i, j) for i in range(-6, 7) for j in range(-6, 7) if i*i+j*j <= 36):
        px, py = (origem[:, 0]-MIN_X).astype(int)+i, (origem[:, 1]-MIN_Y).astype(int)+j
        m = ~feito & (d2 <= alcance**2) & (px >= 0) & (py >= 0) & (px < livre.shape[1]) & (py < livre.shape[0])
        m[m] = livre[py[m], px[m]]
        feito |= m
        if d2:
            t[m, 0], t[m, 1] = px[m]+MIN_X+.5, py[m]+MIN_Y+.5
    filtrar(feito)

    # Os jardins da orla continuam como estavam: as copas finas das palmeiras escapam do satélite.
    praia = geo.MultiLineString([p for _, p, _ in linhas_de(textos, 'route')])
    atuais = [(h, p[0], nome) for h, p, nome in linhas_de(textos, 'tree')]
    fica = geo.distance(geo.points([p for _, p, _ in atuais]), praia) < 95
    mantidas = [a for a, f in zip(atuais, fica) if f]
    filtrar(geo.distance(geo.points(t[:, :2]), praia) >= 95)
    # As imperiais do canteiro da Ana Costa são plantadas por ana_costa.h.
    pistas = [geo.LineString(p) for _, p, nome in linhas_de(textos, 'road') if nome == 'Avenida Anna Costa']
    canteiro = geo.union_all(pistas).buffer(9).buffer(-8.5)
    filtrar(~geo.contains_xy(canteiro, t[:, 0], t[:, 1]))

    # As mais altas primeiro, com espaço proporcional à copa.
    grade, escolhidas = {}, []
    for x, y, h in t[np.argsort(-t[:, 2], kind='stable')].tolist():
        r = max(4., min(9., h*.6))
        i, j = int(x//9), int(y//9)
        if all(math.hypot(x-u, y-v) >= (r+s)/2 for a in (i-1, i, i+1) for b in (j-1, j, j+1)
               for u, v, s in grade.get((a, b), ())):
            grade.setdefault((i, j), []).append((x, y, r))
            escolhidas.append((x, y, h))
    print(f'Árvores: {len(atuais)} -> {len(mantidas)} da orla e {len(escolhidas)} do satélite')
    # Os modelos têm de 7 a 9 m quando a altura no arquivo é 10.
    return ([f'tree {h:g} 1 {p[0]:g} {p[1]:g} {nome}' for h, p, nome in mantidas] +
            [f'tree {min(18, max(4.5, h*1.15)):.1f} 1 {x:.1f} {y:.1f} real' for x, y, h in escolhidas])


# Tipos de dados/placas.txt, na mesma ordem.
PLACAS = ('padaria', 'farmacia', 'mercado', 'lanches', 'pet', 'chaveiro', 'acai', 'bazar', 'surf', 'otica',
          'pastel', 'salao', 'imoveis', 'cafe', 'modas', 'bar', 'refeicoes', 'pizzaria', 'oficina', 'dentista',
          'hotel', 'academia', 'escola', 'igreja', 'banco', 'clinica', 'sorvetes', 'flores', 'papelaria',
          'celular', 'moveis', 'advocacia')
TIPOS = {  # Primeiro a categoria detalhada. Depois a básica.
    'bakery': 'padaria', 'pharmacy': 'farmacia', 'drugstore': 'farmacia', 'ice_cream_shop': 'sorvetes',
    'smoothie_juice_bar': 'acai', 'pizza_restaurant': 'pizzaria', 'burger_restaurant': 'lanches',
    'sandwich_shop': 'lanches', 'diner': 'lanches', 'surf_store': 'surf', 'eyewear_store': 'otica',
    'key_and_locksmith': 'chaveiro', 'mobile_phone_store': 'celular', 'mobile_phone_repair': 'celular',
    'computer_store': 'celular', 'office_supply_store': 'papelaria', 'bookstore': 'papelaria',
    'furniture_store': 'moveis', 'mattress_store': 'moveis', 'food_truck_stand': 'pastel',
    'restaurant': 'refeicoes', 'casual_eatery': 'cafe', 'coffee_shop': 'cafe', 'cafe': 'cafe',
    'fast_food_restaurant': 'lanches', 'bar': 'bar', 'lounge': 'bar', 'brewery': 'bar',
    'food_and_beverage_store': 'mercado', 'convenience_store': 'mercado', 'warehouse_club_store': 'mercado',
    'pharmacy_and_drug_store': 'farmacia', 'personal_or_beauty_service': 'salao',
    'personal_care_and_beauty_store': 'salao', 'fashion_and_apparel_store': 'modas', 'second_hand_store': 'modas',
    'sporting_goods_store': 'modas', 'real_estate_service': 'imoveis', 'animal_or_pet_service': 'pet',
    'animal_and_pet_store': 'pet', 'electronics_store': 'celular', 'vision_or_eye_care_clinic': 'otica',
    'automotive_service': 'oficina', 'vehicle_service': 'oficina', 'vehicle_parts_store': 'oficina',
    'dental_clinic': 'dentista', 'hotel': 'hotel', 'inn': 'hotel', 'bed_and_breakfast': 'hotel',
    'gym': 'academia', 'fitness_studio': 'academia', 'specialty_school': 'escola', 'preschool': 'escola',
    'elementary_school': 'escola', 'high_school': 'escola', 'christian_place_of_worship': 'igreja',
    'bank_or_credit_union': 'banco', 'primary_care_or_general_clinic': 'clinica',
    'outpatient_care_facility': 'clinica', 'diagnostics_imaging_or_lab_service': 'clinica',
    'specialized_health_care': 'clinica', 'physical_medicine_and_rehabilitation': 'clinica',
    'flowers_and_gifts_store': 'flores', 'printing_service': 'papelaria', 'attorney_or_law_firm': 'advocacia',
    'legal_service': 'advocacia', 'hardware_home_and_garden_store': 'bazar', 'department_store': 'bazar',
    'arts_crafts_and_hobby_store': 'bazar', 'toys_and_games_store': 'bazar', 'specialty_store': 'bazar',
}
LARGURA_LOJA = 3.4


def comercio(cache, textos, contornos, alturas_novas):
    """Uma linha por loja: x e y no meio da vitrine, sobre a parede voltada para a rua, e o tipo."""
    import pyarrow.parquet as pq
    locais = {}
    for r in pq.read_table(cache/'places.parquet').to_pylist():
        tipo = TIPOS.get((r['taxonomy'] or {}).get('primary')) or TIPOS.get(r['basic_category'])
        if tipo and r['confidence'] >= .7 and r['operating_status'] in (None, 'open'):
            ponto = coordenada({'lon': r['bbox']['xmin'], 'lat': r['bbox']['ymin']})
            locais.setdefault((round(ponto[0]), round(ponto[1]), tipo), (ponto, tipo))
    locais = list(locais.values())
    casas = geo.make_valid(np.array([geo.Polygon(p) for p in contornos]))
    indice = geo.STRtree(casas)
    pontos = geo.points([p for p, _ in locais])
    de, para = indice.query_nearest(pontos, max_distance=12, all_matches=False)
    porcasa = {}
    for i, k in zip(de.tolist(), para.tolist()):
        tipo = locais[i][1]
        if alturas_novas[k] >= 3.5 and tipo not in porcasa.setdefault(k, []):
            porcasa[k].append(tipo)
    ruas = geo.STRtree([geo.LineString(p) for _, p, _ in linhas_de(textos, 'road')])
    saida, total = [], Counter()
    for k, tipos in sorted(porcasa.items()):
        p = contornos[k]
        centro, lados = p.mean(0), []
        for a, b in zip(np.roll(p, 1, 0), p):
            comprimento = math.dist(a, b)
            if comprimento < LARGURA_LOJA+.2:
                continue
            n = np.array([-(b-a)[1], (b-a)[0]])/comprimento
            n = n if n @ (a-centro) >= 0 else -n
            frente = geo.Point((a+b)/2+n*1.3)
            if len(indice.query(frente, predicate='within')):
                continue  # Parede encostada no vizinho.
            rua = ruas.geometries[ruas.nearest(frente)]
            lados.append((geo.distance(frente, rua), comprimento, a, b))
        lados.sort(key=lambda q: q[0])
        for distancia, comprimento, a, b in lados[:2]:
            if not tipos or distancia > 30 or distancia > lados[0][0]+8:
                break
            vagas = min(len(tipos), int(comprimento/LARGURA_LOJA), 6)
            for i in range(vagas):
                x, y = a+(b-a)*((i+.5)/vagas)
                saida.append(f'{x:.2f} {y:.2f} {PLACAS.index(tipos[i])}')
                total[tipos[i]] += 1
            tipos = tipos[vagas:]
    print(f'Comércio: {len(locais)} locais, {len(saida)} lojas em {len(porcasa)} prédios. {total.most_common(8)}')
    return saida


def gerar(cache):
    textos = {nome: ler_texto(nome) for nome in ('cidade.txt', 'ruas-sv.txt')}
    dados, regionais = ler_regionais()
    grupos, tabela = alturas(cache, textos, regionais)
    locais = [p for _, casas in textos.values() for *_, p in casas]
    contornos = locais+[p for *_, p in regionais]
    novos = completar(cache, locais, contornos[len(locais):], medir, tabela)
    contornos += [p for _, p in novos]
    novas = arvores(cache, textos, contornos)
    lojas = comercio(cache, textos, contornos, np.concatenate([*grupos, [h for h, _ in novos]]))
    for (nome, (linhas, casas)), hs in zip(textos.items(), grupos):
        for (i, _, _), h in zip(casas, hs):
            tipo, _, resto = linhas[i].split(maxsplit=2)
            linhas[i] = f'{tipo} {h:g} {resto}'
        if nome == 'cidade.txt':
            linhas = [linha for linha in linhas if not linha.startswith('tree ')]+novas
        (DADOS/nome).write_text('\n'.join(linhas)+'\n', encoding='utf-8')
    for (pos, _, _), h in zip(regionais, grupos[-1]):
        dados[pos] = round(h*2)
    struct.pack_into('<I', dados, 4, len(regionais)+len(novos))
    (DADOS/'edificacoes.bin').write_bytes(dados+b''.join(registro(h, p) for h, p in novos))
    (DADOS/'comercio.txt').write_text('\n'.join(lojas)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('cache', type=Path, help='pasta para os arquivos baixados, cerca de 180 MB')
    parser.add_argument('--baixar', action='store_true', help='baixar as bases')
    parser.add_argument('--overture', default='2026-12-16.0', help='versão da Overture Maps')
    args = parser.parse_args()
    if args.baixar:
        baixar(args.cache, args.overture)
    gerar(args.cache)
