#!/usr/bin/env python3
"""Entorno dos monumentos fora da orla, conferido de cima: satélite CBERS-4A (INPE, CC BY 4.0), mapa aberto e fotos da Prefeitura.

Praça da Independência: canteiros, patamar e degraus pela vista aérea da Prefeitura; as piscinas do modelo anterior não existem lá.
"""
from __future__ import annotations

import math
import random

from lugares_lote1 import circ, malha
from lugares_lote2 import cubo, folhagem_baixa, junta
from lugares_lote3 import em_pe
from lugares_lote10 import face
from malha_util import Malha

PEDRA, TOPO, GUIA = "#b3a08c", "#cfc3ae", "#c0ab97"


def oval(rx, ry, n=48): return [(rx * math.cos(i * math.tau / n), ry * math.sin(i * math.tau / n)) for i in range(n)]


def risca(m, P, z, larg=.16, cor="#5a5750"):
    """Desenho escuro do mosaico português, em fitas rentes ao piso."""
    for (a, b), (c, d) in zip(P, P[1:]):
        L = math.dist((a, b), (c, d)); u = (-(d - b) / L * larg / 2, (c - a) / L * larg / 2); face(m, [(a - u[0], b - u[1], z), (c - u[0], d - u[1], z), (c + u[0], d + u[1], z), (a + u[0], b + u[1], z)], cor, (0, 0, 1))


def praca_independencia():
    """Tudo em volta do monumento, no eixo dele (frente em +Y). Devolve a altura do patamar e os pisos."""
    g = random.Random(1822); m, v = Malha(), Malha(); BASE, N, DEG = .11, 5, .15; H = N * DEG; RX, RY, PASSO = 8.2, 14.4, .38; pisos = []
    for i in range(N):  # patamar oval com cinco degraus
        a, b, z = RX + PASSO * i, RY + PASSO * i, BASE + H - DEG * i; P, Q = oval(a, b), oval(a - PASSO, b - PASSO)
        for k in range(48):
            p, q, r, s = P[k], P[(k + 1) % 48], Q[(k + 1) % 48], Q[k]; face(m, [(*p, z - DEG), (*q, z - DEG), (*q, z), (*p, z)], PEDRA, (p[0], p[1], 0))
            if i: face(m, [(*p, z), (*q, z), (*r, z), (*s, z)], TOPO, (0, 0, 1))
        if not i: [face(m, [(0, 0, z), (*P[k], z), (*P[(k + 1) % 48], z)], "#ddd3c0", (0, 0, 1)) for k in range(48)]
        pisos.append({"borda": [[round(x, 2), round(y, 2)] for x, y in P[::2]], "z": round(z, 3)})
    z = BASE + H + .008
    for a, b in ((7.6, 13.8), (7.0, 13.2)): risca(m, oval(a, b) + oval(a, b)[:1], z)
    risca(m, [(2.2 * math.cos(t * math.tau / 28), 9.9 + 2.2 * math.sin(t * math.tau / 28)) for t in range(29)], z, .22); E = [(1.8 * math.cos(math.pi / 2 + k * 2 * math.tau / 5), 9.9 + 1.8 * math.sin(math.pi / 2 + k * 2 * math.tau / 5)) for k in range(6)]; risca(m, E, z + .002, .2)
    for y in (6.4, -6.4, -8.2): risca(m, [(-2.6, y - .55), (2.6, y - .55), (2.6, y + .55), (-2.6, y + .55), (-2.6, y - .55)], z)
    el = lambda rx, ry, a: (rx * math.cos(a), ry * math.sin(a))
    def arco(sx, sy, a0, a1, r0, r1, z0, z1, cor, topo, n=20, alvo=m):  # setor entre duas ovais, com paredes
        f = lambda t, r: (lambda q: (sx * q[0], sy * q[1]))(el(*r, a0 + (a1 - a0) * t / n))
        for i in range(n):
            p, q, r, s = f(i, r0), f(i + 1, r0), f(i + 1, r1), f(i, r1); face(alvo, [(*p, z1), (*q, z1), (*r, z1), (*s, z1)], topo, (0, 0, 1)); face(alvo, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], cor, (p[0], p[1], 0)); face(alvo, [(*s, z0), (*r, z0), (*r, z1), (*s, z1)], cor, (-p[0], -p[1], 0))
        for t, s in ((0, -1), (n, 1)): p, q = f(t, r0), f(t, r1); k = f(t + s, r0); face(alvo, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], cor, (k[0] - p[0], k[1] - p[1], 0)) if 0 <= t + s <= n else face(alvo, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], cor, (p[0] - f(t - s, r0)[0], p[1] - f(t - s, r0)[1], 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            # Canteiro grande: guia de granito, grama por fora e sebe de ixoras por dentro.
            A0, A1 = .10, 1.385; R = lambda d: (16.7 - d, 27.5 - d)
            arco(sx, sy, A0, A1, R(0), R(4.2), .1, .5, GUIA, "#6c9a44")
            for d in (0, 3.92): arco(sx, sy, A0, A1, R(d), R(d + .28), .5, .58, GUIA, "#d2bfab")
            for a, b in ((A0, A0 + .02), (A1 - .013, A1)): arco(sx, sy, a, b, R(.28), R(3.92), .5, .58, GUIA, "#d2bfab", 1)
            for i in range(58):
                for j in range(3):
                    a = A0 + .05 + (A1 - A0 - .1) * (i + g.random()) / 58; x, y = el(*R(2.35 + j * .52 + g.uniform(-.12, .12)), a); r = g.uniform(.34, .46); h = g.uniform(.42, .62); v.torno([(.5, r), (.5 + h * .7, r * 1.05), (.5 + h, r * .55), (.5 + h * 1.05, .02)], g.choice(("#5d7d33", "#6d8c38", "#4f7030", "#7d9440")), sx * x, sy * y, 6)
                    for _ in range(4): t, q = g.uniform(0, math.tau), g.uniform(.1, .9) * r; cx, cy, cz = sx * x + q * math.cos(t), sy * y + q * math.sin(t), .5 + h * g.uniform(.92, 1.1); cor = g.choice(("#e2762a", "#e8a02c", "#d9542a", "#edb63c")); face(v, [(cx - .07, cy, cz), (cx, cy - .07, cz), (cx + .07, cy, cz), (cx, cy + .07, cz)], cor, (0, 0, 1)); face(v, [(cx - .06, cy, cz - .08), (cx + .06, cy, cz - .08), (cx, cy, cz + .05)], cor, (0, sy, 0))
            for i in range(44): [circ(sx * x, sy * y, .42) for x, y in (el(*R(d), A0 + (A1 - A0) * i / 43) for d in (.35, 3.8))]
            # Canteiro baixo de touceiras encostado no patamar, entre a escada da frente e a do lado.
            arco(sx, sy, .30, .80, (RX + 1.95, RY + 1.95), (RX - .1, RY - .1), .1, BASE + H + .06, PEDRA, "#5d8240", 10)
            for i in range(13): x, y = el(RX + .9, RY + .9, .33 + .44 * i / 12); circ(sx * x, sy * y, 1.0); [touceira(v, sx * x + g.uniform(-.5, .5), sy * y + g.uniform(-.4, .4), BASE + H, g) for _ in range(2)]
            # Blocos de granito com cúpula nas pontas das escadas.
            for x, y in (el(RX + .5, RY + .5, .22), el(RX + .5, RY + .5, .88)):
                x, y = sx * x, sy * y; cubo(m, x - .8, x + .8, y - .8, y + .8, .1, 1.55, PEDRA, TOPO); cubo(m, x - .62, x + .62, y - .62, y + .62, 1.55, 1.75, "#a8957f", TOPO); m.torno([(1.75, .52), (1.95, .55), (2.15, .46), (2.32, .26), (2.4, .02)], "#bfa995", x, y, 14); circ(x, y, .95)
            # Ilhas redondas de grama com uma palmeira, nos círculos do mosaico, e postes brancos de dois braços.
            for k in (1, 2):
                x, y = sx * 19 * math.cos(k * math.pi / 6), sy * 29.95 * math.sin(k * math.pi / 6); m.torno([(.1, 1.62), (.2, 1.62), (.2, 1.48), (.17, 1.46), (.18, .01)], "#77a04a", x, y, 20); m.torno([(.1, 1.64), (.22, 1.64), (.22, 1.5)], GUIA, x, y, 20); circ(x, y, .25)
            for a in (.27, 1.22):
                x, y = el(18.2, 28.9, a); x, y = sx * x, sy * y; m.torno([(.1, .16), (.5, .15), (8.6, .07), (8.65, .01)], "#e9ebea", x, y, 8); circ(x, y, .22); L = math.hypot(x, y); ux, uy = x / L, y / L
                for s, h in ((1, 8.5), (-1, 7.3)):
                    for t in range(4): p0, p1 = (t / 4) * 1.5, ((t + 1) / 4) * 1.5; f = lambda q: (x + s * ux * q, y + s * uy * q, h + .35 * math.sin(q / 1.5 * math.pi / 2)); tubo(m, f(p0), f(p1))
                    o = Malha(); cubo(o, -.35, .35, -.14, .14, -.07, .07, "#f4f5f3"); junta(m, o, x + s * ux * 1.75, y + s * uy * 1.75, h + .35, math.degrees(math.atan2(uy, ux)))
    for x, y, a, t in ((2.6, 17.4, 180, "#c8a04a"), (4.0, 17.9, 160, "#7a2a34"), (-1.6, 24.5, 190, "#2c3f6a"), (-9.8, -2, 90, "#f3f2ee"), (9.9, 1.5, 270, "#c8372d")): em_pe(g, x, y, a, t)
    m.salvar("andradas_praca"); malha("andradas_praca"); v.salvar("andradas_jardim"); malha("andradas_jardim", somente_perto=True); return H, pisos


def tubo(m, a, b):
    from lugares_lote1 import tronco
    tronco(m, a, b, .05, .05, "#e9ebea", 6)


def touceira(v, x, y, z, g, h=.75):
    o = Malha(); folhagem_baixa(o, 0, 0, g, h, 12); junta(v, o, x, y, z)


def praca_expedicionarios(centro):
    """Praça triangular com caminhos de cimento, árvores grandes, banca e bicicletário."""
    from lugares_lote1 import ret, tronco
    from lugares_lote2 import plantar, prisma_poli
    from shapely.geometry import LineString, Point, Polygon
    g = random.Random(28); L = lambda x, y: (y - centro[1], centro[0] - x); m, v = Malha(), Malha(); T = [(842.8, 3147.8), (844.3, 3149.4), (842.6, 3167.7), (803.6, 3164.8), (802.9, 3163.7)]
    praca = Polygon(T).buffer(-.25); eixo = LineString([(803, 3164), (815, 3161.6), (828, 3159.4), (838.5, 3157.5), (846, 3157.8)]).buffer(1.45); via = eixo.union(Point(838.5, 3157.5).buffer(3.5)).union(LineString([(828, 3159.4), (824, 3150)]).buffer(1.1)).union(LineString([(833, 3158.6), (834, 3170)]).buffer(1.1)).intersection(praca)
    def chapa(P, z, cor):
        from shapely.ops import triangulate
        for t in triangulate(P.segmentize(4)):
            c = t.intersection(P)
            for u in getattr(c, "geoms", [c]):
                if u.geom_type == "Polygon" and u.area > .005: face(m, [(*L(*q), z) for q in list(u.exterior.coords)[:-1]], cor, (0, 0, 1))
    chapa(via, .075, "#c9bfae")
    for r in [via.exterior, *via.interiors]:  # meio-fio dos canteiros
        P = [L(*q) for q in LineString(r.coords).segmentize(3).coords]; risca(m, P, .15, .14, "#d8d2c6"); [face(m, [(*a, .07), (*b, .07), (*b, .15), (*a, .15)], "#aaa294", (s * (b[1] - a[1]), -s * (b[0] - a[0]), 0)) for a, b in zip(P, P[1:]) for s in (1, -1)]
    A = [(8.5, 822.5, 3157.2, "inga"), (9.5, 829.8, 3154.6, "setecopas"), (8, 837.2, 3151.6, "inga"), (6.5, 842.2, 3152.2, "ipe"), (7, 814.5, 3165, "ipe"), (9, 822.5, 3164.2, "inga"), (8.5, 829.4, 3163.6, "setecopas"), (7.5, 840.4, 3164.4, "inga")]
    for _, x, y, _ in A: circ(*L(x, y), .3)
    for _ in range(34):
        x, y = g.uniform(804, 844), g.uniform(3148, 3167)
        if praca.buffer(-.8).contains(Point(x, y)) and via.distance(Point(x, y)) > .7: q = L(x, y); o = Malha(); folhagem_baixa(o, 0, 0, g, g.uniform(.5, 1.0), 12, g.choice((("#5f8a3e", "#7fa650", "#4a7430"), ("#8aa65a", "#a5bd6a", "#6f8f48")))); junta(v, o, *q, .05)
    # Banca de jornal azul e vermelha e bicicletas verdes na estação.
    x, y = L(836.6, 3164.6); cubo(m, x - 1.1, x + 1.1, y - 1.6, y + 1.6, .05, 2.5, "#2f63a8"); cubo(m, x - 1.4, x + 1.4, y - 1.9, y + 1.9, 2.5, 2.75, "#c23a34", "#d04a42"); cubo(m, x - 1.13, x + 1.13, y - 1.3, y + 1.3, .8, 2.2, "#e8dfc8"); ret(x - 1.15, x + 1.15, y - 1.65, y + 1.65)
    for i in range(6):
        x, y = L(810.6 + i * .95, 3161.1 - i * .2); cubo(m, x - .16, x + .16, y - .12, y + .12, .07, .85, "#e9ece8"); circ(x, y, .3)
        for d in (.55, 1.55): a = [(x - d + .33 * math.cos(t * math.tau / 10), y, .42 + .33 * math.sin(t * math.tau / 10)) for t in range(11)]; [tronco(v, p, q, .02, .02, "#26282a", 3) for p, q in zip(a, a[1:])]
        for p, q in (((x - .55, y, .42), (x - .8, y, .9)), ((x - .8, y, .85), (x - 1.35, y, .95)), ((x - 1.05, y, .45), (x - .8, y, .85)), ((x - 1.05, y, .45), (x - 1.35, y, .95)), ((x - 1.55, y, .42), (x - 1.05, y, .45))): tronco(v, p, q, .03, .03, "#4fae4a", 4)
    # Os trilhos ao norte vêm de mecanica/vlt.h.
    m.salvar("feb_praca"); malha("feb_praca"); v.salvar("feb_mudas"); malha("feb_mudas", somente_perto=True); plantar(T, [(h, x, y, "fixa:" + e) for h, x, y, e in A])
    for x, y, a, t in ((836, 3160.2, 90, "#2c3f6a"), (816, 3161.4, 200, "#c8372d"), (843, 3158, 270, "#f3f2ee")): em_pe(g, *L(x, y), a, t)
