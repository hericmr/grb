#!/usr/bin/env python3
"""Oitavo lote: Praça Olímpio Lima (Vila Belmiro). Mesmo uso de lugares_lote7.py.

python3 lugares_lote8.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from lugares_lote1 import circ, malha, pessoa, ret, salvar, tronco
from lugares_lote2 import alambrado, cubo, folhagem_baixa, junta, mundo, plantar, prisma_poli, sentado
from lugares_lote3 import em_pe
from malha_util import Malha, rgb

TORA, TORA2, TELA = "#a87c4a", "#8d6538", "#2f7a52"


# ---------------------------------------------------------------- Praça Olímpio Lima
def ravenala(m, g, x, y, h, folhas=13, giro=0.):
    """Árvore-do-viajante: tronco fino e folhas de bananeira abertas em leque num só plano."""
    o = Malha(); o.torno([(0, .20), (h * .3, .15), (h, .13), (h + .5, .20)], "#7d6a4c", lados=8)
    for i in range(folhas):
        a = math.radians(-78 + 156 * i / (folhas - 1) + g.uniform(-4, 4)); talo, comp = g.uniform(1.2, 1.6), g.uniform(1.7, 2.3); seca = i == 0; cor = "#8a6236" if seca else g.choice(("#4c7a34", "#5b8a3c", "#3f6b2e", "#6a9642"))
        P = lambda r, q=0: (math.sin(a) * r * (1 + .10 * q), g.uniform(-.02, .02) + q * .12, h + .3 + math.cos(a) * r - .16 * max(0, r - talo) ** 2 * abs(math.sin(a)) - (1.2 * r * .5 if seca else 0))
        tronco(o, (0, 0, h + .2), P(talo), .055, .035, "#b89a4a" if not seca else "#7a5a34", 5); n = 6; L = []
        for k in range(n + 1):
            v = k / n; w = .36 * math.sin(math.pi * min(1, .14 + v * .86)) ** .6; c = P(talo + comp * v); d = (math.cos(a) * w, math.sin(a) * w); L.append(((c[0] - d[0], c[1] - .10, c[2] + d[1]), c, (c[0] + d[0], c[1] - .10, c[2] - d[1])))
        for k, (p, q) in enumerate(zip(L, L[1:])):
            for j in (0, 1):
                t = [p[j], p[j + 1], q[j + 1], q[j]]; s = .88 + .12 * (k % 2) + .06 * j; o.tri(t, rgb(cor) * s); o.tri(t[::-1], rgb(cor) * s * .8)
    junta(m, o, x, y, 0, giro)


def banco_onda(nome):
    """Banco de concreto com o assento verde ondulado."""
    b = Malha(); n = 10; P = [(-1.05 + 2.1 * i / n, .47 + .035 * math.sin(i / n * math.tau * 1.5)) for i in range(n + 1)]
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        b.quad((x0, -.24, z0), (x1, -.24, z1), (x1, .24, z1), (x0, .24, z0), "#3f8a5c"); b.quad((x0, .24, z0 - .08), (x1, .24, z1 - .08), (x1, -.24, z1 - .08), (x0, -.24, z0 - .08), "#28583c")
        for y, s in ((-.24, 1), (.24, -1)): q = [(x0, y, z0 - .08), (x1, y, z1 - .08), (x1, y, z1), (x0, y, z0)]; b.quad(*(q if s > 0 else q[::-1]), "#2f6f4a")
    for x in (-1.05, 1.05): q = [(x, -.24, .39), (x, .24, .39), (x, .24, .47), (x, -.24, .47)]; b.quad(*(q if x > 0 else q[::-1]), "#2f6f4a")
    for s in (-1, 1): cubo(b, s * .62 - .13, s * .62 + .13, -.19, .19, 0, .42, "#56675c")
    b.salvar(nome)


def cachorro(x, y, a, cor):
    """Anota um cão, de focinho para +Y local antes do giro."""
    pessoa(x, y, 0, a, "cao", camisa=cor)


def casa_tarzan(m, x, y, a):
    """Torre de toras com telhado, ponte de cordas, escada e escorregador de madeira."""
    o = Malha(); T = lambda p, q, r=.075, c=TORA: tronco(o, p, q, r, r, c, 7)
    for u in (-.75, .75):
        for v in (-.7, .7): T((u, v, 0), (u, v, 2.75), .09, TORA2)
    for k in range(9): T((-.8, -.66 + k * .165, 1.15), (.8, -.66 + k * .165, 1.15), .08)
    for v in (-.7, .7): [T((-.68 + k * .17, v, 1.2), (-.68 + k * .17, v, 1.95 + .05 * (k % 2)), .055) for k in range(9)]; T((-.75, v, 1.75), (.75, v, 1.75), .05, TORA2); T((-.75, v, 2.72), (.75, v, 2.72), .07, TORA2)
    T((-.05, -.7, 3.25), (-.05, .7, 3.25), .06, TORA2)
    for s in (-1, 1):  # telha ondulada
        for k in range(8):
            v0, v1 = -.95 + k * .2375, -.95 + (k + 1) * .2375; h = lambda v: .03 * math.cos(v * 26); q = [(s * 1.05, v0, 2.62 + h(v0)), (s * 1.05, v1, 2.62 + h(v1)), (0, v1, 3.34 + h(v1)), (0, v0, 3.34 + h(v0))]; q = q if s > 0 else q[::-1]; o.quad(*q, "#7c3a3a" if k % 2 else "#8c4444"); o.quad(*[(a_, b_, c_ - .03) for a_, b_, c_ in q[::-1]], "#4c2a28")
    # Ponte de cordas até o portal de escalada.
    for k in range(14): z = 1.15 - .10 * math.sin(math.pi * (k + .5) / 14); T((.88 + k * .19, -.5, z), (.88 + k * .19, .5, z), .07, TORA if k % 2 else "#b88a56")
    for v in (-.58, .58):
        T((.75, v, 2.0), (3.6, v, 2.0), .055, TORA2); T((3.6, v, 0), (3.6, v, 2.45), .09, TORA2)
        for k in range(10): u = 1.0 + k * .28; tronco(o, (u, v, 1.96), (u + .14 * (-1) ** k, v * .9, 1.12), .014, .014, "#d8d2c0", 4)
    for z in (.3, .65, 1.0): T((3.6, -.58, z), (3.6, .58, z), .05)
    # Escorregador do lado oposto e escada de toras na frente.
    for s in (-1, 1): q = [(-.8, s * .27, 1.2), (-3.1, s * .27, .12), (-3.1, s * .27, .36), (-.8, s * .27, 1.46)]; o.quad(*q, "#b98a4e"); o.quad(*q[::-1], "#a87a42")
    o.quad((-3.1, -.27, .16), (-.8, -.27, 1.24), (-.8, .27, 1.24), (-3.1, .27, .16), "#d8a45c"); o.quad((-3.1, .27, .15), (-.8, .27, 1.23), (-.8, -.27, 1.23), (-3.1, -.27, .15), "#8a6236")
    for s in (-1, 1): T((s * .4, 1.35, 0), (s * .4, .72, 1.3), .05)
    for k in (1, 2, 3): u = k / 4; T((-.42, 1.35 - .63 * u, 1.3 * u), (.42, 1.35 - .63 * u, 1.3 * u), .045)
    junta(m, o, x, y, .08, a)


def olimpio():
    """Praça Olímpio Lima depois da reforma de 2023: passeios de concreto, parquinho azul, academia, espaço pet e as árvores-do-viajante."""
    centro, giro = [-94.63, 2495.65], 49.67; g = random.Random(23); P = [(-29.6, -19.7), (38.6, -19.7), (21.0, 25.2), (-30.1, 14.2)]
    m = Malha(); prisma_poli(m, P, .0, .06, "#a9a69e", "#b9b6ae")
    for i in range(1, 17):  # juntas de dilatação
        x = -30 + i * 4.; y0, y1 = -19.6, min(14.0 + .213 * (x + 30.1), 25.1 if x < 21 else 25.2 - (x - 21) * 2.55) - .3
        if y1 > y0 + 1: cubo(m, x - .012, x + .012, y0, y1, .055, .064, "#8f8c84")
    for y in (-14, -9, -4, 1, 6, 11): x1 = min(38.4, 21 + (25.2 - y) / 2.55) - .3; cubo(m, -29.6, x1, y - .012, y + .012, .055, .064, "#8f8c84")
    # Canteiros com guia de pedra.
    B = [[(-27.5, -17.6), (-9, -17.6), (-7.5, -15.5), (-11, -10.2), (-14, -8.8), (-25.5, -8), (-27.6, -10)], [(-4.5, -17.6), (17, -17.6), (18.5, -15.6), (17.5, -8.6), (15.5, -7), (-3, -7), (-5.4, -9.5), (-6, -15)],
         [(22, -17.6), (35.6, -17.6), (29.6, -2.2), (25, -3.4), (21.4, -9), (20.8, -15.6)], [(-28, 11.8), (-27.8, -4), (-25.8, -5.2), (-23.2, -4), (-22.8, 11.4), (-24, 12.6)],
         [(-20, 8.9), (-5, 8.9), (3.6, 10.2), (5.4, 13), (4.8, 19.2), (3, 19.4), (-18.8, 14.6), (-20, 13.4)], [(9.6, 12.2), (13, 9), (20, 5.4), (26.2, 5.4), (26.8, 6.6), (20.4, 22.4), (18.4, 22.6), (9.4, 20.4), (8.6, 18.6)]]
    relva, pedra = Malha(), Malha(); from malha_util import orelhas
    from shapely.geometry import Point, Polygon
    G = [Polygon(b).buffer(-.1) for b in B]
    for b in B:
        b = b if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(b, b[1:] + b[:1])) > 0 else b[::-1]; prisma_poli(relva, b, .0, .13, "#d6cba4", "#e6dcae")
        for p, q in zip(b, b[1:] + b[:1]):
            L = math.dist(p, q); n = max(1, round(L / .42))
            for i in range(n):
                t = Malha(); cubo(t, .01, L / n - .012, -.09, .09, 0, .17 + g.uniform(-.015, .02), rgb("#8f8578") * g.uniform(.82, 1.12)); junta(pedra, t, p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
    relva.salvar("olimpio_relva"); malha("olimpio_relva", tex="grama", escala_uv=-5, luz=1.2); pedra.salvar("olimpio_guias"); malha("olimpio_guias", somente_perto=True)
    # Parquinho e academia: piso de borracha azul em placas, telas verdes.
    for x in range(-3, 17):
        for y in range(-4, 6):
            if x < 11 or y < 2: cubo(m, x + .008, x + .992, y + .008, y + .992, .06, .085, "#1f2b36", tuple(rgb("#34495c") * (1 + .10 * g.uniform(-1, 1))))
    K = [((-3, 6), (-3, 2.2)), ((-3, .6), (-3, -4)), ((-3, -4), (11, -4)), ((11, 6), (-3, 6)), ((11, 2), (11, 6))]; baixa, alta = Malha(), Malha()
    def tela(o, a, b, h):
        alambrado(o, a, b, h, TELA, 2.0); L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for s in (0, 1):  # fios em losango, ralos para não pesar
            n = max(1, round(L / .38))
            for i in range(n):
                u0, u1 = i * L / n, (i + 1) * L / n; z0, z1 = (.1, h) if (i + s) % 2 else (h, .1); tronco(o, (a[0] + e[0] * u0, a[1] + e[1] * u0, z0), (a[0] + e[0] * u1, a[1] + e[1] * u1, z1), .005, .005, "#4f9a72", 3)
        [circ(a[0] + e[0] * k * .8, a[1] + e[1] * k * .8, .22) for k in range(int(L / .8) + 1)]
    for a, b in K: tela(baixa, a, b, 1.15)
    for a, b in (((11, -4), (17, -4)), ((17, -4), (17, 2)), ((17, 2), (13.4, 2)), ((11, 2), (11, -4))): tela(alta, a, b, 2.3)
    casa_tarzan(m, 5.6, 3.0, 0); ret(4.7, 9.4, 2.2, 3.8); ret(2.5, 4.7, 2.7, 3.3)
    o = Malha()  # balanço duplo de toras
    for s in (-1, 1): [tronco(o, (s * 1.9, v, 0), (s * 1.7, 0, 2.3), .075, .07, TORA, 7) for v in (-.8, .8)]
    tronco(o, (-2.0, 0, 2.3), (2.0, 0, 2.3), .085, .085, TORA2, 8)
    for u in (-.8, .8): [tronco(o, (u + s * .22, 0, 2.25), (u + s * .22, .12, .55), .012, .012, "#6f7478", 4) for s in (-1, 1)]; cubo(o, u - .26, u + .26, 0, .24, .50, .55, "#30302e")
    junta(m, o, 3.4, -2.3, .08, 0); [circ(3.4 + s * 1.85, -2.3, .4) for s in (-1, 1)]
    for x, y, i in ((8.4, -2.4, 1), (9.7, -2.4, -1)):  # gangorras
        o = Malha(); tronco(o, (-.3, 0, .32), (.3, 0, .32), .09, .09, TORA2, 7); [cubo(o, s * .26 - .05, s * .26 + .05, -.08, .08, 0, .38, TORA2) for s in (-1, 1)]; tronco(o, (0, -1.35, .42 - .24 * i), (0, 1.35, .42 + .24 * i), .07, .07, TORA, 7); [tronco(o, (-.16, v, .72 + .2 * i * v), (.16, v, .72 + .2 * i * v), .02, .02, "#5a6066", 5) for v in (-.95, .95)]; [tronco(o, (0, v, .42 + .18 * i * v), (0, v, .72 + .2 * i * v), .02, .02, "#5a6066", 5) for v in (-.95, .95)]; junta(m, o, x, y, .08); circ(x, y, .6)
    o = Malha(); V = "#6fd03c"; o.torno([(.10, 1.05), (.14, 1.05), (.145, .0)], "#7bdc48", lados=20); o.torno([(0, .12), (.75, .10), (.78, .0)], "#c23a34", lados=8); o.torno([(.75, .34), (.79, .34), (.80, .0)], "#a83a38", lados=14)  # gira-gira para cadeirante
    for i in range(12):
        a, b = i * math.tau / 14, (i + 1) * math.tau / 14; [tronco(o, (math.cos(a) * 1.0, math.sin(a) * 1.0, z), (math.cos(b) * 1.0, math.sin(b) * 1.0, z), .025, .025, V, 5) for z in (.55, .95)]
        if i % 2 == 0: tronco(o, (math.cos(a), math.sin(a), .12), (math.cos(a), math.sin(a), .95), .025, .025, V, 5)
    junta(m, o, -.9, -2.3, .08, 40); circ(-.9, -2.3, 1.1)
    # Aparelhos da academia, em amarelo e azul.
    A, Z = "#eaa81e", "#2c3560"
    def simulador(x, y, a):
        o = Malha(); cubo(o, -.75, .75, -.35, -.27, 0, .07, Z); cubo(o, -.75, .75, .27, .35, 0, .07, Z)
        for s in (-1, 1): tronco(o, (s * .5, -.3, .05), (s * .5, 0, 1.15), .035, .035, Z, 6); tronco(o, (s * .5, .3, .05), (s * .5, 0, 1.15), .035, .035, Z, 6); [tronco(o, (s * .5 + d, 0, 1.12), (s * .5 + d, .12 * d / .16, .22), .025, .025, A, 5) for d in (-.16, .16)]; [cubo(o, s * .5 + d - .07, s * .5 + d + .07, -.18 + .12 * d / .16, .18 + .12 * d / .16, .17, .21, "#23252c") for d in (-.16, .16)]; tronco(o, (s * .5, .05, 1.1), (s * .5 + .1, .30, 1.85), .025, .025, A, 5)
        tronco(o, (-.6, 0, 1.15), (.6, 0, 1.15), .04, .04, A, 6); junta(m, o, x, y, .08, a); circ(x, y, .7)
    simulador(12.6, -2.6, 0); simulador(15.4, -2.6, 0)
    o = Malha(); tronco(o, (0, -.7, .1), (0, .6, .1), .05, .05, Z, 6); tronco(o, (0, .5, .1), (0, .62, 1.7), .045, .045, Z, 6); tronco(o, (0, -.5, .1), (0, -.45, .5), .045, .045, Z, 6); cubo(o, -.2, .2, -.66, -.28, .5, .56, "#23252c"); [tronco(o, (s * .05, .6, 1.6), (s * .32, 0, 1.05), .022, .022, A, 5) for s in (-1, 1)]; junta(m, o, 12.4, .5, .08, 90); circ(12.4, .5, .6)
    o = Malha(); [tronco(o, (s * .55, 0, 0), (s * .55, 0, 2.0), .045, .045, Z, 6) for s in (-1, 1)]; [tronco(o, (-.55 + .36 * k, 0, z), (-.19 + .36 * k, 0, z), .03, .03, A, 5) for k, z in enumerate((1.9, 1.6, 1.3))]; junta(m, o, 15.9, .3, .08, 90); circ(15.9, .3, .55)
    # Espaço pet: saibro, mureta e pneus meio enterrados.
    cubo(m, -20, -9, 2, 8, .05, .10, "#a4603c", "#b06a44")
    for x0, x1, y0, y1 in ((-20.1, -9, 1.9, 2.1), (-20.1, -9, 7.9, 8.1), (-20.1, -19.9, 2, 8), (-9.1, -8.9, 2, 6.4)): cubo(m, x0, x1, y0, y1, 0, .36, "#8d867a", "#a29b8e")
    pet = Malha()
    for a, b in (((-20, 2), (-9, 2)), ((-9, 2), (-9, 6.4)), ((-9, 8), (-20, 8)), ((-20, 8), (-20, 2))): tela(pet, a, b, 1.0)
    pet.v = [(x, y, z + .34) for x, y, z in pet.v]; junta(baixa, pet)
    for k in range(9):
        x = -19 + k * 1.02; o = Malha(); R, r = .36, .13; n = 14; c = "#9a3c30" if k in (4, 7) else "#26262a"
        o.grade([[((R + r * math.cos(b)) * math.cos(a), r * math.sin(b) * 1.1, .12 + (R + r * math.cos(b)) * math.sin(a)) for b in [-j * math.tau / 8 for j in range(9)]] for a in [i * math.tau / n for i in range(n + 1)]], [[rgb(c) * (1.15 if j in (2, 3, 5, 6) else .9) for j in range(9)] for _ in range(n + 1)]); junta(m, o, x, 7.3, .1, g.uniform(-8, 8))
    # Bancos, faixas táteis, postes e lixeiras.
    banco_onda("olimpio_banco"); L = [(-15, -7.4, 0), (-8.6, -12.4, 56), (-6.2, -12, 90), (3, -6.0, 0), (9.5, -6.0, 0), (20.2, -12, 96), (24, 3.8, 0), (-21.9, 1, 90), (-21.9, 8, 90), (1, 8.8, 6), (7.6, 15.5, 90), (-6.4, 4.4, 90)]
    for x, y, a in L: malha("olimpio_banco", x, y, .06, a); circ(x, y, .55); t = Malha(); cubo(t, -1.0, 1.0, -.95, -.65, .06, .07, "#9a4a44", "#a85850"); junta(m, t, x, y, 0, a)
    for x, y, a in ((-4.2, 1.4, 90), (19, 2, 90), (-7.6, 7.2, 90), (7.0, 9, 0)):
        t = Malha(); cubo(t, -1.1, 1.1, -.25, .25, .06, .072, "#9a4a44", "#a4524a"); [cubo(t, -1.0 + i * .2, -.94 + i * .2, v - .03, v + .03, .07, .08, "#8a3e3a", "#b4645a") for i in range(11) for v in (-.15, 0, .15)]; junta(m, t, x, y, 0, a)
    for x, y, a in ((-21.4, -9.6, 40), (-6.6, -6.4, 0), (18.9, -6, 90), (6.6, 10.6, 20), (-7.4, 8.4, 0), (22.6, 4.2, 0), (-21.2, 12.6, 0)): malha("sesc_poste", x, y, .05, a); circ(x, y, .16)
    for x, y, a in ((-12.2, -7.8, 0), (2.0, -6.5, 0), (-3.4, 7.2, 90), (18.6, 8.4, 0), (-22.6, 4.4, 90), (30.6, -8, 70)): malha("sesc_poste", x, y, .05, a, .56); circ(x, y, .14)
    for x, y in ((-10.4, -7.8), (17.9, 3.4), (-3.6, 9.2), (-21.6, 4.6)): m.torno([(.06, .05), (.5, .05), (.5, .20), (1.0, .23), (1.02, .19), (.98, .0)], "#2f6f4a", x, y, 10); circ(x, y, .22)
    # Ravenalas ao lado do espaço pet, helicônias e azaleias.
    r = Malha()
    for x, y, h, a in ((-13.5, 11.3, 4.6, 12), (-12.2, 12.4, 6.2, -20), (-10.6, 11.2, 5.2, 34), (-9.0, 12.8, 6.6, 4), (-14.8, 12.6, 3.4, -38), (-8.0, 11.0, 3.2, 60)): ravenala(r, g, x, y, h, 13, a); circ(x, y, .3)
    v = Malha()
    for n, (b, q) in enumerate(((0, 26), (1, 30), (2, 20), (3, 14), (4, 30), (5, 22))):
        x0, y0, x1, y1 = G[b].bounds; k = 0
        while k < q:
            x, y = g.uniform(x0, x1), g.uniform(y0, y1)
            if not G[b].contains(Point(x, y)) or G[b].exterior.distance(Point(x, y)) > 1.5: k += g.random() < .02; continue
            k += 1; folhagem_baixa(v, x, y, g, g.uniform(.45, .8), 12, ("#4f7a34", "#6a9440", "#d8628e", "#e889ac") if (k // 5) % 2 else ("#4f8a34", "#6aa440", "#d8562c"))
    r.salvar("olimpio_ravenalas"); malha("olimpio_ravenalas"); v.salvar("olimpio_flores"); malha("olimpio_flores", somente_perto=True); baixa.salvar("olimpio_telas"); malha("olimpio_telas"); alta.salvar("olimpio_academia"); malha("olimpio_academia"); m.salvar("olimpio_praca"); malha("olimpio_praca")
    # Quem usa a praça.
    sentado(g, -15.4, -7.4, 0, "#f0eeea", "#3a4a66"); sentado(g, -14.8, -7.4, 0, "#7a88a8", "#7a6a60"); em_pe(g, -14.2, -5.4, 165, "#f2f0ec"); cachorro(-13.0, -5.7, 120, "#2c2a2a"); cachorro(-15.6, -6.2, -70, "#f0ece2"); em_pe(g, 1.6, 4.6, -120, "#1f2024"); em_pe(g, 12.6, -2.3, 180, "#c23a4a", z=.2); em_pe(g, -11.5, 4.4, 80, "#4a7ab0"); cachorro(-13.4, 4.8, -90, "#b8834a"); sentado(g, 7.6, 15.5, 90); em_pe(g, 22.4, 3.0, -60)
    for x, y in ((-14.2, -5.4), (1.6, 4.6), (-11.5, 4.4), (22.4, 3)): circ(x, y, .3)
    T = [(11, -24, -13.6, "inga"), (9, -18, -11.4, "ipe"), (12, -13.5, -15, "palmeira"), (10, -3, -13.5, "jambolao"), (9, 4, -14.6, "inga"), (13, 10.5, -12, "palmeira"), (10, 15, -14.5, "ipe"), (11, 25, -14.5, "inga"), (12, 30.6, -13, "palmeira"), (9, 25.8, -8, "jambolao"), (10, -25.4, 1, "jambolao"), (12, -25.6, 8.4, "palmeira"), (13, -17.4, 11.6, "palmeira"), (12, -2.8, 13.5, "jambolao"), (10, 2.4, 16.4, "ipe"), (11, 13.4, 14.2, "inga"), (9, 18.6, 18.4, "jambolao"), (12, 21.6, 10.2, "palmeira")]
    plantar([mundo(centro, giro, x, y) for x, y in P], [(h * (1.22 if e in ("inga", "jambolao") else 1), *mundo(centro, giro, x, y), "fixa:" + e) for h, x, y, e in T])
    salvar("praca-olimpio-de-lima", titulo="Praça Olímpio Lima", centro=centro, pisos=[{"borda": [list(p) for p in Polygon(b).convex_hull.exterior.coords[:-1]], "z": .13} for b in B] + [{"borda": [[-3, -4], [17, -4], [17, 2], [-3, 2]], "z": .085}, {"borda": [[-3, 2], [11, 2], [11, 6], [-3, 6]], "z": .085}, {"borda": [[-20, 2], [-9, 2], [-9, 8], [-20, 8]], "z": .11}, {"borda": [list(p) for p in P], "z": .06}], giro_graus=giro, raio_visivel=320, raio_colisao=52, distancia_lod=70, excluir_pontos=[], sem_arvores=[],
           spawn={"pos_local": [-6.5, 1], "park_local": [-34, 0], "foto_frente_local": [-20, -4], "foto_frente_altura": 2, "foto_iso_local": [-30, -26], "foto_iso_altura": 22})


LUGARES = {"praca-olimpio-de-lima": olimpio}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
