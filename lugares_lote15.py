#!/usr/bin/env python3
"""Lote 13. Hospital dos Estivadores e as três UPAs, pelas fotos da pessoa e da Prefeitura.

Posições pelo endereço e pelo OpenStreetMap: os pontos do CSV ficam a cerca de 1 km dos prédios.
Uso: python3 lugares_lote15.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, grade_ferro, mundo, plantar, prisma_poli
from lugares_lote3 import em_pe, grava, texto
from lugares_lote10 import face
from malha_util import Malha

BRANCO, TELHA, VIDRO = "#f0f1ef", "#b9bcb9", "#3d4a4e"


def texturas_estivadores():
    g = random.Random(345); im = Image.new("RGB", (256, 64), (30, 72, 58)); d = ImageDraw.Draw(im)
    for y in range(0, 64, 8): d.rectangle((0, y, 256, y + 3), fill=(44, 94, 76)); d.line((0, y + 7, 256, y + 7), fill=(20, 50, 41))
    for x in range(0, 256, 64): d.rectangle((x, 0, x + 3, 64), fill=(58, 110, 90))
    grava(im, "estivadores-brise")
    im = Image.new("RGB", (512, 256)); d = ImageDraw.Draw(im)
    for j in range(4):  # vidro com reflexo do céu, em quadros
        for i in range(8):
            c = g.uniform(-9, 9); a, b = (104, 128, 138), (58, 74, 80)
            for y in range(64): t = (j * 64 + y) / 255; d.line((i * 64, j * 64 + y, i * 64 + 63, j * 64 + y), fill=tuple(int(a[k] * (1 - t) + b[k] * t + c) for k in range(3)))
            d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), outline=(40, 48, 52))
    grava(im, "estivadores-vidro")
    im = Image.new("RGB", (512, 512), (240, 241, 239)); d = ImageDraw.Draw(im); V, E = (94, 178, 120), (28, 92, 84)
    d.arc((150, 20, 362, 232), 200, 340, fill=V, width=44); d.arc((150, 140, 362, 352), 20, 160, fill=V, width=44)
    d.rectangle((158, 110, 200, 262), fill=E); d.rectangle((312, 110, 354, 262), fill=E); d.rectangle((158, 166, 354, 206), fill=E)
    texto(d, (256, 440), "ESTIVADORES", 74, E, 480); grava(im, "estivadores-logo")


def hospital_estivadores():
    texturas_estivadores(); centro, giro = [1877.0, 2262.5], 93.4; m, p, v = Malha(), Malha(), Malha(); g = random.Random(346)
    X0, X1, Y0, Y1 = -25.0, 25.0, -8.6, 8.6   # torre (contorno do mapa aberto); a frente é +Y, para a avenida
    PX0, PX1, PY = -27.0, 32.5, 19.5          # bloco baixo, com a fachada de vidro
    C0, C1 = -4.0, 9.0                        # corpo das escadas e elevadores
    ZP, F0, H = 9.6, 9.75, 3.15; ZT = F0 + 9 * H + 1.1; ZC = ZT + 10.5
    # Torre branca, com nove faixas de brise verde de cada lado do corpo central.
    cubo(m, X0, X1, Y0, Y1, 0, ZT, BRANCO, TELHA); ret(X0, X1, Y0, Y1)
    for a, b in ((X0 + 2.2, C0 - .5), (C1 + .5, X1 - 1.4)):
        for i in range(9):
            z = F0 + i * H; painel((a, Y1), (b, Y1), z + .35, z + 2.35, "estivadores_brise", u=(b - a) / 4, v=1, off=.03)
    for i in range(9): z = F0 + i * H; painel((X1 - 1.4, Y0), (X0 + 2.2, Y0), z + .35, z + 2.35, "estivadores_brise", u=11, v=1, off=.03)
    for a, b, c, d in ((X0, X1, Y1 - .3, Y1), (X0, X1, Y0, Y0 + .3), (X0, X0 + .3, Y0, Y1), (X1 - .3, X1, Y0, Y1)): cubo(m, a, b, c, d, ZT, ZT + .9, BRANCO)
    cubo(m, 12, 21, -5.5, -1, ZT, ZT + 2.4, BRANCO, TELHA); cubo(m, -20, -13, -4, 2, ZT, ZT + 2.0, BRANCO, TELHA)
    # Corpo central, mais alto, com o rasgo de vidro e o letreiro.
    cubo(m, C0, C1, Y0 + 1.5, Y1 + 1.3, 0, ZC, BRANCO, TELHA)
    for a, b, c, d in ((C0, C1, Y1 + 1.0, Y1 + 1.3), (C0, C1, Y0 + 1.5, Y0 + 1.8), (C0, C0 + .3, Y0 + 1.5, Y1 + 1.3), (C1 - .3, C1, Y0 + 1.5, Y1 + 1.3)): cubo(m, a, b, c, d, ZC, ZC + .5, BRANCO)
    painel((C0 + 3.2, Y1 + 1.3), (C0 + 7.6, Y1 + 1.3), ZP, ZT - 1.4, "estivadores_vidro", u=.5, v=3, off=.03)
    painel((C0 + 2.6, Y1 + 1.3), (C0 + 9.6, Y1 + 1.3), ZT + 1.0, ZT + 8.0, "estivadores_logo", off=.04)
    for i in range(4): y = -4 + i * 2.6; cubo(m, C1, C1 + .04, y, y + .8, ZC - 2.6, ZC - 1.7, VIDRO); cubo(m, C0 - .04, C0, y, y + .8, ZC - 2.6, ZC - 1.7, VIDRO)
    # Topos da torre: três rasgos no lado da João Guerra, um no outro.
    painel((X1, 1.3), (X1, -1.3), 7.4, ZT - 1.2, "estivadores_vidro", u=.4, v=3, off=.03)
    for y in (3.4, -3.4):
        cubo(m, X1, X1 + .03, y - .3, y + .3, 8.2, ZT - 2.2, "#2b4a41")
        for i in range(9): z = F0 + i * H; cubo(m, X1, X1 + .06, y - .35, y + .35, z + 2.5, z + 3.0, "#d9dcd8")
    painel((X0, .2), (X0, 2.2), 7.4, ZT - 1.2, "estivadores_vidro", u=.3, v=3, off=.03)
    # Bloco baixo: base escura, faixa de janelas, moldura branca e a grande vidraça.
    V0, V1 = PX0 + 7.5, PX1 - 1.6
    cubo(m, PX0, PX1, Y1, PY - .6, 0, ZP, BRANCO, TELHA); ret(PX0, PX1, Y1, PY)
    cubo(m, PX0, PX1, PY - .6, PY, ZP - 1.3, ZP + .7, BRANCO); cubo(m, PX0, V0, PY - .6, PY, 0, ZP - 1.3, BRANCO); cubo(m, V1, PX1, PY - .6, PY, 0, ZP - 1.3, BRANCO); cubo(m, V0, V1, PY - .6, PY, 3.2, 3.9, BRANCO)
    painel((V0, PY - .6), (V1, PY - .6), 3.9, ZP - 1.3, "estivadores_vidro", u=(V1 - V0) / 11, v=1, off=.12)
    E0, E1 = -8.0, 4.0  # entrada recuada, debaixo da vidraça
    for a, b in ((V0, E0), (E1, V1)): cubo(m, a, b, PY - .6, PY - .15, 0, 2.3, "#47514f", "#5d6664"); cubo(m, a, b, PY - .6, PY - .4, 2.3, 3.2, "#55676b")
    for i in range(5): cubo(m, E0 + i * 2.4 + .06, E0 + i * 2.4 + 2.34, PY - .6, PY - .55, .05, 3.1, "#6b8388")
    for x in (E0, E0 + 4.8, E0 + 7.2, E1): cubo(m, x - .06, x + .06, PY - .6, PY - .5, 0, 3.2, "#d9dcdb")
    for a, b, c, d in ((PX0, PX0 + .3, Y1, PY), (PX1 - .3, PX1, Y1, PY), (X1, PX1, Y1, Y1 + .3), (PX0, X0, Y1, Y1 + .3)): cubo(m, a, b, c, d, ZP, ZP + .7, BRANCO)
    painel((PX1, 14.6), (PX1, 13.0), 1.2, 6.8, "estivadores_vidro", u=.2, v=1, off=.03)
    for i in range(30): x = PX0 + 1 + i * 2; cubo(p, x, x + .08, Y1 + .4, PY - .8, ZP, ZP + .06, "#a6aaa7")
    # Máquinas de ar-condicionado e tubos na laje.
    for i in range(6):
        for y in (11.0, 14.6): x = -8 + i * 3.1; cubo(m, x, x + 2.2, y, y + 1.8, ZP + .4, ZP + 1.9, "#cfd2cf", "#8e9491"); cubo(p, x + .2, x + 2, y + 1.8, y + 1.84, ZP + .6, ZP + 1.7, "#6b7370")
    for y in (10.2, 13.6, 17.2): tronco(p, (-9.5, y, ZP + 1.4), (10.5, y, ZP + 1.4), .22, .22, "#e3e5e2", 8)
    for x in (-9.5, 10.5): tronco(p, (x, 10.2, ZP + 1.4), (x, 17.2, ZP + 1.4), .22, .22, "#e3e5e2", 8)
    # Anexo do lado da João Guerra, com o painel verde, e a ala baixa do outro lado.
    cubo(m, X1, PX1, Y0, Y1 - 1, 0, 7.2, BRANCO, "#c4c5bf"); ret(X1, PX1, Y0, Y1); painel((PX1, 1.8), (PX1, -7.4), 1.6, 6.2, "estivadores_brise", u=2, v=2, off=.03)
    for a, b, c, d in ((X1, PX1, Y0, Y0 + .3), (PX1 - .3, PX1, Y0, Y1 - 1), (X1, PX1, Y1 - 1.3, Y1 - 1)): cubo(m, a, b, c, d, 7.2, 7.8, BRANCO)
    cubo(m, -33.5, X0, Y0, .5, 0, 7.4, BRANCO, "#dfe0dc"); cubo(m, -33.5, X0, .5, 8.0, 0, 4.4, BRANCO, "#b7a98a"); ret(-33.5, X0, Y0, 8.0)
    for y in (-7.4, -4.6, -1.8): cubo(m, -33.54, -33.5, y, y + 1.1, 5.0, 6.1, VIDRO); cubo(m, -33.54, -33.5, y, y + 1.1, 1.4, 2.5, VIDRO)
    for y in (2.2, 5.2): cubo(m, -33.54, -33.5, y, y + 1.1, 1.4, 2.6, VIDRO)
    for x in (-32, -29): cubo(m, x, x + 2.2, .5, .54, 5.6, 6.2, VIDRO); cubo(m, x + .4, x + 1.5, 8.0, 8.04, 1.4, 2.6, VIDRO)
    # Pátio da frente: piso claro, canteiros, toldo sobre a entrada e o totem.
    cubo(m, PX0, PX1, PY - .6, 23.4, -.2, .06, "#c9c4b8", "#cfcabf")
    for a, b in ((-25, -19), (8, 15), (24, 31)):
        cubo(m, a, b, 22.1, 23.2, 0, .22, "#a8a499", "#5f7f45")
        for i in range(7): folhagem_baixa(v, g.uniform(a + .4, b - .4), 22.65, g, g.uniform(.35, .6), 12, ("#4f7a34", "#6a9440", "#39622a"))
    for i in range(4):  # lona em quatro panos, presa a uma treliça
        a, b = E0 + i * 3, E0 + i * 3 + 3; c = (a + b) / 2
        for q in ([(a, PY, 3.5), (c, PY, 4.1), (c, 23.2, 3.5), (a, 23.2, 2.9)], [(c, PY, 4.1), (b, PY, 3.5), (b, 23.2, 2.9), (c, 23.2, 3.5)]): face(m, q, "#d8cba8", (0, .1, 1)); face(m, q[::-1], "#c4b795", (0, 0, -1))
    for x in (E0, (E0 + E1) / 2, E1): tronco(p, (x, 23.2, 0), (x, 23.2, 2.95), .07, .07, "#e4e5e2", 7); circ(x, 23.2, .12)
    for z in (2.6, 2.95): tronco(p, (E0, 23.2, z), (E1, 23.2, z), .04, .04, "#e4e5e2", 5)
    for i in range(16): a = E0 + i * .75; tronco(p, (a, 23.2, 2.6 if i % 2 else 2.95), (a + .75, 23.2, 2.95 if i % 2 else 2.6), .025, .025, "#e4e5e2", 4)
    cubo(p, -17.4, -15.8, 22.3, 22.6, 0, 3.6, "#f2f3f1"); cubo(p, -17.3, -15.9, 22.6, 22.63, 2.2, 3.4, "#2c7a5c"); ret(-17.4, -15.8, 22.3, 22.6)
    # Muro e grade da esquina da João Guerra.
    cubo(m, PX1, PX1 + .25, 9.2, 23.2, 0, 1.0, "#4a5351", "#5d6664"); ret(PX1, PX1 + .25, PY, 23.2); grade_ferro(p, (PX1 + .12, 9.2), (PX1 + .12, 23.2), 1.0, 1.3, "#dfe1de", .3)
    for x, y, a, t in ((-2, 20.6, 0, "#2c3f6a"), (-5.5, 21.6, 200, "#f3f2ee"), (1.8, 21.8, 90, "#f3f2ee"), (12.5, 21, 160, "#f3f2ee"), (-12, 21.4, 30, "#f3f2ee"), (20, 21.2, 250, "#f3f2ee"), (-14.2, 21.0, 120, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n, k, perto in (("estivadores_predio", m, False), ("estivadores_detalhes", p, True), ("estivadores_mato", v, True)): k.salvar(n); malha(n, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(6, -22, 22.6, "jambolao"), (6.5, 11.5, 22.6, "jambolao"), (6, 27.5, 22.6, "jambolao"), (7, -13, 22.7, "palmeira")]; [circ(x, y, .3) for _, x, y, _ in A]
    plantar([W(*q) for q in ((-34, Y0), (PX1 + .5, Y0), (PX1 + .5, 24), (-34, 24))], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A])
    salvar("complexo-hospitalar-dos-estivadores", id_cartografia="345", titulo="Hospital dos Estivadores", centro=centro, giro_graus=giro, raio_visivel=900, raio_colisao=42, distancia_lod=140, excluir_pontos=[[1877.3, 2249.4], [1863.2, 2244.1], [1874.2, 2292.4]], sem_arvores=[],
           spawn={"pos_local": [6, 21.4], "park_local": [-10, 28], "foto_frente_local": [-30, 60], "foto_frente_altura": 12, "foto_iso_local": [70, 70], "foto_iso_altura": 45})


def placas_upa():
    """Letreiros comuns às três UPAs, redesenhados a partir das fotos."""
    g = random.Random(342); im = Image.new("RGB", (256, 256), (52, 84, 88)); d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(16): c = g.uniform(-9, 9); d.rectangle((i * 16 + 1, j * 16 + 1, i * 16 + 14, j * 16 + 14), fill=tuple(int(v + c) for v in (78, 124, 126)))
    grava(im, "upa-pastilha")
    for n, b in (("upa-verde", (38, 104, 82)), ("upa-branca", (222, 224, 219))):
        im = Image.new("RGB", (256, 256), tuple(int(c * .84) for c in b)); d = ImageDraw.Draw(im)
        for j in range(16):
            for i in range(16): c = g.uniform(-5, 5); d.rectangle((i * 16 + 1, j * 16 + 1, i * 16 + 14, j * 16 + 14), fill=tuple(int(v + c) for v in b))
        grava(im, n)
    V, A, R = (30, 132, 74), (38, 62, 132), (214, 52, 44)
    im = Image.new("RGB", (512, 256), (246, 247, 246)); d = ImageDraw.Draw(im); texto(d, (175, 110), "UPA", 150, V, 300); texto(d, (400, 116), "24h", 110, A, 190); texto(d, (256, 218), "UNIDADE DE PRONTO ATENDIMENTO", 28, (70, 74, 76), 480); grava(im, "upa-24h")
    im = Image.new("RGB", (512, 256), (244, 245, 246)); d = ImageDraw.Draw(im); d.polygon([(56, 76), (136, 76), (136, 140), (96, 184), (56, 140)], fill=R); d.rectangle((84, 104, 108, 140), fill=(246, 246, 246)); d.rectangle((56, 60, 136, 72), fill=(196, 160, 70)); texto(d, (320, 128), "Santos", 92, (66, 70, 74), 320); grava(im, "upa-santos")
    im = Image.new("RGB", (512, 256), (238, 240, 246)); d = ImageDraw.Draw(im); texto(d, (150, 128), "SUS", 108, A, 250); d.rectangle((364, 60, 412, 196), fill=A); d.rectangle((320, 104, 456, 152), fill=A); grava(im, "upa-sus")


def roda(m, x, y0, y1, r):
    """Pneu com calota, eixo ao longo de Y; y1 é o lado de fora."""
    tronco(m, (x, y0, r), (x, y1, r), r, r, "#23272a", 14); s = 1 if y1 > y0 else -1
    for q, d, c in ((r, 0, "#23272a"), (r * .6, .01, "#b9bdbd")): [face(m, [(x, y1 + s * d, r)] + [(x + q * math.cos(k * math.tau / 14), y1 + s * d, r + q * math.sin(k * math.tau / 14)) for k in (i, i + 1)], c, (0, s, 0)) for i in range(14)]


def upa_zona_leste():
    placas_upa(); centro, giro = [3904.6, 4491.2], 80.2; m, p, v = Malha(), Malha(), Malha(); g = random.Random(344)
    X0, X1, Y0, YP, YF = -31.0, 31.0, -8.0, 6.4, 8.4  # fundos, parede do térreo e painel suspenso da frente (para a Afonso Pena)
    Z1, ZA, ZB, XD = 3.7, 9.0, 10.0, 9.5               # vão do térreo, topo baixo, topo alto e o degrau entre os painéis
    im = Image.new("RGB", (1024, 160), (240, 241, 239)); d = ImageDraw.Draw(im)
    for o, c in ((5, (170, 173, 173)), (0, (44, 50, 52))): texto(d, (512 + o, 80 + o), "UPA Zona Leste", 150, c, 960)
    grava(im, "upa-leste-nome")
    # Corpo: térreo e andar de cima; à direita o saguão aberto atravessa a frente.
    cubo(m, X0, X1, Y0, .5, 0, ZA, BRANCO, TELHA); ret(X0, X1, Y0, .5)
    cubo(m, X0, XD, .5, YF - .3, Z1, ZA, BRANCO, TELHA); cubo(m, XD, X1, .5, YF, Z1, ZB, BRANCO, TELHA); cubo(m, XD, X1, Y0, .5, ZA, ZB, BRANCO, TELHA)
    for a, b, c, d_, z in ((X0, XD, YF - .6, YF - .3, ZA), (X0, XD, Y0, Y0 + .3, ZA), (X0, X0 + .3, Y0, YF - .3, ZA)): cubo(m, a, b, c, d_, z, z + .5, BRANCO)
    cubo(m, X0, X1, Y0, YF, -.2, .1, "#a9a7a0", "#c9c8c2")
    cubo(m, X0, -5.0, .5, YP, .1, Z1, "#4e6f72"); ret(X0, -5.0, .5, YP)  # ala com pastilha e janelas altas
    painel((X0, YP), (-5.0, YP), .1, 2.2, "upa_pastilha", u=9, v=.75, off=.03); cubo(m, X0, -5.0, YP, YP + .1, 2.2, 2.32, "#d8dad7")
    for i in range(17): x = X0 + .4 + i * 1.5; cubo(m, x, x + 1.3, YP, YP + .05, 2.4, 3.5, "#7e9296"); cubo(p, x + .62, x + .68, YP + .05, YP + .08, 2.4, 3.5, "#e6e8e5")
    # Sala de espera com vidro inteiro.
    for i in range(6): a = -5.0 + i * 2.4; cubo(m, a + .05, a + 2.35, YP - .06, YP, .5, Z1, "#5f777c"); cubo(m, a - .05, a + .05, YP - .1, YP + .04, .1, Z1, "#e6e8e5")
    cubo(m, -5.0, XD - .1, YP - .1, YP + .05, .1, .5, "#8b9896"); ret(-5.0, XD - .1, .5, YP)
    for i in range(9): x = -4.2 + i * 1.5; cubo(p, x, x + 1.1, YP + .3, YP + .7, 0, .02, "#b5b4ae")
    # Saguão aberto: colunas, balcão, portas de vidro, e a ponta maciça com a janela pequena.
    cubo(m, 25.0, X1, .5, YF, .1, Z1, BRANCO); ret(25.0, X1, .5, YF)
    cubo(m, 25.6, 30.2, YF, YF + .04, 2.0, 3.4, "#8d8468"); [cubo(p, 25.6 + i * .92 - .03, 25.6 + i * .92 + .03, YF + .04, YF + .08, 2.0, 3.4, "#eceeea") for i in range(6)]
    for x in (XD + .4, 14.8, 20.0): tronco(m, (x, YF - 1.0, .1), (x, YF - 1.0, Z1), .28, .28, "#f3f3f0", 14); circ(x, YF - 1.0, .34)
    cubo(m, XD, 25, .5, .56, .1, Z1, "#e7e4d6"); cubo(m, 12, 15.4, .56, .62, .1, 2.6, "#6f888c"); cubo(m, 13.65, 13.75, .6, .66, .1, 2.6, "#e6e8e5"); painel((17, .56), (24.4, .56), .1, Z1, "upa_pastilha", u=2.6, v=1.2, off=.03)
    cubo(m, 17.4, 23.6, 2.0, 2.7, .1, 1.15, "#e9ebe8", "#4f8a6a"); ret(17.4, 23.6, 2.0, 2.7)
    for i in range(5): cubo(m, 10.6 + i * 2.9, 12.2 + i * 2.9, 3.4, 3.8, Z1 - .04, Z1 - .01, "#fdfbe6")
    # Letreiros da frente.
    y = YF - .3; painel((-14.5, y), (1.5, y), 5.5, 7.9, "upa_leste_nome", off=.05); painel((-21.5, y), (-17.5, y), 5.4, 7.4, "upa_24h", off=.05)
    painel((17.6, YF), (24.8, YF), 7.0, 9.6, "upa_santos", off=.05); painel((15.0, YF), (20.4, YF), 4.6, 6.7, "upa_sus", off=.05); painel((21.6, YF), (28.6, YF), 4.6, 6.7, "upa_24h", off=.05)
    cubo(m, X0 - .1, X0 + 6.5, YF - .3, YF - .1, Z1 + .4, ZA - .5, "#b9cfc4"); [cubo(p, X0 + i * .55, X0 + i * .55 + .06, YF - .1, YF - .04, Z1 + .4, ZA - .5, "#dfe9e3") for i in range(12)]
    # Laterais: faixa de janelas no andar de cima.
    for i in range(3): a = 3.8 - i * 4.2; cubo(m, X1, X1 + .05, a - 2.6, a, 6.0, 7.2, "#56666b"); [cubo(p, X1 + .05, X1 + .08, a - 2.6 + k * .65 - .03, a - 2.6 + k * .65 + .03, 6.0, 7.2, "#eceeea") for k in range(5)]
    for i in range(3): a = 5.4 - i * 4.2; cubo(m, X0 - .05, X0, a - 2.6, a, 6.0, 7.2, "#56666b")
    # Fundos para a praça: grelha de pilares e vigas, janelas em fita e pastilha no térreo.
    n = 9; L = (X1 - X0) / n
    for i in range(n + 1): x = X0 + i * L; cubo(m, max(X0, x - .3), min(X1, x + .3), Y0 - .9, Y0, 0, ZA, "#f4f5f3")
    for a, b in ((Z1 - .5, Z1 + 1.6), (ZA - 1.4, ZA + .5)): cubo(m, X0, X1, Y0 - .9, Y0, a, b, "#f4f5f3")
    for i in range(n):
        a, b = X0 + i * L + .4, X0 + (i + 1) * L - .4; cubo(m, a, b, Y0 - .05, Y0, 5.9, 7.4, "#56666b"); [cubo(p, a + (b - a) * k / 6 - .03, a + (b - a) * k / 6 + .03, Y0 - .1, Y0 - .05, 5.9, 7.4, "#eceeea") for k in range(7)]
        painel((b, Y0), (a, Y0), .1, 2.0, "upa_pastilha", u=2, v=.7, off=.03)
        if i % 3 != 1: cubo(m, a + .8, b - .8, Y0 - .05, Y0, 2.05, 3.1, "#56666b")
    ret(X0, X1, Y0 - .9, Y0)
    # Cobertura das ambulâncias, forrada de pastilha, com o bloco de acesso.
    CX0, CX1, CY = -15.0, -3.5, -19.0
    cubo(m, CX0, CX1, CY, Y0 - .9, 3.6, 5.2, "#5d8486", "#a9aca8"); cubo(m, CX0 + .4, CX1 - .4, CY + .4, Y0 - .9, 3.56, 3.6, "#f4f4f0")
    painel((CX1, CY), (CX0, CY), 3.6, 5.2, "upa_pastilha", u=4, v=.55, off=.03); painel((CX0, CY), (CX0, Y0 - .9), 3.6, 5.2, "upa_pastilha", u=4, v=.55, off=.03); painel((CX1, Y0 - .9), (CX1, CY), 3.6, 5.2, "upa_pastilha", u=4, v=.55, off=.03)
    cubo(m, CX1 - .4, CX1 + 4.2, CY + 1.2, Y0 - .9, 0, 3.6, "#5d8486", "#c4c6c1"); ret(CX1 - .4, CX1 + 4.2, CY + 1.2, Y0 - .9); painel((CX1 - .4, CY + 1.2), (CX1 - .4, Y0 - .9), 0, 3.6, "upa_pastilha", u=3.2, v=1.2, off=.03); painel((CX1 + 4.2, CY + 1.2), (CX1 - .4, CY + 1.2), 0, 3.6, "upa_pastilha", u=1.6, v=1.2, off=.03)
    cubo(m, CX1 - .46, CX1 - .4, -14.6, -12.4, .1, 2.6, "#c6d2d0"); cubo(m, CX0 + .3, CX0 + .8, CY + .3, CY + .8, 0, 3.6, "#5d8486"); ret(CX0 + .3, CX0 + .8, CY + .3, CY + .8)
    for i in range(4): cubo(m, CX0 + 1.6 + i * 2.6, CX0 + 2.8 + i * 2.6, -14.2, -13.9, 3.53, 3.56, "#fdfbe6")
    cubo(m, X0 + 9, 4, CY - 1, Y0 - .9, -.2, .05, "#b8b6ae", "#c6c4bc")
    # Ambulância parada sob a cobertura.
    ax, ay = -9.6, -14.0; cubo(m, ax - 2.6, ax + 1.4, ay - 1.0, ay + 1.0, .45, 2.65, "#f4f5f3"); cubo(m, ax + 1.4, ax + 2.6, ay - .95, ay + .95, .45, 1.45, "#f4f5f3"); face(m, [(ax + 2.0, ay - .9, 1.45), (ax + 2.0, ay + .9, 1.45), (ax + 1.4, ay + .9, 2.4), (ax + 1.4, ay - .9, 2.4)], "#2e3a40", (1, 0, .6)); ret(ax - 2.6, ax + 2.6, ay - 1, ay + 1)
    for s in (-1, 1): cubo(m, ax - 2.5, ax + 2.5, ay + s * 1.0 - .01, ay + s * 1.0 + .01, 1.05, 1.3, "#d04a2c"); [roda(m, ax + q, ay + s * .8, ay + s * 1.03, .36) for q in (-1.7, 1.7)]
    cubo(m, ax + .6, ax + 1.0, ay - .7, ay + .7, 2.65, 2.82, "#c43a30")
    # Praça redonda dos fundos: no satélite há um telhado branco no centro, um anel de passeio e copas em volta.
    qx, qy = 15.6, -56.5; K = lambda r, a: (qx + r * math.cos(a), qy + r * math.sin(a))
    for r0, r1, z, c in ((0, 21.0, .05, "#cbc7bb"), (24.5, 27.0, .05, "#cbc7bb")):
        for i in range(48): a, b = i * math.tau / 48, (i + 1) * math.tau / 48; face(m, [(*K(r0, a), z), (*K(r1, a), z), (*K(r1, b), z), (*K(r0, b), z)] if r0 else [(qx, qy, z), (*K(r1, a), z), (*K(r1, b), z)], c, (0, 0, 1))
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; w = .055; face(m, [(*K(20.8, a - w), .055), (*K(35, a - w * .6), .055), (*K(35, a + w * .6), .055), (*K(20.8, a + w), .055)], "#cbc7bb", (0, 0, 1))
    cubo(m, qx - 13.5, qx + 13.5, qy - 8, qy + 8, .05, .08, "#3f7f62", "#4b8e6d"); lin = lambda a, b, c, e: cubo(m, qx + a, qx + b, qy + c, qy + e, .08, .09, "#f4f4ee", "#f4f4ee")
    for q in (-7.4, 7.32): lin(-13, 13, q, q + .08)
    for q in (-13, -.04, 12.92): lin(q, q + .08, -7.4, 7.4)
    for s in (-1, 1):
        for i in range(12): a, b = s * math.pi / 2 - math.pi / 2 + i * math.pi / 12, s * math.pi / 2 - math.pi / 2 + (i + 1) * math.pi / 12; C = qx - s * 13; face(m, [(C + s * abs(math.sin(a - (s - 1) * math.pi / 2)) * r, qy + 5 * 0 + math.cos(a) * r, .092) for a, r in ((a, 5.0), (a, 5.08), (b, 5.08), (b, 5.0))], "#f4f4ee", (0, 0, 1))
        X = qx + s * 13.1; [tronco(m, (X, qy + q, .08), (X, qy + q, 2.1), .05, .05, "#f0f0ea", 6) for q in (-1.5, 1.5)]; tronco(m, (X, qy - 1.5, 2.1), (X, qy + 1.5, 2.1), .05, .05, "#f0f0ea", 6); [circ(X, qy + q, .1) for q in (-1.5, 1.5)]
    R = [(-11.5, 6.0), (-7, 7.4), (0, 8.2), (7, 7.4), (11.5, 6.0)]
    for (a, z0), (b, z1) in zip(R, R[1:]):
        q = [(qx - 15.5, qy + a, z0), (qx + 15.5, qy + a, z0), (qx + 15.5, qy + b, z1), (qx - 15.5, qy + b, z1)]; face(m, q, "#f3f4f2", (0, a + b, 9)); face(m, [(x, y, z - .08) for x, y, z in q[::-1]], "#c9ccc9", (0, 0, -1))
    for i in range(6):
        x = qx - 15 + i * 6
        for s in (-1, 1): tronco(m, (x, qy + s * 11, 0), (x, qy + s * 11, 6.0), .16, .16, "#dfe2df", 8); circ(x, qy + s * 11, .22)
        for (a, z0), (b, z1) in zip(R, R[1:]): tronco(m, (x, qy + a, z0 - .25), (x, qy + b, z1 - .25), .09, .09, "#dfe2df", 5)
    # Laje: caixa d'água e condensadores. Lado da rua: gramado com postes de globo.
    cubo(m, -2, 6, -6, -1, ZA, ZA + 2.0, BRANCO, TELHA)
    for i in range(7): x = -26 + i * 3; cubo(m, x, x + 1.4, -4, -3, ZA, ZA + 1.2, "#cfd2cf", "#8e9491")
    cubo(m, X1, X1 + 5.5, Y0, YF, -.2, .1, "#8f8a78", "#6f8f4c")
    for y in (-4, 5): tronco(p, (X1 + 3, y, .1), (X1 + 3, y, 3.6), .06, .05, "#2f3436", 7); cubo(p, X1 + 2.4, X1 + 3.6, y - .03, y + .03, 3.5, 3.56, "#2f3436"); circ(X1 + 3, y, .1); [cubo(p, X1 + 3 + s - .17, X1 + 3 + s + .17, y - .17, y + .17, 3.56, 3.9, "#f7f6ea") for s in (-.55, .55)]
    for i in range(16): folhagem_baixa(v, g.uniform(X1 + .8, X1 + 5), g.uniform(Y0 + .5, YF - .8), g, g.uniform(.2, .45), 9, ("#5f8a3c", "#7aa04a", "#4a7030"))
    for x, y, a, t in ((13, 7.0, 0, "#2c3f6a"), (17.5, 5.0, 200, "#f3f2ee"), (22, 5.5, 160, "#f3f2ee"), (19.4, 1.4, 0, "#f3f2ee"), (11.5, 3.2, 90, "#f3f2ee"), (4, 7.6, 30, "#f3f2ee"), (-11.5, -16.6, 180, "#f3f2ee"), (-8, -16.4, 180, "#f3f2ee"), (28, 9.6, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("upaleste_predio", m, False), ("upaleste_detalhes", p, True), ("upaleste_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(9.5, -33.2, 7.4, "imperial"), (9, -34.6, 2.5, "imperial"), (6, 34.0, 1, "ipe"), (8, -20, -17.5, "palmeira"), (7, 9, -14, "inga"), (6.5, 20, -13, "inga")]
    A += [(g.uniform(7, 10), *K(30.5 + (i % 2), i * math.tau / 12 + .13), ("inga", "jambolao", "ipe")[i % 3]) for i in range(12)]; [circ(x, y, .3) for _, x, y, _ in A]
    plantar([W(*q) for q in ((-35.5, -20), (37, -20), (37, 9.2), (-35.5, 9.2))], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A[:6]])
    plantar([W(*K(35.5, i * math.tau / 24)) for i in range(24)], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A[6:]])
    salvar("upa-zona-leste", id_cartografia="344", titulo="UPA Zona Leste", centro=centro, giro_graus=giro, raio_visivel=620, raio_colisao=95, distancia_lod=120, excluir_pontos=[[3902.8, 4462.7], [3915.7, 4478.9], [3913.3, 4489.4], [3906.7, 4500.9], [3905.1, 4479.9], [3909.9, 4518.0], [3918.2, 4520.4]], sem_arvores=[],
           spawn={"pos_local": [16, 9.6], "park_local": [0, 13], "foto_frente_local": [40, 34], "foto_frente_altura": 4, "foto_iso_local": [55, 45], "foto_iso_altura": 28})


def upa_central():
    placas_upa(); centro, giro = [594.0, 1954.0], 8.3; m, p, v = Malha(), Malha(), Malha(); g = random.Random(343); V = "#2f7a60"
    im = Image.new("RGB", (1024, 192), (236, 237, 235)); d = ImageDraw.Draw(im)
    for o, c in ((5, (158, 182, 176)), (0, (24, 138, 112))): texto(d, (512 + o, 98 + o), "UPA Central", 170, c, 980)
    grava(im, "upa-central-nome")
    im = Image.new("RGB", (256, 512), (28, 128, 74)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 256, 120), fill=(38, 74, 62)); texto(d, (128, 38), "UPA", 50, (236, 240, 236), 220); texto(d, (128, 86), "Central", 44, (236, 240, 236), 220); d.rectangle((20, 140, 236, 260), fill=(242, 244, 242)); texto(d, (128, 200), "Santos", 56, (66, 70, 74), 190)
    for i in range(5): d.line((40, 310 + i * 34, 216 - i % 2 * 40, 310 + i * 34), fill=(190, 226, 200), width=7)
    grava(im, "upa-central-totem")
    BX0, BX1, F, T, H = -15.0, 1.0, 3.0, -20.0, 11.6  # bloco alto de três andares; a frente é +Y, para a Joaquim Távora
    # Bloco alto: empena lisa na frente e grelha de concreto na lateral.
    cubo(m, BX0, BX1 - 1.6, T, F, 0, H, "#ecedea", TELHA); ret(BX0, BX1, T, F); cubo(m, BX1 - 1.6, BX1, F - 5, F, 0, H, "#ecedea", "#dfe0dc"); cubo(m, BX1 - 1.6, BX1, T, F - 5, 0, 5.4, "#ecedea", "#cfd0cb")
    for i in range(6): y = F - 5 - i * 3.6; cubo(m, BX1 - .45, BX1, y - .35, y, 5.4, H, "#e4e5e1"); cubo(m, BX1 - 1.6, BX1, y - .3, y, H - .45, H, "#e4e5e1")
    for z in (8.2, H - .45): cubo(m, BX1 - .45, BX1, T, F - 5, z, z + .45, "#e4e5e1")
    for z in (5.8, 8.9):
        for i in range(5): y = F - 5.3 - i * 3.6; cubo(m, BX1 - 1.6, BX1 - 1.55, y - 3.0, y - .3, z, z + 1.7, "#55666b"); cubo(p, BX1 - 1.55, BX1 - 1.5, y - 1.7, y - 1.63, z, z + 1.7, "#eceeea")
    cubo(m, BX1 - .02, BX1 + .03, F - 3.4, F - 2.0, 7.4, 8.2, "#55666b"); painel((BX1, F - .4), (BX1, F - 4.2), 8.5, 10.6, "upa_24h", off=.06); painel((BX1, F - .4), (BX1, F - 4.2), 10.6, H - .1, "upa_santos", off=.06)
    for a, b, c, e in ((BX0, BX1, F - .25, F), (BX0, BX0 + .25, T, F)): cubo(m, a, b, c, e, H, H + .5, "#ecedea")
    for i in range(4): cubo(m, BX0 - .04, BX0, T + 2 + i * 5, T + 4.6 + i * 5, 6.0, 7.2, "#55666b"); cubo(m, BX0 - .04, BX0, T + 2 + i * 5, T + 4.6 + i * 5, 9.1, 10.3, "#55666b")
    # Térreo: recepção envidraçada sobre um piso alto, parede verde e a ala de venezianas à direita.
    cubo(m, BX1, 16, -15, F, 0, 4.6, "#ecedea", TELHA); ret(BX1, 19.6, -15, F); cubo(m, -12, 16, F, 13.2, 0, .6, "#c9c8c1", "#d6d5ce")
    cubo(m, -12, 16, F, F + .1, .6, 4.6, V); painel((5.2, F + .1), (16, F + .1), .6, 4.6, "upa_verde", u=4, v=1.5, off=.03)
    for a in (-9.0, -2.2): cubo(m, a, a + 6.2, F + .1, F + .16, .6, 3.9, "#7f9a98"); [cubo(m, a + k * 1.55 - .04, a + k * 1.55 + .04, F + .14, F + .22, .6, 3.9, "#e8ebe8") for k in range(5)]; cubo(m, a, a + 6.2, F + .14, F + .2, 2.7, 2.8, "#3d8f6c"); cubo(p, a + 2.9, a + 3.4, F + .18, F + .2, 2.0, 2.12, "#2b4a94"); cubo(p, a + 3.09, a + 3.21, F + .18, F + .2, 1.81, 2.31, "#2b4a94")
    cubo(m, -15, -12, F, 7.0, 0, 3.4, "#ecedea", TELHA); ret(-15, -12, F, 7.0); painel((-15, 7.0), (-12, 7.0), 0, 3.0, "upa_verde", u=1, v=1, off=.03)
    cubo(m, 16, 19.6, -15, 8.4, 0, 4.2, "#d9dad4", TELHA); ret(16, 19.6, F, 8.4)
    for a, b, c, e, n in ((16.4, 19.2, 8.4, 8.46, 1), (19.6, 19.66, -1, 8.0, 0), (19.6, 19.66, -13, -3, 0)): cubo(m, a, b, c, e, .9, 3.6, "#566a5e"); [cubo(p, a, b, c + (.05 if n else .05), e + .03, .95 + i * .22, 1.05 + i * .22, "#7f9486") for i in range(12)]
    # Marquise de pastilha clara, com a abertura para o céu e as luminárias.
    MX0, MX1, MY, Z0, Z1 = -12.5, 16.8, 12.6, 4.6, 5.7; A0, A1, B0, B1 = 2.5, 9.5, 5.6, 9.2
    for a, b, c, e in ((MX0, A0, F, MY), (A1, MX1, F, MY), (A0, A1, F, B0), (A0, A1, B1, MY)): cubo(m, a, b, c, e, Z0, Z1, "#e9eae6", "#cfd0cb")
    painel((MX0, MY), (MX1, MY), Z0, Z1, "upa_branca", u=15, v=.55, off=.02); painel((MX1, MY), (MX1, F), Z0, Z1, "upa_branca", u=5, v=.55, off=.02); painel((MX0, F), (MX0, MY), Z0, Z1, "upa_branca", u=5, v=.55, off=.02)
    painel((-11.6, MY + .1), (-2.0, MY + .1), Z1 - .1, Z1 + 1.7, "upa_central_nome", off=.0); cubo(m, -11.6, -2.0, MY - .02, MY + .08, Z1 - .1, Z1 + 1.7, "#e2e4e0")
    for i in range(7):
        for j in range(2): x, y = -10.5 + i * 4.2, 5 + j * 5.6; cubo(p, x - .18, x + .18, y - .18, y + .18, Z0 - .03, Z0 - .005, "#fff7d8") if not (A0 - .3 < x < A1 + .3 and B0 - .3 < y < B1 + .3) else None
    # Escada, rampa e corrimãos.
    for i in range(3): cubo(m, 6.5, 13.5, 13.2 + i * .45, 13.65 + i * .45, 0, .45 - i * .15, "#cfcec6", "#dcdbd3")
    n = 8; RX0, RX1 = -12.0, 5.8
    for i in range(n): a = RX0 + (RX1 - RX0) * i / n; b = RX0 + (RX1 - RX0) * (i + 1) / n; z = .6 * (n - i) / n; face(m, [(a, 13.2, z), (b, 13.2, z - .6 / n), (b, 14.8, z - .6 / n), (a, 14.8, z)], "#d2cbbd", (0, 0, 1)); face(m, [(a, 14.8, 0), (b, 14.8, 0), (b, 14.8, z - .6 / n), (a, 14.8, z)], "#c08a5e", (0, 1, 0))
    def corrimao(P):
        for (a, b, z), (c, e, w) in zip(P, P[1:]):
            L = math.dist((a, b), (c, e)); k = max(1, round(L / 1.5))
            for h in (.35, .65, .95): tronco(p, (a, b, z + h), (c, e, w + h), .028, .028, "#e9ebe8", 5)
            for i in range(k + 1): x, y, q = a + (c - a) * i / k, b + (e - b) * i / k, z + (w - z) * i / k; tronco(p, (x, y, q), (x, y, q + .98), .032, .032, "#e9ebe8", 5)
    corrimao([(RX0, 14.75, .6), (RX1, 14.75, 0)]); corrimao([(RX0 + 1.5, 13.2, .6), (6.4, 13.2, .6)]); corrimao([(13.6, 13.2, .6), (15.9, 13.2, .6), (15.9, 8.6, .6)]); corrimao([(6.4, 13.2, .6), (6.4, 14.5, 0)]); corrimao([(13.6, 13.2, .6), (13.6, 14.5, 0)]); corrimao([(RX0, 7.2, .6), (RX0, 14.75, .6)])
    for a, b, c, e in ((RX0, RX1, 14.7, 14.8), (RX0 + 1.5, 6.4, 13.15, 13.25), (13.6, 15.9, 13.15, 13.25), (15.85, 15.95, 8.6, 13.2), (RX0 - .05, RX0 + .05, 7.0, 14.8)): ret(a, b, c, e)
    # Calçada, canteiro da esquina, totem e bicicletas presas à grade.
    cubo(m, 16, 20.6, 8.46, 15.2, -.1, .12, "#a8a499", "#5f7f45"); cubo(m, 17.6, 19.0, 12.0, 12.35, .1, 4.0, "#2f4a40"); painel((17.6, 12.35), (19.0, 12.35), .15, 3.95, "upa_central_totem", off=.02); painel((19.0, 12.0), (17.6, 12.0), .15, 3.95, "upa_central_totem", off=.02); ret(17.6, 19.0, 12.0, 12.35)
    for i in range(12): folhagem_baixa(v, g.uniform(16.5, 20.2), g.choice((g.uniform(9, 11.4), g.uniform(13, 14.8))), g, g.uniform(.4, 1.0), 12, ("#4f7a34", "#6a9440", "#39622a"))
    for x, c in ((-9.5, "#2c3f6a"), (-4.2, "#8a2c30"), (-2.6, "#2f8f72"), (2.6, "#33383a")):
        for q in (-.52, .52):
            for i in range(14): a, b = i * math.tau / 14, (i + 1) * math.tau / 14; tronco(p, (x + q + .33 * math.cos(a), 15.15, .34 + .33 * math.sin(a)), (x + q + .33 * math.cos(b), 15.15, .34 + .33 * math.sin(b)), .02, .02, "#23272a", 4)
        for a, b in (((-.52, .34), (-.2, .82)), ((-.2, .82), (.4, .86)), ((-.05, .32), (.4, .86)), ((-.05, .32), (-.2, .82)), ((-.05, .32), (-.52, .34)), ((.4, .98), (.52, .34)), ((-.25, .95), (-.05, .32))): tronco(p, (x + a[0], 15.15, a[1]), (x + b[0], 15.15, b[1]), .022, .022, c, 5)
        cubo(p, x - .36, x - .12, 15.08, 15.22, .95, 1.0, "#23272a"); tronco(p, (x + .4, 14.9, 1.0), (x + .4, 15.4, 1.0), .018, .018, "#23272a", 5); ret(x - .85, x + .85, 15.0, 15.3)
    # Muros do lote.
    for a, b, c, e in ((-15.3, -15, 7.0, 15), (19.4, 19.6, -20, -15), (1, 19.6, -20.2, -20)): cubo(m, a, b, c, e, 0, 2.4, "#e3e1d9", "#cfcdc4"); ret(a, b, c, e)
    for x, y, a, t in ((9.5, 11, 0, "#2c3f6a"), (-6, 9, 180, "#f3f2ee"), (-3.5, 9.4, 200, "#f3f2ee"), (3, 7.5, 60, "#f3f2ee"), (13.2, 6, 240, "#f3f2ee"), (15.2, 17, 0, "#f3f2ee"), (-13.4, 16.4, 90, "#f3f2ee"), (-12, 16.6, 270, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("upacentral_predio", m, False), ("upacentral_detalhes", p, True), ("upacentral_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); A = [(7.5, -9, 16.2, "ipe"), (4.5, 18.2, 10.2, "palmeira")]; [circ(x, y, .3) for _, x, y, _ in A]
    plantar([W(*q) for q in ((-15.3, T), (19.6, T), (20.6, 17), (-15.3, 17))], [(h, *W(x, y), "fixa:" + e) for h, x, y, e in A])
    P = lambda a, b, c, e, z, **k: {"borda": [[a, c], [b, c], [b, e], [a, e]], "z": z, **k}
    salvar("upa-central", id_cartografia="342", titulo="UPA Central", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=28, distancia_lod=110, excluir_pontos=[[600.8, 1960.0], [580.1, 1956.0], [608.8, 1942.5], [580.1, 1939.7], [598.4, 1935.6]], sem_arvores=[],
           pisos=[P(-12, 16, F, 13.2, .6)] + [P(6.5, 13.5, 13.2 + i * .45, 13.65 + i * .45, .45 - i * .15) for i in range(3)] + [P(RX0 + (RX1 - RX0) * i / n, RX0 + (RX1 - RX0) * (i + 1) / n, 13.2, 14.8, .6 * (n - i - .5) / n) for i in range(n)],
           spawn={"pos_local": [10, 16.6], "park_local": [-4, 20], "foto_frente_local": [26, 30], "foto_frente_altura": 3, "foto_iso_local": [34, 36], "foto_iso_altura": 20})


def upa_zona_noroeste():
    placas_upa(); centro, giro = [-3602.6, 1016.6], 215.0; m, p, v = Malha(), Malha(), Malha(); g = random.Random(927); W0 = "#eef0ee"
    im = Image.new("RGB", (1024, 128), (240, 241, 239)); d = ImageDraw.Draw(im)
    for o, c in ((4, (168, 176, 172)), (0, (28, 92, 64))): texto(d, (512 + o, 64 + o), "UPA Zona Noroeste", 116, c, 980)
    grava(im, "upa-noroeste-nome")
    X0, XM, X1, T, F, H = -13.0, 1.0, 15.0, -22.0, 9.0, 9.4
    # Ala da esquina: andar de cima avançado sobre a parede verde, empena lisa com as placas e duas janelas altas.
    cubo(m, X0 + 3.4, XM, T, F, 0, H, W0, TELHA); ret(X0 + 3.4, XM, T, F); cubo(m, X0, X0 + 3.4, 1.0, F, 3.5, H, W0, TELHA); painel((X0 + 3.4, 1.0), (X0 + 3.4, F), .05, 3.4, "upa_verde", u=2, v=.9, off=.03); painel((X0 + 3.4, F), (X0 + 5.0, F), .05, 3.4, "upa_verde", u=.5, v=.9, off=.03)
    painel((X0 + 1.6, F), (X0 + 8.2, F), 7.0, 9.0, "upa_santos", off=.05); painel((X0 + 1.6, F), (X0 + 8.2, F), 4.1, 6.9, "upa_24h", off=.05)
    for z0, z1 in ((.9, 3.3), (4.9, 7.6)):
        cubo(m, -1.9, .3, F, F + .04, z0, z1, "#6f8287"); [cubo(m, x - .04, x + .04, F + .02, F + .08, z0, z1, "#f1f3f1") for x in (-1.9, -.8, .3)]; [cubo(m, -1.9, .3, F + .02, F + .08, z - .04, z + .04, "#f1f3f1") for z in (z0, z0 + (z1 - z0) * .4, z0 + (z1 - z0) * .7, z1)]
    # Lado da Comandante Bulcão Viana: caixas brancas em degraus, com recuos.
    for i in range(4):
        b = 1.0 - i * 5.6; h = 8.6 - i * .25; cubo(m, X0 + .5 + i * .15, X0 + 3.4, b - 4.6, b, 3.5, h, W0, TELHA); cubo(m, X0 + 2.0, X0 + 3.4, b - 5.6, b - 4.6, 0, h - .5, "#dfe2df", TELHA)
        cubo(m, X0 + 2.2, X0 + 3.4, b - 4.6, b, 0, 3.5, "#3f6f60"); cubo(m, X0 + 2.15, X0 + 2.2, b - 4.0, b - .6, 1.7, 3.0, "#5d7176"); [cubo(p, X0 + 2.1, X0 + 2.15, y - .03, y + .03, 1.7, 3.0, "#eceeea") for y in (b - 3.2, b - 2.3, b - 1.4)]
    ret(X0 + 2.0, X0 + 3.4, T, 1.0)
    # Ala da entrada: moldura branca avançada, fundo verde com janelas em fita e o vão dos carros embaixo.
    Y1, Z0, Z1 = 12.0, 3.5, 8.8
    cubo(m, XM, X1, T, 3.0, 0, 8.4, W0, TELHA); ret(XM, X1, T, 3.0); cubo(m, XM, X1, 3.0, F, Z0, 8.4, W0, TELHA)
    cubo(m, XM, XM + .35, F, Y1, Z0, Z1, W0); cubo(m, X1 - .35, X1, F, Y1, Z0, Z1, W0); cubo(m, XM, X1, 3.0, Y1, Z1 - .3, Z1, W0, TELHA); cubo(m, XM, X1, Y1 - .35, Y1, Z1 - 1.5, Z1, W0); cubo(m, XM, X1, F, F + .5, Z0, Z0 + .25, W0)
    painel((XM + .35, F), (X1 - .35, F), Z0 + .25, Z1 - .3, "upa_verde", u=5, v=1.7, off=.03); painel((4.4, Y1), (14.4, Y1), Z1 - 1.35, Z1 - .15, "upa_noroeste_nome", off=.05)
    cubo(m, 1.9, 8.9, F + .04, F + .1, 5.3, 7.1, "#7f9296"); [cubo(m, 1.9 + i * 1.0 - .03, 1.9 + i * 1.0 + .03, F + .1, F + .15, 5.3, 7.1, "#f1f3f1") for i in range(8)]; cubo(m, 1.9, 8.9, F + .1, F + .15, 6.4, 6.46, "#f1f3f1"); cubo(m, 10.3, 11.0, F + .04, F + .1, 4.4, 7.1, "#7f9296")
    for x in (9.4, 14.65): cubo(m, x - .3, x + .3, 3.0, F + .3, 0, Z0, "#f1f2f0"); ret(x - .3, x + .3, 3.0, F + .3)
    cubo(m, 11.4, 14.35, F - .4, F + .2, 0, Z0, "#2f6a56"); painel((11.4, F + .2), (14.35, F + .2), 0, Z0, "upa_verde", u=1.1, v=1, off=.03); ret(11.4, 14.35, F - .4, F + .2)
    cubo(m, 1.4, 8.8, 3.0, 3.05, .1, 3.0, "#dfe3e0"); cubo(m, 2.2, 5.6, 3.05, 3.1, .1, 2.6, "#7f9a98"); [cubo(m, x - .04, x + .04, 3.08, 3.14, .1, 2.6, "#e8ebe8") for x in (2.2, 3.05, 3.9, 4.75, 5.6)]; cubo(m, 6.2, 8.4, 3.05, 3.1, 1.2, 2.6, "#5d7176")
    for x in (3.5, 7.5): cubo(p, x - .6, x + .6, 5.6, 5.8, Z0 - .04, Z0 - .005, "#fff7d8")
    # Laje, piso da entrada, gramado da esquina com mastros e o totem.
    cubo(m, -8, -3, -14, -9, H, H + 1.9, W0, TELHA); [cubo(m, 4 + i * 2.6, 5.5 + i * 2.6, -8, -6.9, 8.4, 9.5, "#cfd2cf", "#8e9491") for i in range(4)]
    cubo(m, XM, X1, 3.0, 15.6, -.2, .06, "#a7a69f", "#b4b3ac"); cubo(m, -17, XM, F, 13.0, -.2, .1, "#8f8a78", "#7f9a55"); cubo(m, -17, X0 + 3.4, T, F, -.2, .1, "#8f8a78", "#7f9a55"); cubo(m, -7.5, -1.5, 10.2, 11.7, 0, .16, "#dcdbd4", "#e3e2db")
    for x in (-6.6, -4.5, -2.4): tronco(p, (x, 10.95, .1), (x, 10.95, 7.6), .05, .035, "#f2f3f1", 7); circ(x, 10.95, .1)
    cubo(m, 9.9, 11.2, 12.9, 13.2, 0, 3.6, "#1f8a4a"); cubo(p, 10.05, 11.05, 13.2, 13.23, 2.3, 3.0, "#f2f4f2"); [cubo(p, 10.15, 10.95 - i % 2 * .25, 13.2, 13.23, 1.1 + i * .22, 1.17 + i * .22, "#bfe4c9") for i in range(4)]; ret(9.9, 11.2, 12.9, 13.2)
    # Grade escura sobre a mureta branca, com o canto chanfrado.
    C = [(XM, 13.0), (-14.0, 13.0), (-16.2, 11.8), (-17.0, 9.6), (-17.0, T)]
    for a, b in zip(C, C[1:]):
        L = math.dist(a, b); k = max(1, round(L / .6)); grade_ferro(p, a, b, .4, 2.0, "#2b3033", .3)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); q = (-u[1] * .11, u[0] * .11); B = [(a[0] + q[0], a[1] + q[1]), (b[0] + q[0], b[1] + q[1]), (b[0] - q[0], b[1] - q[1]), (a[0] - q[0], a[1] - q[1])]
        prisma_poli(m, B, 0, .4, "#f0f1ee", "#f5f5f2"); [circ(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k, .3) for i in range(k + 1)]
    grade_ferro(p, (XM, 13.0), (XM, F), .1, 2.3, "#2b3033", .3); ret(XM - .1, XM + .1, F, 13.0)
    for i in range(14): folhagem_baixa(v, g.uniform(-16.2, -.5), g.uniform(9.6, 10.0) if i % 2 else 12.5, g, g.uniform(.2, .4), 8, ("#5f8a3c", "#7aa04a", "#4a7030"))
    # Carro branco de serviço no vão da entrada.
    ax, ay = 5.0, 7.2; cubo(m, ax - 2.0, ax + 2.0, ay - .85, ay + .85, .35, 1.05, "#f4f5f3"); cubo(m, ax - 1.9, ax + .7, ay - .8, ay + .8, 1.05, 1.8, "#f4f5f3"); cubo(m, ax - 1.6, ax + .5, ay - .82, ay + .82, 1.15, 1.65, "#2e3a40"); face(m, [(ax + 1.25, ay - .8, 1.05), (ax + 1.25, ay + .8, 1.05), (ax + .7, ay + .8, 1.8), (ax + .7, ay - .8, 1.8)], "#2e3a40", (1, 0, .6)); ret(ax - 2, ax + 2, ay - .9, ay + .9)
    for s in (-1, 1): [roda(m, ax + q, ay + s * .68, ay + s * .88, .32) for q in (-1.25, 1.25)]
    for x, y, a, t in ((8.2, 10.6, 0, "#2c3f6a"), (2.6, 4.4, 180, "#f3f2ee"), (8.0, 13.6, 90, "#f3f2ee"), (6.6, 13.8, 270, "#f3f2ee"), (12.8, 13.6, 20, "#f3f2ee"), (3.4, 14.2, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("upanoroeste_predio", m, False), ("upanoroeste_detalhes", p, True), ("upanoroeste_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    W = lambda x, y: mundo(centro, giro, x, y); plantar([W(*q) for q in ((-17.2, T), (X1, T), (X1, 15.6), (-17.2, 15.6))], [])
    salvar("upa-zona-noroeste", id_cartografia="343", titulo="UPA Zona Noroeste", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=30, distancia_lod=110, excluir_pontos=[[-3604.2, 1027.5], [-3609.5, 1012.9], [-3615.7, 1004.4]], sem_arvores=[],
           spawn={"pos_local": [6, 14.6], "park_local": [4, 19], "foto_frente_local": [-26, 32], "foto_frente_altura": 3, "foto_iso_local": [-36, 34], "foto_iso_altura": 20})


LUGARES = {"complexo-hospitalar-dos-estivadores": hospital_estivadores, "upa-zona-leste": upa_zona_leste, "upa-central": upa_central, "upa-zona-noroeste": upa_zona_noroeste}


if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
