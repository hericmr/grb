"""Lote 20: figuras históricas do índice do Novo Milênio e do Centro (Xavier da Silveira, Quintino de Lacerda, Pelé, Mausoléu de 1932 e Gaffrée e Guinle).

Uso: python3 lugares_lote20.py [slug ...]; depois python3 compilar_marcos.py.
"""
from __future__ import annotations

import math
import random
import sys

import numpy as np

from esculpir import bola, caixa, esculpir, osso
from estatuas import braco, busto, perna, pregas, tronco_corpo
from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, plantar, prisma_poli
from lugares_lote4 import cabeca, move
from lugares_lote5 import anel
from lugares_lote10 import face
from lugares_lote19 import banco_praca, canteiro, faixa, frusto, local, poste_globo, sebe, tex_pedra, tex_placa
from malha_util import Malha

VERDE = ("#5c8a34", "#79a645", "#466f2a")


def roda(r, n=40, x=0, y=0):
    return [(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n)) for i in range(n)]


def extrude_x(m, perfil, x0, x1, cor, lado=None):
    """Perfil (y, z) convexo por partes, puxado de x0 a x1."""
    cy = sum(a for a, _ in perfil) / len(perfil); cz = sum(b for _, b in perfil) / len(perfil)
    for x, d in ((x0, -1), (x1, 1)): face(m, [(x, y, z) for y, z in perfil], lado or cor, (d, 0, 0))
    for (y0, z0), (y1, z1) in zip(perfil, perfil[1:] + perfil[:1]):
        n = (0, z1 - z0, y0 - y1)
        if n[1] * ((y0 + y1) / 2 - cy) + n[2] * ((z0 + z1) / 2 - cz) < 0: n = (0, -n[1], -n[2])
        face(m, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], cor, n)


def pedra_bruta(m, x, y, h, l, w, cor, semente=1, passo=.07):
    """Matacão em pé, facetado por ruído."""
    g = random.Random(semente); K = [np.array([g.gauss(0, 1) for _ in range(3)]) for _ in range(26)]; K = [k / np.linalg.norm(k) * f for k, f in zip(K, [3.2] * 8 + [7.] * 9 + [15.] * 9)]; F = [g.uniform(0, 6.28) for _ in K]; A = [.030] * 8 + [.013] * 9 + [.006] * 9
    rel = lambda P: sum(a * (1 - 2 * np.abs(np.sin(P @ k + f))) for k, f, a in zip(K, F, A))
    p = [osso((x, y, .15), (x + .05, y, h * .62), l * .47, l * .50, cor, k=.2), caixa((x, y, h * .45), (l * .44, w * .44, h * .43), .14, cor, k=.18), bola((x + .06, y, h * .80), (l * .42, w * .42, h * .19), cor, k=.2)]
    esculpir(m, p, passo, cor, relevo=rel, chao=0., oclusao=.5)


def xavier_da_silveira():
    """Praça Nenê Ferreira Martins: busto sobre fuste de mármore e a musa de bronze com a lira."""
    centro, giro = [1026, 3083], 188.; g = random.Random(2); b, p, v = Malha(), Malha(), Malha(); M, MC, MS, GR, B, C = "#c5beae", "#d3ccbc", "#aca594", "#8b7468", "#4d5148", "#3a3d36"
    # Embasamento de granito marrom com quatro lóbulos e dois níveis de mármore.
    prisma_poli(p, roda(1.75, 28), 0, .50, GR, "#9b8478"); cubo(p, -2.35, 2.35, -1.0, 1.0, 0, .50, GR, "#9b8478"); cubo(p, -1.0, 1.0, -2.35, 2.35, 0, .50, GR, "#9b8478")
    prisma_poli(p, roda(1.35, 28), .50, .88, M, MC)
    for a in range(4):
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2)); q = lambda u0, u1, w: [(u * c - t * s, u * s + t * c) for u, t in ((u0, -w), (u1, -w), (u1, w), (u0, w))]; prisma_poli(p, q(.9, 1.95, .52), .50, .98, M, MC)
        # Voluta: desce do fuste em curva e termina num bloco de topo inclinado.
        perf = [(.55, 1.95), (.88, 1.95), (.98, 1.84), (.96, 1.72), (.84, 1.66), (.90, 1.42), (1.08, 1.22), (1.40, 1.10), (1.85, .98), (.55, .98)]; P = lambda u, t, z: (u * c - t * s, u * s + t * c, z)
        for t in (-1, 1): face(p, [P(u, t * .30, z) for u, z in perf], M, (-t * s, t * c, 0))
        for (u0, z0), (u1, z1) in zip(perf, perf[1:-1]): face(p, [P(u0, -.30, z0), P(u0, .30, z0), P(u1, .30, z1), P(u1, -.30, z1)], MC, (c, s, .6))
    frusto(p, (.80, .80, .98), (.70, .70, 1.95), M); cubo(p, -.80, .80, -.80, .80, 1.95, 2.08, MC); frusto(p, (.72, .72, 2.08), (.62, .62, 4.05), M); cubo(p, -.72, .72, -.72, .72, 4.05, 4.16, MC); cubo(p, -.66, .66, -.66, .66, 4.16, 4.42, M); cubo(p, -.78, .78, -.78, .78, 4.42, 4.60, MC); frusto(p, (.50, .50, 4.60), (.28, .28, 4.82), "#6f7a5f")
    for s in (-1, 1):
        for i in range(5): x = -.52 + i * .26; cubo(p, x - .05, x + .05, *sorted((s * .66, s * .69)), 4.18, 4.40, MS); cubo(p, *sorted((s * .66, s * .69)), x - .05, x + .05, 4.18, 4.40, MS)
    tex_placa("nm-xavier", ["ORADOR, POETA", "JORNALISTA E", "ADVOGADO"], fundo=(197, 190, 174), cor=(92, 80, 64), tam=26, borda=(197, 190, 174)); tex_placa("nm-xavier-b", ["XAVIER DA SILVEIRA", "1840 - 1874"], fundo=(197, 190, 174), cor=(92, 80, 64), tam=24, borda=(197, 190, 174))
    painel((-.5, .70), (.5, .70), 2.9, 3.65, "nm_xavier", off=.01); painel((.5, -.70), (-.5, -.70), 2.9, 3.65, "nm_xavier_b", off=.01)
    busto(b, 0, 0, 4.80, 0, 1.22, B, cabelo=C, barba=True, bigode=True)
    # Musa andando para fora, vestido e véu ao vento, lira erguida à frente.
    saia = [osso((0, 0, .98), (.02, -.05, .42), .16, .24, B, k=.05), osso((0, -.12, .75), (-.02, -.42, .22), .15, .13, B, k=.08), osso((-.05, -.25, .5), (-.04, -.58, .10), .09, .06, C, k=.06)]
    pe = perna((-.09, .02, .92), (-.09, .20, .50), (-.09, .26, .09), 0, 1., B) + perna((.09, 0, .92), (.09, .02, .48), (.09, -.26, .16), 0, 1., B)
    bra = braco((-.17, 0, 1.45), (-.24, .22, 1.24), (-.12, .44, 1.34), .95, B) + braco((.17, 0, 1.45), (.30, .20, 1.34), (.14, .46, 1.46), .95, B)
    veu = [osso((.05, -.10, 1.42), (.10, -.45, 1.36), .07, .10, B, k=.05), osso((.10, -.45, 1.36), (.06, -.82, 1.50), .10, .07, C, k=.05)]
    lira = [osso((math.cos(a) * .13, .50, 1.58 + math.sin(a) * .20), (math.cos(a + .5) * .13, .50, 1.58 + math.sin(a + .5) * .20), .020, .020, C, k=.01) for a in (math.pi * .75 + i * .5 for i in range(8))] + [osso((-.12, .50, 1.80), (.12, .50, 1.80), .014, .014, C, k=.01)]
    esculpir(b, tronco_corpo(.96, B, True) + saia + pe + bra + veu + lira + cabeca((0, .03, 1.665), (-16, 0, 0), False, C, True), .028, B, relevo=pregas(15, .016, .05, 1.1), chao=0., onde=(-1.52, .0, 1.06, 90), esc=1.12, oclusao=.65)
    ret(-2.35, 2.35, -1.0, 1.0); ret(-1.0, 1.0, -2.35, 2.35); circ(0, 0, 1.75)
    # Praça: caminhos de mosaico em ondas, bancos verdes, sebe e as árvores vistas de cima.
    L = lambda x, y: local(centro, giro, x, y); k = "#c4bcab"; q = Malha(); tex_pedra("nm-r-mosaico", (196, 190, 176), 9)
    A = [(1003, 3090), (1011, 3085.5), (1015, 3091.5), (1034, 3094), (1033, 3098), (1008, 3095.5)]
    for t in ([(1002, 3085), (1010, 3079), (1014, 3083), (1007, 3089)], [(1007, 3089), (1014, 3083), (1018, 3092), (1012, 3095)], [(1012, 3095), (1018, 3091), (1043, 3094), (1043, 3098)], [(1010, 3079), (1038, 3067), (1039, 3071), (1012, 3083)], [(1037, 3067), (1042, 3066), (1043, 3095), (1038, 3095)]): prisma_poli(q, [L(*a) for a in t], -.10, .06, k, k)
    q.salvar("xavier_piso"); malha("xavier_piso", tex="nm_r_mosaico", escala_uv=-1.6)
    for x, y, r in ((1020, 3094.6, 0), (1031, 3095.8, 0), (1021, 3073.4, -24), (1031, 3069.4, -24), (1041.6, 3076, 90), (1042, 3086, 90)): a, c = L(x, y); banco_praca(p, a, c, r - giro, "#5d8f5a")
    T = [(1021, 3096.5, "ipe"), (1010, 3091.5, "jambolao"), (1016, 3098.5, "inga"), (1030, 3089, "imperial"), (1035, 3078, "inga"), (1024, 3073, "ipe"), (1014, 3078.5, "imperial")]
    T = [t for t in T if t[0:2] != (1021, 3096.5) and t[0:2] != (1016, 3098.5)] + [(1019, 3088.5, "jambolao")]
    for x, y, e in T: a, c = L(x, y); canteiro(p, v, roda(1.0, 10, a, c), g, .2, n=6); circ(a, c, .5)
    for x, y in ((1009, 3083), (1040, 3070), (1040, 3092)): poste_globo(p, *L(x, y))
    sebe(v, [L(1020, 3077.4), L(1034, 3071.6)], .7, 0, .6, g); a, c = L(1027, 3074.5)
    plantar([(1000, 3079), (1048, 3060), (1045, 3101), (1004, 3098), (998, 3088)], [(g.uniform(8, 11), x, y, "fixa:" + e) for x, y, e in T])
    b.salvar("xavier_bronze"); malha("xavier_bronze"); p.salvar("xavier_pedra"); malha("xavier_pedra"); v.salvar("xavier_plantas"); malha("xavier_plantas", somente_perto=True)
    salvar("xavier-da-silveira", titulo="Xavier da Silveira (Praça Nenê Ferreira Martins)", centro=centro, giro_graus=giro, raio_visivel=380, raio_colisao=32, distancia_lod=100, sem_arvores=[[0, 0, 4]], spawn={"pos_local": [2, 6], "park_local": [4, 24], "foto_frente_local": [-3, 7], "foto_frente_altura": 2, "foto_iso_local": [8, 10], "foto_iso_altura": 6})


def quintino_de_lacerda():
    """Praça Coimbra, diante da Santa Casa: o busto sobre um pórtico de concreto cercado de dracenas roxas."""
    centro, giro = [569, 1438], 180.; g = random.Random(4); b, p, v = Malha(), Malha(), Malha(); CO, CC, B, C = "#8f8a80", "#a19c91", "#6d6a63", "#5a5751"
    for s in (-1, 1): cubo(p, *sorted((s * .42, s * .72)), -.30, .30, 0, 2.15, CO)
    cubo(p, -.80, .80, -.38, .38, 2.15, 2.42, CO, CC); cubo(p, -.42, .42, -.12, .06, 1.15, 1.85, "#7f7b72"); ret(-.8, .8, -.38, .38)
    tex_placa("nm-quintino", ["PREFEITURA MUNICIPAL DE SANTOS", "MAJOR QUINTINO", "DE LACERDA", "13 DE MAIO DE 2004"], fundo=(172, 174, 172), cor=(40, 42, 44), tam=24); tex_placa("nm-quintino-b", ["MAJOR QUINTINO DE LACERDA"], w=384, h=48, fundo=(232, 232, 228), cor=(30, 30, 30), tam=24, borda=(232, 232, 228))
    painel((-.40, .06), (.40, .06), 1.2, 1.8, "nm_quintino", off=.02); painel((-.66, .38), (.66, .38), 2.21, 2.36, "nm_quintino_b", off=.012)
    busto(b, 0, 0, 2.42, 0, 1.22, B, cabelo=C, barba=True, bigode=True, calvo=False, traje="terno")
    canteiro(p, v, roda(2.5, 24), g, .20, borda="#9c5b3f", mato=("#6f9a35", "#8bb548", "#567f2a"), n=190)
    for _ in range(26):
        a, r = g.uniform(0, math.tau), g.uniform(.95, 1.55); x, y = r * math.cos(a), r * math.sin(a) * .85
        if y > .2 and abs(x) < .5: continue
        h = g.uniform(.9, 1.45)
        for i in range(17):
            t = g.uniform(0, math.tau); e = g.uniform(.28, .5); z = h * g.uniform(.45, 1); q = (x + e * math.cos(t), y + e * math.sin(t), z + g.uniform(-.1, .28)); n = (-math.sin(t) * .055, math.cos(t) * .055); f = (x + .55 * e * math.cos(t), y + .55 * e * math.sin(t), z + .16)
            v.tri([(x, y, z - .12), (f[0] + n[0], f[1] + n[1], f[2]), q, (f[0] - n[0], f[1] - n[1], f[2])], g.choice(("#7d2347", "#a13160", "#5e1c38", "#8f2b50", "#4e2a36")), g.uniform(.85, 1.15))
        tronco(v, (x, y, 0), (x, y, h * .8), .03, .02, "#6b5344", 5)
    # Passeio de asfalto em volta e gramados com borda de tijolo, no formato do triângulo entre as avenidas.
    L = lambda x, y: local(centro, giro, x, y); tri = [(566, 1427.5), (571.5, 1427.5), (579, 1446), (561, 1447)]; prisma_poli(p, [L(*a) for a in tri], -.1, .05, "#77756f", "#817f79")
    for q in ([(566.6, 1428.3), (571, 1428.3), (572.6, 1432.6), (565.6, 1432.6)], [(562.2, 1446), (564.4, 1438), (566, 1442.5), (569, 1446)], [(577.6, 1445.2), (573.6, 1437), (572, 1442.5), (570.4, 1445.6)]):
        Q = [L(*a) for a in q]; canteiro(p, v, Q, g, .13, borda="#9c5b3f", n=22, terra="#789748")
    for x, y, r in ((569, 1433.2, 0), (565.3, 1436.2, 70), (573, 1435.5, -65)): a, c = L(x, y); banco_praca(p, a, c, r + 180, "#4f8f66")
    T = [(568.6, 1430.4, "palmeira"), (564.4, 1443.5, "ipe"), (574.2, 1442.8, "palmeira")]
    plantar([(565, 1426), (572, 1426), (580, 1447), (560, 1448)], [(g.uniform(6, 9), x, y, "fixa:" + e) for x, y, e in T])
    for x, y, _ in T: circ(*L(x, y), .3)
    poste_globo(p, *L(571.4, 1436.6))
    b.salvar("quintino_busto"); malha("quintino_busto"); p.salvar("quintino_praca"); malha("quintino_praca"); v.salvar("quintino_plantas"); malha("quintino_plantas", somente_perto=True)
    salvar("quintino-de-lacerda", titulo="Major Quintino de Lacerda (Praça Coimbra)", centro=centro, giro_graus=giro, raio_visivel=300, raio_colisao=20, distancia_lod=90, sem_arvores=[[0, 0, 4]], spawn={"pos_local": [2.9, 2.4], "park_local": [0, 14], "foto_frente_local": [-2, 4.5], "foto_frente_altura": 1.8, "foto_iso_local": [6, 8], "foto_iso_altura": 5})


def pele_soco_no_ar():
    """Recanto da Torcida Santista, canal 5: Pelé no salto do soco no ar e a mureta em forma de onda."""
    centro, giro = [2703.2, 5007.6], 127.; g = random.Random(10); b, p, v = Malha(), Malha(), Malha(); B, C = "#5d7468", "#465a50"
    corpo = tronco_corpo(1.04, B) + [osso((-.09, 0, .98), (-.12, .10, .76), .145, .135, B, k=.03), osso((.09, 0, .98), (.12, .06, .74), .145, .135, B, k=.03), bola((-.13, .14, 1.32), (.04, .03, .05), C, k=.01)]
    corpo += perna((-.09, .0, .92), (-.15, .33, .66), (-.17, .06, .30), 0, 1.02, B) + perna((.09, 0, .92), (.17, .12, .50), (.24, -.26, .24), 0, 1.02, B)
    corpo += braco((-.19, 0, 1.43), (-.44, .04, 1.30), (-.40, .26, 1.48), 1.05, B) + braco((.19, 0, 1.43), (.33, .02, 1.70), (.22, .10, 1.97), 1.05, B) + [bola((.21, .11, 2.02), (.055, .06, .06), B, k=.02), bola((-.39, .29, 1.52), (.05, .055, .055), B, k=.02)]
    esculpir(b, corpo + cabeca((0, .02, 1.675), (-14, 0, -8), False, C), .024, B, onde=(0, 0, .42, 0), esc=1.08, oclusao=.6)
    tronco(p, (0, -.10, 0), (0, -.10, 1.40), .035, .035, "#cfcfca", 8); prisma_poli(p, roda(.32, 14, 0, -.1), .0, .16, "#b9b6ad"); circ(0, 0, .55)
    # Mureta em onda: branca, com o mar pintado embaixo e a baleia do Santos.
    onda = [(-3.0, 0), (3.0, 0), (3.0, .85), (2.6, 1.45), (2.0, 1.78), (1.3, 1.80), (.6, 1.55), (-.2, 1.10), (-1.0, .72), (-1.7, .62), (-2.2, .78), (-2.6, 1.10), (-3.0, 1.30)]
    y0, y1 = -2.3, -1.95; BR, AZ = "#eceae2", "#3f86ad"; pares = list(zip(onda[2:], onda[3:]))
    for (xa, za), (xb, zb) in pares:
        for y, d in ((y0, -1), (y1, 1)): face(p, [(xa, y, 0), (xb, y, 0), (xb, y, zb), (xa, y, za)], BR, (0, d, 0)); face(p, [(xa, y + d * .004, za - .13), (xb, y + d * .004, zb - .13), (xb, y + d * .004, zb), (xa, y + d * .004, za)], AZ, (0, d, 0))
        face(p, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], "#5a9ec2", (0, 0, 1))
    for x, d in ((-3.0, -1), (3.0, 1)): z = 1.30 if x < 0 else .85; face(p, [(x, y0, 0), (x, y1, 0), (x, y1, z), (x, y0, z)], BR, (d, 0, 0))
    for y, d in ((y0, -1), (y1, 1)):
        mar = [(-3 + i * .25, .30 + .09 * math.sin(i * 1.7) + .05 * math.sin(i * 3.1)) for i in range(25)]
        for (xa, za), (xb, zb) in zip(mar, mar[1:]): face(p, [(xa, y + d * .006, 0), (xb, y + d * .006, 0), (xb, y + d * .006, zb), (xa, y + d * .006, za)], "#2f6f99", (0, d, 0)); face(p, [(xa, y + d * .009, 0), (xb, y + d * .009, 0), (xb, y + d * .009, zb * .55), (xa, y + d * .009, za * .55)], "#8cc0d6", (0, d, 0))
        # Baleia: corpo preto, barriga branca, olho e esguicho.
        cx = 1.45; q = lambda P, cor, e: face(p, [(cx + u, y + d * e, z) for u, z in P], cor, (0, d, 0))
        q([(.46 * math.cos(a), .92 + .27 * math.sin(a)) for a in (i * math.tau / 20 for i in range(20))], "#1d2024", .010); q([(.36 * math.cos(a) + .04, .84 + .14 * math.sin(a)) for a in (i * math.tau / 16 for i in range(16))], "#f2f1ea", .013); q([(-.42, .95), (-.72, 1.22), (-.62, .98), (-.78, .80)], "#1d2024", .012); q([(.24 + .04 * math.cos(a), 1.0 + .04 * math.sin(a)) for a in (i * math.tau / 10 for i in range(10))], "#f2f1ea", .015)
        for e in (-.12, 0, .12): q([(.08, 1.20), (.11, 1.20), (.11 + e, 1.42), (.07 + e, 1.42)], "#4c9cc4", .012)
    ret(-3.0, 3.0, y0, y1)
    # Ilha gramada entre as pistas, com meio-fio, palmeira e coqueirinhos.
    L = lambda x, y: local(centro, giro, x, y); I = [(2712, 4992), (2711, 5004), (2706, 5013), (2699, 5018), (2695.5, 5013)]; Q = [L(*a) for a in I]; prisma_poli(p, Q, -.1, .14, "#c9c5ba", "#c9c5ba"); m = (sum(a for a, _ in Q) / 5, sum(c for _, c in Q) / 5); prisma_poli(p, [(m[0] + (a - m[0]) * .95, m[1] + (c - m[1]) * .95) for a, c in Q], .14, .17, "#789a45", "#7da048")
    T = [(2709, 5001, "palmeira"), (2700, 5014.5, "palmeira")]; plantar(I, [(g.uniform(5.5, 7.5), x, y, "fixa:" + e) for x, y, e in T]); [circ(*L(x, y), .25) for x, y, _ in T]
    for x, y in ((2707, 5008), (2710, 4997)): [folhagem_baixa(v, *[k + g.uniform(-.7, .7) for k in L(x, y)], g, g.uniform(.7, 1.1), 12, VERDE) for _ in range(9)]
    b.salvar("pele_bronze"); malha("pele_bronze"); p.salvar("pele_recanto"); malha("pele_recanto"); v.salvar("pele_plantas"); malha("pele_plantas", somente_perto=True)
    salvar("pele-soco-no-ar", titulo="Pelé e o soco no ar (Recanto da Torcida Santista)", centro=centro, giro_graus=giro, raio_visivel=300, raio_colisao=18, distancia_lod=90, sem_arvores=[[0, 0, 4]], spawn={"pos_local": [1, 4], "park_local": [0, 12], "foto_frente_local": [-3, 5], "foto_frente_altura": 1.8, "foto_iso_local": [6, 7], "foto_iso_altura": 5})


def pedestal_curvo(p, x, y, tex, cor="#c9bd98"):
    """Suporte de concreto da Prefeitura: perfil em S, tampo saliente e placa inclinada."""
    perf = [(-.30, 0), (.30, 0), (.27, .75), (.42, 1.30), (.48, 1.62), (-.42, 1.62), (-.34, 1.36), (-.10, 1.05), (-.24, .6)]
    for s in (-1, 1): face(p, [(x + s * .42, y + a, z) for a, z in perf], cor, (s, 0, 0))
    for (y0, z0), (y1, z1) in zip(perf, perf[1:] + perf[:1]): face(p, [(x - .42, y + y0, z0), (x + .42, y + y0, z0), (x + .42, y + y1, z1), (x - .42, y + y1, z1)], cor, (0, z1 - z0, -(y1 - y0)))
    painel((x - .33, y + .31), (x + .33, y + .31), .85, 1.22, tex, off=.13); circ(x, y, .6)


def capacete(z=1.70, y=.0, cor="#2f4238"):
    return [bola((0, y, z + .055), (.112, .130, .085), cor, k=.01), bola((0, y + .01, z + .015), (.138, .165, .018), cor, k=.012)]


def figura(b, pecas, x, y, z, giro, esc=1.1, cor="#3d4f45", inclina=0., passo=.042, relevo=None):
    """Esculpe uma pessoa à parte, inclina o corpo para a frente e põe no grupo."""
    o = Malha(); esculpir(o, pecas, passo, cor, relevo=relevo, oclusao=.65, esc=esc); a = math.radians(inclina); c, s = math.cos(a), math.sin(a)
    o.v = [(u, v * c + w * s, w * c - v * s) for u, v, w in o.v]; junta(b, o, x, y, z, giro)


def longe(b, pecas, passo, cor, x, y, z, **k):
    """Esculpe peças que ficam longe da origem: leva ao centro da grade, esculpe e devolve."""
    o = Malha(); esculpir(o, move(pecas, (-x, -y, -z)), passo, cor, **k); junta(b, o, x, y, z)


def soldado(g, B, C, tipo):
    """Combatente de 32: capacete, farda, perneiras e fuzil. tipo: marcha, atira, puxa ou caido."""
    k = g.uniform(-.05, .05); corpo = tronco_corpo(1.12, B, cintura=.03) + [osso((0, .0, 1.10), (0, .0, .84), .165, .215, B, k=.04), osso((-.10, .02, .84), (-.13, .20, .58), .125, .115, B, k=.04), osso((.10, 0, .84), (.13, .0, .54), .125, .115, B, k=.04), bola((-.16, -.10, 1.0), (.09, .07, .12), C, k=.02), osso((-.10, -.13, 1.40), (.10, -.13, 1.40), .06, .06, C, k=.03), bola((-.12, .22, .08), (.06, .13, .055), C, k=.02), osso((-.17, .02, 1.04), (.17, .02, 1.04), .03, .03, C, k=.01), osso((-.12, .10, 1.42), (.12, .12, 1.06), .018, .018, C, k=.008), bola((.17, .06, 1.0), (.05, .06, .07), C, k=.015)]
    pe = perna((-.09, 0, .92), (-.12, .30, .56), (-.12, .22, .09), 0, 1.05, B) + perna((.09, 0, .92), (.12, -.04, .50), (.13, -.38, .16), 0, 1.05, B)
    if tipo == "marcha": br = braco((-.19, 0, 1.43), (-.36, .12, 1.18), (-.12, .36, 1.16 + k), 1.05, B) + braco((.19, 0, 1.43), (.34, .02, 1.16), (.22, .28, 1.0 + k), 1.05, B) + [osso((-.42, .52, 1.32), (.42, .16, .90), .022, .030, C, k=.008)]
    elif tipo == "atira": br = braco((-.19, 0, 1.43), (-.30, .28, 1.30), (-.08, .58, 1.45), 1.05, B) + braco((.19, 0, 1.43), (.36, .16, 1.34), (.12, .24, 1.46), 1.05, B) + [osso((.09, .05, 1.47), (.02, 1.05, 1.50), .030, .018, C, k=.008)]
    else: br = braco((-.19, 0, 1.43), (-.30, .25, 1.12), (-.26, .52, .98), 1.05, B) + braco((.19, 0, 1.43), (.30, .25, 1.12), (.26, .52, .98), 1.05, B)
    return corpo + pe + br + cabeca((0, .03, 1.665), (g.uniform(-12, 10), 0, g.uniform(-25, 25)), False, C) + capacete(cor=C)


def mausoleu_1932():
    """Praça José Bonifácio: o Mausoléu do Soldado Constitucionalista, com os dois grupos de bronze, e o busto de Ariosto Guimarães."""
    centro, giro = [1548, 663], 6.; g = random.Random(32); b, b2, p, v = Malha(), Malha(), Malha(), Malha(); GR, GC, GS, B, C = "#b0a897", "#bfb7a6", "#958e7f", "#3f5348", "#2a3a32"
    # Embasamento: plataforma, bloco da porta à frente e rampas laterais onde ficam os grupos.
    cubo(p, -4.2, 4.2, -5.4, 4.6, 0, .30, GS, GR); cubo(p, -3.5, 3.5, -4.7, 4.1, .30, .60, GS, GR); ret(-3.5, 3.5, -4.7, 4.1)
    for s in (-1, 1):
        x0, x1 = sorted((s * .95, s * 2.75)); extrude_x(p, [(-4.3, .6), (3.0, .6), (3.0, 2.95), (.6, 2.95), (-4.3, 1.15)], x0, x1, GR); cubo(p, x0, x1, 3.0, 3.25, .6, 2.80, GS)
    cubo(p, -1.7, 1.7, 2.2, 3.7, .6, 2.95, GR, GC); cubo(p, -.62, .62, 3.7, 3.74, .6, 1.95, "#26302b"); face(p, [(.62 * math.cos(i * math.pi / 12), 3.74, 1.95 + .62 * math.sin(i * math.pi / 12)) for i in range(13)], "#26302b", (0, 1, 0)); [cubo(p, x - .02, x + .02, 3.74, 3.76, .65, 2.4, "#4d5f54") for x in (-.4, -.2, 0, .2, .4)]
    # Fuste de granito: topo em rampa subindo para a frente, juntas de pedra, arco com coroa de louros e o brasão.
    f = [(-1.95, .6), (1.75, .6), (1.60, 13.0), (.75, 13.0), (-1.70, 10.4)]; extrude_x(p, f, -1.0, 1.0, GC, GC); cubo(p, -.62, .62, 1.55, 2.05, 12.3, 13.3, GC); cubo(p, -.40, .40, 1.66, 1.74, 10.8, 11.9, "#2c4038")
    for z in (3.9, 5.2, 6.5, 7.8, 9.1, 10.4, 11.7):
        for s in (-1, 1): y0 = -1.95 + .25 * (z - .6) / 9.8 if z < 10.4 else -1.70 + (z - 10.4) * .94; cubo(p, *sorted((s * 1.0, s * 1.006)), y0, 1.6, z, z + .025, GS)
        cubo(p, -1.0, 1.0, 1.60, 1.76 - .15 * (z - .6) / 12.4 + .006, z, z + .025, GS)
    for s in (-1, 1):
        face(p, [(s * 1.008, y, z) for y, z in [(-.95, 2.9), (.85, 2.9)] + [(-.05 + .90 * math.cos(i * math.pi / 14), 7.0 + .90 * math.sin(i * math.pi / 14)) for i in range(15)]], "#a29a89", (s, 0, 0))
        for i in range(26): z = 6.55 - i * .125; [cubo(p, *sorted((s * 1.01, s * 1.014)), y, y + g.uniform(.45, .68), z, z + .03, "#7d7668") for y in (-.75, .02)]
        longe(b, [bola((s * 1.02, -.05 + .30 * math.cos(a), 7.25 + .30 * math.sin(a)), (.05, .065, .065), C, k=.02) for a in (i * math.tau / 20 for i in range(20))], .03, C, s * 1.02, 0, 6.5)
    ret(-1, 1, -1.95, 1.75)
    # Fundos: nicho da enfermeira, cruz e a escada estreita.
    cubo(p, -.62, .62, -2.02, -1.88, 1.4, 3.3, GS); face(p, [(.62 * math.cos(i * math.pi / 12), -2.02, 3.3 + .62 * math.sin(i * math.pi / 12)) for i in range(13)], GS, (0, -1, 0)); cubo(p, -.12, .12, -2.0, -1.85, 4.35, 4.8, "#9c5140"); cubo(p, -.23, .23, -2.0, -1.85, 4.47, 4.70, "#9c5140")
    for i in range(6): cubo(p, -.9, .9, -4.6 + i * .4, -1.8, .6 + i * .15, .75 + i * .15, GR, GC)
    enf = tronco_corpo(.96, B, True) + [osso((0, 0, 1.0), (0, .02, .12), .16, .24, B, k=.05), osso((0, -.08, 1.42), (0, -.14, .35), .17, .24, C, k=.06), bola((0, -.02, 1.73), (.11, .13, .09), C, k=.02), osso((0, -.09, 1.66), (0, -.10, 1.40), .10, .15, C, k=.03)] + braco((-.17, 0, 1.43), (-.28, .10, 1.18), (.05, .22, 1.22), .95, B) + braco((.17, 0, 1.43), (.28, .10, 1.18), (-.05, .22, 1.18), .95, B) + cabeca((0, .02, 1.665), (4, 0, 0), False, C, True)
    figura(b, enf, 0, -2.45, 1.5, 180, 1.12, B, relevo=pregas(15, .012, 0, 1.0))
    # Dois grupos de combate, um em cada lado: marcha, tiro, o canhão puxado e os feridos.
    for s, m in ((-1, b), (1, b2)):
        ch = lambda y: 2.95 if y > .6 else 1.15 + (y + 4.3) * 1.8 / 4.9
        for y, x, t, i, d in ((2.35, 1.55, "marcha", 12, 0), (2.1, 2.2, "atira", 10, 4), (1.45, 1.45, "marcha", 14, -6), (1.15, 2.15, "marcha", 18, 8), (.45, 1.5, "atira", 14, 0), (.1, 2.25, "puxa", 22, 0), (-.75, 1.5, "puxa", 24, 5), (-1.1, 2.2, "puxa", 24, -5), (-1.9, 1.6, "marcha", 16, 10), (1.8, 1.05, "marcha", 8, 0), (.8, 1.1, "atira", 6, 0), (-.3, 1.15, "marcha", 10, 0)): figura(m, soldado(g, B, C, t), s * x, y, ch(y) - .05, -d * s, 1.24, B, i)
        # Roda do canhão.
        wx, wy, wz = s * 2.45, -.35, ch(-.35) + .62; N = 18
        for i in range(N): a0, a1 = i * math.tau / N, (i + 1) * math.tau / N; tronco(m, (wx, wy + .6 * math.cos(a0), wz + .6 * math.sin(a0)), (wx, wy + .6 * math.cos(a1), wz + .6 * math.sin(a1)), .05, .05, C, 5)
        for i in range(10): a = i * math.tau / 10; tronco(m, (wx, wy, wz), (wx, wy + .58 * math.cos(a), wz + .58 * math.sin(a)), .035, .025, B, 5)
        tronco(m, (s * 2.1, -1.0, wz - .05), (s * 2.1, 1.5, wz + .35), .13, .08, C, 10)
        # Feridos deitados: um na frente, erguendo a cabeça, e outro no pé da rampa.
        for y, d, zz in ((1.9, 180, .08), (-3.1, 0, .05)):
            o = Malha(); esculpir(o, tronco_corpo(1.05, B) + perna((-.09, 0, .92), (-.13, .20, .55), (-.12, .02, .12), 0, 1.05, B) + perna((.09, 0, .92), (.12, .04, .5), (.12, .02, .09), 0, 1.05, B) + braco((-.19, 0, 1.43), (-.40, .10, 1.25), (-.30, .22, 1.0), 1.05, B) + braco((.19, 0, 1.43), (.40, .02, 1.30), (.50, .05, 1.05), 1.05, B) + cabeca((0, .06, 1.655), (20, 0, 0), False, C) + capacete(cor=C), .045, B, oclusao=.6, esc=1.2)
            ti = math.radians(20 if y < 0 else 0); o.v = [(u, (w - 1.0) * math.cos(ti) - q * math.sin(ti), (w - 1.0) * math.sin(ti) + q * math.cos(ti) + .15) for u, q, w in o.v]; junta(m, o, s * 2.35, y, ch(y) + zz, d)
        tronco(m, (s * 1.35, 2.7, 3.0), (s * 1.75, 4.0, 5.3), .035, .025, C, 6); face(m, [(s * 1.36, 2.72, 3.1), (s * 1.72, 3.92, 5.2), (s * 1.38, 2.2, 5.0), (s * 1.2, 1.7, 3.4)], B, (s, 0, 0)); face(m, [(s * 1.36, 2.72, 3.1), (s * 1.72, 3.92, 5.2), (s * 1.38, 2.2, 5.0), (s * 1.2, 1.7, 3.4)], C, (-s, 0, 0))
    # No alto, o soldado de joelho avançado erguendo a tocha.
    alto = tronco_corpo(1.05, B) + perna((-.09, 0, .92), (-.13, .38, .86), (-.13, .40, .42), 0, 1.05, B) + perna((.09, 0, .92), (.12, -.20, .50), (.13, -.52, .12), 0, 1.05, B) + braco((-.19, 0, 1.43), (-.42, -.10, 1.24), (-.56, -.16, 1.0), 1.05, B) + braco((.19, 0, 1.43), (.27, .05, 1.72), (.20, .10, 2.0), 1.05, B) + [osso((.20, .10, 1.95), (.20, .12, 2.18), .025, .05, C, k=.01), bola((.20, .08, 2.28), (.06, .10, .08), C, k=.03)] + cabeca((0, .03, 1.665), (-10, 0, 0), False, C) + capacete(cor=C)
    figura(b, alto, 0, .95, 12.92, 0, 1.62, B, 4, .034)
    # Largo central de mosaico, mastros, bancos e o arvoredo que o satélite mostra em volta.
    L = lambda x, y: local(centro, giro, 1545 + x, 662 + y); q = Malha(); k = "#c4bcab"; prisma_poli(q, [L(*a) for a in ((-11, -14), (16, -11), (14, 17), (-13, 14))], -.10, .06, k, k); q.salvar("mausoleu_piso"); malha("mausoleu_piso", tex="nm_r_mosaico", escala_uv=-1.6)
    faixa(p, [L(*a) for a in ((-10, -13), (15, -10), (13, 16), (-12, 13), (-10, -13))], .3, .068, "#5d5952")
    for x in (-5.6, -6.8, 5.6): tronco(p, (x, 4.6, 0), (x, 4.6, 8.5), .06, .035, "#3f6b52", 8); circ(x, 4.6, .15); prisma_poli(p, roda(.3, 10, x, 4.6), 0, .15, GS)
    for x, y, r in ((-9.5, 0, 90), (12.2, 3, -90), (0, 14.4, 180), (6, -10.6, 0)): a, c = L(x, y); banco_praca(p, a, c, r)
    T = [(-25, -25), (-12, -31), (-2, -27), (8, -30), (19, -31), (28, -24), (-23, -8), (-34, 0), (-29, 14), (-19, 5), (22, 5), (33, -9), (31, 25), (2, 23), (-11, 33), (13, 38), (-17, 20), (24, 14)]; E = ("jambolao", "inga", "figueira", "jambolao", "inga", "ipe")
    for x, y in T: a, c = L(x, y); canteiro(p, v, roda(1.3, 12, a, c), g, .22, n=7); circ(a, c, .8)
    plantar([(1512, 616), (1587, 629), (1583, 716), (1508, 703)], [(g.uniform(9.5, 13.5), 1545 + x, 662 + y, "fixa:" + E[i % 6]) for i, (x, y) in enumerate(T)])
    for x, y in ((-14, -15), (18, -13), (16, 19), (-15, 16)): poste_globo(p, *L(x, y), 4.6)
    for x, y in ((-6.5, -5), (6.5, -5), (-6.8, 2), (6.8, 2)): [folhagem_baixa(v, x + g.uniform(-.8, .8), y + g.uniform(-.8, .8), g, g.uniform(.6, 1.1), 11, VERDE) for _ in range(10)]
    tex_placa("nm-ariosto", ["PREFEITURA MUNICIPAL", "DR. ARIOSTO PEREIRA", "GUIMARÃES", "28 DE ABRIL DE 1999"], fundo=(92, 78, 52), cor=(206, 190, 146), tam=22)
    ax, ay = L(27, 32); pedestal_curvo(p, ax, ay, "nm_ariosto"); busto(b2, ax, ay, 1.62, 0, 1.0, "#5e5852", cabelo="#4b4641", calvo=True)
    b.salvar("mausoleu_bronze_a"); malha("mausoleu_bronze_a"); b2.salvar("mausoleu_bronze_b"); malha("mausoleu_bronze_b"); p.salvar("mausoleu_pedra"); malha("mausoleu_pedra"); v.salvar("mausoleu_plantas"); malha("mausoleu_plantas", somente_perto=True)
    salvar("mausoleu-soldado-constitucionalista", titulo="Mausoléu do Soldado Constitucionalista (Praça José Bonifácio)", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=60, distancia_lod=110, excluir_pontos=[[1541, 705]], sem_arvores=[[0, 0, 14]], spawn={"pos_local": [3, 8], "park_local": [0, 58], "foto_frente_local": [-7, 10], "foto_frente_altura": 2, "foto_iso_local": [14, 16], "foto_iso_altura": 12})


def gaffree_e_guinle():
    """Praça Barão do Rio Branco: os fundadores das Docas no alto, a proa de bronze com carregadores e as figuras sentadas."""
    centro, giro = [1327, 164], 97.; g = random.Random(46); b, b2, p, v = Malha(), Malha(), Malha(), Malha(); GR, GC, GS, PR, B, C = "#bfa995", "#ccb8a4", "#a79280", "#6f6c66", "#3c4540", "#282f2b"
    for i, (a, c) in enumerate(((5.6, 5.4), (5.0, 4.7), (4.4, 4.0))): cubo(p, -a, a, -3.6 + i * .3, c, i * .18, .18 + i * .18, PR, "#7d7a73")
    cubo(p, -2.5, 2.5, -2.3, 2.6, .54, .95, GS, GC); cubo(p, -2.2, 2.2, -2.0, 2.3, .95, 2.0, GR); cubo(p, -2.35, 2.35, -2.15, 2.45, 2.0, 2.2, GC); cubo(p, -1.2, 1.2, 2.3, 3.6, .54, 1.75, GR, GC)
    for s in (-1, 1): cubo(p, *sorted((s * 2.2, s * 4.5)), -1.1, 1.1, .54, 1.9, GR); cubo(p, *sorted((s * 2.2, s * 4.65)), -1.22, 1.22, 1.9, 2.08, GC); cubo(p, *sorted((s * 2.2, s * 4.75)), -1.35, 1.35, .54, .85, GS)
    # Corpo canelado com ombros redondos, cimalha e o pedestal do alto.
    cubo(p, -1.55, 1.55, -1.45, 1.45, 2.2, 5.0, GR); cubo(p, -1.72, 1.72, -1.62, 1.62, 5.0, 5.25, GC)
    for s in (-1, 1):
        for t in (-1, 1):
            cubo(p, *sorted((s * 1.25, s * 1.68)), *sorted((t * 1.15, t * 1.58)), 2.2, 5.0, GC)
        for y in (-.75, -.45, -.15, .15, .45, .75): cubo(p, *sorted((s * 1.55, s * 1.60)), y - .08, y + .08, 3.1, 4.9, GC)
        cubo(p, *sorted((s * 1.55, s * 1.75)), -.62, .62, 2.6, 3.2, GC)
    arco = [(1.62 * math.cos(i * math.pi / 18), 5.25 + 1.30 * math.sin(i * math.pi / 18)) for i in range(19)]
    for t in (-1, 1): face(p, [(x, t * 1.45, z) for x, z in arco], GR, (0, t, 0))
    for (x0, z0), (x1, z1) in zip(arco, arco[1:]): face(p, [(x0, -1.45, z0), (x0, 1.45, z0), (x1, 1.45, z1), (x1, -1.45, z1)], GC, (x0 + x1, 0, z0 + z1 - 10.4))
    cubo(p, -1.05, 1.05, -1.0, 1.0, 6.3, 6.85, GR); cubo(p, -1.15, 1.15, -1.1, 1.1, 6.85, 7.0, GC); cubo(p, -.98, .98, -.95, .95, 7.0, 7.12, C); ret(-4.75, 4.75, -1.35, 1.35); ret(-2.5, 2.5, -2.3, 2.6); ret(-1.2, 1.2, 2.3, 4.9)
    tex_placa("nm-docas-a", ["CÂNDIDO GAFFRÉE", "EDUARDO GUINLE"], w=320, h=128, fundo=(191, 169, 149), cor=(88, 72, 58), tam=30, borda=(191, 169, 149)); tex_placa("nm-docas-b", ["1888 - 1926", "AOS SEUS FUNDADORES", "HOMENAGEM", "DA", "COMPANHIA DOCAS DE SANTOS"], w=320, h=176, fundo=(191, 169, 149), cor=(88, 72, 58), tam=24, borda=(191, 169, 149))
    painel((-1.0, 1.45), (1.0, 1.45), 5.4, 6.1, "nm_docas_a", off=.012); painel((1.05, -1.45), (-1.05, -1.45), 5.32, 6.35, "nm_docas_b", off=.012)
    # Atrás, o relevo do cais com a fila de homens.
    cubo(p, -1.15, 1.15, -1.52, -1.45, 2.5, 4.85, C); [face(p, [(-1.1 + i * .17, -1.53, 3.55 - i * .012), (-1.0 + i * .17, -1.53, 3.55 - i * .012), (-1.0 + i * .17, -1.53, 3.05), (-1.1 + i * .17, -1.53, 3.05)], "#4f5a53", (0, -1, 0)) for i in range(12)]; face(p, [(-1.1, -1.53, 3.0), (1.1, -1.53, 3.0), (1.1, -1.53, 2.8), (-1.1, -1.53, 2.6)], "#56625a", (0, -1, 0))
    # Proa: casco de bronze que avança do pedestal, com voluta, sacos de café e três carregadores.
    sec = []; n = 11
    for i in range(n + 1): t = i / n; w = 1.28 * (1 - t ** 2.4) + .02; y = 1.5 + 3.1 * t; ztop = 2.75 + .55 * t ** 2; zq = 1.80 + .30 * t ** 3; sec.append([(w * u, y - .35 * (1 - h) * t, zq + (ztop - zq) * h) for u, h in ((.06, 0), (.55, .12), (.84, .42), (.97, .74), (1.0, 1.0))])
    for s in (-1, 1):
        for q0, q1 in zip(sec, sec[1:]):
            for j in range(4): face(b, [(s * q0[j][0], *q0[j][1:]), (s * q1[j][0], *q1[j][1:]), (s * q1[j + 1][0], *q1[j + 1][1:]), (s * q0[j + 1][0], *q0[j + 1][1:])], ("#4a554e", "#414b45", "#4a554e", "#38413c")[j], (s, .3, .1 * j - .2))
            tronco(b, (s * q0[4][0], *q0[4][1:]), (s * q1[4][0], *q1[4][1:]), .05, .05, C, 6)
    for q0, q1 in zip(sec, sec[1:]): face(b, [(-q0[3][0], *q0[3][1:]), (q0[3][0], *q0[3][1:]), (q1[3][0], *q1[3][1:]), (-q1[3][0], *q1[3][1:])], C, (0, 0, 1))
    for i in range(16): a = -math.pi / 2 + i * .55; r = .34 - i * .017; a2 = a + .55; r2 = r - .017; tronco(b, (0, 4.45 + r * math.cos(a), 3.62 + r * math.sin(a)), (0, 4.45 + r2 * math.cos(a2), 3.62 + r2 * math.sin(a2)), .09, .085, B, 7)
    sacos = [bola((x, y, z), (.46, .30, .15), "#454f49", k=.02, giro=(0, 0, r)) for x, y, z, r in ((-.35, 3.0, 2.80, 10), (.42, 3.0, 2.80, -14), (0, 3.45, 2.85, 5), (0, 3.05, 3.05, 20), (.05, 3.3, 3.10, -10), (0, 3.15, 3.32, 4), (.1, 2.5, 2.75, 0))]; longe(b, sacos, .05, B, 0, 3, 1.5, oclusao=.6)
    tanga = [osso((-.08, 0, .95), (-.11, .04, .62), .15, .17, C, k=.05), osso((.08, 0, .95), (.11, .0, .62), .15, .17, C, k=.05)]; saco = lambda z, y: [bola((0, y, z), (.42, .26, .17), "#4d5751", k=.02)]
    ergue = lambda: braco((-.19, 0, 1.43), (-.36, .05, 1.66), (-.25, .02, 1.90), 1.06, B) + braco((.19, 0, 1.43), (.36, .05, 1.66), (.25, .02, 1.90), 1.06, B); anda = perna((-.09, 0, .92), (-.11, .24, .52), (-.12, .18, .09), 0, 1.06, B) + perna((.09, 0, .92), (.11, -.06, .5), (.12, -.36, .15), 0, 1.06, B)
    figura(b, tronco_corpo(1.08, B) + tanga + anda + ergue() + saco(1.98, .0) + cabeca((0, .06, 1.65), (18, 0, 0), False, C), -.72, 1.95, 2.55, 12, 1.12, B, 8); figura(b, tronco_corpo(1.08, B) + tanga + anda + braco((-.19, 0, 1.43), (-.26, .30, 1.20), (-.18, .55, 1.02), 1.06, B) + braco((.19, 0, 1.43), (.26, .30, 1.20), (.18, .55, 1.02), 1.06, B) + cabeca((0, .08, 1.65), (20, 0, 0), False, C), .10, 1.9, 2.55, 0, 1.12, B, 34); figura(b, tronco_corpo(1.08, B) + tanga + anda + ergue() + saco(1.98, .0) + cabeca((0, .06, 1.65), (18, 0, 0), False, C), .82, 2.35, 2.6, -14, 1.15, B, 14)
    # Figuras sentadas nas pontas, de costas para grandes volutas: Mercúrio e a mulher do pergaminho.
    sent = lambda c=B: perna((-.09, 0, .92), (-.13, .42, .90), (-.13, .44, .46), 0, 1.05, c) + perna((.09, 0, .92), (.13, .40, .92), (.10, .52, .46), 0, 1.05, c)
    for s in (-1, 1):
        for y0, y1, r, cor in ((-.62, .62, .55, GR), (-.70, .70, .30, GC), (-.76, .76, .15, GR)): tronco(p, (s * 2.95, y0, 2.62), (s * 2.95, y1, 2.62), r, r, cor, 24); [face(p, [(s * 2.95 + r * math.cos(i * math.tau / 24), y, 2.62 + r * math.sin(i * math.tau / 24)) for i in range(24)], cor, (0, d, 0)) for y, d in ((y0, -1), (y1, 1))]
        cubo(p, *sorted((s * 3.2, s * 4.0)), -.55, .55, 2.08, 2.62, GC)
    mulher = tronco_corpo(.98, B, True) + sent() + [osso((-.12, .15, .92), (-.14, .44, .88), .14, .13, B, k=.06), osso((.12, .15, .92), (.12, .44, .88), .14, .13, B, k=.06), osso((0, .46, .86), (0, .50, .44), .17, .22, B, k=.06), osso((0, -.08, 1.42), (0, -.18, .95), .17, .22, C, k=.05), bola((0, -.02, 1.74), (.115, .135, .08), C, k=.02), osso((-.34, .34, 1.02), (.34, .34, 1.06), .055, .055, C, k=.01)] + braco((-.18, 0, 1.43), (-.32, .12, 1.18), (-.14, .34, 1.12), .95, B) + braco((.18, 0, 1.43), (.32, .12, 1.18), (.14, .34, 1.14), .95, B) + cabeca((0, .02, 1.665), (4, 0, 0), False, C, True)
    merc = tronco_corpo(1.05, B) + sent() + [osso((0, -.05, 1.44), (.10, -.16, .92), .13, .18, C, k=.05), osso((.12, .1, .90), (.18, .32, .5), .10, .06, C, k=.04), bola((0, 0, 1.755), (.115, .135, .06), C, k=.012), osso((-.40, .10, 1.10), (.30, .62, .98), .025, .02, C, k=.01)] + [bola((q * .13, -.04, 1.83), (.02, .09, .06), C, k=.012) for q in (-1, 1)] + braco((-.19, 0, 1.43), (-.34, .10, 1.18), (-.16, .30, 1.08), 1.05, B) + braco((.19, 0, 1.43), (.32, .18, 1.18), (.12, .50, 1.04), 1.05, B) + cabeca((0, .03, 1.665), (14, 0, -12), False, C)
    figura(b2, mulher, 3.70, 0, 2.62 - .80 * 1.18, -90, 1.18, B, 0, .036, pregas(17, .010, .4, 1.0)); figura(b2, merc, -3.70, 0, 2.62 - .80 * 1.18, 90, 1.18, B, 0, .036)
    # No alto, Gaffrée sentado na poltrona e Guinle em pé ao lado, olhando para o cais.
    terno = lambda: [osso((-.10, .10, 1.42), (-.03, .13, 1.12), .025, .02, C, k=.008), osso((.10, .10, 1.42), (.03, .13, 1.12), .025, .02, C, k=.008), osso((0, 0, 1.12), (0, -.01, .82), .17, .19, B, k=.05)]
    figura(b2, tronco_corpo(1.06, B) + terno() + perna((-.09, 0, .92), (-.13, .42, .90), (-.13, .46, .46), 0, 1.06, B, B) + perna((.09, 0, .92), (.05, .44, 1.0), (-.10, .74, .70), 0, 1.06, B, B) + braco((-.19, 0, 1.43), (-.34, .08, 1.18), (-.22, .34, 1.10), 1.06, B, B) + braco((.19, 0, 1.43), (.34, .08, 1.18), (.12, .34, 1.12), 1.06, B, B) + cabeca((0, .02, 1.665), (0, 0, 0), True, C), .42, -.18, 7.12 - .42 * 1.18, 0, 1.18, B, 0, .034)
    longe(b2, [caixa((.42, -.22, 7.42), (.42, .38, .30), .10, C, k=.05), caixa((.42, -.60, 7.85), (.44, .12, .42), .10, C, k=.05)] + [osso((.42 + q * .42, -.5, 7.82), (.42 + q * .44, .12, 7.78), .09, .10, C, k=.04) for q in (-1, 1)], .05, C, .42, -.2, 7)
    figura(b2, tronco_corpo(1.06, B) + terno() + perna((-.09, 0, .92), (-.11, .04, .5), (-.12, .0, .09), 0, 1.06, B, B) + perna((.09, 0, .92), (.11, .08, .5), (.13, .14, .09), 0, 1.06, B, B) + braco((-.19, 0, 1.43), (-.30, -.02, 1.16), (-.24, .10, .94), 1.06, B, B) + braco((.19, 0, 1.43), (.38, -.04, 1.24), (.52, -.10, 1.06), 1.06, B, B) + cabeca((0, .02, 1.665), (0, 0, 8), True, C), -.45, -.05, 7.10, 0, 1.18, B, 0, .034)
    # Praça redonda: piso claro no centro, quatro gramados em gomo, passeio de mosaico e árvores ao sul e a leste.
    L = lambda x, y: local(centro, giro, x, y); q = Malha(); k = "#c4bcab"; prisma_poli(q, roda(24.5, 48), -.10, .05, k, k); q.salvar("docas_piso"); malha("docas_piso", tex="nm_r_mosaico", escala_uv=-1.6); prisma_poli(p, roda(10.5, 36), -.1, .065, "#b9b1a2")
    for r in (11, 23.6): faixa(p, roda(r, 60) + [(r, 0)], .35, .075, "#5d5952")
    for i in range(4):
        a0, a1 = math.radians(i * 90 + 12), math.radians(i * 90 + 78)
        for j in range(6): t0, t1 = a0 + (a1 - a0) * j / 6, a0 + (a1 - a0) * (j + 1) / 6; prisma_poli(p, [(13 * math.cos(t0), 13 * math.sin(t0)), (21 * math.cos(t0), 21 * math.sin(t0)), (21 * math.cos(t1), 21 * math.sin(t1)), (13 * math.cos(t1), 13 * math.sin(t1))], -.1, .18, "#c9c3b6", "#76933f")
        for _ in range(70): t, r = g.uniform(a0 + .05, a1 - .05), g.uniform(13.5, 20.5); folhagem_baixa(v, r * math.cos(t), r * math.sin(t), g, g.uniform(.35, .55), 7, VERDE)
        a = math.radians(i * 90); x, y = 17 * math.cos(a + .17), 17 * math.sin(a + .17); banco_praca(p, x, y, math.degrees(a) + 90); poste_globo(p, 12 * math.cos(a + .2), 12 * math.sin(a + .2), 4.6)
    T = [(1309, 178, "inga"), (1314, 183, "jambolao"), (1321, 183.5, "inga"), (1343, 153, "jambolao"), (1345, 162, "inga"), (1344, 172, "figueira"), (1337, 180, "inga"), (1337, 146.5, "imperial"), (1311, 151, "imperial"), (1306, 160, "ipe")]
    for x, y, _ in T: circ(*L(x, y), .7)
    plantar([(1327 + 28 * math.cos(i * math.tau / 24), 164 + 28 * math.sin(i * math.tau / 24)) for i in range(24)], [(g.uniform(9, 13), x, y, "fixa:" + e) for x, y, e in T])
    b.salvar("docas_proa"); malha("docas_proa"); b2.salvar("docas_figuras"); malha("docas_figuras"); p.salvar("docas_pedra"); malha("docas_pedra"); v.salvar("docas_plantas"); malha("docas_plantas", somente_perto=True)
    salvar("gaffree-e-guinle", titulo="Cândido Gaffrée e Eduardo Guinle (Praça Barão do Rio Branco)", centro=centro, giro_graus=giro, raio_visivel=460, raio_colisao=32, distancia_lod=110, excluir_pontos=[[1348.6, 147.8], [1327.8, 145.4], [1328, 145], [1323, 186], [1311, 156]], sem_arvores=[[0, 0, 12]], spawn={"pos_local": [3, 8], "park_local": [0, 30], "foto_frente_local": [6, 9], "foto_frente_altura": 2, "foto_iso_local": [12, 14], "foto_iso_altura": 10})


LUGARES = {"xavier-da-silveira": xavier_da_silveira, "quintino-de-lacerda": quintino_de_lacerda, "pele-soco-no-ar": pele_soco_no_ar, "mausoleu-soldado-constitucionalista": mausoleu_1932, "gaffree-e-guinle": gaffree_e_guinle}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES:
        LUGARES[s]()
