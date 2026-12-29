"""Lote 23: Praça dos Andradas, Vila Mathias, Marapé, Gonzaga, Santa Casa e Orquidário do índice do Novo Milênio.

Uso: python3 lugares_lote23.py [slug ...]; depois python3 compilar_marcos.py.
"""
from __future__ import annotations

import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

from esculpir import bola, osso
from estatuas import braco, busto, perna, pregas, tronco_corpo
from lugares_lote1 import circ, malha, painel, ret, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, prisma_poli
from lugares_lote3 import grava, texto
from lugares_lote4 import cabeca
from lugares_lote10 import face
from lugares_lote19 import banco_praca, canteiro, faixa, frusto, tex_pedra, tex_placa
from lugares_lote20 import extrude_x, figura, pedra_bruta, roda
from lugares_lote21 import RELVA, capim, entrega
from lugares_lote22 import chapa, cica, cristo, curva, engrenagem, fita, jato
from malha_util import Malha

GRAMA, GRAMA2 = "#7d8a45", "#8f9b50"
VERMELHAS = ("#a02a4a", "#c03a5c", "#6f2036")


def placa(p, nome, linhas, x0, x1, y, z0, z1, fundo=(48, 44, 38), cor=(206, 184, 130), tam=18, off=.012):
    """Placa com texto na face da frente (+Y) de um pedestal, com a espessura do bronze."""
    w = 224; tex_placa("nm-" + nome, linhas, w, max(48, round(w * (z1 - z0) / (x1 - x0))), fundo=fundo, cor=cor, tam=tam)
    cubo(p, x0 - .02, x1 + .02, y - .03, y + .02, z0 - .02, z1 + .02, "#%02x%02x%02x" % tuple(int(v * .8) for v in fundo)); painel((x0, y + .02), (x1, y + .02), z0, z1, "nm_" + nome.replace("-", "_"), off=off)


def tex_silhar(nome):
    """Pedra aparelhada em fiadas irregulares, com junta clara."""
    g = random.Random(4); im = Image.new("RGB", (128, 128), (150, 146, 134)); d = ImageDraw.Draw(im)
    for i in range(5):
        x = -g.randrange(20)
        while x < 128: w = g.randrange(28, 50); c = g.randrange(84, 124); d.rectangle((x + 1, i * 25.6 + 1, x + w - 1, i * 25.6 + 23), fill=(c + 6, c, c - 14)); x += w + 1
    grava(im, nome)


def tex_seixo(nome):
    """Seixos rolados presos no cimento."""
    g = random.Random(5); im = Image.new("RGB", (128, 128), (112, 104, 96)); d = ImageDraw.Draw(im)
    for _ in range(620): x, y, r = g.randrange(128), g.randrange(128), g.uniform(1.5, 3.4); c = g.choice(((168, 150, 136), (128, 104, 92), (196, 186, 172), (96, 84, 80))); [d.ellipse((x + a - r, y + b - r * .8, x + a + r, y + b + r * .8), fill=c) for a in (-128, 0, 128) for b in (-128, 0, 128)]
    grava(im, nome)


def gramado(p, r, h=.06): prisma_poli(p, roda(r, 32), -.12, h, GRAMA, GRAMA2)


def esfera(m, x, y, z, r, cor, n=9):
    o = Malha(); o.loft([(z - r * math.cos(i * math.pi / n), max(.004, r * math.sin(i * math.pi / n)), max(.004, r * math.sin(i * math.pi / n))) for i in range(n + 1)], cor); junta(m, o, x, y, 0, 0)


def arco_c(p, x=0, y=0, giro=0, esc=1., cor="#aaa79c"):
    """Placa de concreto dobrada em C: pousa no chão, sobe em curva e avança por cima."""
    P = curva((1.55, .12), (.55, .10), (-.35, .28), (-.92, .90), (-.95, 1.60), (-.52, 2.20), (.22, 2.50), n=8); fita(p, [(a * esc, b * esc) for a, b in P], .95 * esc, .20 * esc, cor, x, y, 0, giro, borda="#98958a")


# ------------------------------------------------------------------ Praça dos Andradas
def getulio():
    """Getúlio Vargas: busto de camisa e lenço sobre pedra bruta."""
    g = random.Random(13); b, p, v = Malha(), Malha(), Malha(); P = "#6e685c"; pedra_bruta(p, 0, 0, 1.95, .92, .80, P, 13, .06); cubo(p, -.36, .36, -.30, .30, 1.5, 1.88, "#7a7467")
    placa(p, "getulio", ["PRESIDENTE", "GETÚLIO DORNELLES VARGAS", "DEU O SEU SANGUE PARA", "QUE NÃO MAIS CORRESSE", "O SANGUE DO POVO"], -.30, .30, .44, .95, 1.35, tam=15)
    busto(b, 0, 0, 1.86, 0, 1.12, "#5a5850", cabelo="#45433c", traje="blusa", extra=[osso((-.10, .16, .58), (.0, .20, .50), .045, .035, "#4a4840", k=.01), osso((.10, .16, .58), (.0, .20, .50), .045, .035, "#4a4840", k=.01), osso((0, .205, .50), (-.06, .22, .36), .03, .045, "#4a4840", k=.01), osso((0, .205, .50), (.05, .22, .38), .03, .04, "#4a4840", k=.01)])
    capim(v, g, [(r * math.cos(a), r * math.sin(a)) for r, a in ((g.uniform(.6, .9), g.uniform(0, math.tau)) for _ in range(14))], (.15, .3), 8); ret(-.45, .45, -.4, .4)
    entrega("getulio", {"bronze": b, "pedra": p, "plantas": v}, "Getúlio Vargas (Praça dos Andradas)", [809., 465.], 180., slug="getulio-vargas", spawn={"pos_local": [1.4, 2.2]})


def molecadinha():
    """Oito crianças de chapa de aço enferrujada, de mãos dadas numa roda, sobre mosaico português."""
    p, q = Malha(), Malha(); F, L = "#5a3426", "#432519"; prisma_poli(q, roda(4.2, 40), -.12, .05, "#c9c4b8", "#d6d1c5"); q.salvar("moleca_piso"); tex_pedra("nm-r-mosaico-claro", (222, 216, 202), 8); malha("moleca_piso", tex="nm_r_mosaico_claro", escala_uv=-1.6)
    cab = [(.13 * math.cos(math.radians(a)), 1.36 + .15 * math.sin(math.radians(a))) for a in range(-60, 241, 25)]
    menino = [(-.05, 1.20), (-.24, 1.16), (-.24, .62), (-.27, .30), (-.20, .30), (-.18, .05), (-.26, .0), (-.06, .0), (-.05, .42), (.05, .42), (.06, .0), (.26, .0), (.18, .05), (.20, .30), (.27, .30), (.24, .62), (.24, 1.16), (.05, 1.20)]
    menina = [(-.05, 1.20), (-.20, 1.16), (-.16, .82), (-.36, .34), (-.16, .34), (-.15, .05), (-.24, .0), (-.05, .0), (-.04, .34), (.04, .34), (.05, .0), (.24, .0), (.15, .05), (.16, .34), (.36, .34), (.16, .82), (.20, 1.16), (.05, 1.20)]
    R = 1.55; N = 8
    for i in range(N):
        a = i * 360 / N + 12; t = math.radians(a); x, y = R * math.sin(-t), R * math.cos(t); corpo = menino if i % 2 else menina; e = .94 + .04 * (i * 5 % 4)
        chapa(p, [(u * e, z * e) for u, z in corpo][::-1], -.015, .015, F, L, x, y, .05, a); chapa(p, [(u * e, z * e) for u, z in cab], -.015, .015, F, L, x, y, .05, a)
        if i % 2 == 0:
            for s in (-1, 1): chapa(p, [(s * .10 * e, 1.44 * e), (s * .24 * e, 1.30 * e), (s * .10 * e, 1.34 * e)][::s], -.014, .014, F, L, x, y, .05, a)
        c = math.radians((i + 1) * 360 / N + 12); x2, y2 = R * math.sin(-c), R * math.cos(c); dx, dy = x2 - x, y2 - y; D = math.hypot(dx, dy); u = (dx / D, dy / D)
        o = Malha(); cubo(o, .18, D - .18, -.014, .014, 1.03, 1.13, F); junta(p, o, x, y, .05, math.degrees(math.atan2(dy, dx)))
        circ(x, y, .3)
    circ(0, 0, 1.4); entrega("moleca", {"aco": p}, "Molecadinha (Praça dos Andradas)", [796., 467.], 107., 280, 8, slug="molecadinha", spawn={"pos_local": [2.6, 3.4], "foto_frente_local": [-1, 6]})


# ------------------------------------------------------------------ hermas simples
def herma(nome, slug, titulo, centro, giro, linhas, base, h, cor_pedra, topo=None, piso=None, bronze="#4d4a44", cabelo="#3b3833", esc=1.05, placa_z=None, afina=.92, raio=0, degrau=True, **k):
    """Herma: pedestal de pedra de meia largura base, altura h, com placa e busto."""
    b, p = Malha(), Malha(); w, f = base; t = topo or cor_pedra
    if raio: gramado(p, raio)
    if degrau: cubo(p, -w - .16, w + .16, -f - .16, f + .16, -.05, .14, t, t)
    frusto(p, (w, f, .1), (w * afina, f * afina, h), cor_pedra); cubo(p, -w * afina - .05, w * afina + .05, -f * afina - .05, f * afina + .05, h, h + .08, t)
    z = placa_z or h * .62; fy = lambda q: f - f * (1 - afina) * (q - .1) / (h - .1); placa(p, nome, linhas, -w * .74, w * .74, fy(z) + .015, z, z + w * .9)
    busto(b, 0, 0, h + .08, 0, esc, bronze, cabelo=cabelo, **k); ret(-w - .1, w + .1, -f - .1, f + .1)
    entrega(nome, {"bronze": b, "pedra": p}, titulo, centro, giro, slug=slug, spawn={"pos_local": [1.5, 2.2]})


def zamenhof(): herma("zamenhof", "zamenhof", "Ludovic L. Zamenhof (Praça João Barbalho)", [-198., 3911.], 270., ["L. L. ZAMENHOF", "CRIADOR DO ESPERANTO", "17-7-1977"], (.34, .32), 1.95, "#6f6e6b", "#5d5c59", bronze="#2f3131", cabelo="#262827", afina=.98, barba=True, bigode=True, oculos=True, calvo=True, degrau=False)
def barbalho(): herma("barbalho", "joao-barbalho", "João Barbalho (Praça João Barbalho)", [-200., 3893.], 270., ["JOÃO BARBALHO", "1977"], (.40, .36), 1.75, "#8d8981", "#a29d93", cabelo="#3a3934", afina=.97, bigode=True, barba=True)
def puech(): herma("puech", "luiz-de-rezende-puech", "Professor Luiz de Rezende Puech (Santa Casa)", W(-37.6, 32), -75.08, ["PROF. LUIZ DE REZENDE PUECH", "HOMENAGEM AO GRANDE", "MESTRE DA ORTOPEDIA", "BRASILEIRA"], (.40, .36), 1.75, "#5d5f5b", "#6d6f6a", bronze="#7d543a", cabelo="#644128", afina=.84)
def gasgon(): herma("gasgon", "paulo-fernandes-gasgon", "Paulo Fernandes Gasgon", [-141., 2213.], 147., ["PAULO FERNANDES GASGON", "NASCEU EM DESCALVADO", "A 4 DE OUTUBRO DE 1891"], (.36, .20), 1.95, "#b3ad98", "#bdb7a3", bronze="#5b5954", cabelo="#46443f", afina=1., placa_z=.95, oculos=True, calvo=True, degrau=False)


def julio_conceicao():
    """Entrada do Orquidário: busto de bronze polido sobre bloco de granito marrom e pilar claro, num canteiro redondo."""
    g = random.Random(20); b, p, v = Malha(), Malha(), Malha(); prisma_poli(p, roda(1.75, 32), -.1, .28, "#7f9a86", "#8fae96"); prisma_poli(p, roda(1.58, 32), .28, .30, "#4d5b30", "#56663a")
    frusto(p, (.30, .28, .25), (.44, .40, 1.75), "#a9a9a5"); cubo(p, -.55, .55, -.46, .46, 1.75, 2.18, "#5a4438", "#69503f"); placa(p, "julio", ["A", "JÚLIO CONCEIÇÃO", "HOMENAGEM DA", "CIDADE DE SANTOS"], -.27, .27, .47, 1.80, 2.13, tam=20)
    busto(b, 0, 0, 2.18, 0, 1.12, "#a5886c", cabelo="#7d644c", brilho=.4)
    for _ in range(90): a, r = g.uniform(0, math.tau), g.uniform(.45, 1.42); folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.62, .95), 12, ("#a9bf3a", "#c3d552", "#7f9a2c"))
    circ(0, 0, 1.75); entrega("julio", {"bronze": b, "pedra": p, "plantas": v}, "Júlio Conceição (Orquidário)", [-874., 3838.], 270., slug="julio-conceicao", spawn={"pos_local": [1.6, 3.2], "foto_frente_local": [-1, 5.5]})


def ninfa_orquidario():
    """Ninfa branca com a ânfora jorrando na cabeça, tanque de pedra e pérgula de pilares de pedra em frente."""
    g = random.Random(21); b, p, v, a = (Malha() for _ in range(4)); B, S = "#dfe3e6", "#b9bfc4"
    tanque = [(-1.9, -1.2), (-1.1, -1.8), (1.1, -1.8), (1.9, -1.2), (1.9, 1.0), (1.1, 1.6), (-1.1, 1.6), (-1.9, 1.0)]; q = Malha(); tex_seixo("nm-r-seixo")
    for u, w in zip(tanque, tanque[1:] + tanque[:1]): dx, dy = w[0] - u[0], w[1] - u[1]; L = math.hypot(dx, dy); o = Malha(); cubo(o, -.08, L + .08, -.12, .12, -.05, .55, "#ffffff"); junta(q, o, u[0], u[1], 0, math.degrees(math.atan2(dy, dx)))
    q.salvar("ninfaorq_tanque"); malha("ninfaorq_tanque", tex="nm_r_seixo", escala_uv=.9); prisma_poli(a, tanque, 0, .42, "#5f8a80", "#7fa69a"); cubo(p, -.42, .42, -.42, .42, 0, .78, "#d5d8d8", "#e1e4e4")
    ninfa = tronco_corpo(.96, B, True) + perna((-.09, 0, .92), (-.13, .30, .60), (-.12, .08, .14), 0, 1., B) + perna((.09, 0, .92), (.10, .24, .56), (.12, .02, .10), 0, 1., B) + braco((-.18, 0, 1.43), (-.36, .06, 1.66), (-.15, .02, 1.92), .95, B) + braco((.18, 0, 1.43), (.36, .06, 1.66), (.15, .02, 1.92), .95, B) + [bola((0, .0, 2.02), (.13, .13, .17), B, k=.02), osso((0, 0, 2.14), (0, 0, 2.28), .05, .075, B, k=.02), osso((0, -.09, 1.70), (0, -.12, 1.42), .09, .06, S, k=.02)] + cabeca((0, .02, 1.665), (12, 0, 0), False, S)
    figura(b, ninfa, 0, 0, .70, 0, 1.12, B, 0, .034); jato(a, 0, 0, 3.2, 1.7, .08); [jato(a, .2 * math.cos(t), .2 * math.sin(t), 2.0, 1.0, .03) for t in (.6, 2.4, 4.2)]
    # Pérgula: dois renques de pilares de pedra com ripado por cima.
    q = Malha(); tex_silhar("nm-r-pilar"); prisma_poli(p, [(-1.7, 3.0), (1.7, 3.0), (1.7, 20.5), (-1.7, 20.5)], -.1, .05, "#8d8a82", "#9a968c")
    for i in range(6):
        y = 7 + i * 2.6
        for s in (-1, 1): cubo(q, s * 1.95 - .28, s * 1.95 + .28, y - .28, y + .28, 0, 2.7, "#ffffff"); ret(s * 1.95 - .28, s * 1.95 + .28, y - .28, y + .28)
    q.salvar("ninfaorq_pilar"); malha("ninfaorq_pilar", tex="nm_r_pilar", escala_uv=.8)
    for s in (-1, 1): cubo(p, s * 1.95 - .10, s * 1.95 + .10, 6.4, 20.6, 2.7, 2.92, "#9aa79a")
    for i in range(36): y = 6.5 + i * .4; cubo(p, -2.5, 2.5, y - .04, y + .04, 2.92, 3.02, "#b7c3b4")
    for _ in range(46): s = g.choice((-1, 1)); folhagem_baixa(v, s * g.uniform(2.2, 3.2), g.uniform(2.4, 5.4), g, g.uniform(.6, 1.0), 14, ("#7fa35a", "#a9c084", "#5c8440"))
    for t in range(16): u = math.radians(160 + t * 220 / 15); cica(v, 3.6 * math.cos(u) * 1.1, 3.3 * math.sin(u), .12 + g.uniform(0, .35), g, g.uniform(1.0, 1.5), ("#3a6b2a", "#4b8236", "#2d5522"))
    ret(-1.9, 1.9, -1.8, 1.6)
    entrega("ninfaorq", {"marmore": b, "pedra": p, "agua": a, "plantas": v}, "Ninfa do Orquidário", [-927., 3848.], 270., 220, 24, slug="ninfa-do-orquidario", spawn={"pos_local": [.4, 4.6], "foto_frente_local": [0, 7], "foto_iso_local": [8, 12], "foto_iso_altura": 6})


def portinari():
    """A infância de Portinari: menino de bronze empinando pipa sobre pedestal de blocos de concreto."""
    g = random.Random(22); b, p, v = Malha(), Malha(), Malha(); B, C = "#3c3f3d", "#2b2d2b"; gramado(p, 2.6); cubo(p, -.62, .62, -.62, .62, 0, 1.55, "#a2a4a2", "#b0b2b0")
    for z in (.39, .78, 1.17): cubo(p, -.625, .625, -.625, .625, z - .008, z + .008, "#86888a")
    placa(p, "portinari-a", ["PRAÇA", "CÂNDIDO PORTINARI", "REFORMAR A PRAÇA", "SIGNIFICA DEVOLVER", "À POPULAÇÃO DO MARAPÉ", "UM ESPAÇO DE LAZER"], -.24, .24, .62, .30, .92, (46, 48, 58), (214, 190, 120), 15); placa(p, "portinari-b", ["INFÂNCIA DE", "PORTINARI"], -.18, .18, .62, 1.06, 1.36, (196, 172, 104), (70, 56, 30), 26)
    # Menino descalço, de calção, corpo inclinado para trás e braço direito no alto.
    m = tronco_corpo(.92, B) + perna((-.09, 0, .92), (-.13, .10, .50), (-.16, -.04, .08), -12, .95, B) + perna((.09, 0, .92), (.14, .02, .50), (.19, -.12, .08), 14, .95, B) + [osso((-.09, 0, .95), (-.13, .08, .56), .115, .125, C, k=.02), osso((.09, 0, .95), (.14, .02, .56), .115, .125, C, k=.02)] + braco((.17, 0, 1.43), (.40, .12, 1.58), (.66, .26, 1.74), .92, B) + braco((-.17, 0, 1.43), (-.36, -.04, 1.22), (-.44, .12, .98), .92, B) + cabeca((0, .02, 1.665), (-14, 0, -18), False, C)
    figura(b, m, 0, 0, 1.55, 0, 1.0, B, 0, .034)
    tronco(b, (.68, .27, 3.32), (1.95, .60, 4.20), .012, .010, C, 6); o = Malha(); chapa(o, [(0, -.30), (.26, 0), (0, .30), (-.26, 0)], -.012, .012, B, C); junta(b, o, 2.05, .62, 4.32, 20)
    T = curva((2.05, 4.02), (2.35, 3.80), (2.28, 3.55), (2.62, 3.36), (2.58, 3.10), n=4)
    for u, w in zip(T, T[1:]): tronco(b, (u[0], .62, u[1]), (w[0], .62, w[1]), .012, .012, C, 5)
    for x, z in ((2.35, 3.80), (2.28, 3.55), (2.62, 3.36)): o = Malha(); chapa(o, [(-.09, -.05), (.09, .05), (.09, -.05), (-.09, .05)][:3], -.01, .01, B, C); junta(b, o, x, .62, z, 0)
    capim(v, g, [(r * math.cos(a), r * math.sin(a)) for r, a in ((g.uniform(1.0, 2.4), g.uniform(0, math.tau)) for _ in range(30))], (.15, .35), 8); ret(-.65, .65, -.65, .65)
    entrega("portinari", {"bronze": b, "pedra": p, "plantas": v}, "A infância de Portinari", [-523., 3389.], 147., 300, 8, slug="infancia-de-portinari", spawn={"pos_local": [-1.4, 3.2], "foto_frente_local": [-.5, 6], "foto_frente_altura": 2})


def melvin_jones():
    """Marco do Lions: obelisco de concreto de três faces, com medalhão e placa em cada uma."""
    p = Malha(); C = "#a9a48f"; R0, R1, H = .92, .46, 3.7; T = lambda r, z: [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z) for a in (30, 150, 270)]; A, B = T(R0, 0), T(R1, H); B = [(x, y, z + d) for (x, y, z), d in zip(B, (.0, .22, .10))]
    gramado(p, 2.3); [face(p, [A[i], A[(i + 1) % 3], B[(i + 1) % 3], B[i]], C, (math.cos(math.radians(90 + 120 * i)), math.sin(math.radians(90 + 120 * i)), .1)) for i in range(3)]; face(p, B, "#b7b29e", (0, 0, 1))
    for i in range(3):
        o = Malha(); ap = R0 / 2; y = lambda z: ap - (R0 - R1) / 2 * z / H; t = math.degrees(math.atan2((R0 - R1) / 2, H)); q = Malha(); cubo(q, -.24, .24, 0, .035, 1.35, 1.90, "#2f3231", "#3b3e3c"); cubo(q, -.16, .16, 0, .03, 2.72, 2.92, "#3b3a34"); chapa(q, roda(.21, 20), 0, .045, "#4b4436", "#5e5542", z=2.36); chapa(q, roda(.12, 16), 0, .06, "#6a604a", "#6a604a", z=2.36)
        q.v = [(x, w + y(z) - .004, z) for x, w, z in q.v]; junta(p, q, 0, 0, 0, 120 * i)
    circ(0, 0, .8); entrega("melvin", {"pedra": p}, "Melvin Jones (Lions)", [599.5, 3866.], 200., slug="melvin-jones", spawn={"pos_local": [1.4, 2.8], "foto_frente_local": [-1, 6]})


def soroptimista():
    """Marco Soroptimista: três lâminas claras com pontas em bisel num canteiro de bromélias, com o bloco da placa."""
    g = random.Random(16); p, v = Malha(), Malha(); C, D = "#b9bcb4", "#a7aaa2"
    prisma_poli(p, [(1.7 * math.cos(a) + .4 * math.sin(2 * a), 1.0 * math.sin(a)) for a in (i * math.tau / 24 for i in range(24))], -.1, .07, "#5a4632", "#66503a")
    for i, (x, h) in enumerate(((-.48, 2.35), (0, 2.75), (.48, 2.30))):
        chapa(p, [(-.17, 0), (.17, 0), (.17, h), (-.17, h + .30)], -.07, .07, C, D, x, -.2, 0); chapa(p, roda(.11, 18), 0, .03, "#7f93ad", "#8da0b8", x, -.135, h - .42)
    extrude_x(p, [(.72, 0), (1.32, 0), (1.32, .22), (.80, .55), (.72, .5)], -1.75, -1.05, "#bdb9ab")
    for _ in range(46): a = g.uniform(0, math.tau); r = g.uniform(.3, .92); folhagem_baixa(v, 1.6 * r * math.cos(a) + .2, .95 * r * math.sin(a), g, g.uniform(.3, .6), 11, g.choice((RELVA, RELVA, VERMELHAS)))
    ret(-.75, .75, -.35, .0); ret(-1.75, -1.05, .72, 1.32); entrega("soropt", {"pedra": p, "plantas": v}, "Marco Soroptimista", [1304., 2962.], 180., slug="marco-soroptimista", spawn={"pos_local": [1.6, 3.2]})


def rotary_oeste():
    """Marco do Rotary Santos-Oeste: cilindro de concreto partido por uma lâmina, com a roda e o bloco da placa."""
    p = Malha(); C, D = "#bcb79f", "#a9a48c"; N = 26; r = .56; A = [math.radians(8 + i * 336 / N) for i in range(N + 1)]; gramado(p, 2.6, .04)
    for a, c in zip(A, A[1:]):
        m = (a + c) / 2; q = lambda k, t, z: (k * math.cos(t), k * math.sin(t), z); h = lambda t: 3.05 + .28 * math.cos(t)
        face(p, [q(r, a, 0), q(r, c, 0), q(r, c, h(c)), q(r, a, h(a))], C, (math.cos(m), math.sin(m), 0)); face(p, [q(r - .1, a, 0), q(r - .1, c, 0), q(r - .1, c, h(c)), q(r - .1, a, h(a))], D, (-math.cos(m), -math.sin(m), 0)); face(p, [q(r, a, h(a)), q(r, c, h(c)), q(r - .1, c, h(c)), q(r - .1, a, h(a))], C, (0, 0, 1))
    cubo(p, .60, .74, -.34, .34, 0, 2.55, C, "#c9c4ad"); engrenagem(p, 0, .54, 1.75, .22, "#4c4b46"); chapa(p, roda(.2, 20), -.55, -.50, "#6b6a63", "#6b6a63", z=1.75)
    extrude_x(p, [(.95, 0), (1.75, 0), (1.62, .35), (1.08, 1.0), (.95, 1.0)], 1.05, 2.0, "#aaa594"); tex_placa("nm-roeste", ["ROTARY CLUB DE", "SANTOS - OESTE", "FUNDADO EM 23-06-1972"][:2], 224, 128, fundo=(206, 210, 212), cor=(60, 70, 96), tam=26)
    o = lambda x, k: (x, 1.62 + (1.08 - 1.62) * k + .016, .35 + .65 * k + .014); face(p, [o(1.17, .25), o(1.88, .25), o(1.88, .80), o(1.17, .80)], "#d3d7d9", (0, .77, .64))
    for i, w in enumerate((.5, .62)): z = .42 + .17 * i; face(p, [(1.52 - w / 2, *o(0, z)[1:]), (1.52 + w / 2, *o(0, z)[1:]), (1.52 + w / 2, *o(0, z + .05)[1:]), (1.52 - w / 2, *o(0, z + .05)[1:])], "#44506e", (0, .77, .64)) if False else None
    circ(0, 0, .62); ret(1.05, 2.0, .95, 1.75); entrega("roeste", {"pedra": p}, "Marco do Rotary Club Santos-Oeste", [1327., 2970.], 0., slug="rotary-santos-oeste", spawn={"pos_local": [-1.2, 3.2], "foto_frente_local": [1.5, 6]})


def oswaldo_paulino():
    """Busto em mesa de concreto: tampo largo, painel com a placa e dois pés, num canteiro baixo."""
    g = random.Random(108); b, p, v = Malha(), Malha(), Malha(); C, D = "#b3b1a6", "#c2c0b5"; prisma_poli(p, [(1.9 * math.cos(a), 1.1 * math.sin(a)) for a in (i * math.tau / 28 for i in range(28))], -.1, .08, "#4a3a2c", "#554433")
    for s in (-1, 1): cubo(p, s * .52 - .10, s * .52 + .10, -.16, .16, 0, .8, C)
    frusto(p, (.62, .20, .55), (.70, .24, 1.42), C); cubo(p, -.98, .98, -.34, .34, 1.42, 1.66, C, D); placa(p, "paulino", ["Prefeitura Municipal de Santos", "PRAÇA DR.", "OSWALDO PAULINO", "13 de fevereiro de 2009"], -.42, .42, .225, .78, 1.34, (222, 222, 220), (52, 52, 54), 19, off=.03)
    busto(b, 0, 0, 1.66, 0, 1.12, "#7b6552", cabelo="#665241")
    for _ in range(80): a, r = g.uniform(0, math.tau), g.uniform(.2, .95); x, y = 1.75 * r * math.cos(a), .98 * r * math.sin(a); abs(y) > .3 and folhagem_baixa(v, x, y, g, g.uniform(.22, .4), 10, ("#3d5c2c", "#527538", "#6d5538"))
    ret(-1., 1., -.35, .35); entrega("paulino", {"bronze": b, "pedra": p, "plantas": v}, "Doutor Oswaldo Paulino", [1260., 2965.], 270., slug="oswaldo-paulino", spawn={"pos_local": [1.4, 2.9]})


def andre_de_fazio():
    """Praça André de Fazio: mandala de mosaico português com canteiro redondo e bancos de concreto."""
    g = random.Random(109); p, v = Malha(), Malha(); q = Malha(); K = "#3c3a37"; prisma_poli(q, roda(7.0, 44), -.12, .05, "#d6d1c5", "#d6d1c5"); q.salvar("fazio_piso"); tex_pedra("nm-r-mosaico-claro", (222, 216, 202), 8); malha("fazio_piso", tex="nm_r_mosaico_claro", escala_uv=-1.6)
    for r, w in ((6.7, .16), (5.2, .12), (3.1, .16), (2.75, .10)): P = roda(r, 44); faixa(p, P + P[:1], w, .056, K)
    for i in range(12): a = i * math.tau / 12; P = [((5.2 - 2.0 * t) * math.cos(a + .52 * t), (5.2 - 2.0 * t) * math.sin(a + .52 * t)) for t in (k / 8 for k in range(9))]; faixa(p, P, .11, .057, K); P = [((5.2 - 2.0 * t) * math.cos(a - .52 * t), (5.2 - 2.0 * t) * math.sin(a - .52 * t)) for t in (k / 8 for k in range(9))]; faixa(p, P, .11, .058, K)
    prisma_poli(p, roda(1.9, 32), 0, .42, "#2c2c2d", "#3a3a3b"); prisma_poli(p, roda(1.5, 28), .42, .46, "#4b5a2e", "#4b5a2e")
    tronco(p, (0, 0, .4), (0, 0, 5.2), .07, .05, "#d4d6d3", 10); [cubo(p, -.75 if s < 0 else .15, -.15 if s < 0 else .75, -.12, .12, 5.12, 5.24, "#dfe1de") for s in (-1, 1)]; cubo(p, -.2, .2, -.03, .03, 5.14, 5.20, "#d4d6d3")
    for _ in range(60): a, r = g.uniform(0, math.tau), g.uniform(.25, 1.35); folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.75, 1.15), 12, RELVA)
    for i in range(4):
        a = 45 + i * 90; t = math.radians(a); o = Malha()
        for k in range(5): cubo(o, -.95, .95, -.26 + k * .115, -.17 + k * .115, .42, .48, "#b7b2a4")
        for s in (-1, 1): cubo(o, s * .72 - .06, s * .72 + .06, -.26, .30, 0, .42, "#aaa597"); [chapa(o, roda(.12, 14), -.004, .004, "#3a3936", x=s * .72 + e * .064, y=.02, z=.21, giro=90) for e in (-1, 1)]
        x, y = 4.2 * math.cos(t), 4.2 * math.sin(t); junta(p, o, x, y, .05, a + 90); circ(x, y, .7)
    placa_base = Malha(); extrude_x(placa_base, [(1.98, 0), (2.4, 0), (2.4, .16), (1.98, .5)], -.36, .36, "#d9d6cc"); face(placa_base, [(-.30, 2.36, .215), (.30, 2.36, .215), (.30, 2.04, .475), (-.30, 2.04, .475)], "#8f9496", (0, .63, .78)); junta(p, placa_base, 0, 0, 0, 0)
    circ(0, 0, 1.9); entrega("fazio", {"pedra": p, "plantas": v}, "Praça André de Fazio", [-383., 2307.], 147., 300, 10, slug="andre-de-fazio", excluir_pontos=CASAS["fazio"], spawn={"pos_local": [1.2, 5.6], "foto_frente_local": [-1.5, 9], "foto_iso_local": [8, 10], "foto_iso_altura": 9})


def lucio_floro():
    """Cônego Lúcio Floro: busto de óculos em pedestal dobrado de concreto."""
    g = random.Random(112); b, p, v = Malha(), Malha(), Malha(); C = "#c9c6b4"; prisma_poli(p, roda(1.9, 28), -1.2, .12, GRAMA, GRAMA2)
    fita(p, [(.70, -.1), (.10, .55), (-.30, 1.05), (-.32, 1.45), (.02, 1.78)], .62, .30, C, giro=90, borda="#b9b6a4"); cubo(p, -.58, .58, -.36, .48, 1.74, 1.92, C, "#d6d3c2")
    busto(b, 0, .05, 1.92, 0, 1.12, "#8b7c63", cabelo="#6f634f", oculos=True, traje="batina", calvo=True, brilho=.35); o = Malha(); placa_ = [(-.22, .0, 0), (.22, .0, 0), (.22, 0, .34), (-.22, 0, .34)]
    face(p, [(-.20, .60, .175), (.20, .60, .175), (.20, .40, .405), (-.20, .40, .405)], "#4a463c", (0, .75, .65)); capim(v, g, [(g.uniform(-2, 2), g.uniform(-1.6, -.8)) for _ in range(14)], (.3, .6), 10)
    ret(-.5, .5, -.6, .7); entrega("floro", {"bronze": b, "pedra": p, "plantas": v}, "Cônego Lúcio Floro", [-1252.5, 3823.5], -18., slug="conego-lucio-floro", spawn={"pos_local": [1.4, 2.6]})


# ------------------------------------------------------------------ Vila Mathias
def rui_barbosa():
    """Rui Barbosa na Praça Belmiro Ribeiro: fuste alto de granito, águia de bronze com o livro de Haia e mosaico de ondas."""
    b, p = Malha(), Malha(); G, C = "#a09c93", "#aeaaa0"; q = Malha(); prisma_poli(q, roda(5.2, 40), -.12, .05, "#d6d1c5", "#d6d1c5"); q.salvar("rui_piso"); tex_pedra("nm-r-mosaico-claro", (222, 216, 202), 8); malha("rui_piso", tex="nm_r_mosaico_claro", escala_uv=-1.6)
    for k in range(-5, 6):
        P = [(x, k * .95 + .30 * math.sin(x * 1.75)) for x in (i * .25 for i in range(-20, 21))]; P = [u for u in P if math.hypot(*u) < 5.0]; len(P) > 2 and faixa(p, P, .34, .056, "#35332f")
    cubo(p, -1.15, 1.15, -1.0, 1.0, 0, .32, G, C); cubo(p, -.78, .78, -.68, .68, .32, .85, G, C); frusto(p, (.50, .46, .85), (.44, .40, 3.45), G); cubo(p, -.48, .48, -.44, .44, 3.45, 3.53, C)
    placa(p, "rui", ["A", "RUI BARBOSA", "SANTOS", "1849 - 1949"], -.32, .32, .42, 2.55, 3.05, (160, 156, 147), (66, 62, 54), 24)
    B, D = "#4b4a40", "#37372f"
    for s in (-1, 1): chapa(b, [(0, 0), (s * .22, .20), (s * .50, .28), (s * .46, .10), (s * .40, -.04), (s * .30, -.16), (s * .16, -.22), (0, -.20)][::s], -.05, 0, B, D, 0, .45, 2.12)
    esfera(b, 0, .50, 2.24, .07, D, 6); tronco(b, (0, .50, 1.84), (0, .50, 2.20), .06, .09, B, 10); cubo(b, -.20, .20, .44, .56, 1.62, 1.80, "#6b6655", "#7b7561"); tex_placa("nm-rui-haia", ["HAIA", "1907"], 128, 64, fundo=(112, 106, 88), cor=(40, 38, 32), tam=24); painel((-.18, .56), (.18, .56), 1.63, 1.79, "nm_rui_haia", off=.012)
    busto(b, 0, 0, 3.53, 0, 1.1, "#46453c", cabelo="#34332c", calvo=True, bigode=True); ret(-1.15, 1.15, -1., 1.); [banco_praca(p, 4.1 * math.sin(math.radians(a)), -4.1 * math.cos(math.radians(a)), a) for a in (-55, 55)]
    entrega("rui", {"bronze": b, "pedra": p}, "Rui Barbosa (Praça Belmiro Ribeiro)", [1008., 1421.], 0., 300, 9, slug="rui-barbosa", excluir_pontos=CASAS["belmiro"], spawn={"pos_local": [2.2, 3.6], "foto_frente_local": [-1.5, 7]})


def rotary_monte_serrat():
    """Marco do Rotary Monte Serrat: a encosta em pedra clara, o funicular riscado e o casario em granito escuro."""
    p = Malha(); q = Malha(); gramado(p, 3.0); tex_pedra("nm-r-granito-claro", (196, 196, 194), 40)
    M = [(-2.05, .1)] + [(2.05 * math.sin(t) * (1 if t > 0 else 1), .1 + 1.85 * math.cos(t) ** .75) for t in (math.radians(-88 + i * 8.8) for i in range(21))] + [(2.05, .1)]; M = [(x + .12 * (z / 1.9), z) for x, z in M]; chapa(q, M[::-1], -.14, .14, "#ffffff", "#e2e2e0"); q.salvar("rserrat_encosta"); malha("rserrat_encosta", tex="nm_r_granito_claro", escala_uv=1.1)
    S = [(-2.1, 0), (-2.1, .22), (-1.75, .22), (-1.75, .42), (-1.5, .42), (-1.5, .26), (-1.1, .26), (-1.1, .58), (-.82, .58), (-.82, .30), (-.35, .30), (-.35, .46), (-.08, .46), (-.08, .28), (.35, .28), (.35, .42), (.95, .42), (.95, .30), (1.3, .30), (1.3, .50), (1.55, .50), (1.55, .24), (2.1, .24), (2.1, 0)]; chapa(p, S, -.24, .20, "#34363a", "#44464a", y=.0)
    for d in (0, .10):
        P = curva((-.30 + d, .35), (.10 + d, .85), (.02 + d, 1.25), (.34 + d, 1.80), n=6)
        for u, w in zip(P, P[1:]): tronco(p, (u[0], .145, u[1]), (w[0], .145, w[1]), .014, .014, "#6f7072", 5)
    placa(p, "rserrat", ["ROTARY SANTOS", "MONTE SERRAT", "FUNDADO EM 28-06-1998"], .42, .88, .235, .40, .68, (176, 180, 176), (52, 54, 58), 20); engrenagem(p, -.72, 0, 1.92, .27, "#c79a34")
    ret(-2.1, 2.1, -.25, .28); entrega("rserrat", {"pedra": p}, "Marco do Rotary Monte Serrat", [993., 1429.5], 30., slug="rotary-monte-serrat", spawn={"pos_local": [1.8, 2.8], "foto_frente_local": [-1.5, 6]})


def mathias_costa():
    """Mathias Costa: busto sobre granito preto diante do gradil da antiga garagem de bondes."""
    g = random.Random(105); b, p, v = Malha(), Malha(), Malha(); K, L = "#26282b", "#34373b"; prisma_poli(p, [(-3.6, -1.6), (3.6, -1.6), (3.6, 1.2), (-3.6, 1.2)], -.12, .08, GRAMA, GRAMA2); cubo(p, -3.6, 3.6, 1.2, 1.36, -.1, .14, "#b5b0a4")
    cubo(p, -.42, .42, -.34, .34, 0, 1.85, K, L); placa(p, "mathias", ["PREFEITURA DE SANTOS", "HOMENAGEM AO", "EMPREENDEDOR", "MATHIAS CASIMIRO", "ALBERTO DA COSTA"], -.32, .32, .345, 1.22, 1.66, (30, 32, 34), (206, 172, 96), 17); busto(b, 0, 0, 1.85, 0, 1.08, "#77645a", cabelo="#5e4d45", bigode=True)
    for z in (.35, 1.75): cubo(p, -3.6, 3.6, -1.52, -1.48, z, z + .05, K)
    for i in range(49): x = -3.6 + i * .15; cubo(p, x - .012, x + .012, -1.512, -1.488, .08, 1.95 + (.08 if i % 2 else 0), K)
    for x in (-3.6, 0, 3.6): cubo(p, x - .06, x + .06, -1.56, -1.44, 0, 2.15, K); esfera(p, x, -1.5, 2.22, .08, K, 6)
    for i, c in enumerate((("#e9e9e6", "#26282b"), ("#2f8f4a", "#e8cf3a"), ("#dfe3e6", "#4a76b0"))):
        x = -.9 + i * .9; tronco(p, (x, -2.2, 0), (x, -2.2, 6.2), .045, .03, "#c9ccce", 8); circ(x, -2.2, .12); o = Malha(); fita(o, curva((0, 0), (.12, .05), (.24, -.04), (.36, .03), n=3), .9, .012, c[0], borda=c[1]); o.v = [(a, k, w) for a, w, k in o.v]; junta(p, o, x + .04, -2.2, 5.3, 0)
    [folhagem_baixa(v, g.uniform(-3.4, 3.4), g.uniform(-1.35, -.75), g, g.uniform(.6, 1.1), 13, g.choice((VERMELHAS, VERMELHAS, RELVA))) for _ in range(60)]; ret(-.45, .45, -.37, .37); ret(-3.6, 3.6, -1.58, -1.42)
    entrega("mathias", {"bronze": b, "pedra": p, "plantas": v}, "Mathias Costa, fundador da Vila Mathias", [976., 1383.], -32., slug="mathias-costa", spawn={"pos_local": [1.6, 2.6], "foto_frente_local": [-1.5, 5.5]})


def seicho_no_ie():
    """Coluna vermelha de quinas brancas com o emblema, no canteiro central da Avenida Ana Costa."""
    im = Image.new("RGB", (256, 256), (166, 38, 58)); d = ImageDraw.Draw(im)
    for i in range(32): a = i * math.tau / 32; x, y = 128 + 108 * math.cos(a), 128 + 108 * math.sin(a); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(206, 202, 196))
    d.ellipse((26, 26, 230, 230), fill=(206, 202, 196)); d.ellipse((38, 38, 218, 218), fill=(166, 38, 58)); d.ellipse((58, 58, 198, 198), fill=(206, 202, 196))
    d.polygon([(128 + (52 if i % 2 == 0 else 24) * math.cos(i * math.pi / 8), 128 + (52 if i % 2 == 0 else 24) * math.sin(i * math.pi / 8)) for i in range(16)], fill=(38, 104, 98)); grava(im, "nm-seicho-emblema")
    p = Malha(); V, B = "#a6263a", "#e4e1dc"; T = [(-.46, .30), (.46, .30), (0, -.42)]; prisma_poli(p, T, 0, 3.45, V, B)
    for x, y in T: cubo(p, x - .05, x + .05, y - .05, y + .05, 0, 3.47, B)
    painel((-.36, .30), (.36, .30), 2.05, 2.77, "nm_seicho_emblema", off=.016); placa(p, "seicho", ["PREFEITURA DE SANTOS", "IGREJA", "SEICHO NO IE DO BRASIL", "1994"], -.24, .24, .30, 1.45, 1.85, (44, 40, 40), (170, 150, 120), 17)
    ret(-.5, .5, -.42, .36); entrega("seicho", {"pedra": p}, "Marco Seicho No Ie (Avenida Ana Costa)", [1033.2, 1601.], 0., slug="marco-seicho-no-ie", spawn={"pos_local": [.2, 2.6], "foto_frente_local": [-.6, 6]})


def cuore():
    """Cuore, de Ricardo Campos Mota: fita de aço vermelha dobrada em coração."""
    p = Malha(); H = []
    for i in range(49): t = math.tau * i / 48; H.append((16 * math.sin(t) ** 3 / 16 * 1.12, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * 1.12))
    a = math.radians(-32); H = [(x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)) for x, z in H]; m = min(z for _, z in H); H = [(x, z - m + .10) for x, z in H]
    prisma_poli(p, [(-1.7, -.9), (1.7, -.9), (1.7, .9), (-1.7, .9)], -.1, .06, "#5f7a68", "#6b8874"); fita(p, H, .75, .035, "#c5352c", borda="#a52a22"); extrude_x(p, [(1.0, 0), (1.45, 0), (1.45, .14), (1.0, .42)], -1.6, -1.0, "#8f8c84"); face(p, [(-1.55, 1.42, .175), (-1.05, 1.42, .175), (-1.05, 1.05, .40), (-1.55, 1.05, .40)], "#c3c7cb", (0, .5, .85))
    ret(-1.1, 1.1, -.4, .4); entrega("cuore", {"aco": p}, "Cuore", [995., 1772.], 270., slug="cuore", spawn={"pos_local": [1.4, 2.8]})


# ------------------------------------------------------------------ jardins da Santa Casa
def W(x, y, c=(456.2, 1512.9), giro=-75.08):
    g = math.radians(giro); return [round(c[0] + math.cos(g) * x - math.sin(g) * y, 2), round(c[1] + math.sin(g) * x + math.cos(g) * y, 2)]


def caballero():
    """José Caballero: fuste de granito rosado com busto e, na frente, o grupo de bronze da Caridade."""
    b, p = Malha(), Malha(); R, S, B, C = "#a98672", "#b8957f", "#3f4a42", "#2c342f"
    cubo(p, -1.75, 1.75, -1.35, 1.75, 0, .22, R, S); cubo(p, -1.35, 1.35, -1.05, 1.35, .22, .62, R, S); cubo(p, -.82, .82, -.82, .55, .62, 1.05, R, S); frusto(p, (.66, .62, 1.05), (.42, .40, 4.0), R); cubo(p, -.50, .50, -.48, .48, 4.0, 4.16, S)
    w = lambda z: (.66 - .24 * (z - 1.05) / 2.95, .62 - .22 * (z - 1.05) / 2.95)
    for z in (3.05, 3.15, 3.25): a, c = w(z); cubo(b, -a - .03, a + .03, -c - .03, c + .03, z - .05, z + .05, B)
    tex_placa("nm-charitas", ["CHARITAS"], 160, 48, fundo=(62, 72, 64), cor=(150, 164, 148), tam=26); a, c = w(3.15); painel((a * .8, -c - .03), (-a * .8, -c - .03), 3.03, 3.27, "nm_charitas", off=.012)
    busto(b, 0, 0, 4.16, 0, 1.15, "#4a4d46", cabelo="#383a34", barba=True, bigode=True, calvo=True)
    # Mulher de manto, em pé e encostada no fuste, com uma criança no colo.
    m = tronco_corpo(1., B, True) + [osso((0, 0, 1.36), (0, 0, .95), .17, .17, B, k=.05), osso((0, 0, 1.0), (0, .05, .05), .18, .30, B, k=.06), osso((0, -.04, 1.76), (0, -.10, 1.25), .13, .17, C, k=.03), osso((-.18, .04, 1.4), (-.26, .02, .5), .08, .10, C, k=.04)] + braco((-.18, 0, 1.43), (-.32, .12, 1.18), (-.02, .30, 1.16), 1., B, B) + braco((.18, 0, 1.43), (.32, .10, 1.20), (.10, .30, 1.22), 1., B, B) + [bola((.04, .24, 1.32), (.10, .09, .14), B, k=.02), bola((.06, .26, 1.52), (.072, .078, .085), C, k=.01)] + cabeca((0, .04, 1.665), (16, 0, -10), False, C)
    figura(b, m, .0, .74, .95, 0, 1.18, B, 0, .036, pregas(13, .018, .02, 1.0))
    # Homem sentado, curvado, e a criança ajoelhada de costas.
    h = tronco_corpo(1.02, B) + perna((-.09, 0, .92), (-.16, .42, .90), (-.16, .40, .46), 0, 1., B) + perna((.09, 0, .92), (.18, .36, .98), (.20, .46, .50), 0, 1., B) + braco((-.19, 0, 1.43), (-.26, .24, 1.20), (-.05, .40, 1.10), 1., B) + braco((.19, 0, 1.43), (.24, .28, 1.22), (.06, .24, 1.50), 1., B) + [osso((0, 0, .95), (0, .30, .82), .19, .15, C, k=.05)] + cabeca((0, .06, 1.665), (30, 0, 0), False, C)
    figura(b, h, .62, .95, .62 - .42, -28, 1.05, B, 14, .036); figura(b, h, -.72, 1.0, .22 - .30, 32, .88, B, 18, .036)
    longa = [osso((-.55, .05, .12), (.60, .10, .10), .16, .22, B, k=.08), osso((-.3, .20, .1), (.35, .30, .06), .12, .14, C, k=.06)]; figura(b, longa, 0, 1.15, .58, 0, 1., B, 0, .04)
    ret(-1.75, 1.75, -1.35, 1.75); entrega("caballero", {"bronze": b, "granito": p}, "José Caballero (Santa Casa)", W(-58.8, 31.6), -75.08, 300, 8, slug="jose-caballero", spawn={"pos_local": [2.0, 4.2], "foto_frente_local": [-2.2, 6.5], "foto_frente_altura": 2.2})


def cruzeiro_santa_casa():
    """Cruz de ferro do século XVIII, da antiga capela de São Francisco, sobre base de pedra cinza."""
    p = Malha(); q = Malha(); F, L = "#4d5052", "#606467"; cubo(p, -1.35, 1.35, -1.15, 1.15, -.05, .10, "#aba79c", "#b7b3a8"); tex_pedra("nm-r-pedra-cinza", (116, 118, 120), 34); cubo(q, -.95, .95, -.78, .78, .1, 1.05, "#ffffff"); cubo(q, -1.05, 1.05, -.88, .88, 1.05, 1.22, "#ffffff"); q.salvar("cruzsc_base"); malha("cruzsc_base", tex="nm_r_pedra_cinza", escala_uv=1.)
    placa(p, "cruzsc", ["ESTA CRUZ, QUE DATA DO", "SÉCULO XVIII, ESTAVA NA", "TORRE DA CAPELA DE", "SÃO FRANCISCO"], -.42, .42, .785, .35, .85, (120, 134, 128), (232, 232, 224), 16)
    for z0, z1, r0, r1 in ((1.22, 1.40, .42, .30), (1.40, 1.75, .18, .16), (1.75, 1.88, .26, .22), (1.88, 2.55, .13, .10), (2.55, 2.68, .18, .15), (2.68, 5.3, .085, .065)): tronco(p, (0, 0, z0), (0, 0, z1), r0, r1, F, 12)
    for s in (-1, 1): fita(p, curva((s * .08, 2.7), (s * .34, 2.95), (s * .30, 3.25), (s * .16, 3.18), n=5), .05, .04, L)
    tronco(p, (-.82, 0, 4.55), (.82, 0, 4.55), .062, .062, F, 10)
    for x, z, dx, dz in ((-.82, 4.55, 0, 1), (.82, 4.55, 0, 1), (0, 5.3, 1, 0)):
        for t in (-1, 0, 1): u, w = (math.copysign(1, x) if x else 0, 0) if dx == 0 else (0, 1); esfera(p, x + (dx * t * .11 if t else u * .10), 0, z + (dz * t * .11 if t else w * .10), .075, L, 6)
    ret(-1.05, 1.05, -.9, .9); entrega("cruzsc", {"ferro": p}, "Cruzeiro da Santa Casa", W(41.7, 31.8), -75.08, slug="cruzeiro-da-santa-casa", spawn={"pos_local": [1.8, 3.4], "foto_frente_local": [-1.5, 6]})


# ------------------------------------------------------------------ Vila Belmiro, Encruzilhada e Boqueirão
def champagnat():
    """Padre Champagnat com três meninos, em bronze escuro, sobre bloco de granito preto."""
    b, p = Malha(), Malha(); B, C, K, L = "#4b4a42", "#38372f", "#2a2b2d", "#38393c"; q = Malha(); prisma_poli(q, roda(5.0, 40), -.12, .05, "#c9c4b8", "#d0cbbf"); q.salvar("champ_piso"); tex_pedra("nm-r-mosaico-claro", (222, 216, 202), 8); malha("champ_piso", tex="nm_r_mosaico_claro", escala_uv=-1.6)
    cubo(p, -2.0, 2.0, -1.45, 1.45, 0, .18, K, L); cubo(p, -1.72, 1.72, -1.2, 1.2, .18, .40, K, L); cubo(p, -1.25, 1.25, -.85, .85, .40, 2.10, K, L); cubo(p, -1.40, 1.40, -.98, .98, 2.10, 2.26, K, L); placa(p, "champagnat", ["PADRE", "CHAMPAGNAT", "FUNDADOR DOS", "IRMÃOS MARISTAS", "25-1-1961"], -.40, .40, .855, 1.0, 1.7, (52, 46, 36), (196, 170, 112), 22)
    padre = tronco_corpo(1.03, B) + [osso((0, 0, 1.36), (0, 0, .95), .18, .18, B, k=.05), osso((0, 0, 1.0), (0, .02, .06), .19, .27, B, k=.06), osso((-.08, .14, 1.44), (-.05, .15, 1.30), .035, .045, C, k=.01), osso((.08, .14, 1.44), (.05, .15, 1.30), .035, .045, C, k=.01), osso((-.16, .02, 1.04), (.16, .02, 1.04), .055, .055, C, k=.02)] + braco((-.19, 0, 1.43), (-.34, .10, 1.22), (-.24, .28, 1.52), 1.05, B, B) + braco((.19, 0, 1.43), (.36, .06, 1.20), (.52, .16, 1.22), 1.05, B, B) + cabeca((0, .04, 1.665), (8, 0, -12), False, C)
    figura(b, padre, -.10, -.10, 2.26, 0, 1.36, B, 0, .036, pregas(14, .015, .02, 1.0))
    def menino(t=0): return tronco_corpo(.88, B) + perna((-.08, 0, .92), (-.10, .04, .50), (-.10, -.02, .08), -8, .9, B) + perna((.08, 0, .92), (.12, .10, .50), (.12, .02, .08), 10, .9, B) + [osso((-.08, 0, .95), (-.10, .03, .60), .11, .11, C, k=.02), osso((.08, 0, .95), (.12, .08, .60), .11, .11, C, k=.02)] + braco((-.16, 0, 1.42), (-.28, .0, 1.18), (-.22, .14, .96), .88, B, B) + braco((.16, 0, 1.42), (.28, .02, 1.18), (.20, .20, 1.04), .88, B, B) + cabeca((0, .03, 1.665), (-10, 0, 14 + t), False, C)
    figura(b, menino(), .52, .22, 2.26, 18, .98, B, 0, .036); figura(b, menino(20) + [bola((.26, .12, 1.06), (.03, .13, .17), C, k=.01)], .98, .12, 2.26, 6, .94, B, 0, .036)
    aj = tronco_corpo(.88, B) + perna((-.08, 0, .92), (-.12, .34, .90), (-.12, .34, .50), 0, .9, B) + perna((.08, 0, .92), (.10, .10, .52), (.10, -.30, .50), 0, .9, B) + braco((-.16, 0, 1.42), (-.24, .20, 1.20), (-.08, .36, 1.04), .88, B, B) + braco((.16, 0, 1.42), (.22, .20, 1.20), (.02, .38, 1.06), .88, B, B) + [bola((-.04, .40, 1.05), (.13, .09, .02), C, k=.01), osso((0, 0, 1.0), (0, .06, .84), .15, .15, B, k=.04)] + cabeca((0, .03, 1.665), (-14, 0, -14), False, C)
    figura(b, aj, -.88, .20, 2.26 - .43, -20, .98, B, 0, .036)
    ret(-2., 2., -1.45, 1.45); [banco_praca(p, x, y, a) for x, y, a in ((-3.6, 1.4, -70), (3.6, 1.4, 70))]
    entrega("champ", {"bronze": b, "granito": p}, "Padre Champagnat", [1665., 2156.], 180., 300, 9, slug="padre-champagnat", excluir_pontos=CASAS["champagnat"], spawn={"pos_local": [2.6, 4.4], "foto_frente_local": [-2, 7.5], "foto_frente_altura": 2.2})


def biblia():
    """Monumento à Bíblia: pé de três faces côncavas com três livros abertos no alto."""
    p = Malha(); q = Malha(); C, D = "#6f6a50", "#837d60"; prisma_poli(q, roda(3.2, 32), -.12, .05, "#b0aa9a", "#b0aa9a"); q.salvar("biblia_piso"); tex_pedra("nm-r-paralelepipedo", (150, 146, 134), 30); malha("biblia_piso", tex="nm_r_paralelepipedo", escala_uv=-1.)
    Z = [i / 12 for i in range(13)]; R = lambda t: .50 + 1.0 * (1 - t) ** 2.6; H = 2.45; ang = lambda i: math.radians(90 + 120 * i)
    for i in range(3):
        a, c = ang(i), ang(i + 1); m = (a + c) / 2; n = (math.cos(m), math.sin(m), .2)
        for t0, t1 in zip(Z, Z[1:]):
            # Cada face afunda no meio: duas metades que se encontram numa dobra.
            f = lambda t: (R(t) * .30 * math.cos(m), R(t) * .30 * math.sin(m), t * H); e = lambda t, u: (R(t) * math.cos(u), R(t) * math.sin(u), t * H)
            face(p, [e(t0, a), f(t0), f(t1), e(t1, a)], C, n); face(p, [f(t0), e(t0, c), e(t1, c), f(t1)], D, n)
    T = (["EU SOU A", "RESSURREIÇÃO", "E A VIDA"], ["BUSCAI NO", "LIVRO DO", "SENHOR, E LEDE"], ["LÂMPADA PARA", "OS MEUS PÉS É A", "TUA PALAVRA"])
    for i in range(3):
        m = math.degrees((ang(i) + ang(i + 1)) / 2) - 90; tex_placa(f"nm-biblia-{i}", T[i], 160, 224, fundo=(74, 62, 40), cor=(206, 178, 110), tam=22); a, c = ang(i), ang(i + 1); r = .60; A, B, M = (r * math.cos(a), r * math.sin(a)), (r * math.cos(c), r * math.sin(c)), (.20 * math.cos(math.radians(m + 90)), .20 * math.sin(math.radians(m + 90)))
        n = (math.cos(math.radians(m + 90)), math.sin(math.radians(m + 90)), 0)
        for u, w in ((A, M), (M, B)): face(p, [(*u, 2.45), (*w, 2.45), (*w, 3.45), (*u, 3.45)], "#5a4c32", n); painel(w, u, 2.50, 3.40, f"nm_biblia_{i}", off=.012)
    prisma_poli(p, [(r * math.cos(ang(i)), r * math.sin(ang(i))) for i in range(3) for r in (.6,)], 2.40, 2.46, C, C); prisma_poli(p, [(.6 * math.cos(ang(i)), .6 * math.sin(ang(i))) for i in range(3)], 3.40, 3.44, "#5a4c32", "#6a5a3c"); tronco(p, (0, 0, 3.44), (0, 0, 3.60), .06, .05, "#3a3428", 8); esfera(p, 0, 0, 3.66, .08, "#3a3428", 6)
    circ(0, 0, 1.1); entrega("biblia", {"bronze": p}, "Bíblia Sagrada (Praça da Bíblia)", [-6., 2113.], 147., slug="biblia-sagrada", spawn={"pos_local": [1.6, 3.2], "foto_frente_local": [-1, 6]})


def samuel_leao_de_moura():
    """Praça Rotary: muro claro com o busto no nicho, a roda e as placas."""
    g = random.Random(61); b, p, v = Malha(), Malha(), Malha(); C, D = "#c4b795", "#d0c4a4"; prisma_poli(p, [(-3.6, -1.6), (3.6, -1.6), (3.6, 1.0), (-3.6, 1.0)], -.12, .08, GRAMA, GRAMA2)
    M = [(-2.9, 0), (2.9, 0), (2.9, 1.15), (.85, 1.15), (.62, 1.22), (.50, 1.45), (.44, 1.85), (-.44, 1.85), (-.50, 1.45), (-.62, 1.22), (-.85, 1.15), (-2.9, 1.15)]; chapa(p, M, -.18, .18, C, D); cubo(p, -.40, .40, .12, .62, .98, 1.18, C, D)
    busto(b, 0, .36, 1.12, 0, .62, "#8d6f45", cabelo="#7a5e3a", traje="nu", calvo=True, brilho=.45); placa(p, "samuel", ["ROTARY CLUB", "SAMUEL AUGUSTO", "LEÃO DE MOURA", "25-6-1981"], -.17, .17, .19, .35, .85, (206, 208, 208), (60, 62, 66), 22); engrenagem(p, 1.15, .19, .62, .27, "#4a443a")
    placa(p, "samuel-a", ["AO ROTARY CLUBE", "DE SANTOS", "NO SEU CINQUENTENÁRIO", "1927 - 1977"], -2.45, -1.95, .19, .42, .92, (62, 64, 70), (196, 172, 112), 17); placa(p, "samuel-b", ["HOMENAGEM DO", "LIONS CLUBE", "SANTOS CENTRO"], -1.55, -.95, .19, .45, .90, (62, 64, 70), (196, 172, 112), 20); placa(p, "samuel-c", ["DECLARAÇÃO", "DE PRINCÍPIOS", "ROTÁRIOS"], 1.75, 2.55, .19, .38, .95, (40, 38, 38), (196, 172, 112), 22)
    [folhagem_baixa(v, g.uniform(-3.3, 3.3), g.uniform(-1.4, -.8), g, g.uniform(.9, 1.5), 14, ("#355f28", "#47793a", "#b0382e")) for _ in range(40)]; ret(-2.9, 2.9, -.2, .3)
    entrega("samuel", {"bronze": b, "pedra": p, "plantas": v}, "Samuel Augusto Leão de Moura (Praça Rotary)", [872., 4167.], 270., slug="samuel-leao-de-moura", spawn={"pos_local": [1.6, 3.2], "foto_frente_local": [-1, 6]})


def tamandare_camoes():
    """Praça Almirante Tamandaré: a placa de concreto dobrada em C na confluência com a Luís de Camões."""
    p = Malha(); prisma_poli(p, [(-2.2, -1.6), (2.2, -1.6), (2.6, 1.6), (-2.2, 1.6)], -.12, .06, GRAMA, GRAMA2); arco_c(p, .1); o = Malha(); tex_placa("nm-camoes", ["Almirante Tamandaré", "(Joaquim Marques Lisboa)", "Patrono da Marinha"], 224, 144, fundo=(198, 172, 104), cor=(52, 42, 26), tam=20)
    chapa(p, [(-.20, -.24), (.20, -.24), (.20, .24), (-.20, .24)], -.02, .02, "#b89a58", x=-.97, z=1.28, giro=90); painel((-.99, -.24), (-.99, .24), 1.08, 1.48, "nm_camoes", off=.03)
    ret(-1.0, 1.6, -.5, .5); entrega("camoes", {"concreto": p}, "Almirante Tamandaré (Rua Luís de Camões)", [1793., 2639.5], 90., slug="tamandare-luis-de-camoes", spawn={"pos_local": [.6, 1.9], "foto_frente_local": [-3, 4.5], "foto_iso_local": [4, 5]})


def praca_taro():
    """Praça Tarô: pórtico japonês, jardim e a pedra com o nome em português e japonês."""
    g = random.Random(45); p, v = Malha(), Malha(); q = Malha(); K, R = "#2f2a2c", "#6d2024"
    prisma_poli(q, [(-1.6, .4), (1.6, .4), (1.6, 4.6), (-1.6, 4.6)], -.12, .05, "#d6d1c5", "#d6d1c5"); q.salvar("taro_piso"); tex_pedra("nm-r-mosaico-claro", (222, 216, 202), 8); malha("taro_piso", tex="nm_r_mosaico_claro", escala_uv=-1.6)
    for s in (-1, 1): tronco(p, (s * 1.45, 3.4, 0), (s * 1.38, 3.4, 3.9), .19, .17, K, 14); circ(s * 1.45, 3.4, .25)
    cubo(p, -1.85, 1.85, 3.30, 3.50, 3.05, 3.27, R); cubo(p, -.10, .10, 3.34, 3.46, 3.27, 3.75, R); fita(p, curva((-2.35, 4.08), (-1.4, 3.90), (0, 3.86), (1.4, 3.90), (2.35, 4.08), n=5), .34, .24, R, y=3.4, borda="#581a1e")
    pedra_bruta(p, 0, 0, 1.15, 1.45, .55, "#b39c92", 45, .06); tex_placa("nm-taro", ["PRAÇA", "VEREADOR", "MATSUTARO UEHARA", "TARÔ"], 224, 160, fundo=(182, 160, 150), cor=(70, 52, 48), tam=22, borda=(176, 154, 144)); painel((-.36, .33), (.36, .33), .42, .90, "nm_taro", off=.02)
    for _ in range(46): folhagem_baixa(v, g.uniform(-3.2, 3.2), g.uniform(-2.0, -1.0), g, g.uniform(.9, 1.5), 14, ("#9fb048", "#7f9a38", "#c3cb68"))
    capim(v, g, [(s * g.uniform(1.9, 3.2), g.uniform(-.6, 2.4)) for s in (-1, 1) for _ in range(9)], (.25, .5), 9); ret(-.8, .8, -.4, .4)
    entrega("taro", {"pedra": p, "plantas": v}, "Praça Matsutaro Uehara, o Tarô", [1400., 3153.], 270., 260, 9, slug="praca-taro", spawn={"pos_local": [1.0, 2.2], "foto_frente_local": [-1.2, 9], "foto_iso_local": [5, 8]})


# ------------------------------------------------------------------ Valongo, Centro e Marapé
def cristo_areia():
    """Cristo em areia petrificada sobre matacão escuro, cercado de arbustos."""
    g = random.Random(14); b, p, v = Malha(), Malha(), Malha(); prisma_poli(p, roda(2.4, 32), -1.2, .16, GRAMA, GRAMA2); pedra_bruta(p, 0, 0, 3.0, 2.3, 1.9, "#4d4038", 14, .10); cristo(b, 0, 0, 2.62, 1.55, "#a5a291", "#918e7e"); placa(p, "cristoareia", ["8 DE DEZEMBRO", "DE 1980"], -.22, .22, 1.02, 1.5, 1.75, (58, 46, 38), (150, 130, 100), 22)
    for i in range(80): a = i * math.tau / 80; r = g.uniform(1.5, 1.95); folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.45, .7), 12, ("#8aa53a", "#a5bd4e", "#6a8a2c"))
    circ(0, 0, 1.7); entrega("cristoareia", {"areia": b, "pedra": p, "plantas": v}, "Cristo Redentor em areia", [153., 30.], 135., 420, 8, slug="cristo-redentor-em-areia", spawn={"pos_local": [1.8, 4.4], "foto_frente_local": [-2, 9], "foto_frente_altura": 2.2})


def leonistico():
    """Monumento Leonístico: quatro lâminas de concreto que sustentam o globo de bronze."""
    p, b = Malha(), Malha(); C, D = "#a8a498", "#b6b2a6"; prisma_poli(p, roda(2.6, 32), -1.2, .16, "#8d8b84", "#7a7872"); P = roda(2.5, 32); faixa(p, P + P[:1], .18, .17, "#dedbd2")
    for i, (h, d) in enumerate(((7.2, .25), (6.6, -.3), (7.6, .3), (6.2, -.2))):
        o = Malha(); chapa(o, [(.42, 0), (1.22, 0), (1.12, h), (.42, h + d)], -.11, .11, C, D); junta(p, o, 0, 0, 0, 45 + 90 * i); a = math.radians(45 + 90 * i); circ(.8 * math.cos(a), .8 * math.sin(a), .45)
        o = Malha(); chapa(o, roda(.20, 18), -.15, .15, "#4a4436", "#5c5442", x=.84, z=1.75); junta(p, o, 0, 0, 0, 45 + 90 * i)
    r = .74; z = 5.35; N = 12
    for i in range(N):  # metade cheia, metade só com meridianos e paralelos
        for k in range(8):
            a, c = i * math.tau / N, (i + 1) * math.tau / N; e, f = -math.pi / 2 + k * math.pi / 8, -math.pi / 2 + (k + 1) * math.pi / 8; q = lambda t, u: (r * math.cos(u) * math.cos(t), r * math.cos(u) * math.sin(t), z + r * math.sin(u)); m, n = (a + c) / 2, (e + f) / 2
            if i < 6 or (i * 5 + k * 3) % 7 == 0: face(b, [q(a, e), q(c, e), q(c, f), q(a, f)], "#5b4334" if (i + k) % 3 else "#6b5040", (math.cos(m) * math.cos(n), math.sin(m) * math.cos(n), math.sin(n)))
            tronco(b, q(a, e), q(a, f), .018, .018, "#3f342b", 4); 0 < k and tronco(b, q(a, e), q(c, e), .015, .015, "#3f342b", 4)
    extrude_x(p, [(1.9, 0), (2.7, 0), (2.7, .15), (1.9, .52)], -.5, .5, "#b3b0a4"); face(p, [(-.42, 2.62, .195), (.42, 2.62, .195), (.42, 1.98, .495), (-.42, 1.98, .495)], "#303634", (0, .42, .9))
    ret(-.5, .5, 1.9, 2.7); circ(0, 0, .8); entrega("leonistico", {"concreto": p, "bronze": b}, "Monumento Leonístico (Praça Lions Clube)", [182., 23.], 120., 480, 9, slug="monumento-leonistico", spawn={"pos_local": [2.6, 4.0], "foto_frente_local": [-2, 11], "foto_frente_altura": 2.5, "foto_iso_local": [8, 10]})


def bombeiros():
    """Praça Tenente Mauro: pirâmide de granito preto com a chama de bronze e o marco da reforma."""
    p, b = Malha(), Malha(); K, L = "#25272b", "#33363b"; prisma_poli(p, [(-3.4, -2.2), (3.4, -2.2), (3.4, 2.2), (-3.4, 2.2)], -.6, .06, GRAMA, GRAMA2); cubo(p, -.85, .85, -.85, .85, 0, .12, "#a19d92"); cubo(p, -.68, .68, -.68, .68, .12, .55, K, L); frusto(p, (.62, .62, .55), (.27, .27, 2.95), K); cubo(p, -.33, .33, -.33, .33, 2.95, 3.06, K, L)
    placa(p, "bombeiros", ["AOS", "BOMBEIROS", "HOMENAGEM DA", "CIDADE DE SANTOS", "26-1-1963"], -.22, .22, .415, 1.80, 2.18, (52, 44, 36), (188, 160, 110), 22)
    tronco(b, (0, 0, 3.06), (0, 0, 3.18), .22, .17, "#4a3e30", 14)
    for i in range(7): a = i * math.tau / 7; h = .55 if i % 2 else .38; P = curva((0, 0), (.10, .14), (.04, .30), (.10, h), n=3); [tronco(b, (.10 * math.cos(a) + u[0] * math.cos(a), .10 * math.sin(a) + u[0] * math.sin(a), 3.16 + u[1]), (.10 * math.cos(a) + w[0] * math.cos(a), .10 * math.sin(a) + w[0] * math.sin(a), 3.16 + w[1]), max(.012, .085 * (1 - u[1] / h)), max(.01, .085 * (1 - w[1] / h)), "#6e5232", 7) for u, w in zip(P, P[1:])]
    arco_c(p, 2.2, .6, -30, .62); ret(-.85, .85, -.85, .85); ret(1.6, 3.2, .1, 1.2); entrega("bombeiros", {"granito": p, "bronze": b}, "Homenagem aos bombeiros", [1476., 819.5], 60., slug="homenagem-aos-bombeiros", spawn={"pos_local": [-1.4, 3.2], "foto_frente_local": [-1, 6.5]})


def cruzeiro_marape():
    """Cruzeiro do Marapé: cruz caiada sobre bloco de pedra preta, dentro de um meio-fio branco."""
    p = Malha(); q = Malha(); K, B = "#2b2c2f", "#e4e6e6"; O = [(-1.9, -1.3), (-1.1, -1.9), (1.1, -1.9), (1.9, -1.3), (1.9, 1.3), (1.1, 1.9), (-1.1, 1.9), (-1.9, 1.3)]; prisma_poli(p, O, -1.2, .42, B, B); prisma_poli(p, [(x * .88, y * .88) for x, y in O], .42, .43, "#4b4a4c", "#4b4a4c")
    tex_pedra("nm-r-pedra-preta", (54, 54, 58), 26); prisma_poli(q, [(x * .60, y * .60) for x, y in O], .43, 1.15, "#ffffff", "#ffffff"); q.salvar("cruzmarape_base"); malha("cruzmarape_base", tex="nm_r_pedra_preta", escala_uv=1.)
    frusto(p, (.20, .17, 1.15), (.17, .15, 1.6), "#3b3a3a"); frusto(p, (.17, .15, 1.6), (.15, .13, 2.95), B); cubo(p, -.68, .68, -.13, .13, 2.08, 2.36, B); cubo(p, -.72, -.66, -.10, .10, 2.12, 2.33, "#d2d5d5"); cubo(p, .66, .73, -.11, .10, 2.10, 2.32, "#d2d5d5")
    circ(0, 0, 1.35); entrega("cruzmarape", {"pedra": p}, "Cruzeiro do Marapé", [-301., 1868.5], 180., slug="cruzeiro-do-marape", spawn={"pos_local": [1.8, 3.2], "foto_frente_local": [-1.2, 6]})


def seiki_miyashiro():
    """Recanto Seiki Miyashiro: bloco branco com a placa inclinada entre flores."""
    g = random.Random(115); p, v = Malha(), Malha(); prisma_poli(p, roda(1.9, 28), -.12, .06, GRAMA, GRAMA2); extrude_x(p, [(-.28, 0), (.28, 0), (.24, .72), (-.24, 1.12)], -.42, .42, "#dcdcd8"); tex_placa("nm-miyashiro", ["RECANTO", "SEIKI MIYASHIRO", "12-12-2002"], 224, 144, fundo=(228, 228, 226), cor=(40, 42, 48), tam=26); y = lambda k: .24 - .48 * k; z = lambda k: .72 + .40 * k
    face(p, [(-.36, y(.08) + .008, z(.08) + .012), (.36, y(.08) + .008, z(.08) + .012), (.36, y(.92) + .008, z(.92) + .012), (-.36, y(.92) + .008, z(.92) + .012)], "#c9ccd0", (0, .64, .77)); painel((-.34, .28), (.34, .28), .22, .62, "nm_miyashiro", off=.012)
    for i in range(50): a, r = g.uniform(0, math.tau), g.uniform(.8, 1.7); folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.25, .45), 10, g.choice((RELVA, ("#d8d4c8", "#6f9a42", "#e6e2d8")))) if not (math.sin(a) > .5 and abs(math.cos(a)) < .8) else None
    ret(-.45, .45, -.3, .3); entrega("miyashiro", {"pedra": p, "plantas": v}, "Recanto Seiki Miyashiro", [226., 1922.], 147., slug="recanto-seiki-miyashiro", spawn={"pos_local": [1.0, 2.0], "foto_frente_local": [-.8, 4.2], "foto_iso_local": [4, 5], "foto_iso_altura": 3.5})


def plinio_marcos():
    """Rocha amarelada com a placa e o relevo do dramaturgo, junto ao teatro."""
    p, b = Malha(), Malha(); cubo(p, -.52, .52, -.42, .42, -.05, .62, "#a89a70", "#b5a77c"); o = Malha(); pedra_bruta(o, 0, 0, 1.95, 1.05, .80, "#b98f52", 82, .06); junta(p, o, 0, 0, .50, 0)
    placa(p, "plinio", ["AO DRAMATURGO", "PLÍNIO MARCOS", "AS HOMENAGENS DA", "PREFEITURA DE SANTOS", "E DOS SEUS AMIGOS", "MARÇO DE 2003"], -.27, .27, .44, .92, 1.36, (34, 32, 30), (206, 170, 92), 17); cubo(p, -.29, .29, .41, .46, 1.36, 1.86, "#22201e")
    o = Malha(); busto(o, 0, 0, 0, 0, .46, "#b08a48", cabelo="#96733a", barba=True, bigode=True); o.v = [(x, y * .35, z) for x, y, z in o.v]; junta(b, o, 0, .46, 1.38, 0)
    ret(-.55, .55, -.45, .48); entrega("plinio", {"pedra": p, "bronze": b}, "Plínio Marcos (Teatro Municipal)", W(9, 24.5, (769.2, 1462.), 187.), 187., slug="plinio-marcos", spawn={"pos_local": [1.2, 2.0], "foto_frente_local": [-.8, 4], "foto_iso_local": [3, 5], "foto_iso_altura": 3})


# Prédios sem dado real que o jogo tinha inventado dentro das praças.
CASAS = {"fazio": [[-381.2, 2309.8]], "belmiro": [[1028, 1418]], "champagnat": [[1662, 2129.4]]}
LUGARES = {"getulio-vargas": getulio, "molecadinha": molecadinha, "zamenhof": zamenhof, "joao-barbalho": barbalho, "julio-conceicao": julio_conceicao, "ninfa-do-orquidario": ninfa_orquidario, "infancia-de-portinari": portinari, "melvin-jones": melvin_jones, "marco-soroptimista": soroptimista, "rotary-santos-oeste": rotary_oeste, "oswaldo-paulino": oswaldo_paulino, "andre-de-fazio": andre_de_fazio, "conego-lucio-floro": lucio_floro, "rui-barbosa": rui_barbosa, "rotary-monte-serrat": rotary_monte_serrat, "mathias-costa": mathias_costa, "marco-seicho-no-ie": seicho_no_ie, "cuore": cuore, "jose-caballero": caballero, "luiz-de-rezende-puech": puech, "cruzeiro-da-santa-casa": cruzeiro_santa_casa, "padre-champagnat": champagnat, "paulo-fernandes-gasgon": gasgon, "biblia-sagrada": biblia, "samuel-leao-de-moura": samuel_leao_de_moura, "tamandare-luis-de-camoes": tamandare_camoes, "praca-taro": praca_taro, "cristo-redentor-em-areia": cristo_areia, "monumento-leonistico": leonistico, "homenagem-aos-bombeiros": bombeiros, "cruzeiro-do-marape": cruzeiro_marape, "recanto-seiki-miyashiro": seiki_miyashiro, "plinio-marcos": plinio_marcos}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
