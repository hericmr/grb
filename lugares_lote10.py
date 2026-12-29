#!/usr/bin/env python3
"""Aquário Municipal de Santos, refeito por fotos aéreas e de quatro lados.

O contorno é o do OpenStreetMap. Eixo local: +X para a cidade, +Y para o sul, -Y para a praça da entrada.
Uso: python3 lugares_lote10.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from lugares_lote9 import ar, janela
from malha_util import Malha, rgb

AZUL, NOITE, MARINHO, CONCRETO, FERRO = "#2f7098", "#4d65a0", "#1d3a55", "#a9a8a2", "#3b4248"
TELHAS = ("#b5563a", "#a84d34", "#c06446", "#9c4a35")


# ---------------------------------------------------------------- pinturas
def curva(p, n=3, fecha=True):
    """Suaviza um contorno cortando os cantos."""
    for _ in range(n):
        q = [] if fecha else [p[0]]
        for a, b in zip(p, p[1:] + p[:1] if fecha else p[1:]):
            q += [tuple(a[k] * .75 + b[k] * .25 for k in range(len(a))), tuple(a[k] * .25 + b[k] * .75 for k in range(len(a)))]
        p = q if fecha else q + [p[-1]]
    return p


def bicho(d, forma, x, y, t, giro, cor, espelho=False):
    a = math.radians(giro); c, s = math.cos(a), math.sin(a); e = -1 if espelho else 1
    d.polygon([(x + (u * e * c - v * s) * t, y + (u * e * s + v * c) * t) for u, v in curva(forma, 2)], fill=cor)


GOLFINHO = [(-1, -.02), (-.8, -.12), (-.5, -.2), (-.12, -.22), (.0, -.42), (.12, -.2), (.5, -.08), (.8, .06), (1.1, -.06), (1.0, .12), (1.12, .3), (.78, .16), (.4, .12), (-.1, .12), (-.2, .34), (-.36, .12), (-.7, .06)]
PEIXE = [(-1, 0), (-.6, -.34), (0, -.46), (.5, -.2), (.95, -.42), (.85, 0), (.95, .42), (.5, .2), (0, .46), (-.6, .34)]
MANTA = [(-.16, -1.0), (.12, -.9), (.3, -.5), (.42, -.1), (.8, .02), (1.0, .2), (.86, .36), (.62, .3), (.3, .48), (-.1, .66), (-.5, 1.0), (-.76, .98), (-.52, .7), (-.42, .3), (-.3, -.1), (-.2, -.5)]


def tartaruga(d, x, y, t, giro):
    for u, v, g in ((-.75, -.5, 215), (-.75, .5, 145), (.7, -.4, -40), (.7, .4, 40)):
        a = math.radians(giro); bicho(d, [(-.55, 0), (0, -.17), (.5, 0), (0, .17)], x + (u * math.cos(a) - v * math.sin(a)) * t, y + (u * math.sin(a) + v * math.cos(a)) * t, t * .75, giro + g, (112, 128, 92))
    bicho(d, PEIXE[:3] + [(.7, 0)] + PEIXE[-2:], x, y, t, giro, (74, 84, 58)); bicho(d, [(-.6, -.25), (0, -.33), (.5, 0), (0, .33), (-.6, .25)], x, y, t, giro, (120, 104, 62)); a = math.radians(giro + 180); d.ellipse([x + math.cos(a) * t * 1.15 - t * .22, y + math.sin(a) * t * 1.15 - t * .2, x + math.cos(a) * t * 1.15 + t * .22, y + math.sin(a) * t * 1.15 + t * .2], fill=(128, 134, 96))


def mar(topo, fundo, semente):
    L, A = 512, 1024; t = np.linspace(0, 1, A)[:, None, None] ** .8; im = Image.fromarray(np.uint8(np.broadcast_to(np.array(topo) * (1 - t) + np.array(fundo) * t, (A, L, 3)))); g = random.Random(semente)
    r = Image.new("L", (L, A)); d = ImageDraw.Draw(r)
    for _ in range(16): x, w = g.uniform(-60, L), g.uniform(6, 26); d.polygon([(x, 0), (x + w, 0), (x + w * 3 - 120, g.uniform(260, 520)), (x - 150, g.uniform(260, 520))], fill=g.randint(40, 110))
    im.paste((206, 246, 240), mask=r.filter(ImageFilter.GaussianBlur(9))); return im, ImageDraw.Draw(im), g


def pedras(d, g, y0, tons):
    for i in range(46):
        x, y, r = g.uniform(-20, 530), g.uniform(y0, 1040), g.uniform(26, 74); y += abs(x - 256) * -.12; d.ellipse((x - r, y - r * .7, x + r, y + r * .8), fill=g.choice(tons)); d.arc((x - r, y - r * .7, x + r, y + r * .8), 190, 300, fill=(86, 122, 116), width=3)


def texturas():
    im, d, g = mar((96, 214, 206), (16, 66, 122), 3)  # golfinhos, garoupa e tartaruga, do lado sul do bloco dos pinguins
    d.polygon(curva([(0, 330), (70, 380), (130, 500), (170, 640), (250, 780), (330, 1024), (0, 1024)]), fill=(20, 48, 52)); pedras(d, g, 760, ((22, 50, 54), (30, 66, 64), (18, 40, 48), (40, 76, 66)))
    for x, y, t, a in ((250, 100, 118, 14), (290, 205, 128, 18), (330, 340, 104, 48)): bicho(d, GOLFINHO, x, y, t, a, (44, 86, 118)); bicho(d, [(u, v * .5 + .05) for u, v in GOLFINHO], x, y + t * .05, t * .8, a, (138, 182, 192))
    bicho(d, PEIXE, 330, 500, 92, -4, (88, 92, 52)); [d.ellipse((330 + u - 6, 500 + v - 6, 330 + u + 6, 500 + v + 6), fill=(168, 160, 96)) for u, v in ((-46, -8), (-20, 14), (6, -18), (30, 6), (-4, 4))]; d.ellipse((262, 484, 274, 496), fill=(240, 236, 210))
    tartaruga(d, 330, 690, 48, 12); tartaruga(d, 170, 730, 34, -20)
    for i in range(26): x, y = g.uniform(40, 480), g.uniform(560, 960); bicho(d, PEIXE, x, y, g.uniform(9, 20), g.uniform(-20, 20), g.choice(((222, 214, 150), (92, 206, 206), (226, 232, 226))), g.random() < .5)
    [d.line(curva([(g.uniform(200, 500), 1010), (g.uniform(220, 500), 960), (g.uniform(240, 500), 900)], 2, False), fill=(120, 226, 220), width=4) for _ in range(10)]; grava(im, "aquario-golfinhos")
    im, d, g = mar((66, 150, 186), (14, 44, 84), 8)  # arraia-manta, do lado sul do bloco leste
    for i in range(34): x, y = g.uniform(0, 260), 30 + g.uniform(0, 110); bicho(d, PEIXE, x, y, g.uniform(8, 15), -24, (164, 206, 214))
    d.line(curva([(215, 270), (120, 262), (0, 236)], 3, False), fill=(24, 46, 66), width=5); bicho(d, [(u - .03, v + .035) for u, v in MANTA], 280, 300, 246, 0, (186, 214, 216)); bicho(d, MANTA, 280, 296, 246, 0, (34, 52, 72)); bicho(d, [(u * .5, v * .7) for u, v in MANTA], 290, 270, 246, 0, (48, 70, 92)); d.ellipse((432, 322, 486, 376), fill=(20, 32, 48)); d.arc((426, 316, 492, 382), 20, 250, fill=(190, 212, 214), width=6)
    pedras(d, g, 900, ((26, 40, 56), (34, 52, 66), (20, 32, 46))); tartaruga(d, 290, 730, 62, -62)
    for y in range(850, 1000, 22): d.line(curva([(90, y), (170, y - 18), (260, y + 10), (360, y - 14)], 2, False), fill=(84, 168, 196), width=3)
    grava(im, "aquario-manta")
    im = Image.new("RGB", (1024, 512), (29, 58, 85)); d = ImageDraw.Draw(im); C = (226, 228, 224)  # letreiro do tanque
    m = Image.new("RGB", (900, 330), (29, 58, 85)); q = ImageDraw.Draw(m); texto(q, (430, 70), "AQUÁRIO DE", 96, C, 620); texto(q, (450, 200), "SANTOS", 190, C, 800); im.paste(m.rotate(-3, Image.BICUBIC, fillcolor=(29, 58, 85)), (62, 20)); d.line(curva([(120, 318), (420, 352), (760, 372), (930, 330)], 3, False), fill=C, width=13)
    for x, y, t in ((430, 420, 50), (350, 478, 24), (560, 470, 28)): d.line(curva([(x + t, y - t * .5), (x, y + t * .45), (x - t, y), (x, y - t * .45), (x + t, y + t * .5)], 3, False), fill=C, width=7)
    grava(im, "aquario-letreiro")
    im = Image.new("RGB", (1024, 256), (232, 232, 222)); d = ImageDraw.Draw(im); g = random.Random(5)  # peixes-robô do banco: desenho próprio
    for _ in range(34): x, y, r = g.uniform(0, 1024), g.choice((0, 256)) + g.uniform(-20, 20), g.uniform(20, 66); d.ellipse((x - r * 1.5, y - r * .6, x + r * 1.5, y + r * .6), fill=(112, 196, 214))
    for x, t in ((230, 150), (610, 104), (880, 84)):
        d.polygon(curva([(x + t * .8, 128), (x + t * 1.4, 128 - t * .55), (x + t * 1.22, 128), (x + t * 1.4, 128 + t * .55)], 2), fill=(126, 190, 44)); d.polygon(curva([(x - t * .3, 90), (x, 128 - t * .74), (x + t * .5, 104)], 2), fill=(126, 190, 44)); d.polygon(curva([(x - t * .3, 160), (x + t * .1, 128 + t * .74), (x + t * .4, 150)], 2), fill=(126, 190, 44))
        bicho(d, PEIXE[:3] + [(1, 0)] + PEIXE[-2:], x, 128, t, 0, (74, 76, 82)); d.polygon(curva([(x + t * .02, 128 - t * .44), (x + t * .9, 120), (x + t * .9, 136), (x + t * .02, 128 + t * .44)], 1), fill=(118, 92, 158)); [d.arc((x + t * k - 16, 128 - 26 + j * 24, x + t * k + 12, 128 + j * 24), 270, 90, fill=(62, 44, 96), width=3) for k in (.18, .38, .58) for j in (0, 1)]
        d.ellipse((x - t * .78, 128 - t * .3, x - t * .4, 128 + t * .08), fill=(238, 238, 226), outline=(30, 32, 34), width=4); d.ellipse((x - t * .66, 128 - t * .2, x - t * .52, 128 - t * .04), fill=(20, 22, 24)); d.rectangle((x - t * .3, 128 - t * .2, x - t * .06, 128 + t * .06), fill=(170, 174, 176), outline=(30, 32, 34), width=3)
    grava(im, "aquario-banco")
    im, d, g = mar((130, 200, 218), (60, 140, 176), 4); im = im.resize((1024, 384)); d = ImageDraw.Draw(im)  # painel das três escotilhas
    for x in (240, 520, 800): d.ellipse((x - 112, 118, x + 112, 342), fill=(16, 30, 44)); d.arc((x - 112, 118, x + 112, 342), 120, 300, fill=(188, 222, 228), width=9)
    for i in range(18): bicho(d, PEIXE, g.uniform(20, 1000), g.uniform(20, 100), g.uniform(10, 24), 0, g.choice(((236, 150, 60), (240, 236, 214), (40, 96, 140))), g.random() < .5)
    grava(im, "aquario-escotilhas")


# ---------------------------------------------------------------- construção
def face(m, pts, cor, d):
    """Quadrilátero ou triângulo virado para o lado d."""
    a, b, c = (np.array(p, float) for p in pts[:3]); m.tri(pts if np.dot(np.cross(b - a, c - a), d) > 0 else pts[::-1], cor)


def pedra(o, x0, x1, y0, y1, z0, z1, g, tons=("#8c8475", "#a0988a", "#776f62", "#948a7c", "#6f695e")):
    """Pilar de pedra irregular com juntas claras."""
    cubo(o, x0, x1, y0, y1, z0, z1, "#d3cdbf", "#b9b2a4")
    lados = (((x0, y1), (x1, y1), (0, 1)), ((x1, y1), (x1, y0), (1, 0)), ((x1, y0), (x0, y0), (0, -1)), ((x0, y0), (x0, y1), (-1, 0)))
    for a, b, n in lados:
        L = math.dist(a, b); f = max(1, round((z1 - z0) / .46))
        for k in range(f):
            t = 0; za, zb = z0 + (z1 - z0) * k / f + .025, z0 + (z1 - z0) * (k + 1) / f - .025
            while t < L - .05:
                w = min(L - t, g.uniform(.4, .8)); w = L - t if L - t - w < .25 else w; p = lambda s, z: (a[0] + (b[0] - a[0]) * s / L + n[0] * .035, a[1] + (b[1] - a[1]) * s / L + n[1] * .035, z); face(o, [p(t + .025, za), p(t + w - .025, za), p(t + w - .025, zb), p(t + .025, zb)], tuple(rgb(g.choice(tons)) * g.uniform(.9, 1.08)), (*n, 0)); t += w


def telhas(m, p, q, r, s, g, larg=.42, fiadas=6):
    """Água de telhado: p-q no beiral, s-r em cima, em canais claros e escuros."""
    mix = lambda u, v, t: tuple(u[k] + (v[k] - u[k]) * t for k in range(3)); n = max(1, round(math.dist(p, q) / larg))
    for j in range(n):
        base = rgb(TELHAS[j % 2]) * g.uniform(.95, 1.05)
        for k in range(fiadas):
            a, b = mix(p, s, k / fiadas), mix(q, r, k / fiadas); c, d = mix(q, r, (k + 1) / fiadas), mix(p, s, (k + 1) / fiadas); t = [mix(a, b, j / n), mix(a, b, (j + 1) / n), mix(d, c, (j + 1) / n), mix(d, c, j / n)]; t = [v for i, v in enumerate(t) if all(math.dist(v, w) > .01 for w in t[:i])]
            if len(t) > 2: face(m, t, tuple(base * (.9 + .05 * ((k * 7 + j * 3) % 4))), (0, 0, 1))


def tunel(m, x, y, z, comp, larg, giro, cor="#a7b0b2", pilares=True):
    """Marquise em abóbada translúcida com arcos de ferro. Vai de y=0 a y=comp antes de girar."""
    o = Malha(); n = 8; P = [(larg / 2 * math.cos(math.pi * i / n), z + larg * .36 * math.sin(math.pi * i / n)) for i in range(n + 1)]; seg = max(1, round(comp / 2.2))
    for j in range(seg):
        ya, yb = comp * j / seg, comp * (j + 1) / seg
        for i in range(n):
            q = [(P[i][0], ya, P[i][1]), (P[i][0], yb, P[i][1]), (P[i + 1][0], yb, P[i + 1][1]), (P[i + 1][0], ya, P[i + 1][1])]; d = (P[i][0] + P[i + 1][0], 0, .8); c = tuple(rgb(cor) * (.92 + .1 * (i % 2))); face(o, q, c, d); face(o, [(a, b, h - .03) for a, b, h in q], "#8a9496", (-d[0], 0, -.8))
    for j in range(seg + 1):
        yy = comp * j / seg; [tronco(o, (P[i][0], yy, P[i][1]), (P[i + 1][0], yy, P[i + 1][1]), .04, .04, FERRO, 5) for i in range(n)]
        if pilares and j % 2 == 0: [tronco(o, (s * larg / 2, yy, 0), (s * larg / 2, yy, z), .06, .06, FERRO, 6) for s in (-1, 1)]
    for s in (-1, 1): tronco(o, (s * larg / 2, 0, z), (s * larg / 2, comp, z), .05, .05, FERRO, 5)
    junta(m, o, x, y, 0, giro)
    if pilares:
        a = math.radians(giro)
        for j in range(0, seg + 1, 2): [circ(x + s * larg / 2 * math.cos(a) - comp * j / seg * math.sin(a), y + s * larg / 2 * math.sin(a) + comp * j / seg * math.cos(a), .15) for s in (-1, 1)]


def ripado(m, x0, x1, y, z0, z1, fundo="#5b6266"):
    """Parede de brises horizontais, virada para o sul."""
    face(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], fundo, (0, 1, 0)); n = round((z1 - z0) / .2)
    for k in range(n): z = z0 + (z1 - z0) * (k + .5) / n; face(m, [(x0, y + .14, z - .05), (x1, y + .14, z - .05), (x1, y + .14, z + .05), (x0, y + .14, z + .05)], "#b9bcb8", (0, 1, 0)); face(m, [(x0, y, z + .06), (x1, y, z + .06), (x1, y + .14, z + .05), (x0, y + .14, z + .05)], "#d0d2ce", (0, 0, 1))


def bloco_painel(m, x0, x1, y0, y1, h, lado, tubos):
    """Bloco alto com moldura azul e painel de concreto recuado. lado: -1 praia, +1 cidade."""
    r = 1.0; (a, b) = (x0 + r, x1) if lado < 0 else (x0, x1 - r); (p, q) = (x0, x0 + r) if lado < 0 else (x1 - r, x1); cubo(m, a, b, y0, y1, 0, h, NOITE, "#8b8982")
    cubo(m, p, q, y0, y0 + .55, 0, h, NOITE); cubo(m, p, q, y1 - .55, y1, 0, h, NOITE); cubo(m, p, q, y0, y1, h - .55, h, NOITE, "#8b8982"); X = a - .02 if lado < 0 else b + .02; ya, yb = y0 + .55, y1 - .55; cubo(m, p, q, ya, yb, 0, .9, "#8d8b84", "#77756e")
    Y = (lambda u: ya + (yb - ya) * u) if lado < 0 else (lambda u: yb - (yb - ya) * u); za, zb = .9, h - .55; g = random.Random(int(h * 10 + lado)); nu, nv = 5, 6
    for i in range(nu):
        for j in range(nv): face(m, [(X, Y(i / nu), za + (zb - za) * j / nv), (X, Y((i + 1) / nu), za + (zb - za) * j / nv), (X, Y((i + 1) / nu), za + (zb - za) * (j + 1) / nv), (X, Y(i / nu), za + (zb - za) * (j + 1) / nv)], tuple(rgb("#d9cfae") * g.uniform(.975, 1.015)), (lado, 0, 0))
    for t, fecha in tubos:
        P = [(X + lado * .16, Y(u), zb - (zb - za) * v) for u, v in curva(t, 1, fecha)]
        for a, b in zip(P, P[1:] + (P[:1] if fecha else [])): tronco(m, a, b, .075, .075, "#53688c", 5)
        for a in P[::4]: tronco(m, a, (X, a[1], a[2]), .03, .03, "#33404e", 4)
    ret(x0, x1, y0, y1)


PINGUINS = [([(.13, .225), (.22, .18), (.29, .15), (.37, .17), (.42, .22), (.41, .28), (.37, .42), (.36, .6), (.375, .8), (.36, .94)], False), ([(.13, .225), (.25, .215), (.33, .235), (.33, .3), (.24, .42), (.14, .56), (.1, .72), (.09, .94)], False),
            ([(.94, .03), (.8, .05), (.66, .12), (.57, .22), (.55, .34), (.45, .48), (.43, .62), (.44, .8), (.42, .94)], False), ([(.94, .03), (.86, .09), (.74, .17), (.68, .28), (.72, .42), (.74, .58), (.69, .78), (.62, .95)], False), ([(.02, .98), (.12, .945), (.24, .98), (.36, .945), (.46, .98), (.6, .945), (.72, .98)], False)]
CAUDA = [([(.05, .3), (.15, .6), (.26, .84), (.26, .58), (.33, .46), (.43, .43), (.5, .48), (.57, .42), (.7, .5), (.82, .62), (.92, .76), (.9, .56), (.82, .46), (.9, .36), (.72, .26), (.44, .06), (.5, .24)], False), ([(.2, .44), (.25, .32), (.35, .26), (.52, .22), (.42, .2), (.28, .13), (.34, .25)], False)]


def aquario():
    texturas(); centro, giro = [3251.29, 6139.04], -13.1; g = random.Random(226); m, t, v = Malha(), Malha(), Malha(); YC, XF, XE = -4.0, -22.5, 13.6; CX, CY = 25.0, -2.1
    prisma_poli(m, [(-31.5, -13.5), (-24, -15.5), (3, -15.6), (3, -30), (28, -24), (35, -13), (36, 6), (31, 27.5), (-28, 27.5), (-31.8, 14)], 0, .05, "#a8a59b", "#c4beb0")
    for x, y, a, b in ((9.5, -20, 2.0, .8), (12, -24, 1.7, .7), (1.5, -18.5, 1.5, .6), (16, -21.8, 1.6, .7), (8.4, -27.2, 1.9, .8), (-10, -14.6, 1.3, .5), (-20, -14.4, 1.2, .5)):  # manchas do mosaico português
        m.tri([(x + a * math.cos(i * math.tau / 18), y + b * math.sin(i * math.tau / 18), .056) for i in range(18)], "#8e6d58")
    # Prédio de 1945: pista de telhas em volta de um lanternim, ponta redonda para a praia.
    A = [math.pi * 1.5 - math.pi * i / 14 for i in range(15)]; anel = lambda R: [(XE, YC - R)] + [(XF + R * math.cos(a), YC + R * math.sin(a)) for a in A] + [(XE, YC + R)]
    E, I, K, C = anel(9.15), anel(4.6), anel(3.7), anel(4.1); poe = lambda p, z: (*p, z)
    for i in range(len(E) - 1):
        telhas(t, poe(E[i], 4.05), poe(E[i + 1], 4.05), poe(I[i + 1], 6.05), poe(I[i], 6.05), g); n = ((E[i][0] + E[i + 1][0]) / 2 - max(XF, (E[i][0] + E[i + 1][0]) / 2), (E[i][1] + E[i + 1][1]) / 2 - YC, 0)
        face(t, [poe(E[i], 3.9), poe(E[i + 1], 3.9), poe(E[i + 1], 4.05), poe(E[i], 4.05)], "#e4ddcd", n); face(t, [poe(E[i], 3.92), poe(E[i + 1], 3.92), poe(I[i + 1], 3.92), poe(I[i], 3.92)], "#cfc8b9", (0, 0, -1)); face(t, [poe(I[i], 5.6), poe(I[i + 1], 5.6), poe(K[i + 1], 5.6), poe(K[i], 5.6)], "#6c675f", (0, 0, 1)); face(t, [poe(I[i], 5.6), poe(I[i + 1], 5.6), poe(I[i + 1], 6.05), poe(I[i], 6.05)], "#b3553a", tuple(-k for k in n)); face(t, [poe(K[i], 5.6), poe(K[i + 1], 5.6), poe(K[i + 1], 6.9), poe(K[i], 6.9)], "#d9d6cc", n)
        cume = lambda p: (max(XF, p[0]), YC, 8.35); telhas(t, poe(C[i], 6.85), poe(C[i + 1], 6.85), cume(C[i + 1]), cume(C[i]), g, .42, 4)
        L = math.dist(K[i], K[i + 1]); k = max(1, int(L / 3))
        for j in range(k):
            s0, s1 = (j + .2) / k, (j + .8) / k; w = lambda s, z: (K[i][0] + (K[i + 1][0] - K[i][0]) * s + n[0] * .005, K[i][1] + (K[i + 1][1] - K[i][1]) * s + n[1] * .005, z); face(t, [w(s0, 6.1), w(s1, 6.1), w(s1, 6.7), w(s0, 6.7)], "#2b3338", n)
    for z, R, c in ((6.9, 3.7, "#d9d6cc"), (4.05, 9.15, "#d9d6cc")): face(t, [(XE, YC - R, z), (XE, YC + R, z), (XE, YC, z + (1.5 if R < 5 else 2.0))], c, (1, 0, 0))
    for a, b in zip([(XF, YC, 8.37)], [(XE, YC, 8.37)]): tronco(t, a, b, .13, .13, "#8f4330", 6)
    for x in (-15, -6, 3): [t.torno([(6.0 + dz, .32), (7.2 + dz, .32), (7.2 + dz, .5), (7.5 + dz, .5), (7.6 + dz, .1)], "#b9b4a8", x + dx, YC + dy, 10) for dx, dy, dz in ((0, 1.6, 1.0), (4, 6.2, -.6))]
    N = [(x, YC - 8.2) for x in (XE, 9.4, 3.8, -3.2, -9.7, -16.2, XF)]; W = [(XF + 8.2 * math.cos(a), YC + 8.2 * math.sin(a)) for a in [math.pi * 1.5 - math.pi * i / 5 for i in range(1, 6)]]; S = [(x, YC + 8.2) for x in (-16.2, -9.7, -3.2, 3.8, XE)]; P = N + W + S
    prisma_poli(m, [p for p in P], 0, 4.0, AZUL, "#8a857a")
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = math.dist(a, b); o = Malha(); face(o, [(0, .03, 1.62), (L, .03, 1.62), (L, .03, 1.78), (0, .03, 1.78)], "#cfcabd", (0, 1, 0)); arco = i == 8; k = 3 if L > 4.5 else 2; w = min(1.35, (L - 1.8) / k - .25); cubo(o, 0, L, 0, .14, 0, .55, "#8f897c", "#a49e90")
        if arco:  # porta em arco de pedra na ponta da praia
            for j in range(9): u0, u1 = math.pi * j / 9, math.pi * (j + 1) / 9; face(o, [(L / 2 + 1.75 * math.cos(u), .1, 1.5 + 1.75 * math.sin(u)) for u in (u0, u1)] + [(L / 2 + 1.2 * math.cos(u), .1, 1.5 + 1.2 * math.sin(u)) for u in (u1, u0)], tuple(rgb("#8c8475") * (.88 + .16 * (j % 2))), (0, 1, 0))
            face(o, [(L / 2 - 1.2, .15, 0), (L / 2 + 1.2, .15, 0), (L / 2 + 1.2, .15, 1.5)] + [(L / 2 + 1.2 * math.cos(math.pi * j / 9), .15, 1.5 + 1.2 * math.sin(math.pi * j / 9)) for j in range(1, 9)] + [(L / 2 - 1.2, .15, 1.5)], "#1d2529", (0, 1, 0))
        else: [janela(o, L / 2 + (j - (k - 1) / 2) * (w + .35) - w / 2, L / 2 + (j - (k - 1) / 2) * (w + .35) + w / 2, 1.85, 3.35, .03, 1, 4, "#dcdcd4") for j in range(k)]
        if i: pedra(o, -.45, .45, -.2, .3, 0, 3.95, g)
        junta(m, o, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    ret(XF, XE, YC - 8.3, YC + 8.3); [circ(XF + dx, YC + dy, r) for dx, dy, r in ((0, 0, 8.35),)]
    # Entrada pela praça: chaminé e pórtico de pedra com arco, e a marquise em abóbada.
    o = Malha(); pedra(o, 8.2, 9.8, -13.2, -11.9, 0, 6.3, g); telhas(o, (7.9, -13.5, 6.3), (10.1, -13.5, 6.3), (9, -12.55, 7.0), (9, -12.55, 7.0), g, .4, 2); telhas(o, (7.9, -11.6, 6.3), (10.1, -11.6, 6.3), (9, -12.55, 7.0), (9, -12.55, 7.0), g, .4, 2); telhas(o, (7.9, -13.5, 6.3), (7.9, -11.6, 6.3), (9, -12.55, 7.0), (9, -12.55, 7.0), g, .4, 2); telhas(o, (10.1, -13.5, 6.3), (10.1, -11.6, 6.3), (9, -12.55, 7.0), (9, -12.55, 7.0), g, .4, 2)
    for x in (4.0, 7.2): pedra(o, x, x + .9, -15, -12, 0, 2.7, g)
    for j in range(11):
        u0, u1 = math.pi * j / 11, math.pi * (j + 1) / 11; f = lambda u, r: (6.05 + r * math.cos(u), -15.03, 2.2 + r * math.sin(u)); face(o, [f(u0, 1.15), f(u1, 1.15), f(u1, 1.75), f(u0, 1.75)], tuple(rgb("#91897a") * (.86 + .17 * (j % 2))), (0, -1, 0)); h = lambda u: (6.05 + 2.05 * math.cos(u), -15.0, 5.35 - abs(math.cos(u)) * 1.35); face(o, [f(u0, 1.7), f(u1, 1.7), h(u1), h(u0)], tuple(rgb("#a29a8b") * (.9 + .12 * (j % 3))), (0, -1, 0)); k = lambda u, y: (6.05 + 1.15 * math.cos(u), y, 2.2 + 1.15 * math.sin(u)); face(o, [k(u0, -15), k(u1, -15), k(u1, -12.3), k(u0, -12.3)], "#7a7367", (-math.cos((u0 + u1) / 2), 0, -math.sin((u0 + u1) / 2)))
    cubo(o, 4.9, 7.2, -12.6, -12.35, 0, 3.4, "#232c31"); cubo(o, 5.98, 6.12, -12.66, -12.6, 0, 2.6, "#7f8a8e"); telhas(o, (3.6, -15.5, 3.95), (3.6, -11.5, 3.95), (6.05, -11.5, 5.6), (6.05, -15.5, 5.6), g, .42, 4); telhas(o, (8.5, -15.5, 3.95), (8.5, -11.5, 3.95), (6.05, -11.5, 5.6), (6.05, -15.5, 5.6), g, .42, 4); [face(o, [(a, -15.5, 3.93), (a, -11.5, 3.93), (6.05, -11.5, 5.58), (6.05, -15.5, 5.58)], "#8d7a64", (0, 0, -1)) for a in (3.6, 8.5)]
    junta(m, o); ret(4.0, 4.9, -15, -12); ret(7.2, 9.8, -15, -12); ret(4.0, 8, -12.9, -12); tunel(m, 6.05, -15.6, 2.9, 12.5, 3.3, 180); cubo(m, 4.9, 7.2, -15.4, -12.6, 0, .1, "#b3ad9f", "#bdb7a9")
    # Tanque redondo, com cobogó, letreiro, cúpula branca e o muro vinho que o abraça na rua.
    R, n = 8.6, 56; aro = lambda r, a: (CX + r * math.cos(a), CY + r * math.sin(a))
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n; d = (math.cos(a), math.sin(a), 0); p, r = aro(R, a), aro(R, b); pi, ri = aro(R - .35, a), aro(R - .35, b)
        for za, zb, c in ((0, 2.75, MARINHO), (2.75, 2.85, "#12283d"), (2.85, 5.0, MARINHO), (5.0, 5.08, "#12283d"), (5.08, 6.3, MARINHO), (6.6, 7.75, MARINHO), (7.75, 7.83, "#12283d"), (7.83, 8.7, MARINHO)): face(m, [poe(p, za), poe(r, za), poe(r, zb), poe(p, zb)], c, d)
        face(m, [poe(p, 6.3), poe(r, 6.3), poe(r, 6.6), poe(p, 6.6)], "#0f1d2a", d)
        for j in range(3): u, w = a + (b - a) * (j + .1) / 3, a + (b - a) * (j + .6) / 3; face(m, [poe(aro(R + .01, u), 6.34), poe(aro(R + .01, w), 6.34), poe(aro(R + .01, w), 6.56), poe(aro(R + .01, u), 6.56)], "#5d7387", d)
        face(m, [poe(p, 8.7), poe(r, 8.7), poe(ri, 8.7), poe(pi, 8.7)], "#7f8f98", (0, 0, 1)); face(m, [poe(pi, 7.7), poe(ri, 7.7), poe(ri, 8.7), poe(pi, 8.7)], "#5f7f86", (-d[0], -d[1], 0)); face(m, [poe(pi, 7.7), poe(ri, 7.7), poe(aro(5.8, b), 7.7), poe(aro(5.8, a), 7.7)], "#8a705c", (0, 0, 1))
        for (r0, z0), (r1, z1) in (((5.8, 7.7), (5.8, 7.95)), ((5.8, 7.95), (3.9, 8.5)), ((3.9, 8.5), (2.3, 8.75)), ((2.3, 8.95), (0, 9.2))): u = [poe(aro(r0, a), z0), poe(aro(r0, b), z0), poe(aro(r1, b), z1)] + ([poe(aro(r1, a), z1)] if r1 else []); face(m, u, "#eceeee" if i % 4 else "#c9d0d2", (d[0], d[1], 1.5))
    for i in range(30):
        a, b = math.radians(-62 + i * 4.6), math.radians(-62 + (i + 1) * 4.6); z = 8.1 if i < 24 else 8.1 - (i - 23) * .5
        for r, s in ((9.9, 1), (9.6, -1)): face(m, [poe(aro(r, a), 0), poe(aro(r, b), 0), poe(aro(r, b), z), poe(aro(r, a), z)], "#8a4038" if s > 0 else "#9c5045", (s * math.cos(a), s * math.sin(a), 0))
        face(m, [poe(aro(9.6, a), z), poe(aro(9.6, b), z), poe(aro(9.9, b), z), poe(aro(9.9, a), z)], "#a8655a", (0, 0, 1))
    for a in (-62, 76): p, r = aro(9.6, math.radians(a)), aro(9.9, math.radians(a)); [face(m, [poe(p, 0), poe(r, 0), poe(r, 8.1 if a < 0 else 4.6), poe(p, 8.1 if a < 0 else 4.6)], "#8a4038", (s * math.sin(math.radians(a)), -s * math.cos(math.radians(a)), 0)) for s in (-1, 1)]
    circ(CX, CY, 9.95); p, r = -78, -122
    for i in range(8): a, b = (math.radians(p + (r - p) * k / 8) for k in (i, i + 1)); painel(aro(R + .06, a), aro(R + .06, b), 3.05, 6.2, "aquario_letreiro", u=(i + 1) / 8, u0=i / 8, off=.02)
    c, w = math.radians(-104), 4.1; ex, ey = math.sin(c), -math.cos(c); K0 = aro(R + 1.1, c); a, b = (K0[0] - ex * w, K0[1] - ey * w), (K0[0] + ex * w, K0[1] + ey * w); o = Malha(); cubo(o, 0, 2 * w, -.3, 0, 0, 3.0, "#3e88ac", "#6aa6c0"); junta(m, o, *a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); painel(a, b, 0, 3.0, "aquario_escotilhas", off=.03); [circ(a[0] + (b[0] - a[0]) * i / 9, a[1] + (b[1] - a[1]) * i / 9, .4) for i in range(10)]
    B = [math.radians(-66 - 6 * i) for i in range(11)]
    for i in range(10):  # banco curvo com os peixes-robô
        a, b = B[i], B[i + 1]; d = (math.cos(a), math.sin(a), 0); p, r = aro(14.2, a), aro(14.2, b); p2, r2 = aro(13.9, a), aro(13.9, b); p3, r3 = aro(14.9, a), aro(14.9, b); face(m, [poe(p, 1.35), poe(r, 1.35), poe(r2, 1.35), poe(p2, 1.35)], "#d8d6cc", (0, 0, 1)); face(m, [poe(p2, 0), poe(r2, 0), poe(r2, 1.35), poe(p2, 1.35)], "#c9c7bd", (-d[0], -d[1], 0)); face(m, [poe(p, .45), poe(r, .45), poe(r3, .45), poe(p3, .45)], "#c4c1b6", (0, 0, 1)); face(m, [poe(p3, .3), poe(r3, .3), poe(r3, .45), poe(p3, .45)], "#a9a69b", d); painel(p, r, 0, 1.35, "aquario_banco", u=(i + 1) / 10, u0=i / 10, off=.02); circ(*aro(14.4, (a + b) / 2), .75)
    cubo(m, 13.6, 17.6, -11.6, -6, 0, 3.9, "#24425c", "#7d7a72"); cubo(m, 14.4, 16.6, -11.66, -11.6, 0, 2.5, "#12202b"); [cubo(m, x - .03, x + .03, -11.7, -11.66, 0, 2.5, "#7f8a8e") for x in (14.4, 15.5, 16.6)]; ret(13.6, 17.6, -11.7, -5)
    # Ala nova, ao sul: brises, vidro escuro e os dois blocos com murais.
    cubo(m, -23, 15, 13, 23.4, 0, 7.6, "#8d918f", "#8a705c"); [cubo(m, *k, 7.6, 7.95, "#a5a49d", "#bab8b0") for k in ((-23, 15, 13, 13.3), (-23, 15, 23.1, 23.4))]; ret(-23, 15, 13, 23.6); ripado(m, -23, -13, 23.42, .7, 7.5); ripado(m, 5, 15, 23.42, 2.6, 7.5, "#33588f"); face(m, [(5, 23.43, 0), (15, 23.43, 0), (15, 23.43, 2.6), (5, 23.43, 2.6)], "#3c5486", (0, 1, 0))
    cubo(m, -13, 5, 23.2, 25.4, 0, 8.0, "#23282c", "#8e9291"); ret(-13, 5, 23, 25.5); f = random.Random(9)
    for i in range(9):
        for k in range(4):
            x0, x1, z0, z1 = -13 + i * 2 + .05, -11 + i * 2 - .05, k * 2 + .05, k * 2 + 1.95; c = rgb("#3d4f5c") * f.uniform(.72, 1.18) * (1 + .1 * k); face(m, [(x0, 25.43, z0), (x1, 25.43, z0), (x1, 25.43, z1), (x0, 25.43, z1)], tuple(c), (0, 1, 0)); face(m, [(x0 + .3, 25.44, z0 + .1), (x0 + .7, 25.44, z0 + .1), (x0 + 1.5, 25.44, z1 - .1), (x0 + 1.1, 25.44, z1 - .1)], tuple(c * 1.22), (0, 1, 0))
    for x, d in ((-13.01, -1), (5.01, 1)): [face(m, [(x, 23.6, k * 2 + .05), (x, 25.35, k * 2 + .05), (x, 25.35, k * 2 + 1.95), (x, 23.6, k * 2 + 1.95)], "#36444f", (d, 0, 0)) for k in range(4)]
    tunel(m, -3, 25.4, 2.9, 5, 3.2, 0); bloco_painel(m, -28.6, -23, 13.9, 23.6, 10.6, -1, PINGUINS); bloco_painel(m, 15, 20.2, 13.9, 23.6, 10.6, 1, CAUDA)
    painel((-28.6, 23.6), (-23, 23.6), .02, 10.6, "aquario_golfinhos", off=.03); painel((15, 23.6), (20.2, 23.6), .02, 10.6, "aquario_manta", off=.03)
    # Miolo técnico entre os dois prédios, dutos e passagem coberta até o tanque.
    cubo(m, -19, 14, 4.6, 13, 0, 3.5, CONCRETO, "#7f7c74"); ret(-19, 15, 4.3, 13); cubo(m, -14, 9, 6.0, 6.8, 3.5, 4.3, "#b2b1aa", "#c2c1ba"); [cubo(m, x, x + 3.4, 8.2, 9.5, 3.5, 3.75, "#2f62a8", "#3f78c0") for x in (-12, -6, 0, 6)]; cubo(m, -23, -19, 9.5, 13, 0, 3.4, "#262f35", "#6f6d66"); ret(-23, -19, 9.3, 13)
    for x, y in ((-16, 10.5), (-9, 11), (-2, 10.6), (4, 11.2), (10, 10.4)): ar(m, x, y, 3.5, 180)
    for x, y in ((-19, 16), (-15, 15), (-10, 17), (8, 15), (11, 17.5), (13, 15), (-20, 20), (1, 15)): ar(m, x, y, 7.62, 180); circ(x, y, .1)
    for x in (-26.8, -24.8, 16.4, 18.4): [cubo(m, x - .6, x + .6, y - .6, y + .6, 10.6, 10.78, "#cfd3d2", "#dfe5e6") for y in (16, 18.4)]
    tunel(m, -20.4, 8.0, 2.7, 8.5, 2.7, 90); tunel(m, 13.5, 13.4, 4.6, 7.2, 2.2, 212, "#8f9a9c", False); cubo(m, 9, 16.4, 9.5, 13, 0, 4.55, "#8f918c", "#77746c"); ret(14, 16.4, 8, 13)
    # Jardins: canteiros ao pé dos murais, cerca-viva, pândano e floreiras.
    for x0, x1, y0, y1 in ((-30.6, -28.6, 13.5, 26.6), (-28.6, -13.6, 23.6, 26.6), (5.4, 21.8, 23.6, 26.8), (20.2, 22.6, 13.5, 26.8)): cubo(m, x0, x1, y0, y1, 0, .13, "#8f6a56", "#5f8a3c")
    for i in range(12): y = 14.3 + i * .8; cubo(v, 20.6, 21.7, y, y + .82, .1, 1.05 + .08 * (i % 3), "#4c8a34", "#6bab44")
    for x, y, h in [(g.uniform(-28, -14), g.uniform(24.3, 26), g.uniform(.7, 1.5)) for _ in range(26)] + [(g.uniform(6, 20), g.uniform(24.4, 26.2), g.uniform(.6, 1.4)) for _ in range(24)] + [(-29.6, g.uniform(14, 26), g.uniform(.6, 1.1)) for _ in range(12)]: folhagem_baixa(v, x, y, g, h, 16)
    for x, y in ((11, 25.2), (-17.5, 25.3)):  # pândano: tronco aberto em galhos com tufos na ponta
        tronco(v, (x, y, 0), (x, y, 1.3), .16, .12, "#a58b70", 7); circ(x, y, .4)
        for k in range(7): a, r, h = k * .9 + x, g.uniform(.7, 1.7), g.uniform(2.3, 4.2); e = (x + r * math.cos(a), y + r * math.sin(a) * .6, h); tronco(v, (x, y, 1.2), e, .09, .06, "#b0977c", 5); o = Malha(); folhagem_baixa(o, 0, 0, g, 1.25, 26, ("#5f8a4a", "#7aa35a", "#48703a")); junta(v, o, e[0], e[1], e[2] - .1)
    for x, y, c in ((10.8, -15.2, "#43b0c8"), (2.6, -16.6, "#43b0c8"), (12.6, -14.2, "#43b0c8"), (23.6, 25.4, "#e2e0d8"), (22.4, 28.2, "#e2e0d8")): m.loft([(0, .5, .5), (.12, .5, .5, c), (.6, .72, .72, c)], c, x, y); folhagem_baixa(v, x, y, g, 1.3, 22, ("#5f8a4a", "#7fa04a", "#b04a3a")); circ(x, y, .7)
    for x, y, a in ((6.4, -19.5, 0), (5.3, -21, 30), (14.5, -22.6, 200), (15.3, -22.9, 170), (-1.5, 30.8, 180), (24.5, 27, 90), (-31, 20, 60), (10.6, -26, 20)): em_pe(g, x, y, a); circ(x, y, .3)
    for nome, k, perto in (("aquario_predios", m, False), ("aquario_telhas", t, False), ("aquario_jardim", v, True)): k.salvar(nome); malha(nome, **({"somente_perto": True} if perto else {}))
    W_ = lambda x, y: mundo(centro, giro, x, y)
    plantar([W_(*p) for p in ((-31.4, -34), (30.5, -34), (30.5, -11), (34, -11), (34, 9), (31, 34), (-30.5, 34))], [(h, *W_(x, y), e) for h, x, y, e in ((10.9, -29.6, -20, "catappa"), (10.8, -21.2, -26.7, "catappa"), (9.4, -11, -29, "catappa"), (11, 25.6, -23.6, "fixa:figueira"), (5.5, -3.7, -28.4, "leque"), (7.1, -26, -17.5, "leque"), (11.2, 18, -30, "imperial"), (8.6, -13.5, 30.6, "imperial"), (7.8, 9, 31.4, "imperial"), (8.2, 14.6, 30.4, "imperial"), (4.7, 24.6, 16, "leque"), (4.4, -21, 29.4, "leque"))])
    salvar("aquario-municipal", id_cartografia="226", titulo="Aquário Municipal", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=42, distancia_lod=130, excluir_pontos=[centro], sem_arvores=[],
           pisos=[{"borda": b, "z": .05} for b in ([[3, -30], [28, -24], [35, -13], [3, -13]], [[-31.5, -13.5], [-24, -15.5], [35, -14], [36, 6], [31, 27.5], [-28, 27.5], [-31.8, 14]])],
           spawn={"pos_local": [11.0, -27.0], "park_local": [0.0, 34.0], "foto_frente_local": [10, -30], "foto_frente_altura": 3, "foto_iso_local": [-46, 44], "foto_iso_altura": 26})


if __name__ == "__main__":
    aquario()
