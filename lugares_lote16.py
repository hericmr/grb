#!/usr/bin/env python3
"""Lote 14. Policlínicas, pelas fotos da pessoa. Posição pelo endereço, OpenStreetMap e Overture Places.

Uso: python3 lugares_lote16.py ; python3 compilar_marcos.py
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
from malha_util import Malha

BRANCO, TELHA, VIDRO = "#eff0ee", "#b9bcb9", "#5f777c"


def placa_policlinica(slug, nome, verde=(72, 158, 74)):
    """Placa padrão das policlínicas: Santos, nome em verde e SUS em azul."""
    im = Image.new("RGB", (1024, 256), (232, 233, 230)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 20, 250, 236), 22, fill=(248, 248, 247)); d.polygon([(98, 50), (158, 50), (158, 100), (128, 134), (98, 100)], fill=(206, 60, 48)); texto(d, (128, 184), "Santos", 62, (66, 70, 74), 220)
    d.rounded_rectangle((262, 20, 742, 236), 22, fill=verde); L = ["Policlínica"] + nome
    for i, t in enumerate(L): texto(d, (502, 128 + (i - (len(L) - 1) / 2) * (66 if len(L) > 2 else 80)), t, 58 if len(L) > 2 else 66, (248, 250, 248), 440)
    d.rounded_rectangle((754, 8, 1018, 248), 22, fill=(42, 84, 162)); d.rectangle((866, 34, 906, 142), fill=(248, 250, 252)); d.rectangle((832, 68, 940, 108), fill=(248, 250, 252)); texto(d, (886, 196), "SUS", 74, (248, 250, 252), 220)
    grava(im, slug)


def policlinica_ponta_da_praia():
    placa_policlinica("poli-pontapraia", ["Ponta da Praia"]); centro, giro = [4015.3, 5248.6], 23.7; m, p, v = Malha(), Malha(), Malha(); g = random.Random(301)
    X0, X1, F, T, H, V = -22.4, 22.4, 7.0, -8.0, 5.2, 3.5; A0, A1 = -7.0, 15.0  # vão coberto da entrada
    # Corpo baixo revestido de pastilha branca e o bloco mais alto atrás.
    cubo(m, X0, A0, T, F, 0, H, BRANCO, TELHA); ret(X0, A0, T, F); cubo(m, A0, X1, T, -1.0, 0, 4.6, BRANCO, TELHA); ret(A0, X1, T, -1.0); cubo(m, -19, -8.5, T + 1, 2.0, H, 7.6, "#e4e8e6", TELHA)
    painel((X0, F), (A0, F), 0, H, "upa_branca", u=8, v=2.6, off=.02); painel((X0, T), (X0, F), 0, H, "upa_branca", u=7, v=2.6, off=.02); painel((A0, F), (A0, 2.0), 0, V, "upa_branca", u=2.5, v=1.7, off=.02)
    # Viga contínua e laje da entrada, com colunas redondas.
    cubo(m, A0, A1, F - .35, F, V, H, BRANCO); painel((A0, F), (A1, F), V, H, "upa_branca", u=11, v=.85, off=.02); cubo(m, A0, A1, -1.0, F - .35, V + .1, V + .45, "#f2f3f1", TELHA); cubo(m, A1 - .35, A1, 1.0, F - .35, V, H, BRANCO)
    for x in (-.6, 5.4, 11.4): tronco(m, (x, F - .9, 0), (x, F - .9, V + .1), .24, .24, "#c9c6bc", 14); circ(x, F - .9, .3)
    for x in (-4, 2, 8): cubo(p, x - .7, x + .7, 3.6, 3.9, V + .02, V + .09, "#fdfae6")
    # Recepção envidraçada com a faixa verde e o balcão ao fundo.
    cubo(m, A0, 2.0, -1.0, 1.9, 0, V + .1, "#cfd8d5"); ret(A0, 2.0, -1.0, 2.0)
    for i in range(6): a = A0 + i * 1.5; cubo(m, a + .04, a + 1.46, 1.9, 1.98, .1, V - .7, VIDRO); cubo(m, a + .04, a + 1.46, 1.9, 1.98, V - .64, V + .08, "#7f979b"); cubo(m, a - .04, a + .04, 1.88, 2.04, 0, V + .1, "#e8ebe8"); cubo(p, a + .04, a + 1.46, 1.98, 2.0, 1.0, 1.09, "#4aa24e")
    cubo(p, -4.6, -1.0, 2.0, 2.02, 2.95, 3.35, "#4aa24e"); cubo(p, -1.0, .2, 2.0, 2.02, 2.95, 3.35, "#2a54a2")
    # Pátio à direita: parede escura, brises brancos na altura das janelas e pilares.
    cubo(m, 2.0, X1, -1.0, -.96, 0, 4.6, "#40524e")
    for i in range(7): x = X0 + 1.5 + i * 6.2; cubo(m, x, x + 3.4, T - .05, T, 2.0, 3.2, "#56666b"); [cubo(p, x + k * .85 - .03, x + k * .85 + .03, T - .1, T - .05, 2.0, 3.2, "#eceeea") for k in range(5)]
    for i in range(9): cubo(m, 2.3, X1 - .2, -.9, -.78, 1.75 + i * .17, 1.83 + i * .17, "#f1f2f0")
    for x in (2.2, 8.2, 14.4, 20.4): cubo(m, x - .22, x + .22, -1.0, -.4, 0, 4.6, "#f1f2f0")
    cubo(m, X0 - .6, X1, F, 12.6, -.2, .08, "#a5a49d", "#b2b1aa"); cubo(m, A0, A1, 2.0, F, -.2, .12, "#b0afa8", "#bdbcb5"); cubo(m, 2.0, X1, -1.0, 1.4, -.2, .16, "#8f8a78", "#6f9048"); cubo(m, A1, X1, 1.4, F, -.2, .14, "#8f8a78", "#7a9a52")
    painel((-6.2, F), (1.0, F), 3.45, 5.25, "poli_pontapraia", off=.12); cubo(m, -6.2, 1.0, F, F + .1, 3.45, 5.25, "#3a5c4a")
    cubo(m, X1 - .2, X1, 1.4, F, 0, 1.1, BRANCO); ret(X1 - .2, X1, 1.4, F); cubo(m, A1, X1, F - .2, F, 0, 1.1, BRANCO); ret(A1, X1, F - .2, F); grade_ferro(p, (A1, F - .1), (X1, F - .1), 1.1, 1.0, "#dfe2df", .3)
    for i in range(14): folhagem_baixa(v, g.uniform(3, 21), g.uniform(-.2, 1.0), g, g.uniform(.3, .7), 10, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#4f7a34", "#c0485a", "#5a8a3a"))))
    # Placas de estacionamento e vaga da ambulância.
    for x in (-18.6, -13.4, -8.4): tronco(p, (x, 12.0, 0), (x, 12.0, 3.0), .035, .035, "#c9ccca", 6); cubo(p, x - .3, x + .3, 12.0, 12.04, 2.2, 3.1, "#f4f5f3"); cubo(p, x - .22, x + .22, 12.04, 12.06, 2.6, 3.04, "#c83a34"); cubo(p, x - .14, x + .14, 12.06, 12.08, 2.68, 2.96, "#f4f5f3"); circ(x, 12.0, .1)
    # Praça 1º de Maio, atrás: piscina, quadra de saibro e coberta cinza que aparecem no satélite.
    ec, es = math.cos(math.radians(giro)), math.sin(math.radians(giro)); K = lambda x, y: ((x - 1.3) * ec + (y - 1.6) * es, -(x - 1.3) * es + (y - 1.6) * ec)
    def quadro(cx, cy, c, l, a=-35.0, k=0.0):
        r = math.radians(a); u, w = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r)); return [K(cx + s * u[0] * (c / 2 + k) + t * w[0] * (l / 2 + k), cy + s * u[1] * (c / 2 + k) + t * w[1] * (l / 2 + k)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def chao(q, z, cor): face(m, [(*a, z) for a in q], cor, (0, 0, 1))
    chao(quadro(12, -50, 22, 11, k=3.5), .06, "#d8d2c4"); chao(quadro(12, -50, 22, 11, k=.4), .1, "#eef0ec"); chao(quadro(12, -50, 22, 11), .13, "#4aa6c4")
    for s in (-3.3, -1.1, 1.1, 3.3): r = math.radians(-35); chao(quadro(12 - math.sin(r) * s, -50 + math.cos(r) * s, 21, .16), .14, "#2f7f9e")
    chao(quadro(-25, -27, 32, 18), .06, "#b8693c")
    for c, l in ((23.8, 10.97), (23.8, 8.2)):
        q = quadro(-25, -27, c, l)
        for a, b in zip(q, q[1:] + q[:1]): L = math.dist(a, b); n = ((b[1] - a[1]) / L * .04, -(b[0] - a[0]) / L * .04); chao([(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], .075, "#f1eee6")
    q = quadro(-25, -27, .04, 12.8); grade_ferro(p, q[0], q[3], .07, 1.0, "#e9ebe8", .25)
    q = quadro(-25, -27, 34, 20)
    for a, b in zip(q, q[1:] + q[:1]): grade_ferro(p, a, b, 0, 3.0, "#3f6a52", .5); L = math.dist(a, b); [circ(a[0] + (b[0] - a[0]) * i / round(L), a[1] + (b[1] - a[1]) * i / round(L), .5) for i in range(round(L)) if not (a == q[2] and 14 <= i <= 17)]
    q = quadro(24, -30, 24, 16)
    prisma_poli(m, quadro(24, -30, 23, 15), 0, .1, "#b5b3aa", "#c4c2b8"); face(m, [(*a, 5.6) for a in q], "#a4a8a8", (0, 0, 1)); face(m, [(*a, 5.4) for a in q], "#d5d8d6", (0, 0, -1))
    for a, b in zip(q, q[1:] + q[:1]): d_ = ((b[1] - a[1]), -(b[0] - a[0])); face(m, [(*a, 5.4), (*b, 5.4), (*b, 5.6), (*a, 5.6)], "#8f9494", (d_[0], d_[1], 0)); [(tronco(m, (*c, 0), (*c, 5.4), .14, .14, "#e3e5e2", 8), circ(*c, .2)) for c in [(a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t) for t in (0, .5)]]
    for x, y, a, t in ((-3, 4.0, 0, "#2c3f6a"), (1.6, 4.6, 90, "#f3f2ee"), (3.0, 4.6, 270, "#f3f2ee"), (8.6, 3.4, 0, "#f3f2ee"), (-9, 9.6, 30, "#f3f2ee"), (-5.4, 3.2, 180, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("polipontapraia_predio", m, False), ("polipontapraia_detalhes", p, True), ("polipontapraia_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    # Copas da praça, nos trechos verdes do satélite.
    A = [(4.5, *K(-22, 7.5), "ipe"), (9.2, *K(27.5, 25.5), "inga"), (10, *K(32.6, 21.7), "jambolao"), (10, *K(39.2, 2.1), "inga"), (9, *K(-38.2, -8.8), "inga"), (8, *K(-35.5, 5), "jambolao")]
    A += [(g.uniform(7.5, 11), *K(x, y), g.choice(("inga", "jambolao", "ipe", "catappa"))) for x, y in ((-46, -20), (-44, -33), (-33, -43), (-20, -51), (-8, -60), (4, -70), (-6, -42), (40, -10), (45, -24), (46, -38), (44, -52), (38, -64), (44, 14), (26, -72), (36, -14))]
    W = lambda x, y: mundo(centro, giro, x, y); [circ(x, y, .3) for _, x, y, _ in A]
    plantar([(4014 + x, 5247 + y) for x, y in ((-50, -22), (-26, 9), (44, 30), (52, 20), (51, -80), (30, -86))], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A])
    salvar("policlinica-ponta-da-praia", id_cartografia="301", titulo="Policlínica da Ponta da Praia", centro=centro, giro_graus=giro, raio_visivel=460, raio_colisao=85, distancia_lod=110, excluir_pontos=[[4018.4, 5248.1]], sem_arvores=[],
           spawn={"pos_local": [3, 10.6], "park_local": [0, 15.5], "foto_frente_local": [16, 24], "foto_frente_altura": 2.4, "foto_iso_local": [30, 32], "foto_iso_altura": 20})


def janela_grade(m, p, x, y, z, l, h, dx=1, cor="#eef0ec"):
    """Janela branca com grade, na face +Y (dx=1) ou -Y (dx=-1)."""
    a, b = sorted((y, y + .05 * dx)); c, d = sorted((y + .05 * dx, y + .1 * dx))
    cubo(m, x - l / 2, x + l / 2, a, b, z, z + h, "#46555a"); cubo(m, x - l / 2 - .14, x + l / 2 + .14, *sorted((y, y + .14 * dx)), z - .12, z, cor)
    for i in range(int(l / .32) + 1): k = x - l / 2 + i * l / int(l / .32); cubo(p, k - .025, k + .025, c, d, z, z + h, cor)
    for k in range(4): q = z + k * h / 3; cubo(p, x - l / 2, x + l / 2, c, d, q - .025, q + .025, cor)


def policlinica_embare():
    placa_policlinica("poli-embare", ["Embaré"], (158, 186, 42)); centro, giro = [2998.0, 3791.6], -54.1; m, p, v = Malha(), Malha(), Malha(); g = random.Random(288)
    VE, VC, CL = "#24493a", "#4c9a6a", "#e6e8e2"; X, Y, H = 15.0, 5.6, 3.5
    # Casa térrea comprida, verde-escura, com faixa clara e telhado de barro.
    cubo(m, -X, X, -Y, Y, 0, H, VE); ret(-X, X, -Y, Y); cubo(m, -X - .05, X + .05, -Y - .05, Y + .05, 0, .5, "#1c3a2e")
    cubo(m, -X - .8, X + .8, -Y - .8, Y + .8, H, H + .18, CL, CL); telhado(-X - .8, X + .8, -Y - .8, Y + .8, H + .18, H + 2.5, recuo=6.0, tex="telha", cor="#7d6258")
    for d in (1, -1): cubo(m, -X, X, *sorted((d * Y, d * (Y + .1))), 1.18, 1.32, CL)
    for i in range(9):
        x = -13.2 + i * 3.3
        if abs(x) > 1.5: janela_grade(m, p, x, Y, 1.4, 1.5, 1.2)
        janela_grade(m, p, x, -Y, 1.4, 1.5, 1.2, -1)
    for x in (-8.2, 5.0, 11.6): cubo(p, x - .4, x + .4, Y, Y + .4, 2.1, 2.6, "#d5d8d4"); cubo(p, x - .3, x + .3, Y + .4, Y + .42, 2.16, 2.54, "#7e8684")
    # Alpendre da entrada.
    cubo(m, -1.9, 1.9, Y, Y + 2.4, 2.9, 3.12, CL, "#a8705a"); cubo(m, -1.9, 1.9, Y, Y + 2.4, -.2, .12, "#a9a69c"); cubo(m, -.9, .9, Y, Y + .06, .12, 2.4, "#101c18"); cubo(p, -.95, .95, Y, Y + .1, 2.4, 2.5, CL)
    for x in (-1.7, 1.7): cubo(m, x - .17, x + .17, Y + 2.0, Y + 2.34, 0, 2.9, VE); cubo(m, x - .24, x + .24, Y + 1.93, Y + 2.41, 2.0, 2.12, CL); ret(x - .17, x + .17, Y + 2.0, Y + 2.34)
    # Muro baixo, pilares verdes e grade em volta do lote.
    LOTE = [(-17, -8), (-17, 13), (-12, 16.4), (12, 18.54), (17.6, 9), (17.6, -8)]; f = lambda x: 16.4 + (x + 12) * 2.5 / 28; G0, G1 = -4.2, -.2
    trechos = [(LOTE[0], LOTE[1]), (LOTE[1], LOTE[2]), (LOTE[2], (G0, f(G0))), ((G1, f(G1)), LOTE[3]), (LOTE[3], LOTE[4]), (LOTE[4], LOTE[5]), (LOTE[5], LOTE[0])]
    for a, b in trechos:
        L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = max(1, round(L / 4.6)); q = lambda s, w: (a[0] + u[0] * s - u[1] * w, a[1] + u[1] * s + u[0] * w)
        prisma_poli(m, [q(0, -.12), q(L, -.12), q(L, .12), q(0, .12)], 0, .62, "#3f7f5a", "#4c9a6a"); grade_ferro(p, a, b, .62, 1.75, "#2f6a4c", .3)
        for i in range(n + 1): c = q(L * i / n, 0); cubo(m, c[0] - .2, c[0] + .2, c[1] - .2, c[1] + .2, 0, 2.55, VC); cubo(m, c[0] - .26, c[0] + .26, c[1] - .26, c[1] + .26, 2.55, 2.66, "#3f7f5a")
        [circ(*q(L * i / round(L), 0), .5) for i in range(round(L) + 1)]
    for x in (G0, G1): y = f(x); cubo(m, x - .3, x + .3, y - .3, y + .3, 0, 3.2, VC); cubo(m, x - .38, x + .38, y - .38, y + .38, 3.2, 3.32, "#3f7f5a"); tronco(p, (x, y, 3.3), (x, y, 4.5), .05, .05, "#3f7f5a", 6)
    y = f(-2.2) + .05; painel((G0 - .4, y), (G1 + .4, y), 4.3, 5.5, "poli_embare", off=.07); cubo(m, G0 - .4, G1 + .4, y - .06, y + .06, 4.3, 5.5, "#4b7a62")
    grade_ferro(p, (G0 + .3, f(G0) - .1), (G0 + 1.0, f(G0) - 2.0), .1, 2.2, "#4c9a6a", .16); grade_ferro(p, (G1 - .3, f(G1) - .1), (G1 - 1.0, f(G1) - 2.0), .1, 2.2, "#4c9a6a", .16)
    # Caminho de cimento com piso tátil e o jardim de terra e mato.
    face(m, [(-4.0, f(-4) + 5, .05), (-.4, f(-.4) + 5, .05), (1.7, 8.0, .05), (-1.7, 8.0, .05)], "#b3aea2", (0, 0, 1)); face(m, [(-2.4, f(-2.4) + 4, .07), (-2.0, f(-2.0) + 4, .07), (.2, 8.0, .07), (-.2, 8.0, .07)], "#c9a24a", (0, 0, 1))
    cubo(m, -X - .8, X + .8, Y, Y + 1.4, -.2, .06, "#a19e94", "#aeaba0"); face(m, [(-16, 8.6, .03), (-11.5, 15.4, .03), (-5.4, 15.8, .03), (-3.2, 8.6, .03)], "#9a8058", (0, 0, 1))
    for i in range(34):
        x, y = g.choice(((g.uniform(-15, -5), g.uniform(8.2, 14)), (g.uniform(4, 19), g.uniform(8.2, 14)))); folhagem_baixa(v, x, y, g, g.uniform(.25, .75), 9, ("#6f8f3e", "#87a24c", "#4f7434"))
    # Moto parada no pátio.
    for d in (-.6, .6): [tronco(p, (4.6 + d, 9.4, .31), (4.6 + d, 9.5, .31), .3, .3, "#22262a", 14)]
    cubo(p, 4.2, 5.0, 9.33, 9.57, .4, .72, "#b8332c"); cubo(p, 3.95, 4.55, 9.35, 9.55, .74, .86, "#1c1f22"); tronco(p, (5.2, 9.45, .4), (5.0, 9.45, 1.05), .04, .04, "#8b9196", 6); cubo(p, 4.95, 5.05, 9.1, 9.8, 1.0, 1.06, "#22262a"); circ(4.6, 9.45, .6)
    # Praça Coronel Fernando Prestes: quadra de borda clara e caminhos de terra vistos no satélite.
    cubo(m, -5.2, 9.8, -44.2, -23.2, -.2, .09, "#cfd2c8", "#d9dcd2"); cubo(m, -3.0, 7.6, -42.0, -25.4, .05, .13, "#8d5a4c", "#96604f")
    for a in ((-2.6, 7.2, -41.6, -41.52), (-2.6, 7.2, -25.88, -25.8), (-2.6, 7.2, -33.74, -33.66), (-2.6, -2.52, -41.6, -25.8), (7.12, 7.2, -41.6, -25.8)): cubo(m, *a, .1, .145, "#efece2")
    for d in (-1, 1): y = -33.7 + d * 7.7; [tronco(p, (x, y, .1), (x, y, 2.2), .05, .05, "#f0f1ee", 6) for x in (.8, 3.8)]; tronco(p, (.8, y, 2.2), (3.8, y, 2.2), .05, .05, "#f0f1ee", 6); circ(.8, y, .1); circ(3.8, y, .1)
    LC = lambda x, y: ((x - 2998) * math.cos(math.radians(giro)) + (y - 3791.6) * math.sin(math.radians(giro)), -(x - 2998) * math.sin(math.radians(giro)) + (y - 3791.6) * math.cos(math.radians(giro)))
    for a, b in (((2966, 3761), (2935, 3733)), ((2964, 3778), (2940, 3797)), ((2983, 3759), (2996, 3743)), ((2981, 3784), (2984, 3806)), ((2935, 3733), (2912, 3738)), ((2935, 3733), (2940, 3710))):
        a, b = LC(*a), LC(*b); L = math.dist(a, b); n = ((b[1] - a[1]) / L * 1.2, -(b[0] - a[0]) / L * 1.2); face(m, [(a[0] - n[0], a[1] - n[1], .045), (b[0] - n[0], b[1] - n[1], .045), (b[0] + n[0], b[1] + n[1], .045), (a[0] + n[0], a[1] + n[1], .045)], "#b09078", (0, 0, 1))
    for x, y in ((2959, 3764), (2976, 3788), (2990, 3757), (2948, 3741)):
        x, y = LC(x, y); cubo(m, x - .9, x + .9, y - .22, y + .22, .4, .5, "#b9b5a8"); [cubo(m, x + s - .1, x + s + .1, y - .2, y + .2, 0, .4, "#a19d90") for s in (-.65, .65)]; circ(x, y, .7)
    for x, y, a, t in ((-1.2, 10.4, 0, "#2c3f6a"), (2.6, 9.0, 90, "#f3f2ee"), (3.6, 9.0, 270, "#f3f2ee"), (-6.4, 7.9, 0, "#f3f2ee"), (-1.6, 21.5, 0, "#f3f2ee"), (1.0, 12.4, 180, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("poliembare_predio", m, False), ("poliembare_detalhes", p, True), ("poliembare_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    # Copas da praça: posições das árvores do mapa e as manchas verdes do satélite. A do portão é a da foto.
    A = [(9.5, 3009.6, 3795.2, "inga"), (12, 2939.2, 3753.8, "inga"), (12, 2944.6, 3737.4, "jambolao"), (11, 3002.4, 3765.8, "inga"), (11, 2921.8, 3720, "jambolao"), (11, 2921.5, 3768.5, "inga"), (10, 2970.5, 3819.5, "jambolao"), (11, 2980.5, 3808, "inga"), (9, 2990, 3817, "inga"),
         (10, 2930.5, 3776.7, "inga"), (9, 2910.9, 3753.8, "ipe"), (9, 2974.1, 3742.9, "inga"), (8, 2955.5, 3796.3, "jambolao"), (11, 2951, 3726, "inga"), (10, 2962, 3730, "jambolao"), (9, 2990, 3750, "inga"), (10, 2959, 3785, "inga"), (8, 2906, 3728, "inga"), (8, 2935, 3716, "ipe"), (7, 3016, 3773, "jambolao")]
    plantar([(2885, 3712), (2905, 3702), (2972, 3718), (3011, 3752), (3027, 3790), (3014, 3818), (2985, 3822), (2968, 3823), (2928, 3787), (2900, 3752)], [(h, x, y, "fixa:" + e) for h, x, y, e in A]); [circ(*LC(x, y), .3) for _, x, y, _ in A]
    salvar("policlinica-embare", id_cartografia="288", titulo="Policlínica Embaré", centro=centro, giro_graus=giro, raio_visivel=440, raio_colisao=95, distancia_lod=110, excluir_pontos=[[2998.0, 3791.6]], sem_arvores=[],
           spawn={"pos_local": [-2.2, 20.6], "park_local": [-2, 27], "foto_frente_local": [-6, 27], "foto_frente_altura": 2.2, "foto_iso_local": [24, 34], "foto_iso_altura": 20})


def pastilha(nome, base, var, junta, n=16):
    """Pastilha quadrada que repete, com pequena variação de cor."""
    g = random.Random(nome); im = Image.new("RGB", (256, 256), junta); d = ImageDraw.Draw(im); q = 256 // n
    for j in range(n):
        for i in range(n): c = g.uniform(-var, var); d.rectangle((i * q + 1, j * q + 1, i * q + q - 2, j * q + q - 2), fill=tuple(int(v + c) for v in base))
    grava(im, nome)


def sob(m, x0, x1, y0, y1, z, cor):
    """Face de baixo de uma peça suspensa (o cubo não tem fundo)."""
    face(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], cor, (0, 0, -1))


def moto(p, x, y, cor, gi=1):
    """Scooter estacionada, de frente para a parede (eixo em Y)."""
    for d in (-.62, .62): tronco(p, (x - .06, y + d, .29), (x + .06, y + d, .29), .29, .29, "#1f2326", 12)
    cubo(p, x - .2, x + .2, y - .25, y + .75, .4, .8, cor); cubo(p, x - .22, x + .22, y - .7, y - .5, .55, 1.05, cor); cubo(p, x - .18, x + .18, y - .5, y - .25, .3, .42, cor); cubo(p, x - .14, x + .14, y - .15, y + .6, .8, .92, "#1b1e21"); cubo(p, x - .2, x + .2, y + .62, y + .95, .92, 1.22, "#7b2326")
    tronco(p, (x, y - .6 * gi, .5), (x, y - .45 * gi, 1.08), .05, .05, cor, 6); cubo(p, x - .34, x + .34, y - .48 * gi - .03, y - .48 * gi + .03, 1.06, 1.1, "#24282b"); circ(x, y, .55)


def arco(x, w, z, alto, n=14):
    """Pontos do arco abatido, da esquerda para a direita."""
    return [(x - w / 2 * math.cos(math.pi * i / n), z + alto * math.sin(math.pi * i / n)) for i in range(n + 1)]


def vao_em_arco(m, x, w, z0, z, alto, y, cor):
    """Folha plana com topo em arco, virada para +Y."""
    P = arco(x, w, z, alto)
    for a, b in zip(P, P[1:]): face(m, [(a[0], y, z0), (b[0], y, z0), (b[0], y, b[1]), (a[0], y, a[1])], cor, (0, 1, 0))


def policlinica_conselheiro():
    placa_policlinica("poli-conselheiro", ["Conselheiro", "Nébias"], (140, 184, 52)); pastilha("poli-agua", (92, 168, 146), 7, (190, 216, 206)); centro, giro = [1834.3, 2545.9], 95.0; m, p = Malha(), Malha(); g = random.Random(287)
    X, F, H = 5.7, -28.0, 6.2
    cubo(m, -X, X, F, 0, 0, H, BRANCO, TELHA); ret(-X, X, F, 0); painel((-X, 0), (X, 0), 0, H, "poli_agua", u=5.7, v=3.1, off=.03)
    for s in (-1, 1): cubo(m, s * X - .1, s * X + .1, F, 0, H, H + .3, BRANCO)
    # Portões laterais brancos com moldura de pastilha.
    for a, b in ((-7.6, -X), (X, 7.6)):
        painel((a, 0), (b, 0), 0, 3.0, "poli_agua", u=.95, v=1.5, off=.02); cubo(m, a, b, -.25, 0, 0, 3.0, BRANCO); ret(a, b, -.25, 0); c = (a + b) / 2 + (.12 if a < 0 else .12)
        cubo(m, c - .62, c + .62, .02, .06, .02, 2.62, "#f1f3f1"); cubo(p, c - .02, c + .02, .06, .075, .02, 2.62, "#cdd2cf"); cubo(p, c + .42, c + .52, .06, .12, 1.15, 1.3, "#6b7272"); cubo(p, c - .62, c + .62, .06, .075, 1.9, 1.93, "#cdd2cf")
    # Porta de vidro com a barra verde e o recorte da recepção.
    cubo(m, -1.75, 1.75, .02, .07, 0, 2.95, "#d9dddb"); cubo(m, -1.66, -.03, .07, .09, .02, 2.86, "#39474a"); cubo(m, .03, 1.66, .07, .09, .02, 2.86, "#39474a"); cubo(p, -1.66, 1.66, .09, .11, 1.32, 1.42, "#4fa843")
    for x in (-.85, .85): cubo(p, x - .3, x + .3, .09, .1, 2.0, 2.16, "#7fc0a6"); cubo(p, x - .1, x + .1, .09, .1, 2.2, 2.44, "#c9a184")
    for x in (-.14, .14): cubo(p, x - .02, x + .02, .1, .17, 1.05, 1.75, "#e7eae8")
    painel((-2.45, 0), (2.05, 0), 3.75, 5.05, "poli_conselheiro", off=.17); cubo(m, -2.55, 1.95, .04, .16, 3.62, 5.0, "#2e6b4a")
    cubo(p, -4.9, -4.72, .03, .34, 3.75, 3.88, "#f0f1ef"); cubo(p, -.1, .1, .03, .1, 5.45, 5.6, "#f0f1ef")
    # Pátio de concreto claro com as vagas marcadas.
    cubo(m, -7.8, 7.8, 0, 7.2, -.2, .05, "#c3c2bb", "#d3d2cb"); AM = "#e0ab3a"
    for x in (-7.4, -4.9, -2.3): face(m, [(x - .06, 1.6, .07), (x + .06, 1.6, .07), (x + .06, 6.6, .07), (x - .06, 6.6, .07)], AM, (0, 0, 1))
    face(m, [(-7.4, 1.54, .07), (7.4, 1.54, .07), (7.4, 1.66, .07), (-7.4, 1.66, .07)], AM, (0, 0, 1))
    for i in range(6): x = -2.0 + i * .62; face(m, [(x, 1.7, .07), (x + .14, 1.7, .07), (x + .94, 3.4, .07), (x + .8, 3.4, .07)], AM, (0, 0, 1))
    cubo(m, 2.3, 4.7, 3.0, 5.6, .05, .065, "#2f74b8"); cubo(m, 3.35, 3.55, 3.5, 4.6, .065, .075, "#f1f3f3"); cubo(m, 3.35, 4.05, 4.4, 4.6, .065, .075, "#f1f3f3"); cubo(m, 3.0, 3.2, 3.9, 5.1, .065, .075, "#f1f3f3")
    for s in (-1, 1): cubo(m, s * 7.8 - .1, s * 7.8 + .1, 0, 7.0, 0, 2.6, BRANCO); ret(s * 7.8 - .1, s * 7.8 + .1, 0, 7.0)
    for x, c in ((2.9, "#e9ebea"), (3.9, "#2a2d31"), (4.8, "#2a2d31")): moto(p, x, 1.2, c, 1)
    for x, y, a, t in ((-.6, 1.3, 180, "#f3f2ee"), (.7, 1.9, 0, "#2c3f6a"), (-3.6, 2.6, 90, "#f3f2ee"), (-2.8, 2.6, 270, "#f3f2ee"), (-5.6, 7.6, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("policonselheiro_predio", m, False), ("policonselheiro_detalhes", p, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-conselheiro-nebias", id_cartografia="287", titulo="Policlínica Conselheiro Nébias", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=45, distancia_lod=100, excluir_pontos=[[1837.9, 2544.3], [1857.0, 2548.3]], sem_arvores=[],
           spawn={"pos_local": [-1, 6.2], "park_local": [0, 12.5], "foto_frente_local": [-6, 9], "foto_frente_altura": 2.2, "foto_iso_local": [-14, 24], "foto_iso_altura": 15})


def policlinica_gonzaga():
    pastilha("poli-musgo", (44, 78, 46), 8, (186, 196, 178), 8); placa_policlinica("poli-gonzaga", ["Gonzaga"], (96, 178, 74)); centro, giro = [985.6, 3239.0], 96.0; m, p, v = Malha(), Malha(), Malha(); g = random.Random(290)
    CR, MO, PV = "#f1f0ea", "#8f8672", "#2f5b3c"; H1, H, F = 3.9, 7.4, -13.0; A, B, C, D = -7.0, 2.2, 3.7, 7.6  # corpo, pilar de pastilha, passagem de carros
    cubo(m, A, C, F, 0, 0, H, CR, "#a5715e"); ret(A, C, F, 0); cubo(m, C, D, F, 0, H1 - .1, H1 + .9, CR, "#b5b2a8"); cubo(m, D - .35, D, F, 0, 0, H1 - .1, CR); ret(D - .35, D, F, 0)
    # Molduras cor de barro claro nos dois níveis.
    cubo(m, A - .15, B, 0, .22, H1, H1 + .42, MO); cubo(m, A - .25, B, -.1, .3, H, H + .4, MO); cubo(m, C, D + .1, 0, .22, H1 + .55, H1 + .95, MO); cubo(m, A - .25, A, F, .3, H, H + .4, MO)
    [sob(m, A - .25, B, 0, .3, z, "#7b7361") for z in (H1, H)]; sob(m, C, D + .1, 0, .22, H1 + .55, "#7b7361"); cubo(m, B, C, 0, .35, 0, H + .5, PV); painel((B, .35), (C, .35), 0, H + .5, "poli_musgo", u=.75, v=4.0, off=.02); cubo(m, B - .08, C + .08, 0, .45, H1, H1 + .22, "#274c33"); ret(B, C, 0, .35)
    # Passagem em arco: a parede cheia acima da curva, chão de paralelepípedo e fundo do pátio.
    P = arco((C + D - .35) / 2, D - .35 - C, 2.3, 1.1)
    for a, b in zip(P, P[1:]): face(m, [(a[0], .02, a[1]), (b[0], .02, b[1]), (b[0], .02, H1), (a[0], .02, H1)], CR, (0, 1, 0)); face(m, [(a[0], .02, a[1]), (b[0], .02, b[1]), (b[0], -.6, b[1]), (a[0], -.6, a[1])], "#d5d3ca", (0, 0, -1))
    cubo(m, C, D, -26, 4.2, -.2, .06, "#7c7a74", "#8d8b84"); cubo(p, C + 1.2, C + 2.2, -4.2, -3.9, H1 - .2, H1 - .11, "#fffbe4")
    # Quintal dos fundos com uma edícula.
    cubo(m, A, C, -26, F, -.2, .04, "#97948b", "#a7a49b"); cubo(m, A, 2.0, -25.5, -19.5, 0, 3.0, CR, "#a5715e"); ret(A, 2.0, -25.5, -19.5)
    for x in (-5, -2, 1): janela_grade(m, p, x, -19.5, 1.0, 1.3, 1.1)
    # Vidraça em arco, porta de madeira entalhada e a janela de venezianas do andar de cima.
    vao_em_arco(m, -3.9, 4.5, .55, 2.0, .95, .03, "#8a8678"); vao_em_arco(m, -3.9, 4.3, .6, 2.0, .86, .05, "#2c3636")
    for x in (-5.2, -3.9, -2.6): cubo(p, x - .045, x + .045, .05, .08, .6, 2.6, "#5d4a39")
    cubo(m, -.35, 1.75, .02, .1, .55, 3.25, "#5a3122"); cubo(m, .1, 1.3, .1, .15, .55, 2.95, "#6e3d2a")
    for z, h in ((.75, .7), (1.6, .45), (2.2, .55)): cubo(p, .3, 1.1, .15, .18, z, z + h, "#824a33")
    for x in (-.18, 1.52): cubo(p, x - .1, x + .1, .1, .12, .7, 3.1, "#7a4530")
    painel((.35, .02), (1.35, .02), 3.38, 3.7, "poli_gonzaga", off=.06)
    vao_em_arco(m, .2, 2.9, 4.95, 5.95, .75, .03, "#e9e9e4"); vao_em_arco(m, .2, 1.3, 5.05, 5.95, .6, .06, "#3c484b")
    for s in (-1, 1): [cubo(p, .2 + s * 1.05 - .34, .2 + s * 1.05 + .34, .04, .08, 5.05 + k * .11, 5.11 + k * .11, "#cfcfc8") for k in range(10)]
    for i in range(5): [tronco(p, (-.4 + i * .3, .09, 5.05), (-.4 + (i + d) * .3, .09, 5.5), .015, .015, "#f3f3ef", 4) for d in (-1, 1) if 0 <= i + d <= 4]; [tronco(p, (-.4 + i * .3, .09, 5.5), (-.4 + (i + d) * .3, .09, 5.95), .015, .015, "#f3f3ef", 4) for d in (-1, 1) if 0 <= i + d <= 4]
    cubo(m, -.9, 1.5, .02, .16, 4.85, 4.95, CR); painel((-6.3, 0), (-1.7, 0), 5.0, 6.25, "poli_gonzaga", off=.16); cubo(m, -6.35, -1.75, .03, .15, 4.9, 6.2, "#2e6b4a")
    # Marquise de vidro sobre a porta.
    face(m, [(-6.0, .1, 3.75), (2.1, .1, 3.75), (2.1, 1.7, 3.45), (-6.0, 1.7, 3.45)], "#c4d2d2", (0, 0, 1)); face(m, [(-6.0, .1, 3.72), (2.1, .1, 3.72), (2.1, 1.7, 3.42), (-6.0, 1.7, 3.42)], "#aebcbc", (0, 0, -1)); [tronco(p, (x, .1, 3.76), (x, 1.7, 3.46), .03, .03, "#f1f2f0", 6) for x in (-6, -3.3, -.6, 2.1)]; tronco(p, (-6, 1.7, 3.45), (2.1, 1.7, 3.45), .03, .03, "#f1f2f0", 6)
    # Patamar, escada, rampa e corrimãos verdes; canteiro na frente.
    cubo(m, A, 2.0, 0, 1.5, 0, .55, "#8d8c86", "#a3a29b"); ret(A, 2.0, 0, 1.4)
    for i in range(3): cubo(m, 2.0 + i * .32 - .05, 2.0 + (i + 1) * .32, .4, 1.5, 0, .42 - i * .14, "#8d8c86", "#a3a29b")
    prisma_poli(m, [(A, 1.5), (2.0, 1.5), (2.0, 2.7), (A, 2.7)], 0, .06, "#8d8c86", "#a3a29b"); face(m, [(A, 1.5, .55), (2.0, 1.5, .08), (2.0, 2.7, .08), (A, 2.7, .55)], "#a3a29b", (0, 0, 1)); face(m, [(A, 2.7, 0), (2.0, 2.7, 0), (2.0, 2.7, .08), (A, 2.7, .55)], "#8d8c86", (0, 1, 0))
    for y, za, zb in ((1.5, .55, .55), (2.65, .55, .08)):
        for k in (.5, .95): tronco(p, (A + .1, y, za + k), (1.9, y, zb + k), .035, .035, "#2f7a4a", 8)
        for i in range(6): x = A + .1 + i * 1.76; z = za + (zb - za) * i / 5; tronco(p, (x, y, z), (x, y, z + .95), .035, .035, "#2f7a4a", 8)
    ret(A, 2.0, 2.6, 2.72); cubo(m, A, 2.4, 2.75, 4.0, -.1, .28, "#8e8b82", "#4a3d30"); ret(A, 2.4, 2.75, 4.0)
    for i in range(26): folhagem_baixa(v, g.uniform(A + .3, 2.1), g.uniform(3.0, 3.8), g, g.uniform(.6, 1.0), 12, g.choice((("#35582c", "#4a7238", "#284722"), ("#4f7a34", "#6a9440", "#39622a"))))
    W = lambda x, y: mundo(centro, giro, x, y); a, b = W(-7.7, 3.4), W(8.4, 4.7); c = [W(-8, 2.4), W(9.5, 2.4), W(9.5, 6), W(-8, 6)]; plantar(c, [(6.5, *a, "fixa:palmeira"), (7.0, *b, "fixa:ipe")]); circ(8.4, 4.7, .3)
    for x, y, a, t in ((3.1, 2.6, 0, "#2c3f6a"), (-1.6, 5.0, 90, "#f3f2ee"), (-.7, 5.0, 270, "#f3f2ee"), (5.4, -8.0, 0, "#f3f2ee"), (5.0, 3.6, 200, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("poligonzaga_predio", m, False), ("poligonzaga_detalhes", p, True), ("poligonzaga_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-gonzaga", id_cartografia="290", titulo="Policlínica Gonzaga", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=45, distancia_lod=100, excluir_pontos=[[990.1, 3241.2], [1002.2, 3239.3], [1002.1, 3246.4]], sem_arvores=[],
           spawn={"pos_local": [3.0, 5.0], "park_local": [0, 9.5], "foto_frente_local": [5, 9], "foto_frente_altura": 2.0, "foto_iso_local": [-12, 22], "foto_iso_altura": 13})


def policlinica_vila_mathias():
    im = Image.new("RGB", (512, 192), (150, 178, 176)); d = ImageDraw.Draw(im); d.ellipse((14, 20, 166, 172), fill=(196, 206, 203), outline=(120, 142, 140), width=5); d.polygon([(66, 66), (114, 66), (114, 108), (90, 134), (66, 108)], fill=(140, 160, 158)); texto(d, (336, 66), "UNIDADE DE SAÚDE", 34, (226, 234, 232), 320); texto(d, (336, 118), "VILA MATHIAS", 54, (232, 238, 236), 330); grava(im, "poli-mathias")
    pastilha("poli-preta", (38, 38, 42), 6, (78, 78, 82)); centro, giro = [1571.4, 2097.4], 6.1; m, p = Malha(), Malha(); g = random.Random(311)
    X, F, H = 6.95, -14.0, 7.6; PR, MD, AC = "#2a2a2e", "#8a4334", "#a3a8a8"
    cubo(m, -X, X, F, -.45, 0, H - .4, BRANCO, TELHA); ret(-X, X, F, 0)
    # Moldura preta, ripado de madeira avermelhada e as duas vitrines com película listrada.
    painel((-X, 0), (-X + .8, 0), 0, H, "poli_preta", u=.4, v=3.8, off=.02); cubo(m, -X, -X + .8, -.45, 0, 0, H, PR); painel((X - 2.6, 0), (X, 0), 0, H, "poli_preta", u=1.3, v=3.8, off=.02); cubo(m, X - 2.6, X, -.45, 0, 0, H, PR); cubo(m, -X, X, -.45, .1, H - .55, H, PR); painel((X, 0), (X, F), 0, H - .4, "upa_branca", u=7, v=3.8, off=.02)
    for a, b in ((-X + .8, -2.9), (.1, X - 2.6)):
        cubo(m, a, b, -.45, -.1, 5.3, H - .55, MD); [cubo(p, a, b, -.1, -.03, 5.36 + k * .21, 5.51 + k * .21, "#9c5140") for k in range(8)]
        cubo(m, a, b, -.45, .02, 5.05, 5.3, PR); sob(m, a, b, -.45, .02, 5.05, "#1f1f22"); sob(m, a, b, -.3, -.2, 3.7, "#1f1f22"); cubo(m, a, b, -.4, -.3, .45, 5.05, "#4f6668"); cubo(m, a, b, -.45, 0, 0, .45, MD); [cubo(p, a, b, 0, .03, .05 + k * .14, .14 + k * .14, "#9c5140") for k in range(3)]
        cubo(m, a, b, -.3, -.2, 3.7, 3.86, PR); [cubo(p, a, b, -.3, -.29, .5 + k * .125, .55 + k * .125, "#8aa3a2") for k in range(25)]
        n = 3 if b - a > 3.4 else 2; [cubo(p, a + (b - a) * i / n - .03, a + (b - a) * i / n + .03, -.3, -.24, .45, 5.05, "#22262a") for i in range(n + 1)]; cubo(p, a + .5, a + 1.5, -.28, -.27, 1.75, 2.05, "#f1f1ee")
    # Pórtico metálico da entrada, com o letreiro e a porta de correr aberta.
    cubo(m, -2.9, -2.25, -.45, .3, 0, H - .2, AC); cubo(m, -.55, .1, -.45, .3, 0, H - .2, AC); cubo(m, -2.25, -.55, -.45, .3, 3.5, H - .2, "#b0b5b5"); ret(-2.9, .1, 0, .3); [cubo(p, x - .012, x + .012, .3, .31, 0 if x in (-2.25, -.55) else 3.5, H - .2, "#7f8686") for x in (-2.25, -1.4, -.55)]; cubo(p, -2.9, .1, .3, .31, 5.05, 5.08, "#7f8686")
    sob(m, -2.25, -.55, -.45, .3, 3.5, "#8b9191"); cubo(m, -2.25, -.55, -.44, -.4, 0, 3.5, "#1d2426"); cubo(m, -2.25, -1.85, -.2, -.14, 0, 3.5, "#5f787a"); cubo(m, -.95, -.55, -.2, -.14, 0, 3.5, "#5f787a"); cubo(p, -1.85, -.95, -.4, -.38, 2.5, 3.0, "#cfd8d4"); cubo(p, -2.3, -.5, .25, 1.1, 0, .03, "#33363a")
    painel((-2.95, .3), (.15, .3), 4.0, 5.16, "poli_mathias", off=.12); cubo(m, -2.7, 0, .3, .41, 4.04, 5.12, "#8fa5a4"); cubo(p, -5.9, -3.1, -.02, .02, 4.15, 4.75, "#e6d65c")
    cubo(p, X - 1.5, X - .5, .02, .06, 1.0, 1.7, "#1b1b1e"); cubo(m, -X, X, 0, 1.2, -.2, .02, "#b8b5ab")
    for x, y, a, t in ((-3.4, 1.4, 0, "#2c3f6a"), (-2.0, 1.9, 180, "#f3f2ee"), (1.4, 2.2, 90, "#f3f2ee"), (2.3, 2.2, 270, "#f3f2ee"), (5.2, 1.6, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("polimathias_predio", m, False), ("polimathias_detalhes", p, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-vila-mathias", id_cartografia="311", titulo="Policlínica Vila Mathias", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=45, distancia_lod=100, excluir_pontos=[[1572.2, 2090.5]], sem_arvores=[],
           spawn={"pos_local": [-1.4, 3.2], "park_local": [0, 6.5], "foto_frente_local": [6, 8], "foto_frente_altura": 2.0, "foto_iso_local": [10, 22], "foto_iso_altura": 13})


LUGARES = {"policlinica-conselheiro-nebias": policlinica_conselheiro, "policlinica-gonzaga": policlinica_gonzaga, "policlinica-vila-mathias": policlinica_vila_mathias, "policlinica-embare": policlinica_embare, "policlinica-ponta-da-praia": policlinica_ponta_da_praia}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
