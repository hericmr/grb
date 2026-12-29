#!/usr/bin/env python3
"""Nono lote: escolas. Complexo Dos Andradas (Aparecida). Mesmo uso de lugares_lote8.py.

python3 lugares_lote9.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from malha_util import Malha, rgb

AZUL, BRANCO, VIDRO, CAIXILHO = "#24598c", "#eceae3", "#2b3840", "#d5d8d6"


# ---------------------------------------------------------------- Peças de escola
def janela(o, x0, x1, z0, z1, y=0., folhas=2, laminas=5, moldura=CAIXILHO):
    """Vitrô basculante: vidro escuro, caixilho e lâminas inclinadas. Face para +Y."""
    f = lambda a, b, c, d, v, cor: o.quad((b, v, c), (a, v, c), (a, v, d), (b, v, d), cor)
    f(x0, x1, z0, z1, y + .01, VIDRO)
    for i in range(folhas + 1): x = x0 + (x1 - x0) * i / folhas; f(max(x0, x - .035), min(x1, x + .035), z0, z1, y + .05, moldura)
    for z in (z0, z1 - .05): f(x0, x1, z, z + .05, y + .05, moldura)
    for k in range(1, laminas):
        z = z0 + (z1 - z0) * k / laminas; o.quad((x1, y + .02, z + .03), (x0, y + .02, z + .03), (x0, y + .12, z - .03), (x1, y + .12, z - .03), "#a9b2b4"); o.quad((x1, y + .12, z - .03), (x0, y + .12, z - .03), (x0, y + .02, z + .03), (x1, y + .02, z + .03), "#6f7a7e")


def fachada(m, a, b, pisos, pe, vao=4.2, cor=AZUL, parede=BRANCO, saliente=.35, viga=.55):
    """Pórtico de concreto pintado: pilares e vigas de cor, com um tipo de vão por andar. A face olha para (-ey, ex)."""
    L = math.dist(a, b); n = max(1, round(L / vao)); v = L / n; o = Malha()
    for i in range(n + 1): x = min(max(i * v, .22), L - .22); cubo(o, x - .22, x + .22, -.05, saliente, 0, pe * len(pisos), cor)
    for k, t in enumerate(pisos):
        z = k * pe; cubo(o, 0, L, -.05, saliente + .04, z + pe - viga, z + pe + (.35 if k == len(pisos) - 1 else 0), cor)
        for i in range(n):
            x0, x1, topo = i * v + .24, (i + 1) * v - .24, z + pe - viga; tt = t[i % len(t)] if isinstance(t, (list, tuple)) else t
            if tt == "aberto": continue
            o.quad((x1, .02, z), (x0, .02, z), (x0, .02, topo), (x1, .02, topo), parede)
            if tt == "vitro": janela(o, x0 + .05, x1 - .05, z + 1.15, topo - .08, .03, 2, 7)
            elif tt == "alta": janela(o, x0 + .05, x1 - .05, topo - .85, topo - .06, .03, 3, 3)
            elif tt == "gradil":
                janela(o, x0 + .3, x1 - .3, z + 1.1, topo - .35, .03, 3, 4); [o.quad((x + .02, .10, z + 1.0), (x - .02, .10, z + 1.0), (x - .02, .10, topo - .25), (x + .02, .10, topo - .25), "#f4f4f0") for x in [x0 + .3 + j * .22 for j in range(int((x1 - x0 - .6) / .22) + 1)]]
            elif tt == "porta":
                c = (x0 + x1) / 2; janela(o, x0 + .06, c - .95, z + .9, topo - .25, .03, 1, 5); janela(o, c + .95, x1 - .06, z + .9, topo - .25, .03, 1, 5); janela(o, c - .9, c + .9, z + 1.05, topo - .25, .03, 2, 4); cubo(o, c - .9, c + .9, .0, .06, z, z + 1.05, "#a9a6a0"); [o.quad((c + .85, .07, z + q), (c - .85, .07, z + q), (c - .85, .07, z + q + .03), (c + .85, .07, z + q + .03), "#7f7d78") for q in [.1 + j * .11 for j in range(8)]]
            elif tt == "cobogo":  # brise de concreto em caixas
                z0 = z + .95; o.quad((x1, .03, z0), (x0, .03, z0), (x0, .03, topo), (x1, .03, topo), "#39474f")
                for j in range(6): x = x0 + (x1 - x0) * j / 5; cubo(o, max(x0, x - .05), min(x1, x + .05), .03, saliente - .04, z0, topo, "#f1efe8")
                for j in range(4): q = z0 + (topo - z0) * j / 3; cubo(o, x0, x1, .03, saliente - .05, q - .045, q + .045, "#e6e3da")
    junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))


def quatro_aguas(m, x0, x1, y0, y1, z, alto, cor="#c9c8c2", aba="#f0efea", platibanda=.35):
    """Telha ondulada em quatro águas, atrás de uma platibanda clara, com cumeeiras marcadas."""
    for a, b, c, d in ((x0 - .1, x1 + .1, y0 - .1, y0 + .16), (x0 - .1, x1 + .1, y1 - .16, y1 + .1), (x0 - .1, x0 + .16, y0, y1), (x1 - .16, x1 + .1, y0, y1)): cubo(m, a, b, c, d, z, z + platibanda, aba, aba)
    x0, x1, y0, y1 = x0 + .16, x1 - .16, y0 + .16, y1 - .16; w = min(x1 - x0, y1 - y0) / 2; z += .08
    A = (x0 + w, (y0 + y1) / 2, z + alto) if x1 - x0 > y1 - y0 else ((x0 + x1) / 2, y0 + w, z + alto); B = (x1 - w, A[1], A[2]) if x1 - x0 > y1 - y0 else (A[0], y1 - w, A[2]); P = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    lados = [(P[0], P[1], B, A), (P[1], P[2], B, B), (P[2], P[3], A, B), (P[3], P[0], A, A)] if x1 - x0 > y1 - y0 else [(P[0], P[1], A, A), (P[1], P[2], B, A), (P[2], P[3], B, B), (P[3], P[0], A, B)]
    for i, (p, q, r, s) in enumerate(lados):
        n = max(1, round(math.dist(p, q) / .9)); mix = lambda u, w_, t: tuple(u[k] + (w_[k] - u[k]) * t for k in range(3))
        for j in range(n): c = tuple(rgb(cor) * (.96 + .05 * (j % 2) + .03 * i)); f = [mix(p, q, j / n), mix(p, q, (j + 1) / n), mix(s, r, (j + 1) / n), mix(s, r, j / n)]; f = f[:3] if f[2] == f[3] else f; m.tri(f, c)
    for p, q in ((P[0], A), (P[3], A if x1 - x0 > y1 - y0 else B), (P[2], B), (P[1], B if x1 - x0 > y1 - y0 else A), (A, B)): tronco(m, p, q, .10, .10, "#dedcd5", 5)


def gradil(m, a, b, h=2.1, cor="#e9ebe8", base=.45, passo=.16):
    """Grade branca sobre mureta, como no portão da escola."""
    L = math.dist(a, b); o = Malha(); n = max(1, round(L / 2.4))
    if base: cubo(o, 0, L, -.09, .09, 0, base, "#b9b4a8", "#c9c4b8")
    for i in range(n + 1): x = L * i / n; cubo(o, x - .05, x + .05, -.05, .05, 0, h + .05, "#8b9a98")
    for z in (base + .08, h): cubo(o, 0, L, -.025, .025, z - .03, z + .03, cor)
    for i in range(1, int(L / passo)):
        x = i * passo
        for y, s in ((.012, 1), (-.012, -1)): q = [(x + .014, y, base), (x - .014, y, base), (x - .014, y, h), (x + .014, y, h)]; o.quad(*(q if s > 0 else q[::-1]), cor)
    junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for i in range(int(L / .7) + 1): circ(a[0] + (b[0] - a[0]) * i * .7 / L, a[1] + (b[1] - a[1]) * i * .7 / L, .24)


def ar(m, x, y, z, giro):
    o = Malha(); cubo(o, -.42, .42, .05, .38, 0, .62, "#eeeeea"); o.torno([(0, .24), (.02, .24), (.03, .0)], "#4a4f50", 0, 0, 10); junta(m, o, x, y, z, giro)


def mesa_refeitorio(m, x, y, giro=0):
    o = Malha(); cubo(o, -1.2, 1.2, -.38, .38, .70, .75, "#efeee8"); [cubo(o, -1.2, 1.2, s * .72 - .15, s * .72 + .15, .42, .46, "#efeee8") for s in (-1, 1)]; [cubo(o, s * .95 - .03, s * .95 + .03, -.75, .75, .0, .06, "#2c4a42") for s in (-1, 1)]; [cubo(o, s * .95 - .03, s * .95 + .03, v - .03, v + .03, 0, .70 if not v else .42, "#2c4a42") for s in (-1, 1) for v in (-.72, 0, .72)]; junta(m, o, x, y, 0, giro)


# ---------------------------------------------------------------- Complexo Dos Andradas
def tex_andradas():
    for nome, L, c in (("escola-andradas", ("UME DOS ANDRADAS",), (36, 89, 140)), ("escola-centro", ("CENTRO EDUCACIONAL", "DOS ANDRADAS"), (34, 82, 70))):
        im = Image.new("RGB", (512, 128), c); d = ImageDraw.Draw(im); d.rectangle((5, 5, 506, 122), outline=(238, 240, 238), width=3)
        for i, t in enumerate(L): texto(d, (256, 64 if len(L) == 1 else 40 + 48 * i), t, 50 if len(L) == 1 else 40, (246, 247, 244), 470)
        grava(im, nome)


def andradas():
    """Complexo escolar Dos Andradas I e II: três blocos azuis e brancos, ginásio de abóbada e o Centro Educacional de 2024."""
    tex_andradas(); centro, giro = [3392.05, 4952.98], 40.; g = random.Random(35); m = Malha()
    prisma_poli(m, [(-46.6, 28.2), (46.8, 25.8), (42.6, -29.6), (24, -47.6), (-37, -47.6), (-46.6, -36)][::-1], 0, .05, "#b7b1a4", "#bdb7aa")
    AX0, AX1, AY0, AY1 = -37.2, -17.7, -34., 25.2
    # Bloco comprido do oeste: dois andares, com o pátio coberto aberto para dentro.
    cubo(m, AX0 + .35, AX1 - .35, AY0 + .35, AY1 - .35, 3.7, 7.6, BRANCO); cubo(m, AX0 + .35, AX1 - 7.5, AY0 + .35, AY1 - .35, 0, 3.7, BRANCO); cubo(m, AX1 - 7.5, AX1 - .35, 5, AY1 - .35, 0, 3.7, BRANCO); cubo(m, AX1 - 7.5, AX1 - .35, AY0 + .35, -26, 0, 3.7, BRANCO)
    m.quad((AX1 - 7.5, -26, 3.69), (AX1 - 7.5, 5, 3.69), (AX1 - .35, 5, 3.69), (AX1 - .35, -26, 3.69), "#cfcdc6"); m.quad((AX1 - 7.48, 5, 0), (AX1 - 7.48, -26, 0), (AX1 - 7.48, -26, 1.4), (AX1 - 7.48, 5, 1.4), "#3a6ea6")
    fachada(m, (AX0 + .35, AY0), (AX0 + .35, AY1), ["porta", "cobogo"], 3.8); fachada(m, (AX1 - .35, AY1), (AX1 - .35, 4.8), ["gradil", "vitro"], 3.8); fachada(m, (AX1 - .35, 4.8), (AX1 - .35, -25.6), ["aberto", "vitro"], 3.8); fachada(m, (AX1 - .35, -25.6), (AX1 - .35, AY0), ["gradil", "vitro"], 3.8)
    cubo(m, AX0, AX1, AY1 - .35, AY1, 0, 7.95, AZUL); cubo(m, AX0, AX1, AY0, AY0 + .35, 0, 7.95, AZUL); quatro_aguas(m, AX0, AX1, AY0, AY1, 7.9, 1.5, "#dcdcd8"); cubo(m, AX0 + 1, AX0 + 5, -18, -13.5, 7.8, 11, AZUL, "#cfcdc6")
    cubo(m, AX0 + 4, AX0 + 7.4, AY1 - .02, AY1 + .03, .1, 7.2, BRANCO); cubo(m, AX0 + 5, AX0 + 6.4, AY1, AY1 + .06, .05, 2.5, "#8f9a9c")
    ret(AX0, AX1 - 7.5, AY0, AY1); ret(AX1 - 7.5, AX1, 4.8, AY1); ret(AX1 - 7.5, AX1, AY0, -25.8); [circ(AX1 - .2, 4.8 - i * 4.34, .3) for i in range(1, 7)]
    for i in range(6): mesa_refeitorio(m, AX1 - 4, -23 + i * 4.9, 90); ret(AX1 - 5, AX1 - 3, -24.2 + i * 4.9, -21.8 + i * 4.9)
    for i in range(9): ar(m, AX0 + .02, -29 + i * 5.9, 4.5, 90)
    # Bloco da frente, com a rampa de entrada.
    FX0, FX1, FY0, FY1 = -11.7, 21., 11.1, 20.3; cubo(m, FX0, FX1, FY0, FY1 - .35, 0, 7.6, BRANCO); fachada(m, (FX0, FY1 - .35), (FX1, FY1 - .35), [["alta", "alta", "alta", "porta", "alta", "vitro", "vitro", "alta"], ["vitro", "vitro", "alta", "vitro", "vitro", "vitro", "vitro", "vitro"]], 3.8); fachada(m, (FX1, FY0), (FX0, FY0), ["alta", "vitro"], 3.8)
    quatro_aguas(m, FX0, FX1, FY0 - .3, FY1, 7.9, 1.0, "#a9a79f"); cubo(m, 3, 6, FY0 + .3, FY0 + 2.6, 7.8, 9.4, AZUL, "#8f8a80"); ret(FX0, FX1, FY0 - .3, FY1)
    # Passarelas brancas entre a frente e o ginásio.
    cubo(m, -11.7, 22, .2, 4.4, 0, 4.4, BRANCO, "#e4e3dd"); fachada(m, (-11.7, 4.4), (22, 4.4), ["alta"], 4.2, saliente=.2, viga=.4); cubo(m, -11.7, -11.3, 4.4, 11, 0, 5.4, BRANCO); cubo(m, 20.6, 21, 4.4, 11, 0, 7.6, BRANCO); cubo(m, 1.5, 3.7, 4.4, 11, 0, 4.4, "#d9d6cd", "#7d776c"); ret(-11.7, 22, .2, 11.1)
    # Bloco do leste: três andares.
    EX0, EX1, EY0, EY1 = 27.4, 38.4, -34.4, 25.; cubo(m, EX0 + .35, EX1 - .35, EY0 + .35, EY1 - .35, 0, 10.2, BRANCO); fachada(m, (EX0 + .35, EY0), (EX0 + .35, EY1), ["gradil", "alta", "alta"], 3.4, 4.6); fachada(m, (EX1 - .35, EY1), (EX1 - .35, EY0), ["alta", "alta", "vitro"], 3.4, 4.6)
    for y0, y1 in ((EY0, EY0 + .35), (EY1 - .35, EY1)): cubo(m, EX0, EX1, y0, y1, 0, 10.55, AZUL)
    quatro_aguas(m, EX0, EX1, EY0, EY1, 10.5, 1.3, "#c3c1b9"); cubo(m, EX0 + 1.2, EX1 - .2, -14, -8, 10.4, 13.4, AZUL, "#b5ab99"); ret(EX0, EX1, EY0, EY1); cubo(m, 22, EX0, -6, -1, 0, 9.4, AZUL, "#8f8a80"); ret(22, EX0, -6, -1)
    # Ginásio: abóbada de telha escura entre empenas azuis.
    GX0, GX1, GY0, GY1 = -11.8, 22.2, -26.5, -3.1; n = 22; H = lambda t: 5.4 + 4.3 * math.sin(math.pi * (.10 + .80 * t)) - 4.3 * math.sin(math.pi * .10)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; y0, y1 = GY0 + (GY1 - GY0) * t0, GY0 + (GY1 - GY0) * t1; z0, z1 = H(t0), H(t1)
        for j in range(12): x0, x1 = GX0 + .4 + (GX1 - GX0 - .8) * j / 12, GX0 + .4 + (GX1 - GX0 - .8) * (j + 1) / 12; m.quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1), tuple(rgb("#6b665f") * (1 + .07 * g.uniform(-1, 1) - .05 * (i % 2))))
        for x0, x1 in ((GX0, GX0 + .4), (GX1 - .4, GX1)):
            m.quad((x0, y0, z0 + .3), (x1, y0, z0 + .3), (x1, y1, z1 + .3), (x0, y1, z1 + .3), "#f1f0eb"); m.quad((x0, y1, 0), (x0, y0, 0), (x0, y0, z0 + .3), (x0, y1, z1 + .3), AZUL); m.quad((x1, y0, 0), (x1, y1, 0), (x1, y1, z1 + .3), (x1, y0, z0 + .3), AZUL)
    fachada(m, (GX1, GY0 + .1), (GX0, GY0 + .1), ["alta"], 5.4, 4.6); m.quad((GX1, GY1, 0), (GX0, GY1, 0), (GX0, GY1, 5.4), (GX1, GY1, 5.4), AZUL); ret(GX0, GX1, GY0, GY1)
    for i in range(6): m.torno([(H(.5) - .1, .22), (H(.5) + .25, .22), (H(.5) + .3, .30), (H(.5) + .45, .0)], "#b9b6ae", GX0 + 4 + i * 5.2, (GY0 + GY1) / 2, 8)
    for i in range(5): y = GY0 + 2.5 + i * 4.6; cubo(m, AX1, GX0, y, y + .4, 4.6, 5.3, AZUL)  # vigas sobre a passagem lateral
    # Centro Educacional: bloco novo voltado para o estacionamento, ao norte.
    NX0, NX1, NY0, NY1 = -13., 21.4, -41., -29.; LIL, LIL2 = "#7f9fd0", "#5f82c0"; cubo(m, NX0, NX1, NY0 + .3, NY1, 0, 7.6, "#dfe3ea"); xm = 2.6; o = Malha(); W = NX1 - NX0
    # Face vista do norte: local x cresce de leste para oeste.
    cubo(o, 0, W, -.35, .12, 6.4, 7.95, LIL2); cubo(o, 0, .6, -.35, .12, 0, 6.4, LIL2); cubo(o, W - .6, W, -.35, .12, 0, 6.4, LIL2); cubo(o, W - 15.6, W - .6, -.35, 0, 0, 6.4, LIL); o.quad((W - 15.6, -.25, 0), (.6, -.25, 0), (.6, -.25, 6.4), (W - 15.6, -.25, 6.4), BRANCO)
    janela(o, W - 13.4, W - 6.6, 4.1, 5.5, .0, 7, 1, "#5f82c0"); janela(o, W - 5.2, W - 1.8, 4.1, 5.5, .0, 3, 1, "#5f82c0")
    for x0, x1 in ((W - 13.4, W - 6.6), (W - 5.2, W - 1.8)):  # cobogós
        cubo(o, x0, x1, 0, .06, 1.0, 3.0, "#eceae3")
        for i in range(int((x1 - x0) / .34)):
            for j in range(6): u, w = x0 + .08 + i * .34, 1.08 + j * .32; o.quad((u + .22, .07, w), (u, .07, w), (u, .07, w + .2), (u + .22, .07, w + .2), "#7d8488")
    for x in (3.2, 6.6, 13.2, 16.4): janela(o, x, x + 1.9, 5.3, 6.1, -.24, 2, 2)
    for x in (3.0, 13.0, 16.2): janela(o, x, x + 2.2, 1.5, 3.0, -.24, 3, 4)
    cubo(o, 7.6, 11, -.25, -.12, 0, 3.6, LIL); cubo(o, 8.3, 10.3, -.13, -.08, .1, 2.6, "#26323a"); cubo(o, 7.2, 11.4, -.2, 2.2, 3.1, 3.2, "#c8d4d8", "#dbe6e8"); [tronco(o, (x, 2.1, 0), (x, 2.1, 3.1), .05, .05, "#e8e8e4", 6) for x in (7.4, 11.2)]; junta(m, o, NX1, NY0, 0, 180)
    for x in (4.6, 5.9): ar(m, NX1 - 8.6 - x, NY0 + .22, 3.4, 180)
    quatro_aguas(m, NX0, NX1, NY0, NY1, 7.9, 1.2, "#e2e1dc"); cubo(m, -4, 6, -32, -29.4, 7.8, 10, LIL2, "#c9c3b4"); ret(NX0, NX1, NY0, NY1); fachada(m, (NX0 + .0, NY0 + .2), (NX0 + .0, NY1), ["cego", "cego"], 3.8, 6, LIL2, LIL, .1)
    painel((-2, -45.06), (-6, -45.06), 1.5, 2.5, "escola_centro", off=.02); cubo(m, -6.05, -1.95, -45.05, -44.99, 1.45, 2.55, "#d9d9d4")
    for a, b in (((-14, -44.9), (4.6, -44.9)), ((9.6, -44.9), (24, -44.9))):  # muro de arrimo do estacionamento
        cubo(m, a[0], b[0], -45.0, -44.8, 0, 1.45, "#8d8a80", "#a09c91"); ret(a[0], b[0], -45.1, -44.7)
        for i in range(int((b[0] - a[0]) / 2.4) + 1): x = min(b[0], a[0] + i * 2.4); tronco(m, (x, -44.9, 1.4), (x, -44.9, 2.7), .03, .03, "#b9bdbc", 5)
        for z in (2.1, 2.68): tronco(m, (a[0], -44.9, z), (b[0], -44.9, z), .02, .02, "#b9bdbc", 4)
    # Entrada: grades, portão aberto, rampa com guarda azul e letreiro.
    for a, b in (((-46.4, 28.0), (.6, 27.15)), ((4.6, 27.05), (42.6, 26.2))): gradil(m, a, b)
    gradil(m, (4.6, 26.9), (4.7, 25.2), base=0); [cubo(m, x - .25, x + .25, 26.9, 27.4, 0, 2.5, BRANCO, AZUL) for x in (.5, 4.7)]
    painel((5.6, 27.2), (11.6, 27.2), .9, 2.0, "escola_andradas", off=.02); cubo(m, 5.55, 11.65, 27.1, 27.19, .85, 2.05, "#dfe2e0")
    for x in (.8, 4.4): cubo(m, x - .1, x + .1, 20.4, 26.4, 0, .95, AZUL, "#3a72ab"); ret(x - .1, x + .1, 20.4, 26.4)
    v = Malha(); [folhagem_baixa(v, g.uniform(5.2, 20), 21 + g.uniform(-.3, .3), g, .6, 10) for _ in range(44)]; cubo(m, 4.9, 20.8, 20.5, 21.5, 0, .22, "#8d867a", "#5b4a38")
    for a, b in (((-46.4, 28), (-46.4, -36)), ((42.6, 26.2), (41.6, -29))):  # muros laterais
        L = math.dist(a, b); o = Malha(); cubo(o, 0, L, -.09, .09, 0, 2.1, "#c3bfb3", "#aaa598"); junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); [circ(a[0] + (b[0] - a[0]) * i * .8 / L, a[1] + (b[1] - a[1]) * i * .8 / L, .3) for i in range(int(L / .8) + 1)]
    # Pátio pintado ao lado do bloco comprido.
    p = Malha(); cubo(p, -43.4, -37.6, -33, 24, 0, .07, "#ffffff", "#ffffff"); p.salvar("andradas_paver"); malha("andradas_paver", tex="concreto", escala_uv=-2.4)
    AZ, LA, VE, AM, VM = "#2f629e", "#ee9a68", "#4f9a72", "#eccb4c", "#cf5a56"
    def pinta(q, c):
        q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; [m.tri([(*q[0], .086), (*q[i], .086), (*q[i + 1], .086)], c) for i in range(1, len(q) - 1)]
    for y, s in ((-24, 1), (-4, -1), (14, 1)):
        X = lambda x: -40.5 + s * (x + 40.5); pinta([(X(-43.4), y - 4), (X(-37.6), y - 1), (X(-40.5), y + 1)], AZ); pinta([(X(-43.4), y - 4), (X(-40.5), y + 1), (X(-43.4), y + 1.6)], LA); pinta([(X(-37.6), y - 1), (X(-37.6), y + 2.4), (X(-40.5), y + 1)], LA); pinta([(X(-40.5), y + 1), (X(-37.6), y + 2.4), (X(-41.4), y + 3.4)], VE)
        for i in range(8): c = (VM, AM, VE, AZ)[i % 4]; x = -42.8 + i * .6; yy = y + 5.2 + .5 * math.sin(i * .8); pinta([(x, yy), (x + .56, yy), (x + .56, yy + .7), (x, yy + .7)], c); pinta([(x, yy + .74), (x + .56, yy + .74), (x + .56, yy + 1.4), (x, yy + 1.4)], (AZ, VM, AM, VE)[i % 4])
    cubo(m, -46.3, -43.6, -33, 24, 0, .10, "#6d4c38", "#64463a")
    for x, y, a in ((-40.4, 6, 30), (-41.6, 8.2, 170), (-3.4, 23.6, 175), (12, 24.2, 90), (-1, -43, 10), (-20.4, -9, 80)): em_pe(g, x, y, a); circ(x, y, .3)
    v.salvar("andradas_canteiro"); malha("andradas_canteiro", somente_perto=True); m.salvar("andradas_escola"); malha("andradas_escola")
    T = [(g.uniform(9, 12), -45.0, -30 + i * 7.4, "jambolao") for i in range(8)] + [(8, -8.5, 24, "inga"), (8, 15.6, 24.4, "inga"), (9, -18.6, -39.6, "inga"), (7, 24.8, -39, "jambolao")]
    plantar([mundo(centro, giro, x, y) for x, y in ((-47, 28.4), (47, 26), (42, -29), (24, -47), (-22, -47), (-22, -36), (-47, -36))], [(h, *mundo(centro, giro, x, y), "fixa:" + e) for h, x, y, e in T]); [circ(x, y, .4) for _, x, y, _ in T]
    P = [mundo(centro, giro, x, y) for x, y in ((-27.5, -4), (4.8, 15.5), (-2.5, 5), (5, -15), (33, -5))]
    salvar("ume-dos-andradas-l-bercario-maternal-jardim-e", id_cartografia="35", titulo="UME Dos Andradas", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=75, distancia_lod=130, excluir_pontos=[[round(x, 2), round(y, 2)] for x, y in P], sem_arvores=[],
           spawn={"pos_local": [2.6, 25.6], "park_local": [0, 32], "foto_frente_local": [6, 40], "foto_frente_altura": 5, "foto_iso_local": [10, 62], "foto_iso_altura": 34})


# ---------------------------------------------------------------- E. E. Prof. Primo Ferreira
def tex_primo():
    im = Image.new("RGB", (1024, 224), (226, 224, 218)); d = ImageDraw.Draw(im); d.rectangle((0, 206, 1024, 224), fill=(170, 166, 158))
    for t, x, y in (("ESCOLA ESTADUAL", 470, 44), ("PROFESSOR", 420, 106), ("PRIMO FERREIRA", 450, 166)): texto(d, (x, y), t, 62, (44, 46, 58), 760)
    grava(im, "primo-muro", 16, 3)
    im = Image.new("RGB", (1024, 224), (232, 190, 74)); d = ImageDraw.Draw(im)
    for k, c in enumerate(((226, 138, 70), (240, 214, 120), (206, 92, 66))): d.polygon([(x, 120 + 34 * k + 26 * math.sin(x / 90 + k)) for x in range(0, 1025, 16)] + [(1024, 224), (0, 224)], fill=c)
    for cx, cy, r in ((150, 62, 40), (470, 50, 26), (820, 66, 44)): d.polygon([(cx + (r if i % 2 == 0 else r * .42) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * .42) * math.cos(i * math.pi / 5)) for i in range(10)], fill=(186, 44, 52))
    grava(im, "primo-mural", 14, 5); im = Image.new("RGB", (512, 64), (240, 242, 238)); texto(ImageDraw.Draw(im), (256, 32), "E E PROF. PRIMO FERREIRA", 40, (138, 158, 146), 490); grava(im, "primo-nome")


def muro(m, a, b, h=2.2, cor="#cfccc2", topo="#a7a398"):
    L = math.dist(a, b); o = Malha(); cubo(o, 0, L, -.10, .10, 0, h, cor, topo); junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for i in range(int(L / .8) + 1): circ(a[0] + (b[0] - a[0]) * i * .8 / L, a[1] + (b[1] - a[1]) * i * .8 / L, .3)


def primo():
    """Escola estadual de três andares: empena branca com o nome, entrada de cobogó e o muro pintado."""
    tex_primo(); centro, giro = [15., 2443.5], 316.2; g = random.Random(21); m = Malha(); PAR, VD, CZ = "#e9ebe7", "#8fb0a0", "#dfe3dc"; X0, X1, Y0, Y1 = -17., -2., -78., 7.
    prisma_poli(m, [(-29, -78), (19, -78), (19, 15.8), (-29, 15.8)], 0, .05, "#a9a59a", "#aeaa9f")
    cubo(m, X0 + .3, X1 - .3, Y0, Y1 - .3, 3.4, 10, PAR); cubo(m, X0 + .3, X1 - .3, Y0, 4.6, 0, 3.4, PAR); cubo(m, X0 + .3, -11.2, 4.6, Y1 - .3, 0, 3.4, PAR); cubo(m, -6.7, X1 - .3, 4.6, Y1 - .3, 0, 3.4, PAR)
    fachada(m, (X0 + .3, Y0), (X0 + .3, Y1), ["gradil", "vitro", "vitro"], 3.35, 4.7, CZ, PAR, .3, .45); fachada(m, (X1 - .3, Y1), (X1 - .3, Y0), ["gradil", "vitro", "vitro"], 3.35, 4.7, CZ, PAR, .3, .45)
    cubo(m, X0, X1, Y1 - .32, Y1, 3.0, 10, PAR); [cubo(m, a, b, Y1 - .32, Y1, 0, 3.0, PAR) for a, b in ((X0, -11.2), (-6.7, X1))]; [cubo(m, a, b, Y1 - .01, Y1 + .015, 0, 1.75, VD) for a, b in ((X0, -11.6), (-6.3, X1))]
    [cubo(m, x - .2, x + .2, Y1 - .3, Y1 + .12, 0, 3.2, PAR) for x in (-11.4, -6.5)]; m.quad((X0 - .7, Y1 + .95, 9.95), (X0 - .7, Y0, 9.95), (X1 + .7, Y0, 9.95), (X1 + .7, Y1 + .95, 9.95), VD); cubo(m, X0 - .7, X1 + .7, Y0, Y1 + .95, 9.96, 10.55, "#d5d6d0"); quatro_aguas(m, X0 - .5, X1 + .5, Y0, Y1 + .7, 10.5, 1.1, "#e4e4e0", "#c9cac3")
    f = Malha()
    for i in range(3): janela(f, .35 + i * 2.95, 3.15 + i * 2.95, 7.55, 9.1, .03, 4, 8, "#b9bfbb")
    janela(f, 6.1, 9.3, 4.35, 6.1, .03, 4, 8, "#b9bfbb"); junta(m, f, X0, Y1, 0, 0); painel((-12.2, Y1), (-6.6, Y1), 6.5, 7.15, "primo_nome", off=.015)
    # Entrada recuada: painel de cobogó com ripas e porta de ferro aberta.
    m.quad((-11.2, 4.61, 0), (-6.7, 4.61, 0), (-6.7, 4.61, 3.3), (-11.2, 4.61, 3.3), "#20262a"); cubo(m, -11.2, -8.6, 5.6, 5.8, 0, 3.1, PAR)
    cubo(m, -11.1, -8.75, 5.8, 5.83, .15, 1.9, VD)
    for i in range(13):
        for j in range(9): x, z = -11.0 + i * .17, .24 + j * .18; m.quad((x + .12, 5.84, z), (x, 5.84, z), (x, 5.84, z + .12), (x + .12, 5.84, z + .12), "#22302e")
    for j in range(8): cubo(m, -11.1, -8.75, 5.86, 5.89, .3 + j * .2, .36 + j * .2, "#4f5b58")
    cubo(m, -8.6, -6.75, 5.6, 5.75, 2.35, 3.1, "#4a5250"); cubo(m, -8.65, -8.55, 5.5, 5.85, 0, 3.1, "#d9dcd8"); cubo(m, -6.85, -6.75, 5.75, 7.1, .05, 2.3, "#cfd4d2")
    ret(X0, X1, Y0, 5.7); ret(X0, -11.2, 5, Y1); ret(-6.7, X1, 5, Y1); cubo(m, -6.2, -3.4, Y1 + .2, 12.5, 0, .75, "#b9bcb3", "#5d4c3a"); ret(-6.2, -3.4, Y1 + .2, 12.5)
    v = Malha(); [folhagem_baixa(v, g.uniform(-6, -3.6), g.uniform(7.6, 12.2), g, g.uniform(.8, 1.5), 16) for _ in range(20)]; v.v = [(x, y, z + .5) for x, y, z in v.v]; [folhagem_baixa(v, g.uniform(-16.6, -12), g.uniform(7.5, 9.5), g, g.uniform(.8, 1.7), 16) for _ in range(20)]; v.salvar("primo_plantas"); malha("primo_plantas", somente_perto=True)
    # Ala leste, ligação sobre o pátio e portão de serviço.
    cubo(m, 6.3, 17.7, -78, 1, 0, 7.0, PAR); fachada(m, (6.3, -78), (6.3, 1), ["porta", "vitro"], 3.5, 4.9, VD, PAR, .3, .45); fachada(m, (17.7, 1), (17.7, -78), ["alta", "vitro"], 3.5, 4.9, VD, PAR, .3, .45); fachada(m, (6, 1), (18, 1), ["alta", "vitro"], 3.5, 4, VD, PAR, .3, .45); quatro_aguas(m, 6, 18, -78, 1.3, 7.2, 1.2, "#a99c86", "#d9dad3"); ret(6, 18, -78, 1.3)
    cubo(m, X1, 6, -38, -33, 0, 7, PAR, "#b5b0a4"); ret(X1, 6, -38, -33)
    # Muro da rua com o nome e o mural.
    y = 15.6
    for a, b in ((-29, -10.0), (-7.9, 19)): muro(m, (a, y), (b, y))
    painel((-21.6, y + .10), (-10.2, y + .10), .02, 2.18, "primo_muro", off=.01); painel((-7.7, y + .10), (2.6, y + .10), .02, 2.18, "primo_mural", off=.01)
    cubo(m, -10.05, -9.85, y - .12, y + .12, 0, 2.3, "#c9c6bc"); cubo(m, -8.05, -7.85, y - .12, y + .12, 0, 2.3, "#c9c6bc"); o = Malha(); cubo(o, 0, 1.75, -.03, .03, .05, 1.2, "#8f9a96"); [cubo(o, i * .145, i * .145 + .02, -.02, .02, 1.2, 2.1, "#4f6a5a") for i in range(13)]; cubo(o, 0, 1.75, -.03, .03, 2.08, 2.14, "#8f9a96"); junta(m, o, -9.85, y, 0, -78)
    muro(m, (-29, 15.6), (-29, -78)); muro(m, (19, 15.6), (19, 1.5))
    for x, yy, a in ((-9.9, 10.6, 70), (-12.8, 17.2, 170), (2, -12, 30), (3.4, -13, 200)): em_pe(g, x, yy, a, z=.05); circ(x, yy, .3)
    m.salvar("primo_escola"); malha("primo_escola")
    T = [(g.uniform(9, 13), -23 + g.uniform(-1, 1), 10 - i * 9.5, "jambolao" if i % 3 else "inga") for i in range(9)] + [(8, 12, 9, "inga")]; [circ(x, y_, .4) for _, x, y_, _ in T]
    plantar([mundo(centro, giro, x, y_) for x, y_ in ((-29, 15.6), (19, 15.6), (19, -78), (-29, -78))], [(h, *mundo(centro, giro, x, y_), "fixa:" + e) for h, x, y_, e in T]); w = mundo(centro, giro, 0, -20)
    salvar("e-e-prof-primo-ferreira", id_cartografia="21", titulo="E. E. Prof. Primo Ferreira", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=95, distancia_lod=100, excluir_pontos=[[round(w[0], 2), round(w[1], 2)]], sem_arvores=[],
           spawn={"pos_local": [-9, 14], "park_local": [-9, 21], "foto_frente_local": [-9, 30], "foto_frente_altura": 4, "foto_iso_local": [-34, 34], "foto_iso_altura": 24})


# ---------------------------------------------------------------- Colégio Lamec
def tex_lamec():
    im = Image.new("RGB", (128, 128), (236, 238, 238)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 128), fill=(168, 174, 180)) or d.line((0, k, 128, k), fill=(168, 174, 180)) for k in range(0, 129, 16)]; grava(im, "lamec-pastilha", 5)
    for n, L in (("lamec-nome", ("COLÉGIO  LAMEC",)), ("lamec-ensino", ("EDUCAÇÃO INFANTIL", "ENSINO FUNDAMENTAL"))):
        im = Image.new("RGB", (512, 128), (236, 238, 238)); d = ImageDraw.Draw(im); [texto(d, (256, (64 if len(L) == 1 else 36 + 56 * i)), t, 62 if len(L) == 1 else 46, (38, 48, 84), 496) for i, t in enumerate(L)]; grava(im, n)
    im = Image.new("RGB", (256, 384), (24, 34, 70)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 241, 210), fill=(224, 74, 118)); d.ellipse((60, 40, 196, 176), fill=(244, 196, 66)); d.polygon(((14, 210), (120, 110), (241, 210)), fill=(66, 178, 200)); d.rectangle((14, 222, 241, 368), fill=(244, 200, 70)); texto(d, (128, 262), "MATRÍCULAS", 34, (24, 34, 70), 210); texto(d, (128, 316), "ABERTAS", 34, (24, 34, 70), 210); grava(im, "lamec-cartaz")


def lamec():
    """Colégio de três andares revestido de pastilha branca, com painéis azuis e laranja e a quadra coberta no terraço."""
    tex_lamec(); centro, giro = [-279.4, 2635.7], 347.5; g = random.Random(23); m = Malha(); AZ, LA, PA = "#2d4f9e", "#d8573a", "#e6e8e8"; X, Y1, Y0, H = 7., 1.5, -31., 10.1
    cubo(m, -X, X, Y0, Y1, 0, H, PA, "#8f9698"); ret(-X, X, Y0, Y1); cubo(m, -9.6, 9.6, Y1, 7.1, 0, .05, "#76797a", "#7f8283")
    painel((-X, Y1), (X, Y1), 0, H, "lamec_pastilha", 14 / 1.6, H / 1.6, off=.012); painel((X, Y1), (X, Y0), 0, H, "lamec_pastilha", 20, H / 1.6, off=.012); painel((-X, Y0), (-X, Y1), 0, H, "lamec_pastilha", 20, H / 1.6, off=.012)
    c, l = -.05, 1.9
    for z0, z1, cor in ((8.75, 10.0, AZ), (5.9, 7.35, LA), (3.1, 4.5, AZ)): cubo(m, c - l, c + l, Y1, Y1 + .14, z0, z1, cor)
    for z0, z1 in ((7.35, 8.75), (4.5, 5.9)):
        cubo(m, c - l, c + l, Y1, Y1 + .02, z0, z1, "#39464e")
        for k in range(8): z = z0 + .06 + k * (z1 - z0 - .06) / 8; cubo(m, c - l, c + l, Y1 + .04, Y1 + .12, z, z + .09, "#eef0f0")
        [cubo(m, x - .06, x + .06, Y1 + .02, Y1 + .1, z0, z1, "#eef0f0") for x in (c - l + .06, c - .5, c + .5, c + l - .06)]
    painel((-6.8, Y1), (-2.2, Y1), 6.3, 7.45, "lamec_nome", off=.03); painel((2.1, Y1), (6.8, Y1), 6.25, 7.42, "lamec_ensino", off=.03)
    o = Malha(); o.torno([(0, .62), (.05, .62), (.055, .0)], "#f4f6f6", 0, 0, 20); [o.torno([(.055, .10), (.09, .10), (.095, .0)], c_, .34 * math.cos(a), -.34 * math.sin(a), 8) for a, c_ in ((.6, LA), (1.2, "#3a9a5c"), (1.9, "#e8b03a"), (2.5, AZ))]; o.torno([(.055, .26), (.09, .26), (.095, .0)], "#263a78", 0, .12, 14); o.v = [(x, z, -y) for x, y, z in o.v]; junta(m, o, -4.3, Y1 + .02, 8.2)
    for x in (-4.2, 4.2): cubo(m, x - .78, x + .78, Y1, Y1 + .07, 2.98, 5.18, "#1c2028"); painel((x - .72, Y1 + .07), (x + .72, Y1 + .07), 3.03, 5.13, "lamec_cartaz", off=.01)
    # Porta, toldo de policarbonato, faixa azul e portões laterais.
    cubo(m, -.98, .92, Y1, Y1 + .05, 0, 2.1, "#2c2422"); [cubo(m, x - .02, x + .02, Y1 + .05, Y1 + .07, .1, 2.0, "#4a3c36") for x in (-.5, 0, .45)]; n = 10
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; p = lambda t: (c - 2.0 * math.cos(t), 2.25 + .62 * math.sin(t)); (x0, z0), (x1, z1) = p(a), p(b); q = [(x0, Y1 + .1, z0), (x1, Y1 + .1, z1), (x1, Y1 + 1.2, z1 - .1), (x0, Y1 + 1.2, z0 - .1)]; m.quad(*q, "#4f93b8"); m.quad(*q[::-1], "#3f7fa6")
    cubo(m, -.95, .95, Y1 + .05, 6.6, .05, .06, "#4a8fc0", "#4a8fc0"); [cubo(m, x - .04, x + .04, 1.8, 6.4, .05, .062, "#e2b832", "#e2b832") for x in (-6.4, -3.6, 3.4, 6.2)]; [m.torno([(0, .05), (1.0, .05), (1.02, .0)], "#e2b832", x, y, 7) for x in (-1.2, 1.2) for y in (2.6, 5.6)]
    for s in (-1, 1):
        for x0, x1 in ((s * 9.6, s * 7.05),): cubo(m, min(x0, x1), max(x0, x1), Y1 - .3, Y1 - .2, .05, 2.5, "#e9ebeb"); [cubo(m, min(x0, x1) + .2 + i * .3, min(x0, x1) + .27 + i * .3, Y1 - .2, Y1 - .18, 1.7, 2.0, "#5d6668") for i in range(7)]; ret(min(x0, x1), max(x0, x1), Y1 - .5, Y1)
    # Quadra no terraço: guarda azul, pilares, telas e telhado metálico inclinado para os lados.
    for a, b, d, e in ((-X - .1, X + .1, Y1 - .1, Y1 + .1), (-X - .1, X + .1, Y0 - .1, Y0 + .1), (-X - .1, -X + .1, Y0, Y1), (X - .1, X + .1, Y0, Y1)): cubo(m, a, b, d, e, H - .15, H + .25, AZ)
    P = [(x, y) for y in (Y1 - .1, Y0 + .1) for x in (-6.8, -3.4, 0, 3.4, 6.8)] + [(x, y) for x in (-6.8, 6.8) for y in (-25, -19, -13, -7)]
    for x, y in P: cubo(m, x - .16, x + .16, y - .16, y + .16, H, H + 3.4 - .06 * abs(x), "#2f7fd0")
    for x0, x1 in ((-8, 0), (0, 8)):
        for j in range(18): y0, y1 = Y0 - .8 + j * 1.95, Y0 - .8 + (j + 1) * 1.95; h = lambda x: H + 3.55 - .07 * abs(x); q = [(x0, y0, h(x0)), (x1, y0, h(x1)), (x1, y1, h(x1)), (x0, y1, h(x0))]; m.quad(*q, tuple(rgb("#8f989e") * (1 + .04 * (j % 2)))); m.quad(*[(a, b, z - .06) for a, b, z in q[::-1]], tuple(rgb("#5f686e") * (1 + .06 * (j % 2))))
    for y in (Y1 - .1, Y0 + .1): [tronco(m, (-6.8 + i * .85, y, H), (-6.8 + i * .85, y, H + 3), .012, .012, "#9aa3a8", 3) for i in range(17)]; [tronco(m, (-6.8, y, H + z), (6.8, y, H + z), .02, .02, "#9aa3a8", 4) for z in (1, 2, 2.9)]; tronco(m, (-6.8, y, H + 2.95), (6.8, y, H + 2.95), .06, .06, "#59636a", 5)
    for i in range(9):  # janelas dos lados
        for z in (1.2, 4.6, 7.9):
            for s in (-1, 1): o = Malha(); janela(o, 0, 2.2, 0, 1.3, .03, 3, 4, "#e6e8e8"); junta(m, o, s * X, (-2 if s > 0 else -4.2) - i * 3.2, z, -90 if s > 0 else 90)
    for i in range(3): o = Malha(); [o.torno([(-.03, .22), (.03, .22), (.03, .30), (-.03, .30), (-.03, .22)], "#1f2224", 0, 0, 12)]; o.v = [(z, x, y + .32) for x, y, z in o.v]; w = Malha(); [junta(w, o, 0, s * .62, 0) for s in (-1, 1)]; tronco(w, (0, -.6, .35), (0, .1, .6), .05, .06, "#2c3034", 5); tronco(w, (0, .1, .6), (0, .55, .95), .04, .03, "#2c3034", 5); cubo(w, -.14, .14, -.45, .2, .58, .74, ("#b03a34", "#2c4a7a", "#33363a")[i]); tronco(w, (-.3, .5, .98), (.3, .5, .98), .02, .02, "#33363a", 5); junta(m, w, 7.5 + i * .75, 3.6, .05, 15); circ(7.5 + i * .75, 3.6, .4)
    malha("carro_4", -5, 4.2, .05, 0); circ(-5, 3.3, .9); circ(-5, 5.0, .9); em_pe(g, .3, 5.4, 90, "#2f5fc0"); em_pe(g, 2.6, 7.8, -60); circ(.3, 5.4, .3); circ(2.6, 7.8, .3)
    m.salvar("lamec_predio"); malha("lamec_predio"); w = mundo(centro, giro, 0, -15)
    salvar("colegio-lamec", id_cartografia="23", titulo="Colégio Lamec", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=36, distancia_lod=90, excluir_pontos=[[round(w[0], 2), round(w[1], 2)]], sem_arvores=[[0, 2, 8]],
           spawn={"pos_local": [-.3, 7.4], "park_local": [0, 11], "foto_frente_local": [0, 18], "foto_frente_altura": 3, "foto_iso_local": [18, 24], "foto_iso_altura": 16})


# ---------------------------------------------------------------- Escolas da Ponta da Praia
def tex_ponta():
    im = Image.new("RGB", (512, 128), (40, 118, 84)); d = ImageDraw.Draw(im); d.rectangle((4, 4, 507, 123), outline=(206, 214, 204), width=3); d.ellipse((14, 8, 118, 120), fill=(232, 230, 220), outline=(60, 110, 84), width=4); d.polygon(((46, 34), (86, 34), (86, 72), (66, 92), (46, 72)), fill=(188, 48, 46)); d.rectangle((60, 42, 72, 70), fill=(240, 232, 214))
    texto(d, (310, 42), "ESCOLA MUNICIPAL", 34, (240, 242, 236), 370); texto(d, (312, 88), "DR. PORCHAT DE ASSIS", 44, (240, 242, 236), 380); grava(im, "porchat-placa")
    im = Image.new("RGB", (512, 128), (234, 236, 232)); d = ImageDraw.Draw(im); d.rectangle((4, 4, 507, 123), outline=(52, 122, 176), width=5); texto(d, (256, 42), "ESCOLA MUNICIPAL", 34, (40, 92, 140), 470); texto(d, (256, 88), "MARIA CARMELITA PROOST VILLAÇA", 40, (40, 92, 140), 480); grava(im, "carmelita-placa")


def telha_barro(m, x0, x1, y0, y1, z, alto, beiral=.8, tons=("#a8826a", "#b5907a", "#977058", "#8f7a68")):
    """Telhado de barro em quatro águas, em fiadas com tons variados, e forro no beiral."""
    x0 -= beiral; x1 += beiral; y0 -= beiral; y1 += beiral; w = min(x1 - x0, y1 - y0) / 2; ao_longo = x1 - x0 > y1 - y0; P = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    A, B = ((x0 + w, (y0 + y1) / 2, z + alto), (x1 - w, (y0 + y1) / 2, z + alto)) if ao_longo else (((x0 + x1) / 2, y0 + w, z + alto), ((x0 + x1) / 2, y1 - w, z + alto)); g = random.Random(int(abs(x0 * 7 + y0)))
    lados = [(P[0], P[1], B, A), (P[1], P[2], B, B), (P[2], P[3], A, B), (P[3], P[0], A, A)] if ao_longo else [(P[0], P[1], A, A), (P[1], P[2], B, A), (P[2], P[3], B, B), (P[3], P[0], A, B)]; mix = lambda u, v, t: tuple(u[k] + (v[k] - u[k]) * t for k in range(3))
    for p, q, r, s in lados:
        n = max(2, round(math.dist(p, q) / 1.1)); f = 5
        for k in range(f):
            a, b, c, d = mix(p, s, k / f), mix(q, r, k / f), mix(q, r, (k + 1) / f), mix(p, s, (k + 1) / f)
            for j in range(n):
                t = [mix(a, b, j / n), mix(a, b, (j + 1) / n), mix(d, c, (j + 1) / n), mix(d, c, j / n)]; t = [v for i, v in enumerate(t) if v not in t[:i]]; m.tri(t, tuple(rgb(g.choice(tons)) * g.uniform(.94, 1.05)))
    m.quad(P[3], P[2], P[1], P[0], "#dcdad2"); [tronco(m, a, b, .13, .13, "#9c7862", 5) for a, b in ((P[0], A), (P[1], B if ao_longo else A), (P[2], B), (P[3], A if ao_longo else B), (A, B))]
    for a, b in zip(P, P[1:] + P[:1]): L = math.dist(a, b); o = Malha(); cubo(o, 0, L, -.03, .03, -.16, .02, "#e6e5df"); junta(m, o, a[0], a[1], z, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))


def tela_azul(m, a, b, base=.75, h=2.0, cor="#3a78ae", mureta="#b4b2aa"):
    """Mureta de blocos com quadros de tela azul em cima."""
    L = math.dist(a, b); o = Malha(); cubo(o, 0, L, -.12, .12, 0, base, mureta, tuple(rgb(mureta) * .88)); n = max(1, round(L / 2.8))
    for k in range(1, 3): cubo(o, 0, L, -.125, .125, base * k / 3 - .008, base * k / 3 + .008, tuple(rgb(mureta) * .78))
    for i in range(n + 1): x = L * i / n; cubo(o, max(0, x - .03), min(L, x + .03), -.03, .03, base, h, cor)
    for z in (base + .05, h): cubo(o, 0, L, -.02, .02, z - .025, z + .025, cor)
    for i in range(1, int(L / .28)):
        x = i * .28
        for y, s in ((.01, 1), (-.01, -1)): q = [(x + .006, y, base), (x - .006, y, base), (x - .006, y, h), (x + .006, y, h)]; o.quad(*(q if s > 0 else q[::-1]), "#5b8fbb")
    junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); [circ(a[0] + (b[0] - a[0]) * i * .8 / L, a[1] + (b[1] - a[1]) * i * .8 / L, .3) for i in range(int(L / .8) + 1)]


def janelas(m, a, b, z0, z1, larg=1.9, passo=3.4, laminas=4, folhas=3):
    L = math.dist(a, b); n = max(1, int((L - .8) / passo)); o = Malha(); [janela(o, L * (i + .5) / n - larg / 2, L * (i + .5) / n + larg / 2, z0, z1, .02, folhas, laminas, "#4d82ae") for i in range(n)]; junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))


def bosque(g, poli, evita, n, livre, borda=1.6):
    """Pontos para árvores dentro do polígono, longe das construções."""
    from shapely.geometry import Point, Polygon
    P = Polygon(poli).buffer(-borda); E = [Polygon(e).buffer(2.2) for e in evita]; x0, y0, x1, y1 = P.bounds; pts = []
    for _ in range(4000):
        q = (g.uniform(x0, x1), g.uniform(y0, y1))
        if len(pts) < n and P.contains(Point(q)) and not any(e.contains(Point(q)) for e in E) and all(math.dist(q, r) > livre for r in pts): pts.append(q)
    return pts


def eixo(origem, centro, giro):
    """Leva deslocamentos no mundo, em relação a `origem`, ao eixo local do marco."""
    a = math.radians(giro); c, s = math.cos(a), math.sin(a)
    return lambda x, y: ((x + origem[0] - centro[0]) * c + (y + origem[1] - centro[1]) * s, -(x + origem[0] - centro[0]) * s + (y + origem[1] - centro[1]) * c)


def carmelita():
    """Escola térrea de telhas de barro no meio das árvores, com o portão azul e o toldo da entrada."""
    tex_ponta(); centro, giro = [4123.4, 5220.9], 36.; g = random.Random(26); m = Malha(); W = eixo((4115, 5210), centro, giro); PAR, AZ = "#c3c5bd", "#5fa8d4"
    B = [(-.3, 15.3, 2, 43.3), (-31, 22.4, -12, 2), (22.4, 45.7, -8.4, 2), (-11.5, 22.4, -27, -12), (-31, -23.5, -26, -12), (34.6, 45.8, -26.7, -8.4)]
    M = [W(*p) for p in ((-20.6, -34), (-15, -43), (-3, -47), (20, -31), (68, 3), (70, 20), (54, 44), (22, 57), (-18.3, 62))]
    prisma_poli(m, M, 0, .05, "#8f8b7e", "#7d7a62")
    for x0, x1, y0, y1 in B:
        cubo(m, x0, x1, y0, y1, 0, 3.3, PAR); cubo(m, x0 - .02, x1 + .02, y0 - .02, y1 + .02, 0, 1.0, AZ, AZ); ret(x0, x1, y0, y1); cubo(m, x0 - 1.1, x1 + 1.1, y0 - 1.1, y1 + 1.1, 0, .09, "#aaa79c", "#b3b0a5")
        for a, b in (((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, y1))): janelas(m, a, b, 1.35, 2.75)
        telha_barro(m, x0, x1, y0, y1, 3.3, min(x1 - x0, y1 - y0) * .22)
    for i in range(6):  # cobertura metálica clara do pátio, que brilha na imagem de satélite
        x0, x1 = 17.5 + i * 2, 19.5 + i * 2; h = lambda x: 4.2 + 1.0 * math.sin(math.pi * (x - 17.5) / 12); q = [(x0, 5, h(x0)), (x1, 5, h(x1)), (x1, 23, h(x1)), (x0, 23, h(x0))]; m.quad(*q, "#edefee"); m.quad(*[(a, b, c - .05) for a, b, c in q[::-1]], "#aeb4b4")
    for x in (17.7, 29.3):
        for y in (5.3, 11, 17, 22.7): tronco(m, (x, y, 0), (x, y, 4.2), .09, .09, "#4d82ae", 7); circ(x, y, .2)
    # Rua: pilares e mureta azuis, tela, dois portões e o toldo curvo da entrada.
    f = lambda t: (-20.6 + 2.3 * (t + 34) / 96, t); R = lambda t: W(*f(t)); az = math.degrees(math.atan2(R(1)[1] - R(0)[1], R(1)[0] - R(0)[0]))
    for a, b in ((-34, -10.4), (-6.4, 8), (11, 62)): tela_azul(m, R(a), R(b), .42, 2.15, "#3f86bd", AZ)
    for t in (-10.6, -6.2, 7.8, 11.2): o = Malha(); cubo(o, -.22, .22, -.2, .2, 0, 2.1, AZ, AZ); cubo(o, -.26, .26, -.24, .24, 2.1, 2.3, "#dcdcd4", "#c9c9c0"); junta(m, o, *R(t), 0, az)
    for t, a in ((-10.4, -78), (11.0, 172)):
        o = Malha(); cubo(o, 0, 1.7, -.03, .03, .1, .9, "#3f86bd"); [cubo(o, i * .14, i * .14 + .025, -.015, .015, .9, 2.0, "#3f86bd") for i in range(13)]; cubo(o, 0, 1.7, -.03, .03, 1.97, 2.03, "#3f86bd"); junta(m, o, *R(t), 0, az + a)
    o = Malha(); n = 8  # toldo: x ao longo do muro, y para dentro
    for i in range(n):
        p = lambda t: (-2.0 + 4.0 * t, 2.55 + .55 * math.sin(math.pi * t)); (x0, z0), (x1, z1) = p(i / n), p((i + 1) / n); q = [(x0, -9.5, z0), (x1, -9.5, z1), (x1, .6, z1), (x0, .6, z0)]; o.quad(*q, "#e3e6e4"); o.quad(*[(a, b, c - .03) for a, b, c in q[::-1]], "#b9c0bf")
    for x in (-1.95, 1.95):
        for y in (.5, -3, -6.5, -9.3): tronco(o, (x, y, 0), (x, y, 2.55), .045, .045, "#e6e8e6", 6)
    cubo(o, -1.7, 1.7, -9.6, 0, .05, .09, "#b1a99a", "#bdb5a6"); junta(m, o, *R(-8.4), 0, az)
    a, b = R(-5.6), R(-.4); nx, ny = W(-1, 0)[0] - W(0, 0)[0], W(-1, 0)[1] - W(0, 0)[1]; a, b = [(p[0] + nx * .16, p[1] + ny * .16) for p in (a, b)]; painel(a, b, .75, 2.0, "carmelita_placa", off=.02); painel(b, a, .75, 2.0, "carmelita_placa", off=.02)
    for a, b in zip(M[:-1], M[1:]): muro(m, a, b, 2.0, "#b9b7ae")
    muro(m, M[-1], R(61.5), 2.0, "#b9b7ae"); v = Malha()
    for x, y in bosque(g, M, [[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d in B], 90, 2.4, .8): folhagem_baixa(v, x, y, g, g.uniform(.6, 1.6), 12)
    evita = [[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d in B] + [[(17, 4), (30, 4), (30, 24), (17, 24)], [W(-21, -12), W(-9, -12), W(-9, -4.5), W(-21, -4.5)]]; A = bosque(g, M, evita, 34, 6.5); esp = ("inga", "jambolao", "palmeira", "jambolao", "ipe", "palmeira"); [circ(x, y, .4) for x, y in A]
    for t, dx, a in ((-7.6, -1.6, 200), (-8.9, 4.0, 20), (4.0, -1.8, 150)): x, y = W(f(t)[0] + dx, t); em_pe(g, x, y, a); circ(x, y, .3)
    v.salvar("carmelita_mato"); malha("carmelita_mato", somente_perto=True); m.salvar("carmelita_escola"); malha("carmelita_escola")
    plantar([mundo(centro, giro, x, y) for x, y in M], [(g.uniform(8, 13), *mundo(centro, giro, x, y), "fixa:" + esp[i % 6]) for i, (x, y) in enumerate(A)])
    P = [mundo(centro, giro, x, y) for x, y in ((6, 0), W(-3.5, 10.4))]; sp = W(-22.4, -8.4)
    salvar("umee-profa-maria-carmelita-proost-vilaca", id_cartografia="26", titulo="UMEE Maria Carmelita Proost Villaça", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=75, distancia_lod=95, excluir_pontos=[[round(x, 2), round(y, 2)] for x, y in P], sem_arvores=[],
           spawn={"pos_local": [round(v, 2) for v in sp], "park_local": [round(v, 2) for v in W(-27, -8.4)], "foto_frente_local": [round(v, 2) for v in W(-34, -4)], "foto_frente_altura": 3, "foto_iso_local": [round(v, 2) for v in W(-40, 10)], "foto_iso_altura": 26})


def porchat():
    """Escola municipal num quarteirão de árvores: muro de blocos, tela azul, placa verde e pavilhões baixos."""
    tex_ponta(); centro, giro = [4157.5, 5405.], 31.6; g = random.Random(24); m = Malha(); W = eixo((4175, 5365), centro, giro); TJ = "#9a5746"
    M = [W(*p) for p in ((-40, 18), (-33, 8), (-25, -2), (-14, -12), (-3, -18), (12, -21.5), (27, -20.5), (40, -16.5), (48, -12), (13, 47))]; prisma_poli(m, M, 0, .05, "#8f8b7e", "#857f6c"); y0 = M[0][1]
    B = [[W(*p) for p in q] for q in (((26.1, -9.8), (12.6, 3.4), (19.4, 10.2), (25.5, 10.6), (30.5, 5.8), (32.8, -2.9)), ((-1.5, 4.5), (-2.5, 12.8), (15.1, 14.9), (18.6, 13.0), (15.4, 6.5)))]
    for b, h, alto, cor in zip(B, (4.2, 3.4), (2.0, 1.4), ("#b9bda6", "#9a9a94")):
        prisma_poli(m, b, 0, h, TJ, "#8a8a84"); prisma_poli(m, b, 0, 1.0, "#3f86bd"); b = b if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(b, b[1:] + b[:1])) > 0 else b[::-1]; cx, cy = [sum(p[k] for p in b) / len(b) for k in (0, 1)]; E = [(cx + (x - cx) * 1.10, cy + (y - cy) * 1.10) for x, y in b]
        for p, q in zip(b, b[1:] + b[:1]):
            L = math.dist(p, q)
            if L > 3: janelas(m, q, p, 1.3, h - .5)
            [circ(p[0] + (q[0] - p[0]) * i * .8 / L, p[1] + (q[1] - p[1]) * i * .8 / L, .5) for i in range(int(L / .8) + 1)]
        for p, q in zip(E, E[1:] + E[:1]):
            n = max(1, round(math.dist(p, q) / 1.0)); L = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            for i in range(n): m.tri([(*L(i / n), h), (*L((i + 1) / n), h), (cx, cy, h + alto)], tuple(rgb(cor) * (.95 + .08 * (i % 2)))); m.tri([(*L((i + 1) / n), h - .02), (*L(i / n), h - .02), (cx, cy, h - .02)], "#a9a79e")
    # Frente: muro de blocos à esquerda, portão de chapa azul, tela à direita e a cobertura baixa atrás.
    xa, xb, y = M[0][0], M[-1][0], y0; Y = lambda x: y0 + (M[-1][1] - y0) * (x - xa) / (xb - xa); o = Malha()
    for a, b in ((xa, -5.2), (-3.0, -1.8)): muro(m, (a, Y(a)), (b, Y(b)), 1.75, "#b3b1a9", "#a19f96")
    tela_azul(m, (-1.8, Y(-1.8)), (xb, Y(xb)), .62, 2.05)
    cubo(o, 0, 1.15, -.03, .03, .05, 1.75, "#8cb4cf"); junta(m, o, -5.2, Y(-5), 0, -14); o = Malha(); cubo(o, 0, 1.0, -.03, .03, .05, 1.75, "#8cb4cf"); junta(m, o, -3.0, Y(-3), 0, -105)
    [cubo(m, x - .05, x + .05, Y(x) - .35, Y(x) - .25, 0, 3.4, "#5a4a40") for x in (-9.6, -3.4)]; painel((-9.8, Y(-6) - .2), (-3.2, Y(-6) - .2), 2.05, 3.5, "porchat_placa", off=.03); cubo(m, -9.85, -3.15, Y(-6) - .26, Y(-6) - .2, 2.0, 3.55, "#3c4a40")
    for i in range(12): x0, x1 = -13 + i, -12 + i; q = [(x0, Y(0) - 8, 2.5), (x1, Y(0) - 8, 2.5), (x1, Y(0) - .6, 3.0), (x0, Y(0) - .6, 3.0)]; c = tuple(rgb("#8f8f8a") * (.94 + .08 * (i % 2))); m.quad(*q, c); m.quad(*[(a, b, z - .04) for a, b, z in q[::-1]], "#6c6a64")
    for x in (-12.8, -8.5, -1.4):
        for yy in (Y(0) - 7.8, Y(0) - .9): tronco(m, (x, yy, 0), (x, yy, 2.6), .06, .06, "#4a5a66", 6); circ(x, yy, .15)
    cubo(m, -13, -6.4, Y(0) - 8.1, Y(0) - 7.95, 0, 2.4, TJ); ret(-13, -6.4, Y(0) - 8.3, Y(0) - 7.8); cubo(m, -5.2, -2.6, Y(0) - 26, Y(0) - .2, .05, .08, "#b5ae9f", "#c0b9aa")
    for a, b in zip(M[:-1], M[1:]): tela_azul(m, b, a, .62, 2.05)
    o = Malha()  # brinquedos no pátio: escorregador e balanço
    for s in (-1, 1): [tronco(o, (s * 1.7, v, 0), (s * 1.6, 0, 2.1), .04, .04, "#d8523e", 6) for v in (-.7, .7)]
    tronco(o, (-1.7, 0, 2.1), (1.7, 0, 2.1), .045, .045, "#e2b13a", 6); [(tronco(o, (u - .2, 0, 2.05), (u - .2, .1, .5), .01, .01, "#777777", 3), tronco(o, (u + .2, 0, 2.05), (u + .2, .1, .5), .01, .01, "#777777", 3), cubo(o, u - .24, u + .24, -.02, .22, .46, .5, "#2f6fb0")) for u in (-.75, .75)]; bx, by = W(-12, 14); junta(m, o, bx, by, .05, 20); [circ(bx + s, by, .5) for s in (-1.4, 0, 1.4)]
    evita = B + [[(-14, Y(0) - 27), (0, Y(0) - 27), (0, Y(0) + 1), (-14, Y(0) + 1)], [(bx - 3, by - 2), (bx + 3, by - 2), (bx + 3, by + 2), (bx - 3, by + 2)]]; A = bosque(g, M, evita, 38, 6.2, 1.4); [circ(x, y_, .4) for x, y_ in A]; esp = ("jambolao", "inga", "jambolao", "ipe", "inga", "palmeira"); v = Malha()
    for x, y_ in bosque(g, M, B + [evita[-2]], 90, 2.4, .7): folhagem_baixa(v, x, y_, g, g.uniform(.6, 1.7), 12)
    for x, yy, a in ((-6.0, Y(-6) + 1.0, 30), (-4.2, Y(0) - 12, 0), (bx + .5, by + 2.4, 180)): em_pe(g, x, yy, a); circ(x, yy, .3)
    v.salvar("porchat_mato"); malha("porchat_mato", somente_perto=True); m.salvar("porchat_escola"); malha("porchat_escola")
    plantar([mundo(centro, giro, x, y_) for x, y_ in M], [(g.uniform(9, 14), *mundo(centro, giro, x, y_), "fixa:" + esp[i % 6]) for i, (x, y_) in enumerate(A)]); P = [mundo(centro, giro, *W(*p)) for p in ((24.5, 2.9), (8, 10))]
    salvar("ume-doutor-porchat-assis", id_cartografia="24", titulo="UME Dr. Porchat de Assis", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=75, distancia_lod=95, excluir_pontos=[[round(x, 2), round(yy, 2)] for x, yy in P], sem_arvores=[],
           spawn={"pos_local": [-3.6, round(Y(0) + 1.2, 2)], "park_local": [0, 0], "foto_frente_local": [-4, 6], "foto_frente_altura": 3, "foto_iso_local": [-20, 14], "foto_iso_altura": 26})


LUGARES = {"ume-dos-andradas-l-bercario-maternal-jardim-e": andradas, "e-e-prof-primo-ferreira": primo, "colegio-lamec": lamec,
           "umee-profa-maria-carmelita-proost-vilaca": carmelita, "ume-doutor-porchat-assis": porchat}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
