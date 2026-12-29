"""Converte a Ilha Porchat, digitalizada por Emilio Cid (CC BY 4.0), para dados/porchat*.

Gera dados/porchat.bin (malhas e chão) e dados/porchat-a, -b e -c.png (perto, mata e longe).
As ruas são as do jogo. A malha é aberta ao longo delas e o chão acompanha o relevo do modelo.
Requer numpy, opencv-python, scipy, usd-core, trimesh, fast-simplification e xatlas.
Uso: python3 gerar_porchat.py referencias/ilha/Ilha_Porchat.usdz
"""
from pathlib import Path
from zipfile import ZipFile
import heapq, struct, sys, tempfile
from PIL import Image
import cv2, fast_simplification, numpy as np, trimesh, xatlas
from pxr import Usd, UsdGeom
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, median_filter
from scipy.spatial import cKDTree

# Encaixe obtido pela sobreposição das ruas e da costa do OpenStreetMap.
ESCALA, GIRO = 49.2111965, np.radians(-102.688396)
CANTO, ORIGEM = np.array([-7.778829, -11.305733, -6.1323123]), np.array([-2618.55086, 5096.79445])
MAR = (-.01608766, .01042851, 4.719297)      # nível do mar no modelo, que veio inclinado
X0, Y0, LX, LY = -3330, 4980, 640, 720       # área em metros do jogo
CENTRO = np.array([-3010., 5340.])
# Entrada da ilha: o modelo desce até a cota da cidade.
RAMPA = (5002., 5075.)
# Memorial dos 500 Anos. O jogo já tem o monumento, então o do modelo sai.
MEMORIAL, GIRO_MEMORIAL = np.array([-2919.2, 5325.8]), np.radians(-26.4)
PASSO, LADRILHO = .5, 160
W, H = int(LX / PASSO), int(LY / PASSO)
rng = np.random.default_rng(359695674)


def ler(usdz):
    """Triângulos em metros do jogo e uma nuvem densa de pontos com a cor das fotos."""
    with tempfile.TemporaryDirectory() as pasta:
        with ZipFile(usdz) as z:
            z.extract('scene.usdc', pasta); z.extract('0/material_baseColor.jpg', pasta)
        foto = cv2.imread(str(Path(pasta) / '0/material_baseColor.jpg'))
        cena = Usd.Stage.Open(str(Path(pasta) / 'scene.usdc')); mundo = UsdGeom.XformCache()
        faces, uvs = [], []
        for prim in cena.Traverse():
            if prim.IsA(UsdGeom.Mesh):
                malha = UsdGeom.Mesh(prim)
                p = np.array(malha.GetPointsAttr().Get(), float)
                f = np.array(malha.GetFaceVertexIndicesAttr().Get()).reshape(-1, 3)
                p = (np.c_[p, np.ones(len(p))] @ np.array(mundo.GetLocalToWorldTransform(prim)))[:, :3] / 100 - CANTO
                faces.append(p[f]); uvs.append(np.array(UsdGeom.PrimvarsAPI(prim).GetPrimvar('st0').Get())[f])
    p, uv = np.concatenate(faces), np.concatenate(uvs)
    c, s = np.cos(GIRO), np.sin(GIRO)
    xy = p[..., [0, 2]] @ np.array([[c, -s], [s, c]]) * ESCALA + ORIGEM
    z = p[..., 1] * ESCALA - (xy - [-3000, 5400]) @ MAR[:2] - MAR[2]
    t = ((xy[..., 1] - RAMPA[0]) / (RAMPA[1] - RAMPA[0])).clip(0, 1)
    z = z * t * t * (3 - 2 * t)
    t = np.dstack([xy, np.where(xy[..., 1] < 5090, np.maximum(z, .03), z)])
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    k = rng.choice(len(t), 7000000, p=area / area.sum())
    b = rng.random((len(k), 2)); m = b.sum(1) > 1; b[m] = 1 - b[m]; b = np.c_[1 - b.sum(1), b]
    q = np.einsum('ni,nij->nj', b, uv[k]); h, w = foto.shape[:2]
    return t, np.einsum('ni,nij->nj', b, t[k]), foto[((1 - q[:, 1]) * h).astype(int).clip(0, h - 1), (q[:, 0] * w).astype(int).clip(0, w - 1)]


def celula(p):
    q = ((p[..., :2] - [X0, Y0]) / PASSO).astype(int)
    return q[..., 1].clip(0, H - 1), q[..., 0].clip(0, W - 1)


def amostra(campo, xy):
    q = (np.asarray(xy) - [X0, Y0]) / PASSO - .5
    return map_coordinates(campo, [q[:, 1], q[:, 0]], order=1, mode='nearest')


def camadas_do_jogo():
    """Pistas, calçadas e terra firme de dados/terreno.bin."""
    dados = Path('dados/terreno.bin').read_bytes(); mapas = {0x646266: np.zeros((H, W), 'u1'), 0xdedacf: np.zeros((H, W), 'u1')}; terra = np.zeros((H, W), 'u1')
    o = 4
    while o < len(dados):
        i, j, cor, n = struct.unpack_from('<hhII', dados, o); o += 12
        if cor != 0x418c93 and X0 - 256 < i * 256 < X0 + LX and Y0 - 256 < j * 256 < Y0 + LY:
            t = np.frombuffer(dados, '<u2', n * 6, o).reshape(-1, 3, 2) / 128 + [i * 256 - X0, j * 256 - Y0]
            for q in t:
                q = np.rint((q / PASSO - .5) * 16).astype(int); cv2.fillConvexPoly(terra, q, 1, shift=4)
                if cor in mapas:
                    cv2.fillConvexPoly(mapas[cor], q, 1, shift=4)
        o += n * 12
    return mapas[0x646266] > 0, mapas[0xdedacf] > 0, terra > 0


def local_memorial():
    y, x = np.mgrid[0:H, 0:W]; d = np.dstack([x, y]) * PASSO + PASSO / 2 + [X0, Y0] - MEMORIAL
    e = np.array([np.cos(GIRO_MEMORIAL), np.sin(GIRO_MEMORIAL)])
    return d @ e, d @ np.array([-e[1], e[0]])


def cone(z, mascara, rampa):
    """Limita a declividade, para uma copa sobre a rua não virar lombada."""
    z = np.where(mascara, z, np.inf); fila = [(z[j, i], j, i) for j, i in np.argwhere(mascara)]; heapq.heapify(fila)
    while fila:
        c, j, i = heapq.heappop(fila)
        if c > z[j, i]:
            continue
        for dj, di, d in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            a, b = j + dj, i + di
            if 0 <= a < H and 0 <= b < W and mascara[a, b] and c + d * PASSO * rampa < z[a, b]:
                z[a, b] = c + d * PASSO * rampa; heapq.heappush(fila, (z[a, b], a, b))
    return z


def suavizar(z, mascara, s):
    m = mascara.astype(float)
    return gaussian_filter(np.where(mascara, z, 0), s) / np.maximum(gaussian_filter(m, s), 1e-9)


def analisar(pontos, cores):
    """Chão, ruas, áreas abertas e recortes, tudo em grade de meio metro."""
    topo = np.full((H, W), np.nan); cor = np.zeros((H, W, 3), 'u1')
    dentro = ((pontos[:, :2] > [X0, Y0]) & (pontos[:, :2] < [X0 + LX, Y0 + LY])).all(1)
    p, c = pontos[dentro], cores[dentro]; o = np.argsort(p[:, 2]); q = celula(p[o]); topo[q] = p[o, 2]; cor[q] = c[o]
    malha = cv2.morphologyEx((~np.isnan(topo)).astype('u1'), cv2.MORPH_CLOSE, np.ones((7, 7), 'u1')) > 0
    _, (iy, ix) = distance_transform_edt(np.isnan(topo), return_indices=True)
    topo = median_filter(topo[iy, ix], 3); cor = cv2.medianBlur(cor[iy, ix], 5)
    via, passeio, terra = camadas_do_jogo()
    rua = cv2.morphologyEx((via | passeio).astype('u1'), cv2.MORPH_CLOSE, np.ones((5, 5), 'u1'))
    # O miolo da rotatória pertence à rua.
    furos, rotulo, info, _ = cv2.connectedComponentsWithStats(1 - rua)
    for k in range(1, furos):
        if info[k, cv2.CC_STAT_AREA] * PASSO ** 2 < 130:
            rua[rotulo == k] = 1
    rua = (gaussian_filter(rua.astype(float), 1.5) > .5) & malha
    x, y = local_memorial()
    patio = ((abs(x) < 8.2) & (y > -16) & (y < 14)) | ((abs(x) < 3) & (y >= 14) & (y < 31))
    patio &= ~rua
    # A cota da rua vem dos pontos baixos perto do eixo.
    baixo = cv2.erode(topo.astype('f4'), np.ones((5, 5), 'u1'))
    eixo = via & malha
    z = cone(baixo, eixo, .19); z = suavizar(z, eixo, 8)
    _, (iy, ix) = distance_transform_edt(~eixo, return_indices=True)
    chao_rua = suavizar(z[iy, ix], cv2.dilate(rua.astype('u1'), np.ones((9, 9), 'u1')) > 0, 4)
    # O pátio do memorial liga a cota do modelo à rua.
    deque = np.percentile(topo[(abs(x) < 4) & (y > -12) & (y < -9.5)], 30)
    borda = np.median(chao_rua[rua & (abs(x) < 4) & (y > 14) & (y < 40)]) if (rua & (abs(x) < 4) & (y > 14) & (y < 40)).any() else np.median(topo[(abs(x) < 2) & (y > 31) & (y < 33)])
    print('memorial: deque', round(float(deque), 2), 'praça', round(float(borda), 2))
    deque = min(borda, max(deque, borda - 1.5)); t = ((y - 13) / 17).clip(0, 1)
    chao_patio = deque + (borda - deque) * t
    chao = topo.copy(); chao[rua] = chao_rua[rua]; chao[patio] = chao_patio[patio]
    # Áreas abertas: tudo o que se alcança das ruas sem degrau e que não é copa.
    b, g, r = [cor[..., k].astype(float) for k in range(3)]
    verde = gaussian_filter(2 * g - r - b, 1.5) > 16
    liso = gaussian_filter(topo, 1.2); gy, gx = np.gradient(liso, PASSO)
    aberto = malha & ~verde & (np.hypot(gx, gy) < .42)
    aberto = cv2.morphologyEx(aberto.astype('u1'), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    livre = rua | patio; frente = livre.copy(); base = np.where(livre, chao, liso)
    while frente.any():
        novo = np.zeros_like(livre)
        for dj, di in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            vindo = np.roll(frente, (dj, di), (0, 1)); cota = np.roll(base, (dj, di), (0, 1))
            novo |= vindo & aberto & ~livre & (abs(base - cota) < .38)
        livre |= novo; frente = novo
    solto = livre & ~rua & ~patio; chao[solto] = suavizar(topo, livre, 2)[solto]
    # Fora das áreas abertas a cota só serve à câmera: segue a rua mais próxima.
    d, (iy, ix) = distance_transform_edt(~livre, return_indices=True); perto = suavizar(chao[iy, ix], np.ones_like(livre), 4)
    chao = np.where(livre, chao, perto)
    # A oeste e ao sul a costa do mapa passa um pouco da do modelo, que é a que vale.
    y, x = np.mgrid[0:H, 0:W] * PASSO; ilha = terra & ((y + Y0 > 5170) | ((x + X0 < -3150) & (y + Y0 > 5090)))
    # O chão do jogo entra um pouco sob a malha, para não abrir fresta ao lado das calçadas.
    cobre = (malha | ilha) & (distance_transform_edt(~(rua | patio)) * PASSO > 1.8)
    chao[~(malha | ilha)] = 0
    chao = np.where(livre, chao, chao * np.exp(-((d * PASSO) / 60) ** 2))
    print('livre', int((livre & ~rua).sum() * PASSO ** 2), 'm², ruas', int(rua.sum() * PASSO ** 2), 'm²')
    return dict(topo=topo, cor=cor, malha=malha, rua=rua, patio=patio, livre=livre, chao=chao, cobre=cobre, bloqueado=(malha | ilha) & ~livre, verde=verde)


def contornos(mascara):
    grande = cv2.resize(gaussian_filter(mascara.astype('f4'), 1.2), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    linhas, _ = cv2.findContours((grande > .5).astype('u1'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    saida = []
    for l in linhas:
        if len(l) < 24:
            continue
        l = cv2.approxPolyDP(l, 1.2, True)[:, 0].astype(float) * PASSO / 2 + PASSO / 4 + [X0, Y0]
        fino = []
        for a, b in zip(l, np.roll(l, -1, 0)):
            n = max(1, int(np.ceil(np.linalg.norm(b - a) / 2.5))); fino += [a + (b - a) * k / n for k in range(n)]
        saida.append(np.array(fino))
    return saida


def encostar(p, f, g, corte, arvore, linha):
    """Remove as faces dentro do recorte e encosta as da borda no contorno."""
    campo = distance_transform_edt(corte) - distance_transform_edt(~corte)
    # Depois da redução há faces que atravessam a rua. Elas são divididas antes do corte.
    for _ in range(8):
        t = p[f]; meios = np.concatenate([t, (t + t[:, [1, 2, 0]]) / 2, t.mean(1, keepdims=True), t * .5 + t.mean(1, keepdims=True) * .5], 1)
        d = amostra(campo, meios.reshape(-1, 3)[:, :2]).reshape(len(f), -1)
        m = (d > 0).any(1) & (np.linalg.norm(t - t[:, [1, 2, 0]], axis=2).max(1) > 2)
        if not m.any():
            break
        p, f = trimesh.remesh.subdivide(p, f, face_index=np.flatnonzero(m))
    d = amostra(campo, p[:, :2])
    f = f[(d[f] <= 0).any(1) & (d[f].mean(1) < .8)]
    usado = np.unique(f); m = usado[d[usado] > 0]
    _, k = arvore.query(p[m, :2]); p = p.copy(); p[m, :2] = linha[k]
    # A malha das áreas abertas fica na mesma cota do chão.
    livre = amostra(g['livre'].astype(float), p[:, :2]) > .9; z = amostra(g['chao'], p[:, :2])
    m = livre & (abs(p[:, 2] - z) < 1.2); p[m, 2] = z[m]
    a = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1)
    return p, f[a > 1e-5]


def soldar(t):
    m = trimesh.Trimesh(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3), process=False)
    m.merge_vertices(digits_vertex=2)
    m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces())
    partes = trimesh.graph.connected_components(m.face_adjacency, min_len=150, nodes=np.arange(len(m.faces)))
    m.update_faces(np.concatenate(partes)); m.remove_unreferenced_vertices()
    return m.vertices, m.faces


def simplificar(p, f, alvo):
    p, total, f, celula_ = p.astype('f4'), len(f), f.astype('i4'), .3
    while True:
        q, g = fast_simplification.simplify(p, f, target_count=alvo, agg=4)
        if len(g) <= alvo * 1.1:
            break
        _, grupo, n = np.unique(np.floor(q / celula_).astype(int), axis=0, return_inverse=True, return_counts=True)
        grupo = grupo.ravel(); p = np.zeros((len(n), 3)); np.add.at(p, grupo, q); p = (p / n[:, None]).astype('f4')
        g = grupo[g]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
        _, unicas = np.unique(np.sort(g, axis=1), axis=0, return_index=True); f = g[unicas].astype('i4'); celula_ *= 1.25
        if len(f) <= alvo:
            q, g = p, f
            break
    print(total, '→', len(g), 'triângulos')
    return q.astype(float), g


def muros(linhas, corte_, g):
    """Fecha a lateral dos recortes, do nível da rua ao da malha vizinha."""
    p, f = [], []
    d = distance_transform_edt(~corte_); gy, gx = np.gradient(gaussian_filter(d - distance_transform_edt(corte_), 1.5))
    for l in linhas:
        n = np.c_[amostra(gx, l), amostra(gy, l)]; n /= np.maximum(1e-6, np.linalg.norm(n, axis=1))[:, None]
        rua, fora = amostra(g['chao'], l - n * .5), amostra(g['topo'], l + n * .9)
        fora = np.where(amostra(g['malha'].astype(float), l + n * .9) > .5, fora, rua)
        o = len(p); baixo, alto = np.minimum(rua - .4, fora - .3), np.maximum(rua + .02, fora)
        p += np.c_[l, baixo].tolist() + np.c_[l, alto].tolist(); k = np.arange(len(l)); s = np.roll(k, -1)
        f += (np.r_[np.c_[k, s, s + len(l)], np.c_[k, s + len(l), k + len(l)]] + o).tolist()
    return np.array(p), np.array(f)


def piso_patio(g):
    largo = (cv2.dilate(g['patio'].astype('u1'), np.ones((9, 9), 'u1')) > 0) & ~g['rua']; j, i = np.nonzero(largo[::3, ::3]); vert, faces = {}, []
    def no(i, j):
        if (i, j) not in vert:
            xy = np.array([[X0 + i * 1.5, Y0 + j * 1.5]]); vert[i, j] = (len(vert), [*xy[0], amostra(g['chao'], xy)[0] - .02])
        return vert[i, j][0]
    for a, b in zip(i, j):
        q = [no(a, b), no(a + 1, b), no(a + 1, b + 1), no(a, b + 1)]; faces += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.array([v[1] for v in vert.values()]), np.array(faces)


def forro(g):
    """Superfície grossa logo abaixo das copas, que tapa os furos da fotogrametria."""
    n = 18; fundo = cv2.erode(np.where(g['malha'], g['topo'], 0).astype('f4'), np.ones((2 * n + 1, 2 * n + 1), 'u1')) - .8
    z = fundo[::n, ::n]; h, w = z.shape; j, i = np.mgrid[0:h, 0:w]
    p = np.c_[X0 + PASSO / 2 + i.ravel() * n * PASSO, Y0 + PASSO / 2 + j.ravel() * n * PASSO, z.ravel()]
    a = (j[:-1, :-1] * w + i[:-1, :-1]).ravel(); q = np.c_[a, a + 1, a + w + 1, a + w]; q = q[(z.ravel()[q] > 1).any(1)]
    return p, np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]


def normais(p, f):
    n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); n[n[:, 2] < 0] *= -1
    s = np.zeros_like(p)
    for k in range(3):
        np.add.at(s, f[:, k], n)
    return s / np.maximum(1e-9, np.linalg.norm(s, axis=1))[:, None]


def assar(p, f, uv, arvore, cores, patio, LADO):
    imagem = np.zeros((LADO, LADO, 3), 'u1'); cheio = np.zeros((LADO, LADO), bool); lugares, texels, dono = [], [], []
    for k, (t, c) in enumerate(zip(p[f], uv[f] * LADO)):
        a, b = np.floor(c.min(0) - 1).astype(int).clip(0), np.ceil(c.max(0) + 1).astype(int).clip(0, LADO)
        x, y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1])); q = np.c_[x.ravel(), y.ravel()]
        m = np.c_[c[1] - c[0], c[2] - c[0]]
        if abs(np.linalg.det(m)) < 1e-9 or not len(q):
            continue
        w = np.linalg.solve(m, (q + .5 - c[0]).T).T; w = np.c_[1 - w.sum(1), w]; ok = (w > -.12).all(1)
        texels.append(q[ok]); lugares.append(w[ok] @ t); dono.append(np.full(ok.sum(), k))
    texels, lugares, dono = map(np.concatenate, (texels, lugares, dono))
    _, k = arvore.query(lugares, 2, workers=-1); cor = cores[k].mean(1)
    m = patio[dono]; cor[m] = np.array([186, 196, 201]) + rng.normal(0, 5, (m.sum(), 1))
    imagem[texels[:, 1], texels[:, 0]] = cor.clip(0, 255); cheio[texels[:, 1], texels[:, 0]] = True
    print('atlas', round(cheio.mean() * 100), '% usado')
    _, (iy, ix) = distance_transform_edt(~cheio, return_indices=True)
    return cv2.convertScaleAbs(imagem[iy, ix], alpha=.93, beta=0)


if __name__ == '__main__':
    t, pontos, cores = ler(sys.argv[1]); g = analisar(pontos, cores)
    if '--grade' in sys.argv:
        np.savez('/tmp/work/grade.npz', **g); sys.exit()
    corte = g['rua'] | g['patio']; linhas = contornos(corte); linha = np.concatenate(linhas); perto = cKDTree(linha)
    centro = t.mean(1); j, i = celula(centro)
    # Pedaços soltos de água e o que cai dentro dos recortes saem antes da redução.
    t = t[((t[:, :, 2].max(1) > .35) | (centro[:, 1] < 5090)) & ~(cv2.erode(corte.astype('u1'), np.ones((5, 5), 'u1')) > 0)[j, i]]
    # O recorte é feito antes da redução, para a borda já nascer sobre o contorno.
    inteira = encostar(*soldar(t), g, corte, perto, linha); niveis = []
    for alvo in (96000, 9000):
        p, f = simplificar(*inteira, alvo); p, f = encostar(p, f, g, corte, perto, linha)
        a, b = muros(linhas, corte, g); c, d = forro(g)
        b = np.r_[b, d + len(a)]; a = np.r_[a, c]; c, d = piso_patio(g)
        f = np.r_[f, b + len(p), d + len(p) + len(a)]; p = np.r_[p, a, c]
        eh_patio = np.arange(len(f)) >= len(f) - len(d); niveis.append((p, f, eh_patio))
    p, f, eh_patio = niveis[0]
    # O atlas A guarda ruas, casas e prédios. O B, com menos pixels por metro, a mata e o costão.
    nitido = distance_transform_edt(~(g['livre'] | (g['malha'] & ~g['verde'] & (g['topo'] > 9)))) * PASSO < 5
    j, i = celula(p[f].mean(1)); a = nitido[j, i] | eh_patio
    branco = local_memorial(); sem = ~((abs(branco[0]) < 9) & (branco[1] > -17) & (branco[1] < 11))
    j, i = celula(pontos); m = sem[j, i]; arvore = cKDTree(pontos[m]); cores = cores[m]
    atlas, partes = [], []
    l, fl, patio_longe = niveis[1]; tudo = np.ones(len(fl), bool)
    for nome, lado, p, f, m, eh_patio in (('a', 2048, p, f, a, eh_patio), ('b', 1536, p, f, ~a, eh_patio), ('c', 1024, l, fl, tudo, patio_longe)):
        usado, inv = np.unique(f[m], return_inverse=True); q = p[usado]; fq = inv.reshape(-1, 3)
        malha = xatlas.Atlas(); malha.add_mesh(q.astype('f4'), fq.astype('u4'))
        op = xatlas.PackOptions(); op.resolution = lado; op.padding = 1; op.bilinear = True; op.create_image = False; op.bruteForce = False
        co = xatlas.ChartOptions(); co.max_iterations = 2; co.max_cost = 4.
        malha.generate(co, op); vi, fi, uv = malha[0]
        print(nome, len(fq), 'faces, pixels por metro', round(malha.texels_per_unit * lado / max(malha.width, malha.height), 2))
        imagem = assar(q[vi], fi, uv, arvore, cores, eh_patio[m], lado)
        Image.fromarray(imagem[..., ::-1]).quantize(224, dither=Image.Dither.FLOYDSTEINBERG).save(f'dados/porchat-{nome}.png', optimize=True)
        partes.append((q[vi], fi, uv))
    blocos = []
    def bloco(nivel, tex, p, f, uv):
        n = normais(p, f); luz = np.clip(.82 + .20 * n[:, 2] + .07 * n[:, 0], .55, 1.05)
        ladrilho = ((p[f].mean(1)[:, :2] - [X0, Y0]) // LADRILHO).astype(int).clip(0, [LX // LADRILHO - 1, LY // LADRILHO])
        for k in np.unique(ladrilho, axis=0):
            usado, inv = np.unique(f[(ladrilho == k).all(1)], return_inverse=True); assert len(usado) < 65536
            v = np.zeros(len(usado), [('p', '<u2', 3), ('uv', '<u2', 2), ('luz', '<u2')])
            v['p'] = np.rint(np.c_[(p[usado, :2] - [X0, Y0]) * 80, (p[usado, 2] + 10) * 80]).clip(0, 65535)
            v['uv'] = np.rint(uv[usado].clip(0, 1) * 65535); v['luz'] = np.rint(np.minimum(1, luz[usado]) * 255)
            blocos.append(struct.pack('<4B2I', k[0], k[1], nivel, tex, len(usado), inv.size) + v.tobytes() + inv.astype('<u2').tobytes())
    for tex, (q, fq, uv) in enumerate(partes):
        bloco(tex // 2, tex, q, fq, uv)
    # Chão a cada 2 m, em centímetros, e marcas a cada metro: 1 coberto pela malha, 2 bloqueado.
    x, y = np.meshgrid(np.arange(LX // 2 + 1) * 2 + X0, np.arange(LY // 2 + 1) * 2 + Y0)
    cota = amostra(g['chao'], np.c_[x.ravel(), y.ravel()]); cota = np.rint(cota.clip(0) * 100).astype('<u2')
    marca = (g['cobre'][::2, ::2] * 1 + g['bloqueado'][::2, ::2] * 2).astype('u1')
    with open('dados/porchat.bin', 'wb') as arq:
        arq.write(struct.pack('<4s4iI', b'PCH1', X0, Y0, LX, LY, len(blocos)))
        arq.write(cota.tobytes() + marca.tobytes() + b''.join(blocos)); print(arq.tell(), 'bytes', len(blocos), 'blocos')
