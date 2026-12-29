#!/usr/bin/env python3
"""Lote 17. Monumentos do índice do Novo Milênio: Praça da República e Praça Mauá.

Fotos só para consulta. Uso: python3 lugares_lote19.py [slug ...] ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

from compilar_marcos import _ruido
from esculpir import bola, caixa, corrente, espelha, esculpir, osso
from estatuas import BRONZE, ESCURO, MARMORE, braco, busto, perna, pregas, tronco_corpo
from lugares_lote1 import circ, malha, painel, parede_circ, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, mundo, plantar, prisma_poli
from lugares_lote3 import grava, texto
from lugares_lote4 import cabeca, dedos, gira, move
from lugares_lote5 import anel
from lugares_lote10 import face
from malha_util import Malha, rgb


def local(centro, giro, x, y):
    a = math.radians(giro); dx, dy = x - centro[0], y - centro[1]; return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)


def tex_pedra(nome, base, ruido, veio=0, n=256):
    """Pedra que repete: ruído de baixa e alta frequência, com veios opcionais."""
    g = np.random.default_rng(abs(hash(nome)) % 9999 if False else sum(map(ord, nome))); a = np.zeros((n, n))
    for k, w in ((4, .5), (8, .3), (32, .12), (128, .2)):
        q = g.normal(size=(k, k)); a += w * np.array(Image.fromarray(np.tile(q, (3, 3)).astype("float32")).resize((n * 3, n * 3), Image.BICUBIC))[n:2 * n, n:2 * n]
    if veio: X, Y = np.meshgrid(np.arange(n), np.arange(n)); a -= veio * np.exp(-(np.sin(2 * np.pi * (X + 2 * Y) / n + 2 * a) / .06) ** 2)
    im = np.clip(np.array(base)[None, None] + a[..., None] * ruido, 0, 255).astype("uint8"); grava(Image.fromarray(im), nome)


def tex_placa(nome, linhas, w=256, h=192, fundo=(214, 209, 198), cor=(52, 50, 46), tam=20, borda=None):
    im = Image.new("RGB", (w, h), fundo); d = ImageDraw.Draw(im); d.rectangle((2, 2, w - 3, h - 3), outline=borda or tuple(int(v * .82) for v in fundo), width=4); p = (h - 24) / len(linhas)
    for i, t in enumerate(linhas): texto(d, (w / 2, 12 + p * (i + .5)), t, tam, cor, w - 24)
    grava(im, nome)


def tex_folhas(nome="nm-r-folhas"):
    im = Image.new("RGB", (128, 128), (190, 184, 170)); d = ImageDraw.Draw(im)
    for x in (0, 64, 128):
        for s in (-1, 1): d.polygon([(x, 122), (x + s * 26, 70), (x + s * 30, 26), (x + s * 10, 60)], fill=(218, 212, 199), outline=(150, 144, 131))
        d.line((x, 122, x, 40), fill=(160, 154, 141), width=4); d.ellipse((x - 13, 14, x + 13, 40), fill=(224, 219, 207), outline=(146, 140, 127)); d.ellipse((x - 4, 23, x + 4, 31), fill=(168, 161, 148))
    d.rectangle((0, 0, 127, 5), fill=(222, 217, 205)); d.rectangle((0, 122, 127, 127), fill=(168, 162, 149)); grava(im, nome)


def faixa(m, pts, larg, z, cor):
    """Risco do mosaico português: tira chata por uma linha de pontos."""
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; n = (-dy / L * larg / 2, dx / L * larg / 2); q = [(a[0] + n[0], a[1] + n[1], z), (a[0] - n[0], a[1] - n[1], z), (b[0] - n[0], b[1] - n[1], z), (b[0] + n[0], b[1] + n[1], z)]
        face(m, q, cor, (0, 0, 1))


def canteiro(m, v, poli, g, z=.22, borda="#a08d80", mato=("#4f7a34", "#6a9440", "#39622a"), n=60, terra="#6b7f3c"):
    """Canteiro com meio-fio de granito e forração baixa."""
    c = (sum(q[0] for q in poli) / len(poli), sum(q[1] for q in poli) / len(poli)); prisma_poli(m, poli, -.1, z, borda, borda); k = lambda q: (c[0] + (q[0] - c[0]) * (1 - .22 / max(.3, math.dist(q, c))), c[1] + (q[1] - c[1]) * (1 - .22 / max(.3, math.dist(q, c)))); prisma_poli(m, [k(q) for q in poli], z, z + .03, terra, terra)
    for _ in range(n):
        i = g.randrange(len(poli)); a, b, r, s = poli[i], poli[(i + 1) % len(poli)], g.random(), math.sqrt(g.random()) * .88; x, y = a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r
        folhagem_baixa(v, c[0] + (x - c[0]) * s, c[1] + (y - c[1]) * s, g, g.uniform(.3, .7), 8, mato)


def poste_globo(p, x, y, h=4.2):
    tronco(p, (x, y, 0), (x, y, .5), .13, .09, "#24352d", 10); tronco(p, (x, y, .5), (x, y, h), .055, .045, "#24352d", 8); p.loft([(h, .10, .10), (h + .18, .19, .19), (h + .40, .17, .17), (h + .5, .06, .06)], "#f2efe2", x, y); circ(x, y, .16)


def alfandega(L, p):
    """Prédio da Alfândega, vizinho do monumento: três andares creme, entrada de arcos e dois pátios. Fundos supostos."""
    im = Image.new("RGB", (256, 1024), (205, 190, 163)); d = ImageDraw.Draw(im)
    d.rectangle((0, 940, 255, 1023), fill=(116, 112, 106)); d.rectangle((0, 604, 255, 632), fill=(188, 172, 144)); d.rectangle((0, 604, 255, 609), fill=(222, 209, 184)); d.rectangle((0, 0, 255, 60), fill=(214, 200, 174)); d.rectangle((0, 60, 255, 68), fill=(176, 160, 133))
    for x in (0, 236): d.rectangle((x, 130, x + 20, 940), fill=(217, 203, 177)); d.line((x + (19 if x == 0 else 0), 130, x + (19 if x == 0 else 0), 940), fill=(170, 154, 128), width=2)
    for y0, y1, c in ((170, 340, (92, 104, 106)), (410, 570, (92, 104, 106)), (670, 900, (64, 70, 72))):
        d.rectangle((70, y0 - 8, 186, y1 + 8), fill=(180, 165, 138)); d.rectangle((78, y0, 178, y1), fill=c)
        for i in range(1, 4): d.line((78 + i * 25, y0, 78 + i * 25, y1), fill=(222, 218, 205) if y0 < 600 else (84, 90, 92), width=4)
        for i in range(1, 6): y = y0 + (y1 - y0) * i / 6; d.line((78, y, 178, y), fill=(222, 218, 205) if y0 < 600 else (84, 90, 92), width=4)
    for i in range(4): d.rectangle((84 + i * 24, 92, 98 + i * 24, 116), fill=(150, 150, 142))
    grava(im, "nm-r-alfandega"); im = Image.new("RGB", (512, 80), (205, 190, 163)); d = ImageDraw.Draw(im); texto(d, (256, 42), "A L F Â N D E G A", 54, (92, 78, 60), 480); grava(im, "nm-alfandega")
    m = Malha(); x0, y1 = L(1546, 152); x1, y0 = L(1622, 194); a, b, c, d_ = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1); H, CR, TE = 14.0, "#cdbea3", "#8f6d5e"; W = 11.0; ma = (a + b) / 2
    for q in ((a, b, d_ - W, d_), (a, b, c, c + W), (b - W, b, c + W, d_ - W), (a, a + W, c + W, d_ - W), (ma - W / 2, ma + W / 2, c + W, d_ - W)): cubo(m, *q, 0, H, CR, TE)
    ret(a, b, c, d_); mid = (c + d_) / 2; k = lambda t: t / 3.4
    for q0, q1, n in (((b, d_), (b, c), k(d_ - c)), ((a, c), (a, d_), k(d_ - c)), ((a, d_), (b, d_), k(b - a)), ((b, c), (a, c), k(b - a))): painel(q0, q1, 0, H, "nm_r_alfandega", u=round(n), off=.03)
    # Corpo central mais alto, com três arcos, letreiro e a escadaria.
    cubo(m, b - 3, b + .9, mid - 7, mid + 7, 0, 16.2, CR, TE); ret(b - 1, b + .9, mid - 7, mid + 7); painel((b + .9, mid + 7), (b + .9, mid - 7), 6.4, 7.4, "nm_alfandega", off=.03)
    for y in (-4.3, 0, 4.3):
        cubo(m, b + .9, b + .96, mid + y - 1.25, mid + y + 1.25, 1.4, 4.9, "#4a4640"); face(m, [(b + .96, mid + y + 1.25 * math.cos(i * math.pi / 10), 4.9 + .9 * math.sin(i * math.pi / 10)) for i in range(11)], "#4a4640", (1, 0, 0))
        for z0, z1 in ((8.6, 11.0), (11.8, 13.8)): cubo(m, b + .9, b + .96, mid + y - 1.2, mid + y + 1.2, z0, z1, "#5c686a"); [cubo(m, b + .96, b + .98, mid + y + w - .04, mid + y + w + .04, z0, z1, "#d8d2c0") for w in (-.6, 0, .6)]; cubo(m, b + .96, b + .98, mid + y - 1.2, mid + y + 1.2, (z0 + z1) / 2 - .04, (z0 + z1) / 2 + .04, "#d8d2c0")
    for y in (-6.6, -2.15, 2.15, 6.6): cubo(m, b + .9, b + 1.2, mid + y - .4, mid + y + .4, 0, 15.2, "#d8cbb0")
    for i in range(7): cubo(m, b + .9, b + 1.2 + (7 - i) * .32, mid - 6.2, mid + 6.2, i * .2, (i + 1) * .2, "#a9a59b", "#b8b4a9")
    m.salvar("braz_alfandega"); malha("braz_alfandega")


# ---------------------------------------------------------------- Braz Cubas
def sebe(v, pts, larg, z0, h, g, tons=("#6f9a35", "#86b344", "#567b2a", "#98c255"), dens=70):
    """Cerca viva podada ao longo de uma linha: miolo escuro e folhas viradas para fora."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / c, (y1 - y0) / c; nx, ny = -uy, ux; w = larg / 2
        for t0 in range(max(1, int(c / 1.2))):
            n = max(1, int(c / 1.2)); a, b = t0 / n * c, (t0 + 1) / n * c; k = h * g.uniform(.9, 1)
            q = [(x0 + ux * t + nx * o, y0 + uy * t + ny * o) for t, o in ((a, -w * .9), (b, -w * .9), (b, w * .9), (a, w * .9))]; prisma_poli(v, q, z0, z0 + k * .94, "#3c5a22", "#4c6e2a")
        for _ in range(int(dens * c * (larg + 2 * h))):
            t = g.uniform(0, c); f = g.random() * (larg + 2 * h); o, z, d = (-w, f, (-nx, -ny, .3)) if f < h else (w, f - h, (nx, ny, .3)) if f < 2 * h else (f - 2 * h - w, h, (0, 0, 1))
            c0 = np.array((x0 + ux * t + nx * o, y0 + uy * t + ny * o, z0 + z)); d = np.array(d) + [g.uniform(-.7, .7) for _ in range(3)]; d /= np.linalg.norm(d); e = np.cross(d, [g.uniform(-1, 1) for _ in range(3)]); e /= np.linalg.norm(e) + 1e-6; r = g.uniform(.07, .12)
            v.tri([c0 - d * r * .3, c0 + e * r * .5, c0 + d * r, c0 - e * r * .5], g.choice(tons), g.uniform(.85, 1.12))


def braz_cubas():
    """O fundador no alto do obelisco de mármore, com a mulher e os dois meninos na frente e escudos nos lados."""
    tex_pedra("nm-r-marmore", (212, 207, 196), 9, .7); tex_pedra("nm-r-mosaico", (196, 190, 176), 9); tex_folhas()
    I = [("ao imortal fundador", ["AO IMMORTAL", "FUNDADOR DE SANTOS", "AS HOMENAGENS", "DA NOSSA MAIS PROFUNDA", "ADMIRAÇÃO"]), ("memoria", ["À MEMORIA DE", "BRAZ CUBAS", "CAVALLEIRO FIDALGO", "MOÇO DA CAMARA", "PROVEDOR DA FAZENDA REAL", "ALCAIDE - MOR"]), ("beatus", ["BEATUS QUI INTELLIGIT", "SUPER EGENUM", "ET PAUPEREM"])]
    for i, (_, l) in enumerate(I): tex_placa(f"nm-braz-{i}", l, 256, 200, tam=19)
    centro, giro = [1507.0, 163.0], 183.0; g = random.Random(1); m, b, p, v = Malha(), Malha(), Malha(), Malha(); k = "#ffffff"
    # Embasamento em cruz, bloco com os arcos dos escudos, faixa de folhas, obelisco e remate.
    for a, h0, h1 in ((3.1, .0, .34), (2.62, .34, .68)): cubo(m, -a, a, -a * .82, a * .82, h0, h1, k, k)
    for s in (-1, 1):
        m.loft([(.68, .95, .62), (1.12, .95, .34)], k, 0, s * 1.72); m.loft([(.68, .50, .95), (1.12, .30, .95)], k, s * 1.98, 0)
    m.loft([(.68, 1.72, 1.42), (1.10, 1.50, 1.26), (1.16, 1.44, 1.22), (2.62, 1.40, 1.18), (2.72, 1.50, 1.28), (2.84, 1.50, 1.28)], k)
    m.loft([(3.62, 1.22, 1.06), (3.70, 1.14, .98), (3.90, 1.08, .92), (6.05, .74, .64), (6.15, .84, .74), (6.24, .84, .74), (6.42, .66, .58), (6.62, .66, .58), (6.72, .78, .70), (6.82, .78, .70), (6.98, .62, .56)], k)
    for s in (-1, 1):
        A = [(-.92, 1.16)] + [(.92 * math.cos(math.pi - i * math.pi / 16), 1.95 + .92 * math.sin(i * math.pi / 16)) for i in range(17)] + [(.92, 1.16)]
        for (a, z), (c, w) in zip(A, A[1:]): face(m, [(s * 1.40, a, z), (s * 1.72, a, z), (s * 1.72, c, w), (s * 1.40, c, w)], k, (0, (a + c), z + w - 3.9)); face(m, [(s * 1.72, 0, 1.6), (s * 1.72, a, z), (s * 1.72, c, w)], k, (s, 0, 0))
    m.salvar("braz_marmore"); malha("braz_marmore", tex="nm_r_marmore", escala_uv=.7)
    t = Malha(); t.loft([(2.84, 1.50, 1.28), (2.94, 1.62, 1.40), (3.24, 1.68, 1.46), (3.52, 1.54, 1.32), (3.64, 1.22, 1.06)], k); t.salvar("braz_folhas"); malha("braz_folhas", tex="nm_r_folhas", escala_uv=1.25, z=0)
    for s in (-1, 1):  # escudos de bronze
        c = "#34352f"; tronco(b, (s * 1.70, 0, 1.95), (s * 1.80, 0, 1.95), .60, .57, c, 28); tronco(b, (s * 1.80, 0, 1.95), (s * 1.84, 0, 1.95), .46, .40, "#44463e", 28); face(b, [(s * 1.80, .57 * math.cos(i * math.tau / 28), 1.95 + .57 * math.sin(i * math.tau / 28)) for i in range(28)], c, (s, 0, 0)); face(b, [(s * 1.842, .40 * math.cos(i * math.tau / 28), 1.95 + .40 * math.sin(i * math.tau / 28)) for i in range(28)], "#4c4e45", (s, 0, 0))
        for i in range(12): a = i * math.tau / 12; tronco(b, (s * 1.84, .1 * math.cos(a), 1.95 + .1 * math.sin(a)), (s * 1.86, .36 * math.cos(a + .5), 1.95 + .36 * math.sin(a + .5)), .035, .02, "#5a5c50", 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(9): z = 5.9 - i * .11; w = .74 + (6.05 - z) * .158; u = .64 + (6.05 - z) * .13; tronco(b, (sx * w, sy * u, z), (sx * (w + .05), sy * (u + .05), z - .13), .085 - .005 * i, .03, "#33352e", 6)
    esculpir(b, [bola((.62 * math.cos(a) * (1 + .1 * math.sin(5 * a)), -1.30, 2.0 + .52 * math.sin(a)), (.17, .09, .15), "#2f312a", k=.06) for a in (i * math.tau / 20 for i in range(20))], .035, "#2f312a", relevo=lambda P: .022 * np.sin(38 * P[..., 0]) * np.sin(41 * P[..., 2]), oclusao=.6)
    # Grupo de mármore da frente: a mulher de braço erguido e os dois meninos, sobre a rocha.
    M, MS = "#d9d3c6", "#b9b2a4"; r = [caixa((-.44, 2.06, 1.44), (.36, .26, .14), .02, k=.02), caixa((-.52, 1.70, 1.80), (.27, .28, .36), .02, k=.02)]
    esculpir(b, r, .055, M, oclusao=.6)
    b.loft([(.34, 1.30, .96), (.70, 1.18, .80), (1.02, 1.12, .66), (1.32, 1.06, .56)], M, 0, 1.78)
    cachos = lambda x, y, z, e=1.: [bola((x, y - .02, z + .055), (.108 * e, .118 * e, .092 * e), MS, k=.012), bola((x, y - .09, z - .02), (.085 * e, .07 * e, .09 * e), MS, k=.02)] + [bola((x + s * .10 * e, y + .0, z + .01), (.035, .06, .055), MS, k=.015) for s in (-1, 1)]
    saia = [osso((0, 0, .96), (.0, .02, .10), .17, .30, k=.05), osso((.05, .02, .80), (.18, .10, .08), .16, .16, k=.06)]
    mulher = tronco_corpo(.95, M, True) + saia + braco((-.17, 0, 1.45), (-.24, .02, 1.74), (-.28, .05, 2.02), .95, M) + braco((.17, 0, 1.45), (.27, .06, 1.18), (.38, .18, .98), .95, M) + cabeca((0, .02, 1.665), (4, 0, -18), False, MS, True) + cachos(0, .02, 1.70)
    esculpir(b, mulher, .032, M, relevo=pregas(13, .016, .0, 1.18), chao=.0, onde=(.12, 1.70, 1.30, 8), esc=1.34, oclusao=.7)
    menino = tronco_corpo(.92, M) + [osso((-.14, .03, .98), (.14, .03, .96), .13, .13, k=.05)] + perna((-.09, .02, .92), (-.10, .20, .52), (-.10, .10, .09), 0, .9, M) + perna((.09, .02, .92), (.13, .42, .80), (.13, .36, .34), 0, .9, M) + braco((-.18, 0, 1.43), (-.32, .10, 1.28), (-.36, .24, 1.50), .85, M) + braco((.18, 0, 1.43), (.30, .10, 1.18), (.16, .36, 1.0), .85, M) + cabeca((0, .03, 1.66), (6, 0, 10), False, MS) + cachos(0, .03, 1.695, .95)
    esculpir(b, menino, .034, M, onde=(-.46, 2.0, 1.32, 12), esc=1.0, oclusao=.7); tronco(b, (-.88, 2.18, 1.35), (-.80, 2.20, 3.05), .03, .03, M, 7)
    nene = tronco_corpo(1., M) + [osso((-.1, .05, .95), (-.25, .35, .80), .13, .10, k=.05), osso((.1, .05, .95), (.25, .35, .80), .13, .10, k=.05)] + braco((-.18, 0, 1.43), (-.25, .22, 1.22), (-.08, .42, 1.12), 1.05, M) + braco((.18, 0, 1.43), (.25, .22, 1.22), (.08, .42, 1.12), 1.05, M) + cabeca((0, .10, 1.62), (24, 0, 0), False, MS) + cachos(0, .08, 1.665, 1.05)
    esculpir(b, nene, .04, M, chao=.72, onde=(.74, 2.0, .70, -14), esc=.80, oclusao=.7)
    tronco(b, (.58, 1.95, 2.62), (.84, 2.12, 2.05), .05, .15, M, 8)
    # Braz Cubas: gorro, cavanhaque, túnica curta, capa até a canela, cajado na esquerda e o pelourinho atrás.
    B, C = "#8f897d", "#6d685e"
    capa = [osso((s * .16, -.05, 1.47), (s * .27, -.06, 1.05), .085, .10, C, k=.05) for s in (-1, 1)] + [osso((s * .27, -.06, 1.05), (s * .30, -.06, .34), .10, .12, C, k=.06) for s in (-1, 1)] + [osso((0, -.14, 1.35), (0, -.18, .34), .16, .22, C, k=.08), osso((-.2, -.14, .4), (.2, -.14, .4), .13, .13, C, k=.08)] + [osso((s * .10, .03, 1.52), (s * .26, .0, 1.44), .05, .06, C, k=.03) for s in (-1, 1)]
    corpo = tronco_corpo(1.02, B) + [osso((0, 0, 1.05), (0, .01, .74), .165, .215, B, k=.05), osso((-.17, .04, 1.06), (.17, .04, 1.06), .025, .025, C, k=.01), bola((-.07, .175, .95), (.06, .035, .055), C, k=.01)] + perna((-.09, .0, .92), (-.11, .10, .50), (-.12, .10, .09), 12, 1., B) + perna((.09, 0, .92), (.11, .0, .50), (.12, -.04, .09), -14, 1., B)
    bra = braco((-.19, 0, 1.43), (-.31, -.02, 1.18), (-.27, .12, .98), 1.05, B, B, .35) + braco((.19, 0, 1.43), (.33, .02, 1.20), (.36, .20, 1.16), 1.05, B, B, .35) + [bola((s * .27, .0, 1.32), (.10, .09, .13), B, k=.03) for s in (-1, 1)]
    cab = cabeca((0, .02, 1.665), (0, 0, -16), True, C) + [bola((.03, .10, 1.565), (.035, .03, .05), C, k=.012), bola((0, .0, 1.755), (.105, .112, .062), C, k=.01), osso((-.09, .02, 1.72), (.09, .02, 1.72), .055, .055, C, k=.02)]
    esculpir(b, corpo + bra + cab + capa, .028, B, relevo=pregas(15, .012, .30, 1.30), chao=.0, onde=(0, 0, 6.98, 0), esc=1.34, oclusao=.65)
    tronco(b, (.49, .30, 8.62), (.36, .20, 6.98), .026, .022, C, 7); tronco(b, (-.42, -.30, 6.98), (-.42, -.30, 8.0), .17, .13, C, 10); tronco(b, (-.42, -.30, 8.0), (-.42, -.30, 8.12), .20, .20, C, 10)
    # Canteiro redondo com meio-fio rosado, buxos e passadeiras de pedra; praça de mosaico português.
    R = anel(6.0, 48, 5.3); prisma_poli(p, R, -.1, .30, "#a98d80", "#b59a8d"); prisma_poli(p, [(x * .955, y * .95) for x, y in R], .30, .33, "#7d9446", "#7f9a48")
    for s in (-1, 1): face(p, [(-.9 + s * 2.6, s * 2.6, .345), (.9 + s * 2.6, s * 2.6, .345), (.9 + s * 3.4, s * 4.4, .345), (-.9 + s * 3.4, s * 4.4, .345)], "#a59a88", (0, 0, 1))
    for s in (-1, 1):
        sebe(v, [(s * 3.5, -1.7), (s * 3.5, 1.5)], .7, .32, .55, g); sebe(v, [(-1.7, s * 3.05), (1.5, s * 3.05)], .7, .32, .55, g)
    for i in range(420):
        a = g.uniform(0, math.tau); u = g.uniform(.66, .84); x, y = 5.9 * u * math.cos(a), 5.2 * u * math.sin(a)
        if any(abs(x - s * 3.0) < 1.3 and y * s > 0 for s in (-1, 1)) or (abs(x) < 3.95 and abs(y) < 3.5): continue
        folhagem_baixa(v, x, y, g, g.uniform(.50, .62), 9, ("#4a3942", "#5b4650", "#3c2f37", "#4d5a34"))
    L = lambda x, y: local(centro, giro, x, y); P = [(1444, 147.4), (1521, 151), (1520.4, 191), (1444, 191)]; q = Malha(); prisma_poli(q, [L(*a) for a in P], -.12, .05, k, k); q.salvar("braz_piso"); malha("braz_piso", tex="nm_r_mosaico", escala_uv=-1.6)
    for e in (6.5, 7.0, 7.5, 8.6): faixa(p, [(e * math.cos(i * math.tau / 60), (e - .7) * math.sin(i * math.tau / 60)) for i in range(61)], .16, .062, "#55524c")
    # Fonte circular branca ao lado do monumento.
    fx, fy = L(1494, 184); N = 32; tronco(p, (fx, fy, 0), (fx, fy, .75), 4.6, 4.6, "#e9e7df", N); face(p, [(fx + 4.6 * math.cos(i * math.tau / N), fy + 4.6 * math.sin(i * math.tau / N), .75) for i in range(N)], "#f1efe7", (0, 0, 1)); face(p, [(fx + 4.2 * math.cos(i * math.tau / N), fy + 4.2 * math.sin(i * math.tau / N), .765) for i in range(N)], "#6fa3a8", (0, 0, 1)); circ(fx, fy, 4.6)
    for i in range(9): a = i * math.tau / 8; r0 = 0 if i == 8 else .8; tronco(p, (fx + r0 * math.cos(a), fy + r0 * math.sin(a), .76), (fx + r0 * 1.3 * math.cos(a), fy + r0 * 1.3 * math.sin(a), 4.6 if i == 8 else 1.7), .10, .03, "#eef4f4", 6)
    # Metade oeste arborizada, como no satélite: canteiros, bancos e postes.
    C1 = [(1452, 155), (1463, 154), (1474, 156), (1484, 154), (1451, 167), (1463, 169), (1475, 170), (1452, 182), (1464, 184), (1476, 183), (1486, 170), (1515, 186)]; E = ("inga", "jambolao", "inga", "figueira", "jambolao", "inga", "inga", "inga", "figueira", "jambolao", "inga", "palmeira")
    for i, (x, y) in enumerate(C1): a = L(x, y); canteiro(p, v, [(a[0] + 1.5 * math.cos(j * math.tau / 10), a[1] + 1.5 * math.sin(j * math.tau / 10)) for j in range(10)], g, .28, n=7); circ(*a, 1.5)
    for x, y in ((1457.5, 162), (1469, 163), (1470, 178), (1458, 176)): a, c = L(x, y); cubo(p, a - .9, a + .9, c - .25, c + .25, .38, .48, "#b8b4a8"); [cubo(p, a + s * .7 - .12, a + s * .7 + .12, c - .2, c + .2, 0, .38, "#a5a196") for s in (-1, 1)]; ret(a - .9, a + .9, c - .25, c + .25)
    for x, y in ((1447, 151), (1480, 162), (1518, 155), (1447, 188), (1481, 188), (1516, 176)): poste_globo(p, *L(x, y))
    plantar([(1440, 143), (1525, 147), (1525, 224), (1436, 214)], [(g.uniform(9, 13), x, y, "fixa:" + e) for (x, y), e in zip(C1, E)] + [(g.uniform(9, 12), x, y, "fixa:" + e) for x, y, e in ((1446, 209, "inga"), (1457, 211, "inga"), (1468, 212, "jambolao"), (1479, 213, "inga"), (1491, 213, "figueira"), (1503, 212, "inga"))])
    alfandega(L, p); b.salvar("braz_figuras"); malha("braz_figuras"); p.salvar("braz_praca"); malha("braz_praca"); v.salvar("braz_plantas"); malha("braz_plantas", somente_perto=True)
    for (a, c), z0, z1, t in ((((-.52, 1.02), (.52, 1.02)), 4.35, 5.25, 0), (((.52, -1.02), (-.52, -1.02)), 4.35, 5.25, 2)): painel(a, c, z0, z1, f"nm_braz_{t}", off=.0)
    for s in (-1, 1): painel(*(((1.17, .48), (1.17, -.48)) if s > 0 else ((-1.17, -.48), (-1.17, .48))), 4.35, 5.25, "nm_braz_1", off=.0)
    ret(-3.1, 3.1, -2.6, 2.6)
    salvar("braz-cubas", titulo="Monumento a Braz Cubas (Praça da República)", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=75, distancia_lod=110, excluir_pontos=[[1471, 157.8], [1492.1, 156.9], [1465, 182.1], [1486.2, 183.5], [1507, 179], [1544.4, 159.9], [1563.7, 164.1], [1584.7, 165.3], [1605.7, 166.6], [1603.5, 183.9], [1618.8, 170], [1611.4, 177.4], [1545.3, 213.4], [1566.2, 216.1]], sem_arvores=[[0, 0, 9]],
           spawn={"pos_local": [2, 9.5], "park_local": [6, 24], "foto_frente_local": [-4, 11], "foto_frente_altura": 2, "foto_iso_local": [14, 20], "foto_iso_altura": 9})


def fonte_mesa(p, x, y, g, q=2.1):
    """Fonte da Praça Mauá: mesa quadrada que transborda num tanque, com jatos brancos."""
    PE, AG, BR = "#a79c82", "#5f7f80", "#f2f7f8"; t = q + 1.0
    for a, b, c, d in ((-t, t, -t, -t + .25), (-t, t, t - .25, t), (-t, -t + .25, -t, t), (t - .25, t, -t, t)): cubo(p, x + a, x + b, y + c, y + d, 0, .55, PE, "#b9ae94")
    cubo(p, x - t + .25, x + t - .25, y - t + .25, y + t - .25, 0, .28, AG); cubo(p, x - q * .62, x + q * .62, y - q * .62, y + q * .62, .28, 1.12, "#55584f")
    prisma_poli(p, [(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)], 1.12, 1.42, PE, "#8fb0ad", PE); cubo(p, x - q * .6, x + q * .6, y - q * .6, y + q * .6, 1.42, 1.68, PE, "#a9c6c4")
    for i in range(9):
        a, b = x + (i % 3 - 1) * q * .36, y + (i // 3 - 1) * q * .36; h = 2.35 + (.75 if i == 4 else g.uniform(-.15, .35))
        for n_ in range(4):
            e, f = g.uniform(-.10, .10), g.uniform(-.10, .10); H = (h - 1.66) * (1 if n_ == 0 else g.uniform(.5, .85)); pt = [(0, .13), (.35, .16), (.62, .13), (.85, .08), (1, .015)]
            for (u0, r0), (u1, r1) in zip(pt, pt[1:]): tronco(p, (a + e * (1 + u0), b + f * (1 + u0), 1.66 + H * u0), (a + e * (1 + u1), b + f * (1 + u1), 1.66 + H * u1), r0, r1, BR, 6)
        tronco(p, (a, b, 1.66), (a, b, 1.82), .34, .20, BR, 9)
    for s in (-1, 1):
        for i in range(17):
            if g.random() < .22: continue
            u = -q + (i + .5) * 2 * q / 17; w = g.uniform(.05, .11); o = q + .02; z = .30
            face(p, [(x + s * o, y + u - w, 1.40), (x + s * o, y + u + w, 1.40), (x + s * (o + .28), y + u + w * 1.6, z), (x + s * (o + .28), y + u - w * 1.6, z)], "#dfeaea", (s, 0, 0)); face(p, [(x + u - w, y + s * o, 1.40), (x + u + w, y + s * o, 1.40), (x + u + w * 1.6, y + s * (o + .28), z), (x + u - w * 1.6, y + s * (o + .28), z)], "#dfeaea", (0, s, 0))
    ret(x - t, x + t, y - t, y + t)


def ninfa_com_concha():
    """Praça Visconde de Mauá: a ninfa de bronze entre as duas fontes, o caminho de mosaico até o Paço e o busto do Visconde."""
    centro, giro = [1131, 279], -85.4; g = random.Random(12); b, p, v, v2 = Malha(), Malha(), Malha(), Malha(); B, E = "#4b4d42", "#35372f"; GR, GR2 = "#aaa294", "#bcb5a7"
    # Pedestal de granito com base, corpo e cimalha.
    cubo(p, -1.72, 1.72, -.78, .78, 0, .30, GR, GR2); cubo(p, -1.52, 1.52, -.62, .62, .30, 1.50, GR); cubo(p, -1.66, 1.66, -.72, .72, 1.50, 1.66, GR2); cubo(p, -1.60, 1.60, -.68, .68, 1.66, 1.78, GR, GR2); ret(-1.72, 1.72, -.78, .78)
    # Ninfa: sentada sobre o manto, tronco no lado +X, pernas para -X, concha na mão e cântaro virado.
    pedra = [caixa((0, 0, .05), (1.18, .40, .05), .04, E, k=.02)] + [bola((-.95 + i * .27, .02 * math.sin(i * 2), .12), (.22, .34 - .02 * (i % 3), .085), E, k=.06) for i in range(8)]
    corpo = [bola((.36, -.04, .30), (.20, .19, .165), B, k=.07), osso((.38, -.05, .36), (.47, -.02, .60), .145, .125, B, k=.07), osso((.47, -.02, .60), (.53, .03, .80), .125, .135, B, k=.06), osso((.45, .15, .83), (.63, -.11, .84), .062, .062, B, k=.06), osso((.55, .04, .86), (.57, .08, .97), .052, .048, B, k=.03)]
    corpo += [bola((.53, .155, .725), (.055, .06, .055), B, k=.03), bola((.65, .075, .725), (.055, .06, .055), B, k=.03)]
    pernas = [osso((.30, .08, .28), (-.14, .27, .30), .118, .082, B, k=.05), osso((-.14, .27, .30), (-.50, .10, .19), .078, .046, B, k=.03), osso((-.50, .10, .19), (-.66, .16, .16), .040, .028, B, k=.02), osso((.28, -.08, .26), (-.18, .02, .26), .115, .080, B, k=.05), osso((-.18, .02, .26), (-.64, -.04, .20), .074, .044, B, k=.03), osso((-.64, -.04, .20), (-.80, .03, .17), .040, .028, B, k=.02)]
    bracos = [osso((.46, .17, .83), (.60, .34, .58), .050, .042, B, k=.03), osso((.60, .34, .58), (.83, .34, .36), .042, .028, B, k=.02), bola((.87, .34, .33), (.055, .035, .022), B, k=.02), osso((.65, -.11, .83), (.80, -.10, .56), .050, .042, B, k=.03), osso((.80, -.10, .56), (.92, -.02, .30), .042, .028, B, k=.02), bola((.94, .0, .25), (.04, .035, .04), B, k=.02)]
    manto = [osso((.20, .05, .33), (-.32, .17, .27), .145, .10, B, k=.06), osso((.42, -.19, .28), (.40, -.15, .80), .07, .05, B, k=.05), osso((.36, -.16, .30), (-.5, -.16, .18), .12, .08, B, k=.06)]
    cab = cabeca((.61, .13, 1.06), (26, 0, -30), False, E, True) + [bola((.585, .10, 1.10), (.098, .11, .085), E, k=.012), bola((.53, .03, 1.09), (.055, .06, .055), E, k=.012)]
    esculpir(b, pedra + corpo + pernas + bracos + manto + cab, .026, B, relevo=pregas(17, .008, .1, .42), onde=(0, 0, 1.78, 0), esc=1.28, oclusao=.7, brilho=.2)
    e = 1.28; K = lambda x, y, z: (x * e, y * e, 1.78 + z * e)
    tronco(b, K(1.0, .06, .13), K(1.12, -.18, .24), .13 * e, .17 * e, B, 14); tronco(b, K(1.12, -.18, .24), K(1.15, -.25, .27), .17 * e, .06 * e, B, 14); tronco(b, K(1.0, .06, .13), K(.985, .10, .12), .16 * e, .16 * e, E, 14); tronco(b, K(-1.02, 0, .09), K(-1.02, 0, .26), .10 * e, .22 * e, B, 18); tronco(b, K(-1.02, 0, .26), K(-1.02, 0, .29), .24 * e, .24 * e, B, 18)
    tronco(b, K(.90, .36, .31), K(.95, .37, .30), .025 * e, .075 * e, E, 8)
    # Fontes, canteiros em cunha e a escada do sanitário subterrâneo com o pilar.
    for s in (-1, 1): fonte_mesa(p, s * 6.0, 0, g)
    MU, TO, GRA = "#a2977f", "#b8ad95", "#6f8a3f"
    for q in ([(-15, -4.4), (-11, -8), (11, -8), (15, -4.4), (15, -3.4), (-15, -3.4)], [(-15, 3.4), (-2.6, 3.4), (-2.6, 8.4), (-11, 8.4), (-15, 5)], [(2.6, 3.4), (15, 3.4), (15, 5), (11, 8.4), (2.6, 8.4)], [(-15, -3.4), (-9.3, -3.4), (-9.3, 3.4), (-15, 3.4)], [(9.3, -3.4), (15, -3.4), (15, 3.4), (9.3, 3.4)], [(-2.7, -3.4), (2.7, -3.4), (2.7, 3.4), (-2.7, 3.4)]):
        prisma_poli(p, q, -.1, .30, MU, GRA); x0, x1, y0, y1 = min(a for a, _ in q), max(a for a, _ in q), min(c for _, c in q), max(c for _, c in q)
        for _ in range(int((x1 - x0) * (y1 - y0) * 1.5)):
            x, y = g.uniform(x0 + .3, x1 - .3), g.uniform(y0 + .3, y1 - .3)
            if (abs(x) < 2.0 and abs(y) < 1.1) or (abs(x) - 6) ** 2 < 10 and abs(y) < 3.2 or abs(x) + max(0, abs(y) - 4.2) * 1.05 > 14.7: continue
            folhagem_baixa(v, x, y, g, g.uniform(.55, .95), 9, g.choice((("#5c8a34", "#79a645", "#466f2a"), ("#6c9a3c", "#87b04c", "#4f7a30"))))
    borda = [(-15, -4.4), (-11, -8), (11, -8), (15, -4.4), (15, 5), (11, 8.4), (2.6, 8.4)]
    faixa(p, borda + [], .34, .42, TO); faixa(p, [(-2.6, 8.4), (-11, 8.4), (-15, 5), (-15, -4.4)], .34, .42, TO)
    for x0, y0, x1, y1 in ((-15, -4.4, 15, 8.4), (-11, -8, 11, -4.4)): ret(x0, x1, y0, y1)
    for s in (-1, 1): cubo(p, s * 2.6 - .15, s * 2.6 + .15, 3.4, 8.4, 0, .95, MU, TO); cubo(p, min(s * .35, s * 2.45), max(s * .35, s * 2.45), 3.6, 8.0, .02, .06, "#26251f"); [cubo(p, min(s * .35, s * 2.45), max(s * .35, s * 2.45), 8.0 - i * .35, 8.3 - i * .35, .06, .075, "#8d8571") for i in range(5)]
    cubo(p, -2.6, 2.6, 3.4, 3.7, 0, .95, MU, TO); prisma_poli(p, [(-.22, 6.4), (.22, 6.4), (.22, 8.5), (-.22, 8.5)], 0, 2.9, "#8f8976", "#a39d8a")
    # Vaso com palmeirinha atrás, como na foto do fundo.
    for s in (-1, 1):
        tronco(p, (s * 4.2, -6.6, .3), (s * 4.2, -6.6, .95), .28, .52, "#8e8a80", 12)
        for i in range(16): a = i * math.tau / 16; folha = [(s * 4.2, -6.6, .95), (s * 4.2 + .8 * math.cos(a - .12), -6.6 + .8 * math.sin(a - .12), 1.55 + .3 * (i % 3)), (s * 4.2 + 1.15 * math.cos(a), -6.6 + 1.15 * math.sin(a), 1.35 + .35 * (i % 3)), (s * 4.2 + .8 * math.cos(a + .12), -6.6 + .8 * math.sin(a + .12), 1.55 + .3 * (i % 3))]; v.tri(folha, g.choice(("#6f9a3c", "#557f30")), 1.)
    # Piso de mosaico português com círculos e quadros no eixo do Paço.
    k = "#cfc6b2"; q = Malha(); prisma_poli(q, [(30, -15.5), (28, 81.5), (-28, 89.5), (-28, -16.5)], -.12, .05, k, k); q.salvar("maua_piso"); malha("maua_piso", tex="nm_r_mosaico", escala_uv=-1.6)
    D = "#6b675d"; circulo = lambda x, y, r, l=.3: faixa(p, [(x + r * math.cos(i * math.tau / 40), y + r * math.sin(i * math.tau / 40)) for i in range(41)], l, .062, D); quadro = lambda x0, x1, y0, y1, l=.3: faixa(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], l, .062, D)
    for y in (16, 30, 44): circulo(0, y, 2.4); circulo(0, y, 1.3); quadro(-3.2, 3.2, y - 3.2, y + 3.2)
    for y in (23, 37): faixa(p, [(0, y - 2.6), (2.6, y), (0, y + 2.6), (-2.6, y), (0, y - 2.6)], .3, .062, D)
    quadro(-24, 24, 53, 79, .45); quadro(-22.8, 22.8, 54.2, 77.8, .25); [circulo(0, 66, r, .35) for r in (2, 3.4, 5.2)]; quadro(-6.2, 6.2, 59.8, 72.2, .35); [quadro(s * 14 - 4.5, s * 14 + 4.5, 61, 71) for s in (-1, 1)]
    for s in (-1, 1): faixa(p, [(s * 4.3, 11), (s * 4.3, 53)], .35, .062, D)
    # Três canteiros altos de cada lado, com banco na borda.
    for s in (-1, 1):
        for y in (17, 30, 43):
            x0, x1 = sorted((s * 5.4, s * 9.6)); cubo(p, x0, x1, y - 4, y + 4, 0, .48, MU, "#5f5140"); ret(x0, x1, y - 4, y + 4)
            for a, c, d, e_ in ((x0, x1, y - 4, y - 3.65), (x0, x1, y + 3.65, y + 4), (x0, x0 + .35, y - 4, y + 4), (x1 - .35, x1, y - 4, y + 4)): cubo(p, a, c, d, e_, .48, .56, TO)
            for _ in range(105): folhagem_baixa(v2, g.uniform(x0 + .5, x1 - .5), g.uniform(y - 3.5, y + 3.5), g, g.uniform(.95, 1.5), 13, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#7a8f3a", "#94a84a", "#5b7030"), ("#6d4a3c", "#87594a", "#543a30"))))
    # Busto do Visconde de Mauá: laje curva de concreto e sebe de ixoras vermelhas. Ponto aproximado, na borda sul da praça.
    mx, my = -20, 24; CO = "#bdb39d"; perfil = [(-.30, 0), (.30, 0), (.27, .75), (.42, 1.30), (.48, 1.62), (-.42, 1.62), (-.34, 1.36), (-.10, 1.05), (-.24, .6)]
    for s in (-1, 1): face(p, [(mx + s * .42, my + y, z) for y, z in perfil], CO, (s, 0, 0))
    for (y0, z0), (y1, z1) in zip(perfil, perfil[1:] + perfil[:1]): face(p, [(mx - .42, my + y0, z0), (mx + .42, my + y0, z0), (mx + .42, my + y1, z1), (mx - .42, my + y1, z1)], CO, (0, z1 - z0, -(y1 - y0)))
    tex_placa("nm-maua", ["IRINEU EVANGELISTA", "DE SOUZA", "VISCONDE DE MAUÁ", "1813 - 1889"], fundo=(70, 66, 56), cor=(214, 204, 176)); painel((mx - .33, my + .31), (mx + .33, my + .31), .85, 1.18, "nm_maua", off=.13)
    busto(b, mx, my, 1.62, 0, .82, "#8b8069", cabelo="#7a705b", barba=True, traje="terno", calvo=True); circ(mx, my, .6)
    for s in (-1, 1): sebe(v, [(mx + s * .8, my - .5), (mx + s * 4.2, my - .5)], 1.1, 0, .95, g, ("#4f7a34", "#6a9440", "#c4372f", "#39622a", "#d2493c", "#5f8a3a"), 120); ret(*sorted((mx + s * .8, mx + s * 4.2)), my - 1, my)
    # Renques densos de árvores ao norte e ao sul, como no satélite.
    A = [(s * x, y) for s in (-1, 1) for x, y in ((14, 13), (22, 9), (23, 19), (14.5, 25), (22, 30), (14, 37), (23, 41), (15, 48), (20, 0), (21, -9))]; Ar = []
    for i, (x, y) in enumerate(A):
        if abs(x - mx) < 5.5 and abs(y - my) < 4: y += 5
        canteiro(p, v, [(x + 1.3 * math.cos(j * math.tau / 10), y + 1.3 * math.sin(j * math.tau / 10)) for j in range(10)], g, .22, n=5); circ(x, y, .8); w = mundo(centro, giro, x, y); Ar.append((g.uniform(9.5, 13), w[0], w[1], "fixa:" + ("jambolao", "inga", "figueira", "inga")[i % 4]))
    for x in (-24.5, 24.5): poste_globo(p, x, 4); poste_globo(p, x, 34); poste_globo(p, x, 60)
    for s in (-1, 1): poste_globo(p, s * 4.6, 23.5); poste_globo(p, s * 4.6, 36.5)
    plantar([mundo(centro, giro, *q) for q in ((31, -17), (29, 82), (-29, 90), (-29, -18))], Ar)
    b.salvar("maua_figuras"); malha("maua_figuras"); p.salvar("maua_praca"); malha("maua_praca"); v.salvar("maua_plantas"); malha("maua_plantas", somente_perto=True); v2.salvar("maua_canteiros"); malha("maua_canteiros", somente_perto=True)
    salvar("ninfa-com-concha", titulo="Ninfa com Concha (Praça Mauá)", centro=centro, giro_graus=giro, raio_visivel=460, raio_colisao=100, distancia_lod=110, excluir_pontos=[[1129.6, 280.6], [1191.7, 297.2], [1170.8, 295.5], [1153.4, 260.9], [1174.1, 265.1], [1195.2, 265.3]], sem_arvores=[[0, 0, 12]],
           spawn={"pos_local": [3, 13], "park_local": [0, 84], "foto_frente_local": [2, 13], "foto_frente_altura": 2, "foto_iso_local": [20, 40], "foto_iso_altura": 18})


def frusto(m, base, topo, cor, x=0, y=0, tampa=None):
    """Tronco de pirâmide: base e topo são (meia largura, meia profundidade, z)."""
    (a, b, z0), (c, d, z1) = base, topo; B = [(-a, -b), (a, -b), (a, b), (-a, b)]; T = [(-c, -d), (c, -d), (c, d), (-c, d)]
    for i, n in enumerate(((0, -1, .2), (1, 0, .2), (0, 1, .2), (-1, 0, .2))): j = (i + 1) % 4; face(m, [(x + B[i][0], y + B[i][1], z0), (x + B[j][0], y + B[j][1], z0), (x + T[j][0], y + T[j][1], z1), (x + T[i][0], y + T[i][1], z1)], cor, n)
    face(m, [(x + u, y + w, z1) for u, w in T], tampa or cor, (0, 0, 1))


def banco_praca(p, x, y, giro=0, cor="#6b4a30"):
    c, s = math.cos(math.radians(giro)), math.sin(math.radians(giro)); R = lambda u, w: (x + u * c - w * s, y + u * s + w * c); q = lambda u0, u1, w0, w1: [R(u0, w0), R(u1, w0), R(u1, w1), R(u0, w1)]
    for u in (-.75, .75): prisma_poli(p, q(u - .05, u + .05, -.24, .24), 0, .42, "#2d332f")
    for w in (-.2, -.02, .16): prisma_poli(p, q(-.95, .95, w - .07, w + .07), .42, .47, cor)
    for z in (.62, .80): prisma_poli(p, q(-.95, .95, -.30, -.26), z, z + .12, cor)
    circ(x, y, .6)


def padre_voador():
    """Bartolomeu de Gusmão, Praça Rui Barbosa: obelisco com o padre de bronze, o busto de D. João V atrás, relevos e candelabros."""
    centro, giro = [1000, 334], 104.; g = random.Random(3); b, p, v, q = (Malha() for _ in range(4)); PE, PC, PS, B, C = "#b3a793", "#c2b7a3", "#9d917e", "#3f423c", "#2d302b"
    N = 40; prisma_poli(p, anel(5.0, N), 0, .20, PE, PC); circ(0, 0, 3.1)
    frusto(p, (2.45, 2.45, .20), (1.95, 1.95, .95), PE); cubo(p, -1.72, 1.72, -1.72, 1.72, .95, 1.22, PC); cubo(p, -1.6, 1.6, -1.6, 1.6, 1.22, 2.45, PE); cubo(p, -1.62, 1.62, -1.62, 1.62, 2.45, 2.62, B); cubo(p, -1.6, 1.6, -1.6, 1.6, 2.62, 2.85, PE); cubo(p, -1.74, 1.74, -1.74, 1.74, 2.85, 3.0, PC); frusto(p, (1.6, 1.6, 3.0), (1.2, 1.15, 3.4), PE)
    for sx in (-1, 1):
        for sy in (-1, 1): frusto(p, (.5, .5, .2), (.36, .36, .9), PC, sx * 2.05, sy * 2.05)
    # Blocos das quatro faces: o do padre, o do rei e os dois laterais com relevo e saia curva.
    cubo(p, -.92, .92, 1.6, 2.45, .2, 3.35, PE); cubo(p, -1.0, 1.0, 1.6, 2.53, 3.35, 3.5, PC); cubo(p, -.72, .72, -2.3, -1.6, .2, 3.15, PE); cubo(p, -.80, .80, -2.38, -1.6, 3.15, 3.3, PC)
    for s in (-1, 1):
        cubo(p, *sorted((s * 1.6, s * 2.25)), -.95, .95, .2, 3.0, PE); cubo(p, *sorted((s * 1.6, s * 2.36)), -1.05, 1.05, 3.0, 3.18, PC); perfil = [(2.25, 1.9), (2.42, 1.86), (2.44, 1.5), (2.62, 1.1), (3.0, .85), (3.45, .72), (3.45, .2), (2.25, .2)]
        for t in (-1, 1): face(p, [(s * x, t * .85, z) for x, z in perfil], PE, (0, t, 0))
        for (x0, z0), (x1, z1) in zip(perfil, perfil[1:-1]): face(p, [(s * x0, -.85, z0), (s * x0, .85, z0), (s * x1, .85, z1), (s * x1, -.85, z1)], PC, (s * (z0 - z1 + .01), 0, x1 - x0 + .01))
        for t in (-1, 1): frusto(p, (.22, .24, .80), (.02, .02, 1.08), PC, s * 3.12, t * .45)
        cubo(p, *sorted((s * 2.25, s * 2.30)), -.78, .78, 2.02, 2.92, PC); cubo(p, *sorted((s * 2.29, s * 2.32)), -.66, .66, 2.10, 2.84, B)
        # Troféu de bronze: livros, instrumentos e folhas.
        t_ = [caixa((s * 1.95, y, 3.25), (.20, .26, .05), .02, C, k=.02) for y in (-.35, .30)] + [bola((s * (1.85 + g.uniform(-.2, .25)), g.uniform(-.75, .75), 3.30 + g.uniform(0, .22)), (g.uniform(.06, .14), g.uniform(.08, .17), g.uniform(.05, .10)), B, k=.03) for _ in range(20)] + [osso((s * 2.0, -.1, 3.35), (s * 1.75, .35, 3.75), .03, .025, B, k=.02), osso((s * 2.1, .5, 3.25), (s * 2.35, .85, 3.12), .05, .02, B, k=.02)]
        esculpir(b, t_, .036, B, oclusao=.6)
    # Relevo de Santos Dumont de chapéu num lado e do balão diante da Corte no outro.
    esculpir(b, [bola((-2.33, 0, 2.52), (.05, .10, .13), B, k=.02), bola((-2.36, 0, 2.63), (.06, .20, .02), C, k=.01), bola((-2.34, 0, 2.69), (.05, .11, .06), C, k=.02), bola((-2.33, 0, 2.24), (.06, .26, .13), B, k=.05)], .02, B)
    esculpir(b, [bola((2.33, -.38, 2.52), (.05, .16, .14), B, k=.02), bola((2.33, -.38, 2.68), (.04, .05, .07), B, k=.02)] + [caixa((2.33, -.38 + i * .13, 2.36), (.03, .05, .11), .01, B, k=.01) for i in range(8)] + [bola((2.33, .38, 2.68), (.03, .06, .07), B, k=.01)], .022, B)
    # Obelisco com a volta redonda, volutas, painéis de bronze e friso no alto.
    frusto(p, (1.08, .98, 3.4), (.44, .42, 9.5), PE); frusto(p, (.44, .42, 9.5), (.30, .28, 9.75), PC); cubo(p, -.55, .55, -.53, .53, 8.85, 9.02, PC); cubo(p, -1.02, 1.02, -.94, .94, 4.60, 4.70, PC)
    for t in (-1, 1): face(p, [(.98 * math.cos(i * math.tau / 28), t * .92, 6.45 + .98 * math.sin(i * math.tau / 28)) for i in range(28)], PC, (0, t, 0)); face(p, [(.60 * math.cos(i * math.pi / 16) if i <= 16 else (-.60 if i == 17 else .60), t * .94, 6.35 + .62 * math.sin(i * math.pi / 16) if i <= 16 else 5.05) for i in range(19)], B, (0, t, 0)); [tronco(p, (s * .74, t * .90, 5.85), (s * .74, t * 1.02, 5.85), .17, .13, PC, 14) for s in (-1, 1)]
    for i in range(28): a0, a1 = i * math.tau / 28, (i + 1) * math.tau / 28; face(p, [(.98 * math.cos(a), t * .92, 6.45 + .98 * math.sin(a)) for a, t in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))], PE, (math.cos(a0), 0, math.sin(a0)))
    esculpir(b, [bola((0, .95, 6.50), (.34, .10, .36), "#5b5e55", k=.02), osso((-.12, .96, 6.12), (.12, .96, 6.12), .05, .05, B, k=.02), caixa((0, .95, 5.98), (.14, .06, .07), .02, "#565950", k=.02)] + [bola((g.uniform(-.45, .45), .95, 5.15 + g.uniform(0, .35)), (.06, .04, .09), B, k=.02) for _ in range(16)], .028, B)
    # Degraus da frente entre duas volutas de pedra.
    for i in range(3): cubo(p, -1.15, 1.15, 2.45, 4.1 - i * .5, .2 + i * .22, .42 + i * .22, PE, PC)
    for s in (-1, 1): perf = [(2.45, .2), (4.35, .2)] + [(3.75 + .6 * math.cos(i * math.pi / 14), .42 + .62 * math.sin(i * math.pi / 14)) for i in range(8)] + [(2.45, 1.1)]; [face(p, [(x, y, z) for y, z in perf], PC, (d, 0, 0)) for x, d in ((s * 1.15, -s), (s * 1.55, s))]; [face(p, [(s * 1.15, y0, z0), (s * 1.55, y0, z0), (s * 1.55, y1, z1), (s * 1.15, y1, z1)], PC, (0, z1 - z0 + .3 * 0 if z1 < z0 else .1, 1)) for (y0, z0), (y1, z1) in zip(perf[1:], perf[2:])]; ret(*sorted((s * 1.15, s * 1.55)), 2.45, 4.3)
    ret(-1.15, 1.15, 2.45, 4.1)
    tex_placa("nm-padre", ["A CIDADE DE SANTOS", "AO SEU GLORIOSO FILHO", "PADRE BMEU. LOURENÇO DE GUSMÃO", "O PRECURSOR DA NAVEGAÇÃO AÉREA", "1685   -   1724"], w=320, h=200, fundo=(180, 168, 148), cor=(62, 58, 50), tam=22, borda=(180, 168, 148)); painel((-.72, 2.45), (.72, 2.45), 1.85, 2.72, "nm_padre", off=.012); cubo(p, -.34, .34, 2.45, 2.48, 2.80, 3.24, "#8a7a4a")
    esculpir(b, [bola((.92 * math.cos(a), 2.50, 2.05 + 1.02 * math.sin(a)), (.11, .09, .11), "#33372f", k=.04) for a in (math.pi + i * math.pi / 18 for i in range(19))], .034, "#33372f", relevo=lambda P: .02 * np.sin(34 * P[..., 0]) * np.sin(36 * P[..., 2]), oclusao=.6)
    # Padre: batina com botões, romeira, capa atirada para trás, mãos no peito e olhos no céu.
    ba = [osso((0, 0, 1.0), (0, .02, .10), .175, .27, B, k=.05), osso((-.04, -.10, 1.40), (-.24, -.16, .42), .13, .14, C, k=.06), osso((-.20, -.10, 1.30), (-.36, -.10, .72), .06, .12, C, k=.05), osso((0, .0, 1.50), (0, .01, 1.30), .13, .225, C, k=.03), osso((0, .16, 1.0), (.03, .22, .40), .02, .025, C, k=.01)]
    bra = braco((-.19, 0, 1.43), (-.33, .06, 1.18), (-.06, .25, 1.24), 1.08, B, B, .4) + braco((.19, 0, 1.43), (.33, .06, 1.18), (.07, .25, 1.20), 1.08, B, B, .4)
    esculpir(b, tronco_corpo(1.03, B) + ba + bra + cabeca((0, .01, 1.665), (-20, 0, 0), False, C, True) + [bola((-.1, .10, .05), (.05, .11, .04), C, k=.02), bola((.1, .10, .05), (.05, .11, .04), C, k=.02)], .028, B, relevo=pregas(17, .014, .0, 1.05), chao=0., onde=(0, 2.0, 3.5, 0), esc=1.30, oclusao=.65)
    # D. João V: armadura, manto e peruca de cachos, virado para trás.
    cachos = [bola((s * (.13 + .035 * math.sin(i * 2.2) + .012 * i), -.02 + .02 * math.cos(i * 1.7), .93 - i * .055), (.065, .075, .05), C, k=.012) for s in (-1, 1) for i in range(9)] + [bola((s * .05, .02, .95), (.075, .10, .06), C, k=.02) for s in (-1, 1)]
    busto(b, 0, -1.95, 3.3, 180, 1.42, B, cabelo=C, traje="toga", extra=cachos)
    tex_placa("nm-rei", ["DOM JOÃO V", "REI DE PORTUGAL", "PROTETOR DO PADRE", "BARTOLOMEU DE GUSMÃO"], fundo=(58, 62, 55), cor=(150, 152, 138), tam=20); painel((.46, -2.3), (-.46, -2.3), 2.2, 2.75, "nm_rei", off=.03)
    # Quatro candelabros de ferro com fuste torcido e cariátides.
    F, OU = "#23251f", "#8d7436"
    for x, y in ((-9.2, 7), (9.2, 7), (-9.2, -7), (9.2, -7)):
        prisma_poli(p, [(x + .62 * math.cos(i * math.tau / 8), y + .62 * math.sin(i * math.tau / 8)) for i in range(8)], 0, .28, "#a29c8e"); p.loft([(.28, .48, .48), (.50, .46, .46), (.60, .34, .34), (1.45, .31, .31), (1.52, .38, .38), (1.60, .38, .38)], F, x, y); p.loft([(1.36, .34, .34), (1.44, .34, .34)], OU, x, y)
        for k in range(3): a = k * math.tau / 3; tronco(p, (x + .12 * math.cos(a), y + .12 * math.sin(a), 1.95), (x + .40 * math.cos(a), y + .40 * math.sin(a), 1.68), .13, .09, F, 8); tronco(p, (x + .17 * math.cos(a), y + .17 * math.sin(a), 1.95), (x + .20 * math.cos(a), y + .20 * math.sin(a), 2.18), .08, .07, F, 8); tronco(p, (x + .16 * math.cos(a), y + .16 * math.sin(a), 2.2), (x + .20 * math.cos(a), y + .20 * math.sin(a), 2.95), .05, .04, OU, 6)
        for k in range(26): z = 1.6 + k * .15; r = .085 - .0012 * k; [tronco(p, (x + .035 * math.cos(z * 5 + h), y + .035 * math.sin(z * 5 + h), z), (x + .035 * math.cos((z + .15) * 5 + h), y + .035 * math.sin((z + .15) * 5 + h), z + .15), r * .75, r * .75, F, 6) for h in (0, math.pi)]
        for z in (3.05, 4.55): p.loft([(z, .08, .08), (z + .06, .17, .17), (z + .14, .08, .08)], F, x, y)
        aro = [(.30 * math.sin(i * math.pi / 7), 5.55 + .52 * (1 - math.cos(i * math.pi / 7))) for i in range(8)]
        for s in (-1, 1): [tronco(p, (x + s * r0, y, z0), (x + s * r1, y, z1), .022, .022, F, 5) for (r0, z0), (r1, z1) in zip(aro, aro[1:])]
        p.loft([(5.55, .05, .05), (5.72, .16, .16), (6.0, .20, .20), (6.12, .10, .10)], "#efece0", x, y); circ(x, y, .45)
    # Gramado redondo, piso de mosaico, bancos e as árvores grandes que fecham a praça.
    prisma_poli(p, anel(7.6, N), -.1, .10, "#d5d0c4", "#6f8f3f")
    for _ in range(120): a = g.uniform(0, math.tau); r = g.uniform(5.2, 6.4); folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.38, .6), 9, ("#5c8a34", "#79a645", "#466f2a"))
    L = lambda x, y: local(centro, giro, x, y); P = [(1015.5, 355), (1023, 313), (1008, 313), (992, 320), (971, 344)]; k = "#c4bcab"; Q = [L(*a) for a in P]; prisma_poli(q, Q, -.12, .05, k, k); q.salvar("padre_piso"); malha("padre_piso", tex="nm_r_mosaico", escala_uv=-1.6); D = "#4f4c47"
    for r in (8.0, 10.6): faixa(p, [(r * math.cos(i * math.tau / 60), r * math.sin(i * math.tau / 60)) for i in range(61)], .3, .062, D)
    for i in range(24): a = i * math.tau / 24; faixa(p, [(8.3 * math.cos(a), 8.3 * math.sin(a)), (9.4 * math.cos(a + .08), 9.4 * math.sin(a + .08)), (10.4 * math.cos(a), 10.4 * math.sin(a))], .28, .062, D)
    T = [(1013, 350, "jambolao"), (1003, 349.5, "inga"), (993, 347, "jambolao"), (982, 343.5, "inga"), (1016, 340, "inga"), (1018, 328, "jambolao"), (1019, 317, "inga"), (1008, 317.5, "jambolao"), (996, 321.5, "inga"), (987, 330, "jambolao")]
    for x, y, e in T: a, c = L(x, y); canteiro(p, v, [(a + 1.4 * math.cos(j * math.tau / 12), c + 1.4 * math.sin(j * math.tau / 12)) for j in range(12)], g, .25, borda="#cfcabd", n=9); circ(a, c, .8)
    for i in range(8): a = i * math.tau / 8 + .39; banco_praca(p, 11.6 * math.cos(a), 11.6 * math.sin(a), math.degrees(a) + 90) if all(math.dist((11.6 * math.cos(a), 11.6 * math.sin(a)), L(x, y)) > 2.6 for x, y, _ in T) else None
    plantar([(1018, 359), (1026, 310), (1006, 310), (989, 317), (967, 345)], [(g.uniform(11, 14), x, y, "fixa:" + e) for x, y, e in T])
    b.salvar("padre_figuras"); malha("padre_figuras"); p.salvar("padre_pedra"); malha("padre_pedra"); v.salvar("padre_plantas"); malha("padre_plantas", somente_perto=True)
    salvar("padre-voador", titulo="Bartolomeu de Gusmão, o Padre Voador (Praça Rui Barbosa)", centro=centro, giro_graus=giro, raio_visivel=460, raio_colisao=50, distancia_lod=110, excluir_pontos=[[1010.1, 332.4]], sem_arvores=[[0, 0, 9]], spawn={"pos_local": [2, 9], "park_local": [28, 0], "foto_frente_local": [-4, 11], "foto_frente_altura": 2, "foto_iso_local": [12, 14], "foto_iso_altura": 9})


LUGARES = {"braz-cubas": braz_cubas, "ninfa-com-concha": ninfa_com_concha, "padre-voador": padre_voador}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
