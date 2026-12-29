"""Gera malhas para o chão do Santos3D. Requer Shapely >= 2.1 e GEOS >= 3.10."""
import argparse
import gzip
import json
from pathlib import Path
import struct
import subprocess

import numpy as np
import shapely as geo

EIXO_ORLA = [
    (-1669,4180),(-1590,4204),(-1510,4198),(-1130,4152),(-878,4118),
    (-765,4095),(-670,4099),(-330,4120),(-63,4134),(20,4151),
    (196,4164),(416,4206),(590,4260),(742,4295),(1141,4430),
    (1212,4446),(1500,4565),(1638,4640),(1760,4686),(1939,4805),
    (2011,4870),(2222,4982),(2511,5218),(2693,5381),(2885,5577),
    (3022,5726),(3144,5864),(3169,5926),(3181,6017),(3221,6179),
    (3273,6393),(3294,6450),(3353,6541),(3411,6591),(3512,6657),
    (3597,6687),(3755,6711),(3831,6705),(3897,6683),(4117,6571),(4635,6248),
]
BORDA_MURETA = [
    (3224.5,6254),(3230.4,6285),(3229.6,6296),(3232.6,6307),
    (3236,6315),(3263,6415),(3263.8,6426),(3261.4,6444),(3265.8,6455),
    (3276,6462),(3287.4,6488),(3302,6511),(3322,6537),(3345,6565),
    (3360.4,6580),(3365.5,6593),(3376,6607.5),(3391.6,6610.5),(3409,6616.5),
    (3428,6631.4),(3470.5,6659.3),(3512,6681.7),(3529,6694.3),(3540.5,6702.2),
    (3554,6707),(3572,6711),(3585,6709),(3599,6711),(3651,6722),(3693,6735),
    (3711,6737),(3739,6733),(3799,6725),(3856,6715),(3894,6702),(3906,6704),
    (3914,6693),(3958,6670),(3997,6652),(4013,6645),(4117,6586),(4130,6588),
    (4145,6574),(4152,6564),(4228,6519),(4354,6443),(4510,6347),(4574,6309),(4611,6285),
]


def faixas_calcada_orla():
    pols = []
    for (ax, ay), (bx, by) in zip(EIXO_ORLA, EIXO_ORLA[1:]):
        dx, dy = bx - ax, by - ay
        l = (dx*dx + dy*dy) ** .5
        nx, ny = -dy / l, dx / l
        larg = 16 if ay >= 6250 else (15 if ax < 0 else 12)
        pols.append(geo.Polygon([
            (ax + nx*5, ay + ny*5), (bx + nx*5, by + ny*5),
            (bx + nx*larg, by + ny*larg), (ax + nx*larg, ay + ny*larg),
        ]))
    for (ax, ay), (bx, by) in zip(BORDA_MURETA, BORDA_MURETA[1:]):
        dx, dy = bx - ax, by - ay
        l = (dx*dx + dy*dy) ** .5
        nx, ny = -dy / l, dx / l
        pols.append(geo.Polygon([
            (ax - nx*10, ay - ny*10), (bx - nx*10, by - ny*10), (bx, by), (ax, ay),
        ]))
    return geo.union_all(pols, grid_size=1/128)

DADOS = Path(__file__).resolve().parent / 'dados'
BBOX = '-24.050000,-46.540000,-23.900000,-46.292267'
MIN_I, MAX_I = -80, 20
MIN_J, MAX_J = -14, 52
CONSULTAS = {
    'camadas': '(way[highway];way[building];way[natural~"^(water|beach|wood|sand|coastline|grassland)$"];'
               'way[landuse~"^(grass|forest|industrial|recreation_ground)$"];'
               'way[leisure~"^(park|garden|pitch)$"];way[waterway];);out geom qt;',
    'praias': 'rel[natural=beach];out geom;',
}


def fonte(nome, baixar):
    arquivo = DADOS / 'osm' / (nome + '.json.gz')
    if baixar:
        consulta = f'[out:json][timeout:90][bbox:{BBOX}];' + CONSULTAS[nome]
        raw = subprocess.check_output([
            'curl', '-fsS', '--compressed', '--max-time', '150', '-G',
            '-A', 'Santos3D/0.6 (offline city map; Santos, SP)',
            'https://overpass-api.de/api/interpreter', '--data-urlencode', 'data=' + consulta])
    else:
        raw = gzip.decompress(arquivo.read_bytes())
    dados = json.loads(raw)
    if dados.get('remark') or not dados['elements']:
        raise ValueError(dados.get('remark', 'Resposta vazia'))
    print(nome, dados['osm3s']['timestamp_osm_base'], len(dados['elements']))
    if baixar:
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_bytes(gzip.compress(raw, mtime=0))
    return dados['elements']


def pontos(obj):
    return [((p['lon']+46.340332)*8960*.545/.048065,
             (-23.931034-p['lat'])*11520*.545/.056473) for p in obj['geometry']]


def mar_vetorial(elementos):
    # No recorte de Santos a costa aberta entra pelo sul e sai a leste.
    # Fechar fora da área jogável evita diagonais artificiais dentro da baía.
    linhas = [pontos(o) for o in elementos if o['tags'].get('natural') == 'coastline']
    costa = geo.get_parts(geo.line_merge(geo.MultiLineString(linhas)))
    abertas = [l for l in costa if not l.is_closed]
    if len(abertas) != 1:
        raise ValueError(f'Costa descontínua em Santos ({len(abertas)} trechos abertos)')
    pts = list(abertas[0].coords)
    sul, leste = MAX_J*256, MAX_I*256
    if pts[0][1] < sul:
        pts.reverse()
    if pts[0][1] < sul or pts[-1][0] < leste:
        raise ValueError('Confira os extremos do litoral antes de fechar o oceano')
    oceano = geo.Polygon(pts + [(pts[-1][0], pts[0][1])])
    ilhas = geo.union_all([geo.Polygon(l) for l in costa if l.is_closed])
    limites = geo.box(MIN_I*256, MIN_J*256, leste, sul)
    mar = oceano.intersection(limites).difference(ilhas)
    if not mar.is_valid or not geo.contains_xy(mar, -1000, 7000) or geo.contains_xy(mar, 757, 4110):
        raise ValueError('Polígono inválido na baía ou no Gonzaga')
    from mapa import ORIGEM_LON, ORIGEM_LAT, ESCALA_X, ESCALA_Y
    from shapely.affinity import affine_transform
    wgs84 = affine_transform(mar, [1/ESCALA_X, 0, 0, -1/ESCALA_Y, ORIGEM_LON, ORIGEM_LAT])
    (DADOS/'osm'/'mar.geojson').write_text(geo.to_geojson(geo.orient_polygons(wgs84)))
    print(f'Mar recortado em {mar.area/1e6:.2f} km²')
    return mar


def camadas(baixar):
    # A ordem das cores define a sobreposição, da base até as ciclovias.
    porto, verde, campo, praia, agua = 0xabaea6, 0x85984e, 0x74904c, 0xe2c69d, 0x418c93
    passeio, caminho, via, ciclo = 0xdedacf, 0xe5dfca, 0x646266, 0xb85f42
    planos = {c: [] for c in (porto, verde, campo, praia, agua, passeio, caminho, via, ciclo)}
    ruas, larguras = [], []
    elementos = fonte('camadas', baixar)
    planos[agua].append(mar_vetorial(elementos))
    # gerar.py grava o mar antigo antes das águas interiores.
    mar_antigo = True
    for linha in (DADOS/'cidade.txt').read_text().splitlines():
        tipo, h, n, *resto = linha.split()
        if tipo not in ('water', 'road'):
            continue
        coords = list(map(float, resto[:2*int(n)]))
        pts = list(zip(coords[::2], coords[1::2]))
        if tipo == 'water':
            if mar_antigo:
                mar_antigo = False
                continue
            planos[agua].append(geo.Polygon(pts).buffer(0))
        else:
            ruas.append(geo.LineString(pts))
            larguras.append(float(h))
    indice = geo.STRtree(ruas)
    for obj in elementos:
        t = obj['tags']
        pts = pontos(obj)
        tipo = t.get('highway')
        natural = t.get('natural')
        if tipo:
            if tipo in ('corridor','construction','proposed') or t.get('indoor') == 'yes':
                continue
            linha = geo.LineString(pts).simplify(.12)
            if tipo in ('footway', 'steps', 'path', 'pedestrian', 'cycleway'):
                plano = ciclo if tipo == 'cycleway' else caminho
                planos[plano].append(linha.buffer(1.13, quad_segs=2))
            else:
                meio = linha.interpolate(.5, normalized=True)
                i = indice.nearest(meio)
                largura = larguras[i] if ruas[i].distance(meio)<1 else {
                    'primary':11.3, 'secondary':9.04, 'service':3.39}.get(tipo,5.65)
                for cor, extra in ((passeio,2), (via,0)):
                    planos[cor].append(linha.buffer(largura/2+extra, quad_segs=2))
        elif pts[0] == pts[-1] and len(pts)>=4:
            if natural in ('beach','sand'):
                cor = praia
            elif natural == 'water':
                cor = agua
            elif t.get('landuse') == 'industrial':
                cor = porto
            elif t.get('leisure') == 'pitch':
                cor = campo
            elif natural in ('wood','grassland') or t.get('landuse') in ('grass','forest','recreation_ground') or t.get('leisure') in ('park','garden'):
                cor = verde
            else:
                continue
            planos[cor].append(geo.Polygon(pts).buffer(0))
    for rel in fonte('praias', baixar):
        lados = [geo.LineString(pontos(m)) for m in rel['members'] if m['type']=='way']
        planos[praia].append(geo.build_area(geo.MultiLineString(lados)))
    return [(cor, geo.STRtree(polys)) for cor, polys in planos.items()]


def gerar(planos):
    porto, verde, campo, praia, agua = 0xabaea6, 0x85984e, 0x74904c, 0xe2c69d, 0x418c93
    passeio, caminho, via, ciclo = 0xdedacf, 0xe5dfca, 0x646266, 0xb85f42
    base = 0xcdbda7
    arvores = dict(planos)
    calcadao_extra = faixas_calcada_orla()
    saida = bytearray(b'OSM1')
    total = 0
    vazio = geo.Polygon()

    def limpar(g):
        if g is None or g.is_empty:
            return vazio
        if g.geom_type in ('Polygon', 'MultiPolygon'):
            return g
        partes = [p for p in geo.get_parts(g) if p.geom_type in ('Polygon', 'MultiPolygon') and p.area > 1e-4]
        return geo.union_all(partes, grid_size=1/128) if partes else vazio

    def sub(a, b):
        if a.is_empty or b.is_empty:
            return a
        return limpar(geo.difference(a, b, grid_size=1/128))

    def unir(a, b):
        if a.is_empty:
            return b
        if b.is_empty:
            return a
        return limpar(geo.union(a, b, grid_size=1/128))

    def gravar(i, j, x, y, cor, area, subdividir=False):
        nonlocal total
        area = limpar(area)
        if area.is_empty:
            return
        if subdividir:
            blocos = [geo.box(x + u*16, y + v*16, x + u*16 + 16, y + v*16 + 16)
                      for u in range(16) for v in range(16)]
            recortes = geo.intersection(blocos, area, grid_size=1/128)
            tris = [geo.constrained_delaunay_triangles(limpar(r)) for r in recortes if not r.is_empty]
            geoms = [t for m in tris if not m.is_empty for t in m.geoms]
            if not geoms:
                return
            n = len(geoms)
            coords = geo.get_coordinates(geoms).reshape(n, 4, 2)[:, :3]
        else:
            triangulos = geo.constrained_delaunay_triangles(area)
            if triangulos.is_empty:
                return
            n = len(triangulos.geoms)
            coords = geo.get_coordinates(triangulos).reshape(n, 4, 2)[:, :3]
        total += n
        local = np.clip(np.rint((coords - [x, y]) * 128), 0, 32768).astype('<u2')
        saida.extend(struct.pack('<hhII', i, j, cor, n))
        saida.extend(local.tobytes())

    quad_inteiro = np.array([[[0, 0], [32768, 0], [32768, 32768]],
                             [[0, 0], [32768, 32768], [0, 32768]]], dtype='<u2').tobytes()

    for i in range(MIN_I, MAX_I):
        for j in range(MIN_J, MAX_J):
            x, y = i * 256, j * 256
            caixa = geo.box(x, y, x + 256, y + 256)
            g = {}
            tem_camada = False
            for cor, arvore in planos:
                ids = arvore.query(caixa, predicate='intersects')
                if not len(ids):
                    g[cor] = vazio
                    continue
                partes = geo.intersection(arvore.geometries[ids], caixa)
                area = limpar(geo.union_all(partes, grid_size=1/128).simplify(.075).intersection(caixa))
                g[cor] = area
                if not area.is_empty:
                    tem_camada = True
            orla = limpar(calcadao_extra.intersection(caixa)) if calcadao_extra.intersects(caixa) else vazio
            if not tem_camada and orla.is_empty:
                total += 2
                saida.extend(struct.pack('<hhII', i, j, base, 2))
                saida.extend(quad_inteiro)
                continue

            # Recorte sem sobreposição: cada cota (rua, areia, mar e calçada) ocupa apenas sua área real.
            via_g = g[via]
            ciclo_g = sub(g[ciclo], via_g)
            coberto = unir(via_g, ciclo_g)
            caminho_g = sub(g[caminho], coberto)
            coberto = unir(coberto, caminho_g)
            passeio_g = sub(g[passeio], coberto)
            coberto = unir(coberto, passeio_g)
            agua_g = sub(g[agua], coberto)
            coberto = unir(coberto, agua_g)
            praia_g = sub(g[praia], coberto)
            coberto = unir(coberto, praia_g)
            campo_g = sub(g[campo], coberto)
            coberto = unir(coberto, campo_g)
            verde_g = sub(g[verde], coberto)
            coberto = unir(coberto, verde_g)
            if not orla.is_empty:
                orla_g = sub(orla, coberto)
                if not orla_g.is_empty:
                    passeio_g = unir(passeio_g, orla_g)
                    coberto = unir(coberto, orla_g)
            porto_g = sub(g[porto], coberto)
            coberto = unir(coberto, porto_g)
            base_g = sub(caixa, coberto)

            for cor, area in (
                (base, base_g), (porto, porto_g), (verde, verde_g), (campo, campo_g),
                (praia, praia_g), (agua, agua_g), (passeio, passeio_g),
                (caminho, caminho_g), (via, via_g), (ciclo, ciclo_g),
            ):
                gravar(i, j, x, y, cor, area, subdividir=(cor == praia))

    print(total, 'triângulos,', len(saida), 'bytes')
    (DADOS / 'terreno.bin').write_bytes(saida)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--baixar',action='store_true',help='atualizar o cache via Overpass')
    gerar(camadas(parser.parse_args().baixar))
    from mapa import desenhar_mapa, gerar_ruas
    desenhar_mapa()
    gerar_ruas()
