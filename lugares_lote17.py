#!/usr/bin/env python3
"""Lote 15. Mais unidades de saúde, pelas fotos da pessoa e da Prefeitura. Posição pelo OpenStreetMap, endereço e satélite.

Uso: python3 lugares_lote17.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, telhado, tronco
from lugares_lote2 import cubo, folhagem_baixa, grade_ferro, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from lugares_lote10 import face
from lugares_lote16 import BRANCO, TELHA, VIDRO, janela_grade, moto, pastilha, placa_policlinica, sob
from malha_util import Malha


def manto(m, x0, x1, y0, y1, f, cor, dz=.05, n=6, k=4):
    """Piso inclinado que acompanha a rampa `f` do terreno."""
    X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; Y = [y0 + (y1 - y0) * i / k for i in range(k + 1)]
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]): face(m, [(a, c, f(a, c) + dz), (b, c, f(b, c) + dz), (b, d, f(b, d) + dz), (a, d, f(a, d) + dz)], cor, (0, 0, 1))


def corrimao(p, pts, cor, h=.95, passo=1.5, r=.035, travas=(.5, 1.0)):
    """Corrimão de tubo por pontos (x, y, z do chão), com travessas e montantes."""
    for a, b in zip(pts, pts[1:]):
        for k in travas: tronco(p, (*a[:2], a[2] + h * k), (*b[:2], b[2] + h * k), r, r, cor, 8)
        L = math.dist(a, b); n = max(1, round(L / passo))
        for i in range(n + 1): q = [a[j] + (b[j] - a[j]) * i / n for j in range(3)]; tronco(p, tuple(q), (q[0], q[1], q[2] + h), r, r, cor, 8)


def policlinica_monte_serrat():
    g = random.Random(297); im = Image.new("RGB", (512, 512), (196, 190, 172)); d = ImageDraw.Draw(im)
    for j in range(4):
        for i in range(-1, 3):
            x = i * 256 + (128 if j % 2 else 0); c = g.uniform(-7, 7); b = tuple(int(v + c) for v in (222, 216, 198)); d.rectangle((x + 4, j * 128 + 4, x + 251, j * 128 + 123), fill=b)
            for _ in range(420): u, w = g.uniform(x + 10, x + 246), g.uniform(j * 128 + 10, j * 128 + 118); s = g.uniform(-16, 12); r = g.uniform(1.5, 4); d.ellipse((u - r, w - r, u + r, w + r), fill=tuple(int(v + s) for v in b))
    grava(im, "poli-pedra")
    im = Image.new("RGB", (1024, 160), (238, 238, 232)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 14, 132, 146), 12, fill=(248, 248, 245), outline=(170, 176, 172), width=3); d.polygon([(48, 30), (92, 30), (92, 66), (70, 88), (48, 66)], fill=(200, 62, 50)); texto(d, (70, 116), "Santos", 32, (60, 92, 70), 110)
    texto(d, (496, 58), "Policlínica Monte Serrat", 74, (36, 100, 62), 680); texto(d, (330, 124), "Saúde da Família", 40, (36, 100, 62), 340); d.rounded_rectangle((868, 6, 1016, 154), 14, fill=(42, 84, 162)); d.rectangle((930, 22, 954, 94), fill=(248, 250, 252)); d.rectangle((906, 46, 978, 70), fill=(248, 250, 252)); texto(d, (942, 126), "SUS", 44, (248, 250, 252), 130); grava(im, "poli-monteserrat")
    centro, giro = [1242.0, 764.0], 186.0; m, p, v = Malha(), Malha(), Malha(); f = lambda x, y: .037 * x - .182 * y
    X0, X1, F, Z, ZV, ZP = -9.0, 11.0, -11.0, .7, 5.0, 5.9; CR, MO, VD = "#e6e1d0", "#efece2", "#1f5a3c"; AR = [(-5.1, 3.0), (-1.7, 3.0), (1.7, 3.0)]; A0, A1 = -6.8, 3.4
    # Corpo do prédio, encostado no morro, e a varanda recuada atrás dos arcos.
    cubo(m, X0, X1, F, -2.7, -1.2, ZV + .4, CR, "#a5715e"); ret(X0, X1, F, -2.7)
    for a, b in ((X0, A0), (A1, X1)): cubo(m, a, b, -2.7, 0, -1.2, ZP, CR, "#c9c4b4"); painel((a, 0), (b, 0), -1.2, 4.3, "poli_pedra", u=(b - a) / 3.2, v=5.5 / 2.9, off=.03); ret(a, b, -2.7, 0)
    painel((X1, 0), (X1, F), -1.2, 4.3, "poli_pedra", u=3.4, v=1.9, off=.03); painel((X0, F), (X0, 0), -1.2, 4.3, "poli_pedra", u=3.4, v=1.9, off=.03)
    cubo(m, A0, A1, -2.7, 0, -1.2, Z, "#a39d8d", "#b3aea2"); sob(m, A0, A1, -2.7, 0, 4.15, "#f4f2ea"); painel((A0, 0), (A1, 0), 4.0, 4.3, "poli_pedra", u=3.2, v=.1, off=.03)
    # Três arcos abatidos com aduelas de pedra, sobre colunas brancas.
    for x, w in AR:
        P = [(x - w / 2 * math.cos(math.pi * i / 14), 3.05 + .85 * math.sin(math.pi * i / 14)) for i in range(15)]
        for a, b in zip(P, P[1:]): face(m, [(a[0], .02, a[1]), (b[0], .02, b[1]), (b[0], .02, 4.05), (a[0], .02, 4.05)], "#ddd7c4", (0, 1, 0)); face(m, [(a[0], .02, a[1]), (b[0], .02, b[1]), (b[0], -.45, b[1]), (a[0], -.45, a[1])], "#cfc9b6", (0, 0, -1)); face(m, [(a[0], -.45, a[1]), (b[0], -.45, b[1]), (b[0], -.45, 4.15), (a[0], -.45, 4.15)], "#f0ede2", (0, -1, 0))
        for i in range(0, 14, 1): a, b = P[i], P[i + 1]; k = lambda q, e: (x + (q[0] - x) * e, 3.05 + (q[1] - 3.05) * (e + .28) if q[1] > 3.06 else 3.05); face(m, [(*[a[0]], .05, a[1]), (b[0], .05, b[1]), (k(b, 1.0)[0], .05, min(4.28, b[1] + .42)), (k(a, 1.0)[0], .05, min(4.28, a[1] + .42))], "#d3ccb7" if i % 2 else "#e6e0ce", (0, 1, 0))
    for x in (-6.6, -3.4, 0, 3.2):
        tronco(m, (x, -.2, Z), (x, -.2, 2.8), .19, .16, "#f3f2ec", 12); cubo(m, x - .26, x + .26, -.46, .06, Z, Z + .18, "#f3f2ec"); cubo(m, x - .27, x + .27, -.47, .07, 2.8, 3.06, "#f3f2ec"); circ(x, -.2, .24)
        cubo(m, x - .2, x + .2, -.42, .03, 3.05, 3.5, "#ddd7c4")
    # Faixa branca com o letreiro, cornijas e a platibanda de frontão curvo.
    cubo(m, X0 - .05, X1 + .05, -.3, .1, 4.3, ZV, "#eeeee8"); painel((-5.3, .1), (1.3, .1), 4.34, 4.98, "poli_monteserrat", off=.03); sob(m, X0 - .05, X1 + .05, 0, .1, 4.3, "#c8c4b6")
    for z in (ZV, ZP - .04): cubo(m, X0 - .15, X1 + .15, -.35, .22, z, z + .14, MO); sob(m, X0 - .15, X1 + .15, 0, .22, z, "#c2bdac")
    cubo(m, X0, X1, -.3, .02, ZV, ZP, "#ece8d8"); H = lambda t: ZP + (.35 + .95 * (.5 + .5 * math.cos(math.pi * (abs(t) - .25) / .55)) if .25 < abs(t) < .8 else 1.3 + .22 * math.cos(math.pi * t / .5) if abs(t) <= .25 else .35)
    T = [-1 + i / 14 for i in range(29)]; q = lambda t: -1.7 + t * 4.4
    for a, b in zip(T, T[1:]):
        for y, s in ((.06, 1), (-.3, -1)): face(m, [(q(a), y, ZP), (q(b), y, ZP), (q(b), y, H(b)), (q(a), y, H(a))], "#eae5d3", (0, s, 0))
        face(m, [(q(a), .12, H(a) + .06), (q(b), .12, H(b) + .06), (q(b), -.34, H(b) + .06), (q(a), -.34, H(a) + .06)], MO, (0, 0, 1)); face(m, [(q(a), .12, H(a) - .05), (q(b), .12, H(b) - .05), (q(b), .12, H(b) + .06), (q(a), .12, H(a) + .06)], MO, (0, 1, 0))
    P = [(-3.2, 5.95), (-2.9, 6.3), (-2.3, 6.45), (-1.7, 6.72), (-1.1, 6.45), (-.5, 6.3), (-.2, 5.95)]; [face(m, [(a[0], .09, 6.0), (b[0], .09, 6.0), (b[0], .09, b[1] + .05), (a[0], .09, a[1] + .05)], "#cfc9b6", (0, 1, 0)) for a, b in zip(P, P[1:])]
    for x in (X0 + .3, A0 + .5, 2.9, 6.9, X1 - .3): cubo(m, x - .28, x + .28, -.34, .14, ZP + .1, ZP + .48, "#eae5d3"); cubo(m, x - .34, x + .34, -.4, .2, ZP + .48, ZP + .58, MO)
    # Janelas das alas: moldura trabalhada e grade em losango.
    def losango(x, y, z, w, h):
        cubo(m, x - w / 2, x + w / 2, y, y + .03, z, z + h, "#39464a"); cubo(m, x - w / 2 - .16, x + w / 2 + .16, y, y + .12, z - .16, z, MO); cubo(m, x - w / 2 - .12, x + w / 2 + .12, y, y + .1, z + h, z + h + .16, MO)
        for s in (-1, 1): cubo(m, *sorted((x + s * w / 2, x + s * (w / 2 + .1))), y, y + .08, z, z + h, MO)
        n = 5; k = round(h / (w / n)); c = w / n; e = h / k
        for i in range(n):
            for j in range(k): u, t = x - w / 2 + i * c, z + j * e; tronco(p, (u, y + .06, t), (u + c, y + .06, t + e), .012, .012, "#f0f0ea", 4); tronco(p, (u + c, y + .06, t), (u, y + .06, t + e), .012, .012, "#f0f0ea", 4)
    for x in (-7.9, 5.6, 8.9): losango(x, .03, 1.7, 1.25 if x < 0 else 1.5, 1.9)
    for x in (-5.1, 1.9): losango(x, -2.7, 1.45, 1.3, 1.9)
    for x in (-3.4, -.6):
        cubo(m, x - .62, x + .62, -2.7, -2.62, Z, 3.6, MO); cubo(m, x - .5, x + .5, -2.62, -2.58, Z, 2.95, "#f6f5f0"); cubo(m, x - .5, x + .5, -2.62, -2.59, 3.05, 3.48, "#5a686a"); [cubo(p, x + a - .15, x + a + .15, -2.58, -2.56, 1.75 + b * .38, 2.06 + b * .38, "#6b7c7e") for a in (-.34, 0, .34) for b in range(3)]; cubo(p, x - .02, x + .02, -2.58, -2.55, Z, 2.95, "#c9c8c0")
    cubo(p, .6, .95, -2.7, -2.66, 1.7, 2.3, "#6f8f5a"); [cubo(p, 1.1 + i * .55, 1.55 + i * .55, -2.35, -2.28, 1.15, 1.65, "#1d2022") for i in range(3)]; cubo(p, 1.1, 2.65, -2.35, -1.95, 1.08, 1.15, "#1d2022"); [cubo(p, x - .03, x + .03, -2.3, -2.0, Z, 1.08, "#1d2022") for x in (1.3, 2.45)]; ret(1.1, 2.65, -2.4, -1.95)
    # Degraus no meio, rampa à direita e corrimãos verdes.
    for i in range(5): cubo(m, -4.6, -1.8, i * .34 - .02, (i + 1) * .34, -1.2, Z - i * .2, "#c6c2b6", "#d2cec3")
    R0, R1 = 3.4, 9.6; prisma_poli(m, [(-1.7, 0), (R0, 0), (R0, 1.45), (-1.7, 1.45)], -1.2, Z, "#c6c2b6", "#b3aea2"); zf = f(R1, .8) + .08
    face(m, [(R0, 0, Z), (R1, 0, zf), (R1, 1.45, zf), (R0, 1.45, Z)], "#b3aea2", (0, 0, 1)); face(m, [(R0, 1.45, -1.2), (R1, 1.45, -1.2), (R1, 1.45, zf), (R0, 1.45, Z)], "#c6c2b6", (0, 1, 0)); corrimao(p, [(-1.65, 1.4, Z), (R0, 1.4, Z), (R1, 1.4, zf)], VD); corrimao(p, [(-1.7, 0.1, Z), (-1.7, 1.4, Z)], VD); corrimao(p, [(-4.6, 0, Z), (-4.6, 1.7, -.3)], VD); corrimao(p, [(-6.6, .1, Z), (-4.7, .1, Z)], VD); corrimao(p, [(3.6, .12, Z), (R1, .12, zf)], VD)
    ret(-1.7, R1 - .6, 1.35, 1.5); cubo(m, A0, -4.6, 0, .25, -1.2, Z, "#c6c2b6", "#b3aea2")
    # Pátio de cimento em declive até a rua, grade e portão de tela verdes.
    manto(m, X0 - .5, X1 + .5, 0, 8.0, f, "#c3bba9"); yg = 7.6
    def tela(a, b, h=2.2):
        n = max(1, round(math.dist(a, b) / 1.6))
        for i in range(n): q = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); c, e = q(i / n), q((i + 1) / n); z = f(*q((i + .5) / n)); grade_ferro(p, c, e, z, h, "#2a7a4c", .2); [cubo(p, min(c[0], e[0]), max(c[0], e[0]) + .01, min(c[1], e[1]) - .01, max(c[1], e[1]) + .01, z + k, z + k + .025, "#2a7a4c") for k in (.4, .8, 1.2, 1.6)]; tronco(p, (*c, z - .3), (*c, z + h + .1), .05, .05, "#1f6a40", 6); circ(*q((i + .5) / n), .75)
    tela((X0 - .4, yg), (-5.0, yg)); tela((.6, yg), (X1 + .4, yg)); tela((.7, yg - .35), (4.2, yg - .35), 2.0); tela((X0 - .4, .2), (X0 - .4, yg)); tela((X1 + .4, .2), (X1 + .4, yg))
    # Mata do morro atrás do telhado e as árvores do pátio.
    for i in range(70): x = g.uniform(-11, 13); y = g.uniform(-19, F - .6); folhagem_baixa(v, x, y, g, g.uniform(4.6, 7.2), 12, g.choice((("#35582c", "#4a7238", "#284722"), ("#4f7a34", "#6a9440", "#39622a"))))
    W = lambda x, y: mundo(centro, giro, x, y); q = [W(-14, -24), W(16, -24), W(16, 9), W(-14, 9)]; A = [(8.5, -8.3, 5.2, "inga"), (9.0, 8.6, 5.4, "ipe"), (12, -7, -17, "jambolao"), (13, 1, -19, "inga"), (12, 9, -16, "jambolao"), (11, 14, -12, "inga"), (11, -12.5, -11, "inga")]
    plantar(q, [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A]); [circ(x, y, .3) for _, x, y, _ in A]
    for x, y, a, t in ((-2.6, -1.3, 0, "#2c3f6a"), (-3.4, 4.2, 90, "#f3f2ee"), (-2.4, 4.2, 270, "#f3f2ee"), (4.6, 4.0, 200, "#f3f2ee"), (-1.6, 9.0, 0, "#f3f2ee"), (.4, -1.6, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    g[4]["z"] = -3  # Está na calçada, abaixo da cota do lugar: desce até o chão.
    for n_, k, perto in (("polimserrat_predio", m, False), ("polimserrat_detalhes", p, True), ("polimserrat_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-monte-serrat", id_cartografia="297", titulo="Policlínica Monte Serrat", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=60, distancia_lod=100, excluir_pontos=[[1242.0, 763.3]], sem_arvores=[[-7, 3, 9], [1, 4, 9], [9, 3, 9], [-4, -6, 8.5], [6, -6, 8.5]],
           pisos=[{"borda": [[A0, -2.7], [A1, -2.7], [A1, 1.4], [A0, 1.4]], "z": Z}],
           spawn={"pos_local": [-3, 9.2], "park_local": [0, 13], "foto_frente_local": [2, 13], "foto_frente_altura": 2.2, "foto_iso_local": [-14, 26], "foto_iso_altura": 13})


def policlinica_nova_cintra():
    placa_policlinica("poli-novacintra", ["Morro", "Nova Cintra"], (92, 178, 122)); pastilha("poli-chumbo", (62, 88, 86), 9, (104, 122, 118)); centro, giro = [-1167.5, 1339.0], 70.7; m, p = Malha(), Malha(); g = random.Random(299)
    X, F, Z, H = 10.6, -14.6, .55, 4.5; ME, V0, V1 = "#7fd6ae", -5.9, 6.4; f = lambda x, y: -.045 * x - .032 * y
    # Corpo baixo com as pontas de pastilha escura e o trecho verde-menta recuado.
    cubo(m, -X, X, F, -1.1, -1.2, H, "#e2e6e2", TELHA); ret(-X, X, F, -1.1)
    for a, b in ((-X, V0), (V1, X)): cubo(m, a, b, -1.1, 0, -1.2, H, "#48625f", TELHA); painel((a, 0), (b, 0), -.7, H, "poli_chumbo", u=(b - a) / 2, v=2.6, off=.02); ret(a, b, -1.1, 0)
    painel((X, 0), (X, F), -.7, H, "poli_chumbo", u=7.3, v=2.6, off=.02); cubo(m, V0, V1, -1.12, -1.06, 0, 3.5, ME); cubo(m, V0, V1, -1.1, 0, 3.55, H, "#48625f"); painel((V0, 0), (V1, 0), 3.55, H, "poli_chumbo", u=6.1, v=.48, off=.02); sob(m, V0, V1, -1.1, 0, 3.55, ME)
    face(m, [(V0, -1.06, Z), (V0, 0, Z), (V0, 0, 3.55), (V0, -1.06, 3.55)], ME, (1, 0, 0)); face(m, [(V1, -1.06, Z), (V1, 0, Z), (V1, 0, 3.55), (V1, -1.06, 3.55)], ME, (-1, 0, 0)); cubo(m, -X - .05, X + .05, -.4, .08, H, H + .12, "#cdd3cf")
    # Pavimento de cima: paredes claras e a faixa saliente de concreto.
    cubo(m, -7.4, 7.4, F + 2.4, -3.6, H, H + 1.3, "#dfe1dc"); cubo(m, -8.4, 8.4, F + 1.6, -2.4, H + 1.3, H + 2.5, "#8c8a74", "#a09e8a"); sob(m, -8.4, 8.4, F + 1.6, -2.4, H + 1.3, "#c9cac2"); [cubo(m, x - .12, x + .12, -3.7, -2.7, H + .9, H + 1.3, "#dfe1dc") for x in (-6, -2, 2, 6)]
    painel((-1.9, -2.4), (2.1, -2.4), H + 1.45, H + 2.62, "poli_novacintra", off=.14); cubo(m, -1.9, 2.1, -2.4, -2.28, H + 1.4, H + 2.58, "#2e6b4a"); tronco(m, (-7.6, F + 3, H + 2.4), (-7.6, F + 3, H + 4.2), .75, .75, "#8a7a68", 14); cubo(p, -1.6, -.5, -3.6, -3.2, H + .2, H + .95, "#dfe2df")
    # Toldo verde translúcido sobre mãos francesas.
    for i in range(5):
        a, b = i / 5, (i + 1) / 5; q = lambda t: (-1.05 + 2.15 * t + .02, 3.72 - .62 * t * t); (ya, za), (yb, zb) = q(a), q(b)
        face(m, [(V0 - .3, ya, za), (V1 + .9, ya, za), (V1 + .9, yb, zb), (V0 - .3, yb, zb)], "#6fae95", (0, 0, 1)); face(m, [(V0 - .3, ya, za - .03), (V1 + .9, ya, za - .03), (V1 + .9, yb, zb - .03), (V0 - .3, yb, zb - .03)], "#8fd0b4", (0, 0, -1))
    for i in range(8): x = V0 - .2 + i * (V1 - V0 + 1.0) / 7; tronco(p, (x, -1.0, 2.95), (x, 1.0, 3.08), .025, .025, "#3f6f60", 6); tronco(p, (x, -1.0, 3.7), (x, 1.05, 3.12), .025, .025, "#3f6f60", 6)
    # Porta de vidro escuro, janelas altas gradeadas e ar-condicionado.
    cubo(m, -1.65, 1.65, -1.06, -1.0, Z, 3.15, "#c9d4ce"); cubo(m, -1.58, -.02, -1.0, -.97, Z, 3.08, "#1f2729"); cubo(m, .02, 1.58, -1.0, -.97, Z, 3.08, "#1f2729"); cubo(p, -1.58, 1.58, -.97, -.95, 1.72, 1.8, "#d8c84a")
    for x in (-5.0, -3.0, 4.4): janela_grade(m, p, x, -1.06, 2.35, 1.0, .5)
    for x in (-8.6, 8.6): janela_grade(m, p, x, .02, 2.35, 1.1, .5)
    cubo(p, 2.1, 2.9, -1.06, -.7, 2.35, 2.9, "#e4e7e4"); cubo(p, 2.2, 2.65, -.7, -.68, 2.4, 2.84, "#707876")
    # Patamar, degraus, rampa à direita e o pátio da esquerda.
    cubo(m, V0, V1, -1.06, 1.3, -1.2, Z, "#7f9a8e", "#93ae9f"); [cubo(m, -1.9, 1.9, 1.3 + i * .32 - .02, 1.3 + (i + 1) * .32, -1.2, Z - (i + 1) * .19, "#7f9a8e", "#a3b8ab") for i in range(2)]
    R = 10.4; zr = f(R, .8) + .07; face(m, [(V1, .1, Z), (R, .1, zr), (R, 1.3, zr), (V1, 1.3, Z)], "#93ae9f", (0, 0, 1)); face(m, [(V1, 1.3, -1.2), (R, 1.3, -1.2), (R, 1.3, zr), (V1, 1.3, Z)], "#7f9a8e", (0, 1, 0)); corrimao(p, [(2.1, 1.25, Z), (V1, 1.25, Z), (R, 1.25, zr)], "#dfe5e1"); corrimao(p, [(V0 + .1, 1.25, Z), (-2.1, 1.25, Z)], "#dfe5e1"); ret(2.0, R - .5, 1.18, 1.3); ret(V0, -2.0, 1.18, 1.3)
    manto(m, -X - 1.8, X + .6, 1.3, 4.3, f, "#a9b4ab"); manto(m, -X - 1.8, -X, F, 1.3, f, "#a9b4ab", n=2, k=6)
    # Mureta e grade branca quadriculada, com os portões de correr abertos.
    yg = 3.2
    def grade(a, b, h=1.9, y=yg):
        n = max(1, round((b - a) / 1.7))
        for i in range(n):
            c, e = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; z = f((c + e) / 2, y); cubo(m, c, e, y - .08, y + .08, z - .4, z + .28, "#6f7b74"); grade_ferro(p, (c, y), (e, y), z + .28, h, "#eef1ee", .16); [cubo(p, c, e, y - .012, y + .012, z + .28 + k * .24, z + .3 + k * .24, "#eef1ee") for k in range(1, 7)]; cubo(p, c - .04, c + .04, y - .04, y + .04, z, z + h + .3, "#eef1ee"); circ((c + e) / 2, y, .8)
    grade(-X - 1.7, -X - .1); grade(-5.2, -2.0); grade(2.0, X + .5); grade(-9.6, -5.4, 2.0, yg - .3); grade(2.2, 5.6, 2.0, yg + .3)
    tronco(p, (4.0, 4.6, -.6), (4.0, 4.6, 2.6), .04, .04, "#b9bdbb", 6); cubo(p, 3.7, 4.3, 4.6, 4.63, 1.8, 2.75, "#f4f5f3"); cubo(p, 3.77, 4.23, 4.63, 4.65, 2.25, 2.7, "#c83a34"); cubo(p, 3.85, 4.15, 4.65, 4.67, 2.33, 2.62, "#f4f5f3"); circ(4, 4.6, .1)
    for x, y, a, t in ((2.6, .3, 0, "#2c3f6a"), (-.7, 3.9, 180, "#f3f2ee"), (-7.4, 1.9, 90, "#f3f2ee"), (-6.5, 1.9, 270, "#f3f2ee"), (6.6, 4.5, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    g[4]["z"] = -3  # Está na calçada, abaixo da cota do lugar: desce até o chão.
    for n_, k, perto in (("policintra_predio", m, False), ("policintra_detalhes", p, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-nova-cintra", id_cartografia="299", titulo="Policlínica Nova Cintra", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=50, distancia_lod=100, excluir_pontos=[[-1160.5, 1336.2]], sem_arvores=[],
           pisos=[{"borda": [[V0, -1.0], [V1, -1.0], [V1, 1.3], [V0, 1.3]], "z": Z}],
           spawn={"pos_local": [0, 4.4], "park_local": [0, 8], "foto_frente_local": [-9, 9], "foto_frente_altura": 2.0, "foto_iso_local": [-16, 26], "foto_iso_altura": 13})


def policlinica_jabaquara():
    placa_policlinica("poli-jabaquara", ["Jabaquara"], (112, 190, 142)); g = random.Random(292)
    im = Image.new("RGB", (1024, 128), (46, 100, 100)); d = ImageDraw.Draw(im); [d.polygon([(20 + i * 5, 30 + i * 22), (112 - i * 5, 30 + i * 22), (106 - i * 5, 44 + i * 22), (26 + i * 5, 44 + i * 22)], fill=(22, 40, 84)) for i in range(4)]; texto(d, (574, 64), "FUNDAÇÃO LUSÍADA", 88, (22, 40, 84), 850); grava(im, "poli-lusiada")
    pastilha("poli-petroleo", (46, 100, 100), 5, (62, 116, 114), 32)
    im = Image.new("RGB", (256, 256), (206, 209, 208)); d = ImageDraw.Draw(im); [(d.rectangle((0, j * 16, 255, j * 16 + 4), fill=(150, 155, 155)), d.rectangle((0, j * 16 + 5, 255, j * 16 + 7), fill=(182, 187, 186)), d.rectangle((0, j * 16 + 13, 255, j * 16 + 15), fill=(224, 227, 226))) for j in range(16)]; grava(im, "poli-brise"); centro, giro = [499.5, 1081.0], 6.0; m, p, v = Malha(), Malha(), Malha()
    X, F, Z, V, H = 9.3, -53.5, 1.9, 5.3, 12.4; PE, BR = "#2f6866", "#eef0ee"
    # Embasamento, térreo recuado e o volume suspenso revestido de pastilha.
    cubo(m, -X, X, F, 0, 0, Z, PE, "#c4c6c2"); cubo(m, -X, X, F, -5.0, Z, V, BR); cubo(m, -X, X, F, 0, V, H, PE, "#c3c9cb"); sob(m, -X, X, -5.0, 0, V, "#f3f3f0")
    ret(-X, X, F, -5.0); ret(-X, -4.3, -.12, 0); ret(4.3, X, -.12, 0); ret(-X, -X + .1, -5, 0); ret(X - .1, X, -5, -3.2); ret(X - .1, X, -1.4, 0)
    painel((-X, 0), (X, 0), V, H, "poli_petroleo", u=6, v=2.4, off=.02); painel((-X, 0), (-4.2, 0), 0, Z, "poli_petroleo", u=1.7, v=.6, off=.02); painel((4.2, 0), (X, 0), 0, Z, "poli_petroleo", u=1.7, v=.6, off=.02)
    for a, b in (((X, 0), (X, F)), ((-X, F), (-X, 0))): painel(a, b, V, H, "poli_brise", u=18, v=3, off=.02)
    # Moldura clara da frente, com as abas inclinadas que descem até o jardim, e a casa de máquinas verde no telhado.
    for s in (-1, 1):
        a, b = s * X, s * (X + .55); P = [(a, 0, H + .5), (a, .25, H + .5), (a, 1.5, 0), (a, 0, 0)]; Q = [(b, *q[1:]) for q in P]; face(m, Q, "#dfe2df", (s, 0, 0)); face(m, P, "#d3d7d4", (-s, 0, 0)); face(m, [P[1], Q[1], Q[2], P[2]], "#e6e9e6", (0, 1, .1)); face(m, [P[0], Q[0], Q[1], P[1]], "#e6e9e6", (0, 0, 1)); face(m, [P[0], Q[0], Q[3], P[3]], "#d3d7d4", (0, -1, 0)); ret(*sorted((a, b)), 0, 1.5)
    cubo(m, -3.2, X - .3, -33.0, -15.0, H, H + 2.7, PE, "#d9dcda"); [painel(a, b, H, H + 2.7, "poli_petroleo", u=u, v=.9, off=.02) for a, b, u in (((-3.2, -15), (X - .3, -15), 4), ((X - .3, -15), (X - .3, -33), 6), ((-3.2, -33), (-3.2, -15), 6))]
    [cubo(m, X - .28, X - .24, y, y + 2.2, H + 1.0, H + 2.1, "#46585c") for y in (-31, -27.6, -20)]; [cubo(m, -3.27, -3.22, y, y + 2.2, H + .1 + k, H + 2.1, "#46585c") for y, k in ((-30, .9), (-22, .9), (-17.6, 0))]
    for i in range(24): x = -X + .5 + i * .78; cubo(p, x, x + .07, -14.8, -.4, H, H + .07, "#aab1b3")
    for a in (-X + .15, X - .15): cubo(m, a - .15, a + .15, F, 0, H, H + .5, "#dfe2df")
    cubo(m, -X, X, -.3, 0, H, H + .5, "#dfe2df"); cubo(m, -X, X, F, F + .3, H, H + .5, "#dfe2df")
    # Nos lados, os brises cobrem os andares de cima; janelas em fita só nos fundos.
    for z in (6.7, 9.9):
        for i in range(5): x = -7.4 + i * 3.7; cubo(m, x - 1.2, x + 1.2, F - .05, F, z, z + 1.3, "#46585c")
    for s in (-1, 1): [cubo(m, *sorted((s * X, s * (X + .05))), y, y + 2.6, Z + 1.2, Z + 2.5, "#46585c") for y in range(-50, -8, 5)]
    # Pilares, portas de vidro, balcão e luminárias da varanda de entrada.
    for x in (-6.2, -2.0): tronco(m, (x, -1.0, Z), (x, -1.0, V), .24, .24, "#f3f3f0", 14); circ(x, -1.0, .28)
    cubo(m, 2.4, 3.3, -1.4, -.6, Z, V, "#f3f3f0"); ret(2.4, 3.3, -1.4, -.6); cubo(m, 7.6, 8.4, -1.4, -.6, Z, V, "#f3f3f0"); ret(7.6, 8.4, -1.4, -.6)
    for a, b in ((-3.6, -.9), (-.3, 2.6)): cubo(m, a, b, -5.0, -4.93, Z, V - .5, "#dfe3e1"); cubo(m, a + .08, b - .08, -4.93, -4.9, Z + .05, V - .6, "#33464a"); cubo(p, (a + b) / 2 - .03, (a + b) / 2 + .03, -4.9, -4.87, Z, V - .6, "#dfe3e1"); cubo(p, a + .08, b - .08, -4.9, -4.87, Z + 1.0, Z + 1.08, "#58ad6c")
    cubo(m, 4.0, 8.2, -5.0, -4.95, Z + 1.0, V - .6, "#4b5d61"); [cubo(p, x - .4, x + .4, y - .1, y + .1, V - .07, V - .02, "#fffbe4") for x in (-7, -3, 1, 5) for y in (-3.6, -1.6)]
    # Escadaria de onze degraus com três corrimãos duplos.
    for i in range(11): cubo(m, -4.2, 4.2, i * .32 - .02, (i + 1) * .32, 0, Z - (i + 1) * Z / 11.5, "#4f8a7f", "#6aa598")
    for x in (-4.0, -1.35, 1.35, 4.0): corrimao(p, [(x, .05, Z), (x, 3.6, .02)], "#dfe5e6", passo=1.8)
    for a, b in ((-X + .1, -4.3), (4.3, X - .1)): corrimao(p, [(a, -.08, Z), (b, -.08, Z)], "#e9edec", h=1.05, passo=1.6, travas=(.25, .5, .75, 1.0))
    for s in (-1, 1): ret(*sorted((s * 4.0, s * 4.1)), 0, 3.5)
    painel((-3.2, 0), (2.6, 0), 8.0, 9.5, "poli_jabaquara", off=.16); cubo(m, -3.3, 2.5, .03, .15, 7.88, 9.42, "#2e6b4a"); painel((-7.4, 0), (4.6, 0), 6.0, 7.5, "poli_lusiada", off=.05)
    # Jardim da frente: passeio de cimento, canteiros gramados com borda verde e palmeirinhas.
    cubo(m, -3.4, 4.4, 3.5, 14.4, -.2, .06, "#c9c4b6", "#d6d1c3")
    for a, b, c, e in ((-X, -4.0, 3.6, 13.6), (5.0, 10.5, 3.6, 9.1), (5.0, X + 3, 10.7, 13.6)): cubo(m, a, b, c, e, -.2, .2, PE, "#6f8f4a"); ret(a, b, c, e)
    # Rampa em cotovelo, da calçada até o lado direito da varanda, com corrimãos brancos.
    R1, R2 = lambda x: .06 + .8 * min(1, max(0, (x - 4.6) / 6)), lambda y: .86 + (Z - .86) * min(1, max(0, (9.1 - y) / 10.5))
    for i in range(8): x = 4.6 + i * .74; cubo(m, x, x + .74, 9.1, 10.7, -.2, R1(x + .37), "#c4c1b7", "#d2cfc5")
    cubo(m, 10.5, 12.2, 9.1, 10.7, -.2, .86, "#c4c1b7", "#d2cfc5"); cubo(m, X, 12.2, -3.2, -1.4, -.2, Z, "#c4c1b7", "#d2cfc5")
    for i in range(14): y = 9.1 - i * .75; cubo(m, 10.5, 12.2, y - .75, y, -.2, R2(y - .375), "#c4c1b7", "#d2cfc5")
    for L in ([(4.7, 9.15, .06), (10.55, 9.15, .86), (10.55, -1.4, Z), (X + .6, -1.4, Z)], [(4.7, 10.65, .06), (12.15, 10.65, .86), (12.15, -3.15, Z), (X, -3.15, Z)]): corrimao(p, L, "#e9edec", h=1.0, passo=1.2, r=.03, travas=(.3, .6, 1.0))
    ret(4.7, 10.55, 9.1, 9.2); ret(4.7, 12.2, 10.6, 10.7); ret(10.5, 10.6, -1.4, 9.15); ret(12.1, 12.2, -3.2, 10.65); ret(X, 10.55, -1.45, -1.35); ret(X, 12.2, -3.2, -3.1)
    cubo(m, -X, -4.2, 0, 3.6, -.2, .05, "#6f8f4a", "#7a9a52"); cubo(m, 4.2, 10.5, 0, 3.6, -.2, .05, "#6f8f4a", "#7a9a52")
    for i in range(60): a, b, c, e = g.choice(((-X + .4, -4.4, 4, 13.2), (5.4, 10.1, 4, 8.7), (5.4, X + 2.6, 11.1, 13.2))); folhagem_baixa(v, g.uniform(a, b), g.uniform(c, e), g, g.uniform(.4, .9), 10, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#6f8f3e", "#87a24c", "#4f7434"))))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(9.5, -7.0, 8.0, "inga"), (11, -13.5, 15.0, "inga")]; plantar([W(-16, 1), W(13, 1), W(13, 16), W(-16, 16)], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A]); [circ(x, y, .3) for _, x, y, _ in A]
    for x, y, a, t in ((-1.0, -3.4, 0, "#2c3f6a"), (-.6, 5.4, 180, "#f3f2ee"), (.6, 5.6, 180, "#f3f2ee"), (3.2, 9.0, 90, "#f3f2ee"), (4.1, 9.0, 270, "#f3f2ee"), (-2.4, 12.6, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("polijabaquara_predio", m, False), ("polijabaquara_detalhes", p, True), ("polijabaquara_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    esc = [{"borda": [[-4.2, i * .32], [4.2, i * .32], [4.2, (i + 1) * .32], [-4.2, (i + 1) * .32]], "z": round(Z - (i + 1) * Z / 11.5, 3)} for i in range(11)]
    salvar("policlinica-jabaquara", id_cartografia="292", titulo="Policlínica Jabaquara", centro=centro, giro_graus=giro, raio_visivel=460, raio_colisao=75, distancia_lod=110, excluir_pontos=[[504.6, 1064.6], [500.0, 1053.0]], sem_arvores=[],
           pisos=[{"borda": [[-X, -5.0], [X, -5.0], [X, 0], [-X, 0]], "z": Z}] + esc
           + [{"borda": [[4.6 + i * .74, 9.1], [5.34 + i * .74, 9.1], [5.34 + i * .74, 10.7], [4.6 + i * .74, 10.7]], "z": round(R1(4.97 + i * .74), 3)} for i in range(8)]
           + [{"borda": [[10.5, 9.1], [12.2, 9.1], [12.2, 10.7], [10.5, 10.7]], "z": .86}, {"borda": [[X, -3.2], [12.2, -3.2], [12.2, -1.4], [X, -1.4]], "z": Z}]
           + [{"borda": [[10.5, 8.35 - i * .75], [12.2, 8.35 - i * .75], [12.2, 9.1 - i * .75], [10.5, 9.1 - i * .75]], "z": round(R2(8.725 - i * .75), 3)} for i in range(14)],
           spawn={"pos_local": [.5, 13], "park_local": [0, 19], "foto_frente_local": [4, 20], "foto_frente_altura": 2.2, "foto_iso_local": [-20, 34], "foto_iso_altura": 18})


def instituto_mulher():
    im = Image.new("RGB", (192, 768), (244, 245, 243)); d = ImageDraw.Draw(im); d.rectangle((0, 178, 192, 188), fill=(46, 107, 74)); d.polygon([(70, 28), (122, 28), (122, 72), (96, 100), (70, 72)], fill=(200, 62, 50)); texto(d, (96, 140), "Santos", 44, (70, 78, 80), 170)
    t = Image.new("RGB", (560, 180), (244, 245, 243)); e = ImageDraw.Draw(t); texto(e, (280, 58), "INSTITUTO DA", 74, (58, 66, 70), 530); texto(e, (280, 132), "MULHER E GESTANTE", 48, (58, 66, 70), 530); im.paste(t.rotate(90, expand=True), (6, 198)); grava(im, "poli-instituto")
    pastilha("poli-jade", (52, 112, 92), 7, (158, 188, 176)); centro, giro = [1833.8, 2533.8], 95.0; m, p = Malha(), Malha(); g = random.Random(324); X, H, F = 3.35, 9.4, -28.0; VD, BR = "#4b8a76", "#eceeea"
    # Corpo comprido atrás e o pórtico em cunha de pastilha verde na frente.
    cubo(m, -3.6, 3.6, F, -1.6, 0, 7.2, BR, "#a5715e"); ret(-3.6, 3.6, F, -1.6); cubo(m, -X, X, -2.2, -1.5, 0, H - .5, VD, TELHA); I, ZI = 1.85, 8.3
    for s in (-1, 1):
        q = [(s * X, .0), (s * I, -1.5)] if s < 0 else [(s * I, -1.5), (s * X, .0)]; painel(*q, 0, H, "poli_jade", u=1.1, v=4.7, off=.02); L = [(s * X, 0), (s * X, -1.6)] if s > 0 else [(s * X, -1.6), (s * X, 0)]; painel(*L, 0, H, "poli_jade", u=.8, v=4.7, off=.02); ret(*sorted((s * I, s * X)), -1.6, 0)
    face(m, [(-X, 0, H), (X, 0, H), (I, -1.5, ZI), (-I, -1.5, ZI)], "#3f7a68", (0, 1, -1)); face(m, [(-X, .03, H - .02), (X, .03, H - .02), (X, .03, H + .1), (-X, .03, H + .1)], "#3f7a68", (0, 1, 0)); face(m, [(-X, .03, H + .1), (X, .03, H + .1), (X, -2.2, H + .1), (-X, -2.2, H + .1)], TELHA, (0, 0, 1))
    cubo(m, -I, I, -1.55, -1.5, 0, ZI, BR)
    # Janela em proa no andar de cima: duas folhas de vidro que se encontram no meio.
    B, T, Y = 4.4, 7.75, .55
    for s in (-1, 1):
        a, b = (s * I, -1.5), (0, Y); N = (s * (Y + 1.5), I, 0); q = lambda t, o=0: (a[0] + (b[0] - a[0]) * t + N[0] * o, a[1] + (b[1] - a[1]) * t + N[1] * o); Q = lambda t0, t1, z0, z1, cor, o: face(m, [(*q(t0, o), z0), (*q(t1, o), z0), (*q(t1, o), z1), (*q(t0, o), z1)], cor, N)
        Q(0, 1, B, T, BR, 0); Q(.06, .92, B + .85, T - .4, "#23303a", .008)
        for t in (.06, .35, .64, .92): Q(t - .012, t + .012, B + .85, T - .4, "#15191c", .014)
        for z in (B + .85, B + 1.75, T - .4): Q(.06, .92, z - .03, z + .03, "#15191c", .014)
    face(m, [(-I, -1.5, B), (I, -1.5, B), (0, Y, B)], "#d9dcd8", (0, 0, -1)); face(m, [(-I, -1.5, T), (I, -1.5, T), (0, Y, T)], "#cfd2ce", (0, 0, 1))
    # Porta de vidro, bandeira com persiana e barra verde.
    cubo(m, -I + .1, I - .1, -1.5, -1.44, 0, 4.1, "#dfe3e1"); cubo(m, -I + .18, -.03, -1.44, -1.41, .05, 2.75, "#33424a"); cubo(m, .03, I - .18, -1.44, -1.41, .05, 2.75, "#33424a"); cubo(m, -I + .18, I - .18, -1.44, -1.41, 2.9, 4.0, "#9fb0b2"); [cubo(p, -I + .18, I - .18, -1.41, -1.4, 2.95 + k * .13, 3.0 + k * .13, "#dfe5e4") for k in range(8)]; cubo(p, -I + .18, I - .18, -1.41, -1.39, 1.2, 1.29, "#4fa843"); tronco(p, (1.0, -1.4, 1.95), (1.0, -1.385, 1.95), .19, .19, "#dff0f4", 14)
    painel((-3.05, .02), (-2.15, -.82), 3.2, 6.8, "poli_instituto", off=.12)
    # Portões laterais, passarela com corrimãos claros, vagas e a moto.
    for s in (-1, 1): cubo(m, *sorted((s * X, s * 4.35)), -.9, -.75, 0, 3.0, BR); ret(*sorted((s * X, s * 4.35)), -.9, -.75); cubo(m, s * 4.35 - .1, s * 4.35 + .1, -.9, 7.0, 0, 2.6, "#d9d6cc"); ret(s * 4.35 - .1, s * 4.35 + .1, -.9, 7.0)
    cubo(m, -4.3, 4.3, -1.5, 7.2, -.2, .05, "#b9bcb9", "#a9adab"); cubo(m, -1.7, 1.7, -1.5, 1.6, 0, .32, "#c4bfb2", "#cfc9bb"); face(m, [(-1.7, 1.6, .32), (1.7, 1.6, .32), (1.7, 6.2, .06), (-1.7, 6.2, .06)], "#cfc9bb", (0, 0, 1)); [face(m, [(s * 1.7, 1.6, 0), (s * 1.7, 6.2, 0), (s * 1.7, 6.2, .06), (s * 1.7, 1.6, .32)], "#b5b0a3", (s, 0, 0)) for s in (-1, 1)]
    for x in (-1.6, 0.0, 1.6): corrimao(p, [(x, -.2 if x else .6, .32), (x, 1.6, .32), (x, 6.0, .06)], "#eceeec", passo=1.5); [circ(x, y, .16) for y in (.6, 1.4, 2.2, 3.0, 3.8, 4.6, 5.4)]
    for x in (2.0, 4.1): face(m, [(x - .05, 1.0, .07), (x + .05, 1.0, .07), (x + .05, 6.4, .07), (x - .05, 6.4, .07)], "#e0ab3a", (0, 0, 1))
    cubo(m, 2.4, 3.7, 3.4, 4.9, .05, .065, "#2f74b8"); moto(p, 3.1, 1.6, "#2a2d31"); moto(p, -3.0, 1.4, "#e9ebea")
    for x, y, a, t in ((-.8, 2.4, 180, "#f3f2ee"), (.8, -.6, 0, "#2c3f6a"), (-3.0, 4.4, 90, "#f3f2ee"), (-2.2, 4.4, 270, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("poliinstituto_predio", m, False), ("poliinstituto_detalhes", p, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("instituto-da-mulher-e-gestante", id_cartografia="324", titulo="Instituto da Mulher e Gestante", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=45, distancia_lod=100, excluir_pontos=[[1829.7, 2532.8], [1848.0, 2529.0]], sem_arvores=[],
           pisos=[{"borda": [[-1.7, -1.4], [1.7, -1.4], [1.7, 1.6], [-1.7, 1.6]], "z": .32}],
           spawn={"pos_local": [-3, 6.6], "park_local": [0, 12.5], "foto_frente_local": [4, 11], "foto_frente_altura": 2.0, "foto_iso_local": [14, 22], "foto_iso_altura": 14})


LUGARES = {"policlinica-jabaquara": policlinica_jabaquara, "instituto-da-mulher-e-gestante": instituto_mulher, "policlinica-monte-serrat": policlinica_monte_serrat, "policlinica-nova-cintra": policlinica_nova_cintra}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
