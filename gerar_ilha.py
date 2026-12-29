"""Converte a ilha Urubuqueçaba, digitalizada por Emilio Cid (CC BY 4.0), para dados/ilha.bin e dados/ilha.png.

Requer numpy, opencv-python, scipy, usd-core, trimesh, fast-simplification e xatlas.
Uso: python3 gerar_ilha.py referencias/ilha/Ilha_de_Urubuquecaba.usdz
"""
from pathlib import Path
from zipfile import ZipFile
import struct, sys, tempfile
from PIL import Image
import cv2, fast_simplification, numpy as np, trimesh, xatlas
from pxr import Usd, UsdGeom, UsdShade
from scipy.spatial import cKDTree

# Encaixe obtido por sobreposição com o contorno do OpenStreetMap (way 195773474).
PLANO = (.01182058, -.0124374, -3.79359445)   # nível da água no modelo original
ESCALA, GIRO, ORIGEM = 17.24919, np.radians(267.94141), np.array([-1265.52194, 4789.59308])
CENTRO = np.array([-1246., 4784.])            # posição da malha no jogo
MAR, LADO = -.42, 1024
rng = np.random.default_rng(195773474)


def ler(usdz):
    """Triângulos em metros do jogo e uma nuvem densa de pontos com a cor das fotos."""
    faces, pontos, cores = [], [], []
    with tempfile.TemporaryDirectory() as pasta:
        with ZipFile(usdz) as z:
            z.extractall(pasta)
        cena = Usd.Stage.Open(str(next(Path(pasta).glob('*.usdc'))))
        mundo = UsdGeom.XformCache()
        for prim in cena.Traverse():
            uv = UsdGeom.PrimvarsAPI(prim).GetPrimvar('st0') if prim.IsA(UsdGeom.Mesh) else None
            if not uv or not uv.HasValue():
                continue
            malha = UsdGeom.Mesh(prim)
            p = np.array(malha.GetPointsAttr().Get())
            f = np.array(malha.GetFaceVertexIndicesAttr().Get()).reshape(-1, 3)
            p = (np.c_[p, np.ones(len(p))] @ np.array(mundo.GetLocalToWorldTransform(prim)))[:, :3] / 100
            altura = p[:, 1] - p[:, [0, 2]] @ PLANO[:2] - PLANO[2]
            c, s = np.cos(GIRO), np.sin(GIRO)
            xy = p[:, [0, 2]] @ np.array([[c, s], [-s, c]]) * ESCALA + ORIGEM - CENTRO
            t = np.c_[xy, altura * ESCALA + MAR][f]
            uv = np.array(uv.Get())[f]
            material = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()[0]
            foto = next(q.GetAttribute('inputs:file').Get().path for q in Usd.PrimRange(material.GetPrim())
                        if q.GetAttribute('inputs:file') and q.GetAttribute('inputs:file').Get())
            foto = cv2.imread(str(Path(pasta) / foto))
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
            k = rng.choice(len(t), int(area.sum() * 70), p=area / area.sum())
            b = rng.random((len(k), 2)); b[b.sum(1) > 1] = 1 - b[b.sum(1) > 1]
            b = np.c_[1 - b.sum(1), b]
            q = np.einsum('ni,nij->nj', b, uv[k]); h, w = foto.shape[:2]
            faces.append(t)
            pontos.append(np.einsum('ni,nij->nj', b, t[k]))
            cores.append(foto[((1 - q[:, 1]) * h).astype(int).clip(0, h - 1), (q[:, 0] * w).astype(int).clip(0, w - 1)])
    return np.concatenate(faces), np.concatenate(pontos), np.concatenate(cores)


def reduzir(faces, alvo):
    m = trimesh.Trimesh(faces.reshape(-1, 3), np.arange(len(faces) * 3).reshape(-1, 3), process=False)
    m.merge_vertices(digits_vertex=2)
    # Fica só o que está acima do mar, mais uma saia submersa. Placas soltas de água saem.
    m.update_faces(m.triangles[:, :, 2].max(1) > MAR + 1.0)
    partes = trimesh.graph.connected_components(m.face_adjacency, min_len=60, nodes=np.arange(len(m.faces)))
    m.update_faces(np.concatenate(partes)); m.remove_unreferenced_vertices()
    p, f = m.vertices.astype('f4'), m.faces.astype('i4')
    # As folhas têm muitos furos, que travam a simplificação. Agrupar vértices próximos resolve.
    celula = .5
    while True:
        q, g = fast_simplification.simplify(p, f, target_count=alvo, agg=6)
        if len(g) <= alvo * 1.08:
            p, f = q, g
            break
        _, grupo, n = np.unique(np.floor(q / celula).astype(int), axis=0, return_inverse=True, return_counts=True)
        grupo = grupo.ravel(); p = np.zeros((len(n), 3)); np.add.at(p, grupo, q); p = (p / n[:, None]).astype('f4')
        g = grupo[g]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
        _, unicas = np.unique(np.sort(g, axis=1), axis=0, return_index=True); f = g[unicas].astype('i4')
        celula *= 1.25
    print(len(m.faces), '→', len(f), 'triângulos')
    return p, f


def normais(p, f):
    n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    s = np.zeros_like(p)
    for k in range(3):
        np.add.at(s, f[:, k], n)
    return s / np.maximum(1e-9, np.linalg.norm(s, axis=1))[:, None]


if __name__ == '__main__':
    faces, pontos, cores = ler(sys.argv[1])
    print('extensão', faces.reshape(-1, 3).min(0).round(1), faces.reshape(-1, 3).max(0).round(1))
    arvore = cKDTree(pontos)
    # O atlas nasce da malha de perto. A de longe aproveita a mesma textura.
    p, f = reduzir(faces, 9000)
    origem, f2, uv = xatlas.parametrize(p, f)
    p2 = p[origem]
    imagem = np.zeros((LADO, LADO, 3), 'u1'); cheio = np.zeros((LADO, LADO), bool)
    lugares, texels = [], []
    for t, c in zip(p2[f2], uv[f2] * LADO):
        a, b = np.floor(c.min(0) - 1).astype(int).clip(0), np.ceil(c.max(0) + 1).astype(int).clip(0, LADO)
        x, y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1])); q = np.c_[x.ravel(), y.ravel()]
        m = np.c_[c[1] - c[0], c[2] - c[0]]
        if abs(np.linalg.det(m)) < 1e-9 or not len(q):
            continue
        w = np.linalg.solve(m, (q + .5 - c[0]).T).T; w = np.c_[1 - w.sum(1), w]
        ok = (w > -.12).all(1)
        texels.append(q[ok]); lugares.append(w[ok] @ t)
    texels, lugares = np.concatenate(texels), np.concatenate(lugares)
    _, k = arvore.query(lugares, 3, workers=-1)
    imagem[texels[:, 1], texels[:, 0]] = cores[k].mean(1)
    cheio[texels[:, 1], texels[:, 0]] = True
    # Espalha a cor pelas margens das peças para o mipmap não puxar preto.
    from scipy.ndimage import distance_transform_edt
    _, (iy, ix) = distance_transform_edt(~cheio, return_indices=True)
    imagem = imagem[iy, ix]
    imagem = cv2.convertScaleAbs(imagem, alpha=1.22, beta=6)
    Image.fromarray(imagem[..., ::-1]).quantize(200, dither=Image.Dither.FLOYDSTEINBERG).save('dados/ilha.png', optimize=True)
    tipo = np.dtype([('p', '<f4', 3), ('uv', '<f4', 2), ('cor', 'u1', 4)])
    def gravar(arq, p, f, uv):
        # Luz suave do alto, para o volume das copas aparecer.
        n = normais(p, f); luz = np.clip(.80 + .22 * n[:, 2] + .07 * n[:, 0], .55, 1.05)
        v = np.zeros((len(f), 3), tipo); v['p'], v['uv'] = p[f], uv[f]
        v['cor'] = 255; v['cor'][..., :3] = np.rint(np.minimum(1, luz[f]) * 255)[..., None]
        arq.write(struct.pack('<3f2I', *CENTRO, 0, 0, v.size)); arq.write(v.tobytes())
    with open('dados/ilha.bin', 'wb') as arq:
        gravar(arq, p2, f2, uv)
        # Versão distante: simplifica a malha de perto sem costuras e herda a UV mais próxima.
        l, fl = reduzir(faces, 2400)
        # Cada face usa a peça do atlas da face de perto mais próxima.
        centro = cKDTree(p2[f2].mean(1)); _, g = centro.query(l[fl].mean(1))
        v = np.zeros((len(fl), 3), tipo); n = normais(l, fl); luz = np.clip(.80 + .22 * n[:, 2] + .07 * n[:, 0], .55, 1)
        t, c = p2[f2[g]].astype(float), uv[f2[g]]
        for k in range(3):
            q = l[fl[:, k]]; e1, e2, r = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], q - t[:, 0]
            a, b, m = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); x, y = (r * e1).sum(1), (r * e2).sum(1)
            det = np.maximum(1e-9, a * m - b * b); w1, w2 = (m * x - b * y) / det, (a * y - b * x) / det
            w1, w2 = w1.clip(0, 1), w2.clip(0, 1); soma = np.maximum(1, w1 + w2); w1, w2 = w1 / soma, w2 / soma
            v['p'][:, k] = q; v['uv'][:, k] = c[:, 0] + (c[:, 1] - c[:, 0]) * w1[:, None] + (c[:, 2] - c[:, 0]) * w2[:, None]
            v['cor'][:, k, :3] = np.rint(luz[fl[:, k]] * 255)[:, None]
        v['cor'][..., 3] = 255
        arq.write(struct.pack('<3f2I', *CENTRO, 0, 0, v.size)); arq.write(v.tobytes())
