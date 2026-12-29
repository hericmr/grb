"""Gera o mapa de navegação e as ruas OSM usadas para acessar São Vicente."""
import gzip
import json
from pathlib import Path
import struct

from PIL import Image, ImageDraw

DADOS = Path(__file__).resolve().parent / 'dados'
MIN_I, MAX_I = -80, 20
MIN_J, MAX_J = -14, 52
MIN_X, MAX_X = MIN_I * 256, MAX_I * 256
MIN_Y, MAX_Y = MIN_J * 256, MAX_J * 256
PIXELS_POR_METRO = 0.25
ORIGEM_LON, ORIGEM_LAT = -46.340332, -23.931034
ESCALA_X = 8960 * .545 / .048065
ESCALA_Y = 11520 * .545 / .056473


def pintar(pincel, dados, cabecalho, cores=None):
    """Pinta os triângulos de terreno.bin ou de grama.bin, que não traz cor."""
    offset, tamanho = 4, struct.calcsize(cabecalho)
    while offset < len(dados):
        i, j, *cor, quantidade = struct.unpack_from(cabecalho, dados, offset)
        cor = cor[0] if cor else 0x85984e
        offset += tamanho
        fim = offset + quantidade * 12
        if cores and cor not in cores:
            offset = fim
            continue
        x0, y0 = (i - MIN_I) * 64, (j - MIN_J) * 64
        rgb = (cor >> 16 & 255, cor >> 8 & 255, cor & 255)
        for x1, y1, x2, y2, x3, y3 in struct.iter_unpack('<6H', dados[offset:fim]):
            pincel.polygon([
                (x0 + x1 // 512, y0 + y1 // 512),
                (x0 + x2 // 512, y0 + y2 // 512),
                (x0 + x3 // 512, y0 + y3 // 512),
            ], fill=rgb)
        offset = fim


def desenhar_mapa():
    largura = round((MAX_X - MIN_X) * PIXELS_POR_METRO)
    altura = round((MAX_Y - MIN_Y) * PIXELS_POR_METRO)
    imagem = Image.new('RGB', (largura, altura), (0xcd, 0xbd, 0xa7))
    pincel = ImageDraw.Draw(imagem)
    dados = (DADOS / 'terreno.bin').read_bytes()
    if dados[:4] != b'OSM1':
        raise ValueError('Assinatura inválida em dados/terreno.bin')

    # O gramado do jardim da orla só existe em grama.bin. Os caminhos voltam por cima dele.
    relva = (DADOS / 'grama.bin').read_bytes()
    pintar(pincel, dados, '<hhII')
    pintar(pincel, relva, '<hhI')
    pintar(pincel, dados, '<hhII', (0xd3ccc0, 0xe5dfca, 0x646266, 0xb85f42))
    imagem.save(DADOS / 'mapa.png', compress_level=2)
    print('Mapa', largura, 'x', altura)


def coordenada(p):
    return ((p['lon'] - ORIGEM_LON) * ESCALA_X,
            (ORIGEM_LAT - p['lat']) * ESCALA_Y)


def recortar_segmento(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    baixo, alto = 0., 1.
    for p, q in ((-dx, a[0] - MIN_X), (dx, -a[0]),
                 (-dy, a[1] - MIN_Y), (dy, MAX_Y - a[1])):
        if p == 0:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            baixo = max(baixo, t)
        else:
            alto = min(alto, t)
        if baixo > alto:
            return None
    return ((a[0] + baixo * dx, a[1] + baixo * dy),
            (a[0] + alto * dx, a[1] + alto * dy))


def recortar_linha(pontos):
    linhas, atual = [], []

    def concluir():
        nonlocal atual
        if len(atual) > 1:
            linhas.append(atual)
        atual = []

    for a, b in zip(pontos, pontos[1:]):
        trecho = recortar_segmento(a, b)
        if trecho is None:
            concluir()
            continue
        inicio, fim = trecho
        if atual and (atual[-1][0] - inicio[0]) ** 2 + (atual[-1][1] - inicio[1]) ** 2 < .01:
            atual.append(fim)
        else:
            concluir()
            atual = [inicio, fim]
        if (fim[0] - b[0]) ** 2 + (fim[1] - b[1]) ** 2 > .01:
            concluir()
    concluir()
    return linhas


def altura_predio(tags):
    bruto = tags.get('height')
    if bruto:
        try:
            return min(100., max(3., float(bruto.lower().replace('m', '').replace(',', '.').split()[0])))
        except ValueError:
            pass
    bruto = tags.get('building:levels')
    if bruto:
        try:
            return min(100., max(3., float(bruto.replace(',', '.').split(';')[0]) * 3.))
        except ValueError:
            pass
    return {'apartments': 15., 'commercial': 12., 'industrial': 10.,
            'retail': 9., 'house': 7., 'detached': 7.}.get(tags.get('building'), 8.)


def gerar_ruas():
    fonte = DADOS / 'osm' / 'camadas.json.gz'
    elementos = json.loads(gzip.decompress(fonte.read_bytes()))['elements']
    larguras = {
        'motorway': 12.5, 'trunk': 11.3, 'primary': 11.3,
        'secondary': 9.04, 'tertiary': 8.0, 'residential': 5.65,
        'unclassified': 5.65, 'living_street': 4.5, 'service': 4.5,
    }
    ignorar = {'corridor', 'construction', 'proposed', 'footway', 'steps',
               'path', 'pedestrian', 'cycleway'}
    arquivo = DADOS / 'ruas-sv.txt'
    total, predios = 0, 0
    with arquivo.open('w', encoding='utf-8') as saida:
        for obj in elementos:
            tags = obj.get('tags', {})
            geometria = obj.get('geometry', [])
            if tags.get('building') and tags['building'] != 'no' and len(geometria) >= 4:
                pontos = [coordenada(p) for p in geometria]
                if pontos[0] == pontos[-1]:
                    pontos.pop()
                if (len(pontos) >= 3 and all(MIN_X <= x < 0 and MIN_Y <= y <= MAX_Y for x, y in pontos)):
                    area = abs(sum(
                        pontos[i][0] * pontos[(i + 1) % len(pontos)][1]
                        - pontos[(i + 1) % len(pontos)][0] * pontos[i][1]
                        for i in range(len(pontos))) / 2)
                    if 12 <= area <= 10000:
                        saida.write(f'house {altura_predio(tags):.1f} {len(pontos)}')
                        for x, y in pontos:
                            saida.write(f' {x:.2f} {y:.2f}')
                        saida.write(f" {tags.get('name', '-')}\n")
                        predios += 1
            tipo = tags.get('highway')
            if not tipo or tipo in ignorar or tags.get('indoor') == 'yes' or len(geometria) < 2:
                continue
            pontos = [coordenada(p) for p in geometria]
            if not any(p[0] < 0 for p in pontos):
                continue
            largura = larguras.get(tipo, 5.65)
            nome = tags.get('name', '-').replace('\n', ' ').replace('\r', ' ')
            for linha in recortar_linha(pontos):
                saida.write(f'road {largura:.2f} {len(linha)}')
                for x, y in linha:
                    saida.write(f' {x:.2f} {y:.2f}')
                saida.write(f' {nome}\n')
                total += 1
    print(total, 'trechos viários e', predios, 'edifícios de São Vicente')


if __name__ == '__main__':
    desenhar_mapa()
    gerar_ruas()
