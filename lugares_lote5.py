#!/usr/bin/env python3
"""Quinto lote: monumentos da orla da Aparecida e do Canal 6. Mesmo uso de lugares_lote4.py.

python3 lugares_lote5.py [slug ...] e depois python3 compilar_marcos.py
"""

from __future__ import annotations

import math
import random
import sys

from PIL import Image, ImageDraw

from compilar_marcos import DADOS, _ruido, np
from esculpir import bola, caixa, corrente, esculpir, osso
from lugares_lote1 import circ, malha, painel, ret, salvar, tronco
from lugares_lote2 import cubo, junta, prisma_poli
from lugares_lote3 import grava, texto
from lugares_lote4 import cabeca, cerca_viva, dedos, move
from malha_util import Malha, rgb


def anel(r, n=40, ry=None):
    return [(r * math.cos(i * math.tau / n), (ry or r) * math.sin(i * math.tau / n)) for i in range(n)]


def pousa(pecas, x, z, folga=.0):
    """Profundidade da frente do corpo num ponto, para assentar medalhas e lapelas."""
    y = np.arange(-.05, .45, .004); P = np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1); d = pecas[0][0](P)
    for g, _, k in pecas[1:]:  # mesma emenda macia de esculpir
        e = g(P); h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d + (e - d) * h - k * h * (1 - h)
    k = np.where(d < 0)[0]
    return float(y[k[-1]] if len(k) else 0) + folga


def rosto(Z, C2, cabelo=True):
    """Cabeça de busto em tamanho heroico, com centro em Z."""
    p = [bola((0, -.015, Z + .04), (.148, .178, .168), k=.05), bola((0, .035, Z - .085), (.124, .132, .122), k=.06), bola((0, .145, Z - .175), (.048, .034, .034), k=.03), osso((0, .152, Z + .045), (0, .192, Z - .035), .014, .023, k=.02), bola((0, .158, Z - .092), (.050, .024, .012), k=.012), bola((0, .154, Z - .118), (.044, .024, .013), k=.012)]
    for s in (-1, 1):
        p += [bola((s * .020, .182, Z - .042), (.017, .018, .014), k=.012), osso((s * .020, .163, Z + .072), (s * .100, .122, Z + .066), .016, .012, k=.018), bola((s * .056, .134, Z + .026), (.030, .020, .019), C2, k=.006), osso((s * .030, .150, Z + .036), (s * .084, .124, Z + .032), .006, .006, k=.006), bola((s * .085, .100, Z - .045), (.043, .045, .042), k=.04), bola((s * .158, -.015, Z - .005), (.020, .042, .058), k=.01), bola((s * .162, -.010, Z), (.012, .024, .036), C2, k=.004)]
    return p + ([bola((0, -.045, Z + .095), (.160, .168, .132), C2, k=.012), bola((0, -.10, Z), (.135, .10, .14), C2, k=.02)] if cabelo else [])


# ---------------------------------------------------------------- Tamandaré
def tex_tamandare():
    g = random.Random(3); im = Image.new("RGB", (256, 256), (44, 52, 52)); d = ImageDraw.Draw(im)
    for _ in range(1100):
        x, y, r = g.randrange(256), g.randrange(256), g.choice((0, 1, 1, 2)); d.ellipse((x, y, x + r, y + r), fill=g.choice(((96, 108, 104), (150, 158, 152), (28, 34, 36))))
    im.save(DADOS / "marco-orla-granito-verde.png")
    im = Image.new("RGB", (512, 320), (112, 106, 86)); d = ImageDraw.Draw(im); c = (66, 62, 48); d.rectangle((8, 8, 503, 311), outline=(142, 136, 112), width=6)
    for y, t, k in ((60, "JOAQUIM MARQUES LISBOA", 40), (106, "ALMTE MARQUÊS DE TAMANDARÉ", 36), (150, "*", 40), (192, "A CIDADE DE SANTOS", 40), (236, "A MARINHA", 38), (280, "13-12-1957", 28)):
        texto(d, (256, y), t, k, c, 460)
    _ruido(im, 6, np.random.default_rng(1)).save(DADOS / "marco-orla-tamandare.png")


def tamandare():
    """Almirante de barba cheia, dragonas e medalhas, sobre pedestal de granito verde-escuro."""
    tex_tamandare(); B, C1, C2 = "#6b635a", "#857b6e", "#4c463f"; m, p = Malha(), Malha(); Z = .765; g = random.Random(4)
    corpo = [osso((-.32, -.03, .36), (.32, -.03, .36), .115, .115, k=.12), bola((0, -.01, .26), (.30, .185, .25), k=.1), osso((0, -.01, .02), (0, -.01, .26), .16, .24, k=.12), osso((0, -.03, .44), (0, .0, .60), .150, .135, k=.07), osso((0, -.03, .44), (0, .0, .60), .150, .135, k=.07)]; f = lambda x, z, e=.0: (x, pousa(corpo, x, z, e), z)
    gola = sum([[osso(f(s * .02, .53, .012), f(s * .12, .55, .004), .026, .026, C1, k=.006)] + [osso(f(s * x0, z0, .004), f(s * x1, z1, .004), .013, .013, C1, k=.004) for x0, z0, x1, z1 in ((.05, .47, .09, .38), (.09, .38, .07, .26), (.07, .26, .05, .14))] for s in (-1, 1)], []) + [bola(f(s * .035, z, .004), (.013, .012, .013), C1, k=.003) for s in (-1, 1) for z in (.42, .34, .26, .18, .10)]
    drag = sum([[bola((s * .39, -.03, .44), (.125, .125, .035), C1, k=.012)] + [osso((s * .39 + .118 * math.cos(a), -.03 + .118 * math.sin(a), .43), (s * .40 + .130 * math.cos(a), -.03 + .130 * math.sin(a), .33), .016, .014, C1, k=.006) for a in (i * math.tau / 16 for i in range(16))] for s in (-1, 1)], [])
    med = sum([[bola(f(x, z, .004), (e, .014, e), C1, k=.003), bola(f(x, z, .016), (e * .45, .010, e * .45), C2, k=.002)] for x, z, e in ((-.15, .34, .032), (-.22, .30, .028), (-.13, .23, .036), (-.20, .19, .028), (.15, .34, .032), (.21, .27, .028), (.13, .19, .036), (0, .47, .026))], []) + [osso(f(*a, .004), f(*b, .004), .010, .010, C1, k=.003) for a, b in zip(((.29, .40), (.25, .30), (.17, .24), (.09, .25)), ((.25, .30), (.17, .24), (.09, .25), (.04, .32)))]
    barba = [bola((0, .105, Z - .145), (.138, .112, .118), C2, k=.02), bola((0, .125, Z - .215), (.105, .080, .060), C2, k=.03)] + [osso((s * .010, .178, Z - .070), (s * .085, .135, Z - .105), .024, .020, C1, k=.010) for s in (-1, 1)] + [bola((s * .130, .035, Z - .09), (.034, .06, .09), C2, k=.02) for s in (-1, 1)] + [bola((s * .128, .0, Z + .07), (.036, .085, .075), C2, k=.02) for s in (-1, 1)]
    crespo = lambda P: .006 * np.sin(62 * P[..., 0] + 2 * np.sin(40 * P[..., 2])) * np.sin(55 * P[..., 2] + 20 * P[..., 1]) * np.exp(-((P[..., 2] - Z + .15) / .10) ** 2) * np.clip((P[..., 1] - .02) * 12, 0, 1)
    esculpir(m, corpo + drag + rosto(Z, C2) + barba, .0185, B, relevo=crespo, chao=0., onde=(0, 0, 1.62, 0), oclusao=.6, brilho=.24)
    esculpir(m, gola + med, .0095, C1, onde=(0, 0, 1.62, 0), oclusao=0., brilho=.24)  # à parte, em malha fina: medalhas e galões somem na malha do corpo
    p.loft([(.0, .52, .46), (.12, .50, .44), (.12, .37, .33), (1.38, .47, .42)], "#ffffff"); cubo(p, -.53, .53, -.48, .48, 1.38, 1.62, "#ffffff", "#ffffff"); p.salvar("tamandare_pedestal"); malha("tamandare_pedestal", tex="orla_granito_verde", escala_uv=.6); m.salvar("tamandare_busto"); malha("tamandare_busto")
    painel((-.31, .435), (.31, .435), .82, 1.24, "orla_tamandare", off=.03)
    cerca_viva("tamandare_cerca", 1.7, 2.3, .34, semente=21, n=700); malha("tamandare_cerca"); circ(0, 0, .6)
    salvar("almirante-tamandare", titulo="Busto do Almirante Tamandaré (orla da Aparecida)", centro=[2265.3, 5061.0], giro_graus=37, raio_visivel=300, raio_colisao=5, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 5]],
           spawn={"pos_local": [0, 4.6], "park_local": [3, -34], "foto_frente_local": [.5, 4.4], "foto_frente_altura": 1.9, "foto_iso_local": [4, 4], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Os Imigrantes
def tex_os_imigrantes():
    im = Image.new("RGB", (512, 512), (38, 44, 42)); d = ImageDraw.Draw(im); g = random.Random(8)
    for _ in range(1500):
        x, y = g.randrange(512), g.randrange(512); d.point((x, y), fill=g.choice(((80, 88, 84), (24, 28, 28))))
    c = (150, 154, 148); [texto(d, (256, y), t, 27, c, 470) for y, t in ((210, "OS IMIGRANTES"), (256, "LECY BELTRAN"), (302, "2000"))]; im.save(DADOS / "marco-orla-chegada.png")
    from PIL import ImageFont
    im = Image.new("RGB", (384, 256), (52, 50, 44)); d = ImageDraw.Draw(im); F = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", 74); d.text((150, 74), "Os", font=F, fill=(186, 156, 92), anchor="mm"); d.text((192, 172), "Imigrantes", font=F.font_variant(size=72), fill=(186, 156, 92), anchor="mm"); im.save(DADOS / "marco-orla-assinatura.png")


def os_imigrantes():
    """Placa de bronze em relevo com um casal, o filho e as bagagens, entre colunas de granito escuro."""
    tex_os_imigrantes(); G, B = "#2c3331", "#4d4a42"; m = Malha(); z0 = 1.65
    for x0, x1, h in ((-1.28, -.78, z0), (.62, 1.12, z0), (.90, 1.24, 3.75)):
        cubo(m, x0, x1, -.20 if h < 3 else -.24, .20 if h < 3 else .16, 0, h, G, "#3d4643"); [cubo(m, x0 + (x1 - x0) * t - .006, x0 + (x1 - x0) * t + .006, .20 if h < 3 else .16, .203 if h < 3 else .163, 0, h, "#535d59") for t in (.33, .66)]
    cubo(m, -1.12, .90, -.10, .06, z0, z0 + 1.85, G, "#3d4643"); cubo(m, -1.08, .86, .06, .10, z0 + .04, z0 + 1.81, "#3a3831", "#56534a")
    for x0, x1, z1, z2 in ((-1.08, .86, .04, .10), (-1.08, .86, 1.75, 1.81), (-1.08, -1.02, .04, 1.81), (.80, .86, .04, 1.81)):
        cubo(m, x0, x1, .10, .125, z0 + z1, z0 + z2, "#5a564c")
    A = lambda pecas: [((lambda P, f=f: f(P * np.array([1, 1.7, 1]))), c, k) for f, c, k in pecas]  # achata as figuras no relevo
    L = "#6a665a"; homem = [osso((0, 0, .98), (0, 0, 1.32), .13, .15, k=.08), bola((0, 0, 1.30), (.21, .12, .12), k=.06)] + sum([corrente([(s * .09, 0, .95, .10), (s * .11, .02, .10, .08), (s * .13, .08, .04, .05)], k=.03) for s in (-1, 1)], []) + corrente([(-.22, 0, 1.36, .07), (-.27, .04, 1.08, .06), (-.10, .12, 1.12, .05)], L, k=.02) + corrente([(.22, 0, 1.36, .07), (.27, .02, 1.05, .06)], L, k=.02) + cabeca((0, .02, 1.66), (0, 0, -10), True, B) + [osso((s * .10, .11, 1.42), (s * .03, .14, 1.08), .030, .018, L, k=.01) for s in (-1, 1)] + [osso((-.10, .10, 1.0), (.10, .10, 1.0), .025, .025, L, k=.008)] + [bola((0, .03, 1.76), (.12, .13, .035), B, k=.01), bola((0, .12, 1.735), (.09, .07, .012), B, k=.01)]
    mulher = [osso((0, 0, 1.0), (0, 0, 1.28), .11, .13, k=.08), osso((0, 0, .98), (0, 0, .14), .13, .27, k=.08), bola((0, 0, .05), (.16, .12, .06), k=.03)] + corrente([(-.18, 0, 1.33, .062), (-.24, .05, 1.10, .052), (-.08, .13, 1.0, .045)], L, k=.02) + corrente([(.18, 0, 1.33, .062), (.27, .03, 1.08, .052), (.36, .05, .88, .042)], L, k=.02) + cabeca((0, .02, 1.60), (0, 0, -8), False, B, coque=True) + [osso((-.12, .10, 1.0), (.12, .10, 1.0), .035, .035, L, k=.01), osso((-.20, .20, .26), (.20, .20, .26), .035, .035, L, k=.01)] + [osso((x * .4, .125, .94), (x, .245, .10), .012, .022, L, k=.012) for x in (-.18, -.09, 0, .09, .18)] + [osso((s * .10, .10, 1.42), (s * .02, .13, 1.22), .025, .02, L, k=.01) for s in (-1, 1)]
    menino = [osso((0, 0, .95), (0, 0, 1.30), .14, .14, k=.08)] + sum([corrente([(s * .09, 0, .95, .10), (s * .10, .02, .10, .07), (s * .11, .08, .04, .06)], k=.03) + corrente([(s * .18, 0, 1.33, .07), (s * .30, .03, 1.14, .06), (s * .34, .05, .95, .05)], L, k=.02) for s in (-1, 1)], []) + cabeca((0, .02, 1.66), (0, 0, 6), False, B, chapeu=B)
    for q, x, e in ((homem, -.50, .86), (mulher, -.12, .84), (menino, .33, .56)):
        esculpir(m, A(q), .032, "#5d594e", onde=(x, .115, z0 + .14, 0), esc=e, oclusao=.55, brilho=.18)
    for x0, x1, h, y in ((-1.0, -.78, .62, .17), (-.95, -.80, .86, .15), (.52, .78, .60, .17)):  # baús e malas
        cubo(m, x0, x1, .10, y, z0 + .10, z0 + h, "#4a473e", "#625e53"); cubo(m, x0 - .01, x1 + .01, .10, y + .012, z0 + h * .55, z0 + h * .60, "#6a665a")
    cubo(m, -1.02, .80, .10, .20, z0 + .08, z0 + .15, "#56524a", "#6a665a")
    painel((.02, .10), (.80, .10), z0 + 1.16, z0 + 1.68, "orla_assinatura", off=.008)
    t = Malha(); cubo(t, -.52, .52, -.42, .42, 0, .10, G); junta(m, t, .05, 2.9, 0); m.salvar("os_imigrantes"); malha("os_imigrantes"); q = Malha(); q.quad((-.47, 2.52, .104), (.57, 2.52, .104), (.57, 3.28, .104), (-.47, 3.28, .104), "#ffffff"); q.salvar("os_imigrantes_placa"); malha("os_imigrantes_placa", tex="orla_chegada", escala_uv=-1.04)
    for i, (x, w) in enumerate(((-1.6, 1.5), (1.7, 1.7))):
        cerca_viva(f"os_imigrantes_cerca{i}", .0, w * .55, .55, semente=30 + i, n=500); malha(f"os_imigrantes_cerca{i}", x * .8, -.95)
    ret(-1.3, 1.26, -.26, .26)
    salvar("os-imigrantes", titulo="Os Imigrantes (orla da Aparecida)", centro=[2584, 5336.5], giro_graus=226, raio_visivel=320, raio_colisao=6, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 5]],
           spawn={"pos_local": [0, 5.4], "park_local": [3, 30], "foto_frente_local": [0, 5.4], "foto_frente_altura": 2, "foto_iso_local": [4, 5], "foto_iso_altura": 3})


# ---------------------------------------------------------------- Santos Dumont
def tex_dumont():
    im = Image.new("RGB", (512, 420), (138, 136, 130)); d = ImageDraw.Draw(im); c = (40, 40, 38); d.rectangle((8, 8, 503, 411), outline=(84, 82, 78), width=6)
    texto(d, (256, 60), "ALBERTO SANTOS DUMONT", 42, c, 460); texto(d, (256, 112), "1873 - 1932", 30, c); [texto(d, (256, 178 + i * 44), t, 28, c, 450) for i, t in enumerate(("", "SANTOS", "1990"))]
    _ruido(im, 5, np.random.default_rng(2)).save(DADOS / "marco-orla-dumont.png")


def dumont():
    """Santos Dumont de chapéu de aba caída, num pedestal curvo dentro do canteiro redondo de pedrinhas, com mastros."""
    tex_dumont(); B, C1, C2 = "#59545a", "#6d676d", "#403c42"; m, p = Malha(), Malha(); Z = .72
    corpo = [osso((-.36, -.03, .33), (.36, -.03, .33), .066, .066, k=.10), bola((0, -.01, .22), (.27, .15, .22), k=.1), osso((0, -.01, .0), (0, -.01, .22), .14, .20, k=.10), osso((0, -.03, .38), (0, .0, .60), .100, .092, k=.06)]
    f = lambda x, z, e=.0: (x, pousa(corpo, x, z, e), z); gola = sum([[osso(f(s * .018, .475, .010), f(s * .085, .52, .0), .034, .028, C1, k=.006)] + [osso(f(s * p[0], p[1], .001), f(s * q[0], q[1], .001), p[2], q[2], C1, k=.008) for L in ([(.055, .45, .022), (.11, .38, .034), (.17, .31, .030)], [(.17, .31, .026), (.125, .27, .034), (.075, .19, .030), (.03, .11, .012)], [(.10, .37, .030), (.10, .29, .040), (.06, .20, .026)]) for p, q in zip(L, L[1:])] for s in (-1, 1)], []) + [osso(f(0, .44, .006), f(0, .24, .002), .020, .030, C2, k=.005)] + [bola(f(.012, z, .002), (.012, .010, .012), C1, k=.003) for z in (.10, .055)]
    chap = [bola((0, .01, Z + .115), (.310, .320, .034), C2, k=.02), bola((0, -.01, Z + .205), (.158, .175, .115), C2, k=.02), bola((-.05, .03, Z + .30), (.05, .09, .035), C2, k=.05), bola((.05, .03, Z + .30), (.05, .09, .035), C2, k=.05)]
    chap = [((lambda P, f=f: f(P + np.stack([0 * P[..., 0], 0 * P[..., 0], .70 * np.clip(np.hypot(P[..., 0], P[..., 1]) - .17, 0, .2) * np.clip(P[..., 1] * 3 + .35, -.6, 1)], -1))), c, k) for f, c, k in chap]
    bigode = [osso((s * .006, .178, Z - .075), (s * .058, .152, Z - .084), .016, .010, C2, k=.008) for s in (-1, 1)]
    esculpir(m, gola, .0105, C1, onde=(0, 0, 2.02, 0), oclusao=0., brilho=.22)
    esculpir(m, corpo + rosto(Z, C2) + bigode + chap, .0185, B, chao=0., onde=(0, 0, 2.02, 0), oclusao=.6, brilho=.22)
    # Pedestal em meia-cana, com a face côncava para a avenida, e o tampo.
    base = len(m.v); C = "#c0b798"; N = 12; P, K = [], []; e = [(-.46, .34)] + [(-.36 + .72 * i / N, .34 - .20 * math.sin(math.pi * i / N) ** .7) for i in range(N + 1)] + [(.46, .34), (.46, -.12)] + [(.46 * math.cos(math.pi * i / N), -.12 - .26 * math.sin(math.pi * i / N)) for i in range(1, N)] + [(-.46, -.12)]
    prisma_poli(m, e, .0, 1.90, C, "#cfc6a8"); cubo(m, -.52, .52, -.42, .40, 1.90, 2.02, "#b8af90", "#cbc2a4")
    INC = .15; m.v = [v if i < base else (v[0], v[1] + INC * (v[2] - 2.02), v[2]) for i, v in enumerate(m.v)]  # tomba para a frente, com o pé recuado
    y0 = lambda z: .315 + INC * (z - 2.02)
    F = [(-.36, y0(1.02), 1.02), (.36, y0(1.02), 1.02), (.36, y0(1.60), 1.60), (-.36, y0(1.60), 1.60)]; T = [(x, y - .12, z) for x, y, z in F]
    [m.quad(*q, "#8a8882") for i in range(4) for q in ((F[i], T[i], T[(i + 1) % 4], F[(i + 1) % 4]), (F[i], F[(i + 1) % 4], T[(i + 1) % 4], T[i]))]
    painel((-.355, y0(1.31) + .055), (.355, y0(1.31) + .055), 1.03, 1.59, "orla_dumont", off=.006)
    R = 3.3; prisma_poli(p, anel(R - .1), .0, .10, "#ffffff", "#ffffff"); p.salvar("dumont_piso"); malha("dumont_piso", tex="orla_pedrinhas", escala_uv=-2.4)
    A = [math.radians(-52 + 284 * i / 36) for i in range(37)]  # mureta aberta para quem chega
    q = [(R * math.cos(a), R * math.sin(a)) for a in A]; w = [((R + .24) * math.cos(a), (R + .24) * math.sin(a)) for a in A]; prisma_poli(m, w + q[::-1], .0, .38, "#c9c0a3", "#d6ceb4"); [circ(x * 1.03, y * 1.03, .22) for x, y in q[::2]]
    for x, y in ((-2.3, -.6), (-1.5, -2.0), (1.4, -2.0), (2.4, -.3)):
        m.torno([(0, .06), (7.5, .045), (7.55, .0)], "#b9bfc0", x, y, 10); m.torno([(7.5, .0), (7.57, .07), (7.64, .0)], "#d5cfae", x, y, 8); circ(x, y, .12)
    m.salvar("dumont_conjunto"); malha("dumont_conjunto"); circ(0, 0, .6)
    salvar("santos-dumont", titulo="Busto de Santos Dumont (orla da Aparecida)", centro=[2694, 5411], giro_graus=226, raio_visivel=340, raio_colisao=6, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 5.5]],
           spawn={"pos_local": [0, 5.6], "park_local": [3, 34], "foto_frente_local": [.4, 5], "foto_frente_altura": 2, "foto_iso_local": [5, 4], "foto_iso_altura": 3})


# ---------------------------------------------------------------- João Otávio dos Santos
def joao_otavio():
    """Granito cinza: João Otávio com a mão no ombro de um aluno, sobre um bloco que parece flutuar."""
    G = "#aeaca4"; m = Malha(); g = random.Random(6)
    cubo(m, -.62, .62, -.62, .62, .0, .30, "#6f6d67"); Z = 2.0; cubo(m, -.95, .95, -.95, .95, .30, Z, "#a5a39b", "#b9b7af"); cubo(m, -.70, .70, -.60, .60, Z, Z + .38, "#a09e96", "#b4b2aa")
    for _ in range(700):  # grãos do granito
        s = g.randrange(4); u, z = g.uniform(-.93, .93), g.uniform(.33, Z - .03); e = g.uniform(.006, .014); c = g.choice(("#8a8880", "#c6c4bc", "#7b7972")); X = .953
        q = [[(u + a, X, z + b) for a, b in ((-e, -e), (-e, e), (e, e), (e, -e))], [(u + a, -X, z + b) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))], [(X, u + a, z + b) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))], [(-X, u + a, z + b) for a, b in ((-e, -e), (-e, e), (e, e), (e, -e))]][s]; m.quad(*q, c)
    grao = lambda v, n, b: b * (1 + .07 * np.sin(v[:, 0] * 173 + v[:, 2] * 211) * np.sin(v[:, 1] * 197 + v[:, 2] * 151))[:, None]
    homem = [osso((0, -.01, 1.35), (0, -.02, .72), .13, .145, k=.1)] + [bola((s * .11, 0, 1.28), (.14, .12, .18), k=.08) for s in (-1, 1)] + [osso((s * .11, -.02, 1.3), (s * .13, -.02, .66), .10, .125, k=.09) for s in (-1, 1)] + sum([[osso((s * .04, .098, 1.44), (s * .09, .14, 1.22), .02, .028, "#bcbab2", k=.006), osso((s * .09, .14, 1.22), (s * .012, .145, 1.03), .024, .01, "#bcbab2", k=.006)] + corrente([(s * .09, 0, .72, .105), (s * .10, .01, .08, .082), (s * .11, .10, .045, .055)], k=.03) for s in (-1, 1)], []) + corrente([(.22, -.01, 1.38, .078), (.27, .0, 1.10, .068), (.25, .06, .84, .054)], k=.04) + corrente([(-.22, -.01, 1.38, .078), (-.30, .02, 1.14, .066), (-.33, .16, 1.14, .05)], k=.04) + dedos((.25, .06, .84), 1) + cabeca((0, .01, 1.665), (0, 0, 0), False, "#98968e")
    aluno = [osso((0, 0, 1.0), (0, .01, 1.30), .14, .145, k=.1), bola((0, .01, 1.27), (.195, .12, .16), k=.07), osso((0, 0, .98), (0, 0, .82), .15, .155, k=.07)] + sum([corrente([(s * .09, 0, .85, .105), (s * .10, .01, .08, .080), (s * .11, .10, .045, .055)], k=.03) for s in (-1, 1)], []) + corrente([(-.20, 0, 1.36, .072), (-.25, .03, 1.08, .06), (-.02, .17, 1.10, .05)], k=.03) + corrente([(.20, 0, 1.36, .072), (.24, .04, 1.08, .06), (.08, .17, 1.08, .05)], k=.03) + [caixa((.02, .19, 1.12), (.12, .025, .09), .012, "#bcbab2", k=.008)] + cabeca((0, .02, 1.66), (0, 0, 0), False, "#98968e")
    esculpir(m, homem, .034, G, onde=(.20, -.02, Z + .38, 0), esc=1.32, oclusao=.5, tinge=grao); esculpir(m, aluno, .036, G, onde=(-.34, .10, Z + .38, 0), esc=1.02, oclusao=.5, tinge=grao)
    [cubo(m, x - .28, x + .28, y - .2, y + .2, 0, .06, "#9a978c", "#a9a69b") for x, y in ((-.9, 1.9), (-1.5, 2.4), (-.7, 2.6))]
    m.salvar("joao_otavio"); malha("joao_otavio"); ret(-.95, .95, -.95, .95)
    salvar("joao-otavio-dos-santos", titulo="Monumento a João Otávio dos Santos (em frente ao Escolástica Rosa)", centro=[2911, 5640], giro_graus=226, raio_visivel=340, raio_colisao=5, distancia_lod=70, excluir_pontos=[], sem_arvores=[[0, 0, 5.5]],
           spawn={"pos_local": [0, 5.6], "park_local": [3, 34], "foto_frente_local": [1, 7], "foto_frente_altura": 2, "foto_iso_local": [5, 5], "foto_iso_altura": 3})


# ---------------------------------------------------------------- O Pneu Furou
def tex_paralelepipedo():
    g = random.Random(9); n = 1024; im = Image.new("RGB", (n, n), (112, 104, 92)); d = ImageDraw.Draw(im); C = n / 2
    for r in range(11):  # pedras em anéis
        r0, r1 = r * 46.5, r * 46.5 + 40; q = max(1, round(math.tau * (r0 + 20) / 52)); o = g.random()
        for i in range(q):
            a0, a1 = (i + o + .06) * math.tau / q, (i + o + .94) * math.tau / q; k = g.uniform(.82, 1.14); c = tuple(int(v * k) for v in g.choice(((150, 142, 130), (158, 146, 128), (138, 134, 126), (166, 152, 136)))); L = [a0 + (a1 - a0) * t / 4 for t in range(5)]; d.polygon([(C + r1 * math.cos(a), C + r1 * math.sin(a)) for a in L] + [(C + r0 * math.cos(a), C + r0 * math.sin(a)) for a in L[::-1]], fill=c)
    im = _ruido(im, 9, np.random.default_rng(5)); Image.fromarray(np.roll(np.array(im), (n // 2, n // 2), (0, 1))).save(DADOS / "marco-orla-paralelepipedo.png")


def pneu():
    """A bicicleta amarela de chapa, com o pneu de trás murcho, presa ao poste no meio da rotatória da ciclovia."""
    tex_paralelepipedo(); Y, D = "#e2c21c", "#b89a12"; m, p = Malha(), Malha(); e = .045
    prisma_poli(p, anel(2.05), .0, .13, "#ffffff", "#ffffff"); p.salvar("pneu_piso"); malha("pneu_piso", tex="orla_paralelepipedo", escala_uv=-4.1)
    prisma_poli(m, anel(3.7), -.05, .035, "#a8604f", "#b06a58"); prisma_poli(m, anel(2.22), .0, .10, "#b7b2a6", "#c4bfb3"); z = .13; m.torno([(z, .085), (6.5, .07), (6.52, .0)], "#3f4446", 0, -.12, 12)
    barra = lambda a, b, w=.045: tronco(m, (a[0], .03, a[1] + z), (b[0], .03, b[1] + z), w, w, Y, 6)
    def aro(cx, cz, f, w=.11, n=36):  # roda recortada em chapa
        P = [f(i * math.tau / n) for i in range(n)]
        for i in range(n):
            (r0, a0), (r1, a1) = P[i], P[(i + 1) % n]; q = lambda r, a: (cx + r * math.cos(a), cz + r * math.sin(a) + z); A, B, C, E = q(r0, a0), q(r1, a1), q(r1 - w, a1), q(r0 - w, a0); u = lambda t, y: (t[0], y, t[1])
            m.quad(u(A, .03 + e), u(E, .03 + e), u(C, .03 + e), u(B, .03 + e), Y); m.quad(u(A, .03 - e), u(B, .03 - e), u(C, .03 - e), u(E, .03 - e), D); m.quad(u(A, .03 - e), u(A, .03 + e), u(B, .03 + e), u(B, .03 - e), D); m.quad(u(E, .03 + e), u(E, .03 - e), u(C, .03 - e), u(C, .03 + e), D)
    aro(-.92, .58, lambda a: (.58, a)); [barra((-.92, .58), (-.92 + .48 * math.cos(a), .58 + .48 * math.sin(a)), .016) for a in (i * math.tau / 9 for i in range(9))]
    # Roda de trás amassada: contorno livre, aberto e torto.
    T = [(.62, 1.02), (.52, .82), (.60, .62), (.50, .42), (.44, .20), (.60, .06), (.86, .10), (1.10, .05), (1.34, .07), (1.42, .16), (1.20, .22), (1.02, .30), (1.10, .48), (1.02, .66), (1.06, .84), (.90, 1.00), (.74, 1.06), (.62, 1.02)]; [barra(a, b, .062) for a, b in zip(T, T[1:])]; [barra((.80, .58), q, .016) for q in T[1:-1:3]]
    for a, b in (((-.92, .58), (-.58, 1.30)), ((-.58, 1.30), (-.52, 1.46)), ((-.55, 1.20), (.32, 1.22)), ((-.60, 1.08), (.02, .44)), ((.02, .44), (.36, 1.36)), ((.02, .44), (.80, .52)), ((.32, 1.16), (.80, .52)), ((.32, 1.14), (1.16, 1.12)), ((1.16, 1.12), (1.22, 1.04))):
        barra(a, b, .048)
    [barra(a, b, .075) for a, b in (((.18, 1.40), (.56, 1.44)), ((.50, 1.42), (.58, 1.52)))]; [barra(a, b, .045) for a, b in (((-.52, 1.46), (-.86, 1.40)), ((-.86, 1.40), (-1.18, 1.26)), ((-1.18, 1.26), (-1.22, 1.20)))]
    [barra(a, b, .05) for a, b in (((-.86, .60), (-.38, .98)), ((-.02, .44), (-.14, .22)), ((.02, .44), (.16, .30)), ((-.22, .20), (-.06, .20)), ((.08, .30), (.26, .30)))]; aro(.02, .44, lambda a: (.17, a), .05, 16)
    [barra((-.70 + .26 * math.cos(a), 1.66 + .16 * math.sin(a)), (-.70 + .26 * math.cos(a + .45), 1.66 + .16 * math.sin(a + .45)), .05) for a in (i * .45 for i in range(14))]; barra((-.90, 1.60), (-.50, 1.62), .035); barra((-.56, 1.46), (-.62, 1.54), .045); [barra((x, 1.60), (x, 1.76), .022) for x in (-.80, -.70, -.60)]
    t = Malha(); cubo(t, -.36, .36, -.22, .22, 0, .12, "#a39e92"); t.v = [(x, y, w if w < .05 else w + (-y) * .3 + .06) for x, y, w in t.v]; junta(m, t, .55, 1.25, z, 8); w = Malha(); w.quad((-.31, -.18, .244), (-.31, .18, .134), (.31, .18, .134), (.31, -.18, .244), "#d3d5d4"); n = np.cross(np.subtract((-.31, .18, .134), (-.31, -.18, .244)), (.62, 0, 0)); w.f = w.f if n[2] > 0 else w.f[::-1]; junta(m, w, .55, 1.25, z, 8)
    m.salvar("pneu_bicicleta"); malha("pneu_bicicleta"); ret(-1.4, 1.4, -.22, .15)
    salvar("o-pneu-furou", titulo="O Pneu Furou (ciclovia, perto do canal 6)", centro=[3108.2, 5849.4], giro_graus=226, raio_visivel=300, raio_colisao=5, distancia_lod=60, excluir_pontos=[], sem_arvores=[[0, 0, 4]],
           spawn={"pos_local": [0, 5], "park_local": [3, 22], "foto_frente_local": [0, 5], "foto_frente_altura": 1.8, "foto_iso_local": [4, 4], "foto_iso_altura": 3})


LUGARES = {"almirante-tamandare": tamandare, "os-imigrantes": os_imigrantes, "santos-dumont": dumont, "joao-otavio-dos-santos": joao_otavio, "o-pneu-furou": pneu}

if __name__ == "__main__":
    for nome in sys.argv[1:] or LUGARES:
        LUGARES[nome]()
