#!/usr/bin/env python3
"""Lote 12. Escola Verde (Canal 6, Aparecida), pelas fotos e isométricas do projeto enviadas pela pessoa.

Uso: python3 lugares_lote13.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, grade_ferro, junta, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from lugares_lote9 import janela
from lugares_lote10 import face
from malha_util import Malha

CONCRETO, BRANCO, VERDE, MENTA, TIJOLO = "#c3c0b6", "#efefe9", "#93c49a", "#c4dcc6", "#9c5638"


def texturas_verde():
    g = random.Random(31); im = Image.new("RGB", (512, 256), (176, 148, 128)); d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(-1, 9): c = g.uniform(-16, 16); x = i * 64 + (32 if j % 2 else 0); d.rectangle((x + 2, j * 16 + 2, x + 62, j * 16 + 14), fill=tuple(int(v + c) for v in (160, 88, 60)))
    grava(im, "escolaverde-tijolo")
    im = Image.new("RGB", (256, 256), (186, 214, 188)); d = ImageDraw.Draw(im)
    for j in range(0, 256, 16): d.rectangle((0, j, 256, j + 5), fill=(170, 202, 174)); d.line((0, j + 6, 256, j + 6), fill=(206, 228, 206))
    d.rectangle((0, 0, 3, 256), fill=(150, 190, 156)); grava(im, "escolaverde-tela")


def fita(m, P, larg, z0, z1, cor, topo):
    """Banco ou guia ao longo de uma linha quebrada, com os cantos preenchidos."""
    for (a, b), (c, d) in zip(P, P[1:]):
        L = math.dist((a, b), (c, d)); u = ((c - a) / L * larg / 2, (d - b) / L * larg / 2); n = (-u[1], u[0])
        prisma_poli(m, [(a - u[0] - n[0], b - u[1] - n[1]), (c + u[0] - n[0], d + u[1] - n[1]), (c + u[0] + n[0], d + u[1] + n[1]), (a - u[0] + n[0], b - u[1] + n[1])], z0, z1, cor, topo)
        k = max(1, round(L / .5)); [circ(a + (c - a) * i / k, b + (d - b) * i / k, larg / 2) for i in range(k + 1)]


def escola_verde():
    texturas_verde(); centro, giro = [3379.51, 5643.48], -39.6; g = random.Random(31); m, p, v = Malha(), Malha(), Malha()
    LX0, LX1, LY0, LY1 = -11.5, 11.0, -28.0, 12.5  # lote
    X0, X1, F, B, T = -10.0, 7.7, 7.3, .8, -17.5  # prédio: frente F, fim da ala de tijolo B, fundos T
    S = [3.5, 6.9, 10.3, 13.7]; AB = .85
    def P(px, py):  # ponto do chão na isométrica do projeto -> metros no lote
        a, b = px - 450, py - 903; return (LX1 + (a * -7.47 - b * 19.15) / -319.9, LY1 - .83 * (11.8 * b - 12.1 * a) / -319.9)
    # Chão: jardim no fundo e à direita, piso amarelo sob o prédio, calçamento de ondas na entrada.
    cubo(m, LX0, LX1, LY0, LY1, -.3, .05, "#9aa38a", "#7ea35c")
    banco1 = [P(*q) for q in ((640, 750), (735, 765), (810, 730), (815, 690), (880, 660))]; banco2 = [P(*q) for q in ((1120, 590), (1280, 555), (1297, 510), (1245, 465), (1172, 468), (1165, 430))]; ilha = [P(*q) for q in ((1137, 510), (1212, 487), (1248, 508), (1240, 530), (1145, 528))]
    piso = [(LX0 + .3, 4.5)] + [(banco1[0][0], 4.5)] + banco1 + [P(1005, 652)] + banco2 + [(LX0 + .3, banco2[-1][1])]
    import numpy as np
    from shapely.geometry import Polygon
    from shapely.ops import triangulate
    Q = Polygon(piso).buffer(0).union(Polygon([(LX0 + .3, 4.5), (4.6, 4.5), (4.6, -21), (LX0 + .3, -21)]))
    for t in triangulate(Q.segmentize(3)):
        c = t.intersection(Q)
        for u in getattr(c, "geoms", [c]):
            if u.geom_type == "Polygon" and u.area > .01: face(m, [(x, y, .075) for x, y in list(u.exterior.coords)[:-1]], "#e6c86a", (0, 0, 1))
    cubo(m, LX0, LX1, 4.5, LY1, .05, .08, "#d6d1c4", "#cfcabd"); n = 60
    for j in range(8):
        w = lambda i, o: 4.9 + j * .95 + .22 * math.sin(i * 1.05 + o); [face(m, [(LX0 + (LX1 - LX0) * i / n, w(i, 0), .1), (LX0 + (LX1 - LX0) * (i + 1) / n, w(i + 1, 0), .1), (LX0 + (LX1 - LX0) * (i + 1) / n, w(i + 1, 0) + .4, .1), (LX0 + (LX1 - LX0) * i / n, w(i, 0) + .4, .1)], "#6b6964", (0, 0, 1)) for i in range(n)]
    for L in (banco1, banco2, ilha + ilha[:1]): fita(m, L, .42, .05, .5, "#e9e8e2", "#f4f3ee")
    # Lajes de concreto com beiral, onde os brises se prendem.
    for k, z in enumerate(S):
        cubo(m, X0 - AB, X1 + AB, B, F + AB, z - .34, z, CONCRETO, "#b7b4a9")
        if k: cubo(m, X0 - AB, X1 + AB, T - .6, B, z - .34, z, CONCRETO, "#d9c98a" if k == 3 else "#b7b4a9")
        else: cubo(m, X0 - AB, 3.9, T - .6, B, z - .34, z, CONCRETO, "#b7b4a9"); cubo(m, 3.9, X1 + AB, T - .6, -9.6, z - .34, z, CONCRETO, "#b7b4a9")
    # Alas de sala: faixa de tijolo, vidro e viga, na frente, na esquerda e nos primeiros metros da direita.
    def fachada(a, b, z, nome=None):
        L = math.dist(a, b); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); o = Malha()  # a->b com o lado de fora em +Y
        cubo(o, 0, L, -.25, 0, z, z + .95, TIJOLO, CONCRETO); cubo(o, 0, L, -.25, 0, z + 2.8, z + 3.08, CONCRETO); cubo(o, 0, L, -.3, -.2, z + .9, z + 2.85, "#2f3b40")
        n = max(1, round(L / 1.95)); w = L / n
        for i in range(n): janela(o, i * w + .1, (i + 1) * w - .1, z + .95, z + 2.8, -.12, 3 if i % 3 == 2 else 1, 1, "#d5dcda"); cubo(o, i * w - .1, i * w + .1, -.2, .02, z + .95, z + 2.8, "#cfd5d1"); cubo(o, i * w + .1, (i + 1) * w - .1, -.12, -.04, z + 2.12, z + 2.2, "#d5dcda")
        junta(m, o, a[0], a[1], 0, ang); e = lambda t, y: (a[0] + math.cos(math.radians(ang)) * t - math.sin(math.radians(ang)) * y, a[1] + math.sin(math.radians(ang)) * t + math.cos(math.radians(ang)) * y)
        painel(e(0, .01), e(L, .01), z, z + .95, "escolaverde_tijolo", u=L / 2.4, v=.8, off=.015)
    def brise(a, b, z):
        L = math.dist(a, b); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); o = Malha()
        for h in (.98, 1.9): cubo(o, -.75, L + .75, AB - .28, AB + .06, z + h, z + h + .07, VERDE, "#b5dcb9"); face(o, [(-.75, AB - .28, z + h), (L + .75, AB - .28, z + h), (L + .75, AB + .06, z + h), (-.75, AB + .06, z + h)], "#7dae86", (0, 0, -1))
        junta(m, o, *a, 0, ang); o = Malha(); n = round(L / 1.95)
        for i in range(n + 1): x = L * i / n; tronco(o, (x, AB - .1, z), (x, AB - .1, z + 3.05), .022, .022, "#a9cfae", 4); tronco(o, (x, 0, z + .5), (x, AB - .1, z + .98), .015, .015, "#a9cfae", 3)
        junta(p, o, *a, 0, ang)
    for k in range(3):
        z = S[k]
        for a, b in (((X1, F), (X0, F)),): fachada(b, a, z)
        a, b = (X0, F), (X1, F); fim = -.2 if k == 0 else X1; brise((X0, F), (fim, F), z)
        # Lado esquerdo em dois trechos, com um pilar cego de tijolo entre eles; lado direito só na ponta da frente.
        for y0, y1 in ((F, -1.2), (-3.4, T)): fachada((X0, y1), (X0, y0), z); brise((X0, y1), (X0, y0), z)
        cubo(m, X0, X0 + .25, -3.4, -1.2, z, z + 3.08, TIJOLO); painel((X0, -3.4), (X0, -1.2), z, z + 3.08, "escolaverde_tijolo", u=.92, v=2.6, off=.015)
        if k: fachada((X1, F), (X1, B), z); brise((X1, F), (X1, B), z)
        # Fundos e divisória interna que separa salas e varanda.
        cubo(m, X0, 5.2, B, B + .1, z, z + 3.06, BRANCO); cor = ("#e3c565", "#8f8fb6", "#e3c565")[k]
        cubo(m, 5.0, 5.2, T, B, z, z + 3.06, BRANCO)
        for i in range(8): y = T + .4 + i * 2.25; cubo(m, 5.2, 5.24, y, y + 1.95, z + .1, z + 2.7, cor); cubo(m, 5.24, 5.26, y + .1, y + 1.85, z + 1.05, z + 2.55, "#3f5358")
        cubo(m, X0, 5.2, T, T + .2, z, z + 3.06, BRANCO); [cubo(m, x, x + 1.9, T - .03, T, z + 1.0, z + 2.5, "#3f5358") for x in (-9, -6.4, 2.6)]; cubo(m, -3.4, -2.3, T - .04, T, z, z + 2.2, "#e3c565")
    # Tela verde-clara que dobra a esquina no primeiro pavimento.
    for a, b in (((-.1, 8.22), (8.62, 8.22)), ((8.62, 8.22), (8.62, .5))):
        L = math.dist(a, b); painel(a, b, 3.2, 6.75, "escolaverde_tela", u=round(L / 1.1), v=2, off=.0)
    cubo(m, -.1, 8.6, 8.12, 8.2, 3.2, 6.75, MENTA, VERDE); cubo(m, 8.5, 8.6, .5, 8.2, 3.2, 6.75, MENTA, VERDE); cubo(m, X0 + .5, X1 - .3, F - .3, F - .26, S[0], S[0] + 3, "#51605c")
    for x0, x1, y0, y1 in ((-.15, 8.68, 8.1, 8.3), (8.48, 8.68, .45, 8.3)): cubo(m, x0, x1, y0, y1, 3.1, 3.2, VERDE, VERDE); cubo(m, x0, x1, y0, y1, 6.75, 6.85, VERDE, VERDE)
    # Varandas do lado direito e dos fundos: tela vertical, guarda-corpo e painéis brancos.
    ex = X1 + AB - .04; cubo(m, ex - .06, ex, -17.6, -9.2, S[1], S[1] + 3.06, BRANCO); cubo(m, ex - .06, ex, -9.2, -4.5, S[1] + 2.3, S[1] + 3.06, BRANCO)
    for i in range(41): y = B - i * (B - T + .5) / 40; q = [(.0, 13.7)]; cubo(m, ex + .02, ex + .05, y - .02, y + .02, S[0] if y < -9.6 else S[0] - .3, 16.9, "#bcd6bf")
    for z in (4.6, 5.8, 8.0, 9.2, 11.4, 12.6, 14.8, 16.0): cubo(p, ex + .02, ex + .04, T - .5, B, z, z + .03, "#bcd6bf")
    for k in (0, 2): grade_ferro(p, (ex - .1, T - .5), (ex - .1, -9.6 if not k else B), S[k], 1.1, "#2d3231", .25)
    for k in range(3): grade_ferro(p, (4.6, T - .5), (ex - .1, T - .5), S[k], 1.1, "#2d3231", .25)
    # Pilotis.
    for x in (X0 + .7, -1.2, X1 - .5):
        for y in (F - .8, B + .2, -4.6, -10, T + .6):
            if x > 5 and y < -3 and y > -9: continue
            cubo(m, x - .22, x + .22, y - .32, y + .32, 0, S[0] - .34, CONCRETO); ret(x - .22, x + .22, y - .32, y + .32)
    for y in (-4.6, -10, T + .6): cubo(m, 8.0, 8.35, y - .25, y + .25, 0, 17, CONCRETO); ret(8.0, 8.35, y - .25, y + .25)
    # Térreo: bloco branco de recepção e sala de brincar à esquerda, com portas de vidro.
    cubo(m, X0 + .3, -3.0, -14.5, 3.4, 0, S[0] - .34, BRANCO); ret(X0 + .3, -3.0, -14.5, 3.4); o = Malha(); [janela(o, x, x + 2.0, .15, 2.7, .02, 2, 1, "#d5dcda") for x in (-9.2, -6.9)]; junta(m, o, 0, 3.4, 0); cubo(m, -4.6, -3.4, 3.4, 3.44, .1, 2.4, "#e3c565")
    o = Malha(); [janela(o, i * 3.4 + .4, i * 3.4 + 3.2, .15, 2.7, .02, 3, 1, "#d5dcda") for i in range(5)]; junta(m, o, -3.0, 3.1, 0, -90)
    # Arquibancada redonda com a escada que sobe para a varanda.
    cx, cy = 5.4, -3.2; m.torno([(.05, 2.0), (.45, 2.0), (.46, 1.4), (.46, .01)], "#ecebe4", cx, cy, 32); m.torno([(.46, 1.35), (.85, 1.35), (.86, .01)], "#ecebe4", cx, cy, 32); [circ(cx + 1.5 * math.cos(a), cy + 1.5 * math.sin(a), .5) for a in [i * math.tau / 12 for i in range(12)]]; circ(cx, cy, 1.4)
    def escada(alvo, x, y, z0, z1, dx, dy, larg, n, grade="#2d3231"):  # degraus soltos entre duas vigas, com corrimão
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy * larg / 2, ux * larg / 2
        for i in range(n): a, b, z = i / n, (i + 1) / n, z0 + (z1 - z0) * (i + 1) / n; q = [(x + dx * t + s * nx, y + dy * t + s * ny, z) for t, s in ((a, -1), (b, -1), (b, 1), (a, 1))]; face(alvo, q, "#d8d6cd", (0, 0, 1)); face(alvo, [(u, w, h - .05) for u, w, h in q], "#8f8d86", (0, 0, -1)); face(alvo, [q[0], q[3], (q[3][0], q[3][1], z - .06), (q[0][0], q[0][1], z - .06)], "#b9b7ae", (-ux, -uy, 0))
        for s in (-1, 1):
            a, b = (x + s * nx, y + s * ny), (x + dx + s * nx, y + dy + s * ny); [face(alvo, [(*a, z0 - .15), (*b, z1 - .25), (*b, z1 + .08), (*a, z0 + .18)], "#e6e5df", (s * nx * k, s * ny * k, 0)) for k in (1, -1)]
            tronco(p, (*a, z0 + 1.05), (*b, z1 + 1.0), .03, .03, grade, 5); [tronco(p, (a[0] + (b[0] - a[0]) * i / 14, a[1] + (b[1] - a[1]) * i / 14, z0 + (z1 - z0) * i / 14 + .1), (a[0] + (b[0] - a[0]) * i / 14, a[1] + (b[1] - a[1]) * i / 14, z0 + (z1 - z0) * i / 14 + 1.02), .014, .014, grade, 3) for i in range(15)]
    escada(m, cx, cy - .8, .86, S[0], 0, -5.7, 1.3, 15); ret(4.7, 6.1, -9.8, -4)
    # Escada externa dos fundos, em lances sobrepostos.
    for k in range(4):
        z0, z1 = (.08, *S)[k], S[k]; s = 1 if k % 2 == 0 else -1; escada(m, -1.2 - s * 2.6, T - 1.9 - (.0 if s > 0 else 1.35), z0, z1, s * 5.2, 0, 1.2, 17)
        x = -1.2 + s * 2.6; cubo(m, min(x, x + s * 1.2), max(x, x + s * 1.2), T - 3.9, T - .6, z1 - .2, z1, CONCRETO, "#d8d6cd"); grade_ferro(p, (x + s * 1.2, T - 3.9), (x + s * 1.2, T - .6), z1, 1.05, "#2d3231", .25); grade_ferro(p, (min(x, x + s * 1.2), T - 3.9), (max(x, x + s * 1.2), T - 3.9), z1, 1.05, "#2d3231", .25)
    for x in (-5.0, 2.6): cubo(m, x - .1, x + .1, T - 3.9, T - 3.7, 0, S[3], CONCRETO); circ(x, T - 3.8, .25)
    ret(-3.8, .4, T - 2.6, T - 1.2)
    # Terraço da frente: platibanda de tijolo e telas altas; atrás dele a cobertura leve com ripado.
    for a, b, q in (((X0, F), (X1, F), 1), ((X0, B - .2), (X0, F), 0), ((X1, F), (X1, B - .2), 0)):
        x0, x1, y0, y1 = min(a[0], b[0]) - .12, max(a[0], b[0]) + .12, min(a[1], b[1]) - .12, max(a[1], b[1]) + .12; cubo(m, x0, x1, y0, y1, S[3], S[3] + 1.2, TIJOLO, "#6d4a3a"); L = math.dist(a, b)
        painel(a, b, S[3], S[3] + 1.2, "escolaverde_tijolo", u=L / 2.4, v=1, off=.14); n = round(L / 4.4); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(n + 1): tronco(m, (*f(i / n), S[3] + 1.2), (*f(i / n), S[3] + 5), .045, .045, "#a9cfae", 5)
        for h in (3.1, 4.95): tronco(m, (*a, S[3] + h), (*b, S[3] + h), .03, .03, "#a9cfae", 4)
        for i in range(n): tronco(p, (*f(i / n), S[3] + (4.95 if i % 2 else 3.1)), (*f((i + 1) / n), S[3] + (3.1 if i % 2 else 4.95)), .02, .02, "#a9cfae", 3)
        k = int(L / .4); [tronco(p, (*f(i / k), S[3] + 1.2), (*f(i / k), S[3] + 4.95), .006, .006, "#c9d6cb", 3) for i in range(1, k)]; [tronco(p, (*a, S[3] + 1.2 + i * .42), (*b, S[3] + 1.2 + i * .42), .006, .006, "#c9d6cb", 3) for i in range(1, 9)]
    cubo(m, X0, 5.2, -8.2, B - .6, S[3], S[3] + 3.0, "#eceae2"); [cubo(m, x, x + 2.4, B - .6, B - .56, S[3] + .1, S[3] + 2.6, "#4c6266") for x in (-9.4, -6.4, -3.4, -.4, 2.4)]
    cubo(m, X0 - .9, .2, -8.2, B + .8, 16.95, 17.15, BRANCO, "#f4f4f0"); cubo(m, .2, 8.9, B - .2, B + .8, 16.95, 17.15, BRANCO, "#f4f4f0"); cubo(m, 8.1, 8.9, -8.2, B, 16.95, 17.15, BRANCO, "#f4f4f0")
    for i in range(17): y = B - .5 - i * .47; cubo(m, .2, 8.1, y - .06, y + .06, 16.95, 17.12, "#e6e5de", "#f4f4f0")
    for x, y in ((X0 - .3, .9), (-1.2, .9), (8.2, .9), (8.2, -4)): cubo(m, x - .1, x + .1, y - .1, y + .1, S[3], 16.95, CONCRETO)
    # Bloco alto dos fundos: dois andares e a cobertura larga com rebaixo.
    cubo(m, X0 - AB, X1 + AB, T - .6, -8.2, 17.0, 17.3, CONCRETO, "#cfe0da"); cubo(m, X0, 5.2, T, -8.2, S[3], 17.0, BRANCO); cubo(m, X0 + .4, 6.6, T + .4, -8.6, 17.3, 20.4, "#a9cbc2")
    for y0, s in ((T, -1), (-8.6, 1)):
        for i in range(7): x = X0 + .8 + i * 2.3; y = y0 + (.4 if s < 0 else 0); cubo(m, x, x + 1.9, min(y, y + s * .04), max(y, y + s * .04), 17.6, 19.9, "#4c6266")
    for i in range(4): y = T + .8 + i * 2.05; cubo(m, 6.6, 6.64, y, y + 1.7, 17.6, 19.9, "#4c6266"); cubo(m, X0 + .36, X0 + .4, y, y + 1.7, 17.6, 19.9, "#4c6266")
    G = [(X0 - .75, T - .5), (X1 + .75, T - .5), (X1 + .75, -8.3), (X0 - .75, -8.3)]
    for a, b in zip(G, G[1:] + G[:1]): grade_ferro(p, a, b, 17.3, 1.1, "#2d3231", .25)
    for x in (X0 - .5, -1.2, X1 + .5):
        for y in (T - .3, -8.5): cubo(m, x - .12, x + .12, y - .12, y + .12, 17.3, 20.4, CONCRETO)
    cubo(m, X0 - 1.2, X1 + 1.2, T - 1.1, -7.5, 20.4, 20.75, BRANCO, "#f5f5f2"); cubo(m, X0 + .6, X1 - .6, T + .7, -9.3, 20.75, 20.95, "#dddcd6", "#e9e9e5"); cubo(m, X0 + .9, X1 - .9, T + 1, -9.6, 20.95, 20.96, "#d2d1ca", "#d8d8d3")
    # Muro da frente: painéis translúcidos entre montantes verdes; um portão fica aberto. Letreiro sobre a viga.
    postes = [LX0 + .35, -7.2, -3.2, 1.2, 3.8, 7.6, LX1 - .35]
    for i, (a, b) in enumerate(zip(postes, postes[1:])):
        if i == 3: continue  # entrada
        cubo(m, a, b, LY1 - .06, LY1 + .02, .1, 2.95, MENTA); painel((a, LY1 + .02), (b, LY1 + .02), .1, 2.95, "escolaverde_tela", u=1, v=2, off=.01); painel((b, LY1 - .06), (a, LY1 - .06), .1, 2.95, "escolaverde_tela", u=1, v=2, off=.01); ret(a, b, LY1 - .15, LY1 + .1)
    for x in postes: cubo(m, x - .07, x + .07, LY1 - .1, LY1 + .08, 0, 3.05, VERDE); circ(x, LY1, .12)
    cubo(m, postes[0], postes[-1], LY1 - .12, LY1 + .1, 3.0, 3.16, VERDE, "#b5dcb9")
    im = Image.new("RGB", (1024, 180), (62, 74, 70)); d = ImageDraw.Draw(im); texto(d, (300, 92), "escola", 130, (250, 250, 248), 430); texto(d, (745, 88), "verde", 168, (250, 250, 248), 430); texto(d, (747, 88), "verde", 168, (250, 250, 248), 430); grava(im, "escolaverde-nome")
    cubo(m, 1.6, 6.8, LY1 - .1, LY1 - .02, 3.16, 4.05, "#3e4a46"); painel((1.6, LY1), (6.8, LY1), 3.16, 4.05, "escolaverde_nome", off=.0)
    for x0, x1, y0, y1 in ((LX0, LX0 + .3, LY0, LY1), (LX1 - .3, LX1, LY0, LY1 + .1), (LX0, LX1, LY0, LY0 + .3)): cubo(m, x0, x1, y0, y1, 0, 2.6 if y1 - y0 > 1 else 3.2, "#f1f1ec", "#dcdbd3"); ret(x0, x1, y0, y1)
    # Quadra pequena no fundo, com garrafões, círculo e as duas tabelas.
    QX0, QX1, QY0, QY1 = -10.6, -3.6, -27.0, -21.9; cubo(m, QX0, QX1, QY0, QY1, .075, .09, "#b5d3c8", "#bcdacf"); lin = lambda a, b, c, d: cubo(m, a, b, c, d, .09, .10, "#f6f6f2", "#f6f6f2")
    for y in (QY0 + .15, QY1 - .2): lin(QX0 + .15, QX1 - .15, y, y + .05)
    for x in (QX0 + .15, (QX0 + QX1) / 2, QX1 - .2): lin(x, x + .05, QY0 + .15, QY1 - .15)
    qy = (QY0 + QY1) / 2
    for X, r, a0, a1 in (((QX0 + QX1) / 2, .8, 0, math.tau), (QX0 + 1.0, 1.7, -math.pi / 2, math.pi / 2), (QX1 - 1.0, 1.7, math.pi / 2, 3 * math.pi / 2)):
        for i in range(24): a, b = a0 + (a1 - a0) * i / 24, a0 + (a1 - a0) * (i + 1) / 24; face(m, [(X + q * math.cos(t), qy + q * math.sin(t), .102) for q, t in ((r, a), (r + .05, a), (r + .05, b), (r, b))], "#f6f6f2", (0, 0, 1))
    for X, s in ((QX0 - .1, 1), (QX1 + .1, -1)):
        tronco(p, (X, qy, .05), (X, qy, 3.1), .06, .05, "#e6e5df", 7); circ(X, qy, .2); tronco(p, (X, qy, 2.9), (X + s * .7, qy, 3.0), .04, .04, "#e6e5df", 5); cubo(p, X + s * .7 - .03, X + s * .7 + .03, qy - .75, qy + .75, 2.6, 3.6, "#f4f4f0"); R = X + s * 1.0
        for i in range(12): a, b = i * math.tau / 12, (i + 1) * math.tau / 12; tronco(p, (R + .23 * math.cos(a), qy + .23 * math.sin(a), 2.75), (R + .23 * math.cos(b), qy + .23 * math.sin(b), 2.75), .015, .015, "#d8622c", 4)
    # Jardins.
    from shapely.geometry import Point
    livre = [Q.buffer(.5), Polygon([(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)]).buffer(.4)]; n = 0
    while n < 70:
        x, y = g.uniform(LX0 + .6, LX1 - .6), g.uniform(LY0 + .6, 3.8)
        if any(q.contains(Point(x, y)) for q in livre) and not Polygon(ilha).buffer(-.35).contains(Point(x, y)): continue
        folhagem_baixa(v, x, y, g, g.uniform(.35, 1.1), 13, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#6f9a4a", "#8ab45a", "#4f7a34"), ("#3f6b3a", "#5a8a4a", "#2f5a30")))); n += 1
    # Casa branca vizinha, à direita, que aparece nas duas fotos.
    cubo(m, 12.0, 19.2, -13, 2.0, 0, 6.3, "#e4e2da"); ret(12.0, 19.2, -13, 2.0); face(m, [(11.7, 2.4, 6.3), (19.5, 2.4, 6.3), (19.5, -5.5, 7.7), (11.7, -5.5, 7.7)], "#a5624a", (0, .2, 1)); face(m, [(11.7, -13.4, 6.3), (19.5, -13.4, 6.3), (19.5, -5.5, 7.7), (11.7, -5.5, 7.7)], "#9c5c46", (0, -.2, 1)); [face(m, [(x, 2, 6.3), (x, -13, 6.3), (x, -5.5, 7.6)], "#dcd9d0", (s, 0, 0)) for x, s in ((12.0, -1), (19.2, 1))]
    cubo(m, 11.8, 19.4, 2.0, 2.9, 3.2, 3.4, "#d3d0c7", "#c4c1b8"); o = Malha(); [janela(o, x, x + 1.8, z, z + 1.3, .02, 2, 3, "#8a8d8c") for x in (12.9, 16.2) for z in (1.1, 4.3)]; junta(m, o, 0, 2.0, 0)
    cubo(m, 11.0, 19.6, 11.6, 11.85, 0, 2.2, "#c9c4b6", "#b4afa2"); ret(11.0, 19.6, 11.6, 11.85)
    for x, y, a, t in ((2.4, 9.6, 0, "#2c3f6a"), (-7.5, 6, 200, "#f3f2ee"), (1.6, -1.4, 140, "#f3f2ee"), (.6, -11, 60, "#f3f2ee"), (6.2, -13, 200, "#f3f2ee"), (6.0, -20.4, 0, "#f3f2ee"), (1.5, -23, 250, "#f3f2ee"), (3.4, -24.6, 120, "#f3f2ee"), (5.4, 13.8, 30, "#c8a04a"), (-3, 14, 330, "#7a2a34")): em_pe(g, x, y, a, t)
    for n, k, perto in (("escolaverde_predio", m, False), ("escolaverde_detalhes", p, True), ("escolaverde_mato", v, True)): k.salvar(n); malha(n, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(5.5, 9.7, -19.5, "ipe"), (6, 6.8, -26.6, "inga"), (4.5, 9.9, 1.5, "ipe")]; [circ(x, y, .3) for _, x, y, _ in A]
    plantar([W(*q) for q in ((LX0 - .5, LY0 - .5), (19.5, LY0 - .5), (19.5, 13), (LX0 - .5, 13))], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A])
    salvar("escola-verde-canal-6", id_cartografia="31", titulo="Escola Verde", centro=centro, giro_graus=giro % 360, raio_visivel=520, raio_colisao=36, distancia_lod=110, excluir_pontos=[[3374.4, 5641.2], [3385.4, 5634.4], [3372.0, 5622.8], [3361.9, 5623.1]], sem_arvores=[],
           spawn={"pos_local": [2.5, 14], "park_local": [-3, 18], "foto_frente_local": [12, 34], "foto_frente_altura": 3, "foto_iso_local": [38, 26], "foto_iso_altura": 26})


LUGARES = {"escola-verde-canal-6": escola_verde}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
