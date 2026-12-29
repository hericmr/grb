"""Lote 21: monumentos da orla e da Ponta da Praia do índice do Novo Milênio.

Uso: python3 lugares_lote21.py [slug ...]; depois python3 compilar_marcos.py.
"""
from __future__ import annotations

import math
import random
import sys

import numpy as np

from esculpir import bola, caixa, esculpir, osso
from estatuas import braco, busto, perna, pregas, tronco_corpo
from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, prisma_poli
from lugares_lote4 import cabeca
from lugares_lote5 import anel
from lugares_lote10 import face
from lugares_lote19 import canteiro, frusto, local, tex_placa
from lugares_lote20 import capacete, extrude_x, figura, longe, pedra_bruta, roda
from malha_util import Malha

RELVA = ("#4f8a2e", "#6aa53a", "#3c6f24", "#7fb64a")


def capim(v, g, pontos, h=(.45, .8), n=16):
    for x, y in pontos: folhagem_baixa(v, x, y, g, g.uniform(*h), n, RELVA)


def entrega(nome, partes, titulo, centro, giro, raio=260, col=8, **k):
    """Salva as malhas e o lugar com as vistas padrão de um monumento pequeno."""
    for sufixo, m in partes.items():
        m.salvar(f"{nome}_{sufixo}"); malha(f"{nome}_{sufixo}", somente_perto=sufixo == "plantas")
    base = {"pos_local": [2.6, 4.2], "park_local": [0, 14], "foto_frente_local": [-1.5, 5.5], "foto_frente_altura": 1.8, "foto_iso_local": [6, 8], "foto_iso_altura": 5}; base.update(k.pop("spawn", {}))
    salvar(k.pop("slug"), titulo=titulo, centro=centro, giro_graus=giro, raio_visivel=raio, raio_colisao=col, distancia_lod=90, sem_arvores=[[0, 0, 3]], spawn=base, **k)


def paulo_goncalves():
    """Busto do poeta sobre fuste alto de granito escuro, no meio de um canteiro de capim."""
    g = random.Random(81); b, p, v = Malha(), Malha(), Malha(); G, GC, GS = "#4b4f4e", "#5f6462", "#8f8a82"
    cubo(p, -1.0, 1.0, -.8, .8, 0, .38, GS, "#a29d94"); frusto(p, (.60, .50, .38), (.56, .46, 1.15), G); frusto(p, (.56, .46, 1.15), (.34, .30, 1.38), GC); cubo(p, -.33, .33, -.29, .29, 1.38, 3.05, G, GC); cubo(p, -.36, .36, -.32, .32, 3.05, 3.13, GC)
    busto(b, 0, 0, 3.13, 0, 1.12, "#6b5140", cabelo="#54402f")
    capim(v, g, [(r * math.cos(a), r * math.sin(a) * .8) for r, a in ((g.uniform(1.25, 2.7), g.uniform(0, math.tau)) for _ in range(150)) if not (math.sin(a) > .7 and abs(r * math.cos(a)) < .8)], (.35, .6)); ret(-1, 1, -.8, .8)
    entrega("pgoncalves", {"bronze": b, "pedra": p, "plantas": v}, "Paulo Gonçalves", [2511.5, 5245.5], 223., slug="paulo-goncalves")


def rafael_tobias():
    """Brigadeiro Rafael Tobias de Aguiar: busto fardado sobre pedestal branco em ampulheta e lajeado de ardósia."""
    b, p = Malha(), Malha(); BR, BC = "#e4e5e3", "#f2f2ef"
    cubo(p, -2.5, 2.5, -2.5, 2.5, -.1, .05, "#b8ab97", "#c3b7a3"); g = random.Random(69)
    for i in range(12):
        for j in range(8): x = -1.68 + i * .28; y = -1.68 + j * .42; cubo(p, x + .008, x + .272, y + .008, y + .412, .05, .085, "#5f6b72", g.choice(("#6d7980", "#77838a", "#657178", "#7f8a90")))
    frusto(p, (.72, .62, .085), (.21, .19, 1.32), BR); frusto(p, (.21, .19, 1.32), (.24, .21, 1.62), BR); frusto(p, (.24, .21, 1.62), (.46, .36, 2.05), BC); cubo(p, -.47, .47, -.37, .37, 2.05, 2.20, BC)
    tex_placa("nm-tobias", ["O 6º BPM/I", "COMEMORANDO", "SEU 1º CENTENÁRIO", "HOMENAGEIA", "O FUNDADOR DA POLÍCIA", "MILITAR DO ESTADO", "DE SÃO PAULO", "SANTOS, 7 DE OUTUBRO DE 1996"], 192, 256, fundo=(62, 68, 74), cor=(196, 178, 134), tam=18); tex_placa("nm-tobias-b", ["BRIG. RAFAEL TOBIAS DE AGUIAR"], 384, 40, fundo=(70, 72, 72), cor=(206, 198, 178), tam=22)
    y = lambda z: .62 - .43 * (z - .085) / 1.235 + .012; from lugares_lote1 import painel as pn
    q = [(-.19, y(.42), .42), (.19, y(.42), .42), (.19, y(.98), .98), (-.19, y(.98), .98)]; face(p, [(x * 1.12, yy + .004, z + (z - .7) * .08) for x, yy, z in q], "#3b4046", (0, 1, .4)); pn((-.18, y(.7) + .02), (.18, y(.7) + .02), .46, .94, "nm_tobias", off=.09); pn((-.40, .37), (.40, .37), 2.09, 2.165, "nm_tobias_b", off=.01)
    busto(b, 0, 0, 2.20, 0, 1.18, "#5d6062", cabelo="#4b4e50", traje="farda"); ret(-.72, .72, -.62, .62)
    entrega("rtobias", {"bronze": b, "pedra": p}, "Brigadeiro Rafael Tobias de Aguiar", [3001.5, 5759.], 223., slug="rafael-tobias-de-aguiar")


def cruz(m, x, y, z, h, larg, e, cor, zb):
    """Cruz de madeira: haste e travessa de seção quadrada."""
    cubo(m, x - e, x + e, y - e, y + e, z, z + h, cor); cubo(m, x - larg / 2, x + larg / 2, y - e * .92, y + e * .92, zb - e, zb + e, cor)


def cruzeiro_do_aquario():
    """Crucifixo sobre pilar de granito marrom, enegrecido pelas velas, dentro de um anel de granito escuro."""
    g = random.Random(73); b, p, v = Malha(), Malha(), Malha(); GR = "#8a6e60"
    prisma_poli(p, roda(3.05, 40), -.1, .05, "#8f8b84", "#a09c94")
    for i in range(40):
        a0, a1 = i * math.tau / 40, (i + 1) * math.tau / 40; P = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z); m = (a0 + a1) / 2; o = (math.cos(m), math.sin(m), 0)
        for r0, r1, z0, z1 in ((2.35, 1.98, .05, .50), (2.05, 1.72, .05, .36)):
            face(p, [P(r0, a0, z0), P(r0, a1, z0), P(r0, a1, z1), P(r0, a0, z1)], "#2f2e2d", o); face(p, [P(r1, a0, z0), P(r1, a1, z0), P(r1, a1, z1), P(r1, a0, z1)], "#262524", (-o[0], -o[1], 0)); face(p, [P(r0, a0, z1), P(r0, a1, z1), P(r1, a1, z1), P(r1, a0, z1)], "#3d3b39", (0, 0, 1))
    prisma_poli(p, roda(1.75, 30), .05, .24, "#557a35", "#6a9440")
    m = Malha(); cubo(m, -.34, .34, -.27, .27, .2, 1.0, "#4a3b34"); frusto(p, (.34, .27, 1.0), (.33, .26, 2.15), GR); junta(p, m, 0, 0, 0); cubo(p, -.35, .35, -.28, .28, .2, .62, "#2e2723"); cubo(p, -.17, .17, -.14, .14, 2.15, 2.35, GR)
    tex_placa("nm-cruzeiro", ["OFERECIDO POR", "GUILHERME DA", "SILVA DIAS E", "ESPOSA 28/11/77"], 256, 160, fundo=(138, 110, 96), cor=(66, 50, 42), tam=30, borda=(138, 110, 96)); painel((-.28, .262), (.28, .262), 1.62, 2.02, "nm_cruzeiro", off=.014); cubo(p, -.2, .2, .26, .285, 1.18, 1.5, "#4a443c", "#5d564b")
    cruz(p, 0, 0, 2.3, 2.45, 1.45, .075, "#54443a", 4.05)
    B = "#33312f"; cristo = [osso((0, 0, 1.42), (0, 0, 1.02), .155, .125, B, k=.04), osso((-.17, 0, 1.44), (.17, 0, 1.44), .055, .055, B, k=.05), osso((0, 0, 1.0), (0, .02, .82), .135, .12, "#3f3c39", k=.03)] + braco((-.17, 0, 1.44), (-.42, .01, 1.52), (-.66, .0, 1.66), .9, B) + braco((.17, 0, 1.44), (.42, .01, 1.52), (.66, .0, 1.66), .9, B) + perna((-.06, 0, .9), (-.05, .10, .5), (-.02, .02, .12), 0, .9, B) + perna((.06, 0, .9), (.05, .10, .5), (.03, .05, .12), 0, .9, B) + cabeca((.02, .04, 1.62), (22, 0, 12), False, "#2a2826", True)
    figura(b, cristo, 0, .13, 2.62, 0, .86, B, 0, .03)
    capim(v, g, [(r * math.cos(a), r * math.sin(a)) for r, a in ((g.uniform(.6, 1.55), g.uniform(0, math.tau)) for _ in range(40))], (.32, .42), 9); circ(0, 0, 2.35)
    for x, y in ((-4.6, -1.6), (4.6, -2.0)):  # vasos de concreto do jardim
        frusto(p, (.28, .28, 0), (.18, .18, .32), "#c9c2b2"); o = Malha(); frusto(o, (.24, .24, 0), (.16, .16, .3), "#c9c2b2"); frusto(o, (.16, .16, .3), (.62, .62, .82), "#d3ccbd"); cubo(o, -.66, .66, -.66, .66, .82, .92, "#dad4c6", "#6a5a44"); junta(p, o, x, y, 0); circ(x, y, .7); [folhagem_baixa(v, x + g.uniform(-.35, .35), y + g.uniform(-.35, .35), g, 1.15 + g.uniform(0, .25), 10, RELVA) for _ in range(7)]
    entrega("cruzeiro", {"cristo": b, "pedra": p, "plantas": v}, "Cruzeiro do Aquário", [3220.5, 6100.5], 270., slug="cruzeiro-do-aquario")


def padrao_dom_henrique():
    """Padrão dos descobrimentos dentro da água: maciço de pedra, laje larga, dado com placas e coluna com capitel lavrado."""
    p = Malha(); C, CC, CS = "#b9ad99", "#c8bda9", "#9f9381"
    frusto(p, (1.42, 1.42, -9.0), (1.32, 1.32, 1.05), "#6d6355"); cubo(p, -1.45, 1.45, -1.45, 1.45, -9, -.1, "#4c463d")
    for z in (.1, .55): cubo(p, -1.36, 1.36, -1.36, 1.36, z, z + .04, "#574f44")
    cubo(p, -1.75, 1.75, -1.75, 1.75, 1.05, 1.55, C, CC); cubo(p, -.52, .52, -.52, .52, 1.55, 2.35, C, CC); cubo(p, -.34, .34, -.34, .34, 2.35, 2.5, CC)
    tex_placa("nm-padrao", ["INFANTE", "DOM HENRIQUE", "1460 - 1960"], 200, 160, fundo=(126, 62, 48), cor=(222, 196, 160), tam=24); painel((-.36, .52), (.36, .52), 1.68, 2.2, "nm_padrao", off=.012); painel((.52, .36), (.52, -.36), 1.68, 2.2, "nm_padrao", off=.012)
    for i in range(4): z = 2.5 + i * 1.22; p.loft([(z, .25 - i * .008, .25 - i * .008), (z + 1.19, .242 - i * .008, .242 - i * .008)], C) if False else tronco(p, (0, 0, z), (0, 0, z + 1.19), .27 - i * .008, .262 - i * .008, C, 16); tronco(p, (0, 0, z + 1.19), (0, 0, z + 1.22), .245, .245, CS, 16)
    z = 7.38; tronco(p, (0, 0, z), (0, 0, z + .16), .24, .46, CC, 20); tronco(p, (0, 0, z + .16), (0, 0, z + 1.02), .44, .44, CS, 20); tronco(p, (0, 0, z + 1.02), (0, 0, z + 1.16), .47, .52, CC, 20); prisma_poli(p, roda(.52, 20), z + 1.16, z + 1.22, CC, CC)
    for i in range(10):  # nichos e nervuras do capitel
        a = i * math.tau / 10; c, s = math.cos(a), math.sin(a); tronco(p, (.46 * c, .46 * s, z + .14), (.46 * c, .46 * s, z + 1.06), .045, .045, CC, 6); a += math.tau / 20; c, s = math.cos(a), math.sin(a)
        for h in (.36, .80): tronco(p, (.42 * c, .42 * s, z + h), (.485 * c, .485 * s, z + h), .10, .07, CC, 8)
        tronco(p, (.46 * c, .46 * s, z + 1.2), (.46 * c, .46 * s, z + 1.36), .06, .02, CC, 5)
    circ(0, 0, 1.8); c, gi = [3315., 6566.], 240.; sx, sy = local(c, gi, 3378, 6596)
    entrega("padrao", {"pedra": p}, "Padrão de Dom Henrique", c, gi, 700, 12, slug="padrao-dom-henrique", spawn={"pos_local": [round(sx, 2), round(sy, 2)], "park_local": [round(sx, 2), round(sy + 3, 2)], "foto_frente_local": [5, 16], "foto_frente_altura": 3, "foto_iso_local": [14, 16], "foto_iso_altura": 8})


def relevo_face(b, pecas, lado, x, z, esc, cor, y0, giro_z=0., chato=.32, espelho=1):
    """Baixo-relevo: esculpe a figura, vira no plano da face, achata e encosta no pedestal. lado: 0 frente, 1 direita (+X), 2 fundo, 3 esquerda."""
    o = Malha(); esculpir(o, pecas, .032, cor, esc=esc, oclusao=.7); a = math.radians(giro_z); c, s = math.cos(a), math.sin(a); f = lado * math.pi / 2; cf, sf = math.cos(f), math.sin(f); z0 = .95 * esc; q = []
    for u, v, w in o.v:
        w -= z0; u, w = u * c - w * s, u * s + w * c; h = z + z0 + w; u = u * espelho + x; d = y0(h) + v * chato; q.append((u * cf + d * sf, -u * sf + d * cf, h))
    o.v = q; junta(b, o, 0, 0, 0)


def atleta_nautico():
    """Atleta de bronze com a coroa de louros erguida, sobre pedestal de granito com quatro baixos-relevos dos esportes de água."""
    b, p, r = Malha(), Malha(), Malha(); B, C = "#4a5650", "#36413c"; GR, GC, GS = "#a9a7a1", "#b9b7b0", "#92908a"
    cubo(p, -1.55, 1.55, -1.55, 1.55, 0, .24, GS, GC); frusto(p, (1.12, 1.12, .24), (.88, .88, 2.72), GR); y0 = lambda z: 1.12 - .24 * (z - .24) / 2.48
    for sx in (-1, 1):  # cantos partidos
        for sy in (-1, 1): tronco(p, (sx * (1.12 + .015), sy * (1.12 + .015), .24), (sx * .90, sy * .90, 2.70), .035, .03, "#75736d", 4)
    tronco(p, (0, 0, 2.72), (0, 0, 2.86), .92, .90, GC, 28); tronco(p, (0, 0, 2.86), (0, 0, 3.0), .84, .62, GC, 28); prisma_poli(p, roda(.62, 28), 2.98, 3.0, GC, GC)
    corpo = tronco_corpo(1.02, B) + [osso((0, 0, 1.0), (0, .02, .86), .15, .15, C, k=.03), osso((-.15, 0, 1.40), (.15, 0, 1.40), .095, .095, B, k=.06), osso((0, 0, 1.34), (0, 0, 1.12), .165, .135, B, k=.05), caixa((0, .10, 1.37), (.135, .02, .045), .02, B, k=.05), bola((0, .0, 1.0), (.14, .11, .09), B, k=.05)]
    corpo += perna((-.09, 0, .92), (-.13, .02, .50), (-.15, -.03, .09), 0, 1.04, B) + perna((.09, 0, .92), (.15, .22, .52), (.17, .16, .09), 0, 1.04, B)
    corpo += braco((-.19, 0, 1.45), (-.30, .14, 1.74), (-.34, .30, 2.03), 1.04, B) + braco((.19, 0, 1.43), (.42, -.10, 1.24), (.26, -.14, 1.0), 1.04, B)
    louro = [osso((-.34 + .13 * math.cos(a), .33 + .04 * math.sin(a), 2.17 + .13 * math.sin(a)), (-.34 + .13 * math.cos(a + .65), .33, 2.17 + .13 * math.sin(a + .65)), .032, .024, C, k=.01) for a in (i * math.tau / 10 for i in range(10))]
    aguia = [bola((.27, -.17, .92), (.07, .06, .09), C, k=.02), osso((.27, -.17, .96), (.38, -.20, .80), .05, .02, C, k=.02), bola((.27, -.10, 1.02), (.035, .045, .035), C, k=.01)]
    figura(b, corpo + louro + aguia + cabeca((-.02, .02, 1.675), (-12, 0, 16), False, C), 0, 0, 2.98, 0, 1.36, B, 0, .036)
    ondas = lambda lado: [face(r, [((lambda u, d, h: (u * math.cos(f) + d * math.sin(f), -u * math.sin(f) + d * math.cos(f), h))(*q)) for q in Q], cor, n) for f in (lado * math.pi / 2,) for k in range(4) for i in range(14) for x0, x1 in ((-.72 + i * .1029, -.72 + (i + 1) * .1029),) for z0, z1 in ((.62 + k * .13 + .05 * math.sin(x0 * 9), .62 + k * .13 + .05 * math.sin(x1 * 9)),) for d in (.10 - k * .018,) for Q, cor, n in (([(x0, y0(z0) + d, z0), (x1, y0(z1) + d, z1), (x1, y0(z1) + d, z1 + .115), (x0, y0(z0) + d, z0 + .115)], GC, (math.sin(f), math.cos(f), 0)), ([(x0, y0(z0) + d, z0 + .115), (x1, y0(z1) + d, z1 + .115), (x1, y0(z1), z1 + .115), (x0, y0(z0), z0 + .115)], GC, (0, 0, 1)), ([(x0, y0(z0) + d, z0), (x1, y0(z1) + d, z1), (x1, y0(z1), z1), (x0, y0(z0), z0)], GS, (0, 0, -1)))]
    [ondas(k) for k in range(4)]; H = GC
    # Frente: remador de perfil, puxando o remo, com os anéis olímpicos e a placa.
    T = [osso((-.05, 0, .55), (-.16, 0, 1.02), .13, .16, H, k=.05), bola((-.12, 0, 1.24), (.10, .10, .12), H, k=.02), osso((-.14, .02, .98), (.12, .06, .84), .055, .045, H, k=.03), osso((.12, .06, .84), (.36, .08, .84), .045, .035, H, k=.03), osso((-.02, .02, .52), (.30, .04, .66), .085, .065, H, k=.04), osso((.30, .04, .66), (.50, .04, .44), .06, .04, H, k=.03), osso((-.62, .08, .56), (.56, .12, .92), .028, .028, H, k=.01), osso((-.75, .02, .38), (.75, .02, .38), .05, .05, H, k=.03)]
    relevo_face(r, T, 0, .05, .80, .90, H, y0, chato=.5)
    for i, (x, z) in enumerate(((-.27, 2.42), (0, 2.42), (.27, 2.42), (-.135, 2.29), (.135, 2.29))):
        for k in range(16): a, c = k * math.tau / 16, (k + 1) * math.tau / 16; tronco(r, (x + .12 * math.cos(a), y0(z) + .02, z + .12 * math.sin(a)), (x + .12 * math.cos(c), y0(z) + .02, z + .12 * math.sin(c)), .024, .024, GC, 5)
    cubo(p, -.72, -.34, y0(1.9) - .05, y0(1.9) + .06, 1.72, 2.08, "#2f3330", "#4b504c"); tex_placa("nm-atleta", ["AO ATLETA", "NÁUTICO", "SANTISTA", "26-1-1961"], 128, 128, fundo=(46, 50, 48), cor=(190, 184, 160), tam=20); painel((-.71, y0(1.9) + .06), (-.35, y0(1.9) + .06), 1.73, 2.07, "nm_atleta", off=.008)
    # Direita: mergulhador na borda; fundos: polo aquático; esquerda: mergulho de cabeça.
    M = [osso((.02, 0, .95), (-.06, 0, 1.38), .13, .16, H, k=.05), bola((-.20, 0, 1.56), (.10, .10, .12), H, k=.02), osso((-.04, .03, 1.40), (.22, .06, 1.30), .055, .045, H, k=.03), osso((.22, .06, 1.30), (.40, .04, 1.42), .045, .03, H, k=.03), osso((.04, 0, .92), (-.12, .03, .56), .10, .075, H, k=.04), osso((-.12, .03, .56), (.08, .02, .14), .07, .045, H, k=.03), osso((.08, .02, .12), (-.10, .03, .08), .045, .035, H, k=.02)]
    relevo_face(r, M, 1, 0, 1.0, .92, H, y0, chato=.5)
    P = [osso((0, 0, .75), (.02, 0, 1.22), .15, .17, H, k=.05), bola((-.06, .02, 1.42), (.10, .10, .12), H, k=.02), osso((-.15, .02, 1.22), (-.24, .05, 1.56), .055, .045, H, k=.03), osso((-.24, .05, 1.56), (-.10, .06, 1.80), .045, .035, H, k=.03), osso((.16, .02, 1.22), (.26, .05, 1.54), .055, .045, H, k=.03), osso((.26, .05, 1.54), (.14, .06, 1.80), .045, .035, H, k=.03), bola((.02, .06, 1.90), (.13, .13, .13), H, k=.01)]
    relevo_face(r, P, 2, 0, .42, 1.0, H, y0, chato=.5)
    S = [osso((0, 0, 1.0), (.03, 0, 1.40), .13, .10, H, k=.05), osso((.03, 0, 1.40), (-.02, 0, 1.92), .10, .04, H, k=.05), osso((0, 0, 1.0), (0, 0, .62), .13, .15, H, k=.05), bola((.0, .04, .44), (.09, .10, .11), H, k=.02), osso((-.12, .02, .62), (-.06, .05, .16), .055, .035, H, k=.03), osso((.12, .02, .62), (.06, .05, .16), .055, .035, H, k=.03)]
    relevo_face(r, S, 3, 0, .72, .95, H, y0, 12, chato=.5)
    ret(-1.55, 1.55, -1.55, 1.55)
    entrega("atleta", {"bronze": b, "pedra": p, "relevos": r}, "Homenagem ao Atleta Náutico Santista", [3779., 6723.2], 0., 420, 10, slug="atleta-nautico-santista", spawn={"pos_local": [3.4, 1.2], "foto_frente_local": [-3, 5.6], "foto_frente_altura": 2, "park_local": [0, -12]})


def padre_anchieta():
    """Grupo de Fraccaroli: Anchieta, o indígena de joelhos e a onça deitada, cada um numa pedra ovalada, e a cruz de madeira."""
    g = random.Random(26); b, p, v = Malha(), Malha(), Malha(); B, C, PD = "#3b413d", "#2b302d", "#4a4742"
    def pedra(x, y, a, c, h, giro):
        t = math.radians(giro); u, w = math.cos(t), math.sin(t); q = Malha(); q2 = [(.18, .55, .55), (.30, .86, .84), (.44, 1.0, 1.0), (.56, .90, .90), (.66, .62, .62), (.70, .30, .30)]; N = 28
        for (z0, r0, _), (z1, r1, _) in zip(q2, q2[1:]):
            for i in range(N): a0, a1 = i * math.tau / N, (i + 1) * math.tau / N; m = (a0 + a1) / 2; face(q, [(a * r0 * math.cos(a0), c * r0 * math.sin(a0), z0 * h), (a * r0 * math.cos(a1), c * r0 * math.sin(a1), z0 * h), (a * r1 * math.cos(a1), c * r1 * math.sin(a1), z1 * h), (a * r1 * math.cos(a0), c * r1 * math.sin(a0), z1 * h)], PD, (math.cos(m), math.sin(m), (r0 - r1) * 2.5))
        face(q, [(a * .30 * math.cos(i * math.tau / N), c * .30 * math.sin(i * math.tau / N), .70 * h) for i in range(N)], PD, (0, 0, 1)); tronco(q, (0, 0, 0), (0, 0, .24 * h), .62 * min(a, c), .48 * min(a, c), "#d8d5cc", 18); junta(p, q, x, y, 0, giro); circ(x, y, max(a, c) * .85)
    pedra(0, 0, 1.0, .78, 1.0, 10); pedra(.55, 1.95, .82, .62, .82, -15); pedra(2.25, .75, 1.15, .62, .82, 25)
    padre = tronco_corpo(1.02, B) + [osso((0, 0, 1.36), (0, .0, .95), .19, .18, B, k=.05), osso((0, 0, 1.0), (0, .02, .10), .19, .27, B, k=.06), osso((-.16, .02, 1.02), (.16, .02, 1.02), .05, .05, C, k=.02), osso((-.10, .16, 1.0), (-.12, .22, .40), .025, .03, C, k=.02), bola((-.10, .24, .07), (.05, .10, .045), C, k=.02), bola((.10, .24, .07), (.05, .10, .045), C, k=.02)]
    padre += braco((-.19, 0, 1.43), (-.32, .12, 1.18), (-.14, .34, 1.34), 1.05, B) + braco((.19, 0, 1.43), (.30, .12, 1.18), (.08, .36, 1.30), 1.05, B) + [bola((-.10, .38, 1.40), (.035, .03, .08), B, k=.02)] + cabeca((0, .06, 1.665), (18, 0, 0), False, C)
    figura(b, padre, 0, 0, .67, 8, 1.24, B, 0, .036, pregas(14, .016, .02, 1.0))
    # Indígena de joelhos, sentado nos calcanhares, olhando para o padre.
    ind = tronco_corpo(1.0, B) + perna((-.09, 0, .92), (-.16, .36, .60), (-.12, -.08, .52), 0, 1.02, B) + perna((.09, 0, .92), (.16, .34, .84), (.16, .30, .46), 0, 1.02, B) + braco((-.19, 0, 1.43), (-.26, .18, 1.18), (-.10, .36, .98), 1.0, B) + braco((.19, 0, 1.43), (.30, .10, 1.16), (.18, .34, .96), 1.0, B) + [bola((0, -.04, 1.72), (.105, .125, .09), C, k=.02), osso((0, 0, 1.0), (0, .0, .84), .155, .16, B, k=.04)] + cabeca((0, .02, 1.665), (-16, 0, 0), False, C)
    figura(b, ind, .55, 1.95, .57 - .44 * 1.14, 168, 1.14, B, 4, .036)
    # Onça deitada, cabeça erguida.
    on = [osso((-.42, 0, .27), (.46, 0, .25), .21, .22, B, k=.08), osso((-.45, 0, .32), (-.62, .02, .50), .14, .11, B, k=.06), bola((-.68, .03, .57), (.13, .115, .11), B, k=.03), bola((-.81, .04, .53), (.075, .065, .055), B, k=.02), bola((-.64, -.06, .68), (.035, .02, .04), C, k=.01), bola((-.64, .12, .68), (.035, .02, .04), C, k=.01), bola((.42, .16, .20), (.22, .12, .19), B, k=.04), bola((.42, -.16, .20), (.22, .12, .19), B, k=.04), osso((.36, .24, .06), (.12, .28, .05), .055, .045, B, k=.02), osso((-.42, .15, .15), (-.78, .18, .06), .075, .05, B, k=.03), osso((-.42, -.15, .15), (-.78, -.14, .06), .075, .05, B, k=.03), osso((.62, 0, .16), (.86, .18, .07), .045, .035, B, k=.03), osso((.86, .18, .07), (.68, .40, .06), .035, .028, B, k=.02)]
    esculpir(o := Malha(), on, .032, B, esc=1.15, relevo=lambda P: .006 * np.sin(33 * P[..., 0] + 2 * np.sin(17 * P[..., 1])) * np.sin(31 * P[..., 1] + 9 * P[..., 2])); junta(b, o, 2.25, .75, .54, 20)
    cruz(p, -1.45, -1.7, 0, 5.0, 2.25, .11, "#3d4440", 3.95); circ(-1.45, -1.7, .25)
    tex_placa("nm-anchieta", ["VERSOS DO PADRE", "JOSÉ DE ANCHIETA", "EM SEU POEMA", "À VIRGEM"], 192, 224, fundo=(58, 60, 58), cor=(196, 186, 160), tam=22); extrude_x(p, [(3.1, 0), (3.7, 0), (3.7, .12), (3.1, .55)], -2.05, -1.45, "#dcdad3"); face(p, [(-2.0, 3.66, .17), (-1.5, 3.66, .17), (-1.5, 3.14, .54), (-2.0, 3.14, .54)], "#3a3c3a", (0, .6, .8))
    for i in range(6): z = .22 + i * .05; y = 3.66 - (z - .17) / .37 * .52; face(p, [(-1.94, y + .012, z + .006), (-1.56, y + .012, z + .006), (-1.56, y - .008, z + .022), (-1.94, y - .008, z + .022)], "#b9ae92", (0, .6, .8))
    C0 = [(0, 0, 1.0), (.55, 1.95, .8), (2.25, .75, 1.05)]; pts = []
    while len(pts) < 210:
        x, y = g.uniform(-2.9, 4.0), g.uniform(-2.8, 3.0)
        if ((x - .5) / 3.4) ** 2 + ((y - .1) / 2.9) ** 2 < 1 and all(math.hypot(x - a, y - c) > r for a, c, r in C0) and not (y > .8 and -.5 < x - .8 * (y - 1) < 1.6 and y > 2.2): pts.append((x, y))
    capim(v, g, pts, (.4, .72))
    entrega("anchieta", {"bronze": b, "pedra": p, "plantas": v}, "Padre Anchieta", [3243., 6071.], 90., 320, 10, slug="padre-anchieta-orla", spawn={"pos_local": [.8, 5.2], "foto_frente_local": [-2, 7], "foto_iso_local": [7, 7]})


def o_pescador():
    """Pescador de bronze de chapéu e calça arregaçada recolhendo a rede, sobre pedestal quadrado de granito."""
    b, p = Malha(), Malha(); B, C = "#5b564c", "#454138"
    prisma_poli(p, roda(2.9, 32), -.1, .05, "#7d7b76", "#8a8882")
    for r in (1.9, 2.4, 2.85): anel_plano(p, r, .05, .056, "#5f5d59")
    cubo(p, -1.0, 1.0, -.92, .92, .05, 1.75, "#a5a39c", "#b5b3ab"); cubo(p, -.92, .92, -.80, .80, 1.75, 1.86, C)
    tex_placa("nm-pescador", ["PREFEITURA MUNICIPAL DE SANTOS", "HOMENAGEM", "À LABORIOSA CLASSE", "DOS PESCADORES", "SANTOS, 29 DE JUNHO DE 1975"], 256, 170, fundo=(42, 42, 44), cor=(196, 172, 122), tam=20, borda=(150, 126, 80)); painel((-.05, .92), (.75, .92), .92, 1.46, "nm_pescador", off=.012); cubo(p, .08, .62, .92, .935, .66, .82, "#6a5a3c", "#8a774f")
    corpo = [osso((.02, 0, 1.02), (.14, .10, 1.42), .165, .195, B, k=.06), osso((-.05, .10, 1.45), (.34, .06, 1.47), .075, .075, B, k=.06), osso((.02, 0, 1.0), (-.12, .02, .80), .17, .14, C, k=.05), osso((.04, 0, 1.0), (.14, .10, .78), .17, .14, C, k=.05), osso((.0, .0, 1.06), (.05, .0, 1.02), .18, .18, C, k=.02)]
    corpo += perna((-.08, .02, .90), (-.28, .14, .56), (-.52, .02, .09), 0, 1.06, B) + perna((.10, .02, .90), (.24, .26, .54), (.22, .06, .09), 0, 1.06, B) + [osso((-.08, .02, .90), (-.29, .14, .52), .12, .10, C, k=.03), osso((.10, .02, .90), (.24, .26, .50), .12, .10, C, k=.03)]
    corpo += braco((-.06, .12, 1.44), (.10, .36, 1.18), (.42, .40, .98), 1.06, B) + braco((.33, .06, 1.45), (.62, .06, 1.34), (.40, .22, 1.18), 1.06, B) + [osso((-.06, .12, 1.44), (.06, .32, 1.22), .085, .075, C, k=.03), osso((.33, .06, 1.45), (.55, .06, 1.37), .085, .075, C, k=.03)]
    rede = [osso((.40, .22, 1.16), (.44, .40, .96), .05, .07, C, k=.03), osso((.44, .40, .96), (.54, .40, .50), .075, .13, C, k=.04), osso((.54, .40, .50), (.58, .38, .14), .13, .11, C, k=.04), bola((-.72, -.06, .13), (.20, .16, .13), C, k=.04), bola((-.62, .12, .10), (.14, .11, .10), C, k=.04)]
    cx, cy, cz = .20, .20, 1.66; chapeu = [bola((cx, cy, cz + .055), (.205, .215, .022), C, k=.02, giro=(8, 0, 0)), bola((cx, cy - .01, cz + .13), (.105, .115, .10), C, k=.02), bola((cx, cy + .10, cz - .10), (.065, .055, .075), C, k=.02)]
    malhas = lambda P: np.where((P[..., 2] < 1.0) & ((P[..., 0] > .40) | (P[..., 0] < -.55)), .012 * np.sin(48 * (P[..., 0] + P[..., 2])) * np.sin(48 * (P[..., 1] + P[..., 2] - P[..., 0])), 0.)
    figura(b, corpo + rede + cabeca((cx, cy, cz), (16, 0, 10), False, C) + chapeu, -.02, -.12, 1.84, 0, 1.30, B, 0, .034, malhas)
    ret(-1, 1, -.92, .92)
    entrega("pescador", {"bronze": b, "pedra": p}, "O Pescador", [4609., 6179.], 90., 420, 8, slug="o-pescador", spawn={"pos_local": [1.9, 1.9], "foto_frente_local": [-2.5, 5.5], "foto_frente_altura": 2})


def anel_plano(m, r, z0, z1, cor, w=.03, n=32):
    for i in range(n):
        a, c = i * math.tau / n, (i + 1) * math.tau / n; face(m, [(r * math.cos(a), r * math.sin(a), z1), (r * math.cos(c), r * math.sin(c), z1), ((r - w) * math.cos(c), (r - w) * math.sin(c), z1), ((r - w) * math.cos(a), (r - w) * math.sin(a), z1)], cor, (0, 0, 1))


def saldanha_da_gama():
    """Obelisco triangular branco com faixa azul e vermelha e escudo em cada face; no topo, o remador recortado em chapa azul."""
    g = random.Random(80); p, v = Malha(), Malha(); BR, AZ, VM, AE = "#e9e8e2", "#2d5597", "#c33a35", "#1f3560"
    T = lambda R, r=0: [(R * math.cos(math.radians(90 + 60 + k * 120)), R * math.sin(math.radians(90 + 60 + k * 120))) for k in range(3)]
    prisma_poli(p, T(1.75), 0, .32, "#3a78ae", "#3a78ae"); prisma_poli(p, T(1.45), .32, .35, "#5b8a38", "#6a9a42"); R, H0, H1 = .74, .33, 4.1; prisma_poli(p, T(R), H0, H1, BR, "#dddcd5"); circ(0, 0, 1.2); t = T(R)
    for k in range(3):
        a, c = t[k], t[(k + 1) % 3]; L = math.dist(a, c); u = ((c[0] - a[0]) / L, (c[1] - a[1]) / L); n = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); q = math.hypot(*n); n = (n[0] / q, n[1] / q); sg = 1 if u[0] * -n[1] + u[1] * n[0] < 0 else -1
        P = lambda s, z, e=.006: (n[0] * (q + e) + u[0] * s * sg, n[1] * (q + e) + u[1] * s * sg, z); W = L / 2
        for d, cor in ((0, AZ), (.17, VM)): face(p, [P(-W + .02 + d, H0), P(-W + .19 + d, H0), P(W - .19 + d - .15, H1), P(W - .36 + d - .15, H1)], cor, (*n, 0))
        for rr, cor, e in ((.40, AZ, .010), (.35, BR, .014)): face(p, [P(rr * math.cos(i * math.tau / 24), 2.45 + rr * math.sin(i * math.tau / 24), e) for i in range(24)], cor, (*n, 0))
        face(p, [P(-.15, 2.68, .018), P(.15, 2.68, .018), P(.15, 2.42, .018), P(0, 2.24, .018), P(-.15, 2.42, .018)], VM, (*n, 0)); face(p, [P(-.09, 2.63, .021), P(.09, 2.63, .021), P(.09, 2.44, .021), P(0, 2.32, .021), P(-.09, 2.44, .021)], BR, (*n, 0))
        for s in (-1, 1): face(p, [P(s * .20, 2.18, .02), P(s * .24, 2.20, .02), P(-s * .20, 2.74, .017), P(-s * .24, 2.72, .017)], AZ, (*n, 0))
    def chapa(P, cor=AE):
        for y, d in ((-.03, -1), (.03, 1)): face(p, [(x, y, z) for x, z in P], cor, (0, d, 0))
        cx = sum(a for a, _ in P) / len(P); cz = sum(c for _, c in P) / len(P)
        for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
            n = (z1 - z0, 0, x0 - x1); n = n if n[0] * ((x0 + x1) / 2 - cx) + n[2] * ((z0 + z1) / 2 - cz) > 0 else (-n[0], 0, -n[2]); face(p, [(x0, -.03, z0), (x1, -.03, z1), (x1, .03, z1), (x0, .03, z0)], cor, n)
    z = H1; chapa([(-.22, z), (-.12, z), (-.05, z + .42), (-.17, z + .46)]); chapa([(.02, z), (.12, z), (.10, z + .42), (-.03, z + .45)]); chapa([(-.20, z + .46), (.12, z + .40), (.14, z + .86), (-.12, z + .92)]); chapa([(.02 + .14 * math.cos(i * math.tau / 18), z + 1.09 + .14 * math.sin(i * math.tau / 18)) for i in range(18)])
    chapa([(-.12, z + .90), (-.02, z + .84), (-.10, z + .46), (-.20, z + .50)]); chapa([(.10, z + .86), (.12, z + .72), (.62, z + .54), (.64, z + .60)]); chapa([(.62 + .19 * math.cos(i * math.tau / 16) * .94 + .15, z + .51 + .085 * math.sin(i * math.tau / 16) - .06 * math.cos(i * math.tau / 16)) for i in range(16)])
    capim(v, g, [(g.uniform(-.9, .9), g.uniform(-.9, .7)) for _ in range(0)])
    entrega("saldanha", {"pedra": p}, "Homenagem ao C. R. Saldanha da Gama", [3784., 6692.8], 0., 360, 8, slug="cr-saldanha-da-gama", spawn={"pos_local": [-3.2, 0], "park_local": [0, 16], "foto_iso_local": [6, 6]})


def aristides_bastos_machado():
    """Pedra bruta com placa de metal, em homenagem ao prefeito que fez os jardins da praia."""
    p = Malha(); pedra_bruta(p, 0, 0, 1.45, .74, .52, "#6d6a68", 56, .05); prisma_poli(p, roda(.62, 14), -.05, .04, "#6b5d42", "#6b5d42")
    tex_placa("nm-aristides", ["OBRA BONITA QUE A CULTURA", "E A SENSIBILIDADE CRIARAM", "AO INSIGNE SANTISTA", "ARISTIDES BASTOS MACHADO", "CRIADOR DESTES JARDINS"], 256, 190, fundo=(176, 180, 182), cor=(70, 74, 78), tam=17); cubo(p, -.225, .225, .20, .335, .62, 1.0, "#9da1a3", "#c3c7c9"); painel((-.215, .335), (.215, .335), .63, .99, "nm_aristides", off=.008); circ(0, 0, .5)
    entrega("aristides", {"pedra": p}, "Aristides Bastos Machado", [917., 4386.], 191., 160, 6, slug="aristides-bastos-machado", spawn={"foto_frente_local": [-.8, 3.2], "foto_frente_altura": 1.4, "pos_local": [1.8, 2.6]})


def paulo_viriato():
    """Paulo Viriato Corrêa da Costa: busto sobre pórtico de concreto de pernas curvas, com a placa pendurada."""
    g = random.Random(59); b, p, v = Malha(), Malha(), Malha(); C, CC = "#cfc096", "#ddcfa8"
    for s in (-1, 1):
        L = [(.50, 0), (.56, .5), (.66, .95), (.80, 1.28), (.93, 1.45)]; E = .17
        for (x0, z0), (x1, z1) in zip(L, L[1:]):
            q = lambda x, z, e, y: (s * (x + e), y, z)
            for y, d in ((-.2, -1), (.2, 1)): face(p, [q(x0, z0, -E / 2, y), q(x0, z0, E / 2, y), q(x1, z1, E / 2, y), q(x1, z1, -E / 2, y)], C, (0, d, 0))
            for e, d in ((-E / 2, -1), (E / 2, 1)): face(p, [q(x0, z0, e, -.2), q(x0, z0, e, .2), q(x1, z1, e, .2), q(x1, z1, e, -.2)], C, (d * s, 0, -.3 * d))
        for y in (-.29, .29): tronco(p, (s * .92, y, 1.58), (s * .92, y * 1.05, 1.58), .07, .05, "#b9a87c", 12)
    cubo(p, -1.05, 1.05, -.28, .28, 1.45, 1.70, C, CC); cubo(p, -.52, .52, .10, .17, .78, 1.45, CC); cubo(p, -.42, .42, -.26, .26, 1.70, 1.84, "#3a342c", "#4a4338")
    tex_placa("nm-viriato", ["PRAÇA", "PAULO VIRIATO CORRÊA DA COSTA", "HOMENAGEM DA PREFEITURA", "MUNICIPAL DE SANTOS"], 320, 176, fundo=(96, 74, 42), cor=(214, 188, 128), tam=20); painel((-.47, .17), (.47, .17), .84, 1.38, "nm_viriato", off=.01)
    busto(b, 0, 0, 1.84, 0, 1.12, "#6a4c2c", cabelo="#5a4026", calvo=True)
    prisma_poli(p, roda(2.1, 24), -.08, .05, "#5d4b36", "#665339"); [folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.3, .55), 10, g.choice((RELVA, ("#8a3b2c", "#a5533a", "#6f7d32")))) for r, a in ((g.uniform(.4, 1.95), g.uniform(0, math.tau)) for _ in range(80))]; ret(-1.0, 1.0, -.3, .3)
    entrega("viriato", {"bronze": b, "pedra": p, "plantas": v}, "Paulo Viriato Corrêa da Costa", [1599.5, 4643.], 204., slug="paulo-viriato-correa-da-costa")


LUGARES = {"paulo-goncalves": paulo_goncalves, "rafael-tobias-de-aguiar": rafael_tobias, "cruzeiro-do-aquario": cruzeiro_do_aquario, "padrao-dom-henrique": padrao_dom_henrique, "atleta-nautico-santista": atleta_nautico, "padre-anchieta-orla": padre_anchieta, "o-pescador": o_pescador, "cr-saldanha-da-gama": saldanha_da_gama, "aristides-bastos-machado": aristides_bastos_machado, "paulo-viriato-correa-da-costa": paulo_viriato}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
