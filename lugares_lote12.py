#!/usr/bin/env python3
"""Escolas novas. UME Prefeito Paulo Gomes Barbosa, de 2019, na Av. Waldemar Leão, 184, Jabaquara.

Frente, lateral norte, pátio e quadra pelas fotos da inauguração (Prefeitura); planta e pavimentos pelo mapa aberto;
cobertura conferida no satélite CBERS-4A. Uso: python3 lugares_lote12.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import Terreno, cubo, folhagem_baixa, grade_ferro, junta, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from lugares_lote9 import janela
from lugares_lote10 import face
from malha_util import Malha

BLOCO, CONCRETO, BRANCO, CAQUI, AZUL = "#dcdad2", "#bfbcb2", "#efeee9", "#a59d86", "#2f4a94"


def brises(m, x0, x1, y, z0, z1, s=1, passo=.24):
    """Lâminas azuis horizontais, com montantes, diante das janelas. s: lado da fachada (+1 ou -1 em Y)."""
    for i in range(int((z1 - z0) / passo)):
        z = z0 + i * passo; a, b = y, y + s * .16
        face(m, [(x0, b, z), (x1, b, z), (x1, b, z + .15), (x0, b, z + .15)], AZUL, (0, s, 0)); face(m, [(x0, a, z + .17), (x1, a, z + .17), (x1, b, z + .15), (x0, b, z + .15)], "#4563b4", (0, 0, 1))
        face(m, [(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)], "#22366e", (0, 0, -1))
    n = round((x1 - x0) / 1.55)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; cubo(m, x - .03, x + .03, min(y, y + s * .19), max(y, y + s * .19), z0 - .05, z1, "#2a4286")


def chapa(m, a, b, z0, z1, fora, passo=.45):
    """Parede de telha metálica branca, em canaletas verticais."""
    n = round(math.dist(a, b) / passo); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(n):
        for u, w, cor in ((i, i + .7, "#eceeed"), (i + .7, i + 1, "#c9cdcd")): p, q = f(u / n), f(w / n); [face(m, [(a[0] + fora[0] * k * .04, a[1] + fora[1] * k * .04, z) for a, z in ((p, z0), (q, z0), (q, z1), (p, z1))], cor, (fora[0] * k, fora[1] * k, 0)) for k in (1, -1)]


def paulo_gomes():
    im = Image.new("RGB", (1024, 230), (220, 218, 210)); d = ImageDraw.Draw(im)
    for i in range(0, 1024, 52): d.line((i, 0, i, 230), fill=(208, 206, 198), width=2)
    for i in range(0, 230, 26): d.line((0, i, 1024, i), fill=(206, 204, 196), width=2)
    for k, c in ((4, (170, 167, 160)), (0, (92, 90, 88))): texto(d, (512 + k, 66 + k), "UME PREFEITO", 88, c, 700); texto(d, (512 + k, 166 + k), "PAULO GOMES BARBOSA", 88, c, 990)
    grava(im, "paulogomes-nome"); im = Image.new("RGB", (1024, 110), (165, 157, 134)); texto(ImageDraw.Draw(im), (512, 56), "UME PREFEITO PAULO GOMES BARBOSA", 60, (84, 80, 70), 980); grava(im, "paulogomes-muro")
    centro, giro = [548.47, 1063.45], -84.8; g = random.Random(43); m, v, p = Malha(), Malha(), Malha()
    X0, X1, F, T, Z, L0, L1 = -29.2, 30.6, 11.4, -8.8, 14.6, 4.3, 12.9  # frente em F; brises entre L0 e L1
    # No relevo do jogo a rua sobe para o norte e para a avenida: a escola fica num platô de H metros sobre o centro.
    solo, H = Terreno(centro, giro), 2.1; quadro = lambda a, b, z0, z1, tex: painel(a, b, z0 + H, z1 + H, tex, off=.06)
    prisma_poli(m, [(-32, -31), (34, -31), (34, F), (10, F), (10, 19), (4.6, 19), (4.6, F), (-32, F)], -3.2, .05, "#a9a69c", "#bcb9ae")
    # Bloco principal: empenas nas pontas, faixa branca no alto e as salas atrás dos brises.
    cubo(m, X0 + .5, X1 - .5, T + 1.3, F - 1.3, L0, Z - .6, BRANCO, "#b4b2aa"); cubo(m, X0 + .5, X1 - .5, 2.0, F - .9, 0, L0, BLOCO); cubo(m, X0 + .5, X1 - .5, T, 2.0, L0 - .35, L0, BRANCO, "#d2d0c8")
    cubo(m, X0 + .5, X1 - .5, F - 1.3, F - .3, L0 - .3, L0, CONCRETO, CONCRETO)
    for x0, x1 in ((X0, X0 + .5), (X1 - .5, X1)): cubo(m, x0, x1, T, F, 0, Z, BLOCO, CONCRETO)
    for y, s in ((F, 1), (T, -1)): cubo(m, X0, X1, min(y, y - s * 1.4), max(y, y - s * 1.4), L1, Z, BRANCO, "#d9d7cf")
    ret(X0, X1, 2.0, F); ret(X0, X0 + .6, T, 2.0); ret(X1 - .6, X1, T, 2.0)
    for s, y in ((1, F - 1.3), (-1, T + 1.3)):
        o = Malha()
        for k in range(3):
            for i in range(13): x = -27.4 + i * 4.56; janela(o, x, x + 3.5, L0 + .75 + k * 2.9, L0 + 2.35 + k * 2.9, .02, 4, 2, "#eef0f0")
        junta(m, o, 0 if s > 0 else X0 + X1, y, 0, 0 if s > 0 else 180); brises(m, X0 + .5, X1 - .5, F - .35 if s > 0 else T + .35, L0, L1, s)
    for i in range(12):  # tirantes de concreto que sustentam os brises
        x = X0 + 3 + i * 4.9; [cubo(m, x - .12, x + .12, min(y, y + s * .5), max(y, y + s * .5), L1 - .28, L1, CONCRETO) for y, s in ((F - .2, 1), (T + .2, -1))]
    # Empenas: juntas de concreto, letreiro do lado da Rua Marechal Carmona e a torre dos fundos.
    for x, s in ((X1, 1), (X0, -1)):
        for y in (T, T + 6.6, 4.4, F - .8): cubo(m, min(x, x + s * .05), max(x, x + s * .05), y, y + .8 if y > 4 else y + .5, 0, Z, CONCRETO)
        for z in (4.0, 7.4, 10.8): cubo(m, min(x, x + s * .04), max(x, x + s * .04), T, F, z, z + .35, CONCRETO)
    quadro((X1, 10.2), (X1, -1.6), 7.75, 10.4, "paulogomes_nome")
    cubo(m, X1 - 9, X1 + .02, T, T + 7, Z, 17.6, BLOCO, "#b9b6ac"); cubo(m, X1 - 9.15, X1 + .15, T - .13, T + 7.13, 17.6, 18.6, CONCRETO, "#aba89e"); tronco(m, (X1 - 4, T + 3, 18.6), (X1 - 4, T + 3, 22.5), .05, .02, "#c94a3a", 5)
    for y in (T, T + 6.5): cubo(m, X1, X1 + .05, y, y + .5, Z, 17.6, CONCRETO)
    for i in range(4):  # janelas do térreo na lateral norte
        o = Malha(); janela(o, -.8, .8, 1.5, 3.1, .02, 2, 3, "#eef0f0"); junta(m, o, X1, -6 + i * 3.6, 0, -90)
    # Térreo da frente: faixa de janelas altas, muro cáqui com o nome e o anexo com terraço.
    o = Malha()
    for i in range(6): x = X0 + 1.2 + i * 3.7; janela(o, x, x + 3.3, 1.7, 3.5, .02, 4, 2, "#eef0f0")
    junta(m, o, 0, F - .9, 0)
    for x in (X0 + .7, -17.4, -6.4): cubo(m, x, x + .35, F - .95, F - .78, 0, L0, CONCRETO)
    prisma_poli(m, [(-6.6, F - .9), (-6.6, 14.6), (5.2, 16.6), (5.2, 16.2), (-6.0, 14.3), (-6.0, F - .9)], 0, 3.0, CAQUI, "#b9b19a"); a, b = (5.0, 16.58), (-4.6, 14.95); quadro(b, a, 1.55, 2.45, "paulogomes_muro")
    for i in range(16): t = i / 15; circ(-6.4 + 11.4 * t, 14.6 + 1.9 * t, .35)
    ret(-6.9, -5.9, F - 1, 14.7); A0, A1, AF = 9.6, 28.6, 18.0
    cubo(m, A0, A1, F - .9, AF, 0, 3.9, BLOCO, "#c4c1b7"); ret(A0, A1, F, AF); [cubo(m, x, x + .5, AF, AF + .04, 0, 3.9, CONCRETO) for x in (A0, 15.8, 22.1, A1 - .5)]; cubo(m, A0 - .05, A1 + .05, AF - .1, AF + .06, 3.6, 3.95, CONCRETO, CONCRETO)
    for a, b in (((A0, AF - .1), (A1 - .1, AF - .1)), ((A1 - .1, AF - .1), (A1 - .1, F)), ((A0 + .1, F), (A0 + .1, AF - .1))): grade_ferro(m, a, b, 3.9, 1.05, "#f2f3f1", .9)
    for x0, x1 in ((12.0, 13.6), (24.4, 26.4)):  # portas de enrolar azuis
        cubo(m, x0, x1, AF, AF + .06, .1, 2.6, AZUL); [cubo(m, x0, x1, AF + .06, AF + .08, .2 + k * .2, .26 + k * .2, "#22366e") for k in range(12)]
    o = Malha(); janela(o, 17.6, 19.4, 2.0, 2.9, .02, 2, 2, "#eef0f0"); junta(m, o, 0, AF, 0)
    cubo(m, 5.4, 9.6, F - .88, F - .8, .1, 2.9, "#3b4a55"); [cubo(m, x, x + .08, F - .8, F - .74, .1, 2.9, "#eef0f0") for x in (5.4, 6.4, 7.46, 8.5, 9.5)]; cubo(m, 5.0, 9.6, F - .9, 17.2, 3.0, 3.2, BRANCO, "#d2d0c8")  # entrada
    for x, y in ((6.2, 18.2), (8.6, 18.6)): tronco(p, (x, y, 0), (x, y, 2.4), .03, .03, "#d9dcdf", 6); p.torno([(2.0, 1.15), (2.45, .05), (2.5, .01)], "#1f7a58", x, y, 8); p.torno([(2.43, .04), (1.99, 1.14)], "#1f7a58", x, y, 8); circ(x, y, .15)
    # Jardim da frente, mureta cáqui, mastros e postes.
    cota = lambda x, y, y0: max(solo(x, y) + .14 - H, .1 + (solo(x, 19.6) + .04 - H) * min(1, max(0, (y - y0) / (19.6 - y0))))  # talude do platô até a calçada
    for x0, x1, y0, plano in ((-31.5, 4.6, F - .6, 0), (10, 33.6, AF, 0), (A1, 33.6, 1, 1)):
        nx, ny = round((x1 - x0) / 1.6), 8; y1 = AF if plano else 19.6; f = lambda i, j: (lambda x, y: (x, y, max(.12, solo(x, y) + .14 - H) if plano else cota(x, y, y0)))(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny)
        for i in range(nx):
            for j in range(ny): face(m, [f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], g.choice(("#5f8a3e", "#648f42", "#5a843b")), (0, 0, 1))
        for _ in range(28):
            x, y, z = f(g.uniform(.3, nx - .3), g.uniform(4 if x0 < 0 else .5, ny - .5))
            if x0 < 0 and y < 17 and x > -7.5: continue
            o = Malha(); folhagem_baixa(o, 0, 0, g, g.uniform(.35, .8), 12, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#8a2f4a", "#a8405a", "#5a7a34")))); junta(v, o, x, y, z)
    for a, b in (((-31.5, 19.6), (4.6, 19.6)), ((10, 19.6), (33.7, 19.6)), ((33.7, 19.6), (33.7, 1)), ((4.6, 19.6), (4.6, 17)), ((10, 18), (10, 19.6)), ((-31.6, F), (-31.6, 19.6))):
        L = math.dist(a, b); n = max(1, round(L / 2)); q = lambda k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        for i in range(n):
            (xa, ya), (xb, yb) = q(i / n), q((i + 1) / n); z = max(solo(xa, ya), solo(xb, yb)) - H + .45; cubo(m, min(xa, xb) - .13, max(xa, xb) + .13, min(ya, yb) - .13, max(ya, yb) + .13, -2.6, z, CAQUI, "#b9b19a")
        [circ(*q(i / int(L / .7 + 1)), .3) for i in range(int(L / .7 + 1) + 1)]
    for i, c in enumerate((("#2f8a4c", "#e8c93c"), ("#f1efe8", "#c8372d"), ("#f1efe8", "#3a5fa8"))):
        x, y = 11.4 + i * 1.1, 18.8; tronco(p, (x, y, 0), (x, y, 7.2), .045, .03, "#dfe2e2", 7); circ(x, y, .15)
        for k in range(6): u0, u1 = x + .03 + k * .22, x + .25 + k * .22; w = lambda u: y + .10 * math.sin((u - x) * 4.5); [face(p, [(u0, w(u0), za), (u1, w(u1), za), (u1, w(u1), zb), (u0, w(u0), zb)], c[1] if za == 6.25 else c[0], (0, s, 0)) for za, zb in ((5.95, 6.25), (6.25, 6.65), (6.65, 6.95)) for s in (1, -1)]
    # Placas solares inclinadas na laje.
    for i in range(11):
        x = -26 + i * 4.2
        for y in (-5.4, -1.2, 3.0): q = [(x, y, Z + .1), (x + 3.4, y, Z + .1), (x + 3.4, y + 2.0, Z + 1.0), (x, y + 2.0, Z + 1.0)]; face(p, q, "#26375c", (0, -1, 1)); face(p, [(a, b, c - .03) for a, b, c in q], "#9aa0a4", (0, 1, -1)); [face(p, [(x + 3.4 * k / 3 - .02, y, Z + .11), (x + 3.4 * k / 3 + .02, y, Z + .11), (x + 3.4 * k / 3 + .02, y + 2, Z + 1.01), (x + 3.4 * k / 3 - .02, y + 2, Z + 1.01)], "#c3c9cf", (0, -1, 1)) for k in (0, 1, 2, 3)]; tronco(p, (x + 1.7, y + 1.9, Z - .6), (x + 1.7, y + 1.9, Z + .95), .04, .04, "#8d9396", 5)
    # Pátio coberto sob as salas: pilares, piso e parede dos fundos do térreo.
    for i in range(9): x = X0 + 3.6 + i * 6.6; m.torno([(0, .28), (L0 - .3, .28)], BRANCO, x, T + .8, 12); circ(x, T + .8, .35)
    cubo(m, X0 + .5, X1 - .5, T, 2.0, .05, .08, "#b9b4a8", "#cfcac0"); [cubo(m, x, x + 1.1, 1.92, 1.98, .1, 2.2, c) for x, c in ((-24, "#8fb7d8"), (-15, "#8fb7d8"), (-3, "#7fae6a"), (8, "#8fb7d8"), (20, "#d8b45a"))]
    # Quadra coberta: tela verde embaixo, telha branca em cima e piso azul com linhas amarelas.
    QX0, QX1, QY0, QY1, QZ = -5.0, 30.8, -30.3, -10.2, 8.6; cx, cy = (QX0 + QX1) / 2, (QY0 + QY1) / 2; cubo(m, QX0, QX1, QY0, QY1, .05, .09, "#2c56a8", "#2f5fb8")
    lin = lambda a, b, c, d, cor="#e9c93a": cubo(m, a, b, c, d, .09, .10, cor, cor); [lin(QX0 + 2, QX1 - 2, y, y + .08) for y in (QY0 + 2, QY1 - 2.08)]; [lin(x, x + .08, QY0 + 2, QY1 - 2) for x in (QX0 + 2, cx - .04, QX1 - 2.08)]
    for i in range(28): a, b = i * math.tau / 28, (i + 1) * math.tau / 28; [m.tri([(X + r * math.cos(a), cy + r * math.sin(a), .102), (X + (r + .1) * math.cos(a), cy + (r + .1) * math.sin(a), .102), (X + (r + .1) * math.cos(b), cy + (r + .1) * math.sin(b), .102), (X + r * math.cos(b), cy + r * math.sin(b), .102)], "#e9c93a") for X, r in ((cx, 2.6),)]
    for a, b, d in (((QX0, QY1), (QX1, QY1), (0, 1)), ((QX1, QY0), (QX1, QY1), (1, 0)), ((QX0, QY0), (QX1, QY0), (0, -1)), ((QX0, QY0), (QX0, QY1), (-1, 0))):
        chapa(m, a, b, 3.2, QZ, d); L = math.dist(a, b); n = round(L / 5); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(n + 1): q = f(i / n); cubo(m, q[0] - .16, q[0] + .16, q[1] - .16, q[1] + .16, 0, QZ, "#d5d6d2"); circ(*q, .3)
        if d != (0, 1):
            for i in range(int(L / .7)): t = i * .7 / L; circ(*f(t), .25)
        for z in (.12, 1.1, 2.1, 3.1): tronco(p, (*a, z), (*b, z), .025, .025, "#1f6b4c", 4)
        k = int(L / .5); [tronco(p, (*f(i / k), .1), (*f(min(1, (i + 3) / k)), 3.1), .01, .01, "#1f6b4c", 3) for i in range(k - 2)]; [tronco(p, (*f(min(1, (i + 3) / k)), .1), (*f(i / k), 3.1), .01, .01, "#1f6b4c", 3) for i in range(k - 2)]
    for s in (-1, 1): q = [(QX0 - .4, cy, QZ + 1.5), (QX1 + .4, cy, QZ + 1.5), (QX1 + .4, cy + s * 10.6, QZ - .05), (QX0 - .4, cy + s * 10.6, QZ - .05)]; face(m, q, "#f1f3f2", (0, s * .1, 1)); face(m, [(a, b, c - .06) for a, b, c in q], "#b9bfc0", (0, 0, -1))
    for x in (QX0, QX1): [face(m, [(x, QY0, QZ), (x, QY1, QZ), (x, cy, QZ + 1.46)], "#dfe2e1", (s, 0, 0)) for s in (1, -1)]
    for i in range(8):  # treliças do telhado
        x = QX0 + i * (QX1 - QX0) / 7; tronco(p, (x, QY0, QZ - .5), (x, QY1, QZ - .5), .05, .05, "#8d9396", 5); [tronco(p, (x, cy + s * 10 * k / 5, QZ - .5), (x, cy + s * 10 * (k + .5) / 5, QZ + 1.4 - 1.5 * (k + .5) / 5), .03, .03, "#8d9396", 4) for s in (-1, 1) for k in range(5)]
    for s in (-1, 1):  # traves
        x = cx + s * 15.6; [tronco(p, (x, cy + k * 1.5, .1), (x, cy + k * 1.5, 2.2), .05, .05, "#f2f2ee", 6) for k in (-1, 1)]; tronco(p, (x, cy - 1.5, 2.2), (x, cy + 1.5, 2.2), .05, .05, "#f2f2ee", 6)
    # Parquinho com piso de borracha em ondas coloridas e a horta.
    PX0, PX1, PY0, PY1 = -28.6, -5.6, -21, -9.4; cubo(m, PX0, PX1, PY0, PY1, .05, .08, "#2f6b58", "#35705c")
    for cor, y0, h, z in (("#b98a4e", -19.6, 2.4, .10), ("#2f6e80", -14.4, 2.0, .105), ("#a8583c", -11.4, 1.4, .11)):
        n = 26; w = lambda x: y0 + 1.1 * math.sin((x - PX0) * .33 + z * 700)
        for i in range(n): a, b = PX0 + (PX1 - PX0) * i / n, PX0 + (PX1 - PX0) * (i + 1) / n; face(m, [(a, w(a), z), (b, w(b), z), (b, w(b) + h, z), (a, w(a) + h, z)], cor, (0, 0, 1))
    for bx, by, h, cor in ((-19, -14.6, 1.5, "#2aa06a"), (-13.6, -15.2, 1.3, "#c8372d")):  # duas torres ligadas por um túnel
        for u in (-.7, .7):
            for w in (-.7, .7): cubo(p, bx + u - .07, bx + u + .07, by + w - .07, by + w + .07, .05, h + 2.0, "#5a3428")
        cubo(p, bx - .7, bx + .7, by - .7, by + .7, h - .08, h, "#6a6e72"); [cubo(p, bx - .7, bx + .7, by + s * .7 - .03, by + s * .7 + .03, h, h + .8, "#e0a03a") for s in (-1, 1)]; P = [(bx - 1, by - 1), (bx + 1, by - 1), (bx + 1, by + 1), (bx - 1, by + 1)]
        for i in range(4): a, b = P[i], P[(i + 1) % 4]; face(p, [(*a, h + 2), (*b, h + 2), (bx, by, h + 2.8)], cor, (a[0] + b[0] - 2 * bx, a[1] + b[1] - 2 * by, 2)); face(p, [(*a, h + 1.99), (*b, h + 1.99), (bx, by, h + 2.79)], cor, (0, 0, -1))
        ret(bx - .8, bx + .8, by - .8, by + .8)
    tronco(p, (-18.3, -14.7, 2.0), (-14.3, -15.1, 1.8), .45, .45, "#c23a34", 12); C = [(-19.7, -14.6, 1.85), (-21.0, -14.9, 1.55), (-22.0, -15.8, 1.1), (-22.4, -17.0, .65), (-22.5, -18.2, .4)]
    for i, (a, b) in enumerate(zip(C, C[1:])): tronco(p, a, b, .42, .42, ("#c23a34", "#2b5fb0", "#2b5fb0", "#e8b02c")[i], 12)
    for i in range(6): cubo(p, -19.45, -18.55, -13.9 + (5 - i) * .26, -13.6 + (5 - i) * .26, .05, .05 + .24 * (i + 1), "#c8302c", "#d8443c")
    for s in (-1, 1): tronco(p, (-19 + s * .5, -12.3, .9), (-19 + s * .5, -13.9, 2.3), .03, .03, "#e8c93c", 5); tronco(p, (-19 + s * .5, -12.3, .05), (-19 + s * .5, -12.3, .9), .03, .03, "#e8c93c", 5)
    ret(-19.6, -18.4, -13.9, -12.2); ret(-23, -19.8, -18.6, -14.2); a, b = (-12.9, -15.2, 1.3), (-10.6, -15.4, .1); [tronco(p, (a[0], a[1] + s * .45, a[2]), (b[0], b[1] + s * .45, b[2]), .05, .05, "#2f7a55", 5) for s in (-1, 1)]; [tronco(p, tuple(a[j] + (b[j] - a[j]) * k / 7 + (-.45 if j == 1 else 0) for j in range(3)), tuple(a[j] + (b[j] - a[j]) * k / 7 + (.45 if j == 1 else 0) for j in range(3)), .025, .025, "#d8cfa8", 4) for k in range(8)]
    cubo(m, -28.6, -5.6, -30, -21.4, .05, .10, "#7c7a68", "#6f8f48")
    for i in range(6):
        x, y = -26 + (i % 3) * 7, -28.4 + (i // 3) * 3.6; cubo(m, x, x + 5, y, y + 1.5, .10, .24, "#2a2826", "#3a2c22"); o = Malha(); [folhagem_baixa(o, x + .4 + j * .6, y + .4 + k * .7, g, .34, 14, ("#8ac04a", "#a4d25c", "#6fa83c")) for j in range(8) for k in range(2)]; junta(v, o, 0, 0, .22)
    for a, b in (((-31.6, -30.7), (-31.6, F - .6)), ((-31.6, -30.7), (33.4, -30.7)), ((33.4, -30.7), (33.4, -10.4))):  # muros; a passagem para o pátio fica na Rua Marechal Carmona
        x0, x1, y0, y1 = a[0] - .1, b[0] + .1, a[1] - .1, b[1] + .1; cubo(m, x0, x1, y0, y1, 0, 2.4, BRANCO, "#cfcdc5"); ret(x0, x1, y0, y1)
    cubo(m, 34, 34.8, -10, .6, -2.6, -.15, CONCRETO, "#c9c6bc"); cubo(m, 4.6, 10, 19, 19.9, -2.6, -.12, CONCRETO, "#c9c6bc")  # degraus das duas entradas
    for x0, x1, y0, y1 in ((2, 37, 19.75, 22), (33.8, 37, -12, 19.75)):  # calçada acompanhando a rua
        nx, ny = math.ceil((x1 - x0) / 1.6), math.ceil((y1 - y0) / 1.6); f = lambda i, j: (lambda x, y: (x, y, solo(x, y) + .045 - H))(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny); [face(m, [f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], ("#d3cfc4", "#cbc7bc")[(i + j) % 2], (0, 0, 1)) for i in range(nx) for j in range(ny)]
    # Gente (desenhada pelo jogo): alunos na entrada, no pátio e no parquinho; um porteiro sob o guarda-sol.
    em_pe(g, 7.4, 17.8, 0, "#2c3f6a")
    for x, y, a in ((6.0, 18.6, 160), (8.8, 18.4, 250), (-10, -6, 200), (-9, -5.2, 120), (2, -4.6, 90), (14, -6, 180), (-16, -11, 170), (-24.5, -12, 220)): em_pe(g, x, y, a, "#f3f2ee")
    for x, y in ((3, -18), (12, -22), (20, -17), (8, -25)): em_pe(g, x, y, g.uniform(0, 360), g.choice(("#1c1c1e", "#f3f2ee")))
    for k in (m, v, p): k.v = [(a, b, c + H) for a, b, c in k.v]
    for n, k, perto in (("paulogomes_escola", m, False), ("paulogomes_detalhes", p, True), ("paulogomes_mato", v, True)): k.salvar(n); malha(n, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(4.5, 31.4, 12.5, "ipe"), (5.5, -27.5, 16, "ipe"), (4.8, -29.6, -20, "inga")]; [circ(x, y, .3) for _, x, y, _ in A]
    plantar([W(*q) for q in ((-32, -31), (34, -31), (34, 20.8), (-32, 18.5))], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A])
    salvar("ume-paulo-gomes-barbosa", id_cartografia="43", titulo="Escola Paulo Gomes Barbosa", centro=centro, giro_graus=giro % 360, raio_visivel=520, raio_colisao=48, distancia_lod=110, excluir_pontos=[[553.9, 1062.5], [530.2, 1048.3]], sem_arvores=[],
           pisos=[{"borda": b, "z": H + z, "plano": True} for b, z in (([[X0, T], [X1, T], [X1, 2], [X0, 2]], .08), ([[QX0, QY0], [QX1, QY0], [QX1, QY1], [QX0, QY1]], .09), ([[PX0, PY0], [PX1, PY0], [PX1, PY1], [PX0, PY1]], .11), ([[-32, -31], [34, -31], [34, F], [-32, F]], .05), ([[4.6, F], [10, F], [10, 19], [4.6, 19]], .05), ([[4.6, 19], [10, 19], [10, 19.9], [4.6, 19.9]], -.12), ([[34, -10], [34.8, -10], [34.8, .6], [34, .6]], -.15))],
           spawn={"pos_local": [7.4, 22], "park_local": [0, 26], "foto_frente_local": [-14, 40], "foto_frente_altura": 3, "foto_iso_local": [52, 40], "foto_iso_altura": 26})


LUGARES = {"ume-paulo-gomes-barbosa": paulo_gomes}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
