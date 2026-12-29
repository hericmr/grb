#!/usr/bin/env python3
"""Sétimo lote: marco do Quilombo do Jabaquara e Morro do Voturuá. Mesmo uso de lugares_lote6.py.

python3 lugares_lote7.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from compilar_marcos import DADOS, _ruido, np
from lugares_lote1 import circ, malha, painel, pessoa, salvar, tronco
from lugares_lote2 import Terreno, cubo, folhagem_baixa, junta, mundo, rocha
from lugares_lote3 import texto
from malha_util import Malha, rgb, ruido2

VERM, PRET, OCRE, VERD, AZUL, LARA = (196, 44, 48), (34, 28, 30), (232, 172, 44), (28, 104, 72), (40, 92, 168), (222, 116, 40)


# ---------------------------------------------------------------- Quilombo do Jabaquara
def labirinto(d, x0, y0, x1, y1, fundo, traco, g, q=64, w=10):
    """Preenche a área com quadros de grafismo: gregas, sóis, losangos e ondas."""
    d.rectangle((x0, y0, x1, y1), fill=fundo)
    for y in range(int(y0), int(y1), q):
        for x in range(int(x0), int(x1), q):
            t = g.randrange(5); a, b, c, e = x + 6, y + 6, min(x + q, x1) - 6, min(y + q, y1) - 6
            if c - a < q * .5 or e - b < q * .5: continue
            if t == 0:  # grega
                for k in range(0, q // 2 - 6, max(18, int(w * 2.1))): d.rectangle((a + k, b + k, max(a + k, c - k), max(b + k, e - k)), outline=traco, width=w)
            elif t == 1:  # sol
                X, Y, r = (a + c) / 2, (b + e) / 2, q * .16; d.ellipse((X - r, Y - r, X + r, Y + r), outline=traco, width=w)
                for i in range(8): u = i * math.tau / 8; d.line((X + 1.4 * r * math.cos(u), Y + 1.4 * r * math.sin(u), X + 2.6 * r * math.cos(u), Y + 2.6 * r * math.sin(u)), fill=traco, width=w)
            elif t == 2:  # losangos
                for k in (.48, .24): X, Y, r = (a + c) / 2, (b + e) / 2, q * k; d.polygon(((X, Y - r), (X + r, Y), (X, Y + r), (X - r, Y)), outline=traco, width=w)
            elif t == 3:  # ondas
                for k in range(3): d.arc((a, b + k * w * 1.9, c, b + k * w * 1.9 + q * .62), 180, 360, fill=traco, width=w)
            else:  # barras em escada
                for k in range(3): d.line((a + k * w * 1.9, e, a + k * w * 1.9, b + k * w * 1.9, c, b + k * w * 1.9), fill=traco, width=w)


def rosto_mural(d, X, Y, r, pele, sombra, cabelo, barba=False, oculos=False):
    d.polygon(((X - r * .42, Y + r * .7), (X + r * .42, Y + r * .7), (X + r * 1.25, Y + r * 1.9), (X - r * 1.25, Y + r * 1.9)), fill=PRET)
    d.ellipse((X - r * .92, Y - r * 1.3, X + r * .92, Y + r * .5), fill=cabelo); d.rounded_rectangle((X - r * .76, Y - r * .92, X + r * .76, Y + r * 1.08), r * .62, fill=pele)
    for s in (-1, 1): d.ellipse((X + s * r * .78 - r * .12, Y - r * .2, X + s * r * .78 + r * .12, Y + r * .22), fill=sombra)
    d.pieslice((X - r * .76, Y - r * .9, X + r * .76, Y + r * 1.08), 270, 90, fill=tuple(int(v * .82) for v in pele)); d.rounded_rectangle((X - r * .3, Y - r * .9, X + r * .42, Y + r * .95), r * .3, fill=pele)
    for s in (-1, 1):
        x = X + s * r * .34; d.arc((x - r * .24, Y - r * .40, x + r * .24, Y - r * .02), 200, 340, fill=PRET, width=max(4, int(r * .08))); d.ellipse((x - r * .17, Y - r * .16, x + r * .17, Y + r * .04), fill=(236, 226, 210)); d.ellipse((x - r * .08, Y - r * .15, x + r * .08, Y + r * .03), fill=PRET)
        if oculos: d.ellipse((x - r * .27, Y - r * .30, x + r * .27, Y + r * .18), outline=(30, 30, 34), width=max(4, int(r * .06)))
    d.polygon(((X - r * .05, Y - r * .1), (X + r * .07, Y - r * .1), (X + r * .20, Y + r * .36), (X - r * .20, Y + r * .36)), fill=sombra); d.ellipse((X - r * .30, Y + r * .52, X + r * .30, Y + r * .76), fill=(124, 62, 54)); d.line((X - r * .27, Y + r * .64, X + r * .27, Y + r * .64), fill=PRET, width=3)
    if barba:
        d.arc((X - r * .72, Y - r * .1, X + r * .72, Y + r * 1.08), 8, 172, fill=cabelo, width=int(r * .26)); d.polygon(((X, Y + r * .40), (X + r * .40, Y + r * .56), (X + r * .30, Y + r * .60), (X, Y + r * .50), (X - r * .30, Y + r * .60), (X - r * .40, Y + r * .56)), fill=cabelo)


def tex_jabaquara():
    W, H = 1024, 384
    def quadro(n, f):
        im = Image.new("RGB", (W, H), VERM); d = ImageDraw.Draw(im); g = random.Random(40 + n); f(d, g); d.rectangle((0, 0, W, 16), fill=(150, 34, 40)); _ruido(im, 8, np.random.default_rng(n)).save(DADOS / f"marco-jabaquara-{n}.png")
    def linhas(d, X, Y, L, t, c=(240, 236, 226), lim=500):
        for i, l in enumerate(L): texto(d, (X, Y + i * t * 1.22), l, t, c, lim)
    def q1(d, g):  # Quintino de Lacerda
        labirinto(d, 0, 0, W, H, VERM, (156, 32, 40), g, 72, 8); d.rectangle((0, 40, 330, 330), fill=VERD); linhas(d, 165, 104, ("QUINTINO", "DE LACERDA", "LÍDER DO", "QUILOMBO"), 44, lim=300); labirinto(d, 760, 0, W, H, OCRE, AZUL, g, 66, 9); rosto_mural(d, 540, 170, 128, (128, 82, 56), (92, 56, 40), (30, 24, 24), barba=True)
    def q2(d, g):  # frase
        labirinto(d, 0, 0, W, H, VERM, (226, 128, 60), g, 60, 7); d.rounded_rectangle((90, 62, 934, 322), 10, fill=VERD); linhas(d, 512, 132, ("AQUI EXISTIU O", "QUILOMBO DO JABAQUARA"), 62, lim=780)
    def q3(d, g):  # Anísio José da Costa
        labirinto(d, 0, 0, 230, H, AZUL, VERM, g, 72, 9); d.rectangle((230, 0, W, H), fill=LARA); labirinto(d, 430, 0, W, 92, VERM, PRET, g, 90, 9); linhas(d, 730, 128, ("ANÍSIO JOSÉ", "DA COSTA", "QUILOMBOLA", "E ESTIVADOR"), 40, lim=540); rosto_mural(d, 320, 170, 120, (88, 58, 46), (58, 38, 32), (214, 212, 206))
    def q4(d, g):  # a família, a casa e as palmeiras
        d.rectangle((0, 0, W, H), fill=(204, 58, 38)); d.rectangle((0, 268, W, H), fill=LARA)
        for i in range(10): d.arc((60 + i * 96, 26, 150 + i * 96, 90), 180, 360, fill=(230, 132, 52), width=6)
        d.ellipse((470, 40, 560, 130), fill=OCRE)
        for x in (90, 180):
            d.line((x, 300, x + 14, 130), fill=PRET, width=16)
            for a in range(0, 360, 40): d.line((x + 14, 130, x + 14 + 62 * math.cos(math.radians(a)), 130 + 34 * math.sin(math.radians(a)) + 12), fill=PRET, width=11)
        for i, h in enumerate((120, 134, 84, 126, 70, 116, 92)):
            x = 270 + i * 46; c = (240, 234, 222) if i % 2 else PRET; d.ellipse((x - 12, 300 - h, x + 12, 324 - h), fill=PRET); d.polygon(((x - 10, 324 - h), (x + 10, 324 - h), (x + 20, 300), (x - 20, 300)), fill=c); d.line((x - 10, 334 - h, x - 24, 300 - h * .35), fill=PRET, width=7); d.line((x + 10, 334 - h, x + 24, 300 - h * .35), fill=PRET, width=7)
        d.rectangle((660, 190, 930, 300), fill=(240, 236, 226)); d.polygon(((636, 196), (680, 118), (910, 118), (954, 196)), fill=(150, 74, 46)); d.rectangle((770, 220, 812, 300), fill=AZUL)
        for x in (694, 850): d.rectangle((x, 220, x + 44, 258), fill=AZUL)
    def q5(d, g):  # retrato de mulher de óculos
        d.rectangle((0, 0, W, H), fill=OCRE); labirinto(d, 0, 0, 300, H, VERD, OCRE, g, 74, 9); labirinto(d, 760, 0, W, H, VERM, OCRE, g, 74, 9); rosto_mural(d, 520, 172, 126, (120, 78, 56), (84, 52, 40), (196, 192, 186), oculos=True)
    for n, f in enumerate((q1, q2, q3, q4, q5), 1): quadro(n, f)
    im = Image.new("RGB", (1024, 1024), VERM); d = ImageDraw.Draw(im); g = random.Random(77)  # piso, para ladrilhar
    for x, y, a, b in ((0, 0, VERM, PRET), (512, 0, OCRE, VERD), (0, 512, AZUL, VERM), (512, 512, VERM, PRET)): labirinto(d, x, y, x + 512, y + 512, a, b, g, 128, 17)
    _ruido(im, 9, np.random.default_rng(9)).resize((512, 512)).save(DADOS / "marco-jabaquara-piso.png")
    im = Image.new("RGB", (256, 512), (214, 212, 204)); d = ImageDraw.Draw(im); c = (54, 54, 56); d.rectangle((6, 6, 249, 505), outline=(150, 148, 142), width=4)
    texto(d, (128, 90), "QUILOMBO", 40, c, 220); texto(d, (128, 138), "DO JABAQUARA", 40, c, 220); d.line((50, 180, 206, 180), fill=c, width=3); d.ellipse((78, 210, 178, 320), outline=c, width=5); texto(d, (128, 400), "SANTOS", 34, c, 200); im.save(DADOS / "marco-jabaquara-marco.png")


def jabaquara():
    """Acesso do antigo Quilombo do Jabaquara: muro pintado na curva da rua, calçada de grafismos, escada e a pedra do marco."""
    tex_jabaquara(); centro = [452., 931.]; t = Terreno(centro, 0); g = random.Random(5)
    W = [(-10.1, 7.6), (-6.8, 1), (-.8, -5.4), (7, -8.6), (14.2, -9.8), (20.2, -9.8)]; m = Malha()
    for i, (a, b) in enumerate(zip(W, W[1:]), 1):
        L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0]); z = min(t(*a), t(*b)); alto = max(t(*a), t(*b)) + 2.05
        P = [(a[0] - e[0] * .12, a[1] - e[1] * .12), (b[0] + e[0] * .12, b[1] + e[1] * .12)]; Q = [(x - n[0] * .3, y - n[1] * .3) for x, y in P]; c = "#8e2a30"
        m.quad((*P[0], alto), (*Q[0], alto), (*Q[1], alto), (*P[1], alto), "#b23a3c"); m.quad((*Q[1], z - .4), (*Q[0], z - .4), (*Q[0], alto), (*Q[1], alto), "#8b8478")
        m.quad((*P[0], z - .4), (*P[1], z - .4), (*P[1], alto), (*P[0], alto), c); m.quad((*Q[0], z - .4), (*P[0], z - .4), (*P[0], alto), (*Q[0], alto), c); m.quad((*P[1], z - .4), (*Q[1], z - .4), (*Q[1], alto), (*P[1], alto), c)
        k = .012; painel((a[0] + n[0] * k, a[1] + n[1] * k), (b[0] + n[0] * k, b[1] + n[1] * k), z - .05, alto - .02, f"jabaquara_{i}", off=.01)
        for j in range(int(L / .9) + 1): circ(a[0] + e[0] * j * .9, a[1] + e[1] * j * .9, .45)
    # Calçada pintada, entre o muro e a rua, com meio-fio vermelho.
    C = [(-11.4, 19.6), (-11.3, 14)] + W; N = []
    for i, p in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; L = math.dist(a, b); N.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
    R, K = [], []
    for (p, n), (q, o) in zip(zip(C, N), zip(C[1:], N[1:])):
        for u in np.linspace(0, 1, 7)[: 7 if q == C[-1] else 6]:
            x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u; nx, ny = n[0] + (o[0] - n[0]) * u, n[1] + (o[1] - n[1]) * u; R.append([(x + nx * v, y + ny * v, t(x + nx * v, y + ny * v) + .12) for v in (0, 1.35, 2.7, 4.05, 5.3)]); K.append([rgb("#ffffff")] * 5)
    s = Malha(); s.grade(R, K); s.salvar("jabaquara_piso"); malha("jabaquara_piso", tex="jabaquara_piso", escala_uv=-4.5)
    for a, b in zip(R, R[1:]):  # meio-fio
        (x0, y0, z0), (x1, y1, z1) = a[-1], b[-1]; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); u = (-dy / L * .16, dx / L * .16); m.quad((x0, y0, z0 + .02), (x1, y1, z1 + .02), (x1 + u[0], y1 + u[1], z1 + .02), (x0 + u[0], y0 + u[1], z0 + .02), "#c23a3c"); m.quad((x0 + u[0], y0 + u[1], z0 + .02), (x1 + u[0], y1 + u[1], z1 + .02), (x1 + u[0], y1 + u[1], z1 - .25), (x0 + u[0], y0 + u[1], z0 - .25), "#9e2f33")
    # Escada que sobe o morro ao lado do muro, com espelhos pintados e corrimão verde.
    ex, ey, dx, dy = -11.5, 10.2, -.95, -.31; z = t(ex, ey) + .1; topo = []
    for i in range(24):
        x, y = ex + dx * .34 * i, ey + dy * .34 * i; z = max(z + .10, min(z + .19, t(x, y) + .22)); o = Malha(); c = ("#c43034", "#e8ac2c", "#1c6848", "#de7428")[i % 4]; w = 1.05
        o.quad((-.36, -w, 0), (0, -w, 0), (0, w, 0), (-.36, w, 0), "#b5afa2"); cubo(o, -.36, -.002, -w, w, -.9, -.004, "#a59f92")
        for k in range(7):
            v = -w + .15 + k * .27; o.tri([(.006, v + .2, -.15), (.006, v, -.15), (.006, v + .1, -.03)][::-1], c); o.tri([(.006, v + .2, -.15), (.006, v, -.15), (.006, v + .1, -.03)], c)
        cubo(o, -.36, 0, -w - .24, -w, -.9, .22, "#a8a294", "#bbb5a6"); cubo(o, -.36, 0, w, w + .24, -.9, .22, "#a8a294", "#bbb5a6"); junta(m, o, x, y, z, math.degrees(math.atan2(-dy, -dx))); topo.append((x, y, z))
    for s in (-1, 1):
        q = [(x - dy * s * 1.17, y + dx * s * 1.17, z + .2) for x, y, z in topo]
        for i in range(0, 24, 5): tronco(m, q[i], (q[i][0], q[i][1], q[i][2] + .95), .04, .04, "#4c9a5c", 6)
        for h in (.5, .95): [tronco(m, (*a[:2], a[2] + h), (*b[:2], b[2] + h), .032, .032, "#5fae6c", 6) for a, b in zip(q[::5], q[5::5])]
    # Pedra do marco no canteiro vermelho, em frente à rocha.
    px, py = -11.7, 15.2; pz = t(px, py); o = Malha(); P, K = [], []
    for i in range(14):
        a = i * math.tau / 14; col, cc = [], []
        for z, rx, ry in ((-.3, .74, .46), (.3, .72, .44), (.9, .62, .38), (1.5, .54, .32), (2.0, .44, .26), (2.3, .22, .16), (2.36, .02, .02)):
            k = 1 + .10 * ruido2(math.cos(a) * 2 + z, math.sin(a) * 2, 3); ca, sa = math.cos(a), math.sin(a); f = lambda v: math.copysign(abs(v) ** .6, v); col.append((ry * f(ca) * k, rx * f(sa) * k, z)); cc.append(rgb("#a99a8a") * (.86 + .16 * ruido2(a * 2, z * 3, 8) + .08 * z / 2))
        P.append(col); K.append(cc)
    o.grade(P, K, True); junta(m, o, px, py, pz); circ(px, py, .7)
    for x0, x1, y0, y1 in ((px - .9, px + 1.15, py - 1.5, py - 1.34), (px - .9, px + 1.15, py + 1.34, py + 1.5), (px + 1.0, px + 1.15, py - 1.5, py + 1.5)): cubo(m, x0, x1, y0, y1, pz - .5, pz + .34, "#b8363a", "#cc4a4a")
    cubo(m, px - .9, px + 1.0, py - 1.34, py + 1.34, pz - .5, pz + .22, "#5b4636", "#66503e")
    painel((px + .47, py + .30), (px + .47, py - .30), pz + .72, pz + 1.86, "jabaquara_marco", off=.03)
    o = Malha()
    for _ in range(26):
        folhagem_baixa(o, px + .78 + g.uniform(-.14, .14), py + g.uniform(-1.2, 1.2), g, .34, 7, ("#4f7a34", "#6a9440", "#d8c8d8", "#b04a78"))
    o.v = [(x, y, z + pz + .2) for x, y, z in o.v]; junta(m, o)
    # Paredão de rocha e mata atrás do muro.
    o = Malha()
    for x, y, r in ((-14.6, 15.4, 2.3), (-17.4, 16.4, 2.8), (-14.4, 13.1, 1.2), (-10.6, 2.4, 1.5), (-5.6, -5.0, 1.5), (3, -10.8, 1.7), (11, -12.6, 1.6)): rocha(o, x, y, .3, r, g, "#8d8172"); circ(x, y, r * .75)
    for _ in range(60):
        i = g.randrange(len(W) - 1); u = g.random(); a, b = W[i], W[i + 1]; L = math.dist(a, b); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); v = g.uniform(.7, 4.5); folhagem_baixa(o, a[0] + (b[0] - a[0]) * u + n[0] * v, a[1] + (b[1] - a[1]) * u + n[1] * v, g, g.uniform(1.0, 2.0), 18)
    t.malha(o); o.salvar("jabaquara_mata"); malha("jabaquara_mata"); m.salvar("jabaquara_muro"); malha("jabaquara_muro")
    from lugares_lote2 import mundo, plantar
    A = [(10, -19, 20, "inga"), (12, -25, 17, "jambolao"), (11, -30, 23, "inga"), (9, -20, 27, "ipe"), (12, -26, 31, "figueira"), (10, -32, 34, "jambolao"), (9, -18.5, 34, "inga"), (11, 15, -20, "jambolao"), (12, 5, -19, "inga")]  # copas do satélite no lugar do prédio que não existe
    plantar([mundo(centro, 0, *q) for q in ((-36, 13), (-15, 13), (-15, 38), (-36, 38))], [(h, *mundo(centro, 0, x, y), "fixa:" + e) for h, x, y, e in A[:7]]); plantar([mundo(centro, 0, *q) for q in ((2, -24), (18, -24), (18, -17), (2, -17))], [(h, *mundo(centro, 0, x, y), "fixa:" + e) for h, x, y, e in A[7:]])
    salvar("marco-oficial-do-quilombo-do-jabaquara", id_cartografia="81", titulo="Marco do Quilombo do Jabaquara", centro=centro, pisos=[{"borda": [a[0][:2], b[0][:2], b[-1][:2], a[-1][:2]], "z": .12} for a, b in zip(R, R[1:])], giro_graus=0, raio_visivel=360, raio_colisao=36, distancia_lod=90, excluir_pontos=[[431.5, 955.5]], sem_arvores=[[-10, 12, 11], [-7, 2, 10], [2, -6, 11], [12, -9, 11], [20, -9, 9]],
           spawn={"pos_local": [-6.0, 12], "park_local": [0, 26], "foto_frente_local": [2, 14], "foto_frente_altura": 3, "foto_iso_local": [8, 8], "foto_iso_altura": 10})


# ---------------------------------------------------------------- Morro do Voturuá (Asa Delta)
def tex_voturua():
    im = Image.new("RGB", (512, 256), (36, 124, 190)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 503, 247), 20, outline=(238, 242, 246), width=7)
    d.ellipse((214, 24, 298, 108), fill=(196, 40, 40)); d.polygon(((256, 34), (284, 68), (266, 68), (266, 98), (246, 98), (246, 68), (228, 68)), fill=(246, 246, 246))
    texto(d, (290, 176), "VOO LIVRE", 74, (246, 246, 246), 390); d.polygon(((34, 186), (90, 146), (96, 196), (74, 184)), fill=(246, 246, 246)); im.save(DADOS / "marco-voturua-placa.png")


def em_pe(x, y, z, a, camisa, calca, pele="#a8765a"):
    """Anota uma pessoa em pé, de frente para +Y local antes do giro."""
    pessoa(x, y, z, a, "em_pe", "-", camisa, calca, pele)


def asa_delta(m, x, y, z, giro, cores):
    """Asa-delta pousada no trapézio, com o nariz erguido."""
    o = Malha(); N = (0, 1.9, .12); T = (0, -1.5, 0.); P = {s: (s * 4.9, -1.15, .34) for s in (-1, 1)}
    for s in (-1, 1):
        tronco(o, N, P[s], .05, .035, "#d8dcde", 6); K = 7
        for i in range(K):
            f = lambda t, e: tuple(N[k] + (P[s][k] - N[k]) * t for k in range(3)) if e else (P[s][0] * t, T[1] + (P[s][1] - .25 - T[1]) * t - .30 * math.sin(math.pi * t), P[s][2] * t + .16 * math.sin(math.pi * t))
            q = [f(i / K, 1), f((i + 1) / K, 1), f((i + 1) / K, 0), f(i / K, 0)]; c = cores[0 if i < 2 else 1 if i < 5 else 2]; o.tri(q, c); o.tri(q[::-1], rgb(c) * .72)
        tronco(o, (0, .35, .0), (s * .82, .55, -1.75), .024, .024, "#c9ced0", 6); tronco(o, (s * .82, .55, -1.75), P[s], .008, .008, "#8a8f92", 3); tronco(o, (0, .35, .95), P[s], .008, .008, "#8a8f92", 3)
    tronco(o, (-.82, .55, -1.75), (.82, .55, -1.75), .024, .024, "#c9ced0", 6); tronco(o, N, T, .035, .035, "#c9ced0", 6); tronco(o, (0, .35, 0), (0, .35, .95), .02, .02, "#c9ced0", 5)
    t = math.radians(9); o.v = [(a, b * math.cos(t) - (h + 1.75) * math.sin(t), b * math.sin(t) + (h + 1.75) * math.cos(t)) for a, b, h in o.v]; junta(m, o, x, y, z, giro)


def cadeirinha(cor="#c23030"):
    """Cadeira dupla do teleférico, pendurada na origem."""
    o = Malha(); P = [(0, 0, 0), (0, -.02, -.5), (.0, -.30, -.8), (0, -.34, -1.5)]; [tronco(o, a, b, .035, .035, cor, 6) for a, b in zip(P, P[1:])]
    o.loft([(-1.52, .62, .46), (-1.44, .56, .40), (-1.34, .30, .2)], "#f2f0ea")
    for s in (-1, 1):
        Q = [(s * .52, -.34, -1.5), (s * .56, -.36, -2.5), (s * .56, .22, -2.52)]; [tronco(o, a, b, .028, .028, cor, 5) for a, b in zip(Q, Q[1:])]; tronco(o, (s * .56, .22, -2.52), (s * .50, .34, -2.95), .024, .024, cor, 5); cubo(o, s * .27 - .23, s * .27 + .23, -.28, .18, -2.55, -2.47, "#d9dcdd"); cubo(o, s * .27 - .23, s * .27 + .23, -.36, -.28, -2.50, -2.02, "#d9dcdd")
    tronco(o, (-.5, .34, -2.95), (.5, .34, -2.95), .028, .028, cor, 5); tronco(o, (-.56, -.36, -2.2), (.56, -.36, -2.2), .024, .024, cor, 5); return o


def voturua():
    """Rampa de voo livre no alto do Voturuá: clareira gramada, parapentes, asa-delta, biruta e a chegada do teleférico."""
    tex_voturua(); centro, giro = [-2256.5, 3778.3], 0.; t = Terreno(centro, giro); g = random.Random(31); cs, sn = -.85, .52
    relva = Malha(); A, K = [], []  # clareira do satélite: elipse inclinada, na cota do morro
    for i in range(49):
        a = i * math.tau / 48; col, cc = [], []
        for j in range(9):
            r = j / 8 * (1 + .06 * ruido2(math.cos(a) * 3, math.sin(a) * 3, 4)); u, v = 33 * r * math.cos(a), 19 * r * math.sin(a); x, y = u * cs - v * sn, u * sn + v * cs; col.append((x, y, t(x, y) + .24 - .20 * (j == 8))); q = max(0, ruido2(x * .12, y * .14, 3)); cc.append((rgb("#e8dcae") * (1 - .5 * q) + rgb("#d9b98c") * .5 * q) * (1 + .07 * ruido2(x, y, 6)))
        A.append(col); K.append(cc)
    relva.grade(A, K); relva.salvar("voturua_relva"); malha("voturua_relva", tex="grama", escala_uv=-6, luz=1.2)
    m = Malha(); px, py = 4., 11.  # piloto; o parapente aberto é desenhado pelo jogo, que o faz decolar
    em_pe(px, py, t(px, py) + .12, 0, "#2d6f9e", "#2a2c33")
    x, y = -14., -3.; o = Malha(); n = 26  # outra vela estendida na relva
    for i in range(n):
        q = []
        for u, v in ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)):
            a = (u - .5) * 1.5; c = 2.5 * math.sqrt(max(.06, 1 - (1.86 * (u - .5)) ** 2)); X, Y = x + 7.2 * math.sin(a), y + 7.2 * (1 - math.cos(a)) - c * v; q.append((X, Y, t(X, Y) + .24 + .10 * ((i + (u > i / n)) % 2) * (1 - v)))
        c = ("#d8402f", "#f2f0ea", "#e8a52c")[(i // 4) % 3]; o.tri(q[::-1], c); o.tri(q, rgb(c) * .8)
    m.v += o.v; i0 = len(m.v) - len(o.v); m.c += o.c; m.f += [k + i0 for k in o.f]; X, Y = x, y + 4.2; em_pe(X, Y, t(X, Y) + .12, 178, "#d8a030", "#3d4a5c", "#c99a7a")
    x, y = 14.5, -5.; asa_delta(m, x, y, t(x, y) + .10, -14, ("#f2f0ea", "#e2552c", "#2f6fb0")); circ(x, y + .5, .9)
    for x, y, a, c, k in ((9.6, 6.0, 200, "#f0eee8", "#3a4f78"), (10.5, 5.2, 150, "#b84a6a", "#2a2c33"), (-3.5, 14.5, 10, "#4c9a5c", "#5a5348"), (-2.6, 14.9, -20, "#e6d24a", "#36415a"), (16.8, -1.6, 170, "#30363c", "#6a5a48")): em_pe(x, y, t(x, y) + .12, a, c, k, g.choice(("#8a5a42", "#c99a7a", "#6a4232", "#b98464"))); circ(x, y, .3)
    circ(px, py, .4)
    x, y = 13., 9.; z = t(x, y); m.torno([(0, .05), (4.6, .035)], "#d8dcde", x, y, 7); circ(x, y, .2)  # biruta
    for i in range(5):
        r0, r1, w = .30 - .035 * i, .30 - .035 * (i + 1), 12; X0, X1 = .1 + .42 * i, .1 + .42 * (i + 1); D0, D1 = -.05 * i * i * .5, -.05 * (i + 1) ** 2 * .5
        for k in range(w):
            a, b = k * math.tau / w, (k + 1) * math.tau / w; q = [(x + X0 * .9, y - X0 * .44 + r0 * math.cos(a), z + 4.45 + D0 + r0 * math.sin(a)), (x + X1 * .9, y - X1 * .44 + r1 * math.cos(a), z + 4.45 + D1 + r1 * math.sin(a)), (x + X1 * .9, y - X1 * .44 + r1 * math.cos(b), z + 4.45 + D1 + r1 * math.sin(b)), (x + X0 * .9, y - X0 * .44 + r0 * math.cos(b), z + 4.45 + D0 + r0 * math.sin(b))]; c = "#e8641e" if i % 2 == 0 else "#f4f2ec"; m.tri(q, c); m.tri(q[::-1], rgb(c) * .8)
    m.v = [(a, b, h + (z if abs(a - 13) < .06 and abs(b - 9) < .06 and h < 4.7 else 0)) for a, b, h in m.v]
    # Placa do caminho, mourões com corda e bancos de tora.
    x, y = 19.5, -14.; z = t(x, y); cubo(m, x - .10, x + .10, y - .10, y + .10, z - .3, z + 2.5, "#7a5a38", "#8d6b45"); cubo(m, x - .85, x + .85, y + .10, y + .15, z + 1.45, z + 2.3, "#2a78b0"); painel((x - .84, y + .15), (x + .84, y + .15), z + 1.46, z + 2.29, "voturua_placa", off=.01); circ(x, y, .25)
    Q = [(17.5 - 3.4 * i, -17.5 + 1.1 * i) for i in range(9)]
    for x, y in Q: m.torno([(t(x, y) - .2, .07), (t(x, y) + .95, .06), (t(x, y) + 1.0, .0)], "#8a6a46", x, y, 7); circ(x, y, .15)
    for a, b in zip(Q, Q[1:]):
        R = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, t(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) + .85 - .22 * math.sin(math.pi * u)) for u in (0, .25, .5, .75, 1)]; [tronco(m, p, q, .022, .022, "#c8b48a", 4) for p, q in zip(R, R[1:])]
    for x, y in ((-8, 13.5), (-20, 13), (7, -9)):
        z = t(x, y); cubo(m, x - 1.0, x + 1.0, y - .2, y + .2, z + .36, z + .48, "#8a6a46", "#a07e56"); [cubo(m, x + s * .7 - .12, x + s * .7 + .12, y - .16, y + .16, z - .3, z + .36, "#6f5338") for s in (-1, 1)]; circ(x, y, .7)
    m.salvar("voturua_rampa"); malha("voturua_rampa")
    # Estação de cima do teleférico e os primeiros vãos de cabo descendo para o Itararé.
    m = Malha(); sx, sy = -109.6, 56.; ux, uy = -.47, .883; vx, vy = -uy, ux; z = t(sx, sy); o = Malha(); cubo(o, -4.4, 4.4, -9.5, 9.5, -4.5, .35, "#b9b5aa", "#cbc7bb")
    for x in (-3.9, 3.9):
        for y in (-8.6, 0, 8.6): cubo(o, x - .16, x + .16, y - .16, y + .16, .35, 5.2, "#f0eee8")
    for i in range(12):  # cobertura branca em arco, com pontas vermelhas
        a, b = math.pi * i / 12, math.pi * (i + 1) / 12; f = lambda w: (-4.9 * math.cos(w), 5.2 + 2.3 * math.sin(w)); (x0, z0), (x1, z1) = f(a), f(b)
        for y0, y1, c in ((-10, -8.4, "#c8322e"), (-8.4, 8.4, "#f1efe9"), (8.4, 10, "#c8322e")): q = [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]; o.tri(q, c); o.tri([(a_, b_, c_ - .08) for a_, b_, c_ in q[::-1]], rgb(c) * .7)
    cubo(o, -4.2, 4.2, -9.4, -9.1, .35, 5.2, "#d8d2c2"); cubo(o, -4.3, 4.3, -9.52, -9.4, 3.7, 4.5, "#c8322e"); cubo(o, -.95, .95, -9.50, -9.4, .35, 2.75, "#7d8a90"); cubo(o, -.04, .04, -9.53, -9.4, .35, 2.75, "#e8e6df")
    for x in (-2.7, 2.7): cubo(o, x - 1.0, x + 1.0, -9.48, -9.4, 1.4, 2.9, "#f4f2ec"); [cubo(o, x + e - .42, x + e + .42, -9.52, -9.4, 1.5, 2.8, "#39505c") for e in (-.47, .47)]
    cubo(o, -.25, .25, -5.2, -4.7, .35, 4.6, "#c8322e"); q = Malha(); q.torno([(0, 1.9), (.12, 2.0), (.24, 1.9)], "#c8322e", 0, 0, 24); junta(o, q, 0, -4.9, 4.4); rot = math.degrees(math.atan2(uy, ux)) - 90; junta(m, o, sx, sy, z + .4, rot)
    for d in (-8, -4, 0, 4, 8): circ(sx + ux * d, sy + uy * d, 4.2)
    T = [(6, 4.9)] + [(d, 9.) for d in (48, 98, 148, 198)]; P = lambda d, h: (sx + ux * d, sy + uy * d, t(sx + ux * d, sy + uy * d) + h); topo = [P(*q) for q in T]
    for x, y, h in topo[1:]:
        b = t(x, y); m.torno([(b - 1, .28), (h + .3, .18)], "#c8322e", x, y, 8); tronco(m, (x - vx * 2.1, y - vy * 2.1, h), (x + vx * 2.1, y + vy * 2.1, h), .12, .12, "#c8322e", 6); circ(x, y, .4)
    cad = cadeirinha()
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(topo, topo[1:])):
            L = [tuple(a[k] + (b[k] - a[k]) * u + (vx, vy, 0)[k] * s * 1.95 - (1.5 * math.sin(math.pi * u) if k == 2 else 0) for k in range(3)) for u in np.linspace(0, 1, 9)]; [tronco(m, p, q, .03, .03, "#3b3f42", 4) for p, q in zip(L, L[1:])]
            for j in ((2, 5) if i else (4,)): p = L[j]; junta(m, cad, *p, rot + (0 if s > 0 else 180))
    m.salvar("voturua_teleferico"); malha("voturua_teleferico")
    salvar("morro-da-asa-delta-morro-do-voturua", id_cartografia="221", titulo="Morro do Voturuá (Morro da Asa Delta)", centro=centro, pisos=[{"borda": [[31 * math.cos(a) * cs - 17.8 * math.sin(a) * sn, 31 * math.cos(a) * sn + 17.8 * math.sin(a) * cs] for a in [i * math.tau / 20 for i in range(20)]], "z": .24}], giro_graus=giro, raio_visivel=900, raio_colisao=230, distancia_lod=300, excluir_pontos=[[-2366, 3834]],
           sem_arvores=[[0, 0, 24], [14, -9, 20], [-15, 9, 20], [-26, 14, 16], [20, -14, 16], [2, 22, 16], [-109.6, 56, 17], [-116, 68, 13], [16, 12, 14], [6, 38, 22], [10, 60, 24], [16, 84, 26], [22, 112, 28], [28, 142, 30], *[[round(sx + ux * d, 1), round(sy + uy * d, 1), 10] for d in range(26, 206, 12)]],
           spawn={"pos_local": [1, -2], "park_local": [18, -22], "foto_frente_local": [2, -3], "foto_frente_altura": 3, "foto_iso_local": [26, -26], "foto_iso_altura": 14})


LUGARES = {"marco-oficial-do-quilombo-do-jabaquara": jabaquara, "morro-da-asa-delta-morro-do-voturua": voturua}

if __name__ == "__main__":
    for nome in sys.argv[1:] or LUGARES:
        LUGARES[nome]()
