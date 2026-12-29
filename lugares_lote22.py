"""Lote 22: resto da orla, Embaré, Aparecida, Estuário e Ponta da Praia do índice do Novo Milênio.

Uso: python3 lugares_lote22.py [slug ...]; depois python3 compilar_marcos.py.
"""
from __future__ import annotations

import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

from esculpir import bola, caixa, esculpir, osso
from estatuas import braco, busto, perna, pregas, tronco_corpo
from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, plantar, prisma_poli
from lugares_lote3 import grava, texto
from lugares_lote4 import cabeca
from lugares_lote10 import face
from lugares_lote19 import banco_praca, canteiro, frusto, local, poste_globo, sebe, tex_pedra, tex_placa
from lugares_lote20 import extrude_x, figura, roda
from lugares_lote21 import RELVA, capim, entrega
from malha_util import Malha


def chapa(m, perfil, y0, y1, cor, lado=None, x=0, y=0, z=0, giro=0):
    """Recorte vertical: contorno (x, z) qualquer, côncavo ou não, com espessura de y0 a y1."""
    o = Malha(); prisma_poli(o, perfil, -y1, -y0, lado or cor, cor, cor); o.v = [(u, -w, v) for u, v, w in o.v]; junta(m, o, x, y, z, giro)


def fita(m, pts, larg, esp, cor, x=0, y=0, z=0, giro=0, borda=None):
    """Faixa dobrada de chapa: linha (x, z) com largura em y e espessura no plano."""
    N = []
    for i in range(len(pts)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; N.append((-(b[1] - a[1]) / d * esp / 2, (b[0] - a[0]) / d * esp / 2))
    E = [(p[0] + n[0], p[1] + n[1]) for p, n in zip(pts, N)]; D = [(p[0] - n[0], p[1] - n[1]) for p, n in zip(pts, N)]; o = Malha(); w = larg / 2
    for i in range(len(pts) - 1):
        n = N[i]; face(o, [(E[i][0], -w, E[i][1]), (E[i + 1][0], -w, E[i + 1][1]), (E[i + 1][0], w, E[i + 1][1]), (E[i][0], w, E[i][1])], cor, (n[0], 0, n[1])); face(o, [(D[i][0], -w, D[i][1]), (D[i + 1][0], -w, D[i + 1][1]), (D[i + 1][0], w, D[i + 1][1]), (D[i][0], w, D[i][1])], cor, (-n[0], 0, -n[1]))
        for s in (-1, 1): face(o, [(E[i][0], s * w, E[i][1]), (E[i + 1][0], s * w, E[i + 1][1]), (D[i + 1][0], s * w, D[i + 1][1]), (D[i][0], s * w, D[i][1])], borda or cor, (0, s, 0))
    for i, s in ((0, -1), (-1, 1)): face(o, [(E[i][0], -w, E[i][1]), (E[i][0], w, E[i][1]), (D[i][0], w, D[i][1]), (D[i][0], -w, D[i][1])], borda or cor, (s * (pts[i][0] - pts[1 if i == 0 else -2][0]) * s, 0, (pts[i][1] - pts[1 if i == 0 else -2][1])))
    junta(m, o, x, y, z, giro)


def curva(*P, n=14):
    """Pontos de uma curva suave que passa por P (Catmull-Rom)."""
    Q = [P[0], *P, P[-1]]; R = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = (np.array(q, float) for q in Q[i - 1:i + 3])
        for k in range(n): t = k / n; R.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return R + [tuple(P[-1])]


def engrenagem(m, x, y, z, r, cor="#c9a03a", fundo=None, esp=.05, giro=0):
    """Roda dentada do Rotary em pé, de frente para +Y."""
    o = Malha(); N = 24
    for i in range(N):
        a, b = i * math.tau / N, (i + 1) * math.tau / N; P = lambda q, t: (q * math.cos(t), q * math.sin(t)); chapa(o, [P(r * .72, a), P(r * .92, a), P(r * .92, b), P(r * .72, b)], 0, esp, cor); c = (a + b) / 2; chapa(o, [P(r * .9, c - .07), P(r, c - .05), P(r, c + .05), P(r * .9, c + .07)], 0, esp, cor)
    for i in range(6): a = i * math.tau / 6; n = (-math.sin(a) * r * .07, math.cos(a) * r * .07); chapa(o, [(r * .1 * math.cos(a) + n[0], r * .1 * math.sin(a) + n[1]), (r * .1 * math.cos(a) - n[0], r * .1 * math.sin(a) - n[1]), (r * .75 * math.cos(a) - n[0], r * .75 * math.sin(a) - n[1]), (r * .75 * math.cos(a) + n[0], r * .75 * math.sin(a) + n[1])], 0, esp, cor)
    chapa(o, [(r * .2 * math.cos(i * math.tau / 12), r * .2 * math.sin(i * math.tau / 12)) for i in range(12)], 0, esp * 1.3, cor)
    if fundo: chapa(o, [(r * .9 * math.cos(i * math.tau / 24), r * .9 * math.sin(i * math.tau / 24)) for i in range(24)], -.01, .006, fundo)
    junta(m, o, x, y, z, giro)


def setor(m, x0, x1, y0, y1, z0, z1, tex, **k): painel((x0, y0), (x1, y1), z0, z1, tex, off=k.pop("off", .012), **k)


def dez_km():
    """O número 10 dos 10 KM Tribuna, dobrado numa só chapa de aço verde."""
    p = Malha(); c = [(.42 + 1.02 * math.cos(a), 1.10 + 1.06 * math.sin(a)) for a in (math.radians(258 + i * 14) for i in range(24))]
    fita(p, curva((-1.95, 1.52), (-1.45, 2.05), (-.92, 2.28), n=6) + [(-.90, 2.26), (-.90, 1.55)] + curva((-.88, 1.40), (-.72, .72), (-.25, .16), (.21, .06), n=6) + c, 1.25, .045, "#4db888", borda="#3a9a70")
    ret(-1.0, 1.5, -.65, .65); entrega("dezkm", {"chapa": p}, "10 KM Tribuna FM", [652., 4300.], 188., slug="dez-km-tribuna", spawn={"pos_local": [2.6, 2.2], "foto_frente_local": [1.5, 6]})


def herma_clara(nome, slug, titulo, centro, giro, linhas, cabelo, **k):
    b, p = Malha(), Malha(); G, C = "#b3b0aa", "#c3c0ba"; cubo(p, -.62, .62, -.55, .55, -.05, .10, G, C); frusto(p, (.52, .45, .10), (.36, .31, 2.05), G); cubo(p, -.40, .40, -.35, .35, 2.05, 2.15, C)
    tex_placa("nm-" + nome, linhas, 176, 224, fundo=(118, 88, 60), cor=(214, 186, 142), tam=18); y = .30 + .14 * .25 + .02; painel((-.24, .395), (.24, .395), 1.22, 1.82, "nm_" + nome, off=.012); cubo(p, -.25, .25, .30, .395, 1.2, 1.84, "#6b4f38")
    busto(b, 0, 0, 2.15, 0, 1.08, "#4d4a44", cabelo=cabelo, mulher=True, traje="blusa", **k); ret(-.62, .62, -.55, .55); entrega(nome, {"bronze": b, "pedra": p}, titulo, centro, giro, slug=slug, spawn={"pos_local": [1.4, 2.0]})


def lydia_federici(): herma_clara("lydia", "lydia-federici", "Lydia Federici", [1318., 4530.5], 202., ["À JORNALISTA", "LYDIA FEDERICI", "HOMENAGEM", "DE SANTOS", "1995"], "#3f3c37")
def maria_jose(): herma_clara("mjose", "maria-jose-aranha-de-rezende", "Maria José Aranha de Rezende", [1331.5, 4539.5], 202., ["À POETISA DAS ROSAS", "MARIA JOSÉ ARANHA", "DE REZENDE", "QUE PERFUMARÁ SANTOS", "COM SEUS VERSOS", "13-11-1999"], "#413d38")


def rotary_praia():
    """Marco do Rotary Santos-Praia: U sobre arco, três emblemas e pilaretes em degrau dos dois lados."""
    p = Malha(); C, D = "#d6cd9e", "#e2daaf"; cubo(p, -2.6, 2.6, -.7, .7, -.05, .10, "#a49c84", "#b3ab92")
    A = [(-.44, .1), (-.44, 1.95)] + [(.44 * math.cos(math.pi - i * math.pi / 12), 1.95 + .44 * math.sin(i * math.pi / 12)) for i in range(1, 12)] + [(.44, 1.95), (.44, .1)]; U = [(-.44, 4.75), (-.44, 2.98)] + [(.44 * math.cos(math.pi + i * math.pi / 12), 2.98 + .44 * math.sin(math.pi + i * math.pi / 12)) for i in range(1, 12)] + [(.44, 2.98), (.44, 5.0)]
    for P in (A, U): fita(p, P, .62, .22, C, borda=D)
    engrenagem(p, 0, -.03, 4.35, .29, "#c8ccd0"); engrenagem(p, 0, -.03, 3.68, .27, "#b5452e", "#c96a3e"); chapa(p, roda(.26, 20), -.03, .03, "#7f93ad", z=3.02); chapa(p, roda(.15, 16), -.04, .04, "#b4c0ce", z=3.02)
    cubo(p, -.20, .20, -.12, .12, .1, 1.72, D); tex_placa("nm-rpraia", ["ROTARY CLUB", "DE SANTOS - PRAIA", "MARCO ROTÁRIO", "9-2-1995"], 200, 200, fundo=(56, 50, 46), cor=(206, 196, 160), tam=22); [painel((-.17, .12), (.17, .12), z, z + .42, "nm_rpraia", off=.012) for z in (.2, .72, 1.24)]
    for s in (-1, 1):
        for i, h in enumerate((1.5, 1.35, .98, .72, .45)): x = s * (.82 + i * .37); cubo(p, x - .10, x + .10, -.22, .22, .1, h, C, D)
        for i in range(2): x = s * (3.3 + i * .55); cubo(p, x - .11, x + .11, .5 + i * .4, .75 + i * .4, 0, .65, C); face(p, [(x - .15, .85 + i * .4, .62), (x + .15, .85 + i * .4, .62), (x + .15, .45 + i * .4, .85), (x - .15, .45 + i * .4, .85)], "#4c4a46", (0, .6, .8)); face(p, [(x - .15, .85 + i * .4, .61), (x + .15, .85 + i * .4, .61), (x + .15, .45 + i * .4, .84), (x - .15, .45 + i * .4, .84)], "#8a8676", (0, -.6, -.8))
    g = random.Random(58)
    for i in range(5):
        for j in range(4): x, y = -1.5 + i * .75 + g.uniform(-.06, .06), 1.15 + j * .62; cubo(p, x - .31, x + .31, y - .25, y + .25, -.05, .04, "#9a968a", "#aaa598")
    ret(-2.6, 2.6, -.5, .5); entrega("rpraia", {"pedra": p}, "Marco do Rotary Club Santos-Praia", [1355., 4547.], 202., slug="rotary-santos-praia", spawn={"pos_local": [2.2, 3.4], "foto_frente_local": [-2.5, 7]})


def tex_ripas():
    im = Image.new("RGB", (256, 256)); d = ImageDraw.Draw(im); g = random.Random(6)
    for i in range(20):
        y = round(i * 12.8); x = -g.randrange(60)
        while x < 256: w = g.randrange(40, 110); c = g.choice(((196, 150, 88), (208, 164, 100), (184, 136, 76), (218, 178, 118))); d.rectangle((x, y, x + w, y + 12), fill=c); d.line((x, y + 12, x + w, y + 12), fill=(120, 84, 46), width=2); x += w + 1
    grava(im, "nm-r-ripas")


def jato(m, x, y, z, h, r=.09, cor="#e6f1f4"):
    m.loft([(z, r * .5, r * .5), (z + h * .55, r, r), (z + h * .85, r * .8, r * .8), (z + h, .01, .01)], cor, x, y)


def vieira_de_mello():
    """Espaço das Cidades-irmãs: painel de pedra com o rosto do embaixador, espelho d'água com jatos e as pedras das cidades."""
    tex_ripas(); g = random.Random(60); b, p, v = Malha(), Malha(), Malha(); CO, CC = "#a8a59b", "#b8b5ab"
    cubo(p, -8.2, 8.2, -2.4, 3.4, -.1, .06, "#b9b1a2", "#c6beaf"); cubo(p, -7.4, 7.4, -1.3, 1.1, .02, .20, "#5d8c98", "#7fb3bd")
    for y in (-1.45, 1.25): cubo(p, -7.6, 7.6, y - .16, y + .16, 0, .52, CO, CC)
    for x in (-7.55, 7.55): cubo(p, x - .16, x + .16, -1.6, 1.4, 0, .52, CO, CC)
    q = Malha(); [cubo(q, x - 1.27, x + 1.27, -2.15, -1.9, .3, 3.0, "#ffffff") for x in (-2.6, 0, 2.6)]; q.salvar("smello_painel"); malha("smello_painel", tex="nm_r_ripas", escala_uv=1.4); cubo(p, -4.0, 4.0, -2.2, -1.85, 0, .32, CO, CC)
    for i in range(30): x = -7 + i * .483; jato(v, x + g.uniform(-.06, .06), .1 + g.uniform(-.1, .1), .2, g.uniform(.65, 1.15))
    o = Malha(); esculpir(o, cabeca((0, 0, 0), (0, 0, 0), False, "#3c4650") + [osso((0, -.03, -.08), (0, -.05, -.22), .07, .06, "#4c5a66", k=.03)], .022, "#4c5a66", chao=None, esc=3.0, oclusao=.6); junta(b, o, -.3, -1.75, 2.05, 0)
    for i in range(14): x = -6.5 + i; o = Malha(); h = g.uniform(.28, .5); prisma_poli(o, [(r * math.cos(a), r * math.sin(a)) for a, r in ((k * math.tau / 7 + g.uniform(-.2, .2), g.uniform(.17, .28)) for k in range(7))], 0, h, g.choice(("#8d857a", "#a69c8c", "#77736e", "#b3a48e"))); junta(p, o, x, 2.75, .28, 0)
    cubo(p, -7.2, 7.2, 2.4, 3.1, .0, .30, CO, CC); ret(-7.7, 7.7, -2.2, 1.45); ret(-7.2, 7.2, 2.4, 3.1)
    entrega("smello", {"bronze": b, "pedra": p, "agua": v}, "Espaço das Cidades-irmãs Sérgio Vieira de Mello", [-298., 4169.], 184., 340, 14, slug="sergio-vieira-de-mello", spawn={"pos_local": [0, 5.2], "foto_frente_local": [-3, 9], "foto_iso_local": [9, 10], "foto_iso_altura": 6})


def maconaria():
    """Esquadro e compasso de aço escuro numa jardineira triangular de granito."""
    g = random.Random(62); p, v = Malha(), Malha(); A, B = "#54565a", "#64666a"
    J = [(-3.4, -1.7), (3.4, -1.7), (0, 2.7)]; prisma_poli(p, J, -.1, .55, "#b4b0a8", "#c2beb6"); c = lambda k: [(x * k, (y + .23) * k - .23) for x, y in J]; prisma_poli(p, c(.88), .55, .58, "#5e4632", "#6a5038"); sebe(v, [tuple(q) for q in c(.80)] + [c(.80)[0]], .34, .56, .30, g, dens=40)
    for s in (-1, 1): chapa(p, [(s * x, z) for x, z in ((.10, 2.36), (.34, 2.62), (1.22, .60), (.90, .60))][::-s], -.5 + s * .05, -.36 + s * .05, A, B)
    for i in range(20):
        a0, a1 = i * math.tau / 20, (i + 1) * math.tau / 20; chapa(p, [(r * math.cos(a), 2.78 + r * math.sin(a)) for r, a in ((.19, a0), (.31, a0), (.31, a1), (.19, a1))], -.50, -.36, A, B)
    for s in (-1, 1): chapa(p, [(0, .60), (s * 1.08, 1.68), (s * .90, 1.86), (0, .96)][::-s], -.36, -.26, A, B)
    chapa(p, roda(.24, 20), -.44, -.30, "#3b3d41", z=1.62); [chapa(p, [(r * math.cos(a), r * math.sin(a)) for r, a in ((.10, a0), (.17, a0), (.17, a0 + .32), (.10, a0 + .32))], -.30, -.27, "#8d9095", z=1.62) for a0 in (.7 + i * .32 for i in range(16))]; chapa(p, [(.02, -.03), (.17, -.03), (.17, .03), (.02, .03)], -.30, -.27, "#8d9095", z=1.62)
    cubo(p, -4.6, 4.6, -3.4, -2.0, -.1, .06, "#a7a297", "#b5b0a5")
    for x in (-3.6, 0, 3.6): tronco(p, (x, -3.0, 0), (x, -3.0, 7.0), .055, .035, "#c4c6c6", 8); circ(x, -3.0, .12)
    ret(-3.4, 3.4, -1.7, -.6); ret(-2.4, 2.4, -.6, .6); ret(-1.2, 1.2, .6, 2.4)
    entrega("macom", {"aco": p, "plantas": v}, "Maçonaria (Praça do Maçom)", [1770.5, 4738.], 208., slug="monumento-a-maconaria", spawn={"pos_local": [3.2, 4.2], "foto_frente_local": [1, 7.5], "foto_frente_altura": 1.9, "foto_iso_local": [7, 6]})


def demolay():
    """Praça DeMolay: tablado com estrela, base octogonal preta e o octógono vazado com o emblema."""
    p = Malha(); BE, PT = "#c9b193", "#24262a"; [cubo(p, -a, a, -a, a, z, z + .16, "#b39a7c", BE) for a, z in ((2.7, 0), (2.2, .16))]
    prisma_poli(p, [((1.85 if i % 2 == 0 else .75) * math.sin(i * math.pi / 5), (1.85 if i % 2 == 0 else .75) * math.cos(i * math.pi / 5)) for i in range(10)], .32, .34, "#33363b", "#33363b")
    O = lambda r: [(r * math.cos(math.pi / 8 + i * math.pi / 4), r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]; prisma_poli(p, O(.70), .32, 1.72, PT, "#34373c"); prisma_poli(p, O(.76), 1.72, 1.80, "#2e3136", "#3d4147")
    E, I = O(.92), O(.66); [chapa(p, [I[i], E[i], E[(i + 1) % 8], I[(i + 1) % 8]], -.12, .12, PT, "#34373c", z=2.70) for i in range(8)]
    im = Image.new("RGB", (256, 256), (36, 38, 42)); d = ImageDraw.Draw(im); d.polygon([(70, 70), (186, 70), (200, 150), (128, 232), (56, 150)], fill=(44, 72, 140), outline=(206, 170, 74), width=6)
    for i in range(8): a = i * math.tau / 8; d.polygon([(128, 146), (128 + 62 * math.cos(a - .2), 146 + 62 * math.sin(a - .2)), (128 + 62 * math.cos(a + .2), 146 + 62 * math.sin(a + .2))], fill=(238, 236, 228) if i % 2 else (190, 44, 44))
    d.ellipse((102, 120, 154, 172), fill=(40, 66, 134), outline=(206, 170, 74), width=5); d.text((128, 146), "☾", fill=(230, 200, 90), anchor="mm"); d.ellipse((96, 22, 160, 88), fill=(196, 158, 66), outline=(120, 92, 34), width=4); d.rectangle((100, 52, 150, 60), fill=(50, 42, 30)); grava(im, "nm-demolay")
    chapa(p, roda(.57, 28), -.05, .04, "#24262a", "#c9a64a", z=2.70); painel((-.38, .045), (.38, .045), 2.32, 3.10, "nm_demolay", off=.012); painel((.40, -.055), (-.40, -.055), 2.32, 3.10, "nm_demolay", off=.012)
    tex_placa("nm-demolay-b", ["PRAÇA DEMOLAY", "CAPÍTULO SANTOS", "DA ORDEM DEMOLAY", "17-12-1999"], 200, 140, fundo=(150, 136, 92), cor=(40, 36, 26), tam=20); painel((-.22, .647), (.22, .647), 1.2, 1.55, "nm_demolay_b", off=.015)
    circ(0, 0, .85); entrega("demolay", {"pedra": p}, "Ordem DeMolay", [1802., 4759.5], 208., slug="praca-demolay", spawn={"pos_local": [2.0, 3.4]})


def santo_antonio():
    """Santo Antônio pregando aos peixes, no meio do lago redondo com repuxos, diante da basílica."""
    g = random.Random(64); b, p, v = Malha(), Malha(), Malha(); R = 7.6
    prisma_poli(p, roda(R + 1.5, 48), -.1, .05, "#6b7f3c", "#6f9440"); prisma_poli(p, roda(R + .32, 48), -.05, .50, "#c9c3b4", "#d8d2c3"); prisma_poli(p, roda(R, 48), .50, .515, "#7fb9ae", "#8ec9bd")
    cubo(p, -.62, .62, -.55, .55, .4, 1.35, "#6e4438", "#7f5244"); B, C = "#3d413c", "#2d302c"
    s = tronco_corpo(1.05, B) + [osso((0, 0, 1.36), (0, 0, .95), .20, .20, B, k=.05), osso((0, 0, 1.0), (0, .02, .08), .20, .27, B, k=.06), osso((0, -.03, 1.50), (0, -.06, 1.44), .16, .19, C, k=.04), osso((.05, .20, 1.0), (.06, .26, .35), .018, .02, C, k=.01), osso((-.17, .02, 1.02), (.17, .02, 1.02), .045, .045, C, k=.02), bola((-.1, .26, .05), (.05, .1, .04), C, k=.02), bola((.1, .26, .05), (.05, .1, .04), C, k=.02)] + braco((-.19, 0, 1.43), (-.36, .14, 1.20), (-.42, .44, 1.32), 1.05, B) + braco((.19, 0, 1.43), (.32, .10, 1.18), (.10, .30, 1.16), 1.05, B) + [osso((-.19, 0, 1.43), (-.38, .20, 1.18), .08, .10, B, k=.04), osso((.19, 0, 1.43), (.30, .16, 1.16), .08, .10, B, k=.04), caixa((.12, .32, 1.20), (.09, .04, .12), .02, C, k=.01)] + cabeca((0, .05, 1.665), (12, 0, 0), False, C)
    figura(b, s, 0, 0, 1.33, 0, 1.55, B, 0, .036, pregas(15, .015, .02, 1.0))
    for i in range(16): a = i * math.tau / 16; x, y = 5.2 * math.cos(a), 5.2 * math.sin(a); jato(v, x, y, .5, g.uniform(.9, 1.3), .07)
    for a in (.7, 2.4, 4.0, 5.5):
        for i in range(9): t0, t1 = i / 9, (i + 1) / 9; f = lambda t: ((1.2 + 2.4 * t) * math.cos(a), (1.2 + 2.4 * t) * math.sin(a), .55 + 6.4 * t * (1 - t)); tronco(v, f(t0), f(t1), .035, .04, "#e4f0f2", 5)
    o = Malha(); extrude_x(o, [(-.28, 0), (.42, 0), (.42, .18), (-.05, .85), (-.28, .85)], -.62, .62, "#37352f"); junta(p, o, 0, R + .95, 0, 0); tex_placa("nm-antonio", ["SANTO ANTÓNIO", "PREGANDO AOS PEIXES", "HOMENAGEM DA CIDADE", "14-10-1956"], 224, 150, fundo=(44, 42, 38), cor=(168, 156, 124), tam=20); painel((-.5, R + 1.24), (.5, R + 1.24), .22, .78, "nm_antonio", off=.155)
    [folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.25, .45), 8, RELVA) for r, a in ((g.uniform(R + .5, R + 1.35), g.uniform(0, math.tau)) for _ in range(70))]
    circ(0, 0, R + .32); plantar([(2022.5 + 9.3 * math.cos(i * math.tau / 12), 4859.5 + 9.3 * math.sin(i * math.tau / 12)) for i in range(12)], [])
    entrega("santonio", {"bronze": b, "pedra": p, "agua": v}, "Santo Antônio do Embaré, pregando aos peixes", [2022.5, 4859.5], 211., 360, 16, slug="santo-antonio-do-embare", spawn={"pos_local": [2.2, 9.6], "park_local": [0, 22], "foto_frente_local": [-2, 11.5], "foto_iso_local": [10, 10], "foto_iso_altura": 6})


def quinhentos_anos():
    """Caravela estilizada dos 500 anos: casco de concreto, duas velas curvas e a esteira vermelha no gramado."""
    p = Malha(); C, D = "#a9a698", "#b9b6a8"; chapa(p, [(-1.35, 1.35), (-1.30, .62), (-1.05, .22), (-.62, .02), (.95, .02), (1.12, .25), (1.18, 1.15), (.4, 1.22)], -.30, .30, C, D)
    fita(p, curva((-.10, .55), (.62, 2.0), (.80, 3.6), (.42, 5.1), (-.35, 6.25)), .80, .16, C, borda=D); fita(p, curva((.55, .55), (1.45, 1.7), (1.78, 2.8), (1.50, 3.7), (.86, 4.35)), .62, .14, C, y=.12, borda=D)
    pts = [(-1.2 - t * .55, .35 * math.sin(t * 1.1) + (.10 if i % 2 else -.10)) for i, t in enumerate(range(9))]
    for i, (a, c) in enumerate(zip(pts, pts[1:])): w = .30 + .04 * i; prisma_poli(p, [(c[0], c[1] - w), (a[0], a[1] - w), (a[0], a[1] + w), (c[0], c[1] + w)], -.05, .035, "#b06a68", "#c07a76")
    ret(-1.35, 1.2, -.35, .35); entrega("quinhentos", {"concreto": p}, "500 Anos do Descobrimento", [3269., 6198.5], 270., 320, slug="quinhentos-anos-do-descobrimento", spawn={"foto_frente_local": [-2, 8], "foto_frente_altura": 2, "pos_local": [2.5, 3]})


def la_scala():
    """Luiz La Scala: busto num pilar de tijolo no centro da pérgula curva, em piso de cimento."""
    g = random.Random(74); b, p, v = Malha(), Malha(), Malha(); q = Malha(); CI = "#b9b4a6"; im = Image.new("RGB", (128, 128), (206, 190, 170)); d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(-1, 3): x = j * 64 + (32 if i % 2 else 0); c = g.choice(((196, 104, 70), (184, 94, 62), (206, 116, 80))); d.rectangle((x + 2, i * 16 + 2, x + 61, i * 16 + 13), fill=c)
    grava(im, "nm-r-tijolo"); prisma_poli(p, roda(4.6, 36), -.1, .05, "#b3ada0", "#c0baac"); prisma_poli(p, [(-1.6, 3.8), (1.6, 3.8), (2.1, 7.2), (-2.1, 7.2)], -.1, .045, "#b3ada0", "#c0baac")
    A = [math.radians(180 + 15 + i * 25) for i in range(7)]; P = [(3.7 * math.cos(a), 3.2 * math.sin(a)) for a in A]
    for i, (x, y) in enumerate(P):
        if i == 3: continue
        o = Malha(); cubo(o, -.24, .24, -.24, .24, .5, 2.45, "#ffffff"); junta(q, o, x, y, 0, 0); cubo(p, x - .30, x + .30, y - .30, y + .30, 0, .5, CI); ret(x - .3, x + .3, y - .3, y + .3)
    for a, c in zip(P, P[1:]):
        dx, dy = c[0] - a[0], c[1] - a[1]; L = math.hypot(dx, dy); o = Malha(); cubo(o, -.15, L + .15, -.12, .12, 2.45, 2.72, CI, "#cbc6b8"); junta(p, o, a[0], a[1], 0, math.degrees(math.atan2(dy, dx)))
        for t in (.25, .5, .75): o = Malha(); cubo(o, -.9, .5, -.05, .05, 2.72, 2.86, "#c4bfb0"); junta(p, o, a[0] + dx * t, a[1] + dy * t, 0, math.degrees(math.atan2(dy, dx)) + 90)
        m = ((a[0] + c[0]) / 2 * .86, (a[1] + c[1]) / 2 * .86); r = math.degrees(math.atan2(dy, dx)); abs(m[0]) > 1.4 and banco_praca(p, *m, r, "#8a5a36")
    cubo(q, -.42, .42, -1.95, -1.25, 0, 1.35, "#ffffff"); cubo(p, -.48, .48, -2.0, -1.2, 1.35, 1.46, CI); q.salvar("lascala_tijolo"); malha("lascala_tijolo", tex="nm_r_tijolo", escala_uv=.8)
    tex_placa("nm-lascala", ["HOMENAGEM DA CIDADE DE SANTOS", "AO LÍDER OPERÁRIO, PROVEDOR", "DA SANTA CASA E VEREADOR", "LUIZ LA SCALA", "17-12-2006"], 224, 160, fundo=(48, 42, 36), cor=(214, 184, 128), tam=17); painel((-.33, -1.25), (.33, -1.25), .72, 1.2, "nm_lascala", off=.014)
    busto(b, 0, -1.6, 1.46, 0, 1.08, "#5f5e5c", cabelo="#4c4b49", oculos=True); ret(-.48, .48, -2.0, -1.2)
    for s in (-1, 1): [folhagem_baixa(v, s * (4.6 + g.uniform(-.3, .4)), 2.6 + g.uniform(-.8, .8), g, g.uniform(.8, 1.4), 14, RELVA) for _ in range(9)]
    entrega("lascala", {"busto": b, "pedra": p, "plantas": v}, "Luiz La Scala", [3249.5, 6189.], 270., slug="luiz-la-scala", spawn={"pos_local": [1.2, 2.5], "foto_frente_local": [-1.5, 7.5], "foto_iso_local": [6, 8]})


def rotary_ponta():
    """Marco do Rotary Ponta da Praia: veleiro sobre a onda azul, em bloco de granito escuro."""
    p = Malha(); frusto(p, (.95, .75, 0), (.72, .58, 1.30), "#3a3b3d"); cubo(p, -.74, .74, -.60, .60, 1.30, 1.36, "#55575a"); fita(p, curva((.30, 1.36), (-.18, 1.52), (-.42, 1.95), (-.30, 2.42), (.10, 2.62), (.72, 2.64)), .85, .05, "#3f8fd0", borda="#2d6fa8")
    o = Malha(); o.loft([(2.66, .48, .08), (2.90, .72, .20), (2.93, .72, .20)], "#b59a45"); junta(p, o, .22, 0, 0, 0); chapa(p, [(.12, 3.0), (.82, 3.0), (.30, 4.9)][::1], -.02, .02, "#eceae2"); chapa(p, [(-.42, 3.0), (.04, 3.0), (.22, 4.3)], -.02, .02, "#e2e0d8"); tronco(p, (.17, 0, 2.9), (.27, 0, 5.05), .025, .015, "#8d8f90", 6)
    tex_placa("nm-rponta", ["MARCO ROTÁRIO", "ROTARY CLUB DE SANTOS", "PONTA DA PRAIA", "20-6-2003"], 176, 176, fundo=(188, 192, 194), cor=(48, 78, 124), tam=20); painel((-.30, .67), (.30, .67), .38, .98, "nm_rponta", off=.02); engrenagem(p, .86, 0, .66, .40, giro=-90)
    ret(-.95, .95, -.75, .75); entrega("rponta", {"pedra": p}, "Marco do Rotary Club Santos-Ponta da Praia", [3288., 6343.5], 270., slug="rotary-ponta-da-praia")


def allan_kardec():
    """Herma de Allan Kardec: lâmina de concreto que nasce em curva do chão, com o medalhão e os livros da codificação."""
    g = random.Random(7); b, p, v = Malha(), Malha(), Malha(); prisma_poli(p, roda(3.4, 32), -.1, .06, "#4c6d2f", "#587f36"); prisma_poli(p, roda(1.5, 24), .0, .09, "#a9a598", "#b8b4a7")
    extrude_x(p, [(-.28, .08), (.95, .08), (.52, .34), (.30, .75), (.22, 1.35), (.20, 4.2), (-.20, 4.2), (-.22, 1.2)], -.62, .62, "#bcb8ab")
    for i in range(9):
        for s in (-1, 1): y = 1.2 + i * .46; cubo(p, s * .30 - .27, s * .30 + .27, y - .19, y + .19, .02, .10, "#aeaa9d", "#bdb9ac")
    o = Malha(); esculpir(o, cabeca((0, 0, 0), (0, 0, -28), True, "#4a4338") + [osso((-.14, -.03, -.20), (.14, -.03, -.20), .07, .07, "#5a5246", k=.05)], .02, "#5a5246", esc=1.35); o.v = [(x, y * .55, z) for x, y, z in o.v]; junta(b, o, 0, .24, 3.35, 0); chapa(b, roda(.34, 24), .20, .225, "#6a6152", z=3.32)
    tex_placa("nm-kardec", ["ALLAN KARDEC", "1804 - 1869"], 224, 80, fundo=(188, 184, 171), cor=(66, 62, 54), tam=24, borda=(188, 184, 171)); tex_placa("nm-kardec-b", ["PRINCIPAIS OBRAS DO CODIFICADOR", "O LIVRO DOS ESPÍRITOS - 1857", "O LIVRO DOS MÉDIUNS - 1861", "O EVANGELHO SEGUNDO O ESPIRITISMO - 1864", "O CÉU E O INFERNO - 1865", "A GÊNESE - 1868"], 224, 320, fundo=(188, 184, 171), cor=(66, 62, 54), tam=15, borda=(188, 184, 171))
    painel((-.48, .21), (.48, .21), 2.45, 2.8, "nm_kardec", off=.012); painel((.52, -.21), (-.52, -.21), 1.9, 3.5, "nm_kardec_b", off=.012)
    [folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.18, .34), 8, RELVA) for r, a in ((g.uniform(1.6, 3.2), g.uniform(0, math.tau)) for _ in range(110)) if not (math.sin(a) > 0 and abs(r * math.cos(a)) < .7)]; ret(-.65, .65, -.3, .95)
    entrega("kardec", {"bronze": b, "pedra": p, "plantas": v}, "Allan Kardec", [3480.6, 6000.], 150., slug="allan-kardec", spawn={"pos_local": [1.4, 3.2], "foto_frente_local": [-1.5, 7.5], "foto_frente_altura": 2})


def lusofonia():
    """Portal da Lusofonia: duas colunas de caixas de alumínio torcidas, com as bandeiras, e a base da corda de oito cores."""
    p = Malha(); AL, AC = "#a9afb2", "#c0c5c7"; prisma_poli(p, roda(3.0, 28), -.1, .05, "#5d8a3b", "#6a9844")
    B = (("#1f8a43", "#f2c62f", "#27408f"), ("#c42f35", "#1c1c1c", "#f0c02f"), ("#2a3f94", "#f4f3ee", "#c42f35"), ("#1f7a40", "#c42f35", "#c42f35")); D = (("#1f7a40", "#c42f35", "#c42f35"), ("#1f8a55", "#1c1c1c", "#f0c02f"), ("#c42f35", "#f0c02f", "#1f8a43"), ("#c42f35", "#1c1c1c", "#f0c02f"))
    for s, F in ((-1, B), (1, D)):
        o = Malha(); cubo(o, -.62, .62, -.35, .35, 0, 1.05, AL, AC); chapa(o, [(-.13, -.09), (.13, -.09), (.13, .09), (-.13, .09)], .35, .365, F[3][0], x=-.42 * s, z=.3); junta(p, o, s * 1.65, 0, 0, s * 8)
        for i in range(4):
            o = Malha(); h = .72; x0, x1 = (-.42, .42) if i < 3 else ((-.42, .82) if s < 0 else (-.82, .42)); t = .10 * (1 if i % 2 else -1); chapa(o, [(x0, 0), (x1, t), (x1, h + t), (x0, h)], -.24, .24, AL, AC); f = Malha(); [chapa(f, [(-.13 + k * .0867, -.09), (-.13 + (k + 1) * .0867, -.09), (-.13 + (k + 1) * .0867, .09), (-.13 + k * .0867, .09)], .24, .252, c) for k, c in enumerate(F[3 - i])]; junta(o, f, x0 + .2 if s < 0 else x1 - .2, 0, .22, 0); junta(p, o, s * 1.65 + s * (-.08 if i % 2 else .06), 0, 1.10 + i * .80, s * (18 - i * 14))
    p.loft([(0, .52, .52), (.62, .52, .52)], AL) if False else tronco(p, (0, .1, 0), (0, .1, .66), .56, .56, AL, 24); prisma_poli(p, [(x, y + .1) for x, y in roda(.56, 24)], .66, .68, AC, AC)
    for i in range(24): a, c = i * math.tau / 24, (i + 1) * math.tau / 24; z = lambda t: .78 + .10 * math.sin(2 * t); tronco(p, (.45 * math.cos(a), .1 + .45 * math.sin(a), z(a)), (.45 * math.cos(c), .1 + .45 * math.sin(c), z(c)), .075, .075, ("#1f8a43", "#f0c02f", "#c42f35", "#27408f", "#f4f3ee", "#1c1c1c", "#d9772c", "#3f9ac0")[i // 3 % 8], 6)
    ret(-2.35, -.95, -.45, .45); ret(.95, 2.35, -.45, .45); circ(0, .1, .6)
    entrega("lusofonia", {"aluminio": p}, "Portal da Lusofonia", [2074., 4587.5], 35., slug="portal-da-lusofonia", spawn={"pos_local": [0, 3.4], "foto_frente_local": [-1.5, 7.5]})


def cica(v, x, y, h, g, r=1.0, tom=("#3f6a2c", "#4f7f38", "#345a25")):
    """Cica: tronco curto e coroa de folhas arqueadas."""
    tronco(v, (x, y, 0), (x, y, h), .14, .12, "#5a4a38", 7)
    for i in range(22):
        a, e = i * 2.4, r * g.uniform(.8, 1.1); c, s = math.cos(a), math.sin(a); u = g.uniform(.15, .75); P = [(0, h), (e * .45, h + u * .8), (e * .85, h + u * .55), (e, h + u * .1)]
        for (r0, z0), (r1, z1), w0, w1 in zip(P, P[1:], (.03, .09, .06), (.09, .06, .0)): v.tri([(x + c * r0 - s * w0, y + s * r0 + c * w0, z0), (x + c * r1 - s * w1, y + s * r1 + c * w1, z1), (x + c * r1 + s * w1, y + s * r1 - c * w1, z1 - .01), (x + c * r0 + s * w0, y + s * r0 - c * w0, z0 - .01)], tom[i % 3], g.uniform(.85, 1.15))


def rosinha_viegas():
    """Praça Rosinha Viegas: rotatória de mosaico com o livro de concreto entre cicas."""
    g = random.Random(99); p, v = Malha(), Malha(); prisma_poli(p, roda(5.0, 40), -.1, .16, "#4a4846", "#c9c3b6"); prisma_poli(p, roda(3.5, 36), .16, .20, "#6b8f3c", "#6f9a42")
    for r in (4.0, 4.55):
        for i in range(48): a, c = i * math.tau / 48, (i + .55) * math.tau / 48; face(p, [(r * math.cos(a), r * math.sin(a), .165), (r * math.cos(c), r * math.sin(c), .165), ((r - .16) * math.cos(c), (r - .16) * math.sin(c), .165), ((r - .16) * math.cos(a), (r - .16) * math.sin(a), .165)], "#6a655e", (0, 0, 1))
    cubo(p, -1.15, 1.15, -.32, .32, .18, .30, "#a88f6c", "#b79d79"); cubo(p, -.98, .78, -.20, .20, .30, 2.65, "#8f8b82", "#9d998f"); cubo(p, .78, .98, -.20, .20, .30, 2.65, "#7d2a34", "#8d3540")
    tex_placa("nm-rosinha", ["AS ROSAS", "NÃO FALAM", "SIMPLESMENTE", "AS ROSAS EXALAM", "O PERFUME", "QUE ROUBAM DE TI", "ROSINHA VIEGAS"], 192, 256, fundo=(204, 216, 206), cor=(92, 104, 96), tam=18, borda=(150, 158, 156)); tex_placa("nm-rosinha-b", ["ROSINHA VIEGAS", "EDUCADORA", "E POETISA"], 192, 256, fundo=(158, 116, 74), cor=(238, 226, 200), tam=22, borda=(170, 176, 184))
    painel((-.72, .20), (.52, .20), .75, 2.35, "nm_rosinha", off=.014); painel((.52, -.20), (-.72, -.20), .75, 2.35, "nm_rosinha_b", off=.014)
    for x, y, r in ((-2.4, .5, 1.15), (2.3, .7, 1.2), (-1.9, -1.5, .9), (1.9, -1.5, 1.0)): cica(v, x, y, .35 + g.uniform(0, .4), g, r); circ(x, y, .25)
    [folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.28, .42), 8, RELVA) for r, a in ((g.uniform(.8, 3.2), g.uniform(0, math.tau)) for _ in range(70)) if abs(r * math.sin(a)) > .5]; ret(-1.15, 1.15, -.32, .32)
    entrega("rosinha", {"pedra": p, "plantas": v}, "Rosinha Viegas", [3064., 5241.], 225., slug="rosinha-viegas", spawn={"pos_local": [.6, 4.2], "foto_frente_local": [-1, 7]})


def ancora(m, cor="#33302d"):
    o = Malha(); tronco(o, (0, 0, .25), (0, 0, 2.3), .075, .06, cor, 8); tronco(o, (0, -.62, 2.05), (0, .62, 2.05), .045, .045, cor, 6)
    for i in range(10): a, c = math.pi * (1 + i / 10), math.pi * (1 + (i + 1) / 10); tronco(o, (.75 * math.cos(a), 0, .92 + .72 * math.sin(a)), (.75 * math.cos(c), 0, .92 + .72 * math.sin(c)), .07 + .02 * math.sin(math.pi * i / 10), .07, cor, 7)
    for s in (-1, 1): chapa(o, [(s * .62, 1.0), (s * .94, .82), (s * .80, 1.24)][::s], -.13, .13, cor)
    for i in range(12): a, c = i * math.tau / 12, (i + 1) * math.tau / 12; tronco(o, (.13 * math.cos(a), 0, 2.42 + .13 * math.sin(a)), (.13 * math.cos(c), 0, 2.42 + .13 * math.sin(c)), .03, .03, cor, 5)
    return o


def almirante_barroso():
    """Praça Amigos da Marinha: o almirante fardado em pedestal de granito marrom, com a âncora no gramado."""
    g = random.Random(88); b, p, v = Malha(), Malha(), Malha(); prisma_poli(p, roda(5.6, 40), -.1, .10, "#b5afa2", "#c7c1b3"); prisma_poli(p, roda(4.3, 36), .10, .20, "#5f8a3a", "#6c9a44")
    frusto(p, (.92, .80, .18), (.84, .72, 2.35), "#5b4137"); cubo(p, -.90, .90, -.78, .78, 2.35, 2.48, "#6c4f43"); tex_placa("nm-barroso", ["O BRASIL ESPERA QUE CADA", "UM CUMPRA O SEU DEVER", "ALMIRANTE", "FRANCISCO MANUEL BARROSO"], 256, 128, fundo=(54, 44, 38), cor=(202, 176, 126), tam=17); painel((-.55, .74), (.55, .74), 1.55, 2.1, "nm_barroso", off=.022)
    busto(b, 0, 0, 2.48, 0, 1.45, "#6d685e", cabelo="#57534a", barba=True, bigode=True, traje="farda")
    o = ancora(p); t = math.radians(52); o.v = [(x, y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)) for x, y, z in o.v]; junta(p, o, -2.0, 1.4, .30, 35); ret(-3.0, -1.2, .4, 2.4)
    for x, y in ((1.2, .9), (.4, 1.4), (1.4, -.2)): [folhagem_baixa(v, x + g.uniform(-.25, .25), y + g.uniform(-.25, .25), g, g.uniform(.7, 1.5), 12, ("#3f6a2a", "#567f36", "#7a5a30")) for _ in range(5)]
    tronco(p, (0, -2.4, .1), (0, -2.4, 7.5), .06, .035, "#c9cbca", 8); circ(0, -2.4, .15); ret(-.92, .92, -.8, .8)
    entrega("barroso", {"bronze": b, "pedra": p, "plantas": v}, "Almirante Barroso (Praça Amigos da Marinha)", [4049.6, 6446.1], 0., 320, 10, slug="almirante-barroso", spawn={"pos_local": [2.6, 3.4], "foto_frente_local": [-2.5, 7]})


def rotary_porto():
    """Marco do Rotary Santos-Porto: proa branca e azul com a roda dentada."""
    p = Malha(); AZ, AC, BR, OC = "#2c4a86", "#3c5da0", "#ecebe4", "#b9904a"; cubo(p, -2.1, 2.1, -.55, .55, -.05, .10, "#85827a", "#95928a")
    N = [(-1.0 + 2.55 * t, 1.0 + 1.45 * math.sin(t * math.pi / 2) ** .8) for t in (i / 12 for i in range(13))]
    chapa(p, [(-1.60, .1), (1.25, .1), (1.65, 2.55), *reversed([(x, z + .10) for x, z in N[:-1]]), (-1.0, 1.0), (-1.60, 1.0)], -.20, .20, AZ, AC); [chapa(p, [(-1.42, .28), (1.12, .28), (1.46, 2.32), *reversed(N[1:-1]), (-1.42, .85)], y, y + .02, BR) for y in (.20, -.22)]
    cubo(p, -1.85, -.55, -.20, .20, .1, 2.75, AZ, AC)
    for y, r in ((.20, 0), (-.20, 180)): engrenagem(p, -1.2, y, 2.05, .56, "#d2a93f", "#8fb4d0", .05, r); chapa(p, roda(.05, 10), .20 if y > 0 else -.24, .24 if y > 0 else -.20, "#22262c", x=1.42, z=2.22)
    cubo(p, -1.80, -1.05, .20, .23, .95, 1.25, OC, OC); cubo(p, 1.25, 2.05, -.18, .18, .1, .42, OC, "#c79f58"); tronco(p, (1.75, 0, .42), (1.75, 0, .75), .06, .09, "#26282b", 10); tronco(p, (1.75, 0, .70), (1.75, 0, .86), .16, .16, "#26282b", 12)
    ret(-1.9, 2.05, -.25, .25); entrega("rporto", {"concreto": p}, "Marco do Rotary Club Santos-Porto", [4624., 6171.], 25., slug="rotary-santos-porto")


def mario_covas():
    """Governador Mário Covas: busto no alto de dois pilares curvos, no canteiro da avenida."""
    b, p = Malha(), Malha(); C, D = "#76746c", "#86847b"; prisma_poli(p, [(-1.8, -3.2), (1.5, -2.6), (2.2, .8), (.6, 2.4), (-1.6, 1.8)], -.1, .12, "#85837b", "#928f87")
    for s in (-1, 1): o = Malha(); fita(o, curva((-.62, .1), (-.22, .75), (-.04, 1.6), (0, 2.7), (0, 3.6), n=6), .24, .26, C, borda=D); junta(p, o, s * .42, 0, 0, 90)
    cubo(p, -.54, .54, -.22, .22, 3.45, 3.72, C, D); cubo(p, -.58, .58, -.26, .26, 3.72, 3.88, "#33302b", "#45413a"); tex_placa("nm-covas-b", ["GOVERNADOR MÁRIO COVAS"], 256, 34, fundo=(168, 140, 74), cor=(40, 34, 22), tam=20); painel((-.54, .26), (.54, .26), 3.74, 3.86, "nm_covas_b", off=.01)
    tex_placa("nm-covas", ["PREFEITURA MUNICIPAL", "DE SANTOS", "HOMENAGEM AO", "GOVERNADOR", "MÁRIO COVAS JÚNIOR"], 160, 200, fundo=(166, 134, 66), cor=(48, 38, 20), tam=18); cubo(p, -.30, .30, .02, .08, 2.1, 2.95, "#8c7238"); painel((-.29, .08), (.29, .08), 2.12, 2.93, "nm_covas", off=.01)
    busto(b, 0, 0, 3.88, 0, 1.25, "#3f3a36", cabelo="#322e2a", oculos=True, traje="nu"); ret(-.6, .6, -.3, .7); entrega("covas", {"bronze": b, "concreto": p}, "Governador Mário Covas", [4624., 6126.], 0., slug="governador-mario-covas", spawn={"pos_local": [1.4, -1.4], "foto_frente_altura": 2.4})


def escoteiros():
    """Escoteiro recortado em chapa verde, com o bastão, sobre base branca de tampo preto."""
    p = Malha(); V = "#2f8a4c"; prisma_poli(p, roda(1.7, 24), -.05, .03, "#6b8f3c", "#739a44"); cubo(p, -.65, .65, -.40, .40, 0, .34, "#dcdad2"); cubo(p, -.68, .68, -.43, .43, .34, .42, "#26282a", "#35383b")
    S = [(-.20, .42), (-.05, .42), (-.05, 1.0), (.02, 1.18), (.07, 1.0), (.08, .42), (.24, .42), (.20, 1.0), (.28, 1.24), (.26, 1.55), (.34, 1.50), (.30, 1.95), (.13, 2.05), (.08, 2.10), (.14, 2.22), (.13, 2.32), (.28, 2.34), (.26, 2.39), (.10, 2.42), (.06, 2.56), (-.07, 2.56), (-.11, 2.42), (-.27, 2.39), (-.29, 2.34), (-.13, 2.32), (-.14, 2.20), (-.07, 2.10), (-.13, 2.05), (-.30, 1.95), (-.36, 1.62), (-.52, 1.56), (-.52, 1.46), (-.28, 1.48), (-.26, 1.24), (-.18, 1.0)]
    chapa(p, S, -.03, .03, V, "#27743f"); tronco(p, (-.52, 0, .42), (-.52, 0, 2.15), .022, .022, "#27743f", 6); chapa(p, [(-.52, 1.85), (-.52, 2.12), (-.80, 1.98)], -.012, .012, V)
    extrude_x(p, [(1.05, 0), (1.65, 0), (1.65, .18), (1.05, .42)], -.42, .42, "#dedcd4"); face(p, [(-.34, 1.60, .215), (.34, 1.60, .215), (.34, 1.10, .415), (-.34, 1.10, .415)], "#b9bdbf", (0, .4, .9))
    ret(-.68, .68, -.43, .43); ret(-.42, .42, 1.05, 1.65); entrega("escoteiro", {"chapa": p}, "Homenagem aos escoteiros", [2817.5, 5069.], 30., slug="monumento-aos-escoteiros", spawn={"pos_local": [1.8, 2.4], "foto_iso_local": [4, 5]})


def primeiro_de_maio():
    """Praça Primeiro de Maio: três pranchas abertas como um V, num disco de concreto, e o muro verde ao fundo."""
    g = random.Random(87); p, v = Malha(), Malha(); q = Malha(); tex_pedra("nm-r-mosaico-claro", (222, 216, 202), 8); prisma_poli(q, roda(4.2, 36), -.1, .06, "#ffffff", "#ffffff"); q.salvar("maio_piso"); malha("maio_piso", tex="nm_r_mosaico_claro", escala_uv=-1.6)
    tronco(p, (0, 0, 0), (0, 0, .42), 1.55, 1.55, "#a29f94", 32); prisma_poli(p, roda(1.55, 32), .42, .44, "#b1aea3", "#b1aea3")
    for q in (-1, 1): chapa(p, [(q * x, z) for x, z in ((.10, 0), (.46, 0), (1.22, 3.55), (.52, 3.35))][::q], -.05, .05, "#8a6236", "#6e4c28", y=.35, z=.43, giro=-q * 24)
    chapa(p, [(-.16, 0), (.16, 0), (.26, 3.2), (-.30, 3.35)], -.05, .05, "#7a5630", "#6e4c28", y=-.75, z=.43, giro=70)
    cubo(p, -4.6, 4.6, -5.2, -4.95, 0, 1.9, "#6f7a5c", "#7f8a6b"); [folhagem_baixa(v, -4.4 + i * .22, -4.8, g, g.uniform(.7, 1.2), 9, RELVA) for i in range(41)]; ret(-4.6, 4.6, -5.2, -4.95)
    extrude_x(p, [(4.4, 0), (4.9, 0), (4.9, .10), (4.4, .32)], 1.4, 2.0, "#8f8c82"); face(p, [(1.45, 4.87, .13), (1.95, 4.87, .13), (1.95, 4.43, .325), (1.45, 4.43, .325)], "#d9dcdc", (0, .4, .9)); circ(0, 0, 1.55)
    entrega("maio", {"pedra": p, "plantas": v}, "Monumento ao Trabalhador (Praça Primeiro de Maio)", [4059.5, 5183.], 90., slug="primeiro-de-maio", spawn={"pos_local": [1.5, 3], "foto_frente_local": [-2, 7]})


def cristo(b, x, y, z, esc, cor="#e6e5e0", sombra="#c4c2ba", giro=0):
    """Cristo de braços abertos, túnica pregueada e manto cruzado."""
    B, C = cor, sombra
    s = tronco_corpo(.98, B) + [osso((0, 0, 1.36), (0, 0, .95), .18, .18, B, k=.05), osso((0, 0, 1.0), (0, .01, .06), .18, .23, B, k=.06), osso((-.16, .05, 1.42), (.18, .12, .92), .07, .08, B, k=.03), osso((.18, .10, .95), (.16, .12, .45), .07, .05, B, k=.03), osso((0, -.03, 1.72), (0, -.05, 1.50), .10, .12, C, k=.03), bola((0, .075, 1.575), (.05, .04, .06), C, k=.02)]
    for q in (-1, 1): s += braco((q * .17, 0, 1.43), (q * .50, .02, 1.44), (q * .82, .05, 1.42), .98, B) + [osso((q * .17, 0, 1.42), (q * .60, .02, 1.40), .085, .095, B, k=.04), osso((q * .38, .0, 1.38), (q * .60, .0, 1.30), .05, .07, B, k=.04), bola((q * .88, .06, 1.42), (.06, .025, .035), B, k=.01)]
    figura(b, s + cabeca((0, .03, 1.665), (10, 0, 0), False, C), x, y, z, giro, esc, B, 0, .036, pregas(16, .014, .02, .95))


def cristo_aparecida():
    """Cristo Redentor branco sobre torre de pedra escura, na Praça Nossa Senhora Aparecida."""
    g = random.Random(89); b, p, v = Malha(), Malha(), Malha(); im = Image.new("RGB", (256, 256), (62, 64, 66)); d = ImageDraw.Draw(im)
    for i in range(8):
        x = -g.randrange(40)
        while x < 256: w = g.randrange(28, 74); c = g.randrange(74, 112); d.rectangle((x + 1, i * 32 + 1, x + w - 2, i * 32 + 30), fill=(c, c + 2, c + 5)); x += w
    grava(im, "nm-r-pedra-escura", 6); q = Malha(); cubo(q, -1.25, 1.25, -1.1, 1.1, 0, 3.9, "#ffffff", "#c8cacc"); cubo(q, -.75, .75, -.65, .65, 3.9, 4.7, "#ffffff", "#c8cacc"); q.salvar("cristoap_torre"); malha("cristoap_torre", tex="nm_r_pedra_escura", escala_uv=1.6)
    tex_placa("nm-cristoap", ["INAUGURADO EM 26-09-92", "APÓS MISSA CELEBRADA POR", "S. EXA. REVMA.", "D. DAVID PICÃO"], 224, 120, fundo=(158, 146, 122), cor=(60, 54, 44), tam=17); painel((-.35, 1.1), (.35, 1.1), 1.5, 1.88, "nm_cristoap", off=.03); cristo(b, 0, 0, 4.68, 1.75)
    prisma_poli(p, roda(3.6, 28), -.1, .05, "#8f7a62", "#a08a70")
    for i in range(26):
        a, c = i * math.tau / 26, (i + 1) * math.tau / 26
        if 5 <= i <= 7: continue
        A, B2 = (3.4 * math.cos(a), 3.4 * math.sin(a)), (3.4 * math.cos(c), 3.4 * math.sin(c)); tronco(p, (*A, 0), (*A, 1.05), .03, .03, "#2f4f86", 5); [tronco(p, (*A, z), (*B2, z), .018, .018, "#2f4f86", 4) for z in (.2, 1.0)]; [tronco(p, (A[0] + (B2[0] - A[0]) * t, A[1] + (B2[1] - A[1]) * t, .2), (A[0] + (B2[0] - A[0]) * t, A[1] + (B2[1] - A[1]) * t, 1.0), .012, .012, "#2f4f86", 4) for t in (.25, .5, .75)]; circ(*A, .12); circ((A[0] + B2[0]) / 2, (A[1] + B2[1]) / 2, .12)
    for i in range(16): a = i * math.tau / 16 + .1; math.sin(a) < .75 and [folhagem_baixa(v, 2.7 * math.cos(a) + g.uniform(-.3, .3), 2.7 * math.sin(a) + g.uniform(-.3, .3), g, g.uniform(.4, .9), 10, RELVA) for _ in range(2)]
    ret(-1.25, 1.25, -1.1, 1.1); entrega("cristoap", {"estatua": b, "pedra": p, "plantas": v}, "Cristo Redentor (Praça Nossa Senhora Aparecida)", [3859., 4693.], 0., 420, 10, slug="cristo-redentor-aparecida", spawn={"pos_local": [.8, 4.6], "foto_frente_local": [-3, 9], "foto_frente_altura": 2, "foto_iso_local": [9, 10]})


def pioneiros_petrobras():
    """Pioneiros da Petrobrás: dois postes que se aproximam no alto, o tambor amarelo e o caminho de pranchas."""
    g = random.Random(121); p, v = Malha(), Malha(); M, D = "#8f9ea2", "#a6b3b6"
    for s in (-1, 1): chapa(p, [(-.17, 0), (.17, 0), (.10, 5.4), (-.05, 5.7)], -.07, .07, M, D, x=s * .42, giro=90)
    for z in (4.35, .9): tronco(p, (-.42, 0, z), (.42, 0, z), .05, .05, M, 8)
    tronco(p, (-.95, .02, 3.45), (.55, .02, 3.45), .30, .30, "#d3a21e", 20); [chapa(p, roda(.30, 20), -.006, .006, "#e0b334", x=x, y=.02, z=3.45, giro=90) for x in (-.955, .555)]; [tronco(p, (x, .02, 3.45), (x + .05, .02, 3.45), .32, .32, "#b98c14", 20) for x in (-.9, -.45, .0, .45)]
    for i in range(11): y = 1.0 + i * .52; cubo(p, -.75 + g.uniform(-.05, .05), .75 + g.uniform(-.05, .05), y, y + .38, -.05, .07, "#8a4a34", "#9c5640")
    [folhagem_baixa(v, x + g.uniform(-.35, .35), y + g.uniform(-.3, .3), g, g.uniform(.4, .8), 11, ("#9ab33a", "#b7cc4e", "#7d9a2e")) for x, y in ((-1.2, .5), (1.1, .4)) for _ in range(7)]; [circ(s * .42, 0, .22) for s in (-1, 1)]
    entrega("petrobras", {"aco": p, "plantas": v}, "Pioneiros da Petrobrás (Praça Ida Trilli)", [3958., 5893.], 172., slug="pioneiros-da-petrobras", spawn={"pos_local": [1.8, 3], "foto_frente_local": [2, 8], "foto_frente_altura": 1.9})


LUGARES = {"dez-km-tribuna": dez_km, "lydia-federici": lydia_federici, "maria-jose-aranha-de-rezende": maria_jose, "rotary-santos-praia": rotary_praia, "sergio-vieira-de-mello": vieira_de_mello, "monumento-a-maconaria": maconaria, "praca-demolay": demolay, "santo-antonio-do-embare": santo_antonio, "quinhentos-anos-do-descobrimento": quinhentos_anos, "luiz-la-scala": la_scala, "rotary-ponta-da-praia": rotary_ponta, "allan-kardec": allan_kardec, "portal-da-lusofonia": lusofonia, "rosinha-viegas": rosinha_viegas, "almirante-barroso": almirante_barroso, "rotary-santos-porto": rotary_porto, "governador-mario-covas": mario_covas, "monumento-aos-escoteiros": escoteiros, "primeiro-de-maio": primeiro_de_maio, "cristo-redentor-aparecida": cristo_aparecida, "pioneiros-da-petrobras": pioneiros_petrobras}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
