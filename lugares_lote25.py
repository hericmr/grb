#!/usr/bin/env python3
"""Lote 23. Unidades de saúde e de assistência que faltavam.

Ambesp Nelson Teixeira: esquina da Rua Dr. Manoel Tourinho, 397, com a José Francisco Valência,
confirmada pela numeração dos vizinhos e pela foto aérea. Fundos e lateral sul são supostos.

Uso: python3 lugares_lote25.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, onibus
from lugares_lote3 import em_pe, grava, texto
from lugares_lote9 import telha_barro
from lugares_lote10 import face
from lugares_lote16 import pastilha, sob
from lugares_lote17 import corrimao
from lugares_lote18 import porta_vidro, tela
from lugares_lote24 import Ladeira
from malha_util import Malha


def brasao(d, x, y, r):
    """Escudo simplificado da Prefeitura."""
    d.polygon([(x - r, y - r), (x + r, y - r), (x + r, y + r * .3), (x, y + r), (x - r, y + r * .3)], fill=(205, 92, 48)); d.rectangle((x - r * .45, y - r * .55, x + r * .45, y - r * .1), fill=(244, 214, 120))


def ambesp():
    TV, BR, BG = (74, 138, 116), "#e6e2d9", "#ddd2c3"
    im = Image.new("RGB", (1024, 240), (230, 226, 217)); d = ImageDraw.Draw(im); K = (52, 58, 66)
    d.ellipse((556, 18, 648, 110), outline=K, width=9); d.rectangle((582, 30, 594, 98), fill=K); d.rectangle((594, 30, 632, 42), fill=K)
    for i in range(4): d.rectangle((600, 50 + i * 12, 638, 56 + i * 12), fill=K)
    texto(d, (602, 158), "FUNDAÇÃO LUSÍADA", 78, K, 730); d.line((560, 0, 560, 14), fill=(214, 209, 200)); grava(im, "nm-ambesp-frente")
    im = Image.new("RGB", (768, 384), TV); d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 26, 372, 372), 34, fill=(28, 82, 62)); d.rounded_rectangle((350, 60, 762, 300), 30, fill=(28, 82, 62))
    d.rounded_rectangle((34, 12, 360, 340), 30, fill=(246, 247, 245)); brasao(d, 197, 104, 44); texto(d, (197, 232), "Santos", 92, (38, 92, 70), 290)
    d.rounded_rectangle((374, 40, 752, 270), 26, fill=(98, 188, 64)); texto(d, (560, 86), "AMBESP", 66, (250, 252, 248), 330)
    for i, t in enumerate(("Ambulatório Médico", "de Especialidades", "Nelson Teixeira")): texto(d, (560, 146 + i * 42), t, 38, (246, 250, 242), 340)
    grava(im, "nm-ambesp-placa")
    im = Image.new("RGB", (256, 832), (232, 222, 198)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 256, 200), fill=(248, 248, 246)); brasao(d, 128, 66, 30); texto(d, (128, 142), "Santos", 66, (38, 92, 70), 210)
    d.rectangle((0, 200, 256, 292), fill=(98, 188, 64)); texto(d, (128, 230), "Ambulatório Médico", 26, (250, 252, 248), 230); texto(d, (128, 264), "de Especialidades", 26, (250, 252, 248), 230)
    t = Image.new("RGB", (520, 220), (232, 222, 198)); q = ImageDraw.Draw(t); texto(q, (260, 76), "AMBESP", 128, (32, 96, 58), 480); texto(q, (260, 172), "NELSON TEIXEIRA", 58, (32, 96, 58), 490); im.paste(t.rotate(90, expand=True), (18, 300)); grava(im, "nm-ambesp-totem")
    im = Image.new("RGB", (256, 256), (66, 66, 68)); d = ImageDraw.Draw(im)
    for i in range(16): d.rectangle((0, i * 16, 256, i * 16 + 6), fill=(104, 102, 101)); d.rectangle((0, i * 16 + 7, 256, i * 16 + 10), fill=(44, 45, 48))
    for x in (0, 128): d.rectangle((x, 0, x + 3, 256), fill=(58, 58, 60))
    grava(im, "nm-r-brise-cinza"); pastilha("nm-r-pastilha-ambesp", TV, 5, (98, 156, 136))

    centro, giro = [2216.0, 3061.6], 94.4; g = random.Random(397); m, p = Malha(), Malha()
    X0, X1, F, B, P0, S, T, H = -8.0, 8.0, 17.0, -21.0, 1.05, 4.6, 9.9, 13.6; V = F - 5.6; VD = "#4a8a74"
    # Térreo recuado, com o pátio coberto na frente.
    cubo(m, X0 + 1, X1, B, V, 0, S, BG, BG); ret(X0 + 1, X1, B, V); cubo(m, X0 + 1, X1, V, F - .2, -.3, P0, BG, "#a9a7a2")
    # Caixa de cima: telhado, lateral sul, fundos, moldura branca da lateral norte.
    cubo(m, X0 + .3, X1 - .02, B, F - 2.6, S, H - .5, BR, "#b7b5ae"); cubo(m, X0, X1, F - .25, F, T, H, BR, BR); cubo(m, X0, X1, F - 2.7, F - .2, T, H, BR, "#b7b5ae"); sob(m, X0, X1, F - 2.7, F, T, "#d7d4cc")
    for a, b, c, e in ((X0, X0 + .3, B, F - .25), (X1 - .25, X1, B, F - .25), (X0, X1, B, B + .25)): cubo(m, a, b, c, e, H - 1.1 if a == X0 and b < 0 else S, H, BR, BR)
    painel((X0, F), (X1, F), T, H, "nm_ambesp_frente", off=.02)
    # Brises: cinco vãos com montantes brancos.
    Y0, Y1 = B + .5, F - 1.7; L = (Y1 - Y0) / 5; painel((X0 + .3, Y0), (X0 + .3, Y1), S + .1, H - 1.1, "nm_r_brise_cinza", u=16, v=4, off=.03)
    cubo(m, X0, X0 + .3, F - 1.7, F, S, H, BR, BR); cubo(m, X0, X0 + .3, B, Y0, S, H, BR, BR); cubo(m, X0, X0 + .3, Y0, Y1, S - .1, S + .12, BR, BR); sob(m, X0, X0 + .3, B, F, S - .1, "#d7d4cc")
    for i in range(1, 5): cubo(m, X0 + .05, X0 + .3, Y0 + i * L - .06, Y0 + i * L + .06, S, H - 1.1, "#eceae5")
    # Parede verde quebrada em planta, com as duas janelas no trecho do fundo.
    Q = [(X0 + .3, F - .35), (1.7, F - 2.0), (4.7, F - 2.0), (X1, F - .3)]
    for a, b in zip(Q, Q[1:]):
        painel(a, b, S, T, "nm_r_pastilha_ambesp", u=abs(b[0] - a[0]) / 1.4, v=3.8, off=.02); m.quad((*a, S), (*b, S), (*b, T), (*a, T), VD)
        face(m, [(*a, S), (*b, S), (b[0], V, S), (a[0], V, S)], "#dfdcd5", (0, 0, -1))
    sob(m, X0, X0 + 1, B, V, S, "#dfdcd5")
    for z, h in ((5.3, 2.3), (8.0, 1.85)):
        cubo(m, 2.3, 4.3, F - 2.0, F - 1.93, z, z + h, "#f0f1ee")
        for i in range(2):
            for j in range(3): cubo(m, 2.38 + i * .97, 3.27 + i * .97, F - 1.93, F - 1.91, z + .07 + j * h / 3, z - .03 + (j + 1) * h / 3, "#5a6c70" if (i + j) % 3 else "#74868a")
    # Placa verde e branca presa na parede inclinada.
    a, b = Q[0], Q[1]; k = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); painel(k(.08), k(.66), 6.7, 9.3, "nm_ambesp_placa", off=.16)
    # Colunas, vidro da recepção e forro com luzes.
    for x in (-7.1, -.9): tronco(m, (x, F - .75, P0), (x, F - .75, S), .27, .27, "#f0efeb", 16); ret(x - .27, x + .27, F - 1.02, F - .48)
    cubo(m, 6.9, 7.6, F - 1.2, F - .5, P0, S, BR); ret(6.9, 7.6, F - 1.2, F - .5)
    porta_vidro(m, p, -6.4, 7.4, V + .03, P0, 3.3, 8)
    for i in range(4):
        for j in range(2): cubo(p, -5.4 + i * 3.4, -4.8 + i * 3.4, V + 1.2 + j * 2.0, V + 1.8 + j * 2.0, S - .1, S - .04, "#fffdf2"); sob(p, -5.4 + i * 3.4, -4.8 + i * 3.4, V + 1.2 + j * 2.0, V + 1.8 + j * 2.0, S - .1, "#fffdf2")
    # Escada de sete degraus com corrimãos duplos.
    n = 6; pisos = [{"borda": [[X0 + 1, V], [X1, V], [X1, F - .2], [X0 + 1, F - .2]], "z": P0, "plano": True}]
    for i in range(n):
        y, z = F - .2 + i * .34, P0 * (n - i) / (n + 1); cubo(m, -6.6, 7.4, y, y + .34, -.3, z, "#8f8f8d", "#a3a3a0"); pisos.append({"borda": [[-6.6, y], [7.4, y], [7.4, y + .34], [-6.6, y + .34]], "z": round(z, 3), "plano": True})
    yf = F - .2 + n * .34
    for x in (-6.4, -2.6, .7, 4.0, 7.2):
        for s in (-.1, .1): corrimao(p, [(x + s, F - .7, P0), (x + s, yf + .1, .05)], "#f4f5f3", .92, 1.2, .025, (.75, 1.0))
    # Rampa da lateral norte, com muro de pastilha clara e gradil branco.
    RX0, RX1, RY = -9.6, -7.9, -1.5; N = 18; h = lambda y: P0 * max(0, min(1, (y - RY) / (F - 1.6 - RY))); C = (F - 1.6 - RY) / N
    for i in range(N):
        y = RY + i * C; z = h(y + C / 2); face(m, [(RX0, y, h(y)), (RX1, y, h(y)), (RX1, y + C, h(y + C)), (RX0, y + C, h(y + C))], "#aaa8a2", (0, 0, 1))
        for x, s in ((RX0, -1), (RX1, 1)): face(m, [(x, y, -.3), (x, y + C, -.3), (x, y + C, h(y + C) + .02), (x, y, h(y) + .02)], BG, (s, 0, 0))
        pisos.append({"borda": [[RX0, y], [RX1, y], [RX1, y + C], [RX0, y + C]], "z": round(z, 3), "plano": True})
    cubo(m, RX0, X0 + 1, F - 1.6, F - .2, -.3, P0, BG, "#a9a7a2"); pisos.append({"borda": [[RX0, F - 1.6], [X0 + 1, F - 1.6], [X0 + 1, F - .2], [RX0, F - .2]], "z": P0, "plano": True})
    def gradil(a, b):
        corrimao(p, [a, b], "#f4f5f3", 1.05, 1.5, .03, (.12, 1.0)); L_ = max(abs(b[0] - a[0]), abs(b[1] - a[1])); q = int(L_ / .16)
        for i in range(1, q): x, y, z = (a[j] + (b[j] - a[j]) * i / q for j in range(3)); cubo(p, x - .012, x + .012, y - .012, y + .012, z + .12, z + 1.03, "#f4f5f3")
    gradil((RX0 + .05, RY, 0), (RX0 + .05, F - 1.6, P0)); gradil((RX0 + .05, F - 1.6, P0), (RX0 + .05, F - .25, P0)); gradil((RX0 + .05, F - .25, P0), (-6.6, F - .25, P0)); gradil((RX1 - .05, RY, 0), (RX1 - .05, V, h(V)))
    ret(RX0 - .06, RX0 + .1, RY, F - .2); ret(RX0, -6.65, F - .3, F - .18); ret(RX1 - .1, X0 + 1, RY, V)
    # Janelas altas do térreo, pilares da lateral, volume verde da cobertura e escada de marinheiro.
    for i in range(7): y = V - 2.2 - i * 4.2; cubo(m, X0 + .7, X0 + 1, y - 1.9, y - 1.5, 0, S, BG); cubo(m, X0 + .95, X0 + .99, y - .9, y + 1.1, 2.7, 3.9, "#eceee9"); cubo(m, X0 + .92, X0 + .95, y - .82, y + .05, 2.78, 3.82, "#5a6a62"); cubo(m, X0 + .92, X0 + .95, y + .15, y + 1.02, 2.78, 3.82, "#5a6a62")
    cubo(m, X0 + 2, X1 - .3, B + .3, B + 11, H - .5, H + 2.7, "#7fa793", "#a9aba6"); painel((X0 + 2, B + 11), (X1 - .3, B + 11), H - .5, H + 2.7, "nm_r_pastilha_ambesp", u=10, v=2.3, off=.02)
    for x in (-3.8, 4.2): cubo(m, x - 1.4, x + 1.4, B + 11.03, B + 11.07, H + 1.2, H + 1.8, "#4c5a56")
    for x in (1.3, 1.8): cubo(p, x - .02, x + .02, B + 11.1, B + 11.14, H - .5, H + 3.6, "#eceeec")
    for i in range(12): cubo(p, 1.3, 1.8, B + 11.1, B + 11.14, H - .2 + i * .32, H - .17 + i * .32, "#eceeec")
    for i in range(3): cubo(m, -5 + i * 4.2, -3.2 + i * 4.2, 0, 1.4, H - .5, H + .5, "#cfd1cf", "#b9bbb9")
    # Lateral sul e fundos, supostos: janelas simples em três andares.
    for z in (1.9, 6.2, 9.6):
        for i in range(8): y = 7 - i * 3.6; cubo(m, X1, X1 + .05, y - 1.0, y + 1.0, z, z + 1.3, "#eceee9"); cubo(m, X1 + .05, X1 + .07, y - .93, y - .04, z + .07, z + 1.23, "#53646a"); cubo(m, X1 + .05, X1 + .07, y + .04, y + .93, z + .07, z + 1.23, "#53646a")
        for i in range(4): x = -5 + i * 3.6; cubo(m, x - 1.0, x + 1.0, B - .05, B, z, z + 1.3, "#eceee9"); cubo(m, x - .93, x - .04, B - .07, B - .05, z + .07, z + 1.23, "#53646a"); cubo(m, x + .04, x + .93, B - .07, B - .05, z + .07, z + 1.23, "#53646a")
    # Totem, passeio largo de concreto, bicicletário e lixeira.
    cubo(m, -13.6, X1, F - .2, F + 7.2, -.25, .05, "#b9b8b1", "#c4c2ba"); cubo(m, -13.6, X0 + 1, B, F - .2, -.25, .05, "#b9b8b1", "#c4c2ba")
    for y in range(-18, 24, 3): cubo(p, -13.6, X1 if y > F + 2 else RX0, y - .015, y + .015, .05, .056, "#a3a19a")
    tx, ty = -3.4, F + 3.6; cubo(m, tx - .62, tx + .62, ty - .16, ty + .16, 0, 4.1, "#e8dec6"); cubo(m, tx - .5, tx + .74, ty - .22, ty - .02, 3.05, 4.25, "#1c523e"); painel((tx - .62, ty + .16), (tx + .62, ty + .16), .05, 4.1, "nm_ambesp_totem", off=.02); painel((tx + .62, ty - .22), (tx - .62, ty - .22), .05, 4.1, "nm_ambesp_totem", off=.02); ret(tx - .62, tx + .62, ty - .22, ty + .2)
    for i in range(6):
        y = 12.6 - i * 1.0; tronco(p, (-10.2, y, .05), (-10.2, y, .8), .025, .025, "#c9cccb", 8); tronco(p, (-10.2, y, .8), (-10.9, y, .8), .025, .025, "#c9cccb", 8); tronco(p, (-10.9, y, .8), (-10.9, y, .05), .025, .025, "#c9cccb", 8)
    for x, y, a, t in ((-4.6, F - 2.4, 0, "#2c3f6a"), (.8, F - 3.0, 90, "#f3f2ee"), (1.7, F - 3.0, 270, "#e8b0a0"), (4.8, F + 3.2, 200, "#f3f2ee"), (-9.9, F + 3.0, 180, "#4a7ab0"), (5.6, F - 2.6, 20, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k_, perto in (("ambesp_predio", m, False), ("ambesp_detalhes", p, True)): k_.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("ambesp-nelson-teixeira", id_cartografia="314", titulo="Ambulatório Nelson Teixeira (Ambesp)", centro=centro, giro_graus=giro, raio_visivel=500, raio_colisao=50, distancia_lod=120, excluir_pontos=[[2219, 3059.3], [2215.5, 3071], [2218.6, 3073.5]], sem_arvores=[], pisos=pisos,
           spawn={"pos_local": [-1.0, 22.0], "park_local": [0, 27], "foto_frente_local": [-12, 36], "foto_frente_altura": 2.4, "foto_iso_local": [-26, 42], "foto_iso_altura": 20})


def equoterapia():
    """Picadeiro coberto entre três casas amarelas, ao lado do Detran, no fim da Av. Francisco Manoel.

    A planta segue os contornos do mapa aberto e o CBERS-4A; a casa do norte só aparece nas fotos.
    """
    im = Image.new("RGB", (256, 128), (150, 66, 40)); d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(4): x, y = i * 32, j * 32; d.rounded_rectangle((x + 4, y + 4, x + 27, y + 27), 9, fill=(48, 26, 20)); d.line((x + 16, y + 3, x + 16, y + 28), fill=(150, 66, 40), width=4)
    grava(im, "nm-r-cobogo")
    im = Image.new("RGB", (640, 256), (26, 74, 150)); d = ImageDraw.Draw(im); texto(d, (320, 74), "Associação", 60, (250, 252, 250), 560); texto(d, (320, 164), "EQUOTERAPIA", 84, (250, 252, 250), 590); grava(im, "nm-equo-placa")
    centro, giro = [8.0, 1354.0], 7.8; m, p, a = Malha(), Malha(), Malha(); g = random.Random(16)
    AM, MR, MD, PR, VI = "#efbb2b", "#59382b", "#7b4a30", "#1f1a19", "#4d5c5e"; H = 3.05
    def casa(x0, x1, y0, y1, alto):
        cubo(m, x0, x1, y0, y1, 0, H, AM); cubo(m, x0 - .03, x1 + .03, y0 - .03, y1 + .03, 0, .5, MR); telha_barro(m, x0, x1, y0, y1, H, alto, .95); ret(x0, x1, y0, y1)
    casa(-21.5, -17.5, -14.0, 27.0, 1.1); casa(-21.5, 12.5, -20.5, -15.5, 1.35); casa(19.5, 27.5, -14.0, 12.0, 1.7)
    # Peças coladas nas três frentes: e = eixo da parede, f = face, s = lado para fora.
    def na(k, e0, e1, f, s, z0, z1, cor, esp, malha_=None, base=0):
        q = sorted((f + s * base, f + s * (base + esp))); cubo(malha_ or m, *((*q, e0, e1) if k == "y" else (e0, e1, *q)), z0, z1, cor)
    def cobogo(k, e0, e1, f, s):
        na(k, e0 - .06, e1 + .06, f, s, 2.3, 2.82, "#96422a", .04); A, B = ((f, e0), (f, e1)) if k == "y" else ((e0, f), (e1, f)); painel(*((B, A) if (k == "y") == (s > 0) else (A, B)), 2.35, 2.77, "nm_r_cobogo", u=(e1 - e0) / 1.0, v=1, off=.055)
    def porta(k, e, f, s, w=.95, cor=PR): na(k, e - w / 2 - .06, e + w / 2 + .06, f, s, 0, 2.22, MR, .04); na(k, e - w / 2, e + w / 2, f, s, .04, 2.15, cor, .02, None, .04)
    def janela(k, e, f, s, w=1.5):
        na(k, e - w / 2 - .06, e + w / 2 + .06, f, s, .98, 2.14, "#2a2422", .04); na(k, e - w / 2, e + w / 2, f, s, 1.04, 2.08, VI, .02, None, .04)
        for i in range(1, int(w / .16)): na(k, e - w / 2 + i * .16 - .01, e - w / 2 + i * .16 + .01, f, s, 1.0, 2.12, "#1c1817", .02, p, .08)
    # Baias dos cavalos: porta cortada ao meio, com a folha de cima aberta para o lado.
    F = -17.5; BA = [-11.6 + i * 3.7 for i in range(8)]
    for i, y in enumerate(BA):
        na("y", y - .72, y + .72, F, 1, 0, 2.25, MR, .05); na("y", y - .62, y + .62, F, 1, .05, 2.17, "#171210", .02, None, .05); na("y", y - .62, y + .62, F, 1, .05, 1.22, MD, .06, None, .05)
        for j in range(1, 6): na("y", y - .62 + j * .207 - .008, y - .62 + j * .207 + .008, F, 1, .05, 1.22, "#54301f", .012, p, .11)
        for j in range(6): na("y", y + .78 + j * .21, y + .78 + j * .21 + .15, F, 1, 1.2, 2.2, MD, .05, None, .03)
        for z in (1.32, 2.0): na("y", y + .76, y + 1.98, F, 1, z, z + .13, MD, .04, None, .08)
        face(m, [(F + .125, y + .8, 1.45), (F + .125, y + .98, 1.45), (F + .125, y + 1.95, 2.0), (F + .125, y + 1.77, 2.0)], "#6e4029", (1, 0, 0)); cobogo("y", y - .7, y + 1.9, F, 1)
    na("y", -8.6 + 7.2, -8.6 + 9.4, F, 1, 2.26, 2.3, MR, .05); painel((F, 1.55), (F, -1.55), 2.24, 3.0, "nm_equo_placa", off=.12)
    # Casa do norte (H): cobogós no alto, portas escuras e janelas. Casa do leste (C): banheiros, sala e janelas gradeadas.
    N = -15.5; [cobogo("x", x, x + 3.0, N, 1) for x in (-15.5, -10.6, -5.7, -.8, 4.1, 8.8)]
    for x in (-15.0, -8.0, -2.0, 6.2, 11.2): porta("x", x, N, 1)
    for x in (-11.6, -5.0, 2.2, 8.9): janela("x", x, N, 1)
    L = 19.5; [porta("y", y, L, -1, w) for y, w in ((-10.6, .95), (-4.6, 1.5), (-1.9, 1.5), (3.2, .95))]; [janela("y", y, L, -1) for y in (-12.6, -8.2, 1.2, 10.4)]; na("y", 5.9, 7.6, L, -1, 1.9, 2.5, "#2a2624", .05)
    for k, e, f, s in (("y", -2.7 + 5.5, L, -1), ("x", 4.4, N, 1)): na(k, e - .2, e + .2, f, s, 2.32, 2.72, "#3a2a22", .06)
    na("y", 8.7, 9.2, L, -1, .7, 1.7, "#c03024", .22); cubo(m, 18.6, 19.5, -14.0, 4.8, -.1, .16, "#b7b3a8", "#c6c2b6"); cubo(m, -17.5, -15.9, -14.0, 27, -.1, .12, "#b7b3a8", "#c6c2b6"); cubo(m, -17.5, 12.5, -15.5, -14.0, -.1, .12, "#b7b3a8", "#c6c2b6")
    # Plataforma de montar, com rampa e corrimão amarelo.
    cubo(m, 16.6, 19.5, 5.2, 8.4, 0, 1.0, AM, "#c9c5ba"); cubo(m, 16.57, 19.5, 5.17, 8.43, 0, .4, MR); cubo(m, 16.56, 16.6, 6.3, 7.3, .3, .85, "#5a4a42")
    pisos = [{"borda": [[16.6, 5.2], [19.5, 5.2], [19.5, 8.4], [16.6, 8.4]], "z": 1.0, "plano": True}]; n = 12
    for i in range(n):
        y0, y1 = 5.2 - (i + 1) * .5, 5.2 - i * .5; z0, z1 = 1 - (i + 1) / n, 1 - i / n; face(m, [(18.0, y0, z0), (19.4, y0, z0), (19.4, y1, z1), (18.0, y1, z1)], "#c2beb3", (0, 0, 1)); face(m, [(18.0, y0, -.1), (18.0, y1, -.1), (18.0, y1, z1), (18.0, y0, z0)], AM, (-1, 0, 0)); pisos.append({"borda": [[18.0, y0], [19.4, y0], [19.4, y1], [18.0, y1]], "z": round((z0 + z1) / 2, 3), "plano": True})
    corrimao(p, [(18.05, -.8, 0), (18.05, 5.2, 1.0), (16.7, 5.25, 1.0)], "#f1c232", .95, 1.5, .03); corrimao(p, [(19.4, 8.3, 1.0), (16.7, 8.3, 1.0)], "#f1c232", .95, 1.4, .03); ret(17.95, 18.12, -.8, 5.2); ret(16.6, 19.5, 8.25, 8.4); ret(16.6, 18.0, 5.15, 5.3); ret(16.55, 16.65, 5.2, 8.4)
    # Picadeiro: colunas marrons, tesouras amarelas e telha com forro escuro.
    XS = [-14.4 + i * 5.76 for i in range(6)]; W, E, C = 10.6, 5.1, 8.4; T = "#e3ab2a"; up = lambda y: C - (C - E) * abs(y) / W; lo = lambda y: 6.7 - (6.7 - E + .1) * abs(y) / W
    for x in XS:
        for s in (-1, 1):
            cubo(m, x - .16, x + .16, *sorted((s * W - .14, s * W + .14)), 0, E, "#5b342a"); cubo(m, x - .3, x + .3, *sorted((s * W - .3, s * W + .3)), 0, .28, "#a9a59a"); ret(x - .3, x + .3, *sorted((s * W - .3, s * W + .3)))
            P = [s * W * (1 - i / 5) for i in range(6)]
            tronco(m, (x, s * W, E), (x, 0, C - .1), .08, .08, T, 6); tronco(m, (x, s * W, E - .1), (x, 0, 6.7), .08, .08, T, 6)
            for i in range(1, 5): tronco(p, (x, P[i], lo(P[i])), (x, P[i], up(P[i]) - .1), .045, .045, T, 5); tronco(p, (x, P[i], lo(P[i])), (x, P[i + 1], up(P[i + 1]) - .1), .045, .045, T, 5)
        tronco(m, (x, 0, 6.7), (x, 0, C - .1), .06, .06, T, 6)
    X0, X1 = XS[0] - .8, XS[-1] + .8; V = W + .7
    for s in (-1, 1):
        for i in range(6): y = s * W * (i + .4) / 6; tronco(p, (X0, y, up(y) - .06), (X1, y, up(y) - .06), .05, .05, T, 5)
        for i in range(38):
            u, w = X0 + (X1 - X0) * i / 38, X0 + (X1 - X0) * (i + 1) / 38; q = [(u, 0, C + .06), (w, 0, C + .06), (w, s * V, up(V) + .06), (u, s * V, up(V) + .06)]; k = g.uniform(.95, 1.04)
            face(m, q, tuple(int(c * k) for c in (178, 166, 158)), (0, s * .2, 1)); face(m, [(x, y, z - .05) for x, y, z in q], (112, 80, 60) if i % 2 else (98, 68, 52), (0, 0, -1))
        cubo(m, X0, X1, *sorted((s * V, s * (V + .12))), up(V) - .12, up(V) + .08, "#cfc8bd")
    tronco(m, (X0, 0, C + .08), (X1, 0, C + .08), .14, .14, "#a08c80", 8)
    for x in (X0, X1):
        for s in (-1, 1): tronco(m, (x, 0, C), (x, s * V, up(V)), .07, .07, T, 5)
    for x in (-8.6, 0, 8.6): tronco(p, (x, 0, C - .1), (x, 0, 7.0), .015, .015, "#2a2a2a", 4); tronco(p, (x, 0, 7.0), (x, 0, 6.7), .08, .24, "#c9cccc", 10)
    # Areia do picadeiro e do pátio, com marcas de casco.
    cubo(m, -17.5, 27.5, -14.0, 17.0, -.12, .03, "#b9a88c", "#cbb99b"); cubo(m, 12.5, 19.5, -31.0, -14.0, -.12, .035, "#a9a79f", "#b5b2a8")
    for i in range(420): x, y, r_ = g.uniform(-15.5, 18), g.uniform(-13.6, 16.4), g.uniform(.12, .5); p.quad((x - r_, y - r_ * .5, .036), (x + r_, y - r_ * .4, .036), (x + r_ * .8, y + r_ * .5, .036), (x - r_ * .8, y + r_ * .4, .036), g.choice(("#bfab8b", "#d3c3a6", "#b5a184")))
    # Gradil verde ondulado, com aberturas nos cantos.
    VE = "#1f6b4c"
    def grade(x0, y0, x1, y1, n):
        for i in range(n):
            q = lambda t: (x0 + (x1 - x0) * (i + t) / n, y0 + (y1 - y0) * (i + t) / n); alt = lambda t: .95 + .28 * abs(2 * t - 1) ** 2
            for j in range(9): t = j / 8; X, Y = q(t); tronco(p, (X, Y, .03 if j % 8 == 0 else .18), (X, Y, alt(t)), .022 if j % 8 == 0 else .01, .022 if j % 8 == 0 else .01, VE, 5)
            for j in range(8): A, B = q(j / 8), q((j + 1) / 8); tronco(p, (*A, alt(j / 8)), (*B, alt((j + 1) / 8)), .02, .02, VE, 5); tronco(p, (*A, .18), (*B, .18), .015, .015, VE, 5)
        ret(min(x0, x1) - .06, max(x0, x1) + .06, min(y0, y1) - .06, max(y0, y1) + .06)
    grade(-14.4, 9.9, 14.4, 9.9, 13); grade(-14.4, -9.9, -3.0, -9.9, 5); grade(3.0, -9.9, 14.4, -9.9, 5); grade(-14.9, -9.6, -14.9, -2.0, 4); grade(-14.9, 2.0, -14.9, 9.6, 4)
    # Varas coloridas, salto, cones, tambor de volteio e cama elástica.
    def vara(q0, q1, z, cores):
        for i in range(4): A, B = ([q0[k] + (q1[k] - q0[k]) * (i + d) / 4 for k in (0, 1)] for d in (0, 1)); tronco(p, (*A, z), (*B, z), .055, .055, cores[i % 2], 8)
    for i in range(5): vara((-9.2 + i * .9, 5.4), (-8.4 + i * .9, 8.3), .09, (("#b9282a", "#f2f0ea"), ("#24508e", "#f2f0ea"))[i % 2])
    for y in (-7.6, -5.0):
        for s in (-1, 1): tronco(p, (8.0 - s * .35, y, .03), (8.0 + s * .35, y, .95), .045, .045, "#f3f1ec", 6)
    vara((8.0, -7.6), (8.0, -5.0), .5, ("#b9282a", "#f2f0ea")); vara((8.4, -7.7), (8.4, -4.9), .09, ("#e2b22c", "#2f7a48")); ret(7.6, 8.5, -7.8, -4.8)
    for x, y in ((-3, 6.8), (0, 6.8), (3, 6.8), (6, 6.8)): tronco(p, (x, y, .03), (x, y, .48), .15, .03, "#e2662a", 10)
    tronco(m, (11.0, 12.2, 1.25), (13.0, 12.2, 1.25), .42, .42, "#efc42e", 14); tronco(m, (11.0, 12.2, 1.12), (13.0, 12.2, 1.12), .425, .425, "#2454a0", 14); [tronco(p, (x, 12.2 + s * .3, 1.0), (x, 12.2 + s * .45, 0), .04, .04, "#2454a0", 6) for x in (11.2, 12.8) for s in (-1, 1)]; ret(10.9, 13.1, 11.7, 12.7)
    m.torno([(.30, .62), (.33, .62), (.33, .0)], "#24262a", 9.4, 13.4, 18); m.torno([(.27, .66), (.34, .66), (.34, .58)], "#dfe2e2", 9.4, 13.4, 18); circ(9.4, 13.4, .66)
    for i in range(7): x = -4.5 + i * .75; cubo(p, x - .22, x + .22, -14.0, -13.58, .42, .46, "#f4f5f3"); cubo(p, x - .22, x + .22, -14.04, -14.0, .46, .9, "#f4f5f3"); [cubo(p, x + u * .19 - .015, x + u * .19 + .015, -13.8 + w * .17 - .015, -13.8 + w * .17 + .015, .03, .42, "#e4e6e3") for u in (-1, 1) for w in (-1, 1)]
    # Muro de tábuas ao sul, cerca do lado do Detran e o portão.
    for i in range(3): cubo(m, -17.5, 27.5, 16.95, 17.05, .05 + i * .62, .63 + i * .62, ("#8a5a34", "#7d4f2d", "#936239")[i])
    for x in range(-17, 28, 3): cubo(m, x - .07, x + .07, 16.88, 17.12, 0, 2.0, "#5b3a22")
    ret(-17.5, 27.5, 16.9, 17.1); cubo(m, 27.3, 27.5, 12.0, 17.0, 0, 2.0, AM); ret(27.3, 27.5, 12, 17)
    for x0, x1 in ((12.5, 13.6), (18.4, 27.5)): cubo(m, x0, x1, -20.6, -20.4, 0, 1.9, AM, "#d9a724"); cubo(m, x0, x1, -20.63, -20.37, 0, .4, MR); ret(x0, x1, -20.6, -20.4)
    cubo(m, 27.3, 27.5, -20.6, -14, 0, 1.9, AM); ret(27.3, 27.5, -20.6, -14); painel((26.6, -20.6), (22.8, -20.6), .5, 1.8, "nm_equo_placa", off=.03)
    for k_, x in ((-1, 13.6), (1, 18.4)): cubo(m, x - .15, x + .15, -20.65, -20.35, 0, 2.2, MR); [cubo(p, x + (k_ > 0) * -.02, x + .02, -20.4 + i * .16, -20.38 + i * .16, .12, 1.8, "#2c4a3c") for i in range(15)]; cubo(p, x - .02, x + .02, -20.4, -18.0, .12, .17, "#2c4a3c"); cubo(p, x - .02, x + .02, -20.4, -18.0, 1.75, 1.8, "#2c4a3c"); ret(x - .1, x + .1, -20.6, -18.0)
    for n_, k_, perto in (("equo_casas", m, False), ("equo_detalhes", p, True)): k_.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("equoterapia", id_cartografia="16", titulo="Associação Equoterapia", centro=centro, giro_graus=giro, raio_visivel=500, raio_colisao=60, distancia_lod=130, excluir_pontos=[[8, 1354], [-12.6, 1361], [30.2, 1353.6], [-8.2, 1335.4]], sem_arvores=[[8, 1354, 26]], pisos=pisos,
           spawn={"pos_local": [16.0, -10.0], "park_local": [16, -26], "foto_frente_local": [17, -12], "foto_frente_altura": 2.2, "foto_iso_local": [34, -30], "foto_iso_altura": 22})


def duas_aguas(m, x0, x1, y0, y1, z, alto, ao_longo, parede, g, beiral=.7, tons=("#8f8578", "#9b9184", "#857b6f")):
    """Empenas e telhado de fibrocimento em duas águas; `ao_longo` diz o eixo da cumeeira ("x" ou "y")."""
    a0, a1, b0, b1 = (x0, x1, y0, y1) if ao_longo == "x" else (y0, y1, x0, x1); P = lambda a, b, h: (a, b, h) if ao_longo == "x" else (b, a, h); D = lambda a, b, h: P(a, b, h); c, w = (b0 + b1) / 2, (b1 - b0) / 2; k = alto / w; up = lambda b: z + alto - k * abs(b - c)
    for a, s in ((a0, -1), (a1, 1)): face(m, [P(a, b0, z), P(a, b1, z), P(a, c, z + alto)], parede, D(s, 0, 0))
    n = max(4, round((a1 - a0 + 2 * beiral) / .5))
    for s in (-1, 1):
        e = c + s * (w + beiral)
        for i in range(n):
            u, v = (a0 - beiral + (a1 - a0 + 2 * beiral) * (i + j) / n for j in (0, 1)); q = [P(u, c, up(c) + .1), P(v, c, up(c) + .1), P(v, e, up(e) + .1), P(u, e, up(e) + .1)]
            face(m, q, tons[(i * 2 + (s > 0)) % 3] if g.random() < .8 else tons[0], D(0, s * .2, 1)); face(m, [(x, y, h - .07) for x, y, h in q], "#5f564c", (0, 0, -1))
        for a in (a0 - beiral, a1 + beiral): tronco(m, P(a, c, up(c) + .03), P(a, e, up(e) + .03), .06, .06, "#6a5a4a", 5)
        for i in range(4): t = (i + .5) / 4; b = c + s * w * t; [tronco(m, P(a, b, up(b) - .02), P(a + d * beiral, b, up(b) - .02), .05, .05, "#4a3a2e", 5) for a, d in ((a0, -1), (a1, 1))]


def codevida():
    """Codevida do Jabaquara: a casa da placa e as quatro casas de baias em fila, no pé do morro.

    A fila segue os contornos do mapa aberto. As 23 baias novas, de 2024, não têm foto e ficaram de fora.
    """
    im = Image.new("RGB", (768, 420), (246, 248, 248)); d = ImageDraw.Draw(im); texto(d, (190, 120), "CODE", 150, (44, 50, 54), 330); texto(d, (528, 120), "VIDA", 150, (120, 206, 150), 330); texto(d, (384, 236), "Coordenadoria de Defesa à Vida Animal", 44, (60, 66, 70), 690); brasao(d, 262, 350, 22); texto(d, (400, 350), "Santos", 50, (110, 176, 130), 200); grava(im, "nm-codevida-placa")
    im = Image.new("RGB", (640, 200), (246, 247, 246)); d = ImageDraw.Draw(im); texto(d, (320, 40), "Secretaria de Meio Ambiente", 36, (60, 150, 100), 560); texto(d, (320, 106), "CODEVIDA", 92, (40, 140, 90), 560); texto(d, (320, 172), "Unidade móvel de castração", 34, (60, 90, 80), 560); grava(im, "nm-codevida-onibus")
    centro, giro = [-147.0, 1573.0], 135.0; g = random.Random(14); m, p, d_, v = Malha(), Malha(), Malha(), Malha(); L = Ladeira("codevida", centro, giro, -34, 40, -12, 20); CR, SU, AZ = "#e9e3d2", "#cfc7b2", "#2f64ae"
    def janela_(x0, x1, y, z0, z1, s=1, eixo="x", folhas=3, lin=2):
        q = lambda a0, a1, b0, b1, h0, h1, cor, k=m: cubo(k, *((a0, a1, *sorted((b0, b1))) if eixo == "x" else (*sorted((b0, b1)), a0, a1)), h0, h1, cor)
        q(x0, x1, y, y + s * .05, z0, z1, "#23272a"); w, h = (x1 - x0) / folhas, (z1 - z0) / lin; [q(x0 + i * w + .04, x0 + (i + 1) * w - .04, y + s * .05, y + s * .065, z0 + j * h + .04, z0 + (j + 1) * h - .04, "#7f9a94" if (i + j) % 2 else "#93aaa2") for i in range(folhas) for j in range(lin)]
    # Casa da frente: empena com a placa virada para a entrada, janelas de caixilho preto e a rampa.
    Z = .25; cubo(m, -5, 5, -4.5, 4.5, -2.2, 3.9, CR); cubo(m, -5.02, 5.02, -4.52, 4.52, -2.2, Z + .1, SU); duas_aguas(m, -5, 5, -4.5, 4.5, 3.9, 1.9, "x", CR, g); ret(-5, 5, -4.5, 4.5)
    cubo(m, -5.08, -5, -1.7, 1.9, 2.55, 4.55, "#f2f4f4"); painel((-5, -1.7), (-5, 1.9), 2.55, 4.55, "nm_codevida_placa", off=.1)
    janela_(-3.9, -1.5, -5, 1.0, 2.35, -1, "y"); janela_(-.6, .5, -5, 1.75, 2.2, -1, "y", 1, 1); janela_(1.5, 2.6, -5, 1.2, 2.2, -1, "y", 2)
    porta_x = 3.6; cubo(m, -5.06, -5, porta_x - .55, porta_x + .55, Z, 2.45, "#23272a"); cubo(m, -5.08, -5.06, porta_x - .47, porta_x + .47, Z + .05, 2.38, "#8da39c")
    for x in (-3.4, .6, 3.2): janela_(x - .8, x + .8, 4.5, 1.3, 2.4, 1)
    pisos = []; n = 10; z0 = L.z(-6, -5.2)
    for i in range(n):
        a, b = -5.4 + i * .9, -5.4 + (i + 1) * .9; h0, h1 = (z0 + (Z - z0) * min(1, max(0, i + j) / 8) for j in (0, 1)); face(m, [(-6.7, a, h0), (-5.0, a, h0), (-5.0, b, h1), (-6.7, b, h1)], "#b9b7ae", (0, 0, 1)); face(m, [(-6.7, a, -2.4), (-6.7, b, -2.4), (-6.7, b, h1), (-6.7, a, h0)], SU, (-1, 0, 0)); pisos.append({"borda": [[-6.7, a], [-5, a], [-5, b], [-6.7, b]], "z": round((h0 + h1) / 2, 3), "plano": True})
    face(m, [(-6.7, 3.6, -2.4), (-5, 3.6, -2.4), (-5, 3.6, Z), (-6.7, 3.6, Z)], SU, (0, 1, 0)); corrimao(p, [(-6.6, -5.4, z0), (-6.6, 1.8, Z), (-6.6, 3.5, Z)], "#f3f4f2", 1.0, 1.3, .03, (.12, .8, 1.0)); corrimao(p, [(-6.6, 3.5, Z), (-5.1, 3.5, Z)], "#f3f4f2", 1.0, 1.3, .03); ret(-6.7, -6.55, -5.4, 3.6); ret(-6.7, -5, 3.5, 3.65)
    # Casas das baias, cada uma no seu nível, com portão de grade e lona azul.
    for i, x in enumerate((12.2, 18.8, 25.4, 31.8)):
        b = L.z(x, 1.5) + .12; w = 2.7 if i else 3.1; cubo(m, x - w, x + w, -4.2, 3.4, b - 2.0, b + 3.0, CR); duas_aguas(m, x - w, x + w, -4.2, 3.4, b + 3.0, 1.5, "y", CR, g); ret(x - w, x + w, -4.2, 3.4)
        cubo(m, x - 1.1, x + 1.1, 3.4, 3.46, b, b + 2.35, "#1d2226"); cubo(m, x - 1.0, x + (.2 if i % 2 else 1.0), 3.46, 3.48, b + .1, b + (1.2 if i % 2 else 1.7), AZ)
        for j in range(15): u = x - 1.05 + j * .15; cubo(p, u - .012, u + .012, 3.5, 3.52, b, b + 2.35, "#8b9396")
        for j in range(6): cubo(p, x - 1.08, x + 1.08, 3.5, 3.52, b + .1 + j * .42, b + .13 + j * .42, "#8b9396")
        cubo(m, x - w - .02, x + w + .02, -4.22, 3.42, b - 2.0, b + .25, SU)
        if i == 0: cubo(m, x + 1.6, x + 2.5, 3.4, 3.7, b + 2.2, b + 2.8, "#e4e6e4"); tronco(p, (x + 2.05, 3.71, b + 2.5), (x + 2.05, 3.73, b + 2.5), .22, .22, "#4a5054", 14)
        # Pátio telado entre uma casa e outra.
        if i < 3:
            u0, u1 = x + w, (18.8, 25.4, 31.8)[i] - 2.7; bb = L.z((u0 + u1) / 2, 1) + .05; cubo(m, u0, u1, -3.6, 2.6, bb - 1.6, bb, "#a5a198", "#b3afa5"); face(m, [(u0, -3.6, bb + 2.9), (u1, -3.6, bb + 2.9), (u1, 3.0, bb + 2.3), (u0, 3.0, bb + 2.3)], "#847a6e", (0, 0, 1)); face(m, [(u0, -3.6, bb + 2.85), (u1, -3.6, bb + 2.85), (u1, 3.0, bb + 2.25), (u0, 3.0, bb + 2.25)], "#5f564c", (0, 0, -1))
            tela(p, (u0, 2.6), (u1, 2.6), bb, bb + 2.3, "#9aa1a3", .14); cubo(m, u0 + .1, u1 - .3, 2.55, 2.58, bb + .2, bb + 1.3, AZ); ret(u0, u1, 2.5, 2.7)
    # Mureta de blocos com alambrado na frente da fila; pátio de terra e a entrada de concreto.
    for i in range(13):
        a, b = 8.2 + i * 2.1, 8.2 + (i + 1) * 2.1; q = Malha(); cubo(q, a, b, 5.5, 5.68, -.4, .55, "#a9a59b", "#8f8b82"); tela(q, (a, 5.6), (b, 5.6), .55, 2.5, "#a3a9aa", .15); cubo(q, a - .04, a + .04, 5.56, 5.64, .5, 2.7, "#8d9496"); junta(d_, q)
    ret(8.2, 35.5, 5.5, 5.7); L.piso(m, 8.3, 35.4, 3.4, 5.5, .05, "#b1ada2", "#8f8b82"); L.piso(m, -7, 35.5, 5.7, 13.5, .04, "#8d7a60", "#6f5f4a"); L.piso(m, -32, -6.7, -7.5, 5.7, .05, "#a7a59d", "#85837b"); L.piso(m, -6.7, 8.2, 4.5, 5.7, .05, "#a7a59d", "#85837b")
    for i in range(150): x, y, r_ = g.uniform(-6, 35), g.uniform(6, 13.2), g.uniform(.05, .22); z = L.z(x, y) + .055; cubo(p, x - r_, x + r_, y - r_ * .5, y + r_ * .5, z - .1, z, g.choice(("#7d6b53", "#9a876b", "#857257")))
    # Ônibus de castração, folhagem do morro, casinhas e potes.
    o = onibus("#f3f4f2", "#2f7a56", 8.2); bz = min(L.z(-13.5, 2.2), L.z(-21, 2.2)) + .1; junta(m, o, -17.0, 3.0, bz, 180); ret(-21.4, -12.6, 1.7, 4.3); painel((-15.4, 1.62), (-18.6, 1.62), bz + 1.0, bz + 1.62, "nm_codevida_onibus", off=.1)
    for i in range(60): x = g.uniform(-6, 36); y = g.uniform(-8.5, -5.6); folhagem_baixa(v, x, y, g, g.uniform(.8, 2.6), 16, ("#3f6a2e", "#5a8a3a", "#2f5426"))
    for i in range(9):
        x, y = g.uniform(-4, 8), g.uniform(-8, -5.8)
        for j in range(8): a = j * .8 + g.random(); c_, s_ = math.cos(a), math.sin(a); r_ = g.uniform(1.0, 1.7); h = g.uniform(3.0, 4.4); w = .26; q = [(x, y, 1.6), (x + c_ * r_ * .6 - s_ * w, y + s_ * r_ * .6 + c_ * w, h), (x + c_ * r_, y + s_ * r_, h - .5), (x + c_ * r_ * .6 + s_ * w, y + s_ * r_ * .6 - c_ * w, h)]; v.quad(*q, g.choice(("#5d9a3c", "#4b8431", "#6fae48")))
        tronco(v, (x, y, -.5), (x, y, 1.8), .13, .1, "#7d8a4a", 7)
    L.deita(d_); junta(p, d_); L.deita(v)
    for x, y in ((9.6, 4.6), (16.0, 4.7), (22.4, 4.6)): z = L.z(x, y) + .05; tronco(p, (x, y, z), (x, y, z + .09), .16, .13, "#c8372d", 10)
    for n_, k_, perto in (("codevida_casas", m, False), ("codevida_detalhes", p, True), ("codevida_mato", v, True)): k_.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("codevida", id_cartografia="14", titulo="Codevida, Coordenadoria de Defesa da Vida Animal", centro=centro, giro_graus=giro, raio_visivel=450, raio_colisao=50, distancia_lod=110, excluir_pontos=[[-147, 1573], [-155.4, 1582.7], [-159.8, 1587.1], [-165, 1591.5], [-170, 1595], [-145.5, 1558.5]], sem_arvores=[[-158, 1584, 13], [-172, 1590, 9], [-140, 1566, 13], [-128, 1556, 9], [-167.5, 1581, 8]], pisos=pisos,
           spawn={"pos_local": [-11.0, -1.5], "park_local": [-20, -4], "foto_frente_local": [-14, 0], "foto_frente_altura": 2.2, "foto_iso_local": [-20, 22], "foto_iso_altura": 18})


LUGARES = {"ambesp-nelson-teixeira": ambesp, "equoterapia": equoterapia, "codevida": codevida}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
