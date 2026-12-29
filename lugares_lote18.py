#!/usr/bin/env python3
"""Lote 16. Policlínicas Estuário e São Bento, pelas fotos da pessoa e da Prefeitura.

O Estuário fica na Av. Afonso Pena, 541, pela numeração dos vizinhos. O ponto exato da São Bento
na Rua das Pedras é suposto: é o telhado claro grande que aparece nas três cenas do CBERS-4A.

Uso: python3 lugares_lote18.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import random
import sys

from PIL import Image, ImageDraw

from lugares_lote1 import malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, grade_ferro
from lugares_lote3 import em_pe, grava, texto
from lugares_lote10 import face
from lugares_lote16 import pastilha, placa_policlinica, sob
from lugares_lote17 import corrimao, manto
from malha_util import Malha

BR = "#eef0ee"


def porta_vidro(m, p, x0, x1, y, z, h, folhas=4, barra=True):
    """Porta de correr com bandeira de vidro, caixilho branco e faixa verde."""
    cubo(m, x0 - .08, x1 + .08, y, y + .05, z, z + h, "#e9ecea"); c = (x1 - x0) / folhas; zb = z + h * .76
    for i in range(folhas):
        a, b = x0 + i * c + .05, x0 + (i + 1) * c - .05
        cubo(m, a, b, y + .05, y + .07, z + .05, zb - .05, "#3c4d51"); cubo(m, a, b, y + .05, y + .07, zb + .04, z + h - .07, "#4c5f63")
        if barra: cubo(p, a, b, y + .07, y + .085, z + 1.0, z + 1.09, "#4fa843")
    for s in (-1, 1): cubo(p, (x0 + x1) / 2 + s * .12 - .02, (x0 + x1) / 2 + s * .12 + .02, y + .07, y + .14, z + .8, z + 1.5, "#e7eae8")


def tela(p, a, b, z0, z1, cor, passo=.16):
    """Gradil de tela soldada, visto dos dois lados."""
    grade_ferro(p, a, b, z0, z1 - z0, cor, passo)
    n = max(2, round((z1 - z0) / .45))
    for i in range(1, n): z = z0 + (z1 - z0) * i / n; p.quad((*a, z), (*b, z), (*b, z + .02), (*a, z + .02), cor, 1.0)


def policlinica_estuario():
    im = Image.new("RGB", (1024, 200), (246, 247, 246)); d = ImageDraw.Draw(im)
    d.polygon([(98, 18), (158, 18), (158, 66), (128, 98), (98, 66)], fill=(196, 70, 52)); texto(d, (128, 122), "PREFEITURA DE", 24, (62, 74, 70), 210); texto(d, (128, 162), "Santos", 56, (36, 100, 84), 210)
    d.rectangle((256, 0, 838, 200), fill=(40, 74, 68)); texto(d, (520, 74), "Policlínica Estuário", 62, (246, 249, 247), 500); texto(d, (424, 146), "Saúde da Família", 40, (226, 236, 232), 310)
    d.rectangle((838, 0, 1024, 200), fill=(42, 62, 140)); d.rectangle((913, 36, 949, 164), fill=(248, 250, 252)); d.rectangle((867, 82, 995, 118), fill=(248, 250, 252)); grava(im, "poli-estuario")
    pastilha("poli-turquesa", (58, 134, 124), 9, (126, 182, 172)); pastilha("poli-branca", (232, 235, 236), 4, (198, 204, 206))
    centro, giro = [3770.8, 4328.3], 36.4; g = random.Random(289); m, p = Malha(), Malha()
    X0, X1, T, S, F, Z1, Z2 = -6.5, 3.3, -5.0, -15.0, -34.0, 4.0, 8.0; TQ, PI = "#3f8a80", "#dcdad2"
    # Térreo comprido com terraço na frente e o andar de cima recuado.
    cubo(m, X0, X1, F, T, 0, Z1, BR, PI); cubo(m, X0, X1, F, S, Z1, Z2, TQ, "#b9bdbb"); ret(X0, X1, F, T)
    painel((X0, T), (X1, T), 0, 3.1, "poli_branca", u=4.6, v=1.45, off=.02); painel((X0, T), (X1, T), 3.1, 5.2, "poli_turquesa", u=4.6, v=1.0, off=.02)
    for a, b, k in (((X1, T), (X1, F), 13.6), ((X0, F), (X0, T), 13.6)): painel(a, b, 0, 3.1, "poli_branca", u=k, v=1.45, off=.02)
    for a, b, k in (((X1, T), (X1, S), 4.7), ((X0, S), (X0, T), 4.7)): painel(a, b, 3.1, 5.2, "poli_turquesa", u=k, v=1.0, off=.02)
    for a, b, k in (((X1, S), (X1, F), 8.9), ((X0, F), (X0, S), 8.9)): painel(a, b, 3.1, Z2 + .5, "poli_turquesa", u=k, v=2.5, off=.02)
    painel((X0, S), (X1, S), Z1, Z2 + .5, "poli_turquesa", u=4.6, v=2.1, off=.02)
    for a, b in ((X0, X0 + .16), (X1 - .16, X1)): cubo(m, a, b, S, T, Z1, 5.2, TQ, "#e4e6e3"); cubo(m, a, b, F, S, Z2, Z2 + .5, TQ, "#e4e6e3")
    cubo(m, X0, X1, T - .16, T, Z1, 5.2, TQ, "#e4e6e3"); cubo(m, X0, X1, S - .16, S, Z2, Z2 + .5, TQ, "#e4e6e3"); cubo(m, X0, X1, F, F + .16, Z2, Z2 + .5, TQ, "#e4e6e3")
    for i in range(4): cubo(p, X0 + .2, X1 - .2, T - 2.4 * (i + 1) - .02, T - 2.4 * (i + 1) + .02, Z1, Z1 + .008, "#bcbab2")
    # Portas de vidro do térreo e do terraço, marquise translúcida e placa.
    porta_vidro(m, p, -2.5, 2.7, T + .03, 0, 2.85); porta_vidro(m, p, X0 + 1.0, X1 - 1.0, S + .03, Z1 + .02, 3.0, 6, False)
    cubo(m, X0, 4.2, T, T + 1.5, 3.18, 3.26, "#dfe8ea", "#e8f0f1"); sob(m, X0, 4.2, T, T + 1.5, 3.18, "#d3dde0"); [cubo(p, X0 + i * 1.07, X0 + i * 1.07 + .05, T, T + 1.5, 3.1, 3.3, "#f3f5f5") for i in range(11)]; cubo(p, X0, 4.2, T + 1.45, T + 1.53, 3.1, 3.32, "#f3f5f5")
    for x in (X0 + .1, X1): tronco(p, (x, T, 4.3), (x, T + 1.4, 3.3), .025, .025, "#eceeee", 6)
    cubo(m, -3.5, 2.6, T + .02, T + .1, 3.62, 4.82, "#2a4a44"); painel((-3.5, T), (2.6, T), 3.62, 4.82, "poli_estuario", off=.12)
    for s, x in ((1, X0 + .16), (-1, X1 - .16)): [cubo(p, *sorted((x, x + s * .14)), y - .16, y + .16, 4.55, 4.72, "#f1f3f1") for y in (-7.4, -12.0)]
    # Janelas em fila dos dois lados e as caixas de água azuis no telhado.
    for s, x in ((1, X1), (-1, X0)):
        for z, y0, n in ((1.5, -8.0, 9), (5.6, -17.4, 6)):
            for i in range(n): y = y0 - i * 2.8; cubo(m, *sorted((x + s * .03, x + s * .07)), y - 1.7, y, z, z + 1.1, "#e9ecea"); cubo(m, *sorted((x + s * .07, x + s * .085)), y - 1.62, y - .89, z + .08, z + 1.02, "#46585c"); cubo(m, *sorted((x + s * .07, x + s * .085)), y - .81, y - .08, z + .08, z + 1.02, "#46585c")
    for i in range(4): x, y = -4.2 + (i % 2) * 2.2, -26.0 - (i // 2) * 2.3; tronco(m, (x, y, Z2), (x, y, Z2 + 1.3), .8, .95, "#2f6fae", 14); tronco(m, (x, y, Z2 + 1.3), (x, y, Z2 + 1.5), 1.0, .3, "#3f82c0", 14)
    # Pátio, corredor lateral, muros e o gradil branco com os portões abertos.
    cubo(m, -7.0, 7.0, F, 2.6, -.25, .05, "#b9b8b1", "#cccbc4")
    cubo(m, 6.8, 7.0, F, 0, 0, 3.4, "#1f4a3c", "#d6d8d4"); ret(6.8, 7.0, F, 0); cubo(m, -7.0, -6.85, F, 0, 0, 2.4, "#e7e5dc"); ret(-7.0, -6.85, F, 0)
    BC = "#f2f4f4"
    for a, b in (((-6.9, 0), (-3.4, 0)), ((3.2, 0), (6.8, 0)), ((-3.4, 0), (-3.7, -2.6)), ((1.0, 0), (1.3, -2.6)), ((3.4, -5.0), (6.8, -5.0))): tela(p, a, b, .08, 2.45, BC)
    for x, y in ((-6.9, 0), (-3.4, 0), (-3.7, -2.6), (1.0, 0), (1.3, -2.6), (3.2, 0), (5.0, 0), (6.75, 0)): cubo(m, x - .06, x + .06, y - .06, y + .06, .05, 2.6, BC)
    tela(p, (1.0, 0), (3.2, 0), .08, 2.45, BC); ret(-6.9, -3.4, -.08, .08); ret(1.0, 6.8, -.08, .08); ret(3.4, 6.8, -5.08, -4.92); ret(-3.8, -3.4, -2.6, 0); ret(1.0, 1.4, -2.6, 0)
    for x, y, a, t in ((-1.2, -3.6, 180, "#f3f2ee"), (-5.0, -2.6, 90, "#f0b72e"), (-4.3, -2.6, 270, "#f3f2ee"), (-1.0, 1.4, 180, "#2c3f6a"), (.2, -1.6, 0, "#f3f2ee")): em_pe(g, x, y, a, t)
    for n_, k, perto in (("poliestuario_predio", m, False), ("poliestuario_detalhes", p, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-estuario", id_cartografia="289", titulo="Policlínica Estuário", centro=centro, giro_graus=giro, raio_visivel=400, raio_colisao=50, distancia_lod=100, excluir_pontos=[[3785.6, 4308.9], [3772.9, 4325.4], [3777.4, 4317.8]], sem_arvores=[],
           spawn={"pos_local": [-1.2, 2.0], "park_local": [0, 8.5], "foto_frente_local": [-5, 9], "foto_frente_altura": 2.4, "foto_iso_local": [-14, 22], "foto_iso_altura": 16})


def policlinica_sao_bento():
    placa_policlinica("poli-saobento", ["São Bento"], (66, 172, 74)); pastilha("poli-escura", (26, 62, 50), 6, (140, 160, 150))
    centro, giro = [-269.5, 420.0], 90.0; g = random.Random(304); m, p, v = Malha(), Malha(), Malha(); f = lambda x, y: -.055 * x - .43 * min(y, 1.5)
    Z, E, F, H = 1.3, -3.4, -12.0, 5.7; ES = "#1c4436"; VD = "#1f7a3e"; TE = "#c3c7c5"
    # Ala esquerda até a rua, corpo da entrada recuado e ala direita mais baixa.
    cubo(m, -9.0, -2.4, F, 0, -2.0, H, BR, TE); ret(-9.0, -2.4, F, 0); cubo(m, -2.4, 3.2, F, E, -1.0, H - .5, BR, TE); ret(-2.4, 3.2, F, E); cubo(m, 3.2, 13.0, F, -4.2, -2.0, H - .9, BR, TE); ret(3.2, 13.0, F, -4.2)
    for a, b, z, u in (((-9.0, 0), (-2.4, 0), H, 3.1), ((-2.4, 0), (-2.4, E), H, 1.6), ((-9.0, F), (-9.0, 0), H, 5.6), ((-2.4, E), (3.2, E), H - .5, 2.6), ((7.0, -4.2), (13.0, -4.2), H - .9, 2.8), ((13.0, -4.2), (13.0, F), H - .9, 3.6)): painel(a, b, -1.6, z, "poli_branca", u=u, v=(z + 1.6) / 2.1, off=.02)
    for a, b, c, e, z in ((-9.05, -2.35, F, .05, H), (3.2, 13.05, F, -4.15, H - .9)): cubo(m, a, b, e - .2, e, z, z + .14, "#9a9d9b"); cubo(m, a, b, c, c + .2, z, z + .14, "#9a9d9b"); cubo(m, a, a + .2, c, e, z, z + .14, "#9a9d9b"); cubo(m, b - .2, b, c, e, z, z + .14, "#9a9d9b")
    # Torre da caixa de água: metade branca, metade verde-escura, com a escada de marinheiro.
    cubo(m, 3.0, 5.2, -7.0, -3.2, -1.0, 9.2, BR, TE); cubo(m, 5.2, 7.0, -6.6, -3.5, -1.0, 8.7, ES, TE); ret(3.0, 7.0, -7.0, -3.2)
    for a, b, z, t, u in (((3.0, -3.2), (5.2, -3.2), 9.2, "poli_branca", 1.0), ((5.2, -3.2), (5.2, -7.0), 9.2, "poli_branca", 1.8), ((3.0, -7.0), (3.0, -3.2), 9.2, "poli_branca", 1.8), ((5.2, -3.5), (7.0, -3.5), 8.7, "poli_escura", .9), ((7.0, -3.5), (7.0, -6.6), 8.7, "poli_escura", 1.5)): painel(a, b, -.6, z, t, u=u, v=(z + .6) / 2.1, off=.02)
    for y in (-5.6, -5.1): cubo(p, 2.8, 2.84, y - .02, y + .02, H - .5, 9.9, "#eceeec")
    for i in range(14): cubo(p, 2.8, 2.84, -5.6, -5.1, H - .3 + i * .33, H - .27 + i * .33, "#eceeec")
    for i in range(5): z = H + 1.2 + i * .75; [cubo(p, *q, z, z + .03, "#eceeec") for q in ((2.2, 2.8, -5.72, -5.69), (2.2, 2.8, -5.01, -4.98), (2.2, 2.23, -5.72, -4.98))]
    # Entrada: porta de vidro, placa e canteiro alto de pastilha verde.
    porta_vidro(m, p, -1.5, 2.1, E + .03, Z, 2.9); cubo(m, -1.95, 2.95, E + .02, E + .12, Z + 2.98, Z + 4.05, "#1e5a38"); painel((-1.85, E), (3.05, E), Z + 3.08, Z + 4.2, "poli_saobento", off=.15)
    cubo(m, 2.6, 7.0, -3.2, -1.5, -1.0, Z + .9, ES, "#5a5d58"); ret(2.6, 7.0, -3.2, -1.5)
    for a, b, u in (((2.6, -1.5), (7.0, -1.5), 2.1), ((2.6, -3.2), (2.6, -1.5), .8), ((7.0, -1.5), (7.0, -3.2), .8)): painel(a, b, -.6, Z + .85, "poli_escura", u=u, v=1.3, off=.02)
    tela(p, (2.6, -1.52), (7.0, -1.52), Z + .9, Z + 2.2, VD); tela(p, (2.6, -3.2), (2.6, -1.52), Z + .9, Z + 2.2, VD)
    # Mural verde na ala esquerda, atrás do gradil.
    cubo(m, -4.6, -2.7, .03, .09, .2, 2.0, ES); cubo(m, -4.4, -2.9, .09, .11, .5, 1.75, "#6c7a76"); cubo(p, -3.67, -3.63, .11, .12, .5, 1.75, "#24493c")
    # Rampa de concreto da porta até a rua, passeio e o gradil verde com o portão aberto.
    q = lambda x, y: min(Z, max(f(x, y), Z * min(1, max(0, (1.4 - y) / 3.2)))) if y > E else Z
    manto(m, -2.4, 2.6, E, 1.6, q, "#bdbab0", .03, 4, 8); manto(m, -9.4, 13.4, .1, 2.2, lambda x, y: f(x, 1.0), "#aeaca3", .08, 10, 2)
    [face(m, [(x, 2.2, f(x, 1.0) + .08), (x + 2.28, 2.2, f(x + 2.28, 1.0) + .08), (x + 2.28, 2.2, f(x + 2.28, 1.0) - 1.4), (x, 2.2, f(x, 1.0) - 1.4)], "#8f8e87", (0, 1, 0)) for x in [-9.4 + 2.28 * i for i in range(10)]]
    for a, b in ((2.7, 5.1), (5.1, 7.5), (7.5, 9.9), (9.9, 12.9)): z = f(b, .3); tela(p, (a, .3), (b, .3), z, z + 2.7, VD); cubo(m, b - .05, b + .05, .25, .35, z - .4, z + 2.8, VD)
    ret(2.7, 12.9, .24, .36); tela(p, (2.7, .3), (3.3, 1.9), .0, 2.6, VD); cubo(m, 2.64, 2.76, .24, .36, -.4, 2.8, VD); cubo(m, -2.36, -2.24, .24, .36, -.4, 2.8, VD); tela(p, (-2.3, .3), (-3.0, 1.9), .2, 2.7, VD)
    for i in range(34): folhagem_baixa(v, g.uniform(7.4, 12.6), g.uniform(-1.0, .0), g, g.uniform(.3, .7), 9, ("#4f7a34", "#6a9440", "#39622a"))
    PI = [(1.4 - i * .4, 1.4 - (i + 1) * .4) for i in range(12)]
    pisos = [{"borda": [[-2.4, max(b, E)], [2.6, max(b, E)], [2.6, a], [-2.4, a]], "z": round(q(0, (a + b) / 2), 3)} for a, b in PI]
    for x, y, a, t, z in ((-1.0, -2.6, 0, "#2c3f6a", 0), (-.8, 1.0, 180, "#f3f2ee", 0), (1.9, 1.2, 90, "#f3f2ee", 0), (6.0, 1.4, 270, "#f3f2ee", -3), (6.8, 1.4, 90, "#f3f2ee", -3)): em_pe(g, x, y, a, t, z=z)
    for n_, k, perto in (("polisaobento_predio", m, False), ("polisaobento_detalhes", p, True), ("polisaobento_mato", v, True)): k.salvar(n_); malha(n_, **({"somente_perto": True} if perto else {}))
    salvar("policlinica-sao-bento", id_cartografia="304", titulo="Policlínica São Bento", centro=centro, giro_graus=giro, raio_visivel=400, raio_colisao=40, distancia_lod=100, excluir_pontos=[[-259.9, 413.0], [-261.8, 418.1], [-262.5, 426.3]], sem_arvores=[[-263, 421, 12], [-272, 421, 9]], pisos=pisos,
           spawn={"pos_local": [-.5, 2.0], "park_local": [0, 5], "foto_frente_local": [3, 9], "foto_frente_altura": 2.4, "foto_iso_local": [14, 20], "foto_iso_altura": 12})


LUGARES = {"policlinica-estuario": policlinica_estuario, "policlinica-sao-bento": policlinica_sao_bento}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
