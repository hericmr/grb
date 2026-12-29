"""Reduz a malha do Volkswagen Gol para o jogo.

O modelo original tem cerca de 179 mil triângulos, quase todos escondidos pelos
vidros opacos. O programa mantém só as faces visíveis de fora, simplifica cada
material e grava duas versões: perto (parte 0) e longe (parte 1).
Requer NumPy, Pillow e fast-simplification.
"""
from pathlib import Path
import struct

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
MESH = BASE / 'dados/volkswagen-gol.bin'
ATLAS = BASE / 'dados/volkswagen-gol.png'
VERT = np.dtype([('p', '<f4', 3), ('uv', '<f4', 2), ('cor', 'u1', 4)])
PERTO, LONGE = 7600, 1500


def ler(caminho):
    dados, pos, partes = caminho.read_bytes(), 0, []
    while pos < len(dados):
        *centro, lisos, texturizados = struct.unpack_from('<3f2I', dados, pos)
        pos += 20
        for n in (lisos, texturizados):
            v = np.frombuffer(dados, VERT, n, pos).copy()
            v['p'] += centro
            pos += 24 * n
            partes.append(v)
    return np.concatenate(partes).reshape(-1, 3)


def visiveis(tri, lado=520):
    """Marca os triângulos que aparecem em alguma vista externa."""
    p = tri['p'].astype(float)
    centro = (p.min((0, 1)) + p.max((0, 1))) / 2
    vista = np.zeros(len(p), bool)
    # Amostras pontuais proporcionais à área, para não deixar buracos na lataria.
    area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
    n = np.maximum(3, np.ceil(area * 3.5 * (lado / 5) ** 2)).astype(int)
    donos = np.repeat(np.arange(len(p)), n)
    a, b = np.random.default_rng(4).random((2, len(donos)))
    dentro = a + b > 1
    a[dentro], b[dentro] = 1 - a[dentro], 1 - b[dentro]
    base = p[donos]
    amostras = base[:, 0] + a[:, None] * (base[:, 1] - base[:, 0]) + b[:, None] * (base[:, 2] - base[:, 0])
    q = amostras.reshape(-1, 3) - centro
    for elev in (4, 22, 48, 85):
        for giro in range(0, 360, 20 if elev < 60 else 120):
            e, g = np.radians([elev, giro])
            olho = np.array([np.cos(e) * np.cos(g), np.cos(e) * np.sin(g), np.sin(e)])
            u = np.array([-np.sin(g), np.cos(g), 0])
            v = np.cross(olho, u)
            x = ((q @ u) / 5 + .5) * lado
            y = ((q @ v) / 5 + .5) * lado
            celula = x.astype(int) * lado + y.astype(int)
            fundo = q @ olho
            topo = np.full(lado * lado, -np.inf)
            np.maximum.at(topo, celula, fundo)
            vista[donos[fundo > topo[celula] - .012]] = True
    return vista


def simplificar(tri, alvo):
    from fast_simplification import simplify
    im = np.asarray(Image.open(ATLAS).convert('RGB')).astype(float)
    alto, largo = im.shape[:2]
    uvm = tri['uv'].mean(1)
    material = (uvm[:, 0] * largo // 128).astype(int) + 8 * (uvm[:, 1] * alto // 128).astype(int)
    p = tri['p'].astype(float)
    area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
    saida = []
    for m in np.unique(material):
        faixa = material == m
        parte = max(24, int(alvo * area[faixa].sum() / area.sum()))
        pontos, indice = np.unique(np.rint(p[faixa].reshape(-1, 3) * 500), axis=0, return_inverse=True)
        faces = indice.reshape(-1, 3)
        faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])]
        pontos = (pontos / 500).astype(np.float32)
        if len(faces) > parte:
            pontos, faces = simplify(pontos, faces.astype(np.int64), 1 - parte / len(faces), agg=3)
        # Peças soltas travam a simplificação. Nelas, agrupar vértices próximos.
        celula = .012
        while len(faces) > parte * 1.15 and celula < .3:
            _, grupo = np.unique(np.rint(pontos / celula), axis=0, return_inverse=True)
            grupo = grupo.ravel()
            medio = np.zeros((grupo.max() + 1, 3))
            np.add.at(medio, grupo, pontos)
            medio /= np.bincount(grupo)[:, None]
            f = grupo[faces]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
            _, unicas = np.unique(np.sort(f, axis=1), axis=0, return_index=True)
            pontos, faces = medio.astype(np.float32), f[unicas]
            celula *= 1.3
        if not len(faces):
            continue
        origem = tri[faixa].reshape(-1)
        # Recupera a UV do vértice original mais próximo, dentro do material.
        uv = np.zeros((len(pontos), 2))
        for i in range(0, len(pontos), 256):
            d = ((pontos[i:i + 256, None] - origem['p'][None]) ** 2).sum(-1)
            uv[i:i + 256] = origem['uv'][d.argmin(1)]
        novo = np.zeros((len(faces), 3), VERT)
        novo['p'], novo['uv'] = pontos[faces], uv[faces]
        saida.append(novo)
    novo = np.concatenate(saida)
    # Luz fixa por face: teto claro, laterais médias e parte de baixo escura.
    q = novo['p'].astype(float)
    normal = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    normal /= np.maximum(1e-9, np.linalg.norm(normal, axis=1))[:, None]
    fora = q.mean(1) - [0, 0, .75]
    normal *= np.where((normal * fora).sum(1) < 0, -1, 1)[:, None]
    luz = np.clip(.80 + .2 * normal[:, 2] + .06 * normal[:, 0] - .07 * normal[:, 1], .5, 1)
    novo['cor'] = 255
    novo['cor'][..., :3] = np.rint(luz * 255)[:, None, None]
    return novo


def reduzir():
    tri = ler(MESH)
    if len(tri) < 60000:
        print('A malha do Gol já está reduzida.')
        return
    fora = tri[visiveis(tri)]
    with MESH.open('wb') as arq:
        for alvo in (PERTO, LONGE):
            malha = simplificar(fora, alvo)
            assert 0 < len(malha) <= 10000
            arq.write(struct.pack('<3f2I', 0, 0, 0, 0, malha.size))
            arq.write(malha.tobytes())
            print(len(tri), '→', len(malha), 'triângulos')


if __name__ == '__main__':
    reduzir()
