#!/usr/bin/env python3
"""Sexto lote: Quilombo do Pai Felipe, bustos do jardim do Aquário e Expedicionários. Mesmo uso de lugares_lote5.py.

python3 lugares_lote6.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from compilar_marcos import DADOS, _ruido, np
from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import Terreno, cubo, folhagem_baixa, junta, prisma_poli, rocha, telha_onda
from lugares_lote3 import texto
from lugares_lote4 import cerca_viva
from lugares_lote5 import pousa, rosto
from esculpir import bola, caixa, corrente, esculpir, osso
from malha_util import Malha, rgb, ruido2


# ---------------------------------------------------------------- Quilombo do Pai Felipe
def tex_quilombo():
    g = random.Random(5); im = Image.new("RGB", (512, 512), (150, 128, 112)); d = ImageDraw.Draw(im)
    for j in range(16):  # tijolo antigo, de junta larga e fiada torta
        x = -40 * (j % 2)
        while x < 512:
            w = 80; c = g.choice(((150, 72, 54), (162, 84, 62), (138, 66, 52), (170, 98, 74), (126, 62, 50))); k = g.randint(-9, 9); r = [g.randint(0, 3) for _ in range(4)]
            for dx in (0, 512):
                d.rectangle((x + dx + 3 + r[0], j * 32 + 3 + r[1], x + dx + w - 3 - r[2], j * 32 + 27 - r[3]), fill=tuple(v + k for v in c))
            x += w
    _ruido(im, 13, np.random.default_rng(6)).save(DADOS / "marco-quilombo-tijolo.png")
    im = Image.new("RGB", (512, 240), (28, 98, 178)); d = ImageDraw.Draw(im); d.rectangle((7, 7, 504, 232), outline=(236, 240, 244), width=5)
    texto(d, (256, 80), "Aqui foi o Quilombo", 46, (244, 246, 248), 460); texto(d, (256, 156), "do Pai Felipe", 46, (244, 246, 248), 460); im.save(DADOS / "marco-quilombo-placa.png")
    im = Image.new("RGB", (512, 512), (74, 82, 88)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 503, 314), outline=(150, 158, 164), width=4)
    texto(d, (256, 130), "QUILOMBO DO PAI FELIPE", 40, (214, 220, 224), 450); texto(d, (256, 196), "O REI BATUQUEIRO", 30, (196, 204, 210), 450); im.save(DADOS / "marco-quilombo-marco.png")


def quilombo():
    """Muro de pedra com dois arcos de tijolo no sopé do Monte Serrat, escada, placa e o pátio calçado da CET."""
    tex_quilombo(); centro, giro = [842., 1213.], 0.; t = Terreno(centro, giro); g = random.Random(12)
    ARCOS = ((-3.55, 1.62, 1.55), (.25, 1.32, 1.28)); ZP = 1.95; E = 1.1  # centro, meia largura, altura do arco; nascença; espessura
    borda = lambda z: (-6.3 - .22 * (3.6 - z) + .25 * ruido2(z * 2.1, 3, 1), 2.35 + .34 * (4.0 - z) + .28 * ruido2(z * 2.3, 7, 2))
    topo = lambda x: 4.35 - .012 * (x + 3) ** 2 + .28 * ruido2(x * 1.5, 1, 4)
    def dentro(x, z):  # vão de algum arco
        return any(abs(x - c) < a and (z >= ZP and ((x - c) / a) ** 2 + ((z - ZP) / h) ** 2 < 1) for c, a, h in ARCOS)
    m, q = Malha(), Malha(); p = .15; nx, nz = 74, 34; X0 = -8.0; base = -.9
    def P(i, k, frente=True):
        z = base + k * .165; a, b = borda(z); x = X0 + i * p; x = min(max(x, a), b); z = min(z, topo(x)); s = 1 if frente else -1
        for c, l, h in ARCOS:  # encosta a malha na curva do arco
            if z > ZP - .02:
                r = math.hypot((x - c) / l, (z - ZP) / h)
                if .90 < r < 1.10: x, z = c + (x - c) / r, max(ZP, ZP + (z - ZP) / r)
        return x, s * (E / 2 + .10 * ruido2(x * 2.4, z * 2.6, 5 + s) + (.20 * max(0, 1.6 - z) if s > 0 else 0)), z
    def cor(v):
        x, _, z = v; r = ruido2(x * 1.3, z * 1.7, 9); c = rgb("#e6dccb") * (1 + .12 * r); mus = max(0, min(.6, .10 + .45 * ruido2(x * .8, z * .9, 14) + (.25 if z < .8 else 0))); esc = max(0, .5 * ruido2(x * 2.2, z * 1.1, 21)); return (c * (1 - mus) + rgb("#74804e") * mus) * (1 - esc)
    for i in range(nx):
        for k in range(nz):
            xc, zc = X0 + (i + .5) * p, base + (k + .5) * .165
            for fr in (True, False):
                v = [P(i, k, fr), P(i + 1, k, fr), P(i + 1, k + 1, fr), P(i, k + 1, fr)]; mx, mz = sum(a[0] for a in v) / 4, sum(a[2] for a in v) / 4
                if (abs(v[0][0] - v[1][0]) < 1e-6 and abs(v[2][0] - v[3][0]) < 1e-6) or (v[3][2] - v[0][2] < 1e-6 and v[2][2] - v[1][2] < 1e-6) or (fr and dentro(mx, mz)): continue
                s = 1 if fr else -1; m.tri(v[::s], [cor(a) for a in v][::s])
    for i in range(nx):  # crista
        a, b = P(i, nz + 6), P(i + 1, nz + 6)
        if b[0] - a[0] > 1e-6: m.quad(a, b, (b[0], -E / 2, b[2]), (a[0], -E / 2, a[2]), rgb("#a9a58a"))
    for k in range(nz):  # laterais
        for i, s in ((0, -1), (nx, 1)):
            a, b, c, d = P(i, k), P(i, k + 1), P(i, k + 1, False), P(i, k, False)
            if b[2] - a[2] > 1e-6: m.tri([a, b, c, d][::-s], [cor(a) * .85] * 4)
    for c, l, h in ARCOS:
        n = 26; F = [(c + l * math.cos(math.pi * i / n), ZP + h * math.sin(math.pi * i / n)) for i in range(n + 1)]; y1, y0 = E / 2 - .02, .02
        q.tri([(c - l * 1.01, y0, ZP - .08), (c + l * 1.01, y0, ZP - .08)] + [(x, y0, z) for x, z in F], rgb("#e9d8cc"))
        for (xa, za), (xb, zb) in zip(F, F[1:]): m.quad((xa, y1, za), (xb, y1, zb), (xb, y0, zb), (xa, y0, za), "#8d8068")
        m.quad((c - l, y0, ZP), (c + l, y0, ZP), (c + l, y1 + .05, ZP), (c - l, y1 + .05, ZP), "#a59a80")
        s = Malha(); n = 30  # aduelas finas em leque
        for i in range(n):
            a0, a1 = math.pi * (i + .10) / n, math.pi * (i + .90) / n; e = .34 + .05 * g.random(); f = y1 + .10 + .05 * g.random(); u = lambda a, k: (c + (l + k) * math.cos(a), ZP + (h + k) * math.sin(a)); A, B, C, D = u(a0, .0), u(a1, .0), u(a1, e), u(a0, e); k = rgb(g.choice(("#c9b196", "#b99c80", "#d2c2a8", "#a98a70", "#c4a589"))); Y = lambda v, y=f: (v[0], y, v[1])
            s.quad(Y(D), Y(C), Y(B), Y(A), k)
            for v, w in ((A, B), (B, C), (C, D), (D, A)): s.quad(Y(v), Y(w), Y(w, y1 - .12), Y(v, y1 - .12), k * .72)
        s.v = [(x, y, z + t(0, .8)) for x, y, z in s.v]; s.salvar(f"quilombo_aduelas{int(l * 100)}"); malha(f"quilombo_aduelas{int(l * 100)}")
    zc = t(0, .8); m.v = [(x, y, z + zc) for x, y, z in m.v]; q.v = [(x, y, z + zc) for x, y, z in q.v]
    m.salvar("quilombo_muro"); malha("quilombo_muro", tex="pedra_bruta", escala_uv=2.2, luz=1.15); q.salvar("quilombo_vaos"); malha("quilombo_vaos", tex="quilombo_tijolo", escala_uv=1.5, luz=1.1)
    # Pedras soltas amontoadas ao pé do muro.
    m = Malha()
    for i in range(210):
        x, y = g.uniform(-6.6, 2.8), .55 + 2.9 * g.random() ** 1.4; alt = 1.75 * max(0, 1 - (y - .5) / 2.7) * (1 - .35 * abs(x + 2) / 5); z = alt * g.uniform(.25, 1.0); r = g.uniform(.13, .34)
        junta(m, pedra(g, r, i), x, y, z, g.uniform(0, 360))
    # Escada de pedra que sobe o morro, com meio-fio, e os matacões ao lado.
    y = 3.4; i = 0
    while y > -11:
        z = t(4.9, y - .19); c = g.choice(("#8f897a", "#9b9584", "#847f70", "#7f8566")); o = Malha(); cubo(o, 4.0, 5.7, y - .42, y, z - t(4.9, y) - .5, z - t(4.9, y) + .13, c, "#a8a290"); o.v = [(a + .04 * ruido2(a * 3, b * 5, i), b, h + t(4.9, y) - t(a, b)) for a, b, h in o.v]; junta(m, o); y -= .38; i += 1
    for k in range(18):
        cubo(m, 5.72, 5.94, 3.4 - .8 * k - .78, 3.4 - .8 * k, -.4, .24, "#a7a18f", "#bbb5a3")
    for x, y, r in ((7.2, -.6, 1.0), (8.8, -1.0, 1.3), (7.0, -3.4, .9), (10.6, .2, 1.1), (3.2, -3.0, .7), (-8.2, .6, 1.1), (-9.4, -1.6, 1.4)):
        rocha(m, x, y, -.1, r, g, "#807b6e"); circ(x, y, r * .8)
    for _ in range(34):
        x, y = g.choice(((g.uniform(-8, 3.5), g.uniform(-2.6, -.9)), (g.uniform(6.2, 13), g.uniform(-5, 1.6)), (g.uniform(-9, -6.8), g.uniform(-1, 3)))); folhagem_baixa(m, x, y, g, g.uniform(.7, 1.5), 16)
    # Placa azul em dois tubos e o marco branco inclinado.
    for x in (6.5, 7.9):
        m.torno([(0, .035), (3.4, .035)], "#c3c8ca", x, .9, 6)
    t.malha(m); zp = t(7.2, .9); cubo(m, 6.25, 8.15, .87, .90, zp + 2.65, zp + 3.5, "#2a5f9c"); painel((6.26, .905), (8.14, .905), zp + 2.66, zp + 3.49, "quilombo_placa", off=.01)
    zm = t(-5.2, 5.0) - .1; cubo(m, -5.65, -4.75, 4.7, 5.2, zm, zm + 1.05, "#e9e9e4", "#f4f4f0"); o = Malha(); cubo(o, -.62, .62, -.42, .42, 0, .12, "#eeeeea", "#f6f6f2"); o.v = [(a, b, h - b * .42) for a, b, h in o.v]; junta(m, o, -5.2, 5.0, zm + 1.18)
    m.salvar("quilombo_entorno"); malha("quilombo_entorno"); o = Malha(); o.quad(*[(a, b, -b * .42) for a, b in ((0, 0), (1.08, 0), (1.08, .68), (0, .68))], "#ffffff")
    o.salvar("quilombo_marco"); malha("quilombo_marco", -5.74, 4.66, zm + 1.325 + .34 * .42, tex="quilombo_marco", escala_uv=-1.08)
    # Pátio calçado, muro baixo amarelo com pilares brancos e o galpão aberto.
    p = Malha(); nx, ny = 30, 14; xs, ys = np.linspace(-9.2, 20, nx), np.linspace(3.2, 16.2, ny); p.grade([[(x, y, .07 + t(x, y)) for y in ys] for x in xs], [[rgb("#cfc6b2") * (1 + .1 * ruido2(x, y, 2)) for y in ys] for x in xs]); p.salvar("quilombo_patio"); malha("quilombo_patio", tex="paralelepipedo", escala_uv=-3.2)
    m = Malha(); Y = 7.6; pil = [-9, -6.4, -3.8, -1.2, 1.9, 4.5, 7.1]
    for a, b in zip(pil, pil[1:]):
        if a == -1.2: continue  # passagem para o muro
        z = t((a + b) / 2, Y); cubo(m, a, b, Y - .1, Y + .1, z - .7, z + .95, "#dcae3c", "#e8c460"); cubo(m, a, b, Y - .015, Y + .015, z + .95, z + 1.9, "#77807c"); ret(a, b, Y - .2, Y + .2)
    for x in pil:
        z = t(x, Y); cubo(m, x - .24, x + .24, Y - .24, Y + .24, z - .7, z + 2.1, "#eeeeea"); cubo(m, x - .31, x + .31, Y - .31, Y + .31, z + 2.1, z + 2.24, "#f4f4f0", "#fafaf6"); m.torno([(z + 2.24, .30), (z + 2.52, .06), (z + 2.53, .0)], "#f0f0ea", x, Y, 4); circ(x, Y, .3)
    # O satélite mostra um telhado comprido ao lado do pátio.
    x0, x1, y0, y1 = 9.6, 25.6, 5.2, 14.6; Z = t(14.6, 9.3) + 3.6; piso = t(14.6, y0) - .2
    cubo(m, x0, x1, y0 - .2, y0, t(14, y0) - .8, Z + .8, "#ddb040"); cubo(m, x1 - .2, x1, y0, y1, piso - 3, Z + .3, "#d8aa3a"); ret(x0, x1, y0 - .4, y0 + .2); ret(x1 - .4, x1 + .2, y0, y1)
    for x in (x0 + .2, x0 + 5.4, x0 + 10.6, x1 - .4):
        for y in (y1 - .2,):
            cubo(m, x - .14, x + .14, y - .14, y + .14, t(x, y) - .3, Z, "#ecece6"); circ(x, y, .25)
    telha_onda(m, x0 - .5, x1 + .4, y1 + .6, y0 - .4, Z, Z + .9, "#a39d90"); m.quad((x0 - .5, y0 - .4, Z + .84), (x1 + .4, y0 - .4, Z + .84), (x1 + .4, y1 + .6, Z - .06), (x0 - .5, y1 + .6, Z - .06), "#8b867a")
    for i in range(7):
        x = x0 + .4 + i * 2.5; tronco(m, (x, y0, Z + .74), (x, y1 + .4, Z - .1), .06, .06, "#6b5744", 4)
    m.salvar("quilombo_patio_muros"); malha("quilombo_patio_muros"); malha("palmeira", 8.6, 4.6, t(8.6, 4.6), 40, 1.15); circ(8.6, 4.6, .35)
    ret(-6.9, 3.3, -.8, 1.3)
    from lugares_lote2 import mundo, plantar
    A = [(11, 13, -2, "inga"), (12, 18.5, .5, "jambolao"), (10, 24, -.5, "inga"), (13, 28.5, 3, "figueira"), (12, 22, -6, "paineira"), (11, 30, 10, "jambolao"), (12, -13, -5, "inga")]  # a mata desce até o pátio
    plantar([mundo(centro, giro, *q) for q in ((-16, -9), (33, -9), (33, 13), (27, 13), (27, 4), (-16, -2))], [(h, *mundo(centro, giro, x, y), "fixa:" + e) for h, x, y, e in A])
    salvar("quilombo-do-pai-felipe", id_cartografia="111", titulo="Quilombo do Pai Felipe", centro=centro, giro_graus=giro, raio_visivel=360, raio_colisao=26, distancia_lod=90, excluir_pontos=[], sem_arvores=[[-2, 5, 9], [16, 9, 11]],
           spawn={"pos_local": [.3, 11], "park_local": [2, 21], "foto_frente_local": [0, 9], "foto_frente_altura": 3, "foto_iso_local": [12, 20], "foto_iso_altura": 8})


def pedra(g, r, i):
    """Pedra solta de poucas faces, deitada em ângulo qualquer."""
    m = Malha(); m.torno([(-r * .55, r * .55), (-r * .1, r), (r * .4, r * .82), (r * .62, .03)], g.choice(("#a39b8a", "#8d8676", "#b3aa97", "#7d7768", "#978d7a", "#868b66")), 0, 0, 6, ry=g.uniform(.55, 1), variar=.18, semente=i); a = g.uniform(-.5, .5); m.v = [(x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a)) for x, y, z in m.v]; return m


# ---------------------------------------------------------------- Duque de Caxias
def tex_bustos():
    im = Image.new("RGB", (512, 300), (40, 38, 34)); d = ImageDraw.Draw(im); c = (196, 184, 140); d.rounded_rectangle((10, 10, 501, 289), 26, outline=(150, 138, 100), width=6)
    for y, t, k in ((58, "AO POETA", 38), (108, "FÁBIO MONTENEGRO", 42), (156, "A", 30), (202, "CIDADE DE SANTOS", 40), (250, "1892      1920", 34)):
        texto(d, (256, y), t, k, c, 440)
    im.save(DADOS / "marco-busto-fabio.png")
    g = random.Random(14); im = Image.new("RGB", (256, 256), (128, 114, 102)); d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y, r = g.randrange(256), g.randrange(256), g.choice((0, 1, 1, 2)); d.ellipse((x, y, x + r, y + r), fill=g.choice(((88, 78, 72), (158, 142, 128), (176, 162, 148), (104, 92, 84))))
    im.save(DADOS / "marco-busto-granito.png")
    im = Image.new("RGB", (256, 320), (92, 104, 94)); d = ImageDraw.Draw(im); c = (150, 166, 150); d.ellipse((14, 14, 241, 305), outline=c, width=9)
    texto(d, (128, 118), "FEB", 74, c, 180); d.line((66, 170, 190, 170), fill=c, width=5); texto(d, (128, 214), "SANTOS", 40, c, 170); im.save(DADOS / "marco-busto-feb.png")


def caxias():
    """Busto verde do Duque de Caxias, de farda de gala, sobre pilar de granito escuro."""
    tex_bustos(); B, C1, C2 = "#5f8272", "#7a9c8b", "#456355"; m, p = Malha(), Malha(); Z = .78
    corpo = [osso((-.34, -.03, .40), (.34, -.03, .40), .105, .105, k=.12), bola((0, -.01, .28), (.29, .18, .26), k=.1), osso((0, -.01, .04), (0, -.01, .28), .20, .25, k=.12), osso((0, -.03, .46), (0, .0, .64), .135, .120, k=.06)]; f = lambda x, z, e=.0: (x, pousa(corpo, x, z, e), z)
    drag = sum([[caixa((s * .355, -.03, .497), (.125, .088, .024), .016, C1, k=.012)] + [osso((s * (.462 - .004 * abs(i - 2) ** 2), -.105 + .036 * i, .485), (s * (.478 - .004 * abs(i - 2) ** 2), -.105 + .036 * i, .375), .019, .016, C1, k=.008) for i in range(5)] for s in (-1, 1)], [])
    cabelo = [osso((s * .012, .178, Z - .072), (s * .075, .145, Z - .092), .020, .013, C2, k=.008) for s in (-1, 1)] + [bola((s * .138, .02, Z - .07), (.026, .045, .06), C2, k=.02) for s in (-1, 1)] + [bola((.03, .07, Z + .165), (.125, .10, .035), C2, k=.03)]
    esculpir(m, corpo + drag + rosto(Z, C2) + cabelo, .0185, B, chao=0., onde=(0, 0, 2.26, 0), oclusao=.55, brilho=.16)
    gala = [osso(f(s * x0, z0, .003), f(s * x1, z1, .003), .015, .015, C1, k=.004) for s in (-1, 1) for x0, z0, x1, z1 in ((.03, .55, .12, .555), (.03, .50, .12, .505), (.03, .55, .03, .50), (.09, .44, .13, .30), (.13, .30, .08, .10))] + [bola(f(s * .05, z, .004), (.014, .012, .014), C1, k=.003) for s in (-1, 1) for z in (.42, .34, .26, .18, .10)]
    gala += [osso(f(a[0], a[1], .010), f(b[0], b[1], .010), .012, .012, C1, k=.004) for L in (((-.30, .44), (-.20, .30), (-.06, .24), (.02, .36)), ((-.32, .42), (-.24, .24), (-.08, .17), (.02, .34))) for a, b in zip(L, L[1:])] + sum([[bola(f(x, z, .004), (e, .014, e), C1, k=.003), bola(f(x, z, .016), (e * .45, .010, e * .45), C2, k=.002)] for x, z, e in ((.18, .34, .036), (.24, .26, .030), (.17, .22, .036), (.02, .30, .030))], [])
    esculpir(m, gala, .0095, C1, onde=(0, 0, 2.26, 0), oclusao=0., brilho=.16); m.salvar("caxias_busto"); malha("caxias_busto")
    p.loft([(0, .55, .52), (.18, .53, .50), (.18, .48, .45), (.26, .46, .43), (.26, .34, .31), (1.86, .42, .38)], "#ffffff"); cubo(p, -.47, .47, -.43, .43, 1.86, 2.12, "#ffffff", "#ffffff"); p.salvar("caxias_pilar"); malha("caxias_pilar", tex="orla_granito_verde", escala_uv=.6, luz=.8)
    q = Malha(); cubo(q, -.34, .34, -.27, .27, 2.12, 2.26, "#9a8276", "#ab9488"); q.salvar("caxias_tampo"); malha("caxias_tampo"); circ(0, 0, .6)
    cerca_viva("caxias_cerca", 0., 1.5, .62, semente=41, n=900); malha("caxias_cerca", 2.9, -2.6)
    salvar("duque-de-caxias", titulo="Busto do Duque de Caxias (jardim atrás do Aquário)", centro=[3262.6, 6220], giro_graus=90, raio_visivel=300, raio_colisao=5, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 9], [1, 6, 7]],
           spawn={"pos_local": [0, 5], "park_local": [3, 26], "foto_frente_local": [.5, 4.6], "foto_frente_altura": 2.2, "foto_iso_local": [4, 5], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Fábio Montenegro
def fabio():
    """Herma do poeta: cabeça jovem de cabelo penteado, corte reto nos ombros, pilar claro com placa preta."""
    tex_bustos(); B, C2 = "#5b5650", "#403c38"; m, p = Malha(), Malha(); Z = .655
    corpo = [caixa((0, -.02, .13), (.25, .155, .17), .05, k=.05), osso((-.20, -.02, .26), (.20, -.02, .26), .085, .085, k=.10), osso((0, -.03, .28), (0, .0, .50), .098, .092, k=.07)] + [osso((s * .02, .09, .31), (s * .17, .06, .33), .020, .016, k=.02) for s in (-1, 1)]
    cabelo = [bola((0, -.02, Z + .13), (.160, .165, .105), C2, k=.012)] + [osso((-.095 + .030 * i, .128 - .006 * abs(i - 3) ** 1.6, Z + .140), (-.10 + .036 * i, -.03, Z + .208 - .006 * abs(i - 3.4) ** 1.7), .021, .026, C2, k=.012) for i in range(7)] + [bola((s * .142, .025, Z + .055), (.022, .045, .055), C2, k=.015) for s in (-1, 1)]
    esculpir(m, corpo + rosto(Z, C2) + cabelo, .0185, B, chao=0., onde=(0, 0, 1.92, 0), oclusao=.55, brilho=.22); m.salvar("fabio_busto"); malha("fabio_busto")
    C = "#c9c2ab"; p.loft([(0, .48, .42), (.10, .48, .42), (.10, .43, .37), (.22, .41, .35), (.30, .34, .28), (1.92, .31, .245)], C); p.quad((-.31, -.245, 1.921), (.31, -.245, 1.921), (.31, .245, 1.921), (-.31, .245, 1.921), "#d6cfba")
    p.salvar("fabio_pilar"); malha("fabio_pilar"); q = Malha(); cubo(q, -.25, .25, .24, .275, 1.42, 1.74, "#2a2824"); q.salvar("fabio_chapa"); malha("fabio_chapa"); painel((-.25, .276), (.25, .276), 1.42, 1.74, "busto_fabio", off=.006); circ(0, 0, .55)
    for x, y, e in ((-1.5, -.7, .62), (1.5, -.4, .55), (.2, -1.8, .7), (-2.3, .5, .45)):
        malha("arbusto", x, y, 0, 97 * x, e)
    salvar("fabio-montenegro", titulo="Busto de Fábio Montenegro (jardim do Aquário)", centro=[3186.6, 5960.2], giro_graus=196, raio_visivel=300, raio_colisao=5, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 4.5]],
           spawn={"pos_local": [0, 4.6], "park_local": [-14, 10], "foto_frente_local": [.5, 4.2], "foto_frente_altura": 2, "foto_iso_local": [4, 4], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Expedicionários
def expedicionarios():
    """Pedestal de granito com os medalhões da FEB e, no alto, três colunas de bronze com a coroa de louros."""
    tex_bustos(); m, b = Malha(), Malha(); B, C1 = "#6f9184", "#8fb0a2"
    m.loft([(0, 1.30, 1.30), (.18, 1.28, 1.28), (.18, 1.02, 1.02), (.62, 1.00, 1.00)], "#ffffff"); m.quad((-1.0, -1.0, .621), (1.0, -1.0, .621), (1.0, 1.0, .621), (-1.0, 1.0, .621), "#ffffff"); m.quad((-1.28, -1.28, .181), (1.28, -1.28, .181), (1.28, 1.28, .181), (-1.28, 1.28, .181), "#ffffff")
    m.loft([(.62, .68, .68), (.68, .68, .68), (.68, .64, .64), (2.0, .44, .44), (2.0, .43, .43), (2.03, .43, .43), (2.03, .45, .45), (2.50, .44, .44), (2.60, .36, .36)], "#ffffff"); m.quad((-.36, -.36, 2.601), (.36, -.36, 2.601), (.36, .36, 2.601), (-.36, .36, 2.601), "#ffffff")
    c, e = .34, .13; oct_ = [(-c + e, -c), (c - e, -c), (c, -c + e), (c, c - e), (c - e, c), (-c + e, c), (-c, c - e), (-c, -c + e)]
    for z0, z1, k in ((2.60, 3.22, 1.), (3.22, 3.30, 1.16), (3.30, 3.38, 1.28)):
        P = [(x * k, y * k) for x, y in oct_]
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): m.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), "#ffffff")
        m.tri([(x, y, z1) for x, y in P], "#ffffff"); m.tri([(x, y, z0) for x, y in P][::-1], "#ffffff")
    m.salvar("feb_pedestal"); malha("feb_pedestal", tex="busto_granito", escala_uv=.7, luz=1.1)
    for i, z in enumerate((3.38, 3.44, 3.50)):
        w = .40 - .035 * i; cubo(b, -w, w, -w * .8, w * .8, z, z + .055, B, C1)
    for x, y in ((-.21, 0), (0, .05), (.21, 0)):  # colunas caneladas
        b.torno([(3.55, .075), (3.60, .070), (3.62, .062), (4.42, .055), (4.45, .072), (4.52, .078), (4.53, .0)], B, x, y, 12, gomos=6, fundo=.12)
    folhas = []
    for s in (-1, 1):  # coroa de louros aberta em cima
        for i in range(11):
            a = math.radians(-90 + s * (8 + i * 14.5)); r = .25; x, z = r * math.cos(a), 4.18 + r * math.sin(a); u = a + s * math.pi / 2
            folhas += [osso((x, .15, z), (x + .085 * math.cos(u + k), .17, z + .085 * math.sin(u + k)), .024, .006, C1 if j else None, k=.008) for j, k in enumerate((-.55, .1, .6))]
    esculpir(b, folhas + [caixa((0, .13, 4.20), (.085, .02, .10), .018, C1, k=.01), osso((0, .15, 4.10), (0, .15, 4.06), .05, .02, C1, k=.02)], .0125, B, oclusao=.3, brilho=.12)
    b.salvar("feb_trofeu"); malha("feb_trofeu"); y = c + .012
    painel((-.15, y), (.15, y), 2.68, 3.10, "busto_feb", off=.012)
    ret(-1.3, 1.3, -1.3, 1.3)
    for x, y, e in ((-2.4, -2.0, 1.1), (2.3, -2.2, 1.25), (-.2, -2.9, 1.2), (-3.6, -1.2, .8), (3.6, -1.4, .85)):
        malha("arbusto", x, y, 0, 97 * x, e); circ(x, y, .6)
    centro = (838.5, 3157.5); w = Malha()  # relva da ponta da praça, no contorno do mapa, e o canteiro de ixoras
    L = lambda x, y: ((y - centro[1]), -(x - centro[0])); prisma_poli(w, [L(*q) for q in ((842.8, 3147.8), (844.3, 3149.4), (842.6, 3167.7), (803.6, 3164.8), (802.9, 3163.7))][::-1], -.05, .05, "#e2d3a6", "#dccf9f")
    w.salvar("feb_relva"); malha("feb_relva", tex="grama", escala_uv=-5, luz=1.2); w = Malha(); g = random.Random(3)
    for _ in range(420):
        x, y, z = g.uniform(3.4, 4.7), g.uniform(-2.6, 3.6), g.uniform(.12, .50); a = g.uniform(0, 6.3); e = g.uniform(.07, .13); c = g.choice(("#3f7034", "#4d8440", "#35602c", "#d3412c", "#e2572f", "#c93a2a")); w.tri([(x - e * math.cos(a), y - e * math.sin(a), z), (x + e * math.cos(a), y + e * math.sin(a), z), (x, y, z + e * 1.5)], c); w.tri([(x + e * math.cos(a), y + e * math.sin(a), z), (x - e * math.cos(a), y - e * math.sin(a), z), (x, y, z + e * 1.5)], c)
    cubo(w, 3.3, 4.8, -2.7, 3.7, 0, .10, "#6b4a35", "#7a553d"); w.salvar("feb_ixoras"); malha("feb_ixoras", somente_perto=True)
    from lugares_lote14 import praca_expedicionarios
    praca_expedicionarios(centro)
    salvar("expedicionarios-santistas", titulo="Monumento aos Expedicionários (Praça dos Expedicionários)", centro=[838.5, 3157.5], giro_graus=90, raio_visivel=320, raio_colisao=38, distancia_lod=70, excluir_pontos=[], sem_arvores=[[0, 0, 5]],
           spawn={"pos_local": [0, 5.4], "park_local": [-15, 6], "foto_frente_local": [.5, 6], "foto_frente_altura": 2.2, "foto_iso_local": [5, 5], "foto_iso_altura": 3})


LUGARES = {"quilombo-do-pai-felipe": quilombo, "duque-de-caxias": caxias, "fabio-montenegro": fabio, "expedicionarios-santistas": expedicionarios}

if __name__ == "__main__":
    for nome in sys.argv[1:] or LUGARES:
        LUGARES[nome]()
