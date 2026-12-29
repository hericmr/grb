#!/usr/bin/env python3
"""Lote 26. Farol da Marinha na praia do Boqueirão, em frente à Pinacoteca.

É o farolete posterior do alinhamento da barra: torre quadrada de concreto, 17 m, em faixas vermelhas e brancas.
Forma e pintura seguem quatro fotos da pessoa (22/12/2026). O ponto é o do satélite (CBERS-4A, 08/01/2026),
conferido com o que aparece nas fotos; a lista da ARLHS indica cerca de 95 m a oeste.

Uso: python3 lugares_lote26.py ; python3 compilar_marcos.py
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

from lugares_lote1 import painel, ret, tronco
from lugares_lote2 import cubo, folhagem_baixa, prisma_poli
from lugares_lote3 import grava, texto
from lugares_lote20 import roda
from lugares_lote21 import entrega
from malha_util import Malha, rgb

VERM, BRAN, BASE = (164, 68, 64), (212, 212, 204), (164, 46, 44)
FAIXAS = [(11.8, 8.9, VERM), (8.9, 6.3, BRAN), (6.3, 4.0, VERM), (4.0, 2.6, BRAN)]
Z0, Z1, S = 2.6, 11.8, .85  # base e topo do fuste reto, meia largura (antes da escala K)
K = 1.18  # largura acertada pela proporção entre a galeria e a altura nas fotos


def tex_fuste(nome, semente, frente=False):
    """Uma face do fuste: faixas pintadas, pintura gasta e, na frente, os cobogós e a marca da Marinha."""
    L, A = 192, 1024; g = random.Random(semente); im = Image.new("RGB", (L, A)); d = ImageDraw.Draw(im); Y = lambda z: (Z1 - z) / (Z1 - Z0) * A
    for a, b, c in FAIXAS:
        d.rectangle((0, Y(a), L, Y(b)), fill=c)
        for _ in range(150):
            x, y, r = g.uniform(0, L), g.uniform(Y(a) + 3, Y(b) - 3), g.uniform(1, 5); t = g.uniform(-13, 9); d.ellipse((x - r, max(Y(a), y - r * 2), x + r, min(Y(b), y + r * 2)), fill=tuple(int(v + t) for v in c))
        for _ in range(26 if c is BRAN else 8):
            x, y = g.uniform(0, L), g.uniform(Y(a) + 4, Y(b) - 12); d.line([(x, y), (x + g.uniform(-9, 9), y + g.uniform(3, 9))], fill=(168, 166, 156) if c is BRAN else (140, 58, 55), width=g.choice((1, 1, 2)))
        d.line((0, Y(b), L, Y(b)), fill=(150, 118, 112), width=2)
    for _ in range(26): x, h = g.uniform(0, L), g.uniform(3, 15); d.line((x, A - h, x, A), fill=(184, 182, 172), width=g.choice((2, 3, 5)))
    if frente:
        for z in (10.35, 5.65):
            for i in range(3):
                y = Y(z) + i * 19; x = L * .47; d.rectangle((x - 11, y, x + 11, y + 18), fill=(112, 44, 42))
                for u, v in ((-6, 4), (5, 4), (-6, 12), (5, 12), (0, 8)): d.rectangle((x + u - 3, y + v - 3, x + u + 2, y + v + 2), fill=(38, 24, 24))
        P = (34, 36, 42); x, y, r = L * .5, Y(3.52), 27; d.ellipse((x - r, y - r, x + r, y + r), fill=P); C = (206, 206, 198)
        d.ellipse((x - 4, y - 21, x + 4, y - 13), outline=C, width=2); d.line((x, y - 13, x, y + 17), fill=C, width=3); d.line((x - 8, y - 9, x + 8, y - 9), fill=C, width=2)
        d.polygon([(x - 17, y + 8), (x - 8, y + 11), (x, y + 13), (x + 8, y + 11), (x + 17, y + 8), (x + 11, y + 18), (x, y + 21), (x - 11, y + 18)], fill=C); d.polygon([(x - 15, y - 18), (x - 7, y - 20), (x - 6, y - 10), (x - 14, y - 12)], fill=C); d.polygon([(x + 6, y - 5), (x + 12, y - 6), (x + 13, y + 9), (x + 6, y + 9)], fill=C)
        texto(d, (x, Y(3.02)), "MARINHA", 30, P, 118); texto(d, (x, Y(2.80)), "DO BRASIL", 25, P, 118)
    grava(im, nome)


def _mancha(P, fase):
    """Mancha contínua de -1 a 1, para a pintura não formar quadrados."""
    x, y, z = P; return (math.sin(x * 3.1 + y * 2.3 + z * 1.7 + fase) + math.sin(x * -5.3 + y * 4.1 + z * 4.9 + fase * 1.7) + math.sin(x * 7.9 + y * -8.3 - z * 3.3 + fase * 2.3)) / 3


def tronco_quadrado(m, z0, a, z1, b, cor, g, mancha=8, passo=5):
    """Paredes inclinadas de seção quadrada, de meia largura a (embaixo) até b (em cima), com pintura irregular."""
    fase = g.uniform(0, 90); tom = lambda P: tuple(x + mancha * _mancha(P, fase) for x in rgb(cor))
    for k in range(4):
        q = k * math.pi / 2; c, s = round(math.cos(q)), round(math.sin(q)); R = lambda x, y, z: (x * c - y * s, x * s + y * c, z)
        for i in range(passo):
            for j in range(passo):
                p = lambda u, v: R((2 * u - 1) * (a + (b - a) * v), a + (b - a) * v, z0 + (z1 - z0) * v); u, v = i / passo, j / passo
                q4 = [p(u + 1 / passo, v), p(u, v), p(u, v + 1 / passo), p(u + 1 / passo, v + 1 / passo)]; m.tri(q4, [tom(P) for P in q4])


def farol():
    g = random.Random(284); p, v = Malha(), Malha(); CZ, CL, FE = "#a7a59c", "#cbcac2", "#5d6468"
    # Piso de tijolo, rodapé, base inclinada e o trecho sem pintura.
    tronco_quadrado(p, .05, 1.20, .47, 1.17, "#9c322f", g); tronco_quadrado(p, .47, 1.12, 1.9, .94, BASE, g, 5); tronco_quadrado(p, 1.9, .94, 2.6, .87, "#a19e93", g, 20, 9); tronco_quadrado(p, 2.58, .885, 2.62, .885, "#77756d", g, 3, 1)
    p.quad((-1.17, -1.17, .47), (1.17, -1.17, .47), (1.17, 1.17, .47), (-1.17, 1.17, .47), "#a83a36")
    # Porta emparedada, no prumo, com o reboco à mostra.
    cubo(p, -.42, .42, .5, 1.205, .06, 1.9, "#a89c86", "#8f8878")
    tex_fuste("nm-farol-frente", 1, True); tex_fuste("nm-farol-lado", 2)
    for a, b, t in (((-S, S), (S, S), "frente"), ((S, S), (S, -S), "lado"), ((S, -S), (-S, -S), "lado"), ((-S, -S), (-S, S), "lado")): painel([c * K for c in a], [c * K for c in b], Z0, Z1, "nm_farol_" + t, off=0)
    # Galeria de concreto com a borda manchada, bloco de cima e pingadeira.
    tronco_quadrado(p, 11.72, .85, 12.0, 1.26, "#d6d6ce", g, 4); tronco_quadrado(p, 12.0, 1.30, 12.85, 1.30, "#b9b8ae", g, 17, 8); cubo(p, -1.33, 1.33, -1.33, 1.33, 12.80, 12.90, "#77766f", "#8f8d84")
    tronco_quadrado(p, 12.9, .70, 13.72, .70, "#c3c2b9", g, 10); cubo(p, -.78, .78, -.78, .78, 13.72, 13.88, "#85847c", "#9b998f")
    # Lanterna cinza com a armação de ferro.
    tronco(p, (0, 0, 13.88), (0, 0, 15.95), .24, .22, "#6d767b", 14); tronco(p, (0, 0, 15.0), (0, 0, 15.12), .32, .32, FE, 14); tronco(p, (0, 0, 15.95), (0, 0, 16.4), .27, .25, "#7f898d", 14); tronco(p, (0, 0, 16.4), (0, 0, 17.0), .25, .02, "#6d767b", 14)
    for x in (-1, 1):
        for y in (-1, 1): tronco(p, (x * .46, y * .46, 13.88), (x * .36, y * .36, 15.5), .025, .025, FE, 5)
    for z, r in ((14.5, .42), (15.45, .37)):
        for a, b in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))): tronco(p, (*a, z), (*b, z), .02, .02, FE, 5)
    # Alças do acesso, painel claro inclinado e antena.
    for y in (-.15, .3):
        tronco(p, (.62, y, 13.0), (.62, y, 14.75), .025, .025, "#9aa0a0", 6); tronco(p, (.98, y, 12.9), (.98, y, 14.75), .025, .025, "#9aa0a0", 6); tronco(p, (.62, y, 14.75), (.98, y, 14.75), .025, .025, "#9aa0a0", 6)
    for s, c in ((1, "#e2e4e2"), (-1, "#7c8488")): q = [(.10, .95, 12.95), (.95, .95, 12.95), (.95, .74, 13.75), (.10, .74, 13.75)]; p.quad(*(q if s < 0 else q[::-1]), c)
    tronco(p, (-1.15, .4, 12.9), (-1.15, .4, 14.6), .015, .008, "#8a8f90", 5)
    # Escada de marinheiro nos fundos, com o guarda-corpo da galeria.
    for x in (-.80, -.42): cubo(p, x - .03, x + .03, -1.42, -1.36, .1, 13.6, "#9b9a92")
    for i in range(43): cubo(p, -.80, -.42, -1.405, -1.375, .35 + i * .3, .38 + i * .3, "#c5c5bd")
    for z in (2.8, 5.2, 7.6, 10.): [cubo(p, x - .02, x + .02, -1.38, -.84, z, z + .05, "#8b8a83") for x in (-.80, -.42)]
    for z in (12.3, 13.0, 13.55): tronco(p, (-1.32, -1.36, z), (-.42, -1.36, z), .02, .02, "#8f9594", 5)
    tronco(p, (-1.32, -1.36, 12.3), (-1.32, -1.36, 13.6), .02, .02, "#8f9594", 5)
    # Casinha dos cabos na lateral, com a janelinha e a laje.
    cubo(p, -1.72, -.9, -.45, .35, .05, 1.72, "#b8332f"); cubo(p, -1.78, -.88, -.52, .43, 1.72, 1.80, "#5c3a36", "#6e5a54"); cubo(p, -1.45, -1.15, .345, .362, 1.12, 1.58, "#201b1b")
    p.v = [(x * K, y * K, z) for x, y, z in p.v]; cubo(p, -2.2, 2.2, -1.95, 2.3, -.4, .06, "#8d6a5e", "#a3827a")
    # Canteiro redondo de casca de madeira e o quadro de força verde, como nas fotos.
    prisma_poli(p, roda(1.9, 22, -4.9, 2.6), -.3, .07, "#7c5a42", "#8d6a4e")
    for _ in range(46): a, r = g.uniform(0, math.tau), 1.75 * math.sqrt(g.random()); folhagem_baixa(v, -4.9 + r * math.cos(a), 2.6 + r * math.sin(a), g, g.uniform(.25, .5), 7, ("#7d9a4c", "#97ae62", "#66833c"))
    cubo(p, 1.9, 3.1, -9.0, -8.4, -.2, 1.45, "#86998c", "#a3aea2"); cubo(p, 2.15, 2.85, -8.41, -8.37, .3, 1.38, "#245a48"); cubo(p, 2.49, 2.51, -8.375, -8.36, .3, 1.38, "#183e32")
    ret(-1.42, 1.42, -1.42, 1.42); ret(-2.03, -1.3, -.53, .41); ret(-1., -.44, -1.71, -1.42); ret(1.9, 3.1, -9.0, -8.4)
    entrega("farol26", {"pedra": p, "plantas": v}, "Farol da Marinha (Praia do Boqueirão)", [1845.4, 4766.8], 213., 700, 10, slug="farol-da-marinha",
            spawn={"pos_local": [3.4, 9.5], "park_local": [0, 20], "foto_frente_local": [4.6, 9.], "foto_frente_altura": 1.7, "foto_iso_local": [-11, 14], "foto_iso_altura": 9})


if __name__ == "__main__":
    farol()
