#!/usr/bin/env python3
"""Quarto lote: lugares e monumentos perto do Gonzaga e da praia. Mesmo uso de lugares_lote2.py.

python3 lugares_lote4.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from compilar_marcos import DADOS, _ruido, np
from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, junta, mundo, plantar, prisma_poli
from lugares_lote3 import grava, texto
from esculpir import bola, caixa, corrente, espelha, esculpir, osso
from malha_util import Malha, rgb


# ---------------------------------------------------------------- Monumento aos Andradas
GR, BZ = "#ffffff", "#5a604f"


def tex_andradas():
    g = random.Random(22); im = Image.new("RGB", (512, 512), (186, 174, 154)); d = ImageDraw.Draw(im)  # granito em blocos, com escorridos
    for j in range(4):
        for i in range(-1, 3):
            x = i * 256 + (j % 2) * 128; k = g.uniform(.92, 1.06); d.rectangle((x, j * 128, x + 255, j * 128 + 127), fill=tuple(int(c * k) for c in (190, 178, 158))); d.rectangle((x, j * 128, x + 3, j * 128 + 127), fill=(134, 122, 106))
        d.rectangle((0, j * 128, 512, j * 128 + 4), fill=(130, 118, 102))
        for _ in range(9):
            x = g.randint(0, 505); c = g.randint(20, 90); [d.line((x + w, j * 128 + 5, x + w, j * 128 + 5 + c - w * 4), fill=(150 + w * 5, 138 + w * 5, 120 + w * 5)) for w in range(5)]
    grava(im, "andradas-granito", 7)

    def vulto(d, x, y, h, c, braco=0):
        w = h * .16; d.polygon([(x - w, y - h * .78), (x + w, y - h * .78), (x + w * 1.1, y - h * .35), (x + w * .8, y), (x - w * .8, y), (x - w * 1.1, y - h * .35)], fill=c); d.ellipse((x - h * .075, y - h, x + h * .075, y - h * .81), fill=c)
        d.line((x + w * .8, y - h * .72, x + w * (1.6 + braco), y - h * (.5 + .3 * braco)), fill=c, width=max(3, int(h * .07))); d.line((x - w * .8, y - h * .72, x - w * 1.5, y - h * .45), fill=c, width=max(3, int(h * .07)))
    for nome, cena in (("calabouco", 0), ("povo", 1), ("tribuna", 2)):  # baixos-relevos em desenho próprio
        im = Image.new("RGB", (512, 640), (66, 58, 44)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 511, 639), outline=(40, 36, 30), width=12); d.rectangle((14, 560, 498, 626), fill=(82, 72, 54))
        S = (44, 42, 34); L = (112, 100, 74)
        def duplo(x, y, h, b=0):
            vulto(d, x + 6, y + 6, h, S, b); vulto(d, x, y, h, L, b)
        if cena == 0:
            d.rectangle((330, 60, 460, 200), fill=S); [d.line((330 + i * 26, 60, 330 + i * 26, 200), fill=L, width=6) for i in range(6)]; [d.line((330, 60 + i * 46, 460, 60 + i * 46), fill=L, width=6) for i in range(4)]; duplo(230, 590, 400, 1); d.rectangle((330, 470, 440, 580), fill=L)
        elif cena == 1:
            [duplo(x, y, h, b) for x, y, h, b in ((90, 540, 340, 0), (420, 540, 350, 0), (170, 565, 380, 0), (340, 565, 370, 1), (256, 595, 440, 1))]
        else:
            d.rectangle((40, 440, 200, 590), fill=S); duplo(120, 450, 300, 1); [duplo(x, 600, h, 0) for x, h in ((270, 300), (350, 330), (430, 290))]
        _ruido(im, 7, np.random.default_rng(cena)).save(DADOS / f"marco-andradas-{nome}.png")
    im = Image.new("RGB", (768, 256), (188, 176, 156)); d = ImageDraw.Draw(im); d.rectangle((6, 6, 761, 249), outline=(138, 126, 108), width=8); texto(d, (388, 136), "1822", 170, (232, 222, 204), 420); texto(d, (384, 132), "1822", 170, (112, 100, 84), 420)
    for x in (90, 678):
        [d.ellipse((x + 52 * math.cos(a) - 13, 128 + 62 * math.sin(a) - 13, x + 52 * math.cos(a) + 13, 128 + 62 * math.sin(a) + 13), fill=(128, 116, 98), outline=(214, 202, 182)) for a in (i * math.tau / 14 for i in range(14))]
    im.save(DADOS / "marco-andradas-1822.png")
    im = Image.new("RGB", (512, 640), (78, 78, 60)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 501, 629), outline=(120, 112, 84), width=6); texto(d, (256, 90), "SANTOS", 96, (176, 160, 116), 440); texto(d, (256, 190), "AOS ANDRADAS", 52, (164, 150, 108), 440); d.ellipse((186, 330, 326, 470), outline=(150, 136, 98), width=14)
    for s in (-1, 1):
        [d.ellipse((256 + s * (100 + i * 8) - 26, 560 - i * 44, 256 + s * (100 + i * 8) + 26, 586 - i * 44), fill=(110, 104, 74), outline=(54, 52, 40)) for i in range(6)]
    im.save(DADOS / "marco-andradas-santos.png")


def figura(m, x, y, z, a, esc=1., tipo="farda", g=None, cor=BZ, braco=0):
    """Figura de bronze em pé, olhando para +Y. tipo: farda, toga ou povo. Altura 1,8 m vezes esc."""
    p = Malha(); c2 = tuple(rgb(cor) * 1.22); c3 = tuple(rgb(cor) * .78); g = g or random.Random(1)
    if tipo == "toga":
        p.torno([(0, .30), (.3, .27), (.85, .21), (1.05, .20), (1.32, .25), (1.44, .16), (1.5, .07)], cor, 0, 0, 20, gomos=9, fundo=.22, ry=.78)
    else:
        for s in (-1, 1):
            tronco(p, (s * .10, .02 * s, .92), (s * .13, .05 * s + .02, .48), .10, .075, c2, 8); tronco(p, (s * .13, .05 * s + .02, .48), (s * .14, .03 * s, .06), .075, .06, cor, 8); cubo(p, s * .14 - .06, s * .14 + .06, -.10, .19, 0, .08, c3)
        p.torno([(.84, .19), (1.0, .175), (1.12, .17), (1.32, .23), (1.42, .19), (1.49, .07)], cor, 0, 0, 14, ry=.7); p.torno([(.42, .22), (.7, .21), (1.0, .185)], c3, 0, -.07, 12, ry=.62)
        cubo(p, -.035, .035, .10, .17, 1.05, 1.42, c2); [cubo(p, s * .10 - .012, s * .10 + .012, .13, .165, 1.0, 1.38, c2) for s in (-1, 1)]
        if tipo == "farda":
            [p.torno([(1.37, .09), (1.41, .10), (1.45, .03)], c2, s * .22, 0, 8) for s in (-1, 1)]
    tronco(p, (0, 0, 1.44), (0, .015, 1.58), .06, .055, c2, 8); p.torno([(1.52, .04), (1.56, .08), (1.65, .10), (1.74, .092), (1.80, .05), (1.82, .01)], c2, 0, .02, 10); p.torno([(1.60, .104), (1.70, .11), (1.78, .08), (1.835, .01)], c3, 0, -.012, 10)
    for s in (-1, 1):
        ergue = braco if s > 0 else 0; cot = (s * (.31 + .05 * ergue), .02 + .10 * ergue, 1.12 + .16 * ergue); mao = (s * .18, .27, 1.12) if ergue == 1 else (s * .52, .22, 1.66) if ergue == 2 else (s * .28, .13, .86); tronco(p, (s * .22, 0, 1.38), cot, .075, .06, cor, 7); tronco(p, cot, mao, .06, .045, cor, 7); p.torno([(mao[2] - .05, .02), (mao[2], .05), (mao[2] + .06, .02)], c2, mao[0], mao[1], 6)
    p.v = [(u * esc, v * esc, w * esc) for u, v, w in p.v]; junta(m, p, x, y, z, a)


def andradas():
    """Granito em patamares e bronze: os três irmãos no alto, a figura alada na frente e os grupos nos cantos."""
    from shapely.geometry import box as caixa
    tex_andradas(); g = random.Random(1822); r = lambda a, k: list(caixa(-a + k, -a + k, a - k, a - k).buffer(k, quad_segs=5).exterior.coords)[:-1]
    p, m, b = Malha(), Malha(), Malha(); C = "#b9ad97"; S = "#a39781"
    for i in range(5):  # escadaria da praça
        a = 5.2 - i * .34; prisma_poli(p, r(a, .6), .11 + i * .17, .28 + i * .17, GR, None); prisma_poli(m, r(a - .01, .6), .27 + i * .17, .285 + i * .17, C, "#c4b9a4")
    prisma_poli(p, r(2.75, .5), .96, 1.75, GR); prisma_poli(m, r(2.8, .5), 1.75, 1.87, S, C); prisma_poli(p, r(2.35, 1.1), 1.87, 4.1, GR); prisma_poli(m, r(2.46, 1.15), 4.1, 4.34, C, "#c4b9a4", S); prisma_poli(m, r(2.28, 1.1), 4.34, 4.5, S, C)
    prisma_poli(p, r(1.95, .9), 4.5, 6.7, GR); prisma_poli(m, r(2.1, 1.0), 6.7, 6.88, S, None, S); prisma_poli(m, r(2.2, 1.05), 6.88, 7.12, C, "#c4b9a4", S); prisma_poli(m, r(1.75, .8), 7.12, 7.4, C, "#c4b9a4")
    p.loft([(7.4, 1.32, 1.32), (11.0, .92, .92)], GR, 0, 0, .12); cubo(m, -.98, .98, -.98, .98, 11.0, 11.12, S); cubo(m, -1.08, 1.08, -1.08, 1.08, 11.12, 11.36, C, "#c4b9a4"); cubo(m, -.82, .82, -.72, .72, 11.36, 11.5, BZ)
    for q in range(4):  # quatro faces iguais: contrafortes, floreira e máscara nos cantos
        t = Malha()
        for s in (-1, 1):
            cubo(t, s * 1.75 - .38, s * 1.75 + .38, 2.3, 3.5, .96, 2.35, C, "#c4b9a4"); cubo(t, s * 1.75 - .38, s * 1.75 + .38, 2.2, 2.75, 2.35, 3.1, C, "#c4b9a4"); x0, x1 = s * 1.75 - .38, s * 1.75 + .38; t.quad((x0, 3.5, 2.35), (x1, 3.5, 2.35), (x1, 2.75, 3.1), (x0, 2.75, 3.1), "#c4b9a4"); t.tri([(x1, 3.5, 2.35), (x1, 2.75, 2.35), (x1, 2.75, 3.1)], S); t.tri([(x0, 2.75, 2.35), (x0, 3.5, 2.35), (x0, 2.75, 3.1)], S)
        cubo(t, -1.37, 1.37, 2.2, 3.1, .96, 1.5, C, "#c4b9a4"); cubo(t, -1.37, 1.37, 2.2, 2.8, 1.5, 1.95, C, "#c4b9a4"); junta(m, t, 0, 0, 0, q * 90)
        t = Malha(); cubo(t, -.8, .8, 3.3, 4.35, .96, 2.6, C, "#c4b9a4"); cubo(t, -.92, .92, 3.2, 4.45, 2.6, 2.8, S, "#c4b9a4"); w = Malha(); w.torno([(-.02, .56), (.08, .54), (.12, .44), (.24, .34), (.30, .02)], "#ab9f89", 0, 0, 14, ry=1.15); w.v = [(u, z, v) for u, v, z in w.v]; w.f = w.f[::-1]
        junta(t, w, 0, 4.36, 1.78); [cubo(t, s * .18 - .07, s * .18 + .07, 4.55, 4.62, 1.84, 1.92, "#6f6654") for s in (-1, 1)]; cubo(t, -.06, .06, 4.56, 4.72, 1.66, 1.88, "#c4b9a4"); cubo(t, -.13, .13, 4.54, 4.62, 1.46, 1.54, "#5b5344"); [tronco(t, (s * .30, 4.58, 1.98), (s * .10, 4.64, 1.95), .035, .03, "#c4b9a4", 5) for s in (-1, 1)]; [tronco(t, (s * .5 * math.sin(i * .5), 4.44, 1.80 + .56 * math.cos(i * .5)), (s * .6 * math.sin(i * .5 + .25), 4.46, 1.80 + .66 * math.cos(i * .5 + .25)), .10, .05, "#a39781", 5) for s in (-1, 1) for i in range(6)]; junta(m, t, 0, 0, 0, q * 90 + 45)
        a = math.radians(q * 90 + 45); u, v = 2.0 * math.cos(a) * 1.02, 2.0 * math.sin(a) * 1.02
        for k, (d0, esc) in enumerate(((-.62, 1.02), (0, 1.12), (.62, .98), (-.3, .8), (.34, .78))):  # grupos de bronze
            e = .02 if k < 3 else .28; figura(b, u + d0 * -math.sin(a) + e * math.cos(a), v + d0 * math.cos(a) + e * math.sin(a), 4.5, q * 90 - 45 + d0 * -25, esc, ("povo", "toga", "farda", "povo", "toga")[(k + q) % 5], g, tuple(rgb(BZ) * g.uniform(.88, 1.12)), (k + q) % 3)
    J = 1.96; painel((-.82, J), (.82, J), 4.56, 6.64, "andradas_santos", off=.05); painel((.82, -J), (-.82, -J), 4.56, 6.64, "andradas_povo", off=.05); painel((J, .82), (J, -.82), 4.56, 6.64, "andradas_calabouco", off=.05); painel((-J, -.82), (-J, .82), 4.56, 6.64, "andradas_tribuna", off=.05)
    painel((-1.15, 2.36), (1.15, 2.36), 2.55, 3.35, "andradas_1822", off=.05); cubo(b, -.42, .42, 2.34, 2.40, 3.5, 3.95, "#33362e")
    for i in range(12):  # guirlanda de pedra sob a data
        t = i / 11; x = -1.0 + 2 * t; z = 2.42 - .32 * math.sin(math.pi * t); m.torno([(z - .09, .02), (z, .10), (z + .09, .02)], "#cbbfa9", x, 2.40, 7)
    # Os três irmãos no alto: farda, toga e uniforme.
    figura(b, .0, .30, 11.5, -6, 1.46, "farda", g, BZ, 0); figura(b, -.52, -.16, 11.5, 34, 1.40, "farda", g, "#626855", 1); figura(b, .52, -.18, 11.5, -38, 1.40, "toga", g, "#525847", 1); cubo(b, -.26, .26, -.44, -.18, 11.5, 12.4, "#383d33")
    # Figura alada na frente, com as asas abertas e o ramo erguido.
    A = Malha(); c2 = "#6d735f"; A.torno([(0, .40), (.25, .46), (.7, .36), (1.15, .25), (1.42, .20), (1.68, .25), (1.86, .20), (1.96, .07)], BZ, 0, 0, 26, gomos=11, fundo=.24, ry=.82); A.torno([(1.2, .27), (1.32, .25)], c2, 0, 0, 14, ry=.8); tronco(A, (0, .02, 1.9), (0, .05, 2.08), .06, .055, c2, 8); A.torno([(2.02, .04), (2.08, .09), (2.18, .115), (2.28, .10), (2.35, .03)], c2, 0, .06, 10); A.torno([(2.12, .118), (2.24, .128), (2.34, .09), (2.40, .02)], "#454a3d", 0, .03, 10)
    tronco(A, (-.24, .02, 1.78), (-.52, .16, 2.12), .08, .06, BZ, 7); tronco(A, (-.52, .16, 2.12), (-.60, .20, 2.62), .06, .045, BZ, 7); tronco(A, (.24, .02, 1.78), (.46, .20, 1.52), .08, .06, BZ, 7); tronco(A, (.46, .20, 1.52), (.62, .34, 1.86), .06, .045, BZ, 7); tronco(A, (.62, .36, .9), (.62, .34, 3.1), .03, .03, "#5a5f4e", 6)
    [tronco(A, (-.60, .20, 2.60 + i * .06), (-.60 + .16 * math.cos(i * 2.4), .20 + .16 * math.sin(i * 2.4), 2.78 + i * .07), .03, .008, "#5f6650", 4) for i in range(8)]
    for s in (-1, 1):
        for camada, (n, l0, l1, dy, cor) in enumerate(((11, 1.25, 1.85, -.20, "#4c5244"), (9, .8, 1.2, -.13, "#5c6252"), (7, .45, .7, -.07, "#6c7260"))):
            for i in range(n):
                t = i / (n - 1); an = math.radians(-12 + 88 * t); L = l0 + (l1 - l0) * math.sin(math.pi * (.25 + .6 * t)); x0, z0 = s * (.14 + .42 * t), 1.62 + .42 * t; x1, z1 = x0 + s * L * math.cos(an), z0 + L * math.sin(an); nx, nz = -math.sin(an) * .22, math.cos(an) * .22; y0, y1 = dy - .02, dy - .30 * t - .10
                q = [(x0 - s * nx * .7, y0, z0 - nz * .7), (x1 - s * nx * .5, y1, z1 - nz * .5), (x1 + s * nx * .5, y1, z1 + nz * .5), (x0 + s * nx * .7, y0, z0 + nz * .7)]; A.quad(*(q if s < 0 else q[::-1]), cor); A.quad(*(q[::-1] if s < 0 else q), cor)
    A.v = [(u * 1.28, v * 1.28, w * 1.28) for u, v, w in A.v]; junta(b, A, 0, 1.62, 7.12)
    p.salvar("andradas_granito"); malha("andradas_granito", tex="andradas_granito", escala_uv=2.6); m.salvar("andradas_cantaria"); malha("andradas_cantaria"); b.salvar("andradas_bronze"); malha("andradas_bronze")
    ret(-3.9, 3.9, -3.9, 3.9)
    import lugares_lote1 as base
    from lugares_lote14 import praca_independencia
    antes = list(base.pecas); H, pisos = praca_independencia()  # o monumento sobe para o patamar da praça
    for q in antes: q.update({k: q[k] + H for k in ("z", "z0", "z1") if k in q})
    salvar("monumento-aos-andradas", titulo="Monumento aos Andradas (Praça da Independência)", centro=[759.3, 4043.8], giro_graus=180, raio_visivel=520, raio_colisao=36, distancia_lod=130, excluir_pontos=[], sem_arvores=[], pisos=pisos,
           spawn={"pos_local": [0, 21], "park_local": [3, 30], "foto_frente_local": [0, 19], "foto_frente_altura": 3, "foto_iso_local": [15, 15], "foto_iso_altura": 9})


# ---------------------------------------------------------------- Leão e onça do Gonzaga
def tex_pedrinhas():
    """Calçada de cacos de pedra avermelhada, desenho próprio."""
    g = random.Random(7); n = 512; im = Image.new("RGB", (n, n), (150, 140, 128)); d = ImageDraw.Draw(im); q = 22; c = n / q
    for j in range(q):
        for i in range(q):
            k = g.uniform(.82, 1.12); t = g.choice(((132, 100, 92), (120, 94, 90), (146, 112, 100), (112, 96, 96), (138, 118, 108))); x, y = (i + .5) * c, (j + .5) * c
            d.polygon([(x + c * .44 * math.cos(a + g.uniform(-.2, .2)) * g.uniform(.95, 1.25), y + c * .44 * math.sin(a) * g.uniform(.95, 1.25)) for a in (.8, 2.3, 3.9, 5.5)], fill=tuple(int(v * k) for v in t))
    grava(im, "orla-pedrinhas", 6)


def piso_borda(p, m, pts, z=.07, meio="#a3543c"):
    """Área calçada com meio-fio baixo de tijolo em volta."""
    from shapely.geometry import Polygon
    pol = Polygon(pts); prisma_poli(p, list(pol.exterior.coords)[:-1], .0, z, "#ffffff", "#ffffff"); fora = list(pol.exterior.coords)
    for a, b in zip(fora, fora[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); t = Malha(); cubo(t, -.06, L + .06, -.06, .06, 0, z + .07, meio); junta(m, t, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))


def leoes():
    """O leão rugindo na calçada de pedrinhas e, a leste, a onça sentada, os dois de concreto pintado de branco."""
    tex_pedrinhas(); W = "#eeece4"; p, m = Malha(), Malha()
    # Leão andando, frente para +Y; direita dele em -X.
    corpo = [bola((0, .40, .74), (.235, .30, .27), k=.1), bola((0, -.02, .74), (.20, .42, .20), k=.12), bola((0, -.54, .75), (.205, .27, .22), k=.12), osso((0, .45, .86), (0, .78, 1.0), .23, .19, k=.1)]
    juba = [bola((0, .60, .90), (.255, .27, .37), k=.07, giro=(-18, 0, 0)), bola((0, .70, 1.10), (.17, .21, .19), k=.07), bola((0, .78, .72), (.15, .12, .22), k=.07), osso((0, .52, 1.16), (0, .80, 1.23), .07, .05, k=.08)]
    cara = [bola((0, .90, 1.04), (.145, .19, .15), k=.05), osso((0, .98, 1.02), (0, 1.12, .985), .092, .078, k=.05), osso((0, .96, 1.10), (0, 1.15, 1.035), .045, .036, k=.03), osso((0, .88, .83), (0, 1.09, .80), .075, .058, k=.04), bola((0, 1.175, 1.03), (.042, .028, .026), "#cfc9ba", k=.015)] + [bola((s * .052, 1.10, .965), (.05, .07, .05), k=.03) for s in (-1, 1)] + [osso((s * .05, 1.02, 1.12), (s * .125, .97, 1.11), .026, .022, k=.03) for s in (-1, 1)] + [bola((s * .085, 1.015, 1.075), (.026, .018, .017), "#b9a26a", k=.008) for s in (-1, 1)] + [bola((s * .165, .78, 1.16), (.05, .03, .055), k=.03) for s in (-1, 1)]
    pernas = corrente([(-.15, .42, .66, .15), (-.165, .52, .42, .092), (-.16, .74, .15, .066), (-.16, .84, .06, .066), (-.16, .94, .045, .058)], k=.06) + corrente([(.15, .38, .64, .15), (.165, .26, .38, .088), (.16, .17, .14, .062), (.16, .20, .06, .062), (.16, .30, .045, .058)], k=.06)
    pernas += corrente([(-.12, -.50, .68, .17), (-.155, -.36, .42, .108), (-.155, -.47, .22, .062), (-.155, -.37, .06, .056), (-.155, -.24, .045, .056)], k=.07) + corrente([(.12, -.58, .68, .17), (.155, -.60, .42, .102), (.155, -.86, .24, .06), (.155, -.88, .07, .054), (.155, -.76, .045, .056)], k=.07)
    dedos = [bola((x + o, y, .035), (.022, .045, .032), k=.012) for x, y in ((-.16, .985), (.16, .345), (-.155, -.195), (.155, -.715)) for o in (-.04, 0, .04)]
    rabo = corrente([(0, -.74, .86, .05), (.0, -.92, .88, .036), (.0, -1.06, .78, .032), (.0, -1.12, .60, .03), (.0, -1.05, .44, .032), (.01, -.98, .36, .05), (.01, -.93, .30, .02)], k=.03)

    def mechas(P):  # sulcos da juba, descendo para trás e para baixo; costelas leves
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = np.exp(-(((y - .63) / .24) ** 2 + ((z - .92) / .36) ** 2) ** 2) * (1 - np.exp(-((y - 1.02) / .10) ** 2))
        frente = 1 / (1 + np.exp((y - .84) * 50)); a = np.sin(34 * (y + .42 * (z - .9)) + 2.2 * np.sin(9 * z) + 3 * np.abs(x)); c = np.exp(-((y - .06) / .20) ** 2) * np.exp(-((z - .74) / .16) ** 2) * np.sin(44 * (y + .3 * z)); return .020 * a * k * frente + .006 * c
    boca = [bola((0, 1.075, .895), (.066, .15, .048), k=.01, giro=(4, 0, 0))]
    def escurece(v, n, b):  # tinta gasta no dorso e boca sombreada
        t = np.clip((v[:, 2] - .86) * 4, 0, 1) * np.clip((.42 - v[:, 1]) * 4, 0, 1) * np.clip(n[:, 2], 0, 1); r = np.sin(v[:, 0] * 31 + v[:, 1] * 23) * np.sin(v[:, 1] * 41) * .5 + .5; b = b * (1 - .22 * t * r)[:, None]
        b = b * np.clip(1 + mechas(v) * 9, .72, 1.04)[:, None]; g = np.exp(-(((v[:, 1] - 1.0) / .12) ** 2 + ((v[:, 2] - .895) / .035) ** 2 + (v[:, 0] / .07) ** 2)); return b * (1 - .45 * g)[:, None]
    esculpir(m, corpo + juba + cara + pernas + dedos + rabo, .031, W, boca, mechas, .0, (0, 0, .07, -90), 1.12, .55, escurece)
    piso_borda(p, m, [(-3.4, -2.3), (3.4, -2.3), (3.4, 2.3), (-3.4, 2.3)])
    # Onça sentada sobre base dupla, cabeça baixa virada para a direita dela.
    X, Y = -12.5, -1.4; o = Malha()
    tr = [bola((0, -.34, .34), (.25, .28, .30), k=.1), osso((0, -.30, .42), (0, .14, .84), .25, .20, k=.12), bola((0, .16, .80), (.21, .19, .22), k=.1), osso((0, .18, .88), (-.05, .44, .84), .16, .13, k=.08)]
    cb = [bola((-.08, .52, .80), (.145, .15, .13), k=.05), osso((-.10, .60, .76), (-.13, .70, .72), .08, .065, k=.04), bola((-.143, .755, .745), (.034, .022, .022), "#cfc9ba", k=.012), bola((-.115, .66, .685), (.062, .07, .032), k=.02)] + [bola((-.08 + s * .125, .47, .90), (.042, .025, .045), k=.02) for s in (-1, 1)] + [bola((-.105 + s * .066, .645, .825), (.022, .014, .014), "#a59468", k=.008) for s in (-1, 1)]
    pt = sum([corrente([(s * .13, .16, .70, .12), (s * .135, .22, .40, .085), (s * .135, .25, .10, .066), (s * .135, .34, .045, .062)], k=.05) + corrente([(s * .17, -.38, .30, .19), (s * .23, -.08, .26, .12), (s * .22, -.24, .06, .06), (s * .22, .02, .045, .058)], k=.05) for s in (-1, 1)], [])
    rb = corrente([(0, -.58, .12, .05), (.18, -.62, .06, .042), (.36, -.44, .05, .038), (.40, -.18, .05, .034)], k=.03)
    esculpir(o, tr + cb + pt + rb, .036, W, relevo=lambda P: .006 * np.sin(30 * P[..., 2] + 12 * P[..., 1]) * np.exp(-((P[..., 1] + .36) / .2) ** 2), chao=0., onde=(0, .02, .24, 0), esc=1.06, oclusao=.55)
    cubo(o, -.50, .50, -.80, .62, 0, .13, "#dedbd0", "#ebe8de"); prisma_poli(o, [(.44 * math.cos(a), -.09 + .64 * math.sin(a)) for a in (i * math.tau / 26 for i in range(26))], .13, .25, "#e6e3d9")
    junta(m, o, X, Y, .07, 90); piso_borda(p, m, [(X + 2.6 * math.cos(a), Y + 2.2 * math.sin(a)) for a in (i * math.tau / 6 + .3 for i in range(6))])
    p.salvar("leoes_piso"); malha("leoes_piso", tex="orla_pedrinhas", escala_uv=-2.4); m.salvar("leoes_do_gonzaga"); malha("leoes_do_gonzaga")
    ret(-1.3, 1.3, -.35, .35); ret(X - .8, X + .7, Y - .5, Y + .5)
    salvar("leoes-do-gonzaga", titulo="Leão e onça do Gonzaga (jardim da orla)", centro=[507.5, 4254.5], giro_graus=194, raio_visivel=300, raio_colisao=15, distancia_lod=70, excluir_pontos=[], sem_arvores=[[0, 0, 4.5], [X, Y, 4]],
           spawn={"pos_local": [0, 4.5], "park_local": [3, 24], "foto_frente_local": [1, 4], "foto_frente_altura": 1.3, "foto_iso_local": [6, 6], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Peças comuns dos monumentos da orla
def gira(pecas, centro, giro):
    """Gira um grupo de peças em volta de um ponto: graus em X, Y e Z."""
    x, y, z = (math.radians(q) for q in giro); c = np.array(centro, float)
    X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]); Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]); Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]); M = Z @ Y @ X
    return [((lambda P, f=f: f((P - c) @ M + c)), cor, k) for f, cor, k in pecas]


def move(pecas, d, esc=1.):
    d = np.array(d, float); return [((lambda P, f=f: f((P - d) / esc) * esc), cor, k * esc) for f, cor, k in pecas]


def cabeca(c, giro=(0, 0, 0), bigode=False, cabelo="#3b3a30", coque=False, chapeu=None):
    """Cabeça de adulto com 1,8 m, centro em c."""
    x, y, z = c; e = lambda s, u, v, w: (x + s * u, y + v, z + w)
    p = [bola((x, y - .005, z + .03), (.084, .100, .096), k=.03), bola((x, y + .022, z - .045), (.069, .070, .066), k=.03), osso((x, y + .096, z + .034), (x, y + .121, z - .014), .010, .018, k=.010), bola((x, y + .084, z - .096), (.032, .022, .022), k=.02), osso((x - .024, y + .093, z - .050), (x + .024, y + .093, z - .050), .008, .008, k=.008), osso((x - .02, y + .092, z - .068), (x + .02, y + .092, z - .068), .009, .009, k=.008)]
    for s in (-1, 1):
        p += [osso(e(s, .016, .099, .050), e(s, .062, .080, .048), .012, .009, k=.008), bola(e(s, .036, .086, .022), (.016, .010, .009), k=.004), bola(e(s, .090, -.002, .0), (.014, .026, .036), k=.01), bola(e(s, .050, .070, -.022), (.024, .02, .02), k=.02)]
    p += [bola((x, y - .022, z + .062), (.092, .100, .080), cabelo, k=.012), bola((x, y - .06, z + .0), (.066, .048, .07), cabelo, k=.012)] if cabelo else []
    p += [osso((x - .036, y + .094, z - .042), (x, y + .106, z - .034), .009, .013, cabelo, k=.008), osso((x + .036, y + .094, z - .042), (x, y + .106, z - .034), .009, .013, cabelo, k=.008)] if bigode else []
    p += [bola((x, y - .10, z + .05), (.045, .045, .045), cabelo, k=.012)] if coque else []
    p += [bola((x, y, z + .072), (.165, .175, .018), chapeu, k=.01), bola((x, y, z + .115), (.088, .10, .062), chapeu, k=.012)] if chapeu else []
    return move(gira([(f, q, k) for f, q, k in move(p, (-x, -y, -z + .17))], (0, 0, .07), giro), (x, y, z - .17), 1.13) + [osso((x, y - .02, z - .22), (x, y - .005, z - .07), .070, .064, k=.03)]


def dedos(c, dx, cor=None):
    x, y, z = c; return [osso((x + i * .02 * dx, y + .02, z), (x + i * .02 * dx, y + .035, z - .05), .012, .010, cor, k=.008) for i in (-1.5, -.5, .5, 1.5)]


def cerca_viva(nome, r0, r1, h=.45, tons=("#a9b83a", "#c3cc4e", "#8fa132", "#b5b340"), semente=1, a0=0, a1=360, n=900):
    """Anel de planta podada: miolo escuro com folhas claras por cima."""
    g = random.Random(semente); m = Malha(); rm, w = (r0 + r1) / 2, (r1 - r0) / 2; N = 72; P, C = [], []; aberta = a1 - a0 != 360
    for i in range(N + 1):
        a = math.radians(a0 + (a1 - a0) * i / N); f = .03 if aberta and i in (0, N) else .85 if aberta and i in (1, N - 1) else 1; P.append([(math.cos(a) * (rm + w * u * f), math.sin(a) * (rm + w * u * f), h * v * f * g.uniform(.90, 1.06)) for u, v in ((1, 0), (1.02, .35), (1.0, .72), (.62, .97), (0, 1), (-.62, .97), (-1.0, .72), (-1.02, .35), (-1, 0))]); C.append([rgb(g.choice(tons)) * k * g.uniform(.72, 1.05) for k in (.42, .62, .85, .95, 1, .95, .85, .62, .42)])
    m.grade(P[:-1] if a1 - a0 == 360 else P, C[:-1] if a1 - a0 == 360 else C, a1 - a0 == 360)
    for _ in range(n):
        a = math.radians(g.uniform(a0, a1)); u = g.uniform(-1, 1); z = h * (1 if abs(u) < .75 else g.uniform(.3, .95)); r = rm + w * (u if abs(u) < .75 else math.copysign(1.02, u)); c = np.array((math.cos(a) * r, math.sin(a) * r, z)); d = np.array([g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(.1, .9)]); d /= np.linalg.norm(d); e = np.cross(d, (g.uniform(-1, 1), .4, .6)); e /= max(np.linalg.norm(e), 1e-6); t = g.uniform(.04, .075)
        m.tri([c - d * t * .3, c + e * t * .5, c + d * t, c - e * t * .5], g.choice(tons), g.uniform(.85, 1.1))
    m.salvar(nome)


# ---------------------------------------------------------------- Saturnino de Brito
def saturnino():
    """O engenheiro de sobretudo, segurando desenrolada a planta dos canais. Olha para o mar, no círculo do jardim do José Menino."""
    B, E = "#4e5650", "#3c433e"; m = Malha()
    casaco = [osso((0, -.01, 1.36), (0, -.02, .78), .115, .13, k=.1), bola((-.10, -.01, 1.28), (.14, .115, .19), k=.08), bola((.10, -.01, 1.28), (.14, .115, .19), k=.08)] + [osso((s * .13, -.02, 1.36), (s * .15, -.03, .52), .095, .125, k=.09) for s in (-1, 1)] + [osso((s * .06, .0, .9), (s * .07, .0, .5), .12, .13, k=.09) for s in (-1, 1)]
    gola = sum([[osso((s * .040, .100, 1.44), (s * .088, .142, 1.24), .020, .028, "#6a746c", k=.006), osso((s * .088, .142, 1.24), (s * .012, .148, 1.04), .024, .010, "#6a746c", k=.006)] for s in (-1, 1)], []) + [osso((0, .118, 1.04), (0, .135, .55), .010, .012, E, k=.01), bola((0, .115, 1.40), (.03, .022, .03), E, k=.01)] + [bola((.012, .156, z), (.014, .010, .014), "#6b746c", k=.004) for z in (.98, .86, .74)]
    bracos = sum([corrente([(s * .215, -.01, 1.38, .078), (s * .262, .02, 1.10, .066), (s * .235, .13, .87, .054)], k=.05) + [osso((s * .232, .145, .85), (s * .215, .19, .81), .042, .036, k=.02)] + dedos((s * .205, .19, .825), 1) for s in (-1, 1)], [])
    pernas = sum([corrente([(s * .09, -.02, .55, .075), (s * .10, -.02, .08, .062), (s * .11, .08, .045, .05)], E, k=.03) for s in (-1, 1)], [])
    esculpir(m, casaco + gola + bracos + pernas + cabeca((0, .01, 1.665), (0, 0, 0), True, "#3c433e"), .029, B, relevo=lambda P: .006 * np.sin(P[..., 0] * 38 + np.sin(P[..., 2] * 5) * 2) * np.exp(-((P[..., 2] - .70) / .25) ** 2), chao=.0, onde=(0, 0, .38, 0), esc=1.62, oclusao=.45, brilho=.22)
    # A planta: rolo nas mãos e a folha caindo até o chão, com os canais gravados.
    e, z0 = 1.62, .38; tronco(m, (-.30 * e, .215 * e, .80 * e + z0), (.30 * e, .215 * e, .80 * e + z0), .042 * e, .042 * e, "#59625b", 12); [tronco(m, (s * .30 * e, .215 * e, .80 * e + z0), (s * .315 * e, .215 * e, .80 * e + z0), .034 * e, .02 * e, E, 12) for s in (-1, 1)]
    perfil = lambda t: (.25 + .035 * math.sin(t * 5.4) - .02 * t + .17 * max(0, t - .78) ** 1.3 * 4, .80 * (1 - t))
    L = lambda u, t, d=0.: ((u * (.27 + .012 * math.sin(t * 6))) * e, (perfil(t)[0] + .012 * math.cos(u * 3 + t * 4) + d) * e, perfil(t)[1] * e + z0)
    T = 22; m.grade([[L(-u / 4, j / T) for j in range(T + 1)][::-1] for u in range(-4, 5)][::-1], [[rgb("#525b54") * (1 + .10 * math.sin(j * .9 + u)) for j in range(T + 1)] for u in range(9)])
    m.grade([[L(u / 4, j / T, -.012) for j in range(T + 1)][::-1] for u in range(-4, 5)][::-1], [[rgb(E)] * (T + 1)] * 9)
    def traco(pts, w=.008, cor="#6a756a"):
        for (u0, t0), (u1, t1) in zip(pts, pts[1:]):
            N = max(1, round(math.hypot(u1 - u0, (t1 - t0) * 3) * 5)); k = math.hypot((u1 - u0) * .27, (t1 - t0) * .8) or 1; du, dt = -(t1 - t0) * .8 / k * w / .27, (u1 - u0) * .27 / k * w / .8
            for i in range(N):
                a, b = i / N, (i + 1) / N; p = lambda q, s: L(u0 + (u1 - u0) * q + s * du, t0 + (t1 - t0) * q + s * dt, .006); q = [p(a, -1), p(b, -1), p(b, 1), p(a, 1)]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.quad(*(q if n[1] > 0 else q[::-1]), cor)
    traco([(-.75, .16), (.35, .16), (.8, .30), (.8, .06)]); traco([(-.75, .30), (.15, .30), (.8, .52)]); traco([(-.75, .44), (.25, .44), (.45, .50)]); traco([(-.72, .58), (.3, .70)]); traco([(-.72, .72), (.05, .82), (.25, .74)]); traco([(.92, .36), (.78, .55), (.40, .70), (.30, .88)], .005)
    cubo(m, -.95, .95, -.62, .98, .0, .22, "#6b6f6a", "#7a7f79"); cubo(m, -.72, .72, -.45, .82, .22, .38, "#5a605a", "#666c66")
    m.salvar("saturnino_estatua"); malha("saturnino_estatua"); cerca_viva("saturnino_cerca", 2.1, 2.9, .42, semente=3); malha("saturnino_cerca")
    cerca_viva("saturnino_flores", 1.35, 2.0, .62, ("#8f2b46", "#a93a52", "#6b2238", "#5a7a35"), 5, 200, 340, 520); malha("saturnino_flores", somente_perto=True)
    circ(0, .1, 1.0)
    salvar("saturnino-de-brito", titulo="Monumento a Saturnino de Brito (orla do José Menino)", centro=[-719.7, 4121.8], giro_graus=0, raio_visivel=380, raio_colisao=6, distancia_lod=80, excluir_pontos=[], sem_arvores=[[0, 0, 5.5]],
           spawn={"pos_local": [0, 6.6], "park_local": [3, -24], "foto_frente_local": [.6, 7], "foto_frente_altura": 1.8, "foto_iso_local": [6, 6], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Martins Fontes
def tex_martins():
    im = Image.new("RGB", (512, 1290), (238, 229, 200)); d = ImageDraw.Draw(im); c = (66, 60, 48)
    texto(d, (256, 70), "A", 64, c); texto(d, (256, 150), "MARTINS FONTES", 60, c, 450); d.line((60, 188, 452, 188), fill=c, width=5); texto(d, (256, 240), "SUA TERRA", 56, c); texto(d, (256, 306), "E", 50, c); texto(d, (256, 372), "SUA GENTE", 56, c); texto(d, (256, 446), "23-6-1941", 50, c); _ruido(im, 3, np.random.default_rng(4)).save(DADOS / "marco-orla-martins.png")


def martins():
    """Busto de bronze do poeta, de gravata-borboleta e cravo vermelho na lapela, em pedestal claro."""
    tex_martins(); B = "#5b4a3e"; m = Malha()
    C1, C2 = "#6b5747", "#463a31"  # medidas do busto em metros, com 0 na base
    busto = [bola((0, -.02, .30), (.30, .185, .27), k=.08), osso((-.24, -.04, .38), (.24, -.04, .38), .115, .115, k=.12), caixa((0, -.02, .12), (.29, .17, .20), .08, k=.12), osso((0, -.03, .44), (0, .0, .60), .145, .130, k=.07)]
    roupa = [bola((0, .165, .20), (.10, .035, .22), "#5f4e41", k=.01)] + sum([[osso((s * .075, .130, .50), (s * .150, .178, .27), .030, .042, C1, k=.008), osso((s * .150, .178, .27), (s * .050, .185, .02), .040, .022, C1, k=.008), osso((s * .012, .158, .475), (s * .070, .160, .485), .012, .030, C2, k=.006), osso((s * .055, .120, .53), (s * .015, .150, .50), .020, .014, C1, k=.006)] for s in (-1, 1)], []) + [bola((0, .166, .475), (.018, .016, .020), C2, k=.004)] + [bola((0, .196, z), (.011, .008, .011), C1, k=.003) for z in (.30, .21, .12)]
    Z = .80; cara = [bola((0, -.015, Z + .04), (.150, .180, .170), k=.05), bola((0, .035, Z - .085), (.130, .135, .125), k=.06), bola((0, .145, Z - .175), (.052, .036, .036), k=.03), osso((0, .152, Z + .045), (0, .192, Z - .035), .014, .024, k=.02), bola((0, .158, Z - .092), (.052, .024, .013), k=.012), bola((0, .154, Z - .118), (.046, .024, .014), k=.012)]
    for s in (-1, 1):
        cara += [bola((s * .020, .182, Z - .042), (.018, .018, .015), k=.012), osso((s * .020, .163, Z + .072), (s * .100, .122, Z + .066), .017, .012, k=.018), bola((s * .056, .134, Z + .026), (.030, .020, .019), "#54453a", k=.006), osso((s * .030, .150, Z + .036), (s * .084, .124, Z + .032), .006, .006, k=.006), bola((s * .085, .100, Z - .045), (.045, .045, .042), k=.04), bola((s * .092, .085, Z - .115), (.045, .05, .05), k=.05), bola((s * .158, -.015, Z - .005), (.020, .042, .058), k=.01), bola((s * .162, -.010, Z + .0), (.012, .024, .036), C2, k=.004)]
    cabelo = [bola((0, -.045, Z + .095), (.162, .170, .140), C2, k=.012), bola((0, -.10, Z + .0), (.135, .10, .14), C2, k=.02)] + [osso((-.10 + i * .05, .115 - abs(i - 2) * .018, Z + .165 - abs(i - 2) * .014), (-.06 + i * .05, .05, Z + .215 - abs(i - 2) * .016), .030, .032, C2, k=.012) for i in range(5)]
    def ondas(P):  # cabelo ondulado e as dobras do paletó
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = 1 / (1 + np.exp(-(z - Z - .115 + .55 * np.minimum(y + .02, .12)) * 60)); return .0055 * k * np.sin(70 * (y + .5 * z) + 3 * np.sin(18 * x)) + .004 * np.sin(24 * z + 30 * np.abs(x)) * np.exp(-((z - .22) / .14) ** 2) * np.exp(-((np.abs(x) - .24) / .06) ** 2)
    esculpir(m, busto + roupa + cara + cabelo, .0165, B, relevo=ondas, chao=0., onde=(0, 0, 1.76, 0), oclusao=.6, brilho=.24)
    x, y, z = .150, .222, 1.76 + .33
    for i in range(16):  # cravo sempre fresco
        a, r = i * 2.4, .010 + .0035 * i; m.torno([(z + r * math.sin(a) - .02, .004), (z + r * math.sin(a), .022), (z + r * math.sin(a) + .02, .004)], ("#c81f2a", "#e13a40", "#a8141f")[i % 3], x + r * math.cos(a), y + .02 - i * .001, 5)
    tronco(m, (x, y, z - .02), (x + .02, y - .02, z - .16), .008, .006, "#4d7a3a", 5)
    H = 1.765; m.loft([(0, .335, .295), (H, .37, .32)], "#e2d8b8"); cubo(m, -.50, .50, -.46, .46, 0, .11, "#cfc5a6", "#d8ceb0"); m.salvar("martins_busto"); malha("martins_busto")
    painel((-.352, .322), (.352, .322), .10, H, "orla_martins", off=.012)
    cerca_viva("martins_cerca", 1.3, 2.6, .5, semente=9, n=1500); malha("martins_cerca"); circ(0, 0, .6)
    salvar("martins-fontes", titulo="Busto de Martins Fontes (orla do canal 2)", centro=[39, 4174], giro_graus=182, raio_visivel=300, raio_colisao=5, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 1, 4.5]],
           spawn={"pos_local": [0, 5], "park_local": [3, 24], "foto_frente_local": [.5, 4.6], "foto_frente_altura": 1.9, "foto_iso_local": [4, 4], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Vicente de Carvalho
def tex_vicente():
    im = Image.new("RGB", (512, 512)); d = ImageDraw.Draw(im)  # ondas claras e azuladas do piso
    for x in range(0, 512, 4):
        for y in range(0, 512, 4):
            f = (y + 26 * math.sin(x * math.tau / 256)) / 64; k = 1 + .07 * math.sin(x * 1.7 + y * 2.9); d.rectangle((x, y, x + 3, y + 3), fill=tuple(int(c * k) for c in ((214, 216, 214) if int(math.floor(f)) % 2 else (124, 138, 158))))
    [d.line((0, i, 512, i), fill=(150, 156, 164), width=1) for i in range(0, 512, 16)]; [d.line((i, 0, i, 512), fill=(150, 156, 164), width=1) for i in range(0, 512, 16)]; im.save(DADOS / "marco-orla-ondas.png")
    im = Image.new("RGB", (512, 320), (52, 46, 36)); d = ImageDraw.Draw(im); o = (188, 158, 92); d.rectangle((8, 8, 503, 311), outline=o, width=5)
    for y, t, k in ((56, "VICENTE DE CARVALHO", 44), (110, "O POETA DO MAR", 36), (158, "SANTOS", 34), (212, "1866 - 1924", 40), (266, "PREFEITURA DE SANTOS", 26)):
        texto(d, (256, y), t, k, o, 450)
    im.save(DADOS / "marco-orla-vicente.png")


def vicente():
    """O Poeta do Mar encostado no granito, livro na mão, de costas para o mar; ondas, conchas e uma ninfa de cada lado."""
    tex_vicente(); S, B = "#b3a797", "#57564c"; m, p = Malha(), Malha()
    rocha = [bola((0, -.15, .12), (1.72, 1.85, .90), k=.3), caixa((0, -1.02, 1.55), (.66, .44, 1.42), .10, k=.12), osso((0, -.70, .5), (0, -.62, 1.35), 1.05, .70, k=.3), osso((0, -.35, .7), (0, .30, 1.10), .80, .34, k=.3), bola((0, 1.35, .08), (1.35, 1.0, .40), k=.3)]
    rolos = [bola((s * .62, 1.12, .82), (.36, .30, .25), k=.05) for s in (-1, 1)] + [osso((s * 1.35, .55, .62), (s * .75, 1.45, .50), .16, .20, k=.18) for s in (-1, 1)]
    rocha += [osso((s * .35, -.80, 1.0), (s * .30, -.95, 2.0), .56, .36, k=.25) for s in (-1, 1)]
    N1 = "#c3b8a8"; ninfa = [bola((.99, -1.10, 2.24), (.105, .120, .135), k=.04), osso((1.0, -1.06, 2.14), (1.0, -1.0, 2.0), .055, .06, k=.04), bola((1.0, -.98, 1.93), (.14, .19, .14), k=.06), osso((1.06, -1.10, 2.0), (1.12, -.72, 1.72), .075, .085, k=.05), osso((1.01, -.95, 1.86), (1.05, -.82, 1.62), .125, .115, k=.06), bola((1.07, -.70, 1.50), (.17, .21, .17), k=.08),
             osso((1.12, -.64, 1.50), (1.27, -.16, 1.28), .135, .095, k=.05), osso((1.27, -.16, 1.28), (1.30, .30, .98), .088, .050, k=.04), osso((1.30, .30, .98), (1.31, .44, .90), .046, .034, k=.03), osso((1.08, -.60, 1.42), (1.20, -.05, 1.08), .130, .090, k=.04), osso((1.20, -.05, 1.08), (1.27, .42, .80), .083, .048, k=.04), osso((1.27, .42, .80), (1.29, .57, .74), .044, .032, k=.03),
             osso((1.02, -.84, 2.02), (1.22, -.66, 1.90), .055, .046, k=.03), osso((1.22, -.66, 1.90), (1.10, -.60, 2.10), .044, .034, k=.03), osso((1.04, -1.13, 1.98), (1.22, -1.05, 1.78), .055, .046, k=.03), osso((1.22, -1.05, 1.78), (1.16, -.76, 1.86), .044, .034, k=.03), osso((1.07, -1.21, 2.25), (1.085, -1.0, 2.24), .012, .016, k=.02)]
    ninfa += [osso((.98, -1.12 - i * .035, 2.33 - i * .035), (.92, -1.42 - i * .05, 2.24 - i * .10), .060, .025, "#a89b8a", k=.02) for i in range(5)] + [osso((1.04, -.72, 1.98), (1.04, -.70, 2.36), .022, .026, "#a89b8a", k=.01), osso((1.10, -.46, 1.98), (1.10, -.42, 2.34), .022, .026, "#a89b8a", k=.01), osso((1.04, -.72, 1.98), (1.10, -.46, 1.98), .026, .026, "#a89b8a", k=.01), osso((1.04, -.72, 2.30), (1.10, -.43, 2.30), .018, .018, "#a89b8a", k=.01)]
    def mar(P):  # cristas curvas da onda, só na parte de baixo
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; w = 1 / (1 + np.exp((z - 1.05) * 9)); a = np.arctan2(z - .2, np.hypot(x - 1.2, y + .2)) * 7; perto = np.exp(-(((x - 1.15) / .3) ** 2 + ((z - 1.3 + .7 * (y + .5)) / .28) ** 2)); return w * (1 - .92 * perto) * (.038 * np.sin(a + 5 * np.hypot(x, y * .8) + 1.3 * np.sin(y * 4)) + .02 * np.sin(23 * x + 9 * y + 14 * z))
    def tom(v, n, b):
        return b * np.clip(1 + mar(v) * 4.5 + .04 * np.sin(v[:, 0] * 67) * np.sin(v[:, 1] * 71 + v[:, 2] * 59), .68, 1.15)[:, None]
    esculpir(m, rocha + rolos, .078, S, [], mar, .0, (0, 0, .10, 0), 1., .6, tom); [esculpir(m, q, .036, N1, onde=(0, 0, .10, 0), oclusao=.6) for q in (ninfa, espelha(ninfa))]
    # O poeta: quadril na pedra, um pé à frente e o livro sobre a coxa.
    corpo = [osso((0, -.13, .98), (0, -.05, 1.34), .135, .135, k=.1)] + [bola((s * .10, -.03, 1.28), (.135, .115, .19), k=.08) for s in (-1, 1)] + [osso((s * .10, -.10, 1.05), (s * .13, -.05, .80), .13, .135, k=.08) for s in (-1, 1)]
    gola = sum([[osso((s * .038, .098, 1.44), (s * .084, .130, 1.24), .02, .026, "#77766b", k=.006), osso((s * .084, .130, 1.24), (s * .015, .134, 1.05), .024, .01, "#77766b", k=.006)] for s in (-1, 1)], []) + [osso((0, .108, 1.41), (0, .128, 1.20), .018, .022, "#3c3c34", k=.006)]
    pernas = corrente([(-.10, -.08, .92, .115), (-.12, .16, .56, .085), (-.12, .12, .10, .06), (-.13, .25, .045, .05)], "#4b4b42", k=.04) + corrente([(.10, -.08, .92, .115), (.12, .06, .52, .085), (.12, -.04, .10, .06), (.13, .09, .045, .05)], "#4b4b42", k=.04)
    bracos = corrente([(-.215, -.03, 1.38, .078), (-.275, .02, 1.12, .066), (-.17, .20, .97, .052), (-.12, .25, .94, .042)], k=.04) + corrente([(.215, -.03, 1.38, .078), (.285, -.02, 1.12, .066), (.20, .17, .95, .052), (.14, .24, .90, .042)], k=.04)
    esculpir(m, gira(corpo + gola + bracos + dedos((-.10, .25, .94), 1) + dedos((.13, .24, .90), 1) + cabeca((0, .02, 1.665), (-26, 0, 0), True, "#44443a"), (0, -.05, .9), (7, 0, 0)) + pernas, .029, B, relevo=lambda P: .006 * np.sin(P[..., 2] * 34 + P[..., 0] * 20) * np.exp(-((P[..., 2] - .72) / .3) ** 2), onde=(0, -.22, 1.40, 0), esc=1.62, oclusao=.45, brilho=.22)
    livro = Malha(); cubo(livro, -.17, .17, -.03, .03, -.13, .13, "#66655a", "#8a8877"); junta(m, livro, .02, .22, 2.90, 12)
    m.salvar("vicente_estatua"); malha("vicente_estatua")
    for s in (-1, 1):  # placas dos dois lados do bloco
        painel(*(((s * .67, -.80), (s * .67, -1.26)) if s > 0 else ((s * .67, -1.26), (s * .67, -.80))), 2.42, 2.74, "orla_vicente", off=.03)
    # Praça rebaixada de ondas com muretas azuis baixas.
    R = 7.4; piso = [(R * math.cos(i * math.tau / 48), R * math.sin(i * math.tau / 48)) for i in range(48)]; prisma_poli(p, piso, .0, .06, "#ffffff", "#ffffff"); p.salvar("vicente_piso"); malha("vicente_piso", tex="orla_ondas", escala_uv=-1.7)
    q = Malha(); prisma_poli(q, [(2.55 * math.cos(a), .15 + 2.75 * math.sin(a)) for a in (i * math.tau / 36 for i in range(36))], .0, .12, "#7d4a3e", "#5f8038")
    for a0, a1 in ((22, 68), (112, 158), (202, 248), (292, 338)):
        N = 8; T = [math.radians(a0 + (a1 - a0) * i / N) for i in range(N + 1)]; anel = [(7.2 * math.cos(a), 7.2 * math.sin(a)) for a in T] + [(6.55 * math.cos(a), 6.55 * math.sin(a)) for a in T[::-1]]; prisma_poli(q, anel, .0, .46, "#4d6f9c"); prisma_poli(q, [(x * 1.004, y * 1.004) for x, y in anel], .46, .53, "#3f5f8b", "#6f8d5a")
        [circ(6.9 * math.cos(a), 6.9 * math.sin(a), .4) for a in T]
    q.salvar("vicente_mureta"); malha("vicente_mureta"); cerca_viva("vicente_cerca", 6.68, 7.06, .30, semente=12, a0=22, a1=68, n=260); [malha("vicente_cerca", 0, 0, .5, k * 90, somente_perto=True) for k in range(4)]
    circ(0, -.2, 1.8); circ(0, 1.2, 1.1); mu = lambda x, y: mundo([1333.6, 4527.3], 202, x, y); plantar([mu(*q) for q in ((-12, -13), (12, -13), (12, -6.6), (-12, -6.6))], [(h, *mu(x, y), "fixa:palmeira") for h, x, y in ((9, -8.5, -7.6), (10, -10.5, -9.5), (8.5, 7.8, -8.2), (9.5, 10.6, -7.4))])
    salvar("vicente-de-carvalho", titulo="Monumento a Vicente de Carvalho (orla do Boqueirão)", centro=[1333.6, 4527.3], giro_graus=202, raio_visivel=420, raio_colisao=10, distancia_lod=90, excluir_pontos=[], sem_arvores=[[0, 0, 12]],
           spawn={"pos_local": [0, 5.2], "park_local": [3, 30], "foto_frente_local": [2, 9], "foto_frente_altura": 2, "foto_iso_local": [8, 5], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Relógio de sol
def tex_relogio():
    n = 1024; k = 2; im = Image.new("RGB", (n * k, n * k), (150, 142, 130)); d = ImageDraw.Draw(im); C = n * k / 2; g = random.Random(5); f = lambda r, a: (C + r * C * math.sin(a), C - r * C * math.cos(a))
    d.regular_polygon((C, C, C * .99), 16, fill=(128, 112, 102))
    for r0, r1, off, cl, es in ((.93, .40, .5, (214, 210, 200), (92, 84, 82)), (.97, .42, 0, (232, 229, 220), (104, 92, 88))):  # rosa dos ventos em pedra clara e escura
        for i in range(8):
            a = (i + off) * math.tau / 8; h = math.tau / 16; d.polygon([f(r0, a), f(r1, a - h), f(0, 0)], fill=cl); d.polygon([f(r0, a), f(r1, a + h), f(0, 0)], fill=es)
    for _ in range(26000):
        x, y = g.randrange(n * k), g.randrange(n * k); q = im.getpixel((x, y)); e = g.uniform(.86, 1.1); d.rectangle((x, y, x + 5, y + 5), fill=tuple(min(255, int(v * e)) for v in q))
    R = .36; d.polygon([f(R, i * math.tau / 8 + math.tau / 16) for i in range(8)], fill=(206, 203, 196)); c = (92, 90, 86); O = (C, C + .10 * C)
    for i in range(13):  # linhas das horas, das 6 às 18, para 24 graus sul
        h = math.radians((i - 6) * 15); a = math.atan2(math.sin(h) * math.sin(math.radians(23.96)), math.cos(h)); x, y = O[0] + math.sin(a) * .30 * C, O[1] - math.cos(a) * .30 * C; d.line((*O, x, y), fill=c, width=4); texto(d, (O[0] + math.sin(a) * .325 * C, O[1] - math.cos(a) * .325 * C), str(18 - i), 34, c)
    d.arc((O[0] - .30 * C, O[1] - .30 * C, O[0] + .30 * C, O[1] + .30 * C), 180, 360, fill=c, width=5); d.line((O[0] - .3 * C, O[1], O[0] + .3 * C, O[1]), fill=c, width=5); texto(d, (C, O[1] + .06 * C), "LATITUDE 23 56 S   LONGITUDE 3 10 RJ", 30, c, .5 * C); texto(d, (C, O[1] + .13 * C), "SANTOS", 52, c)
    Image.fromarray(np.roll(np.array(im.resize((n, n), Image.LANCZOS)), (n // 2, n // 2), (0, 1))).save(DADOS / "marco-orla-relogio.png")


def relogio():
    """Relógio de sol no chão, com rosa dos ventos e quatro esferas nos pontos cardeais. Frente (+Y) para o sul."""
    tex_relogio(); R = 3.3; p, m = Malha(), Malha()
    prisma_poli(p, [(R * math.cos(i * math.tau / 16), R * math.sin(i * math.tau / 16)) for i in range(16)], .0, .09, "#ffffff", "#ffffff"); p.salvar("relogio_piso"); malha("relogio_piso", tex="orla_relogio", escala_uv=-2 * R)
    # Ponteiro de metal: triângulo com a inclinação da latitude.
    a = math.radians(23.96); y0, L = .33, 1.0; y1 = y0 - L; h = L * math.tan(a); m.recorte([(y0, .09), (y1, .09 + h), (y1, .09)], -.022, .022, "#8d8b84", eixo="y")
    for x, y in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        x, y = x * (R + .1), y * (R + .1); cubo(m, x - .24, x + .24, y - .24, y + .24, 0, .20, "#c9c6bc", "#d9d6cc"); m.torno([(.20, .10), (.25, .20), (.36, .27), (.47, .29), (.58, .27), (.69, .18), (.75, .02)], "#dcd9cf", x, y, 14, variar=.04); circ(x, y, .3)
    m.salvar("relogio_pecas"); malha("relogio_pecas")
    salvar("relogio-de-sol", titulo="Relógio de sol (orla do Boqueirão)", centro=[1374.5, 4540.5], giro_graus=0, raio_visivel=260, raio_colisao=5, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 6.5]],
           spawn={"pos_local": [0, 5], "park_local": [8, -34], "foto_frente_local": [0, 6], "foto_frente_altura": 3, "foto_iso_local": [5, 5], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Imigrantes japoneses
def tex_imigrantes():
    from PIL import ImageFont
    F = lambda t: ImageFont.truetype("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", t)
    im = Image.new("RGB", (384, 640), (38, 40, 44)); d = ImageDraw.Draw(im); d.rectangle((5, 5, 378, 634), outline=(70, 72, 76), width=6); o = (190, 160, 96); [d.text((192, 60 + i * 44), c, font=F(44), fill=o, anchor="mm") for i, c in enumerate("日本移民ブラジル上陸記念碑")]; [d.text((92, 330 + i * 24), c, font=F(22), fill=o, anchor="mm") for i, c in enumerate("一九九八年六月")]; im.save(DADOS / "marco-orla-imigrantes.png")
    im = Image.new("RGB", (512, 384), (70, 72, 76)); d = ImageDraw.Draw(im); c = (196, 190, 176); [texto(d, (150, 100 + i * 86), t, 66, c) for i, t in enumerate(("A", "ESTA", "TERRA"))]; [d.text((x, y), k, font=F(74), fill=c, anchor="mm") for x, y, k in ((420, 80, "大"), (380, 160, "地"), (330, 240, "に"))]; _ruido(im, 8, np.random.default_rng(3)).save(DADOS / "marco-orla-esta-terra.png")


def imigrantes():
    """Família japonesa recém-chegada, de bronze, em pedestal de granito rosado; ao lado, a pedra A Esta Terra."""
    tex_imigrantes(); G, B = "#9b7768", "#5d625a"; m = Malha(); g = random.Random(2)
    H = 1.95; cubo(m, -.72, .72, -.62, .62, 0, H, G, "#ab8778"); cubo(m, -.78, .78, -.68, .68, 0, .08, "#8a695b", "#9b7768")
    for _ in range(420):  # grãos do granito
        s = g.randrange(4); u, z = g.uniform(-.98, .98), g.uniform(.1, H - .05); e = g.uniform(.004, .010); c = g.choice(("#7a5a4e", "#c2a192", "#5e4840")); X, Y = .72, .62
        P = {0: lambda a, b: (u * X + a, Y + .004, z + b), 1: lambda a, b: (u * X - a, -Y - .004, z + b), 2: lambda a, b: (X + .004, u * Y - a, z + b), 3: lambda a, b: (-X - .004, u * Y + a, z + b)}[s]; q = [P(-e, -e), P(-e, e), P(e, e), P(e, -e)]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.quad(*(q if n @ np.array(((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0))[s]) > 0 else q[::-1]), c)
    homem = [osso((0, 0, .95), (0, .01, 1.32), .135, .14, k=.1)] + [bola((s * .10, 0, 1.28), (.13, .11, .18), k=.08) for s in (-1, 1)] + [osso((s * .08, -.01, 1.0), (s * .12, -.01, .72), .12, .125, k=.07) for s in (-1, 1)] + sum([corrente([(s * .10, 0, .75, .10), (s * .12, .02, .10, .068), (s * .13, .12, .045, .052)], "#50554e", k=.03) for s in (-1, 1)], []) + sum([[osso((s * .035, .10, 1.43), (s * .07, .132, 1.18), .018, .022, "#7a8076", k=.006)] for s in (-1, 1)], [])
    homem += corrente([(-.21, 0, 1.39, .075), (-.44, .13, 1.52, .058), (-.66, .24, 1.62, .044), (-.76, .29, 1.655, .03), (-.85, .33, 1.68, .014)], k=.03) + corrente([(.21, 0, 1.38, .075), (.30, -.02, 1.12, .06), (.34, .10, .96, .045)], k=.03) + cabeca((0, .02, 1.66), (0, 0, 14), False, "#4b5049", chapeu="#666b62")
    saia = lambda P: .010 * np.sin(np.arctan2(P[..., 1], P[..., 0]) * 13) * np.clip((.95 - P[..., 2]) * 2, 0, 1)
    mulher = [osso((0, 0, .98), (0, .01, 1.30), .11, .125, k=.1), bola((0, .02, 1.26), (.165, .12, .15), k=.07), osso((0, 0, .98), (0, -.01, .12), .13, .25, k=.1), osso((0, .0, 1.02), (0, .0, .98), .128, .13, "#50554e", k=.02)] + corrente([(-.18, .01, 1.36, .068), (-.25, .10, 1.12, .054), (-.14, .22, 1.02, .042)], k=.03) + corrente([(.18, .01, 1.36, .068), (.25, .08, 1.12, .054), (.10, .22, 1.0, .042)], k=.03) + cabeca((0, .02, 1.65), (0, 0, 8), False, "#4b5049", coque=True)
    menino = [osso((0, 0, .98), (0, .01, 1.30), .13, .13, k=.1), bola((0, .01, 1.27), (.18, .115, .15), k=.07), osso((0, 0, 1.0), (0, 0, .60), .14, .20, k=.08)] + sum([corrente([(s * .09, 0, .6, .085), (s * .09, .02, .10, .062), (s * .09, .12, .045, .055)], k=.03) + corrente([(s * .19, .0, 1.36, .07), (s * .24, .02, 1.10, .055), (s * .20, .12, .92, .045)], k=.03) for s in (-1, 1)], []) + move(cabeca((0, 0, 0), (0, 0, 10), False, "#4b5049", chapeu="#666b62"), (0, .02, 1.68), 1.18)
    esculpir(m, homem, .034, B, onde=(-.24, -.14, H, 0), esc=1.0, oclusao=.45, brilho=.22); esculpir(m, mulher, .034, B, relevo=saia, onde=(.30, -.18, H, 0), esc=.95, oclusao=.45, brilho=.22); esculpir(m, menino, .036, "#646960", onde=(.06, .24, H, 0), esc=.68, oclusao=.45, brilho=.22)
    painel((-.45, .62), (.45, .62), .10, 1.55, "orla_imigrantes", off=.02)
    # Pedra gravada, com o topo inclinado para quem chega.
    X, Y = -2.6, 2.3; t = Malha(); prisma_poli(t, [(.78 * math.cos(a) * (1 + .10 * math.sin(3 * a)), .60 * math.sin(a) * (1 + .08 * math.cos(2 * a))) for a in (i * math.tau / 18 for i in range(18))], 0, .5, "#9b9078", "#4a4d51"); t.v = [(x, y, z if z < .1 else z + (-y) * .28) for x, y, z in t.v]; junta(m, t, X, Y, 0, -14)
    w = Malha(); w.quad((-.55, -.38, .5 + .38 * .28), (-.55, .38, .5 - .38 * .28), (.55, .38, .5 - .38 * .28), (.55, -.38, .5 + .38 * .28), "#ffffff")
    m.salvar("imigrantes_grupo"); malha("imigrantes_grupo"); cerca_viva("imigrantes_verde", .95, 1.5, .34, ("#3f7a3a", "#56924a", "#2f6130", "#4a8540"), 4, 95, 445, 520); malha("imigrantes_verde", somente_perto=True)
    q = Malha(); prisma_poli(q, [(2.9 * math.cos(a), 2.9 * math.sin(a)) for a in (i * math.tau / 40 for i in range(40))], .05, .062, "#b0705f", "#b87a69"); q.salvar("imigrantes_piso"); malha("imigrantes_piso")
    ret(-.8, .8, -.7, .7); circ(X, Y, .8)
    salvar("imigrantes-japoneses", titulo="Monumento aos Imigrantes Japoneses (parque do emissário)", centro=[-990.6, 4284.9], giro_graus=180, raio_visivel=340, raio_colisao=6, distancia_lod=70, excluir_pontos=[], sem_arvores=[[0, 0, 5]],
           spawn={"pos_local": [0, 6], "park_local": [3, 16], "foto_frente_local": [-1, 6], "foto_frente_altura": 2, "foto_iso_local": [5, 5], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Cristóvão Colombo
def colombo():
    """Colombo na proa, com o mastro em cruz erguido, duas velas ao fundo e o globo ao lado, sobre base oval. Dez metros de altura."""
    B, E = "#4a5a5c", "#36444a"; m = Malha()
    cubo(m, -7, 7, -4, 4, 0, .42, "#cfcabb", "#e6e4de"); [cubo(m, -2.2, 2.2, 4 + i * .34, 4.34 + i * .34, 0, .28 - i * .14, "#c4beae", "#dcd8cc") for i in range(2)]
    for i in range(1, 14):
        cubo(m, -7 + i - .012, -7 + i + .012, -3.98, 3.98, .42, .424, "#c4c1ba")
    for i in range(1, 8):
        cubo(m, -6.98, 6.98, -4 + i - .012, -4 + i + .012, .42, .424, "#c4c1ba")
    a0 = .43; m.torno([(a0, 2.6), (a0 + .35, 2.52), (a0 + .8, 2.15), (a0 + 1.12, 1.55), (a0 + 1.28, .8), (a0 + 1.32, .01)], "#b9ac8c", 0, 0, 40, ry=.92, variar=.02)
    Z = a0 + 1.22  # barco estilizado
    m.torno([(Z - .15, .50), (Z + .15, .62), (Z + .42, .86), (Z + .58, 1.08), (Z + .66, 1.10), (Z + .64, .98), (Z + .58, .92), (Z + .57, .01)], B, 0, .1, 28, ry=1.12)
    for s in (-1, 1):  # ondas enroladas na base do barco
        tronco(m, (s * .9, -.9, Z + .02), (s * 1.05, .9, Z - .04), .24, .20, "#46616a", 10); tronco(m, (s * 1.25, .0, Z - .18), (s * .75, 1.25, Z - .02), .20, .17, "#516d75", 10)
    # Figura: gibão, capa aberta e o braço direito erguido com o mastro.
    corpo = [osso((0, 0, .92), (0, .01, 1.32), .135, .14, k=.1)] + [bola((s * .10, .01, 1.28), (.13, .115, .18), k=.08) for s in (-1, 1)] + [bola((0, 0, .88), (.19, .16, .17), k=.06)] + sum([corrente([(s * .10, 0, .80, .10), (s * .12, .04 * s + .02, .45, .075), (s * .12, .03 * s, .10, .055), (s * .13, .03 * s + .11, .045, .048)], k=.03) for s in (-1, 1)], [])
    capa = [osso((s * .17, -.08, 1.38), (s * .33, -.16, .38), .085, .10, E, k=.10) for s in (-1, 1)] + [osso((s * .06, -.13, 1.38), (s * .12, -.24, .34), .07, .09, E, k=.10) for s in (-1, 1)]
    braco = corrente([(-.21, .0, 1.38, .075), (-.36, .10, 1.52, .062), (-.36, .18, 1.80, .046), (-.36, .19, 1.88, .042)], k=.03) + corrente([(.21, .0, 1.38, .075), (.33, .02, 1.14, .062), (.24, .17, 1.0, .046)], k=.03)
    gorro = [bola((0, .0, 1.775), (.115, .12, .045), E, k=.02), bola((0, -.05, 1.62), (.10, .07, .10), E, k=.02)]; e = 1.95; z1 = Z + .60
    esculpir(m, corpo + capa + braco + gorro + cabeca((0, .03, 1.68), (4, 0, 0), False, E), .034, B, relevo=lambda P: .014 * np.sin(np.arctan2(P[..., 0], -P[..., 1] + .2) * 16) * np.clip((-.02 - P[..., 1]) * 8, 0, 1) * np.clip((1.3 - P[..., 2]) * 2, 0, 1), onde=(0, .1, z1, 0), esc=e, oclusao=.45, brilho=.22)
    mx, my = -.36 * e, .1 + .19 * e; tronco(m, (mx, my, z1 + .9), (mx, my, 9.95), .05, .035, E, 8); tronco(m, (mx - .42, my, 9.45), (mx + .42, my, 9.45), .035, .035, E, 7); [m.torno([(9.40, .0), (9.45, .06), (9.50, .0)], B, mx + s * .42, my, 7) for s in (-1, 1)]; m.torno([(9.9, .0), (9.97, .07), (10.04, .0)], B, mx, my, 7)
    def chapa(pts, y, cor, esp=.05, curva=None):  # chapa recortada, com a barriga da vela
        t = Malha(); t.recorte(pts, -esp / 2, esp / 2, cor); t.v = [(u, w + y + (curva(u, z) if curva else 0), z) for u, w, z in t.v]; junta(m, t, 0, 0, 0)
    onda = lambda x0, z0, z1, w, d: [(x0 + .05 + .10 * math.sin(i * .9), z0 + (z1 - z0) * i / 8) for i in range(9)] + [(x0 + .05 + .10 * math.sin(i * .9) + d * w * (1 - .5 * i / 8), z0 + (z1 - z0) * i / 8) for i in range(8, -1, -1)]
    chapa(onda(mx, 7.6, 9.3, .42, 1), my, B, .03)  # flâmula do mastro
    # Vela grande em crescente, à esquerda de quem olha, e a menor à direita, atrás da figura.
    def crescente(cx, cz, r, h, a, b, fino, s):
        N = 18; A = [math.radians(a + (b - a) * i / N) for i in range(N + 1)]; f = [(cx + s * r * math.cos(t), cz + h * math.sin(t)) for t in A]; d = [(cx + s * (r * math.cos(t) - fino * math.sin(math.pi * i / N) ** .7), cz + h * math.sin(t)) for i, t in enumerate(A)]; return f + d[1:-1][::-1]
    chapa(crescente(-.25, 4.9, 1.75, 2.75, 112, 248, 1.15, 1), -.75, E, .06, lambda u, z: -.30 * math.cos((z - 4.9) * .55)); chapa(crescente(.25, 4.3, 1.75, 2.2, 118, 250, .95, -1), -.75, E, .06, lambda u, z: -.30 * math.cos((z - 4.3) * .6)); chapa([(-1.15, 7.2), (.95, 6.55), (1.0, 6.9), (.55, 7.15), (.35, 7.65), (-.35, 8.0), (-.95, 7.95)], -.65, E, .06); tronco(m, (-1.75, -.62, 7.95), (1.55, -.62, 6.50), .045, .045, B, 7); tronco(m, (-2.0, -.62, 6.75), (1.9, -.62, 5.05), .04, .04, B, 7)
    tronco(m, (.55, -.72, Z + .5), (.55, -.72, 8.9), .055, .04, E, 8); chapa([(.55, 8.35), (.55, 8.85), (1.0, 8.72), (1.45, 8.80), (1.15, 8.55), (1.45, 8.35), (1.0, 8.42)], -.72, B, .03)
    # Globo em tripé, coroado pelo símbolo.
    gx, gy, gz = 1.62, 1.05, 4.75; [tronco(m, (gx + .34 * math.cos(q), gy + .34 * math.sin(q), a0 + .85), (gx + .05 * math.cos(q), gy + .05 * math.sin(q), gz - .42), .05, .045, B, 7) for q in (.5, 2.6, 4.7)]
    m.torno([(gz - .50 * math.cos(i * math.pi / 12), .50 * math.sin(i * math.pi / 12) + .001) for i in range(13)], "#435358", gx, gy, 20); [m.torno([(gz + d - .03, .515 * math.cos(math.asin(d / .515))), (gz + d, .535 * math.cos(math.asin(d / .535))), (gz + d + .03, .515 * math.cos(math.asin(d / .515)))], "#5f7478", gx, gy, 20) for d in (-.25, 0, .25)]
    [tronco(m, (gx + .505 * math.sin(i * .32) * math.cos(q), gy + .505 * math.sin(i * .32) * math.sin(q), gz + .505 * math.cos(i * .32)), (gx + .505 * math.sin(i * .32 + .32) * math.cos(q), gy + .505 * math.sin(i * .32 + .32) * math.sin(q), gz + .505 * math.cos(i * .32 + .32)), .018, .018, "#5f7478", 4) for q in (0, 1.05, 2.1, 3.14, 4.19, 5.24) for i in range(1, 9)]; cubo(m, gx - .16, gx + .16, gy - .05, gy + .05, gz + .48, gz + .62, E); [cubo(m, gx + d - .035, gx + d + .035, gy - .04, gy + .04, gz + .62, gz + .84 - abs(d) * .5, B) for d in (-.12, 0, .12)]
    for q in (90, 38, 142):  # brasões e placa na base
        t = Malha(); cubo(t, -.27, .27, 0, .05, 0, .62, "#5a7a88", "#6a8a98"); cubo(t, -.20, .20, .05, .07, .08, .54, "#4b6977"); t.v = [(u, w - (z * .38), z) for u, w, z in t.v]; a = math.radians(q); junta(m, t, 2.52 * math.cos(a), 2.36 * math.sin(a), a0 + .20, q - 90)
    m.salvar("colombo_conjunto"); malha("colombo_conjunto")
    for s in (-1, 1):
        [malha("arbusto", s * 7.9, y, .02, 60 * i, .75, somente_perto=True) for i, y in enumerate((-2.6, -.4, 1.9))]
    ret(-2.5, 2.5, -2.3, 2.3)
    salvar("cristovao-colombo", titulo="Monumento a Cristóvão Colombo (orla da Pompeia)", centro=[-9.5, 4186.5], giro_graus=184, raio_visivel=560, raio_colisao=12, distancia_lod=120, excluir_pontos=[], sem_arvores=[[0, 0, 9]],
           spawn={"pos_local": [0, 8], "park_local": [3, 36], "foto_frente_local": [1, 15], "foto_frente_altura": 3, "foto_iso_local": [11, 11], "foto_iso_altura": 5})


LUGARES = {"saturnino-de-brito": saturnino, "martins-fontes": martins, "vicente-de-carvalho": vicente, "relogio-de-sol": relogio, "imigrantes-japoneses": imigrantes, "cristovao-colombo": colombo, "leoes-do-gonzaga": leoes, "monumento-aos-andradas": andradas}

if __name__ == "__main__":
    for nome in sys.argv[1:] or LUGARES:
        LUGARES[nome]()
