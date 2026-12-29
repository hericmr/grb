"""Converte o pacote CC0 de Kayque Rotondo. Uso: python3 personagens.py pasta/models
https://github.com/kayquer/low-poly-characters-rigged-animated
Requer numpy e Pillow. O primeiro modelo é o entregador.
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

MODELOS = """
crowd_spectator_man_green_jacket_jeans
crowd_spectator_man_blue_tshirt
crowd_spectator_woman_green_polo
crowd_spectator_man_red_tshirt_shorts
crowd_spectator_old_man_straw_hat
crowd_spectator_woman_purple_jacket
crowd_spectator_man_white_polo
crowd_spectator_old_man_green_tshirt_cap
crowd_spectator_man_red_shirt_cap
crowd_spectator_woman_pink_tshirt
crowd_worker_man_light_blue_shirt
crowd_spectator_man_white_tshirt_beard
crowd_mechanic_man_navy_overalls
""".split()


def converter(path, indice, atlas, saida, distante):
    glb = path.read_bytes()
    fim = 20 + struct.unpack_from('<I', glb, 12)[0]
    doc = json.loads(glb[20:fim])

    def dados(i):
        v = doc['bufferViews'][i]
        inicio = fim + 8 + v.get('byteOffset', 0)
        return glb[inicio:inicio + v['byteLength']]

    def ler(i):
        a = doc['accessors'][i]
        tipo = {5121: 'u1', 5123: '<u2', 5126: '<f4'}[a['componentType']]
        return np.frombuffer(dados(a['bufferView']), tipo).reshape(a['count'], -1)

    p = doc['meshes'][0]['primitives'][0]
    attrs = p['attributes']
    pos, uv, juntas, pesos = (ler(attrs[k]) for k in
                              ('POSITION', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'))
    faces = ler(p['indices']).reshape(-1, 3)
    skin = doc['skins'][0]
    nomes = [doc['nodes'][i]['name'] for i in skin['joints']]
    origens = np.linalg.inv(ler(skin['inverseBindMatrices']).reshape(-1, 4, 4))[:, 3, :3]
    # Frente +Z e altura Y no GLB. Normaliza o quadril para a física da bicicleta.
    escala = .898 / origens[nomes.index('Quadril'), 1]
    xyz = pos[:, [2, 0, 1]] * escala
    ossos = dict(zip(nomes, origens[:, [2, 0, 1]] * escala))
    influencia = np.zeros((len(pos), 11))
    centros = [np.zeros(3)]
    for lado, sinal in [('D', -1), ('E', 1)]:
        # Fechar a pose A, mantendo uma pequena folga entre braços e tronco.
        ombro = ossos['Braco_' + lado]
        ang = np.deg2rad(-37 * sinal)
        c, s = np.cos(ang), np.sin(ang)
        rot = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        for nome in ('Coxa', 'Canela', 'Pe', 'Braco', 'Antebraco'):
            chaves = [nomes.index(nome + '_' + lado)]
            if nome == 'Antebraco':
                chaves.append(nomes.index('Mao_' + lado))
            influencia[:, len(centros)] = (pesos * np.isin(juntas, chaves)).sum(axis=1)
            centro = ossos[nome + '_' + lado]
            if nome == 'Antebraco':
                centro = ombro + rot @ (centro - ombro)
            centros.append(centro)
        fator = influencia[:, len(centros)-2:len(centros)].sum(axis=1, keepdims=True)
        xyz += fator * ((xyz - ombro) @ rot.T + ombro - xyz)
    influencia[:, 0] = np.maximum(0, 1 - influencia.sum(axis=1))
    ids = np.argsort(-influencia, axis=1)[:, :4]
    w = np.take_along_axis(influencia, ids, axis=1)
    w /= w.sum(axis=1, keepdims=True)
    if atlas is None:
        coords = uv
    else:
        imagem = Image.open(io.BytesIO(dados(doc['images'][0]['bufferView'])))
        assert imagem.size == (256, 512)
        col, lin = indice % 4, indice // 4
        atlas.paste(imagem, (256 * col, 512 * lin))
        coords = (uv + [col, lin]) / 4
    if distante:
        # Agrupa vértices próximos. Mantém UVs separadas nas costuras da roupa.
        _, grupos = np.unique(np.rint(xyz / [.095, .08, .11]), axis=0, return_inverse=True)
        grupos = grupos.ravel()
        a, b, c = grupos[faces].T
        faces = faces[(a != b) & (a != c) & (b != c)]
        usados, indices = np.unique(faces, return_inverse=True)
        faces = indices.reshape(-1, 3)
        centros_grupo = np.zeros((grupos.max() + 1, 3))
        np.add.at(centros_grupo, grupos, xyz)
        centros_grupo /= np.bincount(grupos)[:, None]
        xyz = centros_grupo[grupos[usados]]
        # As costuras também compartilham os mesmos pesos durante a animação.
        representantes = np.unique(grupos, return_index=True)[1][grupos[usados]]
        ids, w, coords = ids[representantes], w[representantes], coords[usados]
    # Agrupa a cabeça no fim para permitir omiti-la com o capacete integral.
    cabeca = xyz[faces, 2].mean(axis=1) > 1.55
    saida.write(struct.pack('<III', len(xyz), faces.size, int((~cabeca).sum()) * 3))
    saida.write(np.asarray(centros, '<f4').tobytes())
    for v, t, j, peso in zip(xyz, coords, ids, w):
        saida.write(struct.pack('<5f4B4f', *v, *t, *j, *peso))
    saida.write(faces[np.argsort(cabeca)].astype('<u2').tobytes())



def vestir_entregador(atlas):
    """Troca a jaqueta verde pela camiseta preta de manga curta da capa."""
    im = np.asarray(atlas).copy()
    tronco = im[97:155, :128].astype(float)
    # Os tons do tecido original viram dobras discretas no preto.
    dobras = tronco[:, :50].mean(axis=(1, 2)) / tronco[:, :50].mean()
    im[97:155, :128] = np.clip(np.array([33, 34, 39]) * dobras[:, None, None], 0, 255)
    im[97:100, 40:88] = [22, 23, 27]
    manga = np.array([33, 34, 39])
    im[:40, 128:168] = manga
    im[38:41, 128:168] = [20, 21, 25]
    # O antebraço usa a pele lisa do pulso, espelhada para não criar faixas.
    pele = im[115:130, 128:168].copy()
    ida_volta = np.concatenate([pele, pele[::-1]])
    for y in range(41, 115):
        im[y, 128:168] = ida_volta[(y - 41) % len(ida_volta)]
    return Image.fromarray(im)


if __name__ == '__main__':
    atlas = Image.new('RGB', (1024, 2048))
    with open('dados/pessoas.bin', 'wb') as saida:
        saida.write(struct.pack('<I', len(MODELOS)))
        for distante in (False, True):
            for i, nome in enumerate(MODELOS):
                converter(Path(sys.argv[1]) / (nome + '.glb'), i, atlas, saida, distante)
    vestir_entregador(atlas).save('dados/pessoas.png')
