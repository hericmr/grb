#!/usr/bin/env python3
"""Os números dos canais 1 a 7, no jardim da orla.

Esculturas de fibra de 1,5 m por 1,1 m (medidas da Prefeitura, 30/12/2020), pintadas por artistas de Santos:
1 Daniel Drosh; 2 Ivy Gabrielli e Afonsoul; 3 Camila Bernardo; 4 Arzerra; 5 Nane Anders; 6 Igana Grellet; 7 Renato Tija.
A pintura é refeita aqui por desenho, simplificada, olhando as fotos da pessoa (5, 6 e 7) e as da Prefeitura (1 a 4).
Nenhuma foto entra como textura. O lado de cada canal vem das fotos; o ponto exato, a espessura e as costas são estimados.

Uso: python3 numeros_canais.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw
from shapely import affinity, get_parts
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from eixo_orla import mundo
from lugares_lote1 import malha, ret, salvar
from lugares_lote3 import grava
from malha_util import Malha, orelhas, rgb

LARGO, ALTO, FUNDO = 1.5 / .83, 1.5, .34  # o que a textura cobre (ver malhaM) e a espessura
E = 1000  # pontos por metro no desenho grande


# ---------------------------------------------------------------- formas
def arco(cx, cz, rx, rz, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def curva(*p, n=16):
    """Bézier de qualquer grau."""
    p = np.array(p, float); r = []
    for t in np.linspace(0, 1, n + 1):
        q = p
        while len(q) > 1: q = q[:-1] * (1 - t) + q[1:] * t
        r.append(tuple(q[0]))
    return r


def traco(pontos, largura):
    return LineString(pontos).buffer(largura / 2, cap_style="flat", join_style="mitre")


def formas():
    dois = unary_union([traco(arco(0, 1.0, .37, .34, 176, -28, 26) + [(-.34, .22)], .32), box(-.55, 0, .55, .31)]).intersection(box(-.55, 0, .55, 1.5))
    tres = affinity.scale(unary_union([traco(arco(0, 1.09, .26, .26, 172, -82), .30), traco(arco(0, .41, .26, .26, 82, -172), .30), box(-.12, .66, .08, .84)]), 1.32, 1, origin=(0, 0))
    cinco = unary_union([box(-.48, 1.2, .48, 1.5), box(-.48, .76, -.18, 1.5), traco(arco(-.04, .47, .42, .32, 128, -148, 28), .30)]).intersection(box(-.55, 0, .55, 1.5))
    anel = affinity.scale(Polygon(arco(0, 0, 1, 1, 0, 360, 36)), .52, .47, origin=(0, 0))
    seis = unary_union([affinity.translate(anel, .03, .47), traco(curva((-.32, .42), (-.40, .95), (-.18, 1.40), (.34, 1.34)), .31)]).difference(affinity.translate(affinity.scale(anel, .37, .52, origin=(0, 0)), .03, .46))
    return {
        1: Polygon([(-.55, 0), (.55, 0), (.55, .32), (.24, .32), (.24, 1.5), (-.14, 1.5), (-.46, 1.27), (-.46, .98), (-.20, 1.03), (-.20, .32), (-.55, .32)]),
        2: dois, 3: tres,
        4: Polygon([(.10, 0), (.42, 0), (.42, .32), (.55, .32), (.55, .62), (.42, .62), (.42, 1.5), (-.02, 1.5), (-.55, .62), (-.55, .32), (.10, .32)], [[(.10, .62), (.10, 1.14), (-.19, .62)]]),
        5: cinco, 6: seis,
        7: Polygon([(-.55, 1.5), (.55, 1.5), (.55, 1.16), (-.10, 0), (-.53, 0), (.145, 1.19), (-.55, 1.19)])}


# ---------------------------------------------------------------- desenho
class Tela:
    """Desenho em metros: x para a direita, z para cima, com o número centrado em x = 0."""

    def __init__(self, fundo):
        self.im = Image.new("RGB", (int(LARGO * E), int(ALTO * E)), fundo); self.d = ImageDraw.Draw(self.im)

    def p(self, q):
        return [((x + LARGO / 2) * E, (ALTO - z) * E) for x, z in q]

    def area(self, q, cor):
        self.d.polygon(self.p(q), fill=cor)

    def linha(self, q, cor, w):
        q = self.p(q); self.d.line(q, fill=cor, width=max(1, int(w * E)), joint="curve"); r = w * E / 2
        for x, y in (q[0], q[-1]): self.d.ellipse((x - r, y - r, x + r, y + r), fill=cor)

    def bola(self, x, z, r, cor, rz=None):
        self.area(arco(x, z, r, rz or r, 0, 360, 40), cor)

    def degrade(self, faixas):
        """Cores por altura, de cima para baixo: [(z, cor), ...]."""
        z = np.linspace(ALTO, 0, self.im.height); o = sorted(faixas); a = np.stack([np.interp(z, [f[0] for f in o], [rgb(f[1])[k] for f in o]) for k in range(3)], -1)
        self.im.paste(Image.fromarray(np.repeat(a[:, None], self.im.width, 1).astype("uint8")))

    def fina(self, a, b, w0, w1, cor, dobra=0.):
        """Pincelada que afina, com barriga lateral."""
        (x0, z0), (x1, z1) = a, b; nx, nz = -(z1 - z0), x1 - x0; k = math.hypot(nx, nz) or 1; nx, nz = nx / k, nz / k; m = ((x0 + x1) / 2 + nx * dobra, (z0 + z1) / 2 + nz * dobra); c = curva(a, m, b); n = len(c) - 1
        self.area([(x + nx * (w0 + (w1 - w0) * i / n) / 2, z + nz * (w0 + (w1 - w0) * i / n) / 2) for i, (x, z) in enumerate(c)] + [(x - nx * (w0 + (w1 - w0) * i / n) / 2, z - nz * (w0 + (w1 - w0) * i / n) / 2) for i, (x, z) in reversed(list(enumerate(c)))], cor)

    def folha(self, x, z, ang, tam, larg, cor, veio=None, borda=None):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); f = lambda u, v: (x + u * c - v * s, z + u * s + v * c)
        lado = [(tam * t, larg * math.sin(math.pi * t ** .8)) for t in np.linspace(0, 1, 14)]; q = [f(u, v) for u, v in lado] + [f(u, -v) for u, v in lado[::-1]]; self.area(q, cor)
        if borda: self.linha(q, borda, .008)
        if veio:
            self.linha([f(0, 0), f(tam * .95, 0)], veio, .007)
            for t in (.3, .5, .7): self.linha([f(tam * t, 0), f(tam * (t + .13), larg * .6)], veio, .005); self.linha([f(tam * t, 0), f(tam * (t + .13), -larg * .6)], veio, .005)

    def espiral(self, x, z, r, cor, w, ang=0, voltas=1.4, lado=1):
        self.linha([(x + r * (1 - t) * math.cos(math.radians(ang) + lado * t * voltas * math.tau), z + r * (1 - t) * math.sin(math.radians(ang) + lado * t * voltas * math.tau)) for t in np.linspace(0, .92, 40)], cor, w)

    def flor(self, x, z, n, r, larg, cor, miolo, rm, ang=0, claro=None):
        for i in range(n):
            a = ang + 360 * i / n; self.folha(x, z, a, r, larg, cor)
            if claro: self.folha(x, z, a, r * .7, larg * .45, claro)
        self.bola(x, z, rm, miolo)

    def grava(self, nome):
        im = np.array(self.im.resize((512, 512), Image.LANCZOS)); grava(Image.fromarray(np.roll(im, -256, 1)), nome)


def pinta1():
    g = random.Random(1); t = Tela("#2f8a4a"); t.degrade([(1.5, "#f08a1c"), (1.22, "#f5b52a"), (1.08, "#5fa352"), (.8, "#7fb2b8"), (.45, "#2b7a44"), (0, "#1d2a22")])
    for i in range(9): t.linha(arco(g.uniform(-.2, .3), 1.5 + g.uniform(-.1, .1), .10 + i * .035, .07 + i * .025, 180, 360), g.choice(("#d9531c", "#ffd34a", "#c9421a")), .014)
    for x, z, r, l, a in ((-.02, .98, .13, 1, 200), (.13, 1.08, .09, -1, 20), (.08, .74, .08, 1, 90), (-.33, 1.15, .08, 1, 0)): t.espiral(x, z, r, "#135c2c", .040, a, 1.3, l); t.espiral(x, z, r, "#3fce5c", .024, a, 1.3, l)
    # Folha recortada, lírio vermelho e a flor rosa da ponta.
    for i in range(9): a = 262 + (i - 4) * 30; t.folha(-.06, .76, a, .25 - abs(i - 4) * .022, .034, "#0f5a2a"); t.folha(-.06, .76, a, .22 - abs(i - 4) * .022, .022, "#33c358")
    for i in range(6): a = 90 + 60 * i; t.folha(.15, .70, a, .24, .052, "#7d1016"); t.folha(.15, .70, a, .21, .036, "#d8261f"); t.folha(.15, .70, a, .15, .018, "#ffd23c")
    t.flor(-.19, 1.17, 12, .155, .030, "#e2327c", "#f7c531", .042, 0, "#ff8fbb")
    # Base com os anéis da mureta e as folhas que saem por eles.
    t.area([(-.9, 0), (.9, 0), (.9, .32), (-.9, .32)], "#15181a"); t.area([(-.2, .32), (.24, .32), (.24, .50), (-.2, .50)], "#15181a")
    B = "#d9d6c8"
    for z0, z1 in ((0, .03), (.29, .33)): t.area([(-.9, z0), (.9, z0), (.9, z1), (-.9, z1)], B)
    for x in np.arange(-.44, .5, .22): t.linha(arco(x, .16, .09, .10, 0, 360, 30), B, .024); t.linha([(x + .11, .03), (x + .11, .30)], B, .020)
    for x, z in ((-.13, .42), (.02, .41), (.16, .42)): t.linha(arco(x, z, .06, .06, 0, 360, 24), B, .017)
    for x, z, a in ((-.44, .12, 70), (-.25, .16, 100), (.0, .10, 60), (.05, .24, 170), (.38, .22, 160), (.24, .20, 30), (-.02, .34, 80)): t.folha(x, z, a, .17, .045, "#157a34"); t.folha(x, z, a, .14, .028, "#4bd367", "#157a34")
    t.grava("nm-r-canal-1")


def pinta2():
    t = Tela("#e8893c"); t.degrade([(1.5, "#f0a052"), (.72, "#e27a34"), (.62, "#d2402f"), (0, "#c92f33")]); g = random.Random(2)
    for i in range(16): z = 1.06 + i * .027; t.linha([(x, z + .035 * math.sin(x * 13 + i * .7) + .02 * math.sin(x * 27 + i)) for x in np.linspace(-.55, .16, 40)], "#f7cf95", .006)
    for i in range(8): t.linha([(.30 + i * .03 + .03 * math.sin(z * 11 + i), z) for z in np.linspace(.75, 1.35, 24)], "#f3bd7d", .005)
    # Placas do chão vermelho.
    for x in np.arange(-.6, .7, .15):
        for k, z in enumerate((.04, .17, .30, .43, .56)): c = x + (k % 2) * .075; t.linha([(c + .085 * math.cos(math.radians(a)), z + .075 * math.sin(math.radians(a))) for a in (30, 90, 150, 210)], "#8e1c24", .007)
    # Sereia que sobe: cauda, corpo, braço erguido e rosto de perfil.
    C, S, L = "#6f6a5a", "#4c493f", "#a39c86"
    t.area(curva((.30, .86), (.20, .62), (.02, .50), (-.22, .40), (-.46, .20), (-.52, .02)) + curva((-.30, .02), (-.22, .22), (.02, .34), (.24, .52), (.40, .78)), "#8d8670")
    for i in range(12):
        for j in range(5):
            u = i / 12; x = .30 - .62 * u + (j - 2) * .035 * (1 - .3 * u); z = .80 - .50 * u - (j - 2) * .038 * (1 - .3 * u); t.linha(arco(x, z, .022, .022, 150, 330, 8), S, .005)
    for x1, z1, d in ((.02, .06, .05), (.16, .13, .04), (.30, .10, -.03), (-.08, .02, -.03)): t.fina((-.34, .20), (x1, z1), .10, .02, "#c3b899", d); t.fina((-.33, .19), (x1, z1), .02, .006, "#8d8670", d)
    t.area(curva((.24, 1.20), (.36, 1.08), (.24, .98), (.42, .84), (.38, .74)) + curva((.24, .74), (.18, .90), (.16, 1.0), (.17, 1.10), (.20, 1.20)), C)
    t.fina((.24, 1.12), (.40, 1.34), .055, .035, C, .05); t.fina((.20, 1.08), (.15, .84), .050, .030, S, -.05); t.fina((.15, .84), (.33, .80), .034, .024, C, -.02)
    t.bola(.21, 1.27, .055, C, .072); t.area([(.16, 1.32), (.135, 1.27), (.16, 1.25), (.15, 1.23), (.20, 1.20), (.24, 1.24)], C); t.linha([(.165, 1.285), (.19, 1.29)], "#26241f", .008); t.linha([(.155, 1.245), (.18, 1.248)], "#a3392f", .008)
    t.fina((.25, 1.33), (.06, 1.40), .06, .01, "#f7cf95", .03); t.linha(curva((.22, 1.02), (.30, .94), (.36, 1.0)), L, .008); t.linha(curva((.24, 1.16), (.30, 1.06), (.27, .96)), L, .007)
    t.grava("nm-r-canal-2")


def pinta3():
    BE, OC, TE, TI, VI = "#ddd3c0", "#d98a35", "#2b7d7b", "#c4532f", "#6f2a35"; t = Tela(BE)
    t.bola(-.42, 1.18, .26, TI); t.bola(-.26, 1.32, .19, "#2f7f68"); t.bola(-.28, 1.30, .11, "#3f9880"); t.bola(.24, 1.18, .25, OC); t.bola(.47, 1.38, .16, "#c96b48"); t.bola(.44, .92, .11, VI)
    t.area([(-.9, .80), (.10, .82), (.30, .72), (.9, .74), (.9, .30), (.2, .2), (-.9, .42)], TE); t.bola(.52, .34, .24, TI)
    # Listras pretas e claras embaixo e no encontro das duas curvas.
    t.area([(-.9, 0), (.26, 0), (.36, .16), (.10, .34), (-.30, .22), (-.42, .44), (-.9, .5)], "#17191b")
    for i in range(15): x = -.72 + i * .085; t.linha([(x, .46), (x + .30, -.04)], "#e9e3d5", .030)
    t.area([(-.9, .55), (-.36, .55), (-.47, .20), (-.9, .16)], TE); t.area([(.9, .16), (.40, .16), (.12, .36), (.0, .60), (.9, .70)], TE); t.bola(.47, .33, .21, TI)
    t.area([(-.20, .78), (-.06, .66), (-.24, .58)], "#17191b"); t.linha([(-.20, .74), (-.11, .64)], "#e9e3d5", .016)
    # Garça.
    W, G = "#f6f4ee", "#a9aaa6"; t.fina((-.16, 1.31), (.02, 1.30), .07, .03, W, .01); t.fina((-.10, 1.31), (-.22, 1.44), .075, .01, W, .03); t.fina((-.06, 1.32), (.08, 1.42), .07, .01, W, -.03); t.fina((.0, 1.30), (.09, 1.31), .024, .016, W, -.015); t.fina((.09, 1.31), (.15, 1.30), .012, .003, "#d98a35"); t.linha([(-.16, 1.30), (-.27, 1.24)], G, .008); t.linha([(-.15, 1.29), (-.25, 1.21)], G, .008)
    for i in range(4): t.linha([(-.12 - i * .02, 1.34 + i * .02), (-.17 - i * .015, 1.33 + i * .022)], G, .004)
    # Mulher que mergulha, de cima para baixo.
    P, Q = "#7c3a36", "#a8574a"; t.fina((.43, 1.33), (.30, 1.02), .045, .062, P, .02); t.fina((.45, 1.40), (.42, 1.30), .02, .035, P); t.fina((.40, 1.34), (.31, 1.04), .016, .02, Q, .02)
    t.fina((.32, 1.05), (.20, .86), .085, .070, "#8e2630", .015); t.fina((.21, .88), (.02, .74), .034, .016, P, .02); t.fina((.20, .85), (.0, .69), .034, .016, Q, -.02); t.bola(.165, .825, .034, "#33211f", .042)
    # Tartaruga.
    t.folha(.36, .42, 150, .16, .03, "#5b5b34"); t.folha(.46, .30, -60, .13, .026, "#5b5b34"); t.folha(.36, .30, 215, .13, .026, "#5b5b34"); t.bola(.42, .36, .085, "#4a4a2c", .10); t.bola(.44, .49, .034, "#76743f", .042)
    for x, z in ((.42, .36), (.39, .41), (.45, .41), (.39, .31), (.45, .31)): t.linha(arco(x, z, .026, .028, 0, 360, 6), "#b3a45c", .006)
    t.grava("nm-r-canal-3")


def pinta4():
    g = random.Random(4); t = Tela("#4ab0d6"); Y, O, R, A = "#f6c623", "#ee7a1c", "#c9341d", "#1a5f9c"
    t.area([(.10, .6), (.9, .6), (.9, 1.6), (.10, 1.6)], "#66bfe0"); t.area([(-.9, .9), (-.9, 1.6), (.15, 1.6), (.12, 1.05), (-.30, .75)], "#2f8c3a"); t.area([(.20, 1.02), (.60, 1.12), (.60, 1.6), (.10, 1.6)], "#7ec242")
    for _ in range(150): x, z = g.uniform(-.55, .1), g.uniform(.65, 1.2); t.linha([(x, z), (x + .035, z + .05)], g.choice(("#1f6b2c", "#58b548", "#8fd05a")), .006) if z > .9 + x * .5 else None
    for _ in range(90): t.bola(g.uniform(.24, .44), g.uniform(.64, 1.05), .005, "#2f86b4")
    # Os dois rostos colados, os braços e a perna dobrada, com contorno escuro.
    def corpo(q, w, cor): t.linha(q, "#5b1c18", w + .016); t.linha(q, cor, w)
    t.bola(.02, 1.33, .19, R, .20); t.bola(.0, 1.34, .16, O, .18); t.bola(-.03, 1.36, .10, Y, .14); t.bola(.25, 1.37, .15, "#8a1f1a", .18); t.bola(.25, 1.38, .13, O, .16); t.bola(.28, 1.40, .08, Y, .11)
    t.linha(curva((-.07, 1.40), (-.03, 1.43), (.02, 1.40)), "#5b1c18", .012); t.linha(curva((.18, 1.41), (.23, 1.44), (.28, 1.41)), "#5b1c18", .012); t.linha(curva((.0, 1.40), (.09, 1.34), (.04, 1.31)), "#5b1c18", .010); t.linha(curva((.04, 1.26), (.10, 1.29), (.15, 1.25)), "#b3202c", .024)
    t.area([(.12, .62), (.12, 1.12), (.24, 1.16), (.27, .62)], "#e0566a")
    for i in range(12): t.linha([(.13 + i * .011, .64), (.14 + i * .009, 1.12)], g.choice(("#f58d98", "#a82a44")), .006)
    corpo(curva((-.10, 1.12), (.10, 1.24), (.32, 1.12)), .085, Y); corpo([(.32, 1.12), (.25, .86), (.17, .66)], .075, Y); corpo(curva((.17, .66), (-.05, .56), (-.36, .66)), .075, Y)
    for i in range(5): corpo([(-.36, .66 - i * .004), (-.50 + i * .018, .74 - i * .042)], .018, "#f9d75a")
    for i in range(4): corpo([(.33, 1.24 + i * .045), (.42, 1.28 + i * .05)], .022, "#f9d75a")
    corpo([(-.52, .43), (.18, .43)], .15, O); t.linha([(-.45, .47), (.16, .47)], Y, .055); t.area([(-.36, .50), (.10, .48), (.10, .56), (-.36, .60)], A)
    corpo([(.18, .43), (.22, .10)], .12, O); t.linha([(.19, .42), (.21, .12)], Y, .045); corpo([(.16, .05), (.36, .05)], .07, Y)
    for _ in range(260):
        x, z = g.uniform(-.53, .25), g.uniform(.36, .50); t.bola(x, z, .004, R)
    # Azulejos azuis do lado direito.
    t.area([(.29, .32), (.9, .32), (.9, .62), (.29, .62)], "#9fd8ea"); t.area([(.29, 0), (.9, 0), (.9, .32), (.29, .32)], "#2a7fb8")
    for z in (.33, .42, .52, .61): t.linha([(.29, z), (.62, z)], A, .010)
    for x in (.30, .38, .46, .54): t.linha([(x, .32), (x, .62)], A, .010)
    t.linha([(.35, .95), (.39, 1.02)], A, .009); t.linha([(.39, 1.02), (.34, 1.06)], A, .009); t.linha([(.39, 1.02), (.41, 1.09)], A, .009)
    t.grava("nm-r-canal-4")


def pinta5():
    g = random.Random(5); K = "#1d1a18"; t = Tela("#f0a03c"); t.degrade([(1.5, "#2ea6b8"), (1.22, "#59bcc2"), (1.04, "#f0cf62"), (.80, "#f2b244"), (.55, "#ee8a5c"), (.25, "#ef9a35"), (0, "#f3b548")])
    t.bola(.15, .68, .20, "#ee7f6c", .10); t.bola(-.44, .78, .10, "#c43d62", .06)
    # Menina que espia por cima da barra, com o cabelo solto.
    for i in range(16): z = 1.22 + i * .011; t.linha(curva((.15, 1.34 + i * .004), (-.02, 1.38 - i * .012), (-.12, z), (-.26 - g.uniform(0, .08), z + g.uniform(-.03, .05))), K, .015)
    t.bola(.20, 1.27, .155, K, .165); t.bola(.19, 1.235, .115, "#f3c3a0", .12); t.area(arco(.19, 1.27, .150, .150, 0, 180, 24) + curva((.045, 1.24), (.09, 1.35), (.20, 1.345)) + curva((.20, 1.345), (.30, 1.35), (.335, 1.24)), K)
    for x in (.13, .245): t.bola(x, 1.262, .032, "#fdfdf8", .024); t.bola(x + .008, 1.262, .015, "#3a7a5a"); t.linha(arco(x, 1.262, .034, .028, 20, 160, 10), K, .009); t.bola(x + (-.03 if x < .2 else .04), 1.215, .018, "#e4574f")
    for i in range(10): t.linha(curva((.30, 1.32), (.38, 1.30 - i * .01), (.37, 1.24), (.42 + g.uniform(-.02, .03), 1.20 + g.uniform(0, .05))), K, .009)
    for i in range(4): t.linha([(-.12 + i * .028, 1.20), (-.11 + i * .026, 1.24)], "#f3c3a0", .018)
    # Ramo de folhas.
    t.linha(curva((-.46, .98), (-.40, 1.20), (-.36, 1.44)), K, .010)
    for z, a, k in ((1.04, 30, .13), (1.10, 150, .12), (1.14, 35, .17), (1.22, 145, .13), (1.24, 40, .18), (1.33, 130, .12), (1.36, 80, .11)): t.folha(-.44 + (z - .98) * .18, z, a, k, .028, "#3f9450", K, K)
    # Três pássaros.
    def passaro(x, z, s, corpo, peito, lado=1):
        f = lambda q: [(x + a * s * lado, z + b * s) for a, b in q]
        for q, c in ((curva((-.9, -.8), (-1.0, .2), (-.2, .8), (.5, .5)) + curva((.8, .0), (.5, -.9), (-.3, -1.0)), corpo), (arco(.45, .75, .42, .38, 0, 360, 22), corpo)): t.area(f(q), c); t.linha(f(q + q[:1]), K, .008)
        t.area(f(curva((.75, .2), (.6, -.7), (-.1, -.9), (.2, -.1))), peito); t.area(f([(.82, .86), (1.5, .70), (.82, .62)]), K); t.bola(*f([(.55, .82)])[0], .011, K)
        for i in range(5): t.linha(f(curva((-.7 + i * .17, -.55), (-.5 + i * .16, .0), (-.15 + i * .1, .35))), K, .006)
    passaro(-.37, .83, .115, "#d9b13c", "#f3d873"); passaro(-.10, .70, .125, "#a8623a", "#d99a58"); passaro(.19, .70, .080, "#6c5a34", "#f6cf2e", -1); t.linha([(.23, .62), (.27, .50)], K, .014)
    # Flores e folhagem da curva de baixo.
    for x, z, a, k in ((.32, .72, 60, .13), (.36, .62, 20, .13), (.18, .46, 120, .12), (.30, .40, -30, .15), (.26, .30, 200, .12), (.40, .34, 60, .12), (.20, .56, 70, .10)): t.folha(x, z, a, k, .020, "#4f9a3c", "#2d6a2c")
    t.flor(.34, .50, 6, .115, .030, "#9c1f2c", "#f2c13a", .022, 15); t.flor(.10, .60, 5, .080, .022, "#d6402f", "#7a1a20", .014, 40)
    for x, z, r, c in ((.10, .14, .10, "#d9482c"), (.26, .13, .11, "#c7365a"), (.10, .14, .06, "#f7d66a"), (.36, .22, .07, "#e8632c")): t.espiral(x, z, r, c, .018, 30, 1.6)
    for i in range(34): x, z = g.uniform(-.54, .02), g.uniform(.03, .32); a = g.uniform(40, 140); t.linha(arco(x, z, .001, .001, 0, 10, 1), K, .004); t.folha(x, z, a, g.uniform(.05, .09), .014, g.choice(("#f3c65c", "#e9a53a", "#c98a3a")), K, K)
    t.grava("nm-r-canal-5")


def pinta6():
    g = random.Random(16); t = Tela("#dfdccf"); K = "#17171a"
    # Pinceladas pretas em ziguezague, que seguem a curva do número.
    eixo = curva((-.32, .42), (-.40, .95), (-.18, 1.40), (.34, 1.34), n=11) + [(-.30, .28), (-.16, .12), (.03, .10), (.24, .14), (.40, .32), (.42, .54), (.30, .74), (.06, .84), (-.10, .76)]
    for i, (x, z) in enumerate(eixo):
        # Um "V" por trecho, com uma perna atravessando o número e a outra quase ao longo dele.
        (x0, z0), (x1, z1) = eixo[max(i - 1, 0)], eixo[min(i + 1, len(eixo) - 1)]; a = math.degrees(math.atan2(z1 - z0, x1 - x0)); c, s = math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90)); l = .17; k = 1 if i % 2 else -1; bico = (x + k * l * c, z + k * l * s)
        for giro in (g.uniform(-34, -20), g.uniform(8, 24)): b = math.radians(a + 90 + giro); t.linha([bico, (bico[0] - k * 2.1 * l * math.cos(b), bico[1] - k * 2.1 * l * math.sin(b))], K, g.uniform(.036, .054))
    t.linha([(-.02, .82), (.16, .62), (.27, .28), (.36, .14)], K, .075); t.linha([(-.50, .60), (-.22, .66)], K, .04); t.linha([(-.50, .40), (-.20, .52)], K, .04)
    for x, z in ((-.42, .72), (-.30, 1.10), (.12, 1.38), (.40, .60), (.20, .06), (-.24, .24)): t.bola(x, z, .012, K)
    t.grava("nm-r-canal-6")


def pinta7():
    PR, RX, AZ, VE, RO, OC = "#1e1619", "#5f3a72", "#1c5a80", "#123f48", "#bd4a62", "#cf9d4c"; t = Tela(PR); X = lambda px: (px - 315) / 310; Z = lambda py: (730 - py) / 310
    r = lambda a, b, c, d, cor: t.area([(X(a), Z(b)), (X(c), Z(b)), (X(c), Z(d)), (X(a), Z(d))], cor)
    for a, b, c in ((100, 176, PR), (176, 209, RX), (209, 242, AZ), (242, 274, VE), (274, 307, RO), (307, 340, OC), (340, 371, PR), (371, 404, RX), (404, 437, AZ), (437, 469, VE), (469, 520, RO)): r(a, 255, b, 411, c)
    for z in (281, 330): t.area([(X(209), Z(z - 17)), (X(209), Z(z + 17)), (X(239), Z(z))], OC)
    t.bola(X(404), Z(314), .064, "#e2701f")
    for a, b, c in ((200, 272, OC), (272, 304, AZ), (304, 337, PR), (337, 367, RX), (367, 400, AZ), (400, 432, VE), (432, 520, RO)): r(a, 411, b, 545, c)
    t.area([(X(367), Z(411)), (X(396), Z(429)), (X(367), Z(441))], RX); t.bola(X(308), Z(480), .062, RX)
    for a, b, c in ((537, 574, PR), (570, 608, RX), (603, 641, AZ), (636, 676, VE), (672, 710, RO), (706, 760, OC)): t.area([(X(100), Z(a + 6)), (X(520), Z(a - 6)), (X(520), Z(b - 6)), (X(100), Z(b + 6))], c)
    for x in (226, 259, 291): t.area([(X(x - 16), Z(642)), (X(x + 16), Z(639)), (X(x), Z(670))], OC)
    t.grava("nm-r-canal-7")


# ---------------------------------------------------------------- volume
def sem_furo(g):
    """Corta pelo meio do furo, porque a triangulação só aceita contorno simples."""
    fila, r = [p for p in get_parts(g)], []
    while fila:
        p = fila.pop()
        if p.geom_type != "Polygon" or p.area < 1e-5: continue
        if not p.interiors: r.append(p); continue
        x = p.interiors[0].centroid.x; fila += [*get_parts(p.intersection(box(-9, -9, x, 9))), *get_parts(p.intersection(box(x, -9, 9, 9)))]
    return r


def cor_lado(n, x, z, nx, nz):
    """Cor da espessura, por altura, como nas fotos."""
    mix = lambda a, b, t: tuple(rgb(a) + (rgb(b) - rgb(a)) * min(1, max(0, t)))
    if n == 1: return rgb("#cfccbf") if z < .33 else mix("#3c9a48", "#ef8d22", (z - .8) / .5)
    if n == 2: return mix("#cf3038", "#e88838", (z - .5) / .3)
    if n == 3: return rgb("#2f8583") if z < .75 else mix("#ded5c4", "#cf7a4c", nx * .8)
    if n == 4: return rgb("#2a7fb8") if x > .1 else mix("#e8801e", "#2f8c3a", (z - .6) / .3)
    if n == 5: return mix("#e58a3c", "#d0465a", (z - .1) / .5) if nz < .5 or z > .6 else rgb("#8fc7cf")
    if n == 6: return rgb("#dfdccf")
    return rgb("#8f8d92") if nx < 0 else rgb("#2a2226")


#    (s, v) no eixo da orla; 1: terra em volta do pé; 2: faixa de grama com terra; 0: no piso
LUGAR = {1: (1120, 17.6, 1), 2: (1791.5, 15, 0), 3: (2848.3, 13.6, 1), 4: (3722.3, 13.3, 1), 5: (4453.2, 13.2, 1), 6: (5371, 11.2, 1), 7: (6962.5, 11.5, 2)}


def numero(n, forma):
    globals()[f"pinta{n}"]()
    forma = max(get_parts(forma.buffer(0).simplify(.006)), key=lambda p: p.area); face, lado = Malha(), Malha(); Y = FUNDO / 2
    for p in sem_furo(forma):
        q = list(p.exterior.coords)[:-1]; q = q if p.exterior.is_ccw else q[::-1]
        for a, b, c in orelhas(q): face.tri([(x, 0, z) for x, z in (a, b, c)], "#ffffff", 1)
    for i, anel in enumerate((forma.exterior, *forma.interiors)):
        q = list(anel.coords)
        if anel.is_ccw != (i == 0): q = q[::-1]
        for (x0, z0), (x1, z1) in zip(q, q[1:]):
            k = math.hypot(x1 - x0, z1 - z0) or 1; nx, nz = (z1 - z0) / k, -(x1 - x0) / k; c0, c1 = cor_lado(n, x0, z0, nx, nz), cor_lado(n, x1, z1, nx, nz)
            lado.tri([(x0, -Y, z0), (x1, -Y, z1), (x1, Y, z1), (x0, Y, z0)], [c0, c1, c1, c0], .84 + .16 * nz + .06 * nx)
    s, v, terra = LUGAR[n]; g = random.Random(n)
    mancha = lambda a, b, z, cor: lado.tri([(x * g.uniform(.9, 1.08), y * g.uniform(.88, 1.1), z) for x, y in arco(0, 0, a, b, 0, 360, 18)[:-1]], cor, 1)
    if terra == 2: lado.quad((-2.6, -.52, .05), (2.6, -.52, .05), (2.6, .46, .05), (-2.6, .46, .05), "#5f8a3c", 1)
    mancha(*((.68, .30, .03, "#a59f94") if not terra else (.98, .56, .06, "#7d6047") if terra == 1 else (1.05, .40, .06, "#7d6047")))
    face.salvar(f"canal27_{n}_face"); lado.salvar(f"canal27_{n}_lado")
    for y, luz in ((Y, 1.), (-Y, .88)): malha(f"canal27_{n}_face", 0, y, tex=f"nm_r_canal_{n}", escala_uv=1.5, luz=luz)
    malha(f"canal27_{n}_lado"); ret(-.55, .55, -Y, Y)
    # A frente (+Y) olha para a avenida.
    x, y = (float(k[0]) if np.ndim(k) else float(k) for k in mundo(s, v)); a, b = (np.array([np.ravel(k)[0] for k in mundo(s, v + d)]) for d in (.5, -.5)); d = b - a
    giro = math.degrees(math.atan2(d[1], d[0])) - 90
    salvar(f"numero-do-canal-{n}", titulo=f"Número do canal {n}", centro=[round(x, 2), round(y, 2)], giro_graus=round(giro % 360, 1), raio_visivel=170, raio_colisao=3, distancia_lod=60, sem_arvores=[[0, 0, 1.6]],
           spawn={"pos_local": [1.4, 2.6], "park_local": [0, 9], "foto_frente_local": [-1.2, 3.4], "foto_frente_altura": 1.5, "foto_iso_local": [4, 6], "foto_iso_altura": 3.5})


if __name__ == "__main__":
    for n, f in formas().items(): numero(n, f)
