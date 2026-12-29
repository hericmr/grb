#!/usr/bin/env python3
"""Escolas históricas. Colégio Canadá, art déco de 1935, na Rua Mato Grosso, 163.

Frente pela foto do inventário de estilos do Condepasa e por três fotos do Novo Milênio; planta em E pelo
telhado visto no satélite CBERS-4A. Uso: python3 lugares_lote11.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from lugares_lote9 import janela
from lugares_lote10 import face, telhas
from malha_util import Malha, rgb

CREME, VIVO, SOMBRA, GRADE = "#e6dcae", "#efe7c2", "#cfc598", "#3d4243"


def nervuras(m, x0, x1, y, z0, z1, passo=.42):
    """Frisos verticais finos do reboco art déco, na face para +Y."""
    n = max(1, round((x1 - x0) / passo))
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; face(m, [(x - .07, y + .035, z0), (x + .07, y + .035, z0), (x + .07, y + .035, z1), (x - .07, y + .035, z1)], VIVO, (0, 1, 0)); face(m, [(x + .07, y, z0), (x + .1, y + .001, z0), (x + .1, y + .001, z1), (x + .07, y, z1)], SOMBRA, (0, 1, 0))


def vitral(m, x0, x1, z0, z1, y, g):
    """Janela larga com basculante no meio e quadros de vidro colorido em volta."""
    cubo(m, x0 - .12, x1 + .12, y, y + .1, z0 - .14, z0, VIVO); n, k = 6, 5
    for i in range(n):
        for j in range(k): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; c, d = z0 + (z1 - z0) * j / k, z0 + (z1 - z0) * (j + 1) / k; face(m, [(a + .02, y + .03, c + .02), (b - .02, y + .03, c + .02), (b - .02, y + .03, d - .02), (a + .02, y + .03, d - .02)], g.choice(("#39444a", "#465058", "#6b5a3a", "#5d6b58", "#7d6b45", "#3d474c")), (0, 1, 0))
    face(m, [(x0, y + .02, z0), (x1, y + .02, z0), (x1, y + .02, z1), (x0, y + .02, z1)], "#23282b", (0, 1, 0)); w = (x1 - x0) / 6; janela(m, x0 + w * 2, x1 - w * 2, z0 + (z1 - z0) * .2, z1 - (z1 - z0) * .2, y + .04, 1, 5, "#4a5356")


def fresta(m, x, larg, z0, z1, y):
    janela(m, x - larg / 2, x + larg / 2, z0, z1, y + .02, 1, 7, "#5b5f58"); cubo(m, x - larg / 2 - .06, x + larg / 2 + .06, y, y + .12, z0 - .12, z0, VIVO)


def pilar(m, x, larg, y, z, brasao=True):
    cubo(m, x - larg / 2, x + larg / 2, y - .2, y + .28, 0, z, CREME, VIVO); cubo(m, x - larg / 2 - .1, x + larg / 2 + .1, y - .3, y + .38, z, z + .22, VIVO, VIVO); cubo(m, x - larg * .28, x - larg * .1, y + .28, y + .32, .2, z - 1.6, VIVO); cubo(m, x + larg * .1, x + larg * .28, y + .28, y + .32, .2, z - 1.6, VIVO)
    if brasao:  # brasão em relevo no alto do pilar
        cubo(m, x - larg * .36, x + larg * .36, y + .28, y + .33, z - 1.25, z - .15, "#d8d6cc"); m.tri([(x + math.cos(a) * larg * .24, y + .36, z - .66 + math.sin(a) * .42) for a in [i * math.tau / 10 for i in range(10)]][::-1], "#aeada4"); [cubo(m, x + s * larg * .2 - .05, x + s * larg * .2 + .05, y + .34, y + .38, z - .95, z - .4, "#c6c5bb") for s in (-1, 0, 1)]


def escalonado(m, degraus, y0, y1, base):
    """Frontão em degraus: (meia largura, altura) do mais largo ao mais estreito, em torno de x = cx."""
    cx, D = degraus
    for i, (w, z) in enumerate(D): z0 = base if i == 0 else D[i - 1][1]; cubo(m, cx - w, cx + w, y0, y1, z0, z, CREME, VIVO); cubo(m, cx - w - .05, cx + w + .05, y0 - .05, y1 + .07, z - .14, z, VIVO, VIVO)


def canada():
    im = Image.new("RGB", (1024, 96), (239, 231, 194)); texto(ImageDraw.Draw(im), (512, 50), "ESCOLA  ESTADUAL  CANADÁ", 66, (96, 88, 62), 980); grava(im, "canada-nome")
    centro, giro = [1453.2, 3755.4], 185.2; g = random.Random(18); m, v = Malha(), Malha(); B, Z = 1.35, 9.7; F, C = 6.4, 8.0
    prisma_poli(m, [(-30, -27), (30, -27), (30, 10.4), (-30, 10.4)], 0, .05, "#8b8a80", "#a5a296")
    # Corpo em E, com porão alto.
    corpo = ((-19.2, 19.2, -5, F), (-26.4, -19.2, -5, F + .5), (19.2, 26.4, -5, F + .5), (-26.4, -17.4, -25, -5), (17.4, 26.4, -25, -5), (-4.2, 4.2, -22, -5))
    for x0, x1, y0, y1 in corpo: cubo(m, x0, x1, y0, y1, 0, Z, CREME, "#9a8f76"); cubo(m, x0 - .06, x1 + .06, y0 - .06, y1 + .06, 0, B, SOMBRA, VIVO); ret(x0 - .1, x1 + .1, y0 - .1, y1 + .1)
    def lado(x0, x1, z0, z1):  # janelas nas faces que não dão para a rua
        o = Malha(); L = math.dist(x0, x1); k = max(1, int(L / 3.4)); [janela(o, L * (i + .5) / k - .95, L * (i + .5) / k + .95, z0, z1, .02, 3, 5, "#6a6f66") for i in range(k)]
        junta(m, o, *x0, 0, math.degrees(math.atan2(x1[1] - x0[1], x1[0] - x0[0])))
    for a, b in (((26.4, F), (26.4, -25)), ((-26.4, -25), (-26.4, F)), ((26.4, -25), (17.4, -25)), ((-17.4, -25), (-26.4, -25)), ((17.4, -25), (17.4, -5)), ((-17.4, -5), (-17.4, -25)), ((4.2, -5), (4.2, -22)), ((-4.2, -22), (-4.2, -5)), ((4.2, -22), (-4.2, -22)), ((17.4, -5), (4.2, -5)), ((-4.2, -5), (-17.4, -5))):
        for z in (2.3, 6.4): lado(a, b, z, z + 2.0)
    # Telhados de barro escurecido: o da frente corre ao longo da rua e os das alas saem para trás.
    T = lambda p, q_, r, s, f=6: telhas(m, p, q_, r, s, g, .5, f); e = .7; zc = Z + 2.7
    T((-26.4 - e, F + e, Z), (26.4 + e, F + e, Z), (21, .7, zc), (-21, .7, zc)); T((-26.4 - e, -5 - e, Z), (26.4 + e, -5 - e, Z), (21, .7, zc), (-21, .7, zc))
    for s in (-1, 1): T((s * (26.4 + e), F + e, Z), (s * (26.4 + e), -5 - e, Z), (s * 21, .7, zc), (s * 21, .7, zc))
    for x0, x1, y0 in ((-26.4, -17.4, -25), (17.4, 26.4, -25), (-4.2, 4.2, -22)):
        cx, w = (x0 + x1) / 2, (x1 - x0) / 2; h = Z + .25 + (w + e) * .42; T((x0 - e, 0, Z + .02), (x0 - e, y0 - e, Z + .02), (cx, y0 + w, h), (cx, 0, h)); T((x1 + e, 0, Z + .02), (x1 + e, y0 - e, Z + .02), (cx, y0 + w, h), (cx, 0, h)); T((x0 - e, y0 - e, Z + .02), (x1 + e, y0 - e, Z + .02), (cx, y0 + w, h), (cx, y0 + w, h))
        face(m, [(x0 - e, 0, Z), (x1 + e, 0, Z), (x1 + e, y0 - e, Z), (x0 - e, y0 - e, Z)], "#c9bf9a", (0, 0, -1))
    face(m, [(-27.1, F + e, Z - .02), (27.1, F + e, Z - .02), (27.1, -5.7, Z - .02), (-27.1, -5.7, Z - .02)], "#c9bf9a", (0, 0, -1)); cubo(m, -27.1, -8.6, F + e - .04, F + e + .1, Z - .16, Z + .04, "#d8cfa8"); cubo(m, 8.6, 27.1, F + e - .04, F + e + .1, Z - .16, Z + .04, "#d8cfa8")
    # Bloco central, saliente, com frontão em degraus e seis frestas sobre a marquise.
    cubo(m, -8.6, 8.6, F - .2, C, 0, 11.0, CREME, VIVO); ret(-8.9, 8.9, F, C + .3); cubo(m, -4.2, 4.2, C - .1, C + .22, 0, 11.4, CREME); cubo(m, -8.66, 8.66, F, C + .05, 0, B, SOMBRA); D = C + .22
    escalonado(m, (0, [(8.6, 11.5), (7.6, 11.95), (6.7, 12.4), (5.6, 12.9)]), F + .8, C, 11.0); escalonado(m, (0, [(4.2, 13.7), (3.3, 14.3), (2.4, 14.8), (1.3, 15.4)]), F + .8, D, 11.4)
    for s in (-1, 1):
        nervuras(m, s * 6.4 - 1.7, s * 6.4 + 1.7, C, B + .1, 2.3); nervuras(m, s * 6.4 - 1.7, s * 6.4 + 1.7, C, 4.75, 6.3); nervuras(m, s * 6.4 - 1.7, s * 6.4 + 1.7, C, 9.2, 11.1); vitral(m, s * 6.4 - 1.15, s * 6.4 + 1.15, 2.45, 4.6, C, g); vitral(m, s * 6.4 - 1.15, s * 6.4 + 1.15, 6.45, 8.6, C, g); cubo(m, s * 6.4 - 1.5, s * 6.4 + 1.5, C, C + .32, 8.95, 9.12, VIVO, VIVO)
        cubo(m, s * 6.4 - .42, s * 6.4 + .42, C, C + .1, 10.4, 11.5, "#d9dcd8"); pilar(m, s * 4.35, 1.05, D, 13.35); pilar(m, s * 8.45, 1.05, C, 12.1)
        fresta(m, s * 2.75, .62, B + .75, 4.35, D); fresta(m, s * 1.55, .6, 11.65, 12.75, D)
    fresta(m, 0, .95, 11.65, 13.0, D); nervuras(m, -3.6, 3.6, D, 4.95, 6.25); nervuras(m, -3.6, 3.6, D, 9.5, 11.45); nervuras(m, -1.1, 1.1, D, 13.2, 14.7); cubo(m, -.55, .55, D, D + .1, 13.5, 14.9, "#d9dcd8"); cubo(m, -.06, .06, D + .1, D + .14, 13.8, 14.7, "#7a7868")
    for i in range(6): fresta(m, -2.95 + i * 1.18, .72, 6.4, 8.75, D); cubo(m, -3.62 + i * 1.18, -3.46 + i * 1.18, D, D + .12, 6.3, 9.0, VIVO)
    cubo(m, -3.9, 3.9, D, D + .4, 9.15, 9.35, VIVO, VIVO); cubo(m, -4.0, 4.0, D, D + 1.7, 4.62, 4.86, VIVO, "#8d8872"); [cubo(m, s * 3.4 - .12, s * 3.4 + .12, D, D + 1.2, 4.35, 4.62, SOMBRA) for s in (-1, 1)]; painel((-2.6, D + 1.7), (2.6, D + 1.7), 4.64, 4.85, "canada_nome", off=.02)
    for w, h in ((1.75, 2.35), (1.55, 2.6), (1.3, 2.85), (1.0, 3.05), (.6, 3.2)): cubo(m, -w, w, D - .02, D + .04 + (1.75 - w) * .05, B, B + h, "#8b8a72" if w == 1.75 else "#59645d")
    for i in range(7): x = -1.35 + i * .45; cubo(m, x - .02, x + .02, D + .1, D + .13, B + .1, B + 2.4, "#a7ada0"); [m.tri([(x - .2, D + .125, B + .3 + k * .7), (x + .2, D + .125, B + .55 + k * .7), (x + .2, D + .125, B + .6 + k * .7), (x - .2, D + .125, B + .35 + k * .7)][::-1], "#a7ada0") for k in range(3)]
    for i in range(8): cubo(m, -3.0 - i * .08, 3.0 + i * .08, D, D + .22 * (8 - i), i * B / 8, (i + 1) * B / 8, "#c0a583", "#cdb494")
    # Trechos laterais: frestas em trios entre pilastras, e os pavilhões das pontas com frontão próprio.
    for s in (-1, 1):
        for x in (10.6, 13.9, 17.2):
            for dx in (-.95, 0, .95): [fresta(m, s * (x + dx), .66, z, z + 2.3, F) for z in (2.3, 6.35)]
            cubo(m, s * (x + 1.66) - .16, s * (x + 1.66) + .16, F, F + .16, 0, Z - .1, VIVO); nervuras(m, s * x - 1.4, s * x + 1.4, F, 4.8, 6.15)
        X, y = s * 22.8, F + .5; cubo(m, X - 3.6, X + 3.6, y - .9, y, Z, 10.6, CREME, VIVO); escalonado(m, (X, [(3.6, 10.9), (2.7, 11.35), (1.9, 11.8), (1.0, 12.2)]), y - .9, y, 10.6)
        for k in range(5): [fresta(m, X - 2.3 + k * 1.15, .7, z, z + 2.4, y) for z in (2.3, 6.35)]
        cubo(m, X - 2.9, X + 2.9, y, y + .3, 9.0, 9.18, VIVO, VIVO); nervuras(m, X - 2.7, X + 2.7, y, 4.85, 6.1); nervuras(m, X - 2.7, X + 2.7, y, 9.3, 10.6); [pilar(m, X + k * 3.35, .75, y, 11.0) for k in (-1, 1)]; cubo(m, X - .4, X + .4, y, y + .08, 10.75, 11.7, "#d9dcd8")
    # Muro com pilares e grade de ferro, portão no meio.
    P = [-29.7, -25.6, -21.5, -17.4, -13.3, -9.2, -5.4, -1.9, 1.9, 5.4, 9.2, 13.3, 17.4, 21.5, 25.6, 29.7]; Y = 10.3
    for x in P: h = 1.95 if abs(x) > 3 else 2.05; cubo(m, x - .24, x + .24, Y - .24, Y + .24, 0, h, CREME); m.loft([(h, .3, .3), (h + .1, .3, .3, VIVO), (h + .26, .06, .06, VIVO)], VIVO, x, Y); circ(x, Y, .3)
    for a, b in zip(P, P[1:]):
        meio = a == -1.9; z0 = .06 if meio else .8
        if not meio: cubo(m, a + .24, b - .24, Y - .12, Y + .12, 0, .8, CREME, "#b8ae86"); ret(a, b, Y - .2, Y + .2)
        if meio: continue
        for z in (z0 + .12, 1.72): cubo(m, a + .24, b - .24, Y - .02, Y + .02, z - .02, z + .02, GRADE)
        n = int((b - a - .5) / .17); [cubo(m, a + .3 + (b - a - .6) * i / n - .012, a + .3 + (b - a - .6) * i / n + .012, Y - .012, Y + .012, z0, 1.86, GRADE) for i in range(n + 1)]
    for s in (-1, 1):  # folhas do portão abertas para dentro
        for z in (.2, 1.72): cubo(m, s * 1.64 - .02, s * 1.64 + .02, Y - 1.7, Y - .1, z - .02, z + .02, GRADE)
        [cubo(m, s * 1.64 - .012, s * 1.64 + .012, Y - .15 - i * .16, Y - .126 - i * .16, .1, 1.86, GRADE) for i in range(10)]
    for a, b in (((-29.8, 10), (-29.8, -26.8)), ((29.8, 10), (29.8, -26.8)), ((-29.8, -26.8), (29.8, -26.8))): x0, x1, y0, y1 = min(a[0], b[0]) - .1, max(a[0], b[0]) + .1, min(a[1], b[1]) - .1, max(a[1], b[1]) + .1; cubo(m, x0, x1, y0, y1, 0, 2.2, "#cfc7a4", "#a59d7c"); ret(x0, x1, y0, y1)
    for s in (-1, 1):
        for i in range(16): x = s * g.uniform(5.4, 28.6); folhagem_baixa(v, x, g.uniform(8.9, 9.8), g, g.uniform(.5, 1.2), 14)
        cubo(m, min(s * 5, s * 29.4), max(s * 5, s * 29.4), 8.75, 10.05, 0, .12, "#7c7a68", "#6b7f45")
    for x, y, a in ((.7, 12.0, 180), (-6.6, 11.9, 200), (-8.0, 12.1, 40), (10, -12, 0), (11, -13.2, 120), (-10.5, -14, 60)): em_pe(g, x, y, a); circ(x, y, .3)
    for n, k, perto in (("canada_escola", m, False), ("canada_mato", v, True)): k.salvar(n); malha(n, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(6.8, 13, 9.4, "inga"), (7.4, -21, 9.4, "inga"), (4.6, 23.5, 9.3, "inga"), (4.2, -12.2, 9.3, "palmeira"), (8, 11, -15, "jambolao"), (7.4, -10.6, -18, "jambolao")]; [circ(x, y, .35) for _, x, y, _ in A]
    plantar([W(*p) for p in ((-30, -27), (30, -27), (30, 10.6), (-30, 10.6))], [(h, *W(x, y), "fixa:" + e_) for h, x, y, e_ in A])
    salvar("escola-estadual-canada", id_cartografia="18", titulo="Colégio Canadá", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=42, distancia_lod=110, excluir_pontos=EXC, sem_arvores=[], pisos=[{"borda": [[-30, -27], [30, -27], [30, 10.4], [-30, 10.4]], "z": .05}],
           spawn={"pos_local": [0, 12.4], "park_local": [0, 17], "foto_frente_local": [0, 26], "foto_frente_altura": 3, "foto_iso_local": [-34, 36], "foto_iso_altura": 24})


EXC = [[1483.0, 3770.8], [1479.2, 3767.4], [1449.3, 3747.5], [1442.8, 3754.9], [1465.1, 3756.9], [1465.6, 3775.8], [1475.1, 3758.8], [1454.1, 3757.9], [1433.4, 3754.0], [1434.3, 3771.7], [1454.9, 3776.5], [1475.8, 3778.4]]  # caixas genéricas no lugar da escola


# ---------------------------------------------------------------- Lourdes Ortiz, na Rua Ricardo Pinto, 129
def escamas(m, x0, x1, y, z0, linhas=2, r=.24):
    """Mureta vazada de meias-luas de concreto, em fiadas desencontradas, com tampo azul."""
    n = round((x1 - x0) / (2 * r)); r = (x1 - x0) / n / 2
    for k in range(linhas + 1):
        for i in range(n if k % 2 == 0 else n - 1):
            cx, cz = x0 + r * (2 * i + 1 + k % 2), z0 + k * r * .95
            for j in range(5):
                a, b = math.pi * j / 5, math.pi * (j + 1) / 5
                for s in (-1, 1): face(m, [(cx + (r - e) * math.cos(t), y + s * .06, cz + (r - e) * math.sin(t)) for t, e in ((a, 0), (b, 0), (b, .075), (a, .075))], "#d9dcda" if (i + k) % 3 else "#c9cecc", (0, s, 0))
    z = z0 + (linhas + 1) * r * .95; cubo(m, x0, x1, y - .11, y + .11, z, z + .13, "#2f86b8", "#3b97c9"); cubo(m, x0, x1, y - .11, y + .11, 0, z0, "#8f918c", "#a9aaa4"); return z + .13


def alambrado(m, a, b, y, z0, z1):
    for i in range(int((b - a) / 2.6) + 1): x = a + i * 2.6; tronco(m, (x, y, 0), (x, y, z1), .035, .035, "#4f7d6c", 6)
    n = int((b - a) / .34); h = z1 - z0
    for i in range(-int(h / .34), n):
        for d in (0, 1):  # fios cruzados do arame
            u0, u1 = a + i * .34, a + i * .34 + h; za, zb = (z0, z1) if d else (z1, z0); t0, t1 = max(0, (a - u0) / h), min(1, (b - u0) / h)
            if t1 > t0: tronco(m, (u0 + h * t0, y, za + (zb - za) * t0), (u0 + h * t1, y, za + (zb - za) * t1), .006, .006, "#7d8b86", 3)
    tronco(m, (a, y, z1), (b, y, z1), .025, .025, "#4f7d6c", 5)


def lourdes():
    im = Image.new("RGB", (1024, 256), (196, 197, 190)); d = ImageDraw.Draw(im)
    for t, y, k in (("E. M. E. F.", 74, 74), ("LOURDES  ORTIZ", 172, 92)): texto(d, (515, y + 5), t, k, (132, 134, 128), 900); texto(d, (511, y), t, k, (232, 233, 226), 900)
    grava(im, "lourdes-nome", 3)
    centro, giro = [3550.0, 5374.4], -40.7; g = random.Random(39); m, v = Malha(), Malha(); PAR, FAIXA, AZ = "#c6c7c0", "#d8d9d2", "#33547c"; X, F, T, Z = 12.1, 7.6, -7.6, 7.9
    prisma_poli(m, [(-14.6, -8.6), (14.6, -8.6), (14.6, 18.2), (-14.6, 18.2)], 0, .05, "#8b8a80", "#9d9a8e"); prisma_poli(m, [(-1.7, F + 2), (1.7, F + 2), (1.7, 18.2), (-1.7, 18.2)], .05, .07, "#b5ad9c", "#bdb6a6")
    cubo(m, -X, X, T, F, 0, Z, PAR, "#8a7f70"); cubo(m, -X - .08, X + .08, T - .08, F + .08, 0, .75, "#a9aaa3", FAIXA); ret(-X - .1, X + .1, T - .1, F + .1)
    for z in (4.05, 7.35): cubo(m, -X - .12, X + .12, T - .12, F + .12, z, z + .16, FAIXA, FAIXA)
    # Reboco penteado: fiadas finas que dão a textura da parede.
    for k in range(10): z = 4.35 + k * .11; face(m, [(-X, F + .012, z), (X, F + .012, z), (X, F + .012, z + .05), (-X, F + .012, z + .05)], "#bcbdb6", (0, 1, 0))
    for s in (-1, 1):
        for i in range(4):
            x = s * (4.1 + i * 2.15); janela(m, x - .82, x + .82, 1.15, 3.35, F + .02, 2, 5, AZ); janela(m, x - .82, x + .82, 5.0, 7.0, F + .02, 2, 4, AZ)
            for z in (1.0, 4.86): cubo(m, x - .92, x + .92, F, F + .16, z, z + .14, FAIXA, FAIXA)
            cubo(m, x + 1.075 - .12, x + 1.075 + .12, F, F + .1, .75, 4.05, FAIXA); cubo(m, x + 1.075 - .12, x + 1.075 + .12, F, F + .1, 4.86, 7.35, FAIXA)
    # Varanda da entrada, com o nome em relevo, dois pares de pilares e as janelas da biblioteca em cima.
    cubo(m, -2.9, 2.9, F, F + 1.9, 3.0, 4.95, PAR, "#a5a69e"); cubo(m, -3.0, 3.0, F, F + 2.0, 4.95, 5.1, "#a9b89c", "#b4c1a8"); painel((-2.7, F + 1.9), (2.7, F + 1.9), 3.35, 4.7, "lourdes_nome", off=.02)
    for x in (-2.6, -1.35, 1.35, 2.6): cubo(m, x - .2, x + .2, F + 1.35, F + 1.75, .5, 3.0, FAIXA); circ(x, F + 1.55, .3)
    cubo(m, -1.0, 1.0, F, F + .04, .5, 2.9, "#2a4a72"); [cubo(m, x - .03, x + .03, F + .04, F + .07, .5, 2.9, "#7f98b8") for x in (-.98, -.5, 0, .5, .98)]
    for i in range(3): cubo(m, -3.0, 3.0, F, F + 2.0 + .32 * (3 - i), i * .17, (i + 1) * .17, "#a8a59a", "#b9b6aa")
    for x in (-1.5, 1.5): janela(m, x - .95, x + .95, 5.15, 7.05, F + .02, 2, 4, AZ)
    for x, d_ in ((X, 1), (-X, -1)):
        for i in range(4):
            y = -5.6 + i * 3.7
            for z0, z1 in ((1.15, 3.35), (5.0, 7.0)): o = Malha(); janela(o, -.9, .9, z0, z1, .02, 2, 4, AZ); junta(m, o, x, y, 0, -90 * d_)
    for i in range(7):
        for z0, z1 in ((1.15, 3.35), (5.0, 7.0)): o = Malha(); janela(o, -1.1, 1.1, z0, z1, .02, 3, 4, AZ); junta(m, o, -9.6 + i * 3.2, T, 0, 180)
    e, C = .8, (X - F - .3, 0, Z + 2.5); A, B = (-C[0] - 3, 0, C[2]), (C[0] + 3, 0, C[2]); P = [(-X - e, F + e, Z), (X + e, F + e, Z), (X + e, T - e, Z), (-X - e, T - e, Z)]
    telhas(m, P[0], P[1], B, A, g, .5, 6); telhas(m, P[3], P[2], B, A, g, .5, 6); telhas(m, P[1], P[2], B, B, g, .5, 6); telhas(m, P[0], P[3], A, A, g, .5, 6); face(m, [(x, y, Z - .02) for x, y, _ in P], "#b9b5a8", (0, 0, -1)); tronco(m, A, B, .12, .12, "#8f4330", 6)
    # Rua: pilares de pedra, meias-luas, alambrado, portão azul, faixa da escola e floreiras.
    Y = 18.0; V = [(-14.6, -9.6), (-9.0, -2.3), (2.3, 8.0), (8.6, 14.6)]; PL = (-14.6, -9.3, -2.0, 2.0, 8.3, 14.6)
    for a, b in V: topo = escamas(m, a, b, Y, .38); alambrado(m, a, b, Y - .16, topo, 2.5); ret(a, b, Y - .2, Y + .2)
    for x in PL:
        cubo(m, x - .3, x + .3, Y - .28, Y + .28, 0, 1.3, "#9b9689", "#b3aea0"); circ(x, Y, .36)
        for k in range(4):
            for j in range(2): a = x - .27 + j * .28; face(m, [(a, Y + .29, .05 + k * .31), (a + .25, Y + .29, .05 + k * .31), (a + .25, Y + .29, .32 + k * .31), (a, Y + .29, .32 + k * .31)], g.choice(("#7f7a6e", "#8d877a", "#a29c8e", "#746f64")), (0, 1, 0))
    for s in (-1, 1):  # portão aberto
        x = s * 1.66; cubo(m, x - .02, x + .02, Y - 1.6, Y - .1, .1, 1.0, "#2a66a4"); [cubo(m, x - .015, x + .015, Y - .15 - i * .15, Y - .125 - i * .15, 1.0, 2.0, "#2a66a4") for i in range(10)]; cubo(m, x - .02, x + .02, Y - 1.6, Y - .1, 1.97, 2.03, "#2a66a4")
    for a, b in (((-14.6, -8.6), (-14.6, 18)), ((14.6, -8.6), (14.6, 18)), ((-14.6, -8.6), (14.6, -8.6))): x0, x1, y0, y1 = min(a[0], b[0]) - .1, max(a[0], b[0]) + .1, a[1] - .1, b[1] + .1; cubo(m, x0, x1, y0, y1, 0, 2.1, "#b9bab3", "#9a9b94"); ret(x0, x1, y0, y1)
    for x, y in ((-3.4, 10.6), (3.4, 10.6), (-3.4, 12.6), (3.4, 12.6)): m.loft([(0, .16, .16), (.5, .2, .2, "#d5d2c6"), (.95, .34, .34, "#d5d2c6")], "#d5d2c6", x, y); o = Malha(); folhagem_baixa(o, 0, 0, g, .8, 18); junta(v, o, x, y, .9); circ(x, y, .4)
    for s in (-1, 1):
        cubo(m, min(s * 4.6, s * 14.3), max(s * 4.6, s * 14.3), 9.3, 17.3, .05, .12, "#7c7a68", "#5f7f3e"); [folhagem_baixa(v, s * g.uniform(5, 14), g.uniform(9.6, 17), g, g.uniform(.4, 1.2), 14) for _ in range(20)]
    for x, y, a in ((.6, 13.5, 0), (-.5, 14.4, 160), (-5.4, 19.4, 90), (6.0, 19.5, 270)): em_pe(g, x, y, a); circ(x, y, .3)
    for n, k, perto in (("lourdes_escola", m, False), ("lourdes_mato", v, True)): k.salvar(n); malha(n, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(8.5, -11.5, 13.6, "jambolao"), (7.6, 11.6, 13.4, "catappa"), (6.2, 7.2, 14.4, "inga")]; [circ(x, y, .35) for _, x, y, _ in A]
    plantar([W(*p) for p in ((-14.6, -8.6), (14.6, -8.6), (14.6, 18.1), (-14.6, 18.1))], [(h, *W(x, y), "fixa:" + e_) for h, x, y, e_ in A])
    salvar("escola-municipal-lourdes-ortiz", id_cartografia="39", titulo="Escola Lourdes Ortiz", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=28, distancia_lod=100, excluir_pontos=[centro], sem_arvores=[], pisos=[{"borda": [[-14.6, -8.6], [14.6, -8.6], [14.6, 18.2], [-14.6, 18.2]], "z": .05}],
           spawn={"pos_local": [0, 19.6], "park_local": [0, 24], "foto_frente_local": [0, 26], "foto_frente_altura": 3, "foto_iso_local": [-24, 34], "foto_iso_altura": 20})


LUGARES = {"escola-estadual-canada": canada, "escola-municipal-lourdes-ortiz": lourdes}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
