"""Converte a Ponte Pênsil do SketchUp para dados/ponte-pensil.bin e dados/ponte-pensil.png.

Lê direto o .skp de 2021 ou mais novo, que é um ZIP com texturas e um model.dat em blocos
de rótulo (2 bytes), tamanho (4 bytes) e conteúdo. Não precisa do SketchUp.
Requer numpy, Pillow e Shapely 2.1+.
Uso: python3 gerar_ponte.py referencias/ponte/Ponte_Pencil_com_cabos_NOVO11111.skp
"""
from collections import defaultdict
from pathlib import Path
import io, re, struct, sys
from zipfile import ZipFile
import numpy as np
from PIL import Image, ImageChops, ImageFilter
import shapely
from shapely import Polygon

METRO = .0254
# Torre de Praia Grande e torre de São Vicente, no modelo, em metros.
TORRES = np.array([[-5.29, -89.39], [12.23, 96.37]])
EIXO = (TORRES[1] - TORRES[0]) / np.linalg.norm(TORRES[1] - TORRES[0])
VAO = float(np.linalg.norm(TORRES[1] - TORRES[0]))
LADO = np.array([EIXO[1], -EIXO[0]])
# PISO é a pista no modelo. COTA é a rua das cabeceiras no jogo, terreno::cotaCabeceira.
PISO, COTA = 13.0, 3.3
FUNDO = -2.5                                 # abaixo de terreno::cotaMar
ATLAS = (2048, 1024)
CORES = {None: (198, 197, 190)}
MIUDEZAS = {'barr-009', 'rosca001'}          # parafusos e porcas de poucos centímetros
BRACADEIRAS = {'Group#6', 'Group#15', 'Group#18'}
TRECHOS = 8                                  # as braçadeiras só aparecem inteiras no trecho perto da câmera


class Skp:
    """Leitor do formato em blocos, só com o que a ponte usa."""
    def __init__(self, caminho):
        with ZipFile(caminho) as z:
            self.d = z.read('model.dat')
            self.arquivos = {n: z.read(n) for n in z.namelist() if n.startswith('materials/')}
        raiz = {t: (a, b) for t, a, b in self.itens(6, len(self.d))}
        # 0x1f7 materiais, 0x1f9 componentes, 0x1f6 cena
        lista = self.itens(*self.itens(*self.itens(*raiz[0x1f7])[0][1:])[0][1:])
        self.materiais = {}
        for t, a, b in lista:
            if t == 0x32c8:
                k = self.filhos(a, b)
                self.materiais[self.ident(k)] = self.texto(k[0x32cc][0])
        self.definicoes = {}
        for t, a, b in self.itens(*raiz[0x1f9]):
            for u, c, e in self.itens(a, b) if t == 0x1770 else []:
                for w, f, g in self.itens(c, e) if u == 0x1771 else []:
                    if w == 0x157c:
                        k = self.filhos(f, g)
                        corpo = k[0x1388][0]
                        self.definicoes[self.atributos(corpo)[0]] = self.texto(k[0x157e][0]), self.entidades(corpo)
        self.cena = self.entidades(self.itens(*raiz[0x1f6])[0][1:])

    def itens(self, a, b):
        r = []
        while a < b:
            if a + 6 > b:
                return []
            t, n = struct.unpack_from('<HI', self.d, a)
            if not t or a + 6 + n > b:
                return []
            r.append((t, a + 6, a + 6 + n))
            a += 6 + n
        return r

    def filhos(self, a, b):
        r = defaultdict(list)
        for t, x, y in self.itens(a, b):
            r[t].append((x, y))
        return r

    def inteiro(self, x):
        return int.from_bytes(self.d[x[0]:x[1]], 'little')

    def reais(self, x):
        return np.frombuffer(self.d[x[0]:x[1]], '<f8')

    def texto(self, x):
        return self.d[x[0]:x[1]].decode()

    def ident(self, k):
        return self.inteiro(self.filhos(*k[0x5dc][0])[0x5de][0])

    def atributos(self, no):
        k = self.filhos(*self.filhos(*no)[0x7d0][0])
        return self.ident(k), self.inteiro(k[0x7d1][0]) if k[0x7d1] else None

    def procurar(self, no, alvo):
        for t, a, b in self.itens(*no):
            if t == alvo:
                return a, b
            r = self.procurar((a, b), alvo)
            if r:
                return r

    def entidades(self, no):
        k = self.filhos(*no)
        lista = lambda t: [x[1:] for x in self.itens(*k[t][0])] if k[t] else []
        vertices, arestas, faces, copias = {}, {}, [], []
        for x in lista(0x1389):
            q = self.filhos(*x)
            vertices[self.ident(q)] = self.reais(q[0x9c5][0])
        for x in lista(0x138a):
            q = self.filhos(*x)
            arestas[self.atributos(x)[0]] = self.inteiro(q[0xbb9][0]), self.inteiro(q[0xbba][0])
        for x in lista(0x138b):
            q = self.filhos(*x)
            aneis = []
            for _, a, b in self.itens(*q[0xdae][0]):
                for _, c, e in self.itens(a, b):
                    anel = []
                    for t, f, g in self.itens(c, e):
                        if t == 0xfa0:
                            uso = self.filhos(f, g)
                            anel.append(arestas[self.inteiro(uso[0xfa1][0])][0 if not self.inteiro(uso[0xfa2][0]) else 1])
                    aneis.append(anel)
            mapas = {}
            tex = self.procurar(x, 0x2710)
            for lado, t in enumerate((0x2711, 0x2712)):
                m = tex and self.procurar(tex, t)
                if m:
                    m = self.filhos(*self.procurar(m, 0x2713))
                    mapas[lado] = self.inteiro(m[0x2714][0]), self.reais(m[0x2715][0]).reshape(3, 3), self.reais(m[0x2716][0])
            faces.append(dict(normal=self.reais(q[0xdad][0])[:3], aneis=aneis, mapas=mapas,
                              mat=(self.atributos(x)[1], self.inteiro(q[0xdaf][0]) if q[0xdaf] else None)))
        soltas = [self.filhos(*x)[0x1964][0] for x in lista(0x138d)]
        for x in lista(0x138c) + soltas:
            q = self.filhos(*x)
            m = self.reais(q[0x1966][0])
            copias.append((self.inteiro(q[0x1967][0]), self.atributos(x)[1], m[:9].reshape(3, 3).T / m[12], m[9:12] / m[12]))
        return vertices, faces, copias

    def imagem(self, nome):
        """Cor, tamanho da repetição em polegadas e imagem de um material."""
        xml = self.arquivos[f'materials/{nome}/material.xml'].decode()
        cor = tuple(int(re.search(f'color{c}="(\\d+)"', xml)[1]) for c in ('Red', 'Green', 'Blue'))
        tam = re.search(r'<mat:texture [^>]*xScale="([^"]+)" yScale="([^"]+)"', xml)
        if not tam:
            return cor, None, None
        arq = re.search(r'path="\./([^"]+)"', xml)[1]
        return cor, np.array(tam.groups(), float), Image.open(io.BytesIO(self.arquivos[f'materials/{nome}/{arq}'])).convert('RGBA')


def base(n):
    n = n / np.linalg.norm(n)
    a = np.array([1., 0, 0]) if abs(n[2]) > .9999 else np.cross([0, 0, 1.], n)
    a /= np.linalg.norm(a)
    return a, np.cross(n, a)


def triangular(face, vertices):
    n = face['normal']
    a, b = base(n)
    aneis = [np.array([vertices[i] for i in anel]) for anel in face['aneis']]
    planos = [np.c_[p @ a, p @ b] for p in aneis]
    fora = int(np.argmax([Polygon(p).area for p in planos]))
    pol = shapely.make_valid(Polygon(planos[fora], [p for i, p in enumerate(planos) if i != fora]))
    if pol.area < 1e-3:
        return np.zeros((0, 3, 3))
    nivel = float(np.mean(aneis[fora] @ n))
    tri = [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(pol).geoms]
    return np.array([t @ np.array([a, b]) + n * nivel for t in tri])


def coordenadas(p, face, lado, tamanho):
    modo, m, direcao = face['mapas'].get(lado, (0, None, None))
    a, b = base(direcao if modo & 2 else face['normal'])
    q = np.stack([p @ a, p @ b, np.ones(p.shape[:-1])], -1)
    if modo:
        q = q @ np.linalg.inv(m)
    return q[..., :2] / q[..., 2:] / tamanho


def achatar(skp):
    """Percorre os grupos e devolve (caminho, material, triângulos em metros, uv, normal)."""
    imagens = {n: skp.imagem(n) for n in skp.materiais.values() if not n.startswith('Google')}
    pecas = []
    def percorrer(grupo, giro, origem, herdado, caminho):
        vertices, faces, copias = grupo
        for f in faces:
            lado = 0 if f['mat'][0] or herdado or not f['mat'][1] else 1
            nome = skp.materiais.get(f['mat'][lado] or herdado)
            if nome and nome.startswith('Google'):
                continue                       # fotos de satélite do terreno
            t = triangular(f, vertices)
            if not len(t):
                continue
            tam = imagens[nome][1] if nome else None
            uv = coordenadas(t, f, lado, tam) if tam is not None else None
            p = (t @ giro + origem) * METRO
            n = f['normal'] @ np.linalg.inv(giro).T * (-1 if lado else 1)
            pecas.append((caminho, nome, p, uv, n / np.linalg.norm(n)))
        for ref, mat, m, d in copias:
            nome, filho = skp.definicoes[ref]
            percorrer(filho, m @ giro, d @ giro + origem, mat or herdado, caminho + (nome,))
    percorrer(skp.cena, np.eye(3), np.zeros(3), None, ())
    return pecas, imagens


def cortar(pol, eixo, limite):
    """Divide um polígono de linhas (x,y,z,u,v) no plano pol[:,eixo]=limite."""
    a, b = [], []
    for p, q in zip(pol, np.roll(pol, -1, 0)):
        dp, dq = p[eixo] - limite, q[eixo] - limite
        if dp <= 0: a.append(p)
        if dp >= 0: b.append(p)
        if dp * dq < 0:
            m = p + (q - p) * dp / (dp - dq)
            a.append(m); b.append(m)
    return [np.array(x) for x in (a, b) if len(x) > 2]


def fatiar(pols, eixo, passo, folga):
    prontos = []
    while pols:
        p = pols.pop()
        lo, hi = p[:, eixo].min() / passo, p[:, eixo].max() / passo
        k = np.floor(lo + folga) + 1
        if hi <= k + folga:
            prontos.append(p)
        else:
            pols += cortar(p, eixo, k * passo)
    return prontos


def madeira(lado=256):
    """Tabuleiro: 3 m de comprimento por 6,9 m de largura, com passeios nas laterais."""
    rng = np.random.default_rng(1914)
    im = np.zeros((lado, lado * 2, 3))
    y, x = np.mgrid[:lado, :lado * 2]
    tabua = y * 13 // lado
    im[:] = np.array([126, 104, 82])
    im += (rng.normal(0, 9, 13)[tabua] + rng.normal(0, 5, (lado, 1)) + rng.normal(0, 3.5, (lado, lado * 2)))[..., None]
    im[(y * 13 % lado) < 13] *= .52
    trilho = np.exp(-(((np.abs(x / (lado * 2) - .5) - .115) / .035) ** 2))
    im *= (1 - .17 * trilho)[..., None]        # marcas dos pneus
    lateral = np.abs(x / (lado * 2) - .5)
    passeio = lateral > .31
    im[passeio] = im[passeio] * .55 + np.array([172, 160, 140]) * .45
    im[np.abs(lateral - .31) < .008] = (70, 62, 54)
    return Image.fromarray(im.clip(0, 255).astype('u1')).convert('RGBA')


def abrir_tela(im):
    """A tela miúda do guarda-corpo borra no mipmap e tapa a vista. Ficam só as barras."""
    a = im.getchannel('A').point(lambda v: 255 if v > 128 else 0)
    barras = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel('A'), barras))
    return im


def montar_atlas(imagens):
    """Prateleiras com margem repetida, para o mipmap não puxar a cor da vizinha."""
    margem, escala = 6, 1.
    ordem = sorted(imagens, key=lambda n: -imagens[n].height)
    while True:
        x = y = alto = 0; lugar = {}
        for n in ordem:
            w, h = (max(16, round(v * escala)) for v in imagens[n].size)
            if n == 'tabuleiro': w, h = imagens[n].size
            if x + w + 2 * margem > ATLAS[0]:
                x, y, alto = 0, y + alto, 0
            lugar[n] = x + margem, y + margem, w, h
            x += w + 2 * margem; alto = max(alto, h + 2 * margem)
        if y + alto <= ATLAS[1]:
            break
        escala *= .97
    atlas = np.zeros((ATLAS[1], ATLAS[0], 4), 'u1')
    for n, (x, y, w, h) in lugar.items():
        im = np.asarray(imagens[n].resize((w, h), Image.Resampling.LANCZOS)).copy()
        vazio = im[..., 3] < 128
        if vazio.any():                        # sem franja preta em volta das grades
            im[vazio, :3] = im[~vazio, :3].mean(0)
        atlas[y - margem:y + h + margem, x - margem:x + w + margem] = np.pad(im, ((margem, margem), (margem, margem), (0, 0)), 'edge')
    return Image.fromarray(atlas), lugar


def gerar(entrada, pasta=Path('dados')):
    pecas, imagens = achatar(Skp(entrada))
    fotos = {n: im for n, (_, _, im) in imagens.items() if im is not None}
    fotos = {n: im for n, im in fotos.items() if any(p[1] == n for p in pecas)}
    fotos['Grade lateral top'] = abrir_tela(fotos['Grade lateral top'])
    fotos['tabuleiro'] = madeira()
    atlas, lugar = montar_atlas(fotos)
    partes = [[[], []] for _ in range(3 + TRECHOS)]   # duas metades, peças só de perto e trechos de braçadeiras

    def incluir(parte, pol, nome, n):
        # A luz vem de noroeste, como nos outros modelos do jogo.
        luz = np.clip(.80 + .17 * n[2] - .10 * (n @ np.r_[EIXO, 0]) * -1 - .08 * (n @ np.r_[LADO, 0]), .5, 1.04)
        cor = np.array(CORES[None] if nome is None else (255, 255, 255) if nome in lugar else imagens[nome][0])
        cor = np.rint(np.minimum(255, cor * luz)).astype(int)
        q = pol.copy()
        if nome in lugar:
            x, y, w, h = lugar[nome]
            q[:, 3:] = np.c_[(x + q[:, 3].clip(0, 1) * w) / ATLAS[0], (y + (1 - q[:, 4].clip(0, 1)) * h) / ATLAS[1]]
        for i in range(1, len(q) - 1):
            partes[parte][int(nome in lugar)].extend([*q[j], *cor, 255] for j in (0, i, i + 1))

    metade = lambda x: int(x[:, 0].mean() > VAO / 2)
    paredes, blocos = [], defaultdict(list)
    for caminho, nome, p, uv, n in pecas:
        grupo = caminho[0] if caminho else ''
        if MIUDEZAS & set(caminho):
            continue
        d = p[..., :2] - TORRES[0]
        t = np.concatenate([(d @ EIXO)[..., None], (d @ LADO)[..., None], p[..., 2:] - PISO + COTA - .02,
                            uv if uv is not None else np.zeros(p.shape[:-1] + (2,))], -1)
        s, l = t[..., 0], t[..., 1]
        muro = not caminho and (nome is None or nome.startswith(('BASE TIJOLO', '[Color_00')))
        if muro:
            # O muro do cais fica até onde ele não cruza as ruas do mapa.
            ok = (s.min(1) > -17) & (s.max(1) < VAO + 3) & (np.abs(l).max(1) < 18) & ((s.max(1) < 60) | (np.abs(l).max(1) < 10))
            t = t[ok]
            paredes += [x for x in t if x[:, 2].max() > COTA + .7]
            if not len(t):
                continue
        pols = [x for x in t]
        if nome in lugar:
            prontos = []
            for x in pols:
                x = x.copy()
                # Repetições muito miúdas nem aparecem. Fica uma só.
                fino = np.linalg.norm(np.ptp(x[:, :3], axis=0)) < .5
                x[:, 3:] -= np.floor(x[:, 3:].min(0) + .06)
                prontos += [x] if fino else fatiar(fatiar([x], 3, 1, .06), 4, 1, .06)
            for x in prontos:
                x[:, 3:] -= np.floor(x[:, 3:].min(0) + .06)
            pols = prontos
        n = np.array([n[0], n[1], n[2]])
        for x in pols:
            detalhe = grupo in BRACADEIRAS
            if detalhe:
                incluir(3 + int(np.clip(x[0, 0] / VAO * TRECHOS, 0, TRECHOS - 1)), x, nome, n)
                blocos[round(x[0, 0] / 7.7), x[0, 1] > 0].append(x)
                continue
            miudo = grupo in ('aco001', 'Group#11', 'SUPORTE 01#1') or 'Group#21' in caminho
            incluir(2 if miudo else metade(x), x, nome, n)

    # O tabuleiro da foto de satélite dá lugar a tábuas.
    passos = np.arange(.6, VAO - .6, 3.)
    for s in passos:
        f = min(s + 3, VAO - .6)
        v = (f - s) / 3
        pol = np.array([[s, -3.46, COTA, 0, 0], [f, -3.46, COTA, 0, v], [f, 3.46, COTA, 1, v], [s, 3.46, COTA, 1, 0]])
        incluir(metade(pol), pol, 'tabuleiro', np.array([0, 0, 1.]))
        # A treliça do lado direito fica um pouco mais longe da pista. Uma tábua fecha o vão.
        pol = np.array([[s, 3.46, COTA, .88, 0], [f, 3.46, COTA, .88, v], [f, 3.88, COTA, .94, v], [s, 3.88, COTA, .94, 0]])
        incluir(metade(pol), pol, 'tabuleiro', np.array([0, 0, 1.]))

    # O modelo assenta as torres na rua. As sapatas descem até abaixo da água.
    for s in (0., VAO):
        for l in (-3.55, 3.55):
            caixa = np.array([[s - 1.75, l - 1.6], [s + 1.75, l - 1.6], [s + 1.75, l + 1.6], [s - 1.75, l + 1.6]])
            for i in range(4):
                a, b = caixa[i], caixa[(i + 1) % 4]
                pol = np.array([[*a, FUNDO, 0, 0], [*b, FUNDO, 1, 0], [*b, COTA, 1, 1], [*a, COTA, 0, 1]])
                f = (b - a) / np.linalg.norm(b - a)
                incluir(metade(pol), pol, 'BASE TIJOLO', np.array([f[1], -f[0], 0.]))

    # De longe, cada braçadeira é um bloco um pouco menor, escondido dentro da peça completa.
    for pontos in blocos.values():
        q = np.concatenate(pontos)[:, :3]
        a, b = np.percentile(q, 12, axis=0), np.percentile(q, 88, axis=0)
        for k in range(3):
            for ponta in (a, b):
                i, j = (k + 1) % 3, (k + 2) % 3
                pol = np.zeros((4, 5)); pol[:, k] = ponta[k]
                pol[:, i] = a[i], b[i], b[i], a[i]
                pol[:, j] = a[j], a[j], b[j], b[j]
                n = np.zeros(3); n[k] = 1 if ponta is b else -1
                incluir(metade(pol), pol, '[Color_004]', n)

    tipo = np.dtype([('p', '<f4', 5), ('cor', 'u1', 4)])
    pasta = Path(pasta)
    with (pasta / 'ponte-pensil.bin').open('wb') as f:
        for listas in partes:
            f.write(struct.pack('<3f2I', 0, 0, 0, *map(len, listas)))
            for vs in listas:
                a = np.array(vs, float).reshape(-1, 9)
                v = np.zeros(len(a), tipo)
                v['p'], v['cor'] = a[:, :5], a[:, 5:]
                f.write(v.tobytes())
            print('triângulos', [len(x) // 3 for x in listas])
    atlas.save(pasta / 'ponte-pensil.png', optimize=True)
    return partes, paredes


if __name__ == '__main__':
    gerar(sys.argv[1])
