#!/usr/bin/env python3
"""Terceiro lote de lugares da cartografia social. Os do quarto lote ficam em lugares_lote4.py. Mesmo uso de lugares_lote2.py.

python3 lugares_lote3.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

import lugares_lote1 as base
import lugares_lote2 as l2
from compilar_marcos import DADOS, _fonte, _ruido, np
from lugares_lote1 import balaustrada, bloco, cilindro, circ, malha, painel, pessoa, ramo, ret, salvar, tronco
from lugares_lote2 import (cadeira, carro, cubo, folhagem_baixa, grade_ferro, junta, mesa, mundo, plantar, prisma_poli, sentado, telha_onda, vao)
from malha_util import Malha, rgb


def grava(im, nome, ruido=0, s=1):
    (_ruido(im, ruido, np.random.default_rng(s)) if ruido else im).save(DADOS / f"marco-{nome}.png")


def texto(d, xy, t, tam, cor, larg=None):
    f = _fonte(tam)
    while larg and d.textlength(t, font=f) > larg:
        tam -= 2; f = _fonte(tam)
    d.text(xy, t, font=f, fill=cor, anchor="mm")


# ---------------------------------------------------------------- Rua Trabulsi
def tex_trabulsi():
    # Um andar por repetição, quatro módulos de 3 m.
    im = Image.new("RGB", (512, 128), (222, 212, 192)); d = ImageDraw.Draw(im)  # creme com pastilha laranja
    for i in range(4):
        x = i * 128
        if i in (0, 2):
            d.rectangle((x + 4, 0, x + 60, 128), fill=(190, 116, 72))
            for k in range(0, 128, 8):
                d.line((x + 4, k, x + 60, k), fill=(204, 136, 92))
        d.rectangle((x + 66, 34, x + 122, 88), fill=(238, 236, 228)); d.rectangle((x + 69, 37, x + 119, 85), fill=(58, 70, 80)); d.rectangle((x + 94, 37, x + 119, 85), fill=(92, 108, 118)); d.line((x + 94, 37, x + 94, 85), fill=(238, 236, 228), width=3)
        d.rectangle((x + 14, 44, x + 50, 84), fill=(236, 232, 222)); d.rectangle((x + 17, 47, x + 47, 81), fill=(74, 84, 90))
    d.rectangle((0, 120, 512, 128), fill=(200, 190, 170)); grava(im, "trabulsi-laranja", 5)
    im = Image.new("RGB", (512, 128), (206, 202, 192)); d = ImageDraw.Draw(im)  # parapeito claro e faixa verde
    d.rectangle((0, 8, 512, 62), fill=(34, 42, 42)); d.rectangle((0, 62, 512, 90), fill=(104, 134, 108)); [d.line((0, y, 512, y), fill=(76, 104, 84), width=2) for y in range(66, 90, 6)]
    for i in range(8):
        d.rectangle((i * 64, 8, i * 64 + 9, 62), fill=(196, 192, 182))
        if i % 3 == 1:
            d.rectangle((i * 64 + 14, 20, i * 64 + 58, 62), fill=(110, 128, 134))
    grava(im, "trabulsi-verde", 5)
    im = Image.new("RGB", (512, 128), (232, 228, 218)); d = ImageDraw.Draw(im)  # creme claro com frisos
    for i in range(4):
        x = i * 128; d.rectangle((x, 0, x + 10, 128), fill=(196, 180, 154)); d.rectangle((x + 30, 32, x + 104, 90), fill=(250, 249, 244)); d.rectangle((x + 34, 36, x + 100, 86), fill=(62, 76, 86)); d.rectangle((x + 34, 36, x + 66, 86), fill=(98, 114, 122) if i % 2 else (208, 204, 192)); d.line((x + 67, 36, x + 67, 86), fill=(250, 249, 244), width=3); d.rectangle((x + 26, 90, x + 108, 95), fill=(206, 200, 186))
    grava(im, "trabulsi-creme", 5)
    # Térreo de lojas: 8 vãos de 4 m. Nomes inventados.
    for nome, L, fundo in (("lojas", (("PADARIA MARÉ ALTA", "#b3382c"), ("Barbearia Canal 6", "#23282c"), ("AÇAÍ DO PONTAL", "#5a2a78"), ("PET PÉ NA AREIA", "#2f8f6a"), ("Ótica Farolete", "#d9dce0"), ("FARMÁCIA BOA ONDA", "#2a62b0"), ("Café da Balsa", "#5a3a26"), ("LAVANDERIA ESPUMA", "#39a0c0")), (214, 208, 196)),
                           ("botecos", (("BAR DO SIRI", "#c8472c"), ("", "#8a8f92"), ("LANCHES JUNDU", "#e0a524"), ("Depósito de Bebidas", "#2c5a3a"), ("", "#8a8f92"), ("PASTEL DA BARRA", "#c23a30"), ("CHAVEIRO 24H", "#2c2f36"), ("", "#8a8f92")), (198, 186, 166))):
        im = Image.new("RGB", (2048, 256), fundo); d = ImageDraw.Draw(im)
        for i, (t, c) in enumerate(L):
            x = i * 256; r = tuple(int(v) for v in rgb(c) * (255 if max(rgb(c)) <= 1 else 1)); claro = sum(r) > 480
            if t:
                d.rectangle((x + 10, 6, x + 246, 62), fill=r); texto(d, (x + 128, 34), t, 30, (40, 44, 60) if claro else (248, 244, 232), 220)
                d.rectangle((x + 14, 70, x + 242, 250), fill=(44, 50, 54)); d.rectangle((x + 20, 76, x + 150, 210), fill=(196, 164, 104) if i % 2 else (150, 170, 176))
                g = random.Random(i * 7)
                for _ in range(26):  # prateleiras e produtos
                    u, v = g.randint(24, 138), g.choice((112, 142, 172, 202)); h = g.randint(8, 22); d.rectangle((x + u, v - h, x + u + g.randint(6, 14), v), fill=tuple(g.randint(60, 235) for _ in range(3)))
                [d.line((x + 20, v, x + 150, v), fill=(90, 74, 52), width=2) for v in (113, 143, 173, 203)]
                d.rectangle((x + 20, 210, x + 150, 250), fill=tuple(int(v * .7) for v in r)); d.rectangle((x + 160, 76, x + 238, 250), fill=(70, 60, 48)); d.rectangle((x + 166, 82, x + 232, 246), fill=(120, 106, 80)); d.line((x + 199, 82, x + 199, 246), fill=(200, 200, 198), width=3)
            else:
                d.rectangle((x + 14, 40, x + 242, 250), fill=r); [d.line((x + 14, v, x + 242, v), fill=(116, 120, 122), width=2) for v in range(46, 250, 8)]
            d.rectangle((x - 5, 0, x + 6, 256), fill=(168, 160, 146))
        d.rectangle((0, 248, 2048, 256), fill=(120, 114, 104)); grava(im, f"trabulsi-{nome}", 4)
    g = random.Random(8); im = Image.new("RGB", (256, 256), (186, 176, 156)); d = ImageDraw.Draw(im)  # mosaico português bege
    for j in range(16):
        for i in range(16):
            c = g.randint(200, 240); u, v = i * 16 + g.randint(-1, 2), j * 16 + g.randint(-1, 2); d.polygon([(u + 1, v + 2), (u + 13, v + 1), (u + 14, v + 13), (u + 2, v + 14)], fill=(c, c - 8, c - 26) if g.random() < .86 else (c - 40, c - 60, c - 84))
    im.save(DADOS / "marco-trabulsi-mosaico.png")
    im = Image.new("RGB", (256, 256), (150, 74, 54)); d = ImageDraw.Draw(im)  # paver avermelhado
    for j in range(8):
        for i in range(-1, 4):
            c = g.uniform(.86, 1.12); u, v = i * 64 + (j % 2) * 32, j * 32; d.rectangle((u + 1, v + 1, u + 62, v + 30), fill=(int(188 * c), int(96 * c), int(70 * c)))
    grava(im, "trabulsi-paver", 6)


def predio(m, x0, x1, y0, y1, h, tex, lojas, frente, sacadas=0, larg=12., terreo=3.8, cor="#d9d2c2"):
    """Prédio alto com lojas no térreo. `frente`: -1 se a rua fica em -Y, 1 se fica em +Y."""
    n = round((h - terreo) / 2.85); alt = (h - terreo) / n; e = .02
    cubo(m, x0, x1, y0, y1, 0, h, cor, "#a9a59a"); cubo(m, x0 - .08, x1 + .08, y0 - .08, y1 + .08, h, h + 1.0, cor, "#8f8b80"); cubo(m, x0 + .2, x1 - .2, y0 + .2, y1 - .2, h + .5, h + 1.03, "#a5a196")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; cubo(m, cx - 2.6, cx + 2.6, cy - 3, cy + 3, h + 1, h + 4.6, cor, "#8f8b80")
    F = [((x0, y1 + e), (x1, y1 + e)), ((x1, y0 - e), (x0, y0 - e)), ((x1 + e, y1), (x1 + e, y0)), ((x0 - e, y0), (x0 - e, y1))]
    for k, (a, b) in enumerate(F):
        c = math.dist(a, b); painel(a, b, terreo, h, tex, max(1, round(c / larg * 4)) / 4, n)
        if (k == 0) == (frente > 0) and k < 2:
            painel(a, b, .0, terreo - .1, lojas, max(1, round(c / 4)) / 8)
    yf = y1 if frente > 0 else y0; s = frente
    cubo(m, x0 - .1, x1 + .1, min(yf, yf + s * 1.3), max(yf, yf + s * 1.3), terreo - .16, terreo + .06, "#cfc9ba", "#b5b0a2")  # marquise
    for t in sacadas or ():
        for k in range(1, n):
            z = terreo + k * alt; cubo(m, t - 1.6, t + 1.6, min(yf, yf + s * 1.1), max(yf, yf + s * 1.1), z - .14, z, "#cfc9ba"); cubo(m, t - 1.6, t + 1.6, min(yf + s * 1.02, yf + s * 1.1), max(yf + s * 1.02, yf + s * 1.1), z, z + .95, "#b9a88a" if k % 2 else "#c4b498")
            for u in (-1.6, 1.52):
                cubo(m, t + u, t + u + .08, min(yf, yf + s * 1.1), max(yf, yf + s * 1.1), z, z + .95, "#cabfa6")
    ret(x0, x1, y0, y1)


def trabulsi():
    """Rua Bassin Nagib Trabulsi, da praia (-X) à Epitácio Pessoa (+X): calçada nova, ipês, três faixas de paver, lojas e botecos."""
    g = random.Random(46); centro, giro = [3300.0, 5901.5], -37.9; tex_trabulsi(); m = Malha()
    P = [(-83.5, -67.0, -25.7, -8.8, 37, "creme", (-79, -71.5)), (-58.7, -43.1, -27.0, -9.4, 37, "laranja", (-54.5, -47.3)), (-33.2, -17.7, -28.1, -10.0, 37, "creme", (-29, -22)), (-10.8, 6.0, -66.8, -11.5, 33, "laranja", (-6, 1)), (9.4, 25.8, -66.9, -11.9, 33, "creme", (14, 21.5)), (33.3, 94.4, -32.5, -12.4, 37, "verde", ())]
    Q = [(-88.3, -56.7, 12.2, 31.0, 41, "laranja", (-84, -72.5, -61)), (-55.0, -39.8, 12.4, 49.9, 24, "creme", (-51, -44)), (-32.1, -20.9, 9.9, 50.4, 23, "laranja", (-26.5,)), (-13.4, -2.4, 9.0, 48.6, 23, "creme", (-8,)), (5.4, 15.3, 9.1, 47.1, 23, "laranja", (10.3,)), (32.5, 90.4, 9.2, 21.8, 24, "laranja", ())]
    for x0, x1, y0, y1, h, t, s in P:
        predio(m, x0, x1, y0, y1, h, f"trabulsi_{t}", "trabulsi_lojas", 1, s)
    for x0, x1, y0, y1, h, t, s in Q:
        predio(m, x0, x1, y0, y1, h, f"trabulsi_{t}", "trabulsi_botecos", -1, s)
    m.salvar("trabulsi_predios"); malha("trabulsi_predios")
    # Calçadas: passeio de concreto, faixa de serviço em mosaico e canteiros.
    m, mo, pv = Malha(), Malha(), Malha(); X0, X1 = -98, 108; CAN = ("#6f8f4a", "#5f7f40"); FAIXAS = ((-104, -97), (-6, 14), (103, 110)); NOVAS = []; k = 0
    livre = lambda x: all(not a - 2.2 < x < b + 2.2 for a, b in FAIXAS)
    for s, ka, kb, kc in ((-1, 3.75, 5.35, 8.75), (1, 3.45, 5.05, 8.95)):
        Y = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        cubo(m, X0, X1, *Y(kb, kc), 0, .10, "#b9b6ad", "#c9c6bd"); cubo(mo, X0, X1, *Y(ka + .14, kb), 0, .10, "#ffffff"); cubo(m, X0, X1, *Y(ka, ka + .14), 0, .13, "#aeaba3", "#bdbab2")
        for x in range(int(X0) + 3, int(X1), 3):
            cubo(m, x, x + .03, *Y(kb, kc), .10, .103, "#a19e95")
        for x in np.arange(-93, 104, 9.3):
            x = float(x) + (3 if s > 0 else 0)
            if not livre(x) or x > 100:
                continue
            cubo(m, x - 1.4, x + 1.4, *Y(ka + .2, kb - .1), .10, .15, "#a9a69e", "#6a5238"); e = "fixa:ipe" if k % 5 in (0, 2, 4) else "fixa:inga"
            for _ in range(3):
                folhagem_baixa(m, x + g.uniform(-1, 1), s * (ka + .8), g, .35, 7, CAN)
            NOVAS.append((g.uniform(5.2, 6.6) if "ipe" in e else g.uniform(6.8, 8.2), *mundo(centro, giro, x, s * (ka + .8)), e)); circ(x, s * (ka + .8), .22); k += 1
    for a, b in FAIXAS:
        cubo(pv, a, b, -3.75, 3.45, 0, .055, "#ffffff"); n = [(a + .8, a + 4.8)] if b - a > 10 else [(a + 1.2, b - 1.2)]
        for u, v in n:
            [cubo(m, u, v, y, y + .42, .055, .064, "#eeece4") for y in np.arange(-3.4, 3.1, .84).tolist()]
    m.salvar("trabulsi_calcada"); malha("trabulsi_calcada"); mo.salvar("trabulsi_mosaico"); malha("trabulsi_mosaico", tex="trabulsi_mosaico", escala_uv=-1.9); pv.salvar("trabulsi_paver"); malha("trabulsi_paver", tex="trabulsi_paver", escala_uv=-1.6)
    # Jardineira elevada, escadas e vitrines da frente comprida, como na foto de 2024.
    m = Malha()
    for a, b in ((34, 46), (49, 61), (64, 76), (79, 93.6)):
        cubo(m, a, b, -10.0, -9.0, 0, 1.0, "#84998a", "#5f4a34"); ret(a, b, -10.0, -9.0)
        q = Malha(); [folhagem_baixa(q, x, -9.5, g, .55, 9, ("#4f7a34", "#5f8f3e", "#6fa048")) for x in np.arange(a + .4, b, .62).tolist()]; junta(m, q, z=1.0)
    for x in (46, 61, 76):  # degraus rasos entre as jardineiras
        cubo(m, x + .2, x + 2.8, -10.2, -9.0, .1, .16, "#8d918c"); grade_ferro(m, (x + .15, -9.0), (x + .15, -10.1), .1, .95, "#e9e9e4"); grade_ferro(m, (x + 2.85, -9.0), (x + 2.85, -10.1), .1, .95, "#e9e9e4")
    # Quiosque roxo na ponta da praia, bicicletário, lixeiras e bancos.
    cubo(m, -96.4, -92.2, 6.6, 9.6, 0, 3.0, "#7a48b0", "#5d3590"); cubo(m, -96.9, -91.7, 6.1, 10.1, 3.0, 3.5, "#e8b52c", "#6a3d9c"); vao(m, -94.3, 9.62, 1.0, 2.4, 2.6, 1, "janela", "#e8b52c"); cubo(m, -95.9, -92.7, 6.52, 6.6, 1.1, 2.4, "#2c2f36"); cubo(m, -96.0, -92.6, 6.2, 6.6, 1.0, 1.1, "#e8b52c"); ret(-96.4, -92.2, 6.6, 9.6)
    for a, b in ((-96.42, 6.6), (-92.18, 6.6)):
        for z in np.arange(.2, 2.9, .3).tolist():
            cubo(m, a - .02, a + .02, 6.6, 9.6, z, z + .06, "#5d3590")
    for x, s in ((-62, -1), (28, -1), (-36, 1), (24, 1)):
        for i in range(4):
            u = x + i * .8; [m.quad((u, s * 4.2 + a, z0), (u, s * 4.2 + b, z1), (u, s * 4.2 + b, z1 + .05), (u, s * 4.2 + a, z0 + .05), "#c9ccce") for a, b, z0, z1 in ((-.4, -.3, .1, .75), (-.3, .3, .75, .75), (.3, .4, .75, .1))]
    for x, s in ((-70, 1), (18, -1), (30, 1)):
        cubo(m, x - 1.1, x + 1.1, s * 5.4 - .25, s * 5.4 + .25, .42, .54, "#bdb9ae"); [cubo(m, x + u - .15, x + u + .15, s * 5.4 - .2, s * 5.4 + .2, .1, .42, "#a9a59a") for u in (-.8, .8)]; ret(x - 1.1, x + 1.1, s * 5.4 - .25, s * 5.4 + .25)
    for i in range(12):
        x, s = -88 + i * 17, 1 if i % 2 else -1
        if livre(x):
            m.torno([(.35, .15), (.95, .2), (.98, .21), (1.0, .02)], "#3f6b4e", x, s * 4.6, 8); tronco(m, (x, s * 4.6, 0), (x, s * 4.6, .4), .03, .03, "#6d7276", 5)
    m.salvar("trabulsi_moveis"); malha("trabulsi_moveis")
    # Mesas de plástico laranja do boteco, com gente sentada.
    m = Malha()
    for i, (x, y) in enumerate(((37, 7.4), (41, 6.6), (45, 7.5), (49.5, 6.7), (54, 7.4), (-29.5, 7.8), (-24, 7.4), (69, 7.2), (73, 7.6))):
        cubo(m, x - .38, x + .38, y - .38, y + .38, .80, .84, "#e8781e"); [cubo(m, x + u - .03, x + u + .03, y + v - .03, y + v + .03, .1, .8, "#d96a14") for u in (-.33, .33) for v in (-.33, .33)]; circ(x, y, .55)
        if i % 3 != 2:
            m.torno([(.84, .035), (1.02, .035), (1.10, .014), (1.14, .014)], "#5a3418", x + .1, y + .05, 7); cubo(m, x - .2, x - .12, y - .1, y - .02, .84, .95, "#e8c65a")
        for j, (a, u, v) in enumerate(((0, 0, -.72), (180, 0, .72), (-90, -.72, 0), (90, .72, 0))):
            if (i + j) % 4 == 3:
                continue
            cadeira(m, x + u, y + v, a, "#e8781e" if i % 2 else "#d8432c")
            if g.random() < .6:
                sentado(g, x + u, y + v, a, z=.02)
    m.salvar("trabulsi_mesas"); malha("trabulsi_mesas", somente_perto=True)
    plantar([mundo(centro, giro, x, y) for x, y in ((-104, -9), (112, -9), (112, 9), (-104, 9))], NOVAS)
    pts = [[3248.9, 5918.6], [3288.7, 5857.6], [3231.3, 5933.9], [3273.0, 5870.1], [3252.9, 5960.7], [3268.2, 5902.1], [3311.3, 5928.8], [3325.4, 5917.4], [3277.6, 5950.1], [3297.6, 5941.6]] + TR_LONGOS
    salvar("trabulsi", id_cartografia="46", titulo="Rua Trabulsi", centro=centro, giro_graus=giro % 360, raio_visivel=900, raio_colisao=125, distancia_lod=170, excluir_pontos=pts, sem_arvores=[],
           spawn={"pos_local": [27, 6.5], "park_local": [27, 2], "foto_frente_local": [26, 0], "foto_frente_altura": 2, "foto_iso_local": [-120, 30], "foto_iso_altura": 45})


def em_pe(g, x, y, a, traje=None, copo=False, z=0, objeto=None):
    """Anota uma pessoa em pé, olhando para +Y local."""
    pessoa(x, y, z, a, "em_pe", objeto or ("caneca" if copo else "-"), traje or g.choice(l2.ROUPAS), g.choice(("#2f3a44", "#3a3a3e", "#5a5f6a", "#7a6a55", "#22262c")), g.choice(l2.PELES))


def guarda_sol(m, x, y, cor, h=2.3, r=1.3):
    tronco(m, (x, y, 0), (x, y, h), .025, .025, "#d9dcdf", 6); m.torno([(h - .35, r), (h + .12, .06), (h + .16, .01)], cor, x, y, 10); m.torno([(h + .10, .05), (h - .36, r - .01)], cor, x, y, 10)


def pedra_base(m, g, x0, x1, y, z1, tons=("#a39c90", "#8f887c", "#b5aea0", "#7f786c")):
    """Rodapé de pedras irregulares na face +Y."""
    cubo(m, x0, x1, y - .1, y + .04, 0, z1, "#6b655b"); z = .03
    while z < z1 - .1:
        h = min(g.uniform(.22, .34), z1 - z); x = x0
        while x < x1 - .05:
            c = min(g.uniform(.3, .62), x1 - x); cubo(m, x + .015, x + c - .015, y, y + g.uniform(.06, .09), z, z + h - .03, g.choice(tons)); x += c
        z += h


# ---------------------------------------------------------------- Infinity Brechó
def brecho():
    """Rua Carvalho de Mendonça, 500A: sobrado de pastilha branca com toldo, placa preta e manequins na porta."""
    g = random.Random(53); centro, giro = [-12.53, 2572.23], -12.9
    def infinito(d, cx, cy, r, e, cor):
        P = [(cx + 2 * r * math.cos(t) / (1 + math.sin(t) ** 2), cy + 2 * r * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2) * 1.25) for t in np.linspace(0, math.tau, 90)]
        for u, v in P:
            d.ellipse((u - e, v - e, u + e, v + e), fill=cor)
    im = Image.new("RGB", (1024, 416), (24, 24, 26)); d = ImageDraw.Draw(im); infinito(d, 250, 240, 92, 17, (196, 160, 104)); texto(d, (250, 80), "BRECHÓ", 92, (246, 244, 238)); texto(d, (250, 240), "INFINITY", 44, (246, 244, 238))
    for i, t in enumerate(("Roupas de festa", "Novas e seminovas", "Acessórios", "Bolsas")):
        texto(d, (760, 82 + i * 82), t, 50, (240, 238, 230), 470)
    d.rectangle((0, 0, 1023, 415), outline=(90, 88, 84), width=6); im.save(DADOS / "marco-brecho-placa.png")
    im = Image.new("RGB", (256, 448), (24, 24, 26)); d = ImageDraw.Draw(im); texto(d, (128, 44), "BRECHÓ", 52, (246, 244, 238)); infinito(d, 128, 116, 42, 9, (196, 160, 104))
    for i, t in enumerate(("Roupas novas", "e seminovas", "Acessórios", "Bolsas", "Roupas de festa", "", "Segunda a sexta", "e sábado")):
        texto(d, (128, 194 + i * 31), t, 25, (236, 232, 222), 230)
    im.save(DADOS / "marco-brecho-lateral.png")
    im = Image.new("RGB", (256, 256), (176, 184, 188)); d = ImageDraw.Draw(im)  # pastilha branca
    for j in range(16):
        for i in range(16):
            c = g.randint(216, 238); d.rectangle((i * 16 + 1, j * 16 + 1, i * 16 + 14, j * 16 + 14), fill=(c, c + 2, c + 3))
    im.save(DADOS / "marco-pastilha-branca.png")
    m = Malha(); Y = 8.1; F = Y - 9.5; X0, X1, X2, X3 = -8.6, -2.6, 2.2, 7.6
    cubo(m, X0, X1, F, Y, 0, 5.2, "#e6e8ea", "#a9a59a"); cubo(m, X1, X3, F, Y, 0, 7.0, "#dfe3e5", "#a9a59a"); cubo(m, X1 - .06, X3 + .06, Y - .3, Y + .08, 6.9, 7.2, "#9fa4a6"); cubo(m, X0 - .05, X1, Y - .3, Y + .18, 4.9, 5.2, "#f2f2ee"); cubo(m, X0 - .05, X1, Y - .2, Y + .1, 4.55, 4.7, "#f2f2ee")
    pedra_base(m, g, X0, X1 - .3, Y, 1.05); pedra_base(m, g, X1, -1.0, Y, .95); pedra_base(m, g, 1.0, X2, Y, .95); cubo(m, X1 - .32, X1, Y, Y + .1, 0, 5.2, "#eceeee")
    for x in (-7.2, -4.7):  # janelas antigas da casa ao lado, com grade em losango
        cubo(m, x - .5, x + .5, Y, Y + .03, 1.6, 3.2, "#2c3136"); cubo(m, x - .62, x + .62, Y, Y + .16, 3.45, 3.62, "#b98a5c"); cubo(m, x - .6, x + .6, Y, Y + .1, 1.48, 1.6, "#f2f2ee")
        for k in range(-3, 6):
            for s_ in (1, -1):
                a, b = x - .5 + max(0, k * .28) if s_ > 0 else x + .5 - max(0, k * .28), 1.6 + max(0, -k * .28); c = min(1.0 - max(0, k * .28), 1.6 - max(0, -k * .28))
                if c > .05:
                    ramo((a, Y + .05, b), (a + s_ * c, Y + .05, b + c), .012, "#1d2023", 4)
    # Porta com vidros e ferragens, toldo creme, manequins e vaso.
    cubo(m, -1.0, 1.0, Y, Y + .04, 0, 2.75, "#1b1d20"); cubo(m, -.92, -.04, Y + .04, Y + .09, .05, 2.6, "#26292d"); cubo(m, .04, .92, Y + .04, Y + .09, .05, 2.6, "#26292d")
    for u in (-.48, .48):
        cubo(m, u - .28, u + .28, Y + .09, Y + .10, 1.0, 2.45, "#59666e"); [ramo((u - .28 + k * .14, Y + .115, 1.0 + (k % 2) * .0), (u - .28 + ((k + 2) % 5) * .14, Y + .115, 2.45), .010, "#c9a45e" if k == 2 else "#101214", 4) for k in range(5)]; cubo(m, u - .22, u + .22, Y + .09, Y + .11, .3, .75, "#3a3e43")
    q = [(-2.5, Y, 3.55), (2.1, Y, 3.55), (2.1, Y + 1.15, 3.0), (-2.5, Y + 1.15, 3.0)]; m.quad(q[3], q[2], q[1], q[0], "#e6dcc2"); m.quad(q[0], q[1], q[2], q[3], "#b9ae92"); cubo(m, -2.5, 2.1, Y + 1.13, Y + 1.16, 2.78, 3.0, "#d9cba6")
    for x in np.arange(-2.5, 2.1, .575).tolist():
        cubo(m, x, x + .28, Y + 1.16, Y + 1.165, 2.80, 2.98, "#3a3530")
    def manequim(x, y, vestido, barra, blusa=None):
        m.torno([(0, .20), (.03, .20), (.05, .03), (.4, .025)], "#8d9296", x, y, 10); m.torno([(.18, .27), (.5, .22), (.95, .17), (1.08, .13), (1.25, .17), (1.42, .16), (1.50, .05), (1.56, .04), (1.58, .01)], vestido, x, y, 12, ry=.75); m.torno([(.17, .285), (.36, .25)], barra, x, y, 12, ry=.75); m.torno([(1.02, .15), (1.1, .15), (1.26, .185), (1.40, .165)], blusa or barra, x, y, 12, ry=.76)
        for s_ in (-1, 1):
            tronco(m, (x + s_ * .16, y, 1.40), (x + s_ * .25, y + .04, .98), .045, .03, "#ead9c4", 6)
    manequim(-.62, Y + .75, "#ece6da", "#c23a30"); manequim(.95, Y + .8, "#2c2f36", "#e8e8e4", "#f0eeea"); circ(-.62, Y + .75, .28); circ(.95, Y + .8, .28)
    m.torno([(0, .20), (.42, .28), (.45, .28), (.45, .02)], "#e6e4dc", 1.85, Y + .8, 10); tronco(m, (1.85, Y + .8, .4), (1.9, Y + .85, 1.5), .03, .02, "#6a5238", 6); circ(1.85, Y + .8, .3)
    for i in range(70):
        a, r, z = g.uniform(0, 6.28), g.uniform(.1, .75), g.uniform(1.1, 2.1); u, v = 1.9 + r * math.cos(a), Y + .85 + r * .7 * math.sin(a); t = g.uniform(0, 6.28); e = g.uniform(.10, .17); A, B, C = (u, v, z), (u + e * math.cos(t), v + e * math.sin(t), z + .03), (u + e * math.cos(t + .9) * .6, v + e * math.sin(t + .9) * .6, z + .08); c = g.choice(("#7fae3e", "#97c24e", "#5f9434")); m.tri([A, B, C], c); m.tri([A, C, B], c)
    # Vizinha da direita: porta de enrolar e toldo azul-escuro.
    cubo(m, X2 + .15, X3 - .2, Y, Y + .05, 0, 2.7, "#3c4650"); [cubo(m, X2 + .15, X3 - .2, Y + .05, Y + .075, z, z + .05, "#56626c") for z in np.arange(.1, 2.65, .13).tolist()]
    q = [(X2, Y, 4.6), (X3, Y, 4.6), (X3, Y + .9, 3.75), (X2, Y + .9, 3.75)]; m.quad(q[3], q[2], q[1], q[0], "#33404e"); m.quad(q[0], q[1], q[2], q[3], "#222b35"); cubo(m, X2 + .1, X3 - .1, Y, Y + .06, 2.75, 3.7, "#27477c")
    for x in (-1.1, 1.4, 5.0):
        vao(m, x, Y + .01, 5.3, 6.4, 1.2, 1, "janela", "#c9ced0")
    m.salvar("brecho_casa"); malha("brecho_casa"); e = Y + .012
    painel((X1, e), (X2 + .1, e), .95, 5.2, "pastilha_branca", 2.4, 2.1); painel((X2 + .1, e), (X3, e), 4.6, 5.2, "pastilha_branca", 2.6, .3); painel((X1, e), (X3, e), 5.2, 6.9, "pastilha_branca", 5, .85); painel((-2.45, Y + .09), (1.95, Y + .09), 3.62, 5.35, "brecho_placa"); painel((-2.35, Y + .09), (-1.1, Y + .09), .92, 2.72, "brecho_lateral")
    m = Malha(); cubo(m, -2.5, 2.0, Y + .03, Y + .085, 3.57, 5.4, "#101113"); cubo(m, -2.4, -1.05, Y + .03, Y + .085, .87, 2.77, "#101113"); cubo(m, X0, X3, Y + .02, 8.6, 0, .05, "#b9b6ad", "#c4c1b8"); m.salvar("brecho_moldura"); malha("brecho_moldura")
    ret(X0, X3, F, Y)
    salvar("infinity-brecho", id_cartografia="53", titulo="Infinity Brechó", centro=centro, giro_graus=giro % 360, raio_visivel=320, raio_colisao=14, distancia_lod=70, excluir_pontos=[[-13.6, 2571.2], [-10.4, 2573.8]], sem_arvores=[[0, 6, 9]],
           spawn={"pos_local": [0, 10.0], "park_local": [-6, 12.5], "foto_frente_local": [0, 13.5], "foto_frente_altura": 2, "foto_iso_local": [10, 20], "foto_iso_altura": 9})


# ---------------------------------------------------------------- Tenda de Umbanda Pai Benedito das Almas
def tenda():
    """Sobrado de pastilha com sacadas marrons, muro branco, portão 543 e a faixa da tenda. O interior não é mostrado."""
    centro, giro = [-117.54, 2604.78], -12.9
    im = Image.new("RGB", (1024, 640), (236, 238, 236)); d = ImageDraw.Draw(im); d.polygon([(0, 0), (90, 0), (30, 640), (0, 640)], fill=(52, 120, 92)); C = (250, 380); c = (58, 72, 82); texto(d, (560, 84), "Tenda de Umbanda", 84, c); texto(d, (560, 176), "Pai Benedito das Almas", 62, c)
    d.ellipse((C[0] - 160, C[1] - 160, C[0] + 160, C[1] + 160), outline=c, width=6); d.ellipse((C[0] - 122, C[1] - 122, C[0] + 122, C[1] + 122), outline=c, width=4); S = [(C[0] + 118 * math.sin(k * math.tau * 2 / 5), C[1] - 118 * math.cos(k * math.tau * 2 / 5)) for k in range(6)]; d.line(S, fill=c, width=6)
    for i, t in enumerate(("Sessões às segundas e quartas", "Rua Dr. Carvalho de Mendonça, 543", "Santos - SP")):
        texto(d, (720, 330 + i * 78), t, 36, c, 540)
    grava(im, "tenda-faixa", 2)
    im = Image.new("RGB", (256, 256), (188, 188, 182)); d = ImageDraw.Draw(im)  # tijolinho branco
    for j in range(16):
        for i in range(-1, 5):
            x = i * 64 + (j % 2) * 32; k = random.Random(i * 31 + j).randint(214, 236); d.rectangle((x + 2, j * 16 + 1, x + 62, j * 16 + 14), fill=(k, k, k - 3))
    im.save(DADOS / "marco-tijolinho-branco.png")
    im = Image.new("RGB", (256, 256), (168, 128, 104)); d = ImageDraw.Draw(im)  # pastilha marrom
    for j in range(16):
        for i in range(16):
            k = random.Random(i * 17 + j * 5).uniform(.88, 1.1); d.rectangle((i * 16 + 1, j * 16 + 1, i * 16 + 14, j * 16 + 14), fill=(int(128 * k), int(74 * k), int(58 * k)))
    im.save(DADOS / "marco-pastilha-marrom.png")
    m, br = Malha(), Malha(); X0, X1, F, Y, H = -6.2, 6.2, -12.0, -3.2, 12.4
    cubo(m, X0, X1, F, Y, 0, H, "#e6e5df", "#a5a196"); cubo(m, X0 - .1, X1 + .1, F - .1, Y + .15, H, H + .5, "#dcd9d0", "#8f8b80")
    for k in range(3):
        z = 3.5 + k * 3.0
        painel((X0, Y + .02), (X1, Y + .02), z, z + 3.0, "pastilha_branca", 6, 1.5)
        for a, b in ((X0 + .1, -.4),):  # sacada
            cubo(br, a, b, Y, Y + 1.25, z + .02, z + .95, "#ffffff"); cubo(m, a - .06, b + .06, Y, Y + 1.32, z - .14, z + .02, "#efede6"); cubo(m, a - .05, b + .05, Y + .05, Y + 1.3, z + .95, z + 1.05, "#efede6"); vao(m, a + 1.5, Y + .03, z + .1, z + 2.3, 1.5, 1, "janela", "#efede6"); vao(m, a + 4.2, Y + .03, z + 1.0, z + 2.2, 1.3, 1, "janela", "#efede6")
        cubo(br, 1.3, 5.9, Y + .02, Y + .1, z + .1, z + 2.9, "#ffffff"); cubo(m, 2.1, 5.2, Y + .1, Y + .13, z + .9, z + 2.4, "#e9e7e0"); cubo(m, 2.2, 5.1, Y + .13, Y + .15, z + 1.0, z + 2.3, "#2f3b44"); cubo(m, 3.6, 3.7, Y + .15, Y + .17, z + 1.0, z + 2.3, "#e9e7e0"); cubo(m, .1, .95, Y, Y + .42, z + 1.3, z + 1.9, "#eceae4")
    cubo(m, X0, X1, Y, -.25, 0, .06, "#a9a59a", "#b5b1a6")
    # Muro da frente com portão de duas folhas.
    T = -.25; cubo(m, X0, -2.7, T - .2, T, 0, 3.4, "#eeeeea", "#dcdad2"); cubo(m, 2.7, X1, T - .2, T, 0, 3.4, "#eeeeea", "#dcdad2"); cubo(m, -2.7, 2.7, T - .2, T, 2.75, 3.4, "#eeeeea", "#dcdad2"); cubo(m, X0 - .05, X1 + .05, T - .26, T + .05, 3.4, 3.5, "#e2e0d8")
    for a, b in ((-2.65, -.03), (.03, 2.65)):
        cubo(m, a, b, T - .12, T - .06, .05, 2.72, "#dfe3e6"); cubo(m, a, a + .12, T - .06, T - .03, .05, 2.72, "#f2f4f5"); cubo(m, b - .12, b, T - .06, T - .03, .05, 2.72, "#f2f4f5"); cubo(m, a, b, T - .06, T - .03, 2.55, 2.72, "#f2f4f5"); [cubo(m, a + .12, b - .12, T - .06, T - .045, z, z + .015, "#b9bfc4") for z in np.arange(.3, 2.5, .22).tolist()]
    cubo(m, -.2, -.14, T, T + .05, 1.0, 1.35, "#7d8488"); m.salvar("tenda_casa"); malha("tenda_casa"); br.salvar("tenda_sacadas"); malha("tenda_sacadas", tex="pastilha_marrom", escala_uv=1.6)
    for a, b in ((X0, -2.7), (2.7, X1)):
        painel((a, T + .012), (b, T + .012), .0, 3.4, "tijolinho_branco", 1.6, 1.7)
    painel((-2.7, T + .012), (2.7, T + .012), 2.75, 3.4, "tijolinho_branco", 2.6, .33)
    im = Image.new("RGB", (192, 96), (226, 230, 232)); d = ImageDraw.Draw(im); texto(d, (96, 48), "543", 84, (34, 38, 44)); im.save(DADOS / "marco-tenda-numero.png"); painel((.3, T - .025), (1.2, T - .025), 2.0, 2.45, "tenda_numero")
    a, b = (-2.6, T + .10), (2.4, T + .10); painel(a, b, 3.55, 6.35, "tenda_faixa"); painel((b[0], T + .08), (a[0], T + .08), 3.55, 6.35, "tenda_faixa")
    for x in (-2.6, 2.4):
        ramo((x, T + .06, 3.4), (x, T + .06, 6.5), .035, "#8d9296")
    ramo((-2.6, T + .06, 6.4), (2.4, T + .06, 6.4), .02, "#8d9296"); ret(X0, X1, F, Y); ret(X0, X1, T - .25, T + .05)
    salvar("tenda-de-umbanda-pai-benedito-das-almas", id_cartografia="76", titulo="Tenda de Umbanda Pai Benedito das Almas", centro=centro, giro_graus=giro % 360, raio_visivel=380, raio_colisao=16, distancia_lod=80, excluir_pontos=[], sem_arvores=[[0, -5, 9]],
           spawn={"pos_local": [0, 1.4], "park_local": [-6, 4], "foto_frente_local": [0, 7], "foto_frente_altura": 2, "foto_iso_local": [12, 16], "foto_iso_altura": 10})


# ---------------------------------------------------------------- Burakos Bar
def burakos():
    """Rua Marquês de Herval: armazéns antigos de portas de enrolar, porta de lambe-lambes e gente na rua."""
    g = random.Random(105); centro, giro = [630.6, 88.83], 209.2
    im = Image.new("RGB", (512, 768), (122, 114, 102)); d = ImageDraw.Draw(im)  # colagem própria, no espírito dos lambes da foto
    for _ in range(260):
        x, y = g.randint(0, 511), g.randint(0, 767); c = g.randint(96, 150); d.line((x, y, x + g.randint(-6, 6), y + g.randint(10, 60)), fill=(c, c - 8, c - 18), width=1)
    d.rectangle((40, 60, 230, 200), fill=(60, 178, 178))
    for x in (100, 160):
        d.ellipse((x - 34, 88, x + 34, 176), fill=(24, 60, 66)); d.ellipse((x - 20, 108, x + 20, 160), fill=(120, 214, 208))
    texto(d, (136, 188), "COM AMOR", 24, (18, 40, 44))
    for k, (x, y, r, t) in enumerate(((330, 70, (238, 232, 220), "ARTE NA RUA"), (300, 250, (226, 92, 58), "SHOW SEXTA"), (60, 240, (240, 206, 70), "FEIRA DE VINIL"), (60, 400, (236, 234, 228), "RESISTIR"), (200, 400, (30, 30, 34), "PUNK"), (340, 420, (188, 70, 132), "MULHERES"), (60, 560, (236, 234, 228), "OCUPE O CENTRO"), (210, 570, (70, 110, 180), "RAP • RODA"), (360, 600, (236, 234, 228), "SANTOS LIVRE"))):
        w, h = 128, 150; d.rectangle((x, y, x + w, y + h), fill=r); f = (240, 238, 230) if sum(r) < 420 else (28, 28, 32); texto(d, (x + w / 2, y + h - 22), t, 22, f, w - 8)
        if k % 3 == 0:
            d.ellipse((x + 30, y + 14, x + 98, y + 96), fill=f); d.ellipse((x + 44, y + 34, x + 84, y + 90), fill=r); [d.ellipse((x + u, y + 54, x + u + 7, y + 62), fill=f) for u in (52, 70)]
        elif k % 3 == 1:
            d.ellipse((x + 24, y + 16, x + 104, y + 96), fill=f); d.ellipse((x + 50, y + 42, x + 78, y + 70), fill=r); d.ellipse((x + 60, y + 52, x + 68, y + 60), fill=f)
        else:
            [d.rectangle((x + 18 + j * 24, y + 90 - v, x + 32 + j * 24, y + 100), fill=f) for j, v in enumerate((30, 66, 44, 74))]
    for _ in range(9):
        x, y = g.randint(10, 440), g.randint(690, 740); d.line([(x + i * 9, y + g.randint(-18, 18)) for i in range(7)], fill=g.choice(((196, 60, 130), (40, 60, 150), (24, 24, 28))), width=5)
    grava(im, "burakos-lambe", 8, 5)
    im = Image.new("RGB", (512, 128), (28, 28, 30)); d = ImageDraw.Draw(im); texto(d, (256, 64), "BURAKOS BAR", 70, (236, 214, 90), 440); grava(im, "burakos-placa", 6)
    m = Malha(); Y = -1.3; F = -19.5; H = 6.4
    trechos = ((-15.6, -7.2, "#c9b98a", "#d9cda4"), (-7.2, .6, "#8f9a72", "#a9b48a"), (.6, 5.6, "#d3c08c", "#e4d6ac"), (5.6, 10.9, "#a08f72", "#b8a888"))
    for i, (a, b, c, k) in enumerate(trechos):
        h = H - (.6 if i == 2 else 0); cubo(m, a, b, F, Y, 0, h, c, "#8a6a52"); cubo(m, a, b, Y - .35, Y + .22, h - .25, h + .05, k); cubo(m, a, b, Y - .3, Y + .05, h + .05, h + .9, c, k); cubo(m, a, b, Y - .3, Y + .12, h + .9, h + 1.02, k); cubo(m, a, b, Y, Y + .06, 0, .5, "#6f675a"); cubo(m, a, a + .28, Y, Y + .1, 0, h, k); cubo(m, b - .28, b, Y, Y + .1, 0, h, k)
        telha_onda(m, a, b, Y - .4, F, h + .1, h + .8, "#8a5a44", .6)
        n = 2 if b - a > 7 else 1
        for j in range(n):
            x = a + (b - a) * (j + .5) / n; w = 1.45
            if (i, j) == (1, 1):
                continue
            cubo(m, x - w - .14, x + w + .14, Y, Y + .09, 0, 3.55, k); cubo(m, x - w, x + w, Y + .09, Y + .1, 0, 3.4, "#59605f"); [cubo(m, x - w, x + w, Y + .1, Y + .13, z, z + .06, "#7a8280" if i % 2 else "#6b6f72") for z in np.arange(.08, 3.35, .16).tolist()]
            cubo(m, x - w + .1, x + w - .1, Y, Y + .05, 4.0, 5.1, "#22272b"); [cubo(m, x - w + .1 + t, x - w + .15 + t, Y + .05, Y + .08, 4.0, 5.1, "#c9b98a") for t in np.arange(0, 2 * w - .2, .3).tolist()]; [cubo(m, x - w + .1, x + w - .1, Y + .05, Y + .08, z, z + .05, "#c9b98a") for z in (4.0, 4.5, 5.05)]
    # O bar: porta aberta com luz, balcão e a porta de lambes ao lado.
    x = -1.35; cubo(m, x - 1.6, x + 1.6, Y, Y + .1, 0, 3.5, "#3a3630"); cubo(m, x - .1, x + 1.45, Y + .1, Y + .105, 0, 3.0, "#e0a24a"); cubo(m, x + .1, x + 1.4, Y + .105, Y + .4, .06, 1.05, "#5a3a26", "#8a5a34")
    for z in (1.6, 2.1, 2.6):
        cubo(m, x + .05, x + 1.4, Y + .105, Y + .2, z, z + .04, "#4a3222"); [m.torno([(z + .04, .035), (z + .22, .035), (z + .28, .014), (z + .33, .014)], g.choice(("#5a3418", "#2f6b3a", "#c9d0d2", "#b3382c")), x + .15 + k * .11, Y + .16, 6) for k in range(12)]
    ramo((-7.0, Y + .1, 5.4), (-7.0, Y + 1.1, 5.4), .03, "#3a3e42"); cubo(m, -7.05, -6.95, Y + .1, Y + .2, 5.2, 5.6, "#3a3e42")
    cubo(m, 1.4, 4.8, Y, Y + .7, 3.62, 3.74, k); grade_ferro(m, (1.4, Y + .68), (4.8, Y + .68), 3.74, .9, "#33373a", .16)
    m.salvar("burakos_casas"); malha("burakos_casas"); painel((x - 1.5, Y + .112), (x - .15, Y + .112), 0, 2.7, "burakos_lambe"); painel((x - 1.5, Y + .115), (x + 1.5, Y + .115), 3.52, 4.27, "burakos_placa"); ret(-15.6, 10.9, F, Y); ret(x + .1, x + 1.4, Y, Y + .4)
    m = Malha()
    for a, b in ((-3.6, 1.6), (.9, 2.0)):
        guarda_sol(m, a, b, "#2c3f9a"); circ(a, b, .12)
    for a, b in ((-3.6, .9), (.9, 1.2), (3.6, .6)):
        cubo(m, a - .4, a + .4, b - .4, b + .4, .70, .75, "#c9a23a"); [cubo(m, a + u - .03, a + u + .03, b + v - .03, b + v + .03, 0, .7, "#b08a2a") for u in (-.33, .33) for v in (-.33, .33)]; circ(a, b, .5); m.torno([(.75, .035), (.93, .035), (1.01, .014), (1.05, .014)], "#5a3418", a + .1, b, 7); cadeira(m, a - .75, b, -90, "#d8b02e"); cadeira(m, a + .75, b, 90, "#d8b02e"); sentado(g, a - .75, b, -90, z=.02)
    for i in range(20):
        r = i % 5; cx, cy = ((-6.5, 1.1), (-1.0, 1.5), (3.4, 2.2), (6.8, 1.0), (-10.5, 1.2))[r]; a = i // 5 * 90 + r * 25; d_ = .62 + .1 * (i % 2); u, v = cx + d_ * math.sin(math.radians(a)), cy + d_ * math.cos(math.radians(a)); em_pe(g, u, v, 180 - a, copo=i % 3 == 0); circ(u, v, .22)
    m.salvar("burakos_gente"); malha("burakos_gente", somente_perto=True)
    salvar("burakos-bar", id_cartografia="105", titulo="Burakos Bar", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=24, distancia_lod=80, excluir_pontos=[[621.8, 97.2], [635.2, 104.1]], sem_arvores=[[0, -8, 12]],
           spawn={"pos_local": [-3, 3.6], "park_local": [-10, 5], "foto_frente_local": [-1, 8], "foto_frente_altura": 2, "foto_iso_local": [-16, 16], "foto_iso_altura": 10})


# ---------------------------------------------------------------- Clube do Choro
def clube_choro():
    """Salão estreito e aberto na Rua XV de Novembro, com a roda à direita, mesas redondas e o painel azul ao fundo."""
    g = random.Random(115); centro, giro = [996.9, 201.8], 146.3
    im = Image.new("RGB", (1024, 320), (26, 44, 118)); d = ImageDraw.Draw(im); d.rectangle((430, 24, 594, 224), fill=(232, 228, 218)); d.ellipse((470, 62, 554, 170), fill=(70, 66, 64)); d.ellipse((478, 84, 546, 168), fill=(196, 188, 176)); d.polygon([(446, 224), (480, 176), (544, 176), (578, 224)], fill=(40, 38, 42)); d.polygon([(470, 92), (512, 54), (556, 94), (540, 86), (486, 86)], fill=(30, 28, 30)); texto(d, (512, 272), "CLUBE DO CHORO DE SANTOS", 62, (226, 190, 110), 980); im.save(DADOS / "marco-choro-painel.png")
    im = Image.new("RGB", (512, 768), (22, 22, 24)); d = ImageDraw.Draw(im); d.ellipse((110, 90, 410, 520), fill=(214, 212, 206)); d.pieslice((90, 60, 430, 380), 180, 360, fill=(34, 34, 36)); d.ellipse((180, 270, 236, 300), fill=(30, 30, 32)); d.ellipse((290, 270, 346, 300), fill=(30, 30, 32)); d.polygon([(256, 300), (236, 380), (284, 380)], fill=(150, 148, 142)); d.arc((200, 370, 320, 450), 10, 170, fill=(30, 30, 32), width=10); d.polygon([(40, 768), (150, 540), (370, 540), (480, 768)], fill=(170, 168, 162)); d.rectangle((0, 0, 511, 767), outline=(20, 20, 20), width=14)
    for t in range(0, 768, 7):
        d.line((0, t, 512, t + 40), fill=(22, 22, 24), width=2)
    im.save(DADOS / "marco-choro-retrato.png")
    im = Image.new("RGB", (1024, 128), (238, 230, 208)); d = ImageDraw.Draw(im); texto(d, (512, 64), "CLUBE DO CHORO", 88, (30, 46, 112)); im.save(DADOS / "marco-choro-placa.png")
    X, Y, F, H = 4.0, 3.0, -8.8, 4.6; m = Malha(); OC, BR = "#dcb878", "#ece6d6"
    cubo(m, -X, X, F, Y, 0, .10, "#8a6a4a", "#7a5238"); [cubo(m, -X + .2, X - .2, F, Y, .10, .101, "#7a5238") for _ in range(1)]
    for k in np.arange(-X + .4, X, .4).tolist():
        cubo(m, k, k + .015, F + .2, Y - .2, .10, .104, "#5a3a28")
    cubo(m, -X, -X + .22, F, Y, 0, H, BR); cubo(m, X - .22, X, F, Y, 0, H, OC); cubo(m, -X, X, F, F + .2, 0, H, BR); cubo(m, -X, X, F, Y, H, H + .25, "#e6e2d6", "#9a968a")
    # Frente de sobrado antigo: suposição, nenhuma foto mostra a fachada.
    for a, b in ((-X, -2.9), (2.9, X)):
        cubo(m, a, b, Y - .3, Y, 0, 3.6, "#e8d9a8")
    cubo(m, -X, X, Y - .3, Y, 3.6, 7.6, "#e8d9a8", "#b5a98a"); cubo(m, -X, X, F, Y - .3, H + .25, 7.4, "#d9cca0", "#8a5a44"); cubo(m, -X - .1, X + .1, Y - .1, Y + .25, 7.5, 7.75, "#f6f1e2"); cubo(m, -X - .05, X + .05, Y - .1, Y + .14, 4.55, 4.7, "#f6f1e2"); cubo(m, -X, X, Y - .25, Y + .05, 7.75, 8.4, "#e8d9a8", "#f6f1e2")
    for a in (-X, X - .3):
        cubo(m, a, a + .3, Y, Y + .08, 0, 7.5, "#f6f1e2")
    cubo(m, -2.9, -2.72, Y - .05, Y + .08, 0, 3.6, "#f6f1e2"); cubo(m, 2.72, 2.9, Y - .05, Y + .08, 0, 3.6, "#f6f1e2"); cubo(m, -2.9, 2.9, Y - .35, Y - .02, 3.15, 3.6, "#6b7074")
    for x in (-2.4, 0, 2.4):
        vao(m, x, Y + .01, 4.85, 6.95, 1.15, 1, "janela", "#f6f1e2", "#35507a"); cubo(m, x - .8, x + .8, Y, Y + .5, 4.72, 4.84, "#f6f1e2"); grade_ferro(m, (x - .8, Y + .48), (x + .8, Y + .48), 4.84, .85, "#2c3338", .14)
    # Fundo: vão do balcão iluminado, quadros, ventiladores e luminárias.
    cubo(m, -X + .22, X - .22, -5.9, -5.75, 2.75, H, "#1a2c76"); cubo(m, -X + .22, -2.7, -5.9, -5.75, 0, 2.75, BR); cubo(m, 2.7, X - .22, -5.9, -5.75, 0, 2.75, OC); cubo(m, -2.6, 2.6, -8.0, -7.5, .1, 1.1, "#8a5a34", "#d9b98a"); cubo(m, -3.6, 3.6, F + .2, F + .24, .1, H, "#f0cf6a")
    for z in (1.6, 2.1, 2.6):
        cubo(m, -2.4, 2.4, F + .24, F + .5, z, z + .04, "#7a5238"); [m.torno([(z + .04, .035), (z + .22, .035), (z + .28, .014), (z + .33, .014)], g.choice(("#5a3418", "#2f6b3a", "#d9dfe0", "#b3382c", "#e0b040")), -2.3 + k * .2, F + .37, 6) for k in range(24)]
    for y in np.arange(-5.0, 2.0, .85).tolist():
        cubo(m, -X + .22, -X + .25, y, y + .5, 1.55, 2.15, "#1e1f22"); cubo(m, -X + .25, -X + .255, y + .06, y + .44, 1.61, 2.09, g.choice(("#d9d6cd", "#b9b4a8", "#8d8a84")))
        if y < -2.6:
            cubo(m, X - .25, X - .22, y, y + .5, 1.55, 2.15, "#1e1f22"); cubo(m, X - .255, X - .25, y + .06, y + .44, 1.61, 2.09, "#cfcabd")
    for y in (-4.5, -1.6, 1.2):
        for x in (-1.6, 1.6):
            ramo((x, y, H), (x, y, 3.75), .012, "#2c2f33"); m.torno([(3.5, .24), (3.75, .05), (3.77, .01)], "#33383c", x, y, 10); m.torno([(3.50, .01), (3.505, .20)], "#fff3cc", x, y, 10); m.torno([(3.44, .02), (3.48, .07), (3.52, .05)], "#fff6da", x, y, 8)
    m.salvar("choro_sala"); malha("choro_sala"); painel((-3.7, -5.74), (3.7, -5.74), 2.78, 4.55, "choro_painel"); painel((X - .24, -.2), (X - .24, -2.4), 1.25, 4.45, "choro_retrato"); painel((-2.7, Y + .06), (2.7, Y + .06), 3.72, 4.4, "choro_placa")
    m = Malha()
    def redonda(x, y):
        m.torno([(.72, .50), (.75, .50), (.755, .01)], "#b98a54", x, y, 16); [cubo(m, x + k * .12 - .004, x + k * .12 + .004, y - math.sqrt(.25 - (k * .12) ** 2), y + math.sqrt(.25 - (k * .12) ** 2), .755, .758, "#7a5230") for k in range(-3, 4)]; [tronco(m, (x + .3 * math.cos(t), y + .3 * math.sin(t), .1), (x - .3 * math.cos(t), y - .3 * math.sin(t), .72), .02, .02, "#8a5f38", 5) for t in (.8, 2.4, 3.9, 5.5)]; circ(x, y, .48)
    for x, y in ((-2.7, 1.5), (-2.7, -.6), (-2.7, -2.7), (-.55, 1.0), (-.55, -3.8)):
        redonda(x, y); q = [(0, 0, -.78), (180, 0, .78), (90, .8, 0)]
        for a, u, v in q[: 2 if x < -2 else 3]:
            cadeira(m, x + u, y + v, a, "#a87844"); g.random() < .7 and sentado(g, x + u, y + v, a, z=.02)
    for y, t, r in ((1.6, None, "#f1f0ea"), (.7, "violao", "#f1f0ea"), (-.2, "cavaquinho", "#e9e6dc"), (-1.1, "pandeiro", "#f1f0ea"), (-2.0, "flauta", "#dfe3e6"), (-2.9, "violao", "#f1f0ea")):
        x = 3.05; cadeira(m, x, y, 90, "#6a4a2e")
        if t:
            sentado(g, x, y, 90, r, "#22262c", t, z=.02)
            tronco(m, (x - 1.0, y, .1), (x - .9, y, 1.0), .012, .012, "#2c2f33", 5); m.quad((x - 1.0, y + .2, .95), (x - 1.0, y - .2, .95), (x - .8, y - .2, 1.22), (x - .8, y + .2, 1.22), "#2c2f33"); m.quad((x - 1.0, y - .2, .952), (x - 1.0, y + .2, .952), (x - .8, y + .2, 1.222), (x - .8, y - .2, 1.222), "#f1efe6")
        circ(x, y, .4)
    m.salvar("choro_gente"); malha("choro_gente", somente_perto=True)
    for a, b in (((-X + .1, F), (-X + .1, Y)), ((X - .1, F), (X - .1, Y)), ((-X, -5.8), (X, -5.8))):
        base.parede_circ(a, b, .3)
    ret(-X, -2.9, Y - .3, Y); ret(2.9, X, Y - .3, Y)
    salvar("clube-do-choro", id_cartografia="115", titulo="Clube do Choro", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=14, distancia_lod=70, excluir_pontos=[[1001.4, 202.1]], sem_arvores=[[0, -2, 8]],
           spawn={"pos_local": [.9, 4.6], "park_local": [-6, 6], "foto_frente_local": [0, 6.5], "foto_frente_altura": 2, "foto_iso_local": [8, 13], "foto_iso_altura": 9})


# ---------------------------------------------------------------- Arte no Dique
def arte_dique():
    """Sede de tijolo aparente e ripas de madeira, com marquise, terraço aberto no andar de cima e roda de percussão no gramado."""
    g = random.Random(122); centro, giro = [-4755.0, 784.5], 141.5
    im = Image.new("RGB", (512, 512), (186, 160, 138)); d = ImageDraw.Draw(im)
    for j in range(32):
        for i in range(-1, 9):
            x = i * 64 + (j % 2) * 32; k = g.uniform(.78, 1.14); d.rectangle((x + 2, j * 16 + 2, x + 61, j * 16 + 14), fill=(int(178 * k), int(98 * k), int(66 * k)))
    grava(im, "tijolo-dique", 8)
    im = Image.new("RGB", (512, 512), (70, 40, 22)); d = ImageDraw.Draw(im)
    for j in range(16):
        x = -g.randint(0, 200)
        while x < 512:
            c = g.randint(140, 320); k = g.uniform(.74, 1.16); d.rectangle((x, j * 32 + 3, x + c - 2, j * 32 + 31), fill=(int(176 * k), int(104 * k), int(52 * k))); [d.line((x, j * 32 + v, x + c - 2, j * 32 + v), fill=(int(150 * k), int(84 * k), int(40 * k))) for v in (10, 19, 26)]; x += c
    grava(im, "ripa-dique", 6)
    im = Image.new("RGB", (256, 640), (232, 226, 206)); d = ImageDraw.Draw(im)
    for i, t in enumerate(("ARTE", "NO", "DIQUE")):
        texto(d, (128, 60 + i * 84), t, 76, (30, 30, 32), 230)
    for i, c in enumerate(((206, 52, 40), (240, 190, 40), (40, 130, 76), (206, 52, 40), (240, 190, 40), (40, 130, 76))):
        d.rectangle((24, 300 + i * 52, 232, 340 + i * 52), fill=c)
    im.save(DADOS / "marco-dique-placa.png")
    im = Image.new("RGB", (1024, 256), (236, 234, 228)); d = ImageDraw.Draw(im); CO = ((226, 60, 120), (60, 170, 200), (246, 200, 50), (90, 180, 90), (240, 120, 50), (130, 80, 170))
    for i, l in enumerate("PERCUSSÃO"):  # grafite próprio, letras gordas
        x = 80 + i * 108; c = CO[i % 6]; f = _fonte(170 - (i % 3) * 14); y = 128 + (-1) ** i * 12; [d.text((x + u, y + v), l, font=f, fill=(24, 24, 28), anchor="mm") for u in (-7, 0, 7) for v in (-7, 0, 7)]; d.text((x, y), l, font=f, fill=c, anchor="mm")
    grava(im, "dique-grafite", 6)
    t, w, m = Malha(), Malha(), Malha(); X, F, Y, H = 8.6, -8.4, 4.0, 8.6; C = "#ffffff"
    # Tijolo: pano da esquerda, fundos e laterais. Madeira: centro da frente e quina direita.
    cubo(t, -X, -4.2, Y - .3, Y, 0, H, C); cubo(t, -X, -X + .3, F, Y, 0, H, C); cubo(t, X - .3, X, F, -.4, 0, H, C); cubo(t, -X, X, F, F + .3, 0, H, C); cubo(w, X - .3, X, -.4, Y, 0, H, C)
    A = ((-4.2, 8.6, 0, 3.6), (-4.2, -3.7, 3.6, H), (-2.6, .8, 3.6, H), (4.3, 4.9, 3.6, H), (8.0, 8.6, 3.6, H), (-3.7, -2.6, 3.6, 4.5), (-3.7, -2.6, 7.3, H), (.8, 4.3, 3.6, 4.7), (4.9, 8.0, 3.6, 4.7), (.8, 4.3, 7.5, H), (4.9, 8.0, 7.5, H))
    [cubo(w, a, b, Y - .28, Y - .02, z0, z1, C) for a, b, z0, z1 in A]
    t.salvar("dique_tijolo"); malha("dique_tijolo", tex="tijolo_dique", escala_uv=2.2); w.salvar("dique_ripas"); malha("dique_ripas", tex="ripa_dique", escala_uv=2.4)
    cubo(m, -X + .3, X - .3, F + .3, Y - .3, 3.5, 3.7, "#b9b4a8"); cubo(m, -X + .3, .6, F + .3, Y - .3, H - .4, H - .15, "#8f8b82"); cubo(m, .5, .7, F + .3, Y - .3, 3.7, H - .4, "#a4573f"); cubo(m, .7, X - .3, F + .3, F + 4.6, 3.7, H - .3, "#a4573f", "#8f8b82")
    for x in np.arange(1.0, 8.2, .62).tolist():  # pérgola do terraço
        cubo(m, x, x + .1, F + 4.6, Y - .3, H - .45, H - .2, "#7a4a28")
    cubo(m, -3.7, -2.6, Y - .26, Y - .2, 4.5, 7.3, "#33424c"); cubo(m, -3.2, -3.12, Y - .2, Y - .1, 4.5, 7.3, "#5a3420")
    for a, b in ((.8, 4.3), (4.9, 8.0)):
        for z in (4.75, 5.05, 5.35, 5.65):
            cubo(m, a, b, Y - .06, Y - .02, z, z + .05, "#d3d7d9")
        [cubo(m, x, x + .05, Y - .08, Y - .03, 4.7, 5.7, "#d3d7d9") for x in np.arange(a, b, .85).tolist()]
    cubo(m, -3.9, X + .5, Y, Y + 2.4, 3.42, 3.62, "#8d877b", "#6d6a62"); cubo(m, -3.95, X + .55, Y + 2.36, Y + 2.46, 3.36, 3.68, "#7a4a28")  # marquise e tirantes
    for x in (-2.8, 2.6, 7.8):
        ramo((x, Y + 2.2, 3.62), (x, Y, 5.2), .025, "#3a3e42"); cilindro(x, Y + 2.15, 0, 3.42, .10, .10, "#3a3e42", 10); circ(x, Y + 2.15, .16)
    for x in (-1.8, 1.4, 5.2):
        vao(m, x, Y - .01, .32, 2.75, 1.5, 1, "porta", "#5a3420", "#33424c")
    cubo(m, -7.9, -4.9, Y, Y + .5, .8, 3.2, "#eceae2"); cubo(m, -7.75, -5.05, Y + .5, Y + .52, .95, 3.05, "#51626c"); [cubo(m, x - .04, x + .04, Y + .52, Y + .56, .95, 3.05, "#eceae2") for x in (-6.85, -5.95)]; cubo(m, -7.75, -5.05, Y + .52, Y + .56, 2.25, 2.33, "#eceae2")
    cubo(m, -4.4, X + .4, Y, Y + 2.0, 0, .30, "#7a4a28", "#a8683a"); [cubo(m, -4.4, X + .4, y, y + .02, .30, .304, "#6a3e20") for y in np.arange(Y + .18, Y + 2, .18).tolist()]; cubo(m, -4.4, X + .4, Y + 2.0, Y + 2.4, 0, .15, "#7a4a28", "#a8683a")
    for s, x in ((-1, -X), (1, X)):  # janelas altas de veneziana nas laterais
        for i, y in enumerate((-7.0, -5.0, -3.0, -1.2, 1.6)):
            for z0, z1 in ((.9, 2.9), (4.6, 7.0)):
                if s > 0 and y > -1.5:
                    continue
                a, b = (x - .02, x + .06) if s > 0 else (x - .06, x + .02); cubo(m, a, b, y - .42, y + .42, z0, z1, "#4a2f1e"); [cubo(m, a - .015 * (s < 0), b + .015 * (s > 0), y - .36, y + .36, z, z + .05, "#8a5a36") for z in np.arange(z0 + .08, z1 - .05, .12).tolist()]
        a, b = (x, x + .08) if s > 0 else (x - .08, x); cubo(m, a, b, F, Y if s < 0 else -.4, 3.5, 3.72, "#7a4a28")
    m.salvar("dique_detalhes"); malha("dique_detalhes"); painel((-1.75, Y), (-.35, Y), 4.3, 7.8, "dique_placa"); ret(-X, X, F, Y)
    # Gramado, muro com grafite, bananeiras e a roda.
    m = Malha(); cubo(m, -12, 12, Y - 13, 9.3, 0, .05, "#9d9a8f", "#a9a69a"); cubo(m, -10.6, 10.6, Y + 2.5, 9.0, .05, .09, "#5f8a38", "#74a046")
    cubo(m, -12.1, -11.9, F, 9.2, 0, 2.3, "#e6e3da"); cubo(m, 11.9, 12.1, F, 9.2, 0, 2.3, "#e6e3da"); base.parede_circ((-12, F), (-12, 9.2), .35); base.parede_circ((12, F), (12, 9.2), .35)
    for k in range(50):
        folhagem_baixa(m, g.choice((g.uniform(-10.8, -9.2), g.uniform(9.2, 10.8))), g.uniform(-7, 8.6), g, g.uniform(.5, 1.0), 9)
    m.salvar("dique_patio"); malha("dique_patio"); painel((-11.88, 9.0), (-11.88, 1.0), .15, 2.15, "dique_grafite"); painel((11.88, 1.0), (11.88, 9.0), .15, 2.15, "dique_grafite")
    for i in range(9):
        a = math.radians(200 + i * 17.5); x, y = .5 + 3.4 * math.cos(a) * 1.25, 8.3 + 2.2 * math.sin(a) * .55; olha = math.degrees(math.atan2(-(.5 - x), 9.5 - y)); em_pe(g, x, y, olha, traje="#2f9a4a" if i % 2 else "#f1f0ea", z=.07, objeto="tambor"); circ(x, y, .3)
    nov = [(h, *mundo(centro, giro, x, y), e) for h, x, y, e in ((7, 10.4, 5.4, "fixa:inga"), (6, -10.4, 6.2, "fixa:palmeira"), (6.5, 10.2, -5, "fixa:jambolao"))]; [circ(x, y, .3) for x, y in ((10.4, 5.4), (-10.4, 6.2))]
    plantar([mundo(centro, giro, x, y) for x, y in ((-12, -9), (12, -9), (12, 9.2), (-12, 9.2))], nov)
    salvar("arte-no-dique-espaco-marielle-franco", id_cartografia="122", titulo="Arte no Dique", centro=centro, giro_graus=giro, raio_visivel=480, raio_colisao=22, distancia_lod=100, excluir_pontos=[[-4753.4, 784.1]], sem_arvores=[],
           spawn={"pos_local": [6, 7.8], "park_local": [-4, 12], "foto_frente_local": [6, 14], "foto_frente_altura": 2, "foto_iso_local": [22, 20], "foto_iso_altura": 13})


# ---------------------------------------------------------------- postos de salvamento da orla
VERM, CAL = "#c13330", "#f6f1e6"


def tex_postos():
    for n in (1, 2, 3, 5):
        im = Image.new("RGB", (512, 128), (246, 241, 230)); texto(ImageDraw.Draw(im), (256, 66), f"POSTO {n}", 104, (193, 45, 42), 470); im.save(DADOS / f"marco-posto-{n}.png")
    pd = np.asarray(Image.open(DADOS / "cine-pedra.png").convert("L"), float) / 255
    for nome, c0, c1 in (("azul", (34, 44, 92), (112, 130, 190)), ("branca", (168, 166, 162), (250, 249, 246))):
        k = np.clip((pd - pd.min()) / (np.ptp(pd) + 1e-6), 0, 1)[..., None]; Image.fromarray((np.array(c0) * (1 - k) + np.array(c1) * k).astype("uint8")).save(DADOS / f"marco-posto-pedra-{nome}.png")
    im = Image.new("RGB", (2048, 160), (246, 241, 230)); texto(ImageDraw.Draw(im), (1024, 84), "CORPO DE BOMBEIROS", 128, (170, 36, 36), 1900); im.save(DADOS / "marco-posto-bombeiros.png")
    im = Image.new("RGB", (512, 320), (246, 244, 238)); d = ImageDraw.Draw(im); texto(d, (256, 38), "CORPO DE BOMBEIROS", 42, (40, 40, 46), 470); d.rectangle((221, 72, 291, 222), fill=(200, 40, 38)); d.rectangle((181, 112, 331, 182), fill=(200, 40, 38)); texto(d, (256, 270), "GUARDA-VIDAS", 58, (40, 40, 46), 470); im.save(DADOS / "marco-posto-cruz.png")
    # Mural da escola pública de surfe: texto do prédio, prancha e onda em desenho próprio.
    im = Image.new("RGB", (768, 896), (244, 242, 236)); d = ImageDraw.Draw(im)
    for i, l in enumerate(("1ª ESCOLA", "PÚBLICA", "DE SURF", "DO BRASIL")):
        texto(d, (384, 90 + i * 92), l, 88, (52, 62, 120), 660)
    for k, c in enumerate(((120, 196, 220), (64, 150, 196), (36, 104, 160))):
        d.polygon([(0, 896)] + [(x, 660 + k * 70 + int(38 * math.sin(x / 88 + k * 1.5))) for x in range(0, 769, 12)] + [(768, 896)], fill=c)
    p = Image.new("RGBA", (768, 896), (0, 0, 0, 0)); q = ImageDraw.Draw(p); q.ellipse((314, 440, 454, 880), fill=(250, 250, 248, 255), outline=(60, 50, 140, 255), width=10); q.rectangle((376, 470, 392, 850), fill=(90, 60, 170, 255)); q.ellipse((336, 700, 432, 790), fill=(240, 150, 50, 255)); p = p.rotate(-52, center=(384, 660)); im.paste(p, (0, 0), p); im.save(DADOS / "marco-posto-mural.png")

    def placa(nome, t1, t2, fundo, cor, faixa):
        im = Image.new("RGB", (1024, 320), fundo); d = ImageDraw.Draw(im); d.polygon([(0, 320), (0, 268), (1024, 200), (1024, 320)], fill=faixa); texto(d, (560, 88), t1, 104, cor, 860); texto(d, (560, 186), t2, 62, cor, 860); texto(d, (120, 270), "Santos", 56, (250, 250, 250) if fundo != (246, 246, 242) else (30, 90, 84), 220); im.save(DADOS / f"marco-{nome}.png")
    placa("posto-gibiteca", "Gibiteca", "Marcel Rodrigues Paes", (246, 246, 242), (30, 140, 124), (52, 176, 152)); placa("posto-radical", "Escola Radical", "de Surfe", (34, 92, 84), (244, 246, 240), (46, 150, 126)); placa("posto-adaptado", "SURF ADAPTADO", "Escola Radical", (24, 128, 150), (246, 248, 244), (20, 92, 128)); placa("posto-nautica", "ESPORTES NÁUTICOS", "Escola de", (30, 74, 140), (246, 248, 244), (52, 116, 190))
    im = Image.new("RGB", (512, 128), (243, 242, 238)); texto(ImageDraw.Draw(im), (256, 66), "POSTO 7", 96, (176, 178, 178), 470); im.save(DADOS / "marco-posto-7.png")
    g = random.Random(9); im = Image.new("RGB", (256, 256), (120, 70, 82)); d = ImageDraw.Draw(im); [d.rectangle((i * 16 + 1, j * 16 + 1, i * 16 + 14, j * 16 + 14), fill=tuple(int(c * g.uniform(.82, 1.12)) for c in (142, 58, 80))) for i in range(16) for j in range(16)]; im.save(DADOS / "marco-pastilha-vinho.png")
    # Painel do Posto 7: remador e surfista em silhueta sobre ondas, desenho próprio.
    im = Image.new("RGB", (640, 896)); d = ImageDraw.Draw(im)
    for y in range(896):
        k = y / 896; d.line((0, y, 640, y), fill=(int(150 - 110 * k), int(200 - 90 * k), int(228 - 60 * k)))
    g = random.Random(7)
    for k in range(7):
        y0 = 260 + k * 92; d.polygon([(0, y0 + 120)] + [(x, y0 + int(26 * math.sin(x / 70 + k * 1.9) + 14 * math.sin(x / 23 + k))) for x in range(0, 641, 8)] + [(640, y0 + 120)], fill=(28 + k * 6 % 40, 92 + (k % 3) * 22, 150 + (k % 2) * 22))
        [d.ellipse((x, y0 + 20 + dy, x + r, y0 + 22 + dy + r // 3), fill=(226, 238, 242)) for x, dy, r in ((g.randint(0, 620), g.randint(-14, 30), g.randint(6, 34)) for _ in range(40))]
    s = (22, 44, 74); d.polygon([(170, 262), (300, 236), (480, 262), (330, 288)], fill=s); d.ellipse((300, 128, 336, 164), fill=s); d.polygon([(296, 166), (344, 166), (350, 246), (294, 246)], fill=s); d.line((214, 120, 430, 236), fill=s, width=9)
    d.polygon([(250, 606), (420, 582), (400, 604)], fill=(240, 240, 234)); d.line((300, 596, 318, 540), fill=s, width=15); d.line((362, 590, 330, 540), fill=s, width=15); d.line((324, 544, 334, 474), fill=s, width=24); d.line((334, 486, 270, 510), fill=s, width=10); d.line((334, 486, 400, 470), fill=s, width=10); d.ellipse((320, 436, 352, 468), fill=s)
    texto(d, (320, 846), "Santos", 84, (246, 248, 246)); im.save(DADOS / "marco-posto-onda.png")


def corrimao(m, pts, z, h=1.0, cor=VERM, passo=1.6, fechado=False, r=.032):
    """Guarda-corpo tubular de três barras ao longo dos pontos; z pode ser uma lista."""
    Z = z if isinstance(z, list) else [z] * len(pts); T = list(zip(pts, Z)); T += T[:1] if fechado else []
    for (a, za), (b, zb) in zip(T, T[1:]):
        c = math.dist(a, b); n = max(1, round(c / passo))
        for k in (.33, .66, 1.):
            tronco(m, (*a, za + k * h), (*b, zb + k * h), r if k == 1 else r * .7, r if k == 1 else r * .7, cor, 5)
        for i in range(n):
            t = i / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); q = za + (zb - za) * t
            if c > .5 or i == 0:
                tronco(m, (*p, q), (*p, q + h), r, r, cor, 5)


def volta(m, r, x, y, z, h=.95, n=16, cor=VERM):
    corrimao(m, [(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n)) for i in range(n)], z, h, cor, 9, True)


def venez(m, x, y, z0, z1, w):
    """Veneziana numa parede lateral x (o sinal de x diz o lado)."""
    s = 1 if x > 0 else -1; f = lambda d0, d1: (min(x + s * d0, x + s * d1), max(x + s * d0, x + s * d1))
    cubo(m, *f(0, .05), y - w / 2 - .07, y + w / 2 + .07, z0 - .07, z1 + .07, "#bab6a8"); cubo(m, *f(0, .06), y - w / 2, y + w / 2, z0, z1, "#282d2b"); [cubo(m, *f(.05, .09), y - w / 2, y + w / 2, z, z + .04, "#9f9d8d") for z in np.arange(z0 + .05, z1 - .03, .12).tolist()]


def posto(n, pre, comp, meia, meia_fundo, frente_ate, caixas, placa, piso, borda, pedra, escada=-1, caminho=0.):
    """Posto de salvamento da orla: bloco baixo com terraço, ponta curva para a praia e torre de guarda-vidas.

    caixas = [(lado, y0, y1, largura, letreiro)], sanitários soltos ao lado do corpo.
    """
    m, det = Malha(), Malha(); F, B = comp / 2, -comp / 2; pf = 3.4; yc = B + pf; ym = frente_ate; W, R = meia, meia_fundo; H, T = 3.6, 3.84
    curva = lambda k=0.: [((R + k) * math.cos(a), yc - (pf + k) * -math.sin(a)) for a in (-i * math.pi / 20 for i in range(1, 20))]
    corpo = [(-W, F), (-W, ym), (-R, ym), (-R, yc - .5), (R, yc - .5), (R, ym), (W, ym), (W, F)] if R < W else [(-W, F), (-W, yc - .5), (W, yc - .5), (W, F)]
    laje = ([(W, F), (W, ym), (R, ym), (R, yc)] if R < W else [(W, F), (W, yc)]) + curva() + ([(-R, yc), (-R, ym), (-W, ym), (-W, F)] if R < W else [(-W, yc), (-W, F)])
    prisma_poli(m, l2._anel(corpo, 1.4), 0, .06, "#b9b3a6", "#c6c0b2")
    # Recesso da porta: paredes à esquerda e à direita, vidro no fundo.
    A, D = -1.95, 1.2
    prisma_poli(m, [(x, min(y, F - .9)) for x, y in corpo], 0, H, CAL); cubo(m, -W, A, F - 1, F, 0, H, CAL); cubo(m, D, W, F - 1, F, 0, H, CAL); cubo(m, A, D, F - 1, F, 2.95, H, CAL)
    prisma_poli(m, laje, 3.0, H, CAL, fundo="#d9d3c6"); prisma_poli(m, l2._anel(laje, .16), H, T, borda, piso, "#d9d3c6")
    cubo(m, A - .15, D + .15, F - .9, F + .9, 2.95, 3.12, borda, "#d8d0c2"); cubo(m, A, D, F - .9, F + .9, .06, .15, "#bdb3a0")
    cubo(m, A + .02, D - .02, F - .94, F - .88, .15, 2.95, "#22302f")
    for x in (A + .05, (A + D) / 2 - .04, D - .13):
        cubo(m, x, x + .08, F - .9, F - .82, .15, 2.95, "#4a5150")
    cubo(m, A, D, F - .9, F - .83, 2.3, 2.38, "#4a5150"); cubo(m, A + .1, D - .1, F - .88, F - .84, 1.18, 1.3, "#2f8a5c")
    painel((A - .1, F + .93), (D + .1, F + .93), 3.14, 4.12, placa) if placa else painel((A - .1, F + .93), (D + .1, F + .93), 3.14, 3.5, "posto_bombeiros")
    cubo(m, A - .1, D + .1, F + .82, F + .92, 3.12, 4.12 if placa else 3.5, CAL)
    painel((D + .06, F), (W, F), .06, 3.0, pedra or "cine_pedra")
    painel((-W, F), (A, F), .06, H, "cine_reboco", .4, 1)
    for i in range(3):
        cubo(det, A - .75, A - .3, F, F + .04, 1.35 + i * .42, 1.65 + i * .42, ("#877661", "#6f6c66", "#a08a5c")[i])
    # Fundo voltado para a praia: portas vermelhas sob a laje curva.
    for x in (-R * .55, R * .55):
        vao(m, x, yc - .5, .1, 2.5, min(2.2, R * .62), -1, "aco", CAL, "#b02e2c")
    N = 16; ang = [math.radians(-18 - i * 144 / N) for i in range(N + 1)]; P = [((R + .03) * math.cos(a), yc + (pf + .03) * math.sin(a)) for a in ang]
    for i in range(N):
        painel(P[i], P[i + 1], 3.0, 3.6, "posto_bombeiros", (i + 1) / N, 1, u0=i / N, off=.05)
    # Torre: coluna, mirante envidraçado e a lâmina com a cruz, voltada para a cidade.
    y = B + 1.75; m.torno([(0, 1.12), (3.0, 1.12)], CAL, 0, y, 24); m.torno([(T, 1.12), (6.05, 1.12), (6.1, 1.4), (6.2, 2.1), (6.2, 2.15, borda), (6.38, 2.15, borda), (6.38, .02, "#d9cfc0")], CAL, 0, y, 28)
    m.torno([(6.38, 1.3), (7.15, 1.3), (7.15, 1.28, "#2c3b40"), (8.0, 1.28, "#2c3b40"), (8.0, 1.32), (8.12, 1.4), (8.14, 2.0, VERM), (8.32, 2.0, VERM), (8.34, 1.1), (8.95, 1.1), (8.95, .02)], CAL, 0, y, 28)
    for i in range(9):
        a = math.radians(-180 + i * 22.5); cubo(m, 1.29 * math.cos(a) - .05, 1.29 * math.cos(a) + .05, y + 1.29 * math.sin(a) - .05, y + 1.29 * math.sin(a) + .05, 7.15, 8.0, CAL)
    cubo(m, -.78, .78, y + .55, y + 1.25, T, 9.55, CAL); cubo(m, -.86, .86, y + .47, y + 1.33, 9.55, 9.67, VERM); cubo(m, -.8, .8, y + 1.18, y + 1.3, 9.67, 10.05, CAL)
    painel((-.8, y + 1.3), (.8, y + 1.3), 9.67, 10.05, f"posto_{n}"); painel((-.66, y + 1.25), (.66, y + 1.25), 7.9, 9.4, "cine_salva"); cubo(m, -.42, .42, y + 1.25, y + 1.29, T, 5.85, VERM)
    a = [math.radians(-58 - i * 16) for i in range(5)]; P = [(1.13 * math.cos(q), y + 1.13 * math.sin(q)) for q in a]; [painel(P[i], P[i + 1], 8.42, 8.85, f"posto_{n}", (i + 1) / 4, 1, u0=i / 4, off=.03) for i in range(4)]
    painel((.75, y - 2.14), (-.75, y - 2.14), 6.42, 7.34, "posto_cruz"); tronco(m, (0, y, 8.9), (0, y, 11.6), .03, .02, "#8d9091", 5)
    volta(det, 2.05, 0, y, 6.38); corrimao(det, l2._anel(laje, -.02), T, 1.02, VERM, 1.7, True)
    # Escada lateral.
    if escada:
        s = escada; y0 = F - 1.6; f = lambda u, v: (min(s * (W + u), s * (W + v)), max(s * (W + u), s * (W + v)))
        for i in range(20):
            cubo(m, *f(0, 1.25), y0 - (i + 1) * .29, y0 - i * .29, .05, .19 * (i + 1) + .03, CAL, VERM)
        yt = y0 - 5.8; cubo(m, *f(0, 1.25), yt - 1.3, yt, .05, T, CAL, VERM); x = s * (W + 1.2); corrimao(det, [(x, y0), (x, yt), (x, yt - 1.25), (s * W, yt - 1.25)], [.1, T, T, T], 1.0, VERM, 1.3); a, b = f(0, 1.25); ret(a, b, yt - 1.3, y0)
    for s, b0, b1, l, t in caixas:
        a = W if R == W or b1 > ym else R; x0, x1 = sorted((s * (a + .75), s * (a + .75 + l))); cubo(m, x0, x1, b0, b1, 0, 2.95, CAL); cubo(m, x0 - .1, x1 + .1, b0 - .1, b1 + .1, 2.95, 3.08, CAL, "#c9c3b6"); ret(x0, x1, b0, b1); vao(m, (x0 + x1) / 2 - s * l * .2, b1, .1, 2.2, .9, 1, "porta", CAL, "#b02e2c")
        for k in (-.5, .5):
            cubo(m, (x0 + x1) / 2 + k - .4, (x0 + x1) / 2 + k + .4, b0 - .05, b0, 2.1, 2.5, "#6d7472"); [cubo(m, (x0 + x1) / 2 + k - .4, (x0 + x1) / 2 + k + .4, b0 - .08, b0 - .04, 2.15 + j * .11, 2.2 + j * .11, "#a9ada8") for j in range(3)]
        venez(m, x1 if s > 0 else x0, (b0 + b1) / 2, 2.0, 2.5, 1.0)
    for s in (-1, 1):
        for k in range(3):
            yy = F - 2.2 - k * (F - max(ym, yc) - 3) / 3 if s != escada else F - 9.6 - k * 2.3
            if yy > max(ym, yc) + .8 and (R == W or yy > ym + .8):
                venez(m, s * W, yy, 1.95, 2.6, 1.05)
        if s != escada:
            yy = F - 4.2; a, b = sorted((s * W, s * (W + .5))); cubo(det, a, b, yy - .55, yy + .55, 2.3, 3.1, "#e5decb"); c = s * (W + .52); [cubo(det, min(c, c + s * .03), max(c, c + s * .03), yy - .5, yy + .5, z, z + .03, "#767774") for z in np.arange(2.36, 3.06, .1).tolist()]
    ret(-W, W, max(ym, yc - .5) if R < W else yc - .5, F - .5); ret(-R, R, yc - .5, max(ym, yc)) if R < W else None; ret(-W, A, F - .6, F); ret(D, W, F - .6, F); circ(0, y, 1.15)
    for s in (-1, 1):
        x = (A - .1, D + .1)[s > 0]; corrimao(det, [(x, F + .4), (x, F + 2.2)], .1, .85, VERM, 1.2)
    det.torno([(.06, .20), (.5, .26), (.5, .02)], "#f0eee8", D + .5, F + .5, 10); folhagem_baixa(det, D + .5, F + .5, random.Random(n), 1.3, 16)
    if caminho:
        cubo(m, A - .9, D + .9, F + 1.3, F + caminho, 0, .055, "#b3ada0", "#bdb7a9")
    m.salvar(f"{pre}_corpo"); malha(f"{pre}_corpo"); det.salvar(f"{pre}_detalhes"); malha(f"{pre}_detalhes")
    return F, B, y


def fecha_posto(slug, n, titulo, centro, giro, F, mais=(), fora=(), lod=110):
    salvar(slug, titulo=titulo, centro=centro, giro_graus=giro, raio_visivel=460, raio_colisao=F + 12, distancia_lod=lod, excluir_pontos=[centro, *fora], sem_arvores=[[0, 0, 7], [0, F - 2, 7], [0, 2 - F, 7], *mais],
           spawn={"pos_local": [-.4, F + 5], "park_local": [6, F + 8], "foto_frente_local": [-.4, F + 12], "foto_frente_altura": 2.4, "foto_iso_local": [16, F + 8], "foto_iso_altura": 10})


def posto1():
    F, B, y = posto(1, "posto1", 24.0, 4.25, 4.25, 0, [(1, -11.8, -4.4, 2.6, "")], None, "#c9bfae", VERM, None)
    fecha_posto("posto-1-guarda-vidas", 1, "Posto 1 (guarda-vidas)", [-1136.9, 4197.1], 178.0, F, fora=[[-1142.2, 4205.4]])


def prancha(m, x, y, z, a, cor, faixa="#f4f2ea", comp=2.4, deitada=True):
    p = Malha(); L = comp / 2
    per = [(-L, .02), (-L * .8, .15), (-L * .3, .26), (L * .3, .27), (L * .75, .18), (L * .95, .07), (L, .01)]
    for (u, a0), (v, b0) in zip(per, per[1:]):
        for s, z0 in ((1, .05), (-1, 0)):
            q = [(-a0, u, z0), (a0, u, z0), (b0, v, z0), (-b0, v, z0)]; p.quad(*(q if s > 0 else q[::-1]), cor)
        p.quad((-a0 * .16, u, .055), (a0 * .16, u, .055), (b0 * .16, v, .055), (-b0 * .16, v, .055), faixa)
        p.quad((a0, u, 0), (b0, v, 0), (b0, v, .05), (a0, u, .05), cor); p.quad((-b0, v, 0), (-a0, u, 0), (-a0, u, .05), (-b0, v, .05), cor)
    if not deitada:
        p.v = [(u, w + v * .12, v + L) for u, v, w in p.v]
    junta(m, p, x, y, z, a)


def posto2():
    F, B, y = posto(2, "posto2", 14.9, 4.65, 4.65, 0, [], "posto_radical", "#b5604c", VERM, "posto_pedra_branca"); g = random.Random(2)
    painel((-4.6, F), (-2.75, F), .35, 3.0, "posto_mural", off=.09)
    # Alunos no terraço e pranchas no gramado, ao lado do prédio.
    m = Malha()
    for i in range(10):
        em_pe(g, g.uniform(-3.6, 3.6), -1.6 + (i % 3) * 2.4 + g.uniform(-.4, .4), g.uniform(-20, 20) + 180, traje=("#2a78b8", "#5a3a96", None)[i % 3], z=3.86)
    for i in range(12):
        a = g.uniform(60, 120); prancha(m, -9.5 - g.uniform(0, 4.5), -4 + i * .75, .09 + i * .008, a, g.choice(("#f4f1e6", "#f0d25a", "#e8e4d6", "#6cb8d0", "#f0a04a")), g.choice(("#2a78b8", "#c8372d", "#2f8a5c")))
    for i in range(4):
        prancha(m, 5.5 + i * .75, 5.8, .06, 0, ("#f0d25a", "#f4f1e6", "#6cb8d0", "#f4f1e6")[i], ("#c8372d", "#2a78b8", "#f4f1e6", "#2f8a5c")[i], 2.5, False)
    cubo(m, 5.0, 8.3, 5.55, 5.62, 1.2, 1.28, "#7a5a3a"); [cubo(m, x, x + .08, 5.5, 5.6, 0, 1.28, "#7a5a3a") for x in (5.0, 6.6, 8.2)]; ret(4.9, 8.4, 5.4, 6.3)
    for x, yy, a in ((-8.2, 7, 100), (-7.4, 5.8, 70), (7, 8.6, 160)):
        em_pe(g, x, yy, a, traje="#2a78b8", z=.05); circ(x, yy, .3)
    m.salvar("posto2_alunos"); malha("posto2_alunos", somente_perto=True)
    # Fonte e estátua da Praça do Surfista.
    m, yf = Malha(), 30.4; m.torno([(0, 8.5), (.48, 8.5), (.52, 8.45), (.52, 7.9), (.30, 7.9)], "#2f3032", 0, yf, 40); m.torno([(.36, 7.95), (.36, 4.2, "#3a7c98"), (.37, 2.2, "#7fb4c4"), (.38, .02, "#bcd8de")], "#2a6684", 0, yf, 40)
    BZ = "#3c3a34"; e = Malha(); e.torno([(0, 1.5), (.5, 1.3), (.62, .8), (.62, .02)], "#4a4842", 0, 0, 12); prancha(e, 0, 0, .74, 90, BZ, "#4c4940", 2.9)
    for a, b, r0, r1 in (((-.62, .02, .8), (-.44, .10, 1.22), .09, .10), ((-.44, .10, 1.22), (-.08, 0, 1.52), .11, .14), ((.52, -.02, .8), (.46, .10, 1.26), .09, .10), ((.46, .10, 1.26), (.06, 0, 1.52), .11, .14), ((0, 0, 1.46), (.14, .06, 2.0), .19, .22), ((.14, .06, 2.0), (.18, .08, 2.16), .08, .07), ((.0, .02, 2.0), (-.42, .14, 1.86), .08, .06), ((-.42, .14, 1.86), (-.84, .2, 1.94), .06, .04), ((.30, .08, 2.0), (.62, .12, 2.22), .08, .06), ((.62, .12, 2.22), (.98, .16, 2.40), .06, .04)):
        tronco(e, a, b, r0, r1, BZ, 8)
    e.torno([(2.12, .03), (2.18, .10), (2.30, .13), (2.42, .09), (2.46, .02)], BZ, .2, .1, 10); e.v = [(u * 1.25, v * 1.25, w * 1.25) for u, v, w in e.v]; junta(m, e, 0, yf, .05, 0)
    for i in range(26):  # jatos em volta da prancha
        a = i * math.tau / 26; r = 1.9; q = (r * math.cos(a), yf + r * math.sin(a)); k = g.uniform(1.0, 1.9); tronco(m, (*q, .36), (q[0] * .9, yf + (q[1] - yf) * .9, k), .05, .025, "#e6f1f3", 4); tronco(m, (q[0] * .9, yf + (q[1] - yf) * .9, k), (q[0] * .62, yf + (q[1] - yf) * .62, k * .7), .025, .05, "#dcebee", 4)
    m.salvar("posto2_fonte"); malha("posto2_fonte"); circ(0, yf, 8.5)
    fecha_posto("posto-2-escola-radical", 2, "Escola Radical de Surfe (Posto 2)", [-209.0, 4183.4], 182.9, F, mais=[[0, yf, 9]])


def posto3():
    F, B, y = posto(3, "posto3", 20.6, 4.75, 4.75, 0, [(1, -5.2, -1.0, 3.2, "ELE"), (-1, -8.6, -4.4, 3.2, "ELA")], "posto_adaptado", "#d2cec4", CAL, "posto_pedra_azul", caminho=2.6); g = random.Random(3); m = Malha()
    for i, c in enumerate(("#e8862e", "#2f9a6a", "#f0c83c")):
        prancha(m, -7.4 - i * .9, F - .6, .08, 8 * i, c, "#33363c", 2.7)
    for x, yy, a in ((-5.4, F - 1.2, 30), (-7.8, F - 2.4, 200), (3.4, F + 1.4, 160)):
        em_pe(g, x, yy, a, traje="#5a3a96" if x < -6 else "#2aa0c4", z=.05); circ(x, yy, .3)
    m.salvar("posto3_alunos"); malha("posto3_alunos", somente_perto=True)
    fecha_posto("posto-3-surfe-adaptado", 3, "Escola de Surfe Adaptado (Posto 3)", [546.3, 4271.0], 188.0, F, mais=[[8, -3, 4], [-8, -6, 4], [0, F + 6, 4]])


def gibiteca():
    F, B, y = posto(5, "posto5", 17.4, 4.7, 3.2, -1.3, [(-1, -7.6, -3.2, 3.6, ""), (1, -7.6, -3.2, 3.6, "")], "posto_gibiteca", "#b5604c", VERM, None, caminho=17); g = random.Random(5); m = Malha()
    for i in range(5):  # bicicletário
        x = 1.9 + i * .55; tronco(m, (x, F + .8, .05), (x, F + .8, .75), .03, .03, "#8d9091", 5); tronco(m, (x, F + 1.5, .05), (x, F + 1.5, .75), .03, .03, "#8d9091", 5); tronco(m, (x, F + .8, .75), (x, F + 1.5, .75), .03, .03, "#8d9091", 5)
    cubo(m, 3.6, 9.4, F + 4.2, F + 5.8, 0, .5, "#5f8a38", "#a8b84a")
    for k in range(40):
        folhagem_baixa(m, g.uniform(3.7, 9.3), g.uniform(F + 4.3, F + 5.7), g, g.uniform(.6, .9), 8, ("#8fae3c", "#a8b84a", "#6a9440"))
    for x, yy, a in ((-3.4, F + 3, 190), (.2, F + 4.6, 180)):
        em_pe(g, x, yy, a, z=.05); circ(x, yy, .3)
    m.salvar("posto5_frente"); malha("posto5_frente", somente_perto=True)
    fecha_posto("gibiteca-marcel-rodrigues-paes", 5, "Gibiteca Marcel Rodrigues Paes (Posto 5)", [1681.5, 4690.9], 213.7, F, mais=[[-7, -5, 4], [7, -5, 4], [0, F + 7, 4]])


def posto7():
    """Posto 7, no Canal 6: escola náutica voltada para a avenida, bloco dos guarda-vidas e torre com pastilha vinho."""
    m, det = Malha(), Malha(); g = random.Random(77); C, V, A = "#f3f2ee", "#8a3a4e", "#a9adae"; F, B, W = 9.6, -9.6, 3.4
    fim = [(W * math.cos(a), B + 2.4 + 2.4 * math.sin(a)) for a in (-i * math.pi / 14 for i in range(15))]; baixo = [(W, 3.6)] + fim + [(-W, 3.6)]
    prisma_poli(m, l2._anel([(W, F), (W, B), (-W, B), (-W, F)], 1.5), 0, .06, "#b9b3a6", "#c6c0b2")
    prisma_poli(m, baixo, 0, 3.2, C); prisma_poli(m, l2._anel(baixo, .1), 3.2, 3.36, "#dcdad4", "#b4b2ac")
    cubo(m, -W, W, 3.6, F, 0, 4.0, C); cubo(m, -W - 1.6, W + 1.6, 4.6, F + .1, 4.0, 4.24, C, "#b4b2ac"); cubo(m, -W - .05, W + .05, 3.5, 4.7, 4.0, 4.24, C, "#b4b2ac")
    ret(-W, W, B + 1.4, F); circ(0, B + 1.7, 1.7); painel((-1.5, F), (1.5, F), .35, 3.75, "posto_onda", off=.03)
    for s in (-1, 1):  # portas da escola e do posto, dos dois lados
        a, b = sorted((s * W, s * (W + .06))); cubo(m, a, b, 5.2, 8.0, .08, 2.75, "#1d2628" if s < 0 else "#6d7274")
        if s > 0:
            [cubo(m, W + .06, W + .09, 5.2, 8.0, .1 + i * .16, .2 + i * .16, "#8a8f90") for i in range(16)]
        else:
            [prancha(det, -W - .12, 5.5 + i * .5, .1, 90, c, "#f4f2ea", 2.5, False) for i, c in enumerate(("#2b62b0", "#2f9a6a", "#e8b52c", "#d8542e", "#2b8ac0"))]
        p, q = ((s * W, 8.2), (s * W, 5.0)) if s > 0 else ((s * W, 5.0), (s * W, 8.2)); painel(p, q, 2.8, 3.55, "posto_nautica", off=.09)
        for yy in (.9, -3.2):
            cubo(m, a, b, yy - .45, yy + .45, .08, 2.2, "#b8323a")
        for yy in (2.4, -1.2, -5.0):
            venez(m, s * W, yy, 1.9, 2.5, .8)
    # Terraço, com guarda-corpo de aço, e a torre.
    corrimao(det, [(W - .1, 4.6), *[(x * .97, y) for x, y in baixo[1:-1]], (-W + .1, 4.6)], 3.36, 1.05, A, 1.5); corrimao(det, [(-W + .1, 4.7), (-W - 1.5, 4.7), (-W - 1.5, F), (W + 1.5, F), (W + 1.5, 4.7), (W - .1, 4.7)], 4.24, 1.05, A, 1.5)
    y = -.4; cubo(m, -1.15, 1.15, y - 1.9, y, 3.3, 8.7, V); painel((1.15, y), (1.15, y - 1.9), 3.4, 8.6, "pastilha_vinho", 2, 5); painel((-1.15, y - 1.9), (-1.15, y), 3.4, 8.6, "pastilha_vinho", 2, 5); cubo(m, -1.2, 1.2, y - 1.95, y, 8.7, 9.1, C, "#c9c7c0")
    m.torno([(3.3, 1.25), (5.6, 1.25), (5.65, 1.55), (6.0, 1.55), (6.0, 1.3, "#2f454e"), (7.4, 1.3, "#2f454e"), (7.4, 1.55), (8.0, 1.6), (9.1, 1.6), (9.1, .02)], C, 0, y + .1, 24)
    [tronco(m, (1.31 * math.cos(a), y + .1 + 1.31 * math.sin(a), 6), (1.31 * math.cos(a), y + .1 + 1.31 * math.sin(a), 7.4), .05, .05, C, 5) for a in (math.radians(i * 30) for i in range(7))]
    a = [math.radians(122 - i * 16) for i in range(5)]; P = [(1.62 * math.cos(q), y + .1 + 1.62 * math.sin(q)) for q in a]; [painel(P[i], P[i + 1], 8.15, 8.75, "posto_7", (i + 1) / 4, 1, u0=i / 4, off=.03) for i in range(4)]
    tronco(m, (0, y - 1, 9.1), (0, y - 1, 11.4), .03, .02, "#8d9091", 5)
    m.salvar("posto7_corpo"); malha("posto7_corpo"); det.salvar("posto7_detalhes"); malha("posto7_detalhes")
    m = Malha()
    for i in range(6):  # caiaques e pranchas no chão
        prancha(m, -W - 4.2 - (i % 2) * .5, -5.5 + i * 1.0, .08, 90 + g.uniform(-8, 8), g.choice(("#2b62b0", "#f0c83c", "#d8542e", "#f4f1e6")), "#33363c", 3.1)
    m.salvar("posto7_caiaques"); malha("posto7_caiaques", somente_perto=True)
    for x, yy, q in ((-W - 2.4, 4.6, 80), (-W - 2.0, 9.0, 120), (W + 2.4, 5.8, 250), (W + 2.8, 7.0, 200)):
        em_pe(g, x, yy, q, traje=("#2a78b8", None)[x > 0], z=.05); circ(x, yy, .3)
    salvar("posto-7-guarda-vidas", titulo="Posto 7 (guarda-vidas e escola náutica)", centro=[3139.6, 5914.9], giro_graus=241.6, raio_visivel=460, raio_colisao=22, distancia_lod=110, excluir_pontos=[[3136.7, 5916.4]], sem_arvores=[[0, 0, 7], [0, 7, 7], [0, -7, 6]],
           spawn={"pos_local": [0, 14], "park_local": [6, 17], "foto_frente_local": [6, 20], "foto_frente_altura": 2.2, "foto_iso_local": [16, 18], "foto_iso_altura": 9})


# ---------------------------------------------------------------- Pinacoteca Benedicto Calixto
def tex_pinacoteca():
    im = Image.new("RGB", (512, 512), (246, 244, 238)); d = ImageDraw.Draw(im)  # cantaria falsa: juntas horizontais e desencontradas
    for j in range(8):
        d.rectangle((0, j * 64, 512, j * 64 + 3), fill=(206, 203, 195)); d.line((0, j * 64 + 5, 512, j * 64 + 5), fill=(255, 254, 250), width=2)
        for i in (0, 1):
            x = i * 256 + (j % 2) * 128; d.rectangle((x, j * 64, x + 2, j * 64 + 64), fill=(214, 211, 203))
    grava(im, "pina-parede", 3)
    im = Image.new("RGB", (256, 512), (244, 242, 236)); d = ImageDraw.Draw(im)  # venezianas brancas fechadas
    d.rectangle((14, 14, 242, 512), fill=(190, 188, 182)); d.rectangle((22, 22, 234, 508), fill=(238, 236, 230))
    for x0 in (30, 132):
        for y0, y1 in ((34, 250), (268, 496)):
            d.rectangle((x0, y0, x0 + 94, y1), fill=(206, 204, 197)); [d.line((x0 + 2, y, x0 + 92, y), fill=(250, 249, 244), width=4) for y in range(y0 + 6, y1 - 2, 10)]
    d.rectangle((126, 22, 130, 508), fill=(176, 174, 168)); im.save(DADOS / "marco-pina-janela.png")
    im = Image.new("RGB", (256, 256), (196, 122, 52)); d = ImageDraw.Draw(im); g = random.Random(4)  # bandeira de vitral âmbar
    for i in range(8):
        for j in range(8):
            c = g.choice(((206, 130, 58), (188, 108, 44), (222, 154, 78), (172, 96, 42))); d.rectangle((i * 32, j * 32, i * 32 + 30, j * 32 + 30), fill=c)
    [d.line((i * 32, 0, i * 32, 256), fill=(52, 44, 40), width=3) for i in range(9)]; [d.line((0, j * 32, 256, j * 32), fill=(52, 44, 40), width=3) for j in range(9)]
    d.rectangle((0, 0, 256, 18), fill=(66, 104, 150)); d.ellipse((58, 48, 198, 148), fill=(52, 44, 40)); d.ellipse((66, 56, 190, 140), fill=(150, 196, 216)); d.polygon([(70, 112), (110, 84), (140, 104), (186, 96), (184, 118), (150, 138), (106, 138)], fill=(64, 116, 92)); d.arc((10, 120, 246, 250), 10, 170, fill=(44, 90, 60), width=9)
    im.save(DADOS / "marco-pina-vitral.png")
    im = Image.new("RGB", (2048, 128), (246, 244, 238)); texto(ImageDraw.Draw(im), (1024, 66), "FUNDAÇÃO PINACOTECA BENEDICTO CALIXTO", 82, (92, 92, 96), 1960); im.save(DADOS / "marco-pina-nome.png")
    im = Image.new("RGB", (256, 896), (226, 112, 44)); d = ImageDraw.Draw(im); texto(d, (128, 70), "PINACOTECA", 40, (250, 246, 236), 230); d.ellipse((38, 180, 218, 360), fill=(92, 40, 30)); d.ellipse((78, 220, 178, 320), fill=(240, 196, 96)); d.polygon([(128, 520), (50, 450), (60, 570), (128, 540), (196, 570), (206, 450)], fill=(60, 110, 190)); texto(d, (128, 700), "EXPOSIÇÃO", 40, (250, 246, 236), 230); texto(d, (128, 760), "ENTRADA GRATUITA", 30, (250, 246, 236), 230); im.save(DADOS / "marco-pina-faixa.png")
    im = Image.new("RGB", (512, 512), (62, 60, 58)); d = ImageDraw.Draw(im)  # calçamento escuro de pedra
    for i in range(33):
        for j in range(33):
            k = g.uniform(.75, 1.25); x, y = i * 16 + (j % 2) * 8 - 8, j * 16; d.rectangle((x + 1, y + 1, x + 14, y + 14), fill=(int(88 * k), int(86 * k), int(84 * k)))
    grava(im, "pina-piso", 6)
    im = Image.new("RGB", (256, 256), (150, 74, 52)); d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(8):
            k = g.uniform(.82, 1.14); d.rectangle((i * 32 + 2, j * 32, i * 32 + 29, j * 32 + 27), fill=(int(166 * k), int(84 * k), int(58 * k))); d.line((i * 32 + 10, j * 32, i * 32 + 10, j * 32 + 26), fill=(int(190 * k), int(104 * k), int(76 * k)), width=5)
    grava(im, "pina-telha", 5)


def guarda_anel(m, a, b, z, h=.95, cor="#f2f0ea", poste=True):
    """Balaustrada de argolas de concreto, como a do casarão, vazada de verdade."""
    c = math.dist(a, b); ex, ey = (b[0] - a[0]) / c, (b[1] - a[1]) / c; nx, ny = -ey, ex; n = max(1, round(c / .46)); p = lambda t, s, w: (a[0] + ex * t + nx * s, a[1] + ey * t + ny * s, w)
    for z0, z1, e in ((z, z + .13, .11), (z + h - .13, z + h, .13)):
        for s in (-1, 1):
            q = [p(0, s * e, z0), p(c, s * e, z0), p(c, s * e, z1), p(0, s * e, z1)]; m.quad(*(q if s < 0 else q[::-1]), cor)
        m.quad(p(0, -e, z1), p(c, -e, z1), p(c, e, z1), p(0, e, z1), cor)
    k = c / n; H = h - .26; N = 10
    for i in range(n):
        t = (i + .5) * k; o = lambda q, f, s: p(t + math.cos(q) * k * .5 * f, s * .045, z + .13 + H / 2 + math.sin(q) * H * .5 * f)
        for j in range(N):
            u, v = j * math.tau / N, (j + 1) * math.tau / N
            for s in (-1, 1):
                q = [o(u, 1, s), o(v, 1, s), o(v, .62, s), o(u, .62, s)]; m.quad(*(q if s < 0 else q[::-1]), cor)
            m.quad(o(u, .62, -1), o(v, .62, -1), o(v, .62, 1), o(u, .62, 1), tuple(rgb(cor) * .86))
    if poste:
        for q in (a, b):
            cubo(m, q[0] - .16, q[0] + .16, q[1] - .16, q[1] + .16, z, z + h + .1, cor)


def banco_curvo(m, x, y, giro):
    """Banco de jardim curvo, com volutas e pés de garra, da foto da pessoa."""
    p = Malha(); C, S = "#e9e5dd", "#d3cec4"; N = 12; A = [math.radians(200 + i * 140 / N) for i in range(N + 1)]; f = lambda r, a, z: (r * math.cos(a), r * math.sin(a) * .8 + .75, z)
    for a, b in zip(A, A[1:]):
        for r0, z0, r1, z1, c in ((1.22, .0, 1.22, .42, S), (1.22, .42, 1.30, .95, C)):
            p.quad(f(r1, a, z1), f(r1, b, z1), f(r0, b, z0), f(r0, a, z0), c); p.quad(f(r0, a, z0), f(r0, b, z0), f(r1, b, z1), f(r1, a, z1), c)
        p.quad(f(1.30, a, .95), f(1.30, b, .95), f(1.16, b, .97), f(1.16, a, .97), C); p.quad(f(1.16, b, .97), f(1.16, a, .97), f(1.10, a, .46), f(1.10, b, .46), C); p.quad(f(1.16, a, .97), f(1.16, b, .97), f(1.10, b, .46), f(1.10, a, .46), C)
        p.quad(f(.68, a, .46), f(.68, b, .46), f(1.12, b, .46), f(1.12, a, .46), C); p.quad(f(1.12, a, .46), f(1.12, b, .46), f(.68, b, .46), f(.68, a, .46), C); p.quad(f(.68, a, .36), f(.68, b, .36), f(.68, b, .46), f(.68, a, .46), S); p.quad(f(.68, b, .36), f(.68, a, .36), f(.68, a, .46), f(.68, b, .46), S)
    for a in (A[0], A[-1]):
        u, v, _ = f(.95, a, 0); cubo(p, u - .13, u + .13, v - .30, v + .30, 0, .46, S); q = Malha(); q.torno([(-.15, .02), (-.15, .17), (.15, .17), (.15, .02)], C, 0, 0, 12); q.v = [(c, a0, b0) for a0, b0, c in q.v]; junta(p, q, u, v + .22, .60); tronco(p, (u, v + .28, .30), (u, v + .36, .02), .09, .07, C, 6)
    junta(m, p, x, y, 0, giro)


def vaso(m, x, y, g, h=1.25, z=0):
    m.torno([(z, .30), (z + .08, .30), (z + .12, .17), (z + h - .42, .15), (z + h - .34, .26), (z + h - .24, .46), (z + h, .58), (z + h, .5), (z + h - .06, .02, "#5a4a38")], "#eceae2", x, y, 16); p = Malha(); folhagem_baixa(p, 0, 0, g, .7, 20, ("#5d8a3c", "#7aa04a", "#4a7434")); junta(m, p, x, y, z + h - .08)


def poste_globos(m, x, y):
    C = "#3f4a4c"; tronco(m, (x, y, 0), (x, y, .7), .16, .11, C, 10); tronco(m, (x, y, .7), (x, y, 3.5), .07, .055, C, 8); m.torno([(3.72, .02), (3.76, .16), (3.96, .24), (4.16, .16), (4.2, .02)], "#f7f5ec", x, y, 10); tronco(m, (x, y, 3.5), (x, y, 3.74), .05, .05, C, 6)
    for i in range(4):
        a = i * math.pi / 2 + .4; u, v = x + .62 * math.cos(a), y + .62 * math.sin(a); tronco(m, (x, y, 2.95), (x + .4 * math.cos(a), y + .4 * math.sin(a), 2.85), .035, .035, C, 5); tronco(m, (x + .4 * math.cos(a), y + .4 * math.sin(a), 2.85), (u, v, 3.2), .035, .035, C, 5); m.torno([(3.18, .02), (3.22, .12), (3.37, .18), (3.52, .12), (3.55, .02)], "#f7f5ec", u, v, 9)


def pinacoteca():
    """Casarão branco de 1900: ala de dois andares, varanda com vitrais âmbar, canto redondo e duas escadas de mármore."""
    tex_pinacoteca(); g = random.Random(70); centro, giro = [1843.3, 4686.2], 35.0; B, S = "#f3f1eb", "#dcd9d1"
    p, m, det = Malha(), Malha(), Malha(); Z1, Z2, Z3, ZT = 1.45, 5.95, 10.2, 11.0; RX, RY, RR = 5.8, 4.8, 3.2
    corpo = [(-8.5, 8.6), (-3.6, 8.6), (-3.6, 4.4), (4.2, 4.4), (4.2, 1.6), (7.4, 1.6), (7.4, -9.5), (-8.5, -9.5)]
    prisma_poli(p, corpo, Z1, Z3, "#ffffff"); p.salvar("pina_paredes"); malha("pina_paredes", tex="pina_parede", escala_uv=3.4)
    of = lambda k: l2._anel(corpo, k)
    prisma_poli(m, of(.10), 0, Z1 - .12, B); prisma_poli(m, of(.17), Z1 - .12, Z1 + .06, S, B); prisma_poli(m, of(.09), Z2 - .22, Z2 + .02, S, B)
    prisma_poli(m, of(.12), Z3 - .25, Z3, B, B, S); prisma_poli(m, of(.42), Z3, Z3 + .22, B, B, S); prisma_poli(m, of(.05), Z3 + .22, ZT, B); prisma_poli(m, of(.13), ZT, ZT + .12, B, "#d8d5cc", S)
    q = l2._anel(corpo)
    for a, b in zip(q, q[1:] + q[:1]):  # pináculos do parapeito
        n = max(1, round(math.dist(a, b) / 2.6))
        for i in range(n):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; cubo(m, x - .2, x + .2, y - .2, y + .2, ZT - .5, ZT + .34, B); m.torno([(ZT + .34, .17), (ZT + .5, .2), (ZT + .66, .02)], B, x, y, 7)
    for i in range(12):  # concha do frontão da ala
        a, b = math.pi * i / 12, math.pi * (i + 1) / 12; f = lambda t, y: (-6.05 + 1.5 * math.cos(t), y, ZT + .1 + .85 * math.sin(t)); m.tri([(-6.05, 8.72, ZT + .1), f(b, 8.72), f(a, 8.72)][::-1], B); m.tri([(-6.05, 8.5, ZT + .1), f(b, 8.5), f(a, 8.5)], S); m.quad(f(a, 8.72), f(b, 8.72), f(b, 8.5), f(a, 8.5), B); tronco(m, (-6.05, 8.76, ZT + .15), (f(a, 0)[0] * .92 - 6.05 * .08, 8.76, ZT + .1 + .75 * math.sin(a)), .05, .03, S, 4)
    # Telhado de quatro águas atrás do parapeito.
    t = Malha(); T = lambda x0, x1, y0, y1, z0, z1: [t.quad(*v, "#ffffff") for v in (((x1, y1, z0), (x0, y1, z0), (x0 + 4.4, (y0 + y1) / 2 + .8, z1), (x1 - 4.4, (y0 + y1) / 2 + .8, z1)), ((x0, y0, z0), (x1, y0, z0), (x1 - 4.4, (y0 + y1) / 2 + .8, z1), (x0 + 4.4, (y0 + y1) / 2 + .8, z1)), ((x0, y1, z0), (x0, y0, z0), (x0 + 4.4, (y0 + y1) / 2 + .8, z1), (x0 + 4.4, (y0 + y1) / 2 + .8, z1)), ((x1, y0, z0), (x1, y1, z0), (x1 - 4.4, (y0 + y1) / 2 + .8, z1), (x1 - 4.4, (y0 + y1) / 2 + .8, z1)))]
    prisma_poli(m, of(-.3), ZT - .6, ZT - .5, S, "#8a5a46"); T(-8.0, 6.9, -9.0, 4.0, ZT - .5, 13.6)
    t.salvar("pina_telhado"); malha("pina_telhado", tex="pina_telha", escala_uv=2.0)

    def jan(x, y, lado, w, z0, z1, balcao=False):
        k = {"f": ((x - w / 2, y), (x + w / 2, y)), "t": ((x + w / 2, y), (x - w / 2, y)), "d": ((x, y + w / 2), (x, y - w / 2)), "e": ((x, y - w / 2), (x, y + w / 2))}[lado]; painel(*k, z0, z1, "pina_janela", off=.05)
        nx, ny = {"f": (0, 1), "t": (0, -1), "d": (1, 0), "e": (-1, 0)}[lado]; ax, ay = abs(ny), abs(nx)
        def cx(u0, u1, d1, a, b, c=B):
            q0 = (x + ax * u0 + min(0, nx * d1), x + ax * u1 + max(0, nx * d1)); q1 = (y + ay * u0 + min(0, ny * d1), y + ay * u1 + max(0, ny * d1)); cubo(m, *q0, *q1, a, b, c)
        for s in (-1, 1):
            cx(s * (w / 2 + .1) - .1, s * (w / 2 + .1) + .1, .10, z0 - .1, z1 + .1)
        cx(-w / 2 - .22, w / 2 + .22, .16, z1 + .08, z1 + .24); cx(-w / 2 - .22, w / 2 + .22, .18, z0 - .2, z0 - .06); cx(-.32, .32, .13, z1 + .24, z1 + .46)
    for z0, z1 in ((2.35, 4.95), (6.95, 9.35)):
        jan(-6.05, 8.6, "f", 2.2 if z0 < 3 else 1.9, z0, z1)
        for y in (6.2, 3.2, -4.6, -7.4):
            jan(-8.5, y, "e", 1.25, z0, z1)
        for x in (-6.6, -3.4, -.4, 2.6, 5.6):
            jan(x, -9.5, "t", 1.25, z0, z1)
    for x in (-2.3, .3, 2.9):
        jan(x, 4.4, "f", 1.0, 6.9, 8.7)
    for y in (.2, -2.6, -5.4, -8.0):
        jan(7.4, y, "d", 1.15, 6.7, 9.2)
    jan(5.8, 1.6, "f", 1.1, 6.4, 8.9)
    # Balcão curvo da ala, com a mísula rendada.
    N = 10; C = [(-6.05 + 1.5 * math.cos(math.pi - i * math.pi / N), 8.6 + .85 * math.sin(i * math.pi / N)) for i in range(N + 1)]; prisma_poli(m, C, 5.75, 5.98, B, B, S)
    for i in range(6):
        k = 1 - (i + 1) * .15; prisma_poli(m, [(-6.05 + (x + 6.05) * k, 8.6 + (y - 8.6) * k) for x, y in C], 5.75 - (i + 1) * .13, 5.75 - i * .13, (B, S)[i % 2], None, S)
    [guarda_anel(det, a, b, 5.98, .85, B, False) for a, b in zip(C[::2], C[2::2])]
    # Varanda: piso, laje, canto redondo.
    disco = lambda r: [(RX + r * math.cos(i * math.tau / 32), RY + r * math.sin(i * math.tau / 32)) for i in range(32)]
    from shapely.geometry import Polygon, box as caixa
    varanda = Polygon(disco(RR)).union(caixa(-3.6, 4.3, RX, 7.4)).union(caixa(4.1, -.5, 8.7, RY)); an = lambda k: list(varanda.buffer(k, join_style=2).exterior.coords)[:-1]
    prisma_poli(m, an(0), 0, Z1 - .1, B); prisma_poli(m, an(.1), Z1 - .1, Z1 + .05, S, "#c9b9a0"); prisma_poli(m, an(.02), 5.45, 5.75, B, None, "#e6e3da"); prisma_poli(m, an(.18), 5.75, Z2, S, "#cfcbc1", S)
    ang = [math.radians(a) for a in (152, 118, 90, 62, 34, 6, -22)]; R = [(RX + (RR - .22) * math.cos(a), RY + (RR - .22) * math.sin(a)) for a in ang]
    F = [(-3.35, 7.2), (-1.55, 7.2), (.35, 7.2)]; D = [(8.5, 1.5), (8.5, -.3)]

    def coluna(x, y, w=.17):
        cubo(m, x - w - .07, x + w + .07, y - w - .07, y + w + .07, Z1, Z1 + .95, B); cubo(m, x - w, x + w, y - w, y + w, Z1 + .95, 5.2, B); cubo(m, x - w - .06, x + w + .06, y - w - .06, y + w + .06, 5.1, 5.45, S)

    def vitral(a, b):
        """Bandeira pendente de vitral, recortada em arco, visível dos dois lados."""
        c = math.dist(a, b); u = .2 / c; e = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); n = 14
        for i in range(n):
            t0, t1 = u + (1 - 2 * u) * i / n, u + (1 - 2 * u) * (i + 1) / n; k = (i + .5) / n; z = 4.62 - .42 * math.sin(math.pi * k) + .12 * abs(math.sin(2 * math.pi * k)); painel(e(t0), e(t1), z, 5.45, "pina_vitral", (i + 1) / n, (5.45 - z) / 1.2, u0=i / n, off=0); painel(e(t1), e(t0), z, 5.45, "pina_vitral", 1 - i / n, (5.45 - z) / 1.2, u0=1 - (i + 1) / n, off=0)
    for x, y in F + [(-1.05, 7.2), (.85, 7.2)] + R + D:
        coluna(x, y)
    for a, b in ((F[0], F[1]), ((-1.05, 7.2), F[2]), ((.85, 7.2), (2.75, 7.2)), *zip(R, R[1:]), (R[-1], D[0]) , (D[0], D[1])):
        vitral(a, b)
    [guarda_anel(det, a, b, Z1 + .05, .9, B, False) for a, b in ((F[0], F[1]), ((-1.55, 7.2), (.35, 7.2)), *zip(R, R[1:]))]
    borda = [(-3.5, 7.3), (-1.3, 7.3), (.9, 7.3), (2.9, 7.3)] + [(RX + (RR + .02) * math.cos(math.radians(a)), RY + (RR + .02) * math.sin(math.radians(a))) for a in range(118, -30, -22)] + [(8.6, 1.4), (8.6, -.4)]
    [guarda_anel(det, a, b, Z2, .95, B) for a, b in zip(borda, borda[1:])]
    for x in (-2.4, .2, 2.6):  # portas de dentro da varanda
        vao(m, x, 4.42, Z1 + .05, 4.6, 1.15, 1, "porta", B, "#4a2f22")
    cubo(m, 5.1, 6.5, 1.6, 1.68, Z1 + .05, 4.6, "#4a2f22"); painel((5.2, 1.6), (6.4, 1.6), 3.0, 4.5, "pina_vitral", off=.1)
    P = [(RX + (RR + .2) * math.cos(math.radians(124 - i * 10)), RY + (RR + .2) * math.sin(math.radians(124 - i * 10))) for i in range(13)]; [painel(P[i], P[i + 1], 5.47, 5.74, "pina_nome", (i + 1) / 12, 1, u0=i / 12, off=-.12) for i in range(12)]
    painel((-1.0, 7.42), (.05, 7.42), 2.6, 6.6, "pina_faixa", off=.16)
    # Ala direita e passagem coberta da esquerda, de um andar, com terraço.
    for x0, x1, y0, y1 in ((7.4, 9.7, -7.2, -.6), (-10.7, -8.5, -3.4, 1.8)):
        cubo(m, x0, x1, y0, y1, 0, 5.6, B); cubo(m, x0 - .15, x1 + .15, y0 - .15, y1 + .15, 5.6, 5.9, S, "#8d8a84"); xe = x1 if x1 > 0 else x0; s = 1 if x1 > 0 else -1
        guarda_anel(det, (xe, y0), (xe, y1), 5.9, .9, B); [guarda_anel(det, (x0 if s < 0 else x0 + .2, y), (x1 if s > 0 else x1 - .2, y), 5.9, .9, B) for y in (y0, y1)]
        for i in range(3):
            y = y0 + (y1 - y0) * (i + .5) / 3; painel(*(((xe, y + .6), (xe, y - .6)) if s > 0 else ((xe, y - .6), (xe, y + .6))), 2.2, 5.0, "pina_vitral", 1, 2, off=.05)
        ret(x0, x1, y0, y1)
    # Óculos rendilhados do porão.
    for x, y in [(x, 8.72) for x in (-7.4, -4.7)] + [(x, 7.42) for x in (-2.6, -.6)]:
        for i in range(8):
            a, b = math.pi * i / 8, math.pi * (i + 1) / 8; m.tri([(x, y, .45), (x + .42 * math.cos(b), y, .45 + .4 * math.sin(b)), (x + .42 * math.cos(a), y, .45 + .4 * math.sin(a))][::-1], "#4c4a46"); tronco(m, (x, y + .02, .47), (x + .4 * math.cos(a), y + .02, .47 + .38 * math.sin(a)), .02, .02, B, 4)
        cubo(m, x - .5, x + .5, y - .02, y + .05, .36, .45, B)

    # Escadas de mármore, alargando para baixo, com corrimão em voluta.
    def escada(x, y, giro, w=1.05):
        e, r = Malha(), Malha(); n = 8
        for i in range(n):
            k = w + (i / n) ** 2 * .75; z = (Z1 + .05) * (n - i) / (n + 1); cubo(e, -k, k, i * .32, (i + 1) * .32 + .03, 0, z, "#e9e7e1", "#d5d6d8"); cubo(e, -k - .02, k + .02, (i + 1) * .32 - .02, (i + 1) * .32 + .06, z - .05, z + .012, "#c3c6ca")
        e.torno([(0, 1.95), (.13, 1.95), (.13, .02)], "#dcdcda", 0, n * .32 - .1, 20, ry=.45)
        for s in (-1, 1):
            Q = [(s * (w + .12 + (i / 6) ** 2 * .8), i * .43, (Z1 + .1) * (1 - i / 7) * .98) for i in range(7)]
            for a, b in zip(Q, Q[1:]):
                tronco(e, (a[0], a[1], a[2] + .9), (b[0], b[1], b[2] + .86), .10, .10, B, 7); tronco(e, (a[0], a[1], a[2] + .12), (b[0], b[1], b[2] + .1), .09, .09, B, 6); c = tuple((u + v) / 2 for u, v in zip(a, b))
                for j in range(8):
                    u, v = j * math.tau / 8, (j + 1) * math.tau / 8; h = lambda t: (c[0], c[1] + .19 * math.cos(t), c[2] + .5 + .30 * math.sin(t)); tronco(e, h(u), h(v), .045, .045, B, 4)
            u, v, z = Q[-1]; e.torno([(0, .24), (.2, .26), (.5, .17), (.8, .22), (1.0, .27), (1.2, .2), (1.28, .02)], B, u, v + .12, 10); e.torno([(.34, .02), (.42, .13), (.56, .15), (.66, .02)], S, u, v + .3, 8)
        junta(m, e, x, y, 0, giro)
    escada(1.75, 7.4, 0); escada(8.7, .5, -90)
    ret(-8.6, -3.6, -9.5, 8.7); ret(-3.6, 5.8, -9.5, 7.5); ret(4.2, 8.8, -9.5, 4.8); circ(RX, RY, RR + .1); ret(.3, 3.2, 7.4, 10.1); ret(8.7, 11.4, -1.0, 2.0)
    m.salvar("pina_casa"); malha("pina_casa"); det.salvar("pina_balaustres"); malha("pina_balaustres")

    # Jardim.
    X0, X1, Y0, Y1 = -15.0, 17.5, -14.5, 21.5; ch, j, jd = Malha(), Malha(), Malha(); ch.quad((X0, Y0, .05), (X1, Y0, .05), (X1, Y1, .05), (X0, Y1, .05), "#ffffff"); ch.salvar("pina_chao"); malha("pina_chao", tex="pina_piso", escala_uv=-2.2)
    def canteiro(pts):
        prisma_poli(j, l2._anel(pts, .14), .05, .17, "#8d8377", "#9a9084"); prisma_poli(j, pts, .1, .2, "#5f8a38", "#6f9a42")
    ov = lambda x, y, rx, ry, n=24: [(x + rx * math.cos(i * math.tau / n), y + ry * math.sin(i * math.tau / n)) for i in range(n)]
    for pts in (ov(-1.2, 15.6, 4.3, 2.0), ov(6.3, 15.9, 2.2, 1.7), ov(11.9, 14.6, 2.6, 2.4), [(-8.4, 9.1), (-.4, 9.1), (-1.2, 11.0), (-4, 11.9), (-8.4, 11.5)], [(X0 + .3, 13.2), (-7.8, 13.6), (-7.2, 17.6), (-9.2, 20.9), (X0 + .3, 20.9)], [(X0 + .3, -13.8), (-12.0, -13.8), (-12.0, -1), (X0 + .3, -1)], [(X0 + .3, 6.8), (-10.6, 6.8), (-10.6, 11.6), (X0 + .3, 11.6)], [(12.8, 4), (X1 - .3, 4), (X1 - .3, 11.4), (13.6, 11.4)], [(-5.6, 18.9), (12.6, 18.9), (12.6, 20.9), (-5.6, 20.9)]):
        canteiro(pts)
    vaso(j, -1.2, 15.6, g, 1.55, .2); circ(-1.2, 15.6, .6); vaso(j, 3.9, 9.4, g, .85); circ(3.9, 9.4, .5); vaso(j, 6.4, 9.0, g, .85); circ(6.4, 9.0, .5)
    for x, y, h, n in ((-6.6, 10.2, 1.7, 46), (-2.2, 10.0, 1.6, 40), (6.3, 15.9, 1.0, 40), (11.9, 14.6, 1.8, 56), (15.2, 7.4, 2.0, 60), (-13.2, 9.2, 1.7, 46), (-13.6, -5, 1.8, 46), (-13.4, -10, 2.0, 46)):
        folhagem_baixa(jd, x, y, g, h, n)
    for _ in range(70):
        x = g.uniform(-5.3, 12.3); folhagem_baixa(jd, x, g.uniform(19.2, 20.7), g, g.uniform(.5, .9), 9, ("#4f7a34", "#6a9440", "#7a2f48") if g.random() < .3 else ("#4f7a34", "#6a9440", "#39622a"))
    for _ in range(26):
        folhagem_baixa(jd, g.uniform(X0 + .8, -8.4), g.uniform(14.2, 20.4), g, g.uniform(.5, 1.1), 9)
    for x, y, r in [(-10 + .1 * i, 13.9 + i * .62, .42) for i in range(6)] + [(-4.6 + i * .8, 19.2, .4) for i in range(21)] + [(-13.6, 7.6 + i * .9, .45) for i in range(4)] + [(13.6 + i * .8, 10.8, .4) for i in range(4)]:
        k = g.uniform(.85, 1.15); j.torno([(.15, r * .7), (.35, r * 1.1), (.62 * k, r), (.82 * k, r * .55), (.88 * k, .02)], g.choice(("#4d7a34", "#5d8a3c", "#6f9442")), x, y, 8, variar=.12, semente=int(x * 10))
    # Bancos e mesa de concreto, da foto da pessoa.
    bx, by = -12.4, 3.4; banco_curvo(j, bx - 1.9, by, -90); banco_curvo(j, bx + 1.9, by, 90); j.torno([(.05, .42), (.14, .42), (.2, .26), (.45, .2), (.62, .32), (.70, .34)], "#e2ded5", bx, by, 10); cubo(j, bx - .42, bx + .42, by - .75, by + .75, .70, .80, "#ece8e0"); circ(bx, by, .7); circ(bx - 1.7, by, 1.0); circ(bx + 1.7, by, 1.0)
    # Escultura vermelha em laço no fundo do jardim.
    E = [(-.55, 0, .1), (-.42, .05, 1.0), (-.62, .1, 1.7), (-.05, .1, 2.6), (.5, .0, 1.9), (.2, -.1, 1.2), (.5, -.1, .1)]; [tronco(j, tuple(u + o for u, o in zip(a, (-13.4, -7.4, .1))), tuple(u + o for u, o in zip(b, (-13.4, -7.4, .1))), .15, .15, "#c22a28", 8) for a, b in zip(E, E[1:])]
    for x, y in ((-6.6, 13.0), (9.0, 11.9), (3.4, 18.0)):
        poste_globos(j, x, y); circ(x, y, .3)
    for i in range(4):
        x = 1.6 + i * 1.5; tronco(j, (x, 18.4, 0), (x, 18.4, 7.2), .05, .03, "#e8e8e4", 6)
    for x in (13.4, 16.6):  # pergolado branco e espelho d'água
        for y in (-7, -4, -1, 2):
            cubo(j, x - .13, x + .13, y - .13, y + .13, 0, 2.7, B)
        cubo(j, x - .12, x + .12, -7.6, 2.6, 2.7, 2.9, B)
    [cubo(j, 12.8, 17.2, y, y + .12, 2.9, 3.05, B) for y in np.arange(-7.4, 2.5, .7).tolist()]; prisma_poli(j, [(14, -5.6), (16, -5.6), (16, .6), (14, .6)], .05, .32, "#e6e3da", "#4aa3c4"); ret(13.9, 16.1, -5.7, .7)
    # Muros laterais, gradil branco sobre mureta rosada e dois portões com arco.
    for x in (X0, X1):
        cubo(j, x - .12, x + .12, Y0, Y1, 0, 2.4, "#e9e6dd"); base.parede_circ((x, Y0), (x, Y1), .5)
    cubo(j, X0, X1, Y0 - .12, Y0 + .12, 0, 2.4, "#e9e6dd"); base.parede_circ((X0, Y0), (X1, Y0), .5)
    G = ((-12.6, -9.0), (13.2, 16.4)); trechos = ((X0, G[0][0]), (G[0][1], G[1][0]), (G[1][1], X1))
    for a, b in trechos:
        cubo(j, a, b, Y1 - .15, Y1 + .15, 0, .55, "#b98a7c", "#d3b3a6"); [cubo(j, x, x + .09, Y1 - .04, Y1 + .04, .55, 1.6, B) for x in np.arange(a + .1, b - .1, .24).tolist()]; [cubo(j, a, b, Y1 - .05, Y1 + .05, z, z + .08, B) for z in (.75, 1.35)]; base.parede_circ((a, Y1), (b, Y1), .4)
    for a, b in G:
        for x in (a, b):
            cubo(j, x - .28, x + .28, Y1 - .28, Y1 + .28, 0, 2.2, "#d9d2c6"); cubo(j, x - .36, x + .36, Y1 - .36, Y1 + .36, 2.2, 2.34, B); circ(x, Y1, .4)
        K = [((a + b) / 2 + (b - a) / 2 * math.cos(t), 2.34 + .75 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))]
        for (u, z), (v, w) in zip(K, K[1:]):
            tronco(j, (u, Y1, z), (v, Y1, w), .06, .06, B, 6); tronco(j, (u, Y1, z + .32), (v, Y1, w + .32), .05, .05, B, 6); tronco(j, (u, Y1, z), (v, Y1, w + .32), .03, .03, B, 4)
    j.salvar("pina_jardim"); malha("pina_jardim"); jd.salvar("pina_plantas"); malha("pina_plantas", somente_perto=True)
    for x, y, a in ((-4.6, 14.0, 200), (.6, 12.6, 170), (1.5, 13.0, 190), (9.6, 10.0, 120)):
        em_pe(g, x, y, a, z=.06); circ(x, y, .3)
    for s in (-1, 1):
        sentado(g, bx + s * 1.75, by, 90 * s)
    plantar([mundo(centro, giro, x, y) for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))], [(h, *mundo(centro, giro, x, y), e) for h, x, y, e in ((9, -13.4, 16, "fixa:imperial"), (4.5, -13.2, 19.6, "fixa:palmeira"), (4.2, 11.4, 19.9, "fixa:palmeira"), (8, 15.6, 9.6, "fixa:inga"), (9.5, -13.2, 10.6, "fixa:imperial"), (10, -13.4, -12, "fixa:jambolao"), (11, 11.5, -12.6, "fixa:imperial"), (9, 3, -12.8, "fixa:jambolao"))]); [circ(x, y, .35) for x, y in ((-13.4, 16), (-13.2, 19.6), (11.4, 19.9), (15.6, 9.6), (-13.2, 10.6), (-13.4, -12), (11.5, -12.6), (3, -12.8))]
    salvar("pinacoteca-benedicto-calixto", id_cartografia="70", titulo="Pinacoteca Benedicto Calixto", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=30, distancia_lod=120, excluir_pontos=[[1843.3, 4686.2], [1852.3, 4695.0]], sem_arvores=[],
           spawn={"pos_local": [-10.8, 24], "park_local": [2, 27], "foto_frente_local": [2, 28], "foto_frente_altura": 4.5, "foto_iso_local": [19, 25], "foto_iso_altura": 11})


TR_LONGOS = [[3328.9, 5849.1], [3357.8, 5875.7]]  # Genebra e Luxemburgo no mapa
LUGARES = {"trabulsi": trabulsi, "infinity-brecho": brecho, "tenda-de-umbanda-pai-benedito-das-almas": tenda, "burakos-bar": burakos, "clube-do-choro": clube_choro, "arte-no-dique-espaco-marielle-franco": arte_dique,
           "posto-1-guarda-vidas": posto1, "posto-2-escola-radical": posto2, "posto-3-surfe-adaptado": posto3, "gibiteca-marcel-rodrigues-paes": gibiteca, "posto-7-guarda-vidas": posto7, "pinacoteca-benedicto-calixto": pinacoteca}

if __name__ == "__main__":
    tex_postos()
    for nome in sys.argv[1:] or LUGARES:
        LUGARES[nome]()
