#!/usr/bin/env python3
"""Basílica do Embaré: pinta a fachada e escreve o modelo, seguindo uma foto de frente.

Uso:
  python3 embare.py            texturas e marcos_3d/basilica-de-santo-antonio-do-embare.json
  python3 compilar_marcos.py   leva o modelo para marcos_gerados.h

Medidas em metros: x para os lados, y para a frente (a fachada fica em y=32), z para cima.
A fachada é simétrica: a textura guarda a metade direita e o lado esquerdo a usa espelhada.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

BASE = Path(__file__).resolve().parent
DADOS = BASE / "dados"
MODELO = BASE / "marcos_3d" / "basilica-de-santo-antonio-do-embare.json"

FRENTE = 32.0
LARGURA, BAIXO, ALTO = 9.6, 0.22, 19.1
OURO, CLARA, MEDIA, ESCURA, FUNDO = (158, 134, 96), (186, 179, 168), (150, 146, 138), (92, 90, 86), (34, 34, 36)
ROSADA = (192, 176, 164)


def fbm(h: int, w: int, rng, escalas) -> np.ndarray:
    """Soma de ruídos suaves, de -1 a 1 aproximadamente. Cada escala é (linhas, colunas, peso)."""
    t = np.zeros((h, w), np.float32)
    for gh, gw, peso in escalas:
        a = Image.fromarray(rng.standard_normal((gh, gw)).astype("float32"))
        t += np.asarray(a.resize((w, h), Image.Resampling.BICUBIC)) * peso
    return t


def ogiva(cx, larg, z0, zs, zt, n=14):
    """Contorno de um arco apontado: base em z0, nascença em zs e ponta em zt."""
    m, h = larg / 2, zt - zs
    r = (h * h + m * m) / larg
    fim = math.atan2(h, r - m)
    dir_ = [(cx + m - r + r * math.cos(a), zs + r * math.sin(a)) for a in (fim * i / n for i in range(n + 1))]
    esq = [(2 * cx - x, z) for x, z in reversed(dir_[:-1])]
    return [(cx + m, z0)] + dir_ + esq + [(cx - m, z0)]


class Tela:
    """Desenha em metros, com o dobro da resolução final."""

    def __init__(self, x0, x1, z0, z1, largura_px, altura_px, cor):
        self.x0, self.z1, self.W, self.H = x0, z1, largura_px * 2, altura_px * 2
        self.sx, self.sz = self.W / (x1 - x0), self.H / (z1 - z0)
        self.im = Image.new("RGB", (self.W, self.H), cor)
        self.d = ImageDraw.Draw(self.im)
        self.tamanho = (largura_px, altura_px)
        self.limpo = Image.new("L", (self.W, self.H), 0)  # vãos: recebem pouca mancha

    def vao(self, c):
        ImageDraw.Draw(self.limpo).polygon(self.pts(c), fill=255)

    def p(self, x, z):
        return ((x - self.x0) * self.sx, (self.z1 - z) * self.sz)

    def pts(self, c):
        return [self.p(x, z) for x, z in c]

    def poli(self, c, cor):
        self.d.polygon(self.pts(c), fill=cor)

    def ret(self, x0, x1, z0, z1, cor):
        self.poli([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], cor)

    def disco(self, x, z, r, cor):
        a, b = self.p(x - r, z + r), self.p(x + r, z - r)
        self.d.ellipse((*a, *b), fill=cor)

    def linha(self, c, larg, cor):
        px = self.pts(c)
        n = max(1, round(larg * self.sx))
        self.d.line(px, fill=cor, width=n, joint="curve")
        for x, y in (px[0], px[-1]):
            self.d.ellipse((x - n / 2, y - n / 2, x + n / 2, y + n / 2), fill=cor)

    def friso(self, c, larg, cor):
        """Moldura saliente: sombra embaixo, corpo e um fio de luz em cima."""
        s = tuple(int(v * .42) for v in cor)
        l = tuple(min(255, int(v * 1.2)) for v in cor)
        self.linha([(x + larg * .28, z - larg * .38) for x, z in c], larg * 1.15, s)
        self.linha(c, larg, cor)
        self.linha([(x - larg * .14, z + larg * .2) for x, z in c], larg * .3, l)

    def sombra(self, z, alt, forca):
        """Sombra que uma saliência deixa logo abaixo da altura z."""
        a = np.zeros((self.H, 1), np.float32)
        zz = self.z1 - np.arange(self.H) / self.sz
        k = np.clip((z - zz) / alt, 0, 1)
        a[:, 0] = np.where(zz <= z, (1 - k) * forca, 0)
        m = Image.fromarray((a * 255).astype("uint8")).resize((self.W, self.H))
        self.im.paste(Image.new("RGB", self.im.size, (24, 23, 24)), (0, 0), m)
        self.d = ImageDraw.Draw(self.im)


def envelhecer(im: Image.Image, z0, z1, sujeira, seco, semente, emenda=False, limpo=None) -> Image.Image:
    """Manchas de tempo: escorridos verticais, limo escuro e poros. Tudo por ruído, sem usar a foto."""
    rng = np.random.default_rng(semente)
    h, w = im.height, im.width
    cor = np.asarray(im, np.float32)
    k = w / 1024
    escorrido = fbm(h, w, rng, [(5, max(4, int(90 * k)), .5), (11, max(4, int(210 * k)), .35), (3, max(3, int(24 * k)), .5)])
    mancha = fbm(h, w, rng, [(9, 6, .5), (26, 16, .4), (80, 48, .3)])
    poro = fbm(h, w, rng, [(h // 3, w // 3, .6), (h // 9, w // 9, .5)])
    zz = np.linspace(z1, z0, h, dtype=np.float32)[:, None]
    base = np.interp(zz, *zip(*sujeira)).astype(np.float32)
    s = np.clip(base + .20 * escorrido + .17 * mancha, 0, .86)
    if limpo is not None:
        s *= 1 - .72 * np.asarray(limpo.resize(im.size), np.float32) / 255
    claro = np.clip(.5 * mancha - .4 * escorrido - .55, 0, .3) * np.interp(zz, *zip(*seco)).astype(np.float32)
    limo = np.array([44, 43, 42], np.float32)
    cor = cor * (1 - s[..., None]) + limo * s[..., None]
    cor += (np.array([206, 203, 196], np.float32) - cor) * claro[..., None]
    cor += poro[..., None] * 5.5
    r = Image.fromarray(np.clip(cor, 0, 255).astype("uint8"))
    if emenda:  # textura que se repete: mistura a borda com o lado oposto
        a = np.asarray(r, np.float32)
        for eixo in (0, 1):
            n = a.shape[eixo]
            t = np.abs(np.linspace(-1, 1, n)) ** 6
            t = t.reshape((-1, 1, 1) if eixo == 0 else (1, -1, 1))
            a = a * (1 - t) + np.roll(a, n // 2, eixo) * t
        r = Image.fromarray(a.astype("uint8"))
    return r


def salvar(im: Image.Image, nome: str) -> None:
    """Grava com 256 cores: um terço do tamanho, sem diferença visível na pedra."""
    im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB").save(DADOS / f"marco-{nome}.png", optimize=True)


def vidro_losangos(t: Tela, contorno, passo, chumbo, vidro):
    """Preenche um vão com a treliça de losangos dos vitrais altos."""
    m = Image.new("L", t.im.size, 0)
    ImageDraw.Draw(m).polygon(t.pts(contorno), fill=255)
    cam = Image.new("RGB", t.im.size, chumbo)
    d = ImageDraw.Draw(cam)
    xs, zs = [x for x, _ in contorno], [z for _, z in contorno]
    linhas = int((max(zs) - min(zs)) / passo) + 2
    for j in range(linhas):
        for i in range(int((max(xs) - min(xs)) / passo) + 3):
            x = min(xs) + (i + (j % 2) * .5 - .5) * passo
            z = min(zs) + j * passo
            a = passo * .36
            d.polygon(t.pts([(x - a, z - a * .8), (x + a, z - a * .8), (x, z + a * 1.05)]), fill=vidro)
    t.im.paste(cam, (0, 0), m)
    t.d = ImageDraw.Draw(t.im)


def pintar_frente() -> None:
    t = Tela(0, LARGURA, BAIXO, ALTO, 1024, 2048, CLARA)
    # Panos: parte de baixo clara, faixa rosada das arcadas e parte de cima escurecida.
    t.ret(0, 9.6, 8.55, 10.75, ROSADA)
    t.ret(0, 9.6, 11, 19.1, MEDIA)
    # Fiadas quase invisíveis do reboco que imita pedra.
    for z in np.arange(.9, 19, .62):
        t.linha([(0, z), (9.6, z)], .012, tuple(int(v * .86) for v in (CLARA if z < 11 else MEDIA)))

    # --- Porta e portal: a ogiva funda, com quatro voltas de moldura.
    for larg, zt, cor in ((6.5, 9.05, MEDIA), (6.0, 8.75, ESCURA), (5.75, 8.6, CLARA), (5.0, 8.2, (120, 112, 100)), (4.6, 7.95, CLARA), (4.0, 7.6, ESCURA), (3.8, 7.45, OURO), (3.3, 7.15, (112, 106, 98)), (3.05, 7.0, CLARA)):
        t.poli(ogiva(0, larg, 1.6, 5.35, zt), cor)
    # Folhagem esculpida na volta larga do arco.
    for larg, zt, r in ((5.4, 8.42, .085), (4.32, 7.8, .06)):
        c = ogiva(0, larg, 5.35, 5.35, zt, 26)
        for i, (x, z) in enumerate(c[1:-1]):
            t.disco(x + .03, z - .04, r, (70, 65, 58))
            t.disco(x, z, r * .8, (176, 158, 128) if i % 2 else (150, 134, 108))
    # Colunas dos lados da porta, da base até a nascença.
    for x in (1.62, 2.0, 2.72, 3.05):
        t.ret(x - .13, x + .17, 1.6, 5.35, (70, 66, 60))
        t.ret(x - .11, x + .11, 1.6, 5.35, OURO if x > 1.7 else CLARA)
        t.ret(x - .06, x - .01, 1.6, 5.35, (206, 192, 164))
        t.ret(x - .17, x + .17, 5.12, 5.4, CLARA)
        t.ret(x - .16, x + .16, 1.6, 1.85, CLARA)
    # Nicho com santo.
    t.poli(ogiva(2.36, .46, 1.9, 4.5, 4.95), (66, 62, 58))
    # Tímpano: relevo de figuras e, abaixo, a fileira de arquinhos.
    t.poli(ogiva(0, 2.75, 4.0, 5.3, 6.85), (176, 168, 152))
    for x, alt in ((1.12, .55), (.86, .82), (.6, 1.02), (.33, 1.12), (0, 1.32)):  # figuras lado a lado, a maior no meio
        l = .3 if x else .42
        for desloc, cor in ((.05, (96, 90, 80)), (0, (204, 196, 180))):
            t.poli([(x - l / 2 + desloc, 5.24), (x + l / 2 + desloc, 5.24), (x + l * .36 + desloc, 5.24 + alt * .72), (x - l * .36 + desloc, 5.24 + alt * .72)], cor)
            t.disco(x + desloc, 5.24 + alt * .84, l * .27, cor)
        for q in (-.07, .06):
            t.linha([(x + q, 5.28), (x + q * .6, 5.24 + alt * .6)], .02, (140, 132, 118))
    t.disco(0, 6.36, .2, (128, 118, 98)); t.disco(0, 6.35, .12, (214, 206, 190))
    t.friso([(-1.4, 5.15), (1.4, 5.15)], .07, CLARA)
    for i in range(6):
        x = -1.15 + i * .46
        t.poli(ogiva(x, .4, 4.2, 4.6, 5.0), (98, 92, 84)); t.poli(ogiva(x - .02, .3, 4.2, 4.58, 4.9), (182, 174, 158))
    t.friso([(-1.4, 4.1), (1.4, 4.1)], .12, CLARA)
    # Vão da porta aberta: escuro, com o arco de dentro.
    t.ret(-1.28, 1.28, BAIXO, 4.0, (74, 68, 60))
    t.poli(ogiva(0, 2.36, BAIXO, 2.7, 3.9), (14, 12, 12))
    for x in (.5, .8):
        t.linha([(x, .4), (x, 2.8)], .03, (30, 23, 18))

    # --- Vão lateral de baixo: ogiva cega, rosácea pequena e duas lancetas.
    cx = 6.4
    for larg, zt, cor in ((3.25, 8.05, (96, 91, 84)), (3.1, 7.95, CLARA), (2.72, 7.65, OURO), (2.5, 7.48, (100, 94, 86)), (2.38, 7.4, (190, 184, 174))):
        t.poli(ogiva(cx, larg, 1.55, 5.6, zt), cor)
    for lado in (-1, 1):
        for dx in (1.36, 1.16):
            t.ret(cx + lado * dx - .07, cx + lado * dx + .07, 1.6, 5.5, OURO)
            t.ret(cx + lado * dx - .04, cx + lado * dx, 1.6, 5.5, (196, 174, 134))
        t.ret(cx + lado * 1.26 - .24, cx + lado * 1.26 + .24, 5.45, 5.72, CLARA)
    t.disco(cx + .03, 6.0, .72, (92, 87, 80)); t.disco(cx, 6.05, .7, CLARA); t.disco(cx, 6.05, .56, (44, 45, 48))
    for i in range(6):
        a = math.pi / 6 + i * math.pi / 3
        t.disco(cx + .33 * math.cos(a), 6.05 + .33 * math.sin(a), .2, (186, 178, 162))
        t.disco(cx + .33 * math.cos(a), 6.05 + .33 * math.sin(a), .14, (52, 56, 62))
    t.disco(cx, 6.05, .15, (186, 178, 162)); t.disco(cx, 6.05, .08, (60, 64, 70))
    for x in (cx - .5, cx + .5):
        t.friso(ogiva(x, .96, 3.1, 3.2, 4.22)[1:-1], .1, OURO)
        t.poli(ogiva(x, .8, 1.6, 3.2, 4.05), OURO); t.poli(ogiva(x, .66, 1.68, 3.2, 3.92), (40, 44, 50))
        for k in range(13):
            for q in (-1, 0, 1):
                t.ret(x + q * .2 - .075, x + q * .2 + .075, 1.75 + k * .125, 1.83 + k * .125, ((92, 104, 118), (78, 88, 100), (116, 122, 126))[(k * 2 + q) % 3])
        for q in (-.11, .11):
            t.linha([(x + q, 1.68), (x + q, 3.3)], .045, (182, 164, 128))
        for q in (-.17, .17):
            t.disco(x + q, 3.36, .13, (182, 164, 128)); t.disco(x + q, 3.36, .08, (52, 58, 66))
        t.disco(x, 3.62, .12, (182, 164, 128)); t.disco(x, 3.62, .075, (52, 58, 66))
    t.friso([(cx - 1.3, 1.55), (cx + 1.3, 1.55)], .12, CLARA)

    # --- Faixa das arcadas e quadrifólios.
    for z, e in ((8.62, .1), (10.72, .14)):
        t.friso([(0, z), (9.6, z)], e, ROSADA)
    for x, janela in [(v, k) for v, k in ((.0, 0), (.62, 0), (1.24, 1), (1.86, 0), (2.48, 1), (3.05, 0))] + [(5.0, 0), (5.94, 1), (6.86, 1), (7.8, 0)]:
        larg = .5 if x < 4 else .74
        t.poli(ogiva(x, larg + .14, 8.95, 9.75, 10.5), OURO)
        t.poli(ogiva(x, larg, 8.95, 9.75, 10.4), (48, 48, 52) if janela else (170, 154, 144))
        if janela:
            for k in range(6):
                t.ret(x - larg / 2 + .05, x + larg / 2 - .05, 9.02 + k * .14, 9.09 + k * .14, (118, 112, 106))
    for x in np.arange(4.95, 8.0, .24):  # caneluras miúdas sob a faixa
        t.ret(x, x + .1, 8.12, 8.5, (150, 139, 130))
    for x in (4.0, 8.85):  # pedestais com quadrifólio
        t.ret(x - .62, x + .62, 8.7, 10.6, ROSADA)
        t.friso([(x - .5, 8.95), (x + .5, 8.95), (x + .5, 10.35), (x - .5, 10.35), (x - .5, 8.95)], .06, ROSADA)
        for a in range(4):
            px, pz = x + .2 * math.cos(a * math.pi / 2), 9.65 + .2 * math.sin(a * math.pi / 2)
            t.disco(px + .02, pz - .03, .2, (112, 100, 92)); t.disco(px, pz, .175, (208, 192, 178)); t.disco(px, pz, .1, (142, 126, 116))
        t.disco(x, 9.65, .1, (208, 192, 178))

    # --- Contrafortes: painel apontado e estreito em cada um.
    for x in (4.0, 8.85):
        t.ret(x - .66, x + .66, 1.9, 8.55, (164, 160, 152))
        t.poli(ogiva(x, .74, 2.2, 7.1, 8.0), (108, 105, 100)); t.poli(ogiva(x - .03, .6, 2.3, 7.08, 7.88), (184, 179, 170))
        t.ret(x - .66, x + .66, 11.5, 19.1, (158, 155, 148))
    t.ret(3.2, 9.6, BAIXO, 1.55, (158, 153, 144)); t.ret(1.5, 3.2, BAIXO, 1.55, (170, 164, 154))

    # --- Rosácea grande.
    zc, R = 14.75, 2.42
    t.friso(ogiva(0, 6.05, 13.4, 14.4, 18.55)[1:-1], .2, MEDIA)
    t.poli(ogiva(0, 5.7, 11.6, 14.4, 18.3), (122, 118, 111))
    for x in (0, .62, 1.24, 1.86, 2.46):  # lancetas claras debaixo da rosácea
        zt = 13.05 - .75 * math.sqrt(max(0, 1 - (x / 2.6) ** 2)) + (.35 if x > 1.8 else 0)
        t.poli(ogiva(x, .56, 11.62, zt - .5, zt + .1), OURO); t.poli(ogiva(x, .42, 11.68, zt - .52, zt - .02), (204, 201, 194))
    t.disco(.06, zc - .08, R + .14, (58, 56, 54)); t.disco(0, zc, R + .08, OURO); t.disco(0, zc, R - .08, (96, 88, 74))
    vidro = (168, 174, 180)
    for i in range(20):  # coroa de óculos
        a = math.pi / 20 + i * math.pi / 10
        x, z = (R - .32) * math.cos(a), zc + (R - .32) * math.sin(a)
        t.disco(x, z, .29, OURO); t.disco(x, z, .19, vidro)
    t.disco(0, zc, R - .58, OURO)
    for i in range(10):  # dez pétalas de vidro leitoso
        a = math.pi / 2 + i * math.pi / 5
        u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        q = lambda r, s: (u[0] * r + n[0] * s, zc + u[1] * r + n[1] * s)
        c = [q(.5, 0), q(.72, .13), q(1.3, .31), q(1.6, .33), q(1.76, .2), q(1.82, 0), q(1.76, -.2), q(1.6, -.33), q(1.3, -.31), q(.72, -.13)]
        t.poli(c, (80, 74, 64)); t.poli([(x * .985 - .015, zc + (z - zc) * .985 + .015) for x, z in c], (158, 166, 176) if i % 2 else (178, 182, 184))
        b = a + math.pi / 10
        t.linha([(.42 * math.cos(b), zc + .42 * math.sin(b)), (1.95 * math.cos(b), zc + 1.95 * math.sin(b))], .1, OURO)
    t.disco(0, zc, .46, OURO); t.disco(0, zc, .33, (186, 188, 186))

    # --- Vitral alto da lateral: três lancetas de losangos e a flor de quatro pétalas.
    t.friso(ogiva(cx, 3.6, 13.6, 14.9, 18.45)[1:-1], .2, ESCURA)
    t.poli(ogiva(cx, 3.36, 11.55, 14.9, 18.25), (118, 106, 86)); t.poli(ogiva(cx, 3.14, 11.6, 14.9, 18.05), (96, 90, 80))
    for x in (cx - 1.03, cx, cx + 1.03):
        t.poli(ogiva(x, 1.0, 11.6, 14.9, 15.95), OURO)
        vidro_losangos(t, ogiva(x, .84, 11.68, 14.9, 15.8), .27, (150, 124, 104) if x != cx else (112, 98, 86), (226, 208, 194) if x != cx else (78, 78, 80))
    for a in (45, 135, 225, 315):
        a = math.radians(a)
        x, z = cx + .43 * math.cos(a), 16.75 + .43 * math.sin(a)
        t.disco(x, z, .43, OURO)
    for a in (45, 135, 225, 315):
        a = math.radians(a)
        t.disco(cx + .45 * math.cos(a), 16.75 + .45 * math.sin(a), .31, (190, 192, 190))
    t.disco(cx, 16.75, .13, OURO)
    # Frisos de arquinhos sob a cornija.
    for x in np.arange(.13, 9.6, .3):
        if abs(x - 4) > .7 and abs(x - 8.85) > .7:
            t.poli(ogiva(x, .22, 18.35, 18.62, 18.85), (74, 71, 67))
    t.friso([(0, 18.95), (9.6, 18.95)], .14, MEDIA)

    t.vao([(R * math.cos(i * math.pi / 24), zc + R * math.sin(i * math.pi / 24)) for i in range(48)])
    t.vao(ogiva(0, 5.2, 11.6, 12.4, 13.2)); t.vao(ogiva(cx, 3.14, 11.6, 14.9, 18.05)); t.vao(ogiva(0, 2.36, BAIXO, 2.7, 3.9))
    for x in (cx - .5, cx + .5):
        t.vao(ogiva(x, .8, 1.6, 3.2, 4.05))
    for z, alt, f in ((19.1, .9, .5), (11.0, .5, .45), (8.55, .35, .3)):
        t.sombra(z, alt, f)
    im = envelhecer(t.im.resize(t.tamanho, Image.Resampling.LANCZOS), BAIXO, ALTO,
                    [(0, .42), (1.4, .26), (3, .10), (8, .12), (8.6, .16), (10.7, .14), (11, .55), (11.9, .30), (15, .30), (18, .40), (19.1, .62)],
                    [(0, .3), (10, .5), (12, 1), (19, 1)], 242, limpo=t.limpo)
    salvar(im, "embare-frente")


def pintar_pedra() -> None:
    t = Tela(0, 5, 0, 5, 512, 512, (150, 146, 138))
    for j in range(10):
        t.linha([(0, j * .5), (5, j * .5)], .015, (124, 120, 113))
    im = envelhecer(t.im.resize(t.tamanho, Image.Resampling.LANCZOS), 0, 5, [(0, .32), (5, .32)], [(0, .8), (5, .8)], 243, True)
    salvar(im, "embare-pedra")
    # Telhado das torres: placas escuras com limo.
    t = Tela(0, 3, 0, 3, 256, 256, (70, 68, 66))
    for j in range(12):
        t.linha([(0, j * .25), (3, j * .25)], .02, (46, 45, 45))
        for i in range(12):
            t.linha([((i + (j % 2) * .5) * .25, j * .25), ((i + (j % 2) * .5) * .25, j * .25 + .25)], .012, (54, 53, 52))
    im = envelhecer(t.im.resize(t.tamanho, Image.Resampling.LANCZOS), 0, 3, [(0, .2), (3, .2)], [(0, .2), (3, .2)], 244, True)
    salvar(im, "embare-telha")


def pintar_torre() -> None:
    """Face da torre, com a janela de tribuna; e a galeria baixa com venezianas."""
    t = Tela(-1.45, 1.45, 21.1, 26.4, 256, 468, (128, 124, 117))
    t.friso(ogiva(0, 1.5, 22.6, 24, 25.3)[1:-1], .13, (140, 135, 126))
    t.poli(ogiva(0, 1.2, 22.4, 24, 25.0), (150, 134, 104)); t.poli(ogiva(0, 1.0, 22.5, 24, 24.85), (40, 41, 44))
    for x in (-.18, .18):
        t.linha([(x, 22.5), (x, 24.1)], .07, (164, 150, 122))
    t.linha([(-.5, 23.3), (.5, 23.3)], .06, (164, 150, 122))
    t.disco(0, 24.3, .2, (164, 150, 122)); t.disco(0, 24.3, .12, (48, 50, 54))
    for i in range(6):
        t.ret(-.68 + i * .24, -.55 + i * .24, 21.5, 22.2, (176, 168, 152))
    for x in (-1.2, 1.2):
        t.poli(ogiva(x, .3, 21.6, 25.2, 25.8), (92, 89, 84))
    im = envelhecer(t.im.resize(t.tamanho, Image.Resampling.LANCZOS), 21.1, 26.4, [(21, .42), (24, .34), (26.4, .5)], [(21, .6), (27, .6)], 245)
    salvar(im, "embare-torre")
    # Galeria: 4,6 m de largura, com arquinhos cegos e duas venezianas.
    t = Tela(-2.3, 2.3, 19.1, 21.1, 512, 224, (132, 128, 120))
    for i in range(6):
        x = -1.9 + i * .76
        t.poli(ogiva(x, .68, 19.35, 20.35, 20.95), (72, 69, 65)); t.poli(ogiva(x - .02, .54, 19.35, 20.32, 20.82), (120, 116, 108))
        if i in (2, 3):
            t.ret(x - .25, x + .25, 19.45, 20.3, (40, 40, 42))
            for k in range(5):
                t.ret(x - .22, x + .22, 19.52 + k * .15, 19.59 + k * .15, (96, 92, 87))
    t.friso([(-2.3, 21.02), (2.3, 21.02)], .1, (140, 135, 126))
    im = envelhecer(t.im.resize(t.tamanho, Image.Resampling.LANCZOS), 19.1, 21.1, [(19.1, .42), (21.1, .5)], [(19, .5), (22, .5)], 246)
    salvar(im, "embare-galeria")


def pintar_janela() -> None:
    """Janela ogival da nave, com os cantos da cor da pedra em volta."""
    t = Tela(0, 2, 0, 4.4, 256, 512, (112, 109, 103))
    t.poli(ogiva(1, 1.8, 0, 2.7, 4.3), (74, 71, 67)); t.poli(ogiva(1, 1.62, .12, 2.7, 4.15), (142, 136, 125)); t.poli(ogiva(1, 1.36, .24, 2.7, 3.95), (42, 45, 50))
    for k in range(22):
        for i in range(6):
            t.ret(.36 + i * .215, .54 + i * .215, .3 + k * .12, .39 + k * .12, ((84, 94, 104), (98, 96, 88), (72, 80, 90))[(k + i * 2) % 3])
    t.linha([(1, .24), (1, 3)], .09, (150, 140, 122))
    for x in (.7, 1.3):
        t.disco(x, 3.0, .26, (150, 140, 122)); t.disco(x, 3.0, .17, (70, 78, 88))
    t.disco(1, 3.45, .27, (150, 140, 122)); t.disco(1, 3.45, .18, (92, 98, 102))
    salvar(envelhecer(t.im.resize(t.tamanho, Image.Resampling.LANCZOS), 0, 4.4, [(0, .2), (4.4, .2)], [(0, .4), (5, .4)], 247), "embare-janela")


# ---------------------------------------------------------------- modelo

LIMO, PEDRA, CANTO = "#4a4845", "#8d8982", "#6d6a65"
pecas: list[dict] = []


def bloco(x, y, z, l, w, h, cor=PEDRA, luz=1.0, **k):
    pecas.append(dict(tipo="bloco", x=round(x, 3), y=round(y, 3), z=round(z, 3), l=l, w=w, h=round(h, 3), cor=cor, luz_frente=luz, **k))


def painel(tex, a, b, z0, z1, off=0.0, luz=1.0, **k):
    pecas.append(dict(tipo="painel", tex=tex, a=list(a), b=list(b), z0=z0, z1=z1, off=off, luz=luz, **k))


def ramo(a, b, r, cor=CANTO, lados=6, r1=None, perto=False):
    p = dict(tipo="ramo", a=[round(v, 3) for v in a], b=[round(v, 3) for v in b], r0=r, r1=r if r1 is None else r1, cor=cor, lados=lados)
    if perto:
        p["somente_perto"] = True
    pecas.append(p)


def cone(x, y, z0, z1, r0, r1=0.0, lados=8, tex="embare_telha", u=3.0, v=3.0, luz=1.0, cor=LIMO):
    pecas.append(dict(tipo="cilindro", x=x, y=y, z0=z0, z1=z1, r0=r0, r1=r1, lados=lados, tex=tex, u_rep=u, v_rep=v, luz=luz, cor=cor))


def frente(x0, x1, z0, z1, y, luz=1.0):
    """Pedaço da fachada pintada no plano y. O lado esquerdo usa a pintura espelhada."""
    v = lambda z: round((ALTO - z) / (ALTO - BAIXO), 5)
    for a, b in ((max(0, x0), x1), (-x1, -max(0, x0))) if x0 >= 0 else ((0, x1), (-x1, 0)):
        painel("embare_frente", (a, y), (b, y), z0, z1, luz=luz, u0=round(abs(a) / LARGURA, 5), u1=round(abs(b) / LARGURA, 5), v0=v(z0), v1=v(z1))


def arco(cx, larg, zs, zt, y, r, cor, n=9, lados=6):
    """Tubo de pedra que acompanha a ogiva, para a moldura ter volume de verdade."""
    c = ogiva(cx, larg, zs, zs, zt, n)[1:-1]
    for (x0, z0), (x1, z1) in zip(c, c[1:]):
        ramo((x0, y, z0), (x1, y, z1), r, cor, lados)


def pinaculo(x, y, z, r, alto, cruz=True):
    cone(x, y, z, z + alto, r, u=1, v=1)
    if cruz:
        t = z + alto
        ramo((x, y, t - .1), (x, y, t + .42), .05, LIMO)
        ramo((x - .15, y, t + .2), (x + .15, y, t + .2), .045, LIMO, 4, perto=True)


def fachada() -> None:
    bloco(0, 0, .02, 23, 71, .2, "#a9a49a", .94)
    for i in range(3):
        bloco(0, 33.75 - .3 * i, .22 + .12 * i, 9 - .8 * i, 2.7 - .6 * i, .12, "#a39e94")
    bloco(0, 29.5, .22, 19.18, 4.98, 18.88)
    frente(0, LARGURA, BAIXO, ALTO, FRENTE)
    for lado in (-1, 1):
        a, b = ((9.6, FRENTE), (9.6, 27)) if lado > 0 else ((-9.6, 27), (-9.6, FRENTE))
        pecas.append(dict(tipo="fachada", a=list(a), b=list(b), z0=.22, z1=19.1, tex_parede="embare_pedra", escala_uv=5, luz=.92 if lado > 0 else .86,
                          friso=dict(z0=10.75, z1=11.15, saliencia=.3, cor=LIMO)))

    # Contrafortes: saltam da parede e recuam a cada andar, com capa inclinada.
    for x in (4.0, 8.85):
        x0, x1 = x - .66, min(x + .66, LARGURA)
        m, l = (x0 + x1) / 2, x1 - x0
        for s in (-1, 1):
            bloco(s * m, 32.45, .22, l + .34, .9, 1.5, "#7d7972")      # sapata
            bloco(s * m, 32.4, 1.72, l + .2, .8, .16, "#a09b91")
            bloco(s * m, 32.3, 1.88, l, .6, 6.67, "#87837b")            # corpo de baixo
            bloco(s * m, 32.38, 8.45, l + .22, .8, .16, "#5d5a55")
            bloco(s * m, 32.3, 8.61, l, .6, 2.14, "#a5968b")            # pedestal rosado
            bloco(s * m, 32.4, 10.75, l + .3, .86, .3, "#8f867d")
            bloco(s * m, 32.17, 11.3, l - .1, .36, 7.6, "#716e68")      # corpo de cima
        frente(x0, x1, 1.88, 8.55, 32.605)
        frente(x0, x1, 8.61, 10.75, 32.605)
        frente(x0 + .05, x1 - .05, 11.3, 18.9, 32.355)
        frente(x0 - .15, x1 + (.15 if x < 8 else 0), BAIXO, 1.55, 32.905)
    # Cornijas de ponta a ponta. A do meio é a mais funda e tem a capa coberta de limo.
    bloco(0, 32.2, 10.95, 19.5, .75, .2, "#7b756d")
    bloco(0, 32.15, 11.15, 19.3, .6, .22, LIMO)
    bloco(0, 32.05, 18.82, 19.3, .45, .14, CANTO)
    bloco(0, 32.12, 18.96, 19.7, .75, .22, LIMO)

    # Portal: três voltas saltadas, colunas e os dois santos.
    for larg, zt, y, r, cor in ((6.3, 8.95, 32.42, .17, "#8f8a81"), (5.55, 8.5, 32.28, .11, "#a59a86"), (4.3, 7.78, 32.16, .1, "#b0a894"), (3.2, 7.08, 32.08, .08, "#b6b0a2")):
        arco(0, larg, 5.35, zt, y, r, cor, 11)
        for s in (-1, 1):
            ramo((s * larg / 2, y, 1.55), (s * larg / 2, y, 5.35), r * .92, cor, 8)
            bloco(s * larg / 2, y, 5.2, r * 3.4, r * 3.2, .26, "#b5afa2")
            bloco(s * larg / 2, y, 1.4, r * 3.4, r * 3.2, .26, "#9f998e")
    for s in (-1, 1):
        bloco(s * 2.35, 32.3, .22, 1.95, .62, 1.2, "#98938a")
        frente(1.4, 3.3, BAIXO, 1.42, 32.615) if s > 0 else None
        x = s * 2.4                                                    # santo sobre a mísula
        for z0, z1, r0, r1 in ((1.95, 2.25, .1, .2), (2.25, 3.2, .2, .15), (3.2, 3.48, .15, .19), (3.48, 3.6, .19, .06), (3.6, 3.74, .08, .115), (3.74, 3.9, .115, .05)):
            ramo((x, 32.34, z0), (x, 32.34, z1), r0, "#bdb7a9", 8, r1)
        ramo((x - .19, 32.36, 3.42), (x - .04, 32.54, 3.12), .055, "#b1ab9d", 5)
        ramo((x + .19, 32.36, 3.42), (x + .04, 32.54, 3.12), .055, "#b1ab9d", 5)
        cone(x, 32.32, 4.35, 5.1, .27, lados=6, u=1, v=1, tex="embare_pedra")
        bloco(x, 32.3, 4.2, .5, .5, .16, "#a7a194")
    ramo((0, 32.45, 8.9), (0, 32.45, 9.7), .1, "#8f8a81", 6, .05)       # florão na ponta do arco
    bloco(0, 32.45, 9.35, .5, .16, .14, "#9a958b")

    # Molduras dos vãos laterais e da rosácea.
    for s in (-1, 1):
        arco(s * 6.4, 3.15, 5.6, 7.98, 32.1, .12, "#8c877d", 8)
        arco(s * 6.4, 3.62, 14.9, 18.45, 32.1, .13, CANTO, 8)
        for q in (-1, 1):
            ramo((s * 6.4 + q * 1.42, 32.08, 1.6), (s * 6.4 + q * 1.42, 32.08, 5.6), .1, "#9c8c6e", 6)
            ramo((s * 6.4 + q * 1.81, 32.08, 11.4), (s * 6.4 + q * 1.81, 32.08, 14.9), .1, CANTO, 6)
        bloco(s * 6.4, 32.12, 1.42, 3.5, .34, .18, "#9a958b")
    arco(0, 6.0, 14.4, 18.5, 32.1, .13, CANTO, 10)
    c = [(2.52 * math.cos(i * math.pi / 14), 14.75 + 2.52 * math.sin(i * math.pi / 14)) for i in range(29)]
    for (x0, z0), (x1, z1) in zip(c, c[1:]):
        ramo((x0, 32.06, z0), (x1, 32.06, z1), .11, "#8f7d5c", 6)


def galeria() -> None:
    """Andar baixo com venezianas e a grade de flores-de-lis entre as torres."""
    for cx, larg, y in ((-6.0, 5.4, 31.7), (0, 6.6, 31.6), (6.0, 5.4, 31.7)):
        bloco(cx, y - 1.6, 19.18, larg, 3.2, 1.92, CANTO)
        painel("embare_galeria", (cx - larg / 2, y), (cx + larg / 2, y), 19.18, 21.1, .02)
        bloco(cx, y - .1, 21.1, larg + .16, .5, .16, LIMO)
    n = 17
    for i in range(n):
        x = -3.1 + 6.2 * i / (n - 1)
        ramo((x, 31.5, 21.2), (x, 31.5, 22.1 if i % 2 else 21.85), .07, LIMO, 4, .05)
        cone(x, 31.5, 22.0 if i % 2 else 21.8, 22.5 if i % 2 else 22.15, .13, lados=4, u=1, v=1)
        if i:
            m = x - 3.1 / (n - 1)
            ramo((x - 6.2 / (n - 1), 31.5, 21.35), (m, 31.5, 21.72), .045, LIMO, 4, perto=True)
            ramo((m, 31.5, 21.72), (x, 31.5, 21.35), .045, LIMO, 4, perto=True)
    bloco(0, 31.5, 21.78, 6.4, .12, .1, LIMO)
    # Pináculos redondos dos cantos, apoiados nos contrafortes.
    for s in (-1, 1):
        for x in (3.75, 9.0):
            cone(s * x, 31.55, 19.18, 21.5, .52, .5, tex="embare_pedra", u=1, v=.5)
            cone(s * x, 31.55, 21.5, 21.66, .62, .62, tex="embare_telha", u=1, v=.2)
            pinaculo(s * x, 31.55, 21.66, .55, .95)


def torres() -> None:
    for s in (-1, 1):
        cx, cy = s * 5.95, 29.7
        bloco(cx, cy, 21.1, 2.9, 2.9, 5.3, CANTO)
        for a, b in (((-1.45, 1.46), (1.45, 1.46)), ((1.46, 1.45), (1.46, -1.45)), ((1.45, -1.46), (-1.45, -1.46)), ((-1.46, -1.45), (-1.46, 1.45))):
            luz = 1.0 if a[1] > 0 and b[1] > 0 else .88
            painel("embare_torre", (cx + a[0], cy + a[1]), (cx + b[0], cy + b[1]), 21.1, 26.4, .01, luz)
        bloco(cx, cy, 26.4, 3.2, 3.2, .16, LIMO)
        # Agulha de oito lados, com uma empena em cada face.
        cone(cx, cy, 26.5, 36.3, 1.62, .05, u=4, v=4)
        for gx, gy, larg, prof in ((0, 1.3, 1.7, .7), (0, -1.3, 1.7, .7), (1.3, 0, .7, 1.7), (-1.3, 0, .7, 1.7)):
            pecas.append(dict(tipo="telhado", forma="gable", x0=cx + gx - prof / 2 if gx else cx - larg / 2, x1=cx + gx + prof / 2 if gx else cx + larg / 2,
                              y0=cy + gy - larg / 2 if gx else cy + gy - prof / 2, y1=cy + gy + larg / 2 if gx else cy + gy + prof / 2,
                              z0=26.5, z1=28.4, cor=LIMO, luz=1.0) if not gx else
                         dict(tipo="telhado", forma="piramide", x0=cx + gx - .4, x1=cx + gx + .4, y0=cy - .85, y1=cy + .85, z0=26.5, z1=28.4, cor=LIMO, luz=1.0))
        ramo((cx, cy, 36.2), (cx, cy, 37.5), .07, LIMO, 6, .04)
        ramo((cx - .32, cy, 37.05), (cx + .32, cy, 37.05), .06, LIMO, 4)
        ramo((cx, cy - .32, 37.05), (cx, cy + .32, 37.05), .06, LIMO, 4)
        # Quatro torrinhas de oito lados nos cantos.
        for dx in (-1.78, 1.78):
            for dy in (-1.78, 1.78):
                x, y = cx + dx, cy + dy
                cone(x, y, 21.1, 25.5, .52, .52, tex="embare_pedra", u=1, v=1)
                cone(x, y, 25.5, 25.85, .54, .8, tex="embare_telha", u=1, v=.3)
                pinaculo(x, y, 25.85, .8, .55, False)
                pinaculo(x, y, 26.2, .46, 2.1)


def corpo(antigas: list[dict]) -> None:
    """Nave, transepto e abside do modelo anterior, que a foto não mostra, com a mesma pedra da frente."""
    troca = {"janela_gotica": "embare_janela", "#4b535c": "#484745", "#8a867c": CANTO, "#6f6c65": "#5e5b56", "#b3ad9f": "#7c7871", "#c4bfb0": "#8a857c", "#c8c2b2": "#6a6761", "#5c5a55": "#4b4946"}

    def y1(p):
        if p["tipo"] == "ramo":
            return max(p["a"][1], p["b"][1])
        if p["tipo"] in ("painel", "fachada"):
            return max(p["a"][1], p["b"][1])
        return p["y1"] if p["tipo"] == "telhado" else p["y"] + p["w"] / 2

    def pintar(o):
        if isinstance(o, dict):
            r = {k: pintar(v) for k, v in o.items()}
            if r.get("tex_parede") == "pedra_gotica":
                r["tex_parede"] = "embare_pedra"
            return r
        return [pintar(v) for v in o] if isinstance(o, list) else troca.get(o, o) if isinstance(o, str) else o

    for p in antigas:
        if y1(p) <= 27.6:
            p = pintar(p)
            if p["tipo"] == "ramo":
                p["somente_perto"] = True
            pecas.append(p)


def main() -> None:
    antiga = MODELO.parent / "versoes" / MODELO.stem / "antiga.json"
    spec = json.loads(MODELO.read_text(encoding="utf-8"))
    if not antiga.exists():  # o modelo anterior continua disponível no editor de monumentos
        antiga.parent.mkdir(parents=True, exist_ok=True)
        antiga.write_text(json.dumps({"titulo": "Antiga", "pecas": spec["pecas"], "colisao": spec["colisao"]}, ensure_ascii=False), encoding="utf-8")
    anteriores = json.loads(antiga.read_text(encoding="utf-8"))["pecas"]
    pintar_frente(); pintar_pedra(); pintar_torre(); pintar_janela()
    fachada(); galeria(); torres(); corpo(anteriores)
    spec["pecas"] = pecas
    MODELO.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(anteriores), "->", len(pecas), "peças")


if __name__ == "__main__":
    main()
