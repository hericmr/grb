#!/usr/bin/env python3
"""Demais lugares da cartografia social, a partir do segundo lote. Um lugar por função.

Uso: python3 lugares_lote2.py [slug ...] e depois python3 compilar_marcos.py.
As fotos consultadas de cada lugar estão em PIPELINE_3D.md. Servem só de referência visual.
"""

from __future__ import annotations

import math
import random
import struct
import sys

from PIL import Image, ImageDraw

from compilar_marcos import DADOS, _fonte, _ruido, np
import lugares_lote1 as base
from lugares_lote1 import (balaustrada, bloco, cilindro, circ, malha, painel, pessoa, ramo, ret, salvar, telhado, tronco, voluta)
from malha_util import Malha, arco, rgb, ruido2

PEDRA = ["#8d8374", "#776d60", "#a0937f", "#665f55", "#7d7a68", "#94866c"]


# ---------------------------------------------------------------- peças de uso geral
def mundo(centro, giro, x, y):
    a = math.radians(giro)
    return centro[0] + math.cos(a) * x - math.sin(a) * y, centro[1] + math.sin(a) * x + math.cos(a) * y


class Terreno:
    """Cota do relevo do jogo em torno de um centro, no eixo local. Mesma conta de relevo.h."""

    def __init__(self, centro, giro):
        b = (DADOS / "relevo.bin").read_bytes()
        _, self.x0, self.y0, self.p, self.nx, self.ny = struct.unpack_from("<6i", b)
        self.c = np.frombuffer(b, "<u2", self.nx * self.ny, 24).reshape(self.ny, self.nx) * .1
        self.centro, self.giro = centro, giro
        self.z0 = self.mundo(*centro)

    def mundo(self, x, y):
        x, y = (x - self.x0) / self.p, (y - self.y0) / self.p
        i, j = int(x), int(y); x -= i; y -= j; c = self.c
        if x + y <= 1:
            return float(c[j, i] * (1 - x - y) + c[j, i + 1] * x + c[j + 1, i] * y)
        return float(c[j + 1, i + 1] * (x + y - 1) + c[j, i + 1] * (1 - y) + c[j + 1, i] * (1 - x))

    def __call__(self, x, y):
        return self.mundo(*mundo(self.centro, self.giro, x, y)) - self.z0

    def malha(self, m):
        m.v = [(x, y, z + self(x, y)) for x, y, z in m.v]

    def pecas(self):
        """Sobe cada peça até o chão do ponto onde ela está. Malhas na origem já foram assentadas."""
        for p in base.pecas:
            if p["tipo"] == "malha" and not p["x"] and not p["y"]:
                continue
            q = [p["a"][:2], p["b"][:2]] if "a" in p else [(p["x0"], p["y0"]), (p["x1"], p["y1"])] if "x0" in p else [(p["x"], p["y"])]
            dz = self(*(p.pop("chao", None) or (sum(a[0] for a in q) / len(q), sum(a[1] for a in q) / len(q))))
            for k in ("z", "z0", "z1"):
                if k in p:
                    p[k] += dz
            if p["tipo"] == "ramo":
                p["a"][2] += dz; p["b"][2] += dz


def tex_pedra():
    """Alvenaria de pedra bruta com argamassa, sem emenda visível."""
    g = random.Random(11)
    im = Image.new("RGB", (512, 512), (120, 110, 94))
    d = ImageDraw.Draw(im)
    y = 0
    while y < 512:
        h = min(g.randint(30, 52), 512 - y) if 512 - y > 60 else 512 - y
        x = g.randint(-40, 0); ini = x
        while x < 512 + ini:
            w = g.randint(34, 92)
            if 512 + ini - x - w < 34:
                w = 512 + ini - x
            t = g.choice(((168, 156, 136), (146, 136, 120), (184, 170, 146), (128, 122, 110), (156, 150, 130), (174, 150, 122))); k = g.randint(-10, 10)
            c = tuple(v + k for v in t)
            pts = [(x + 4 + g.randint(0, 6), y + 3 + g.randint(0, 7)), (x + w // 2, y + 2 + g.randint(0, 4)), (x + w - 4 - g.randint(0, 7), y + 3 + g.randint(0, 8)), (x + w - 3, y + h // 2),
                   (x + w - 5 - g.randint(0, 7), y + h - 4 - g.randint(0, 7)), (x + w // 2, y + h - 3), (x + 5 + g.randint(0, 6), y + h - 4 - g.randint(0, 7)), (x + 3, y + h // 2)]
            for dx in (0, 512):
                q = [(a + dx, b) for a, b in pts]
                d.polygon([(a + 2, b + 3) for a, b in q], fill=(84, 76, 64)); d.polygon(q, fill=c)
                d.line(q[:3], fill=tuple(min(255, v + 22) for v in c), width=2)
            x += w
        y += h
    _ruido(im, 11, np.random.default_rng(4)).save(DADOS / "marco-pedra-bruta.png")


def muro_pedra(m, a, b, esp, alto, vaos=(), passo=.5, musgo=.35, semente=1):
    """Parede de pedra em ruína. alto(t) dá a altura ao longo do muro; vaos = [(u0, u1, z0, z1)]."""
    comp = math.dist(a, b); n = max(1, round(comp / passo)); du = comp / n
    e = ((b[0] - a[0]) / comp, (b[1] - a[1]) / comp); f = (-e[1], e[0])
    topo = [max(.15, alto((i + .5) / n)) for i in range(n)]; nz = math.ceil(max(topo) / passo)
    def cheio(i, k):
        if not (0 <= i < n and 0 <= k < nz) or (k + .5) * passo > topo[i] + passo * .25:
            return False
        u, z = (i + .5) * du, (k + .5) * passo
        return not any(u0 < u < u1 and z0 < z < z1 for u0, u1, z0, z1 in vaos)
    def p(i, k, s):
        j = lambda q: ruido2(i * 1.9 + q * 3.1 + a[0], k * 2.3 + q * 1.7 + a[1], semente + q)
        u, z, w = i * du + .13 * j(1) * (0 < i < n), k * passo + (.13 * j(2) if k else -.1), s * esp / 2 + .07 * j(3 + s)
        return a[0] + e[0] * u + f[0] * w, a[1] + e[1] * u + f[1] * w, z
    def cor(i, k, t=1.):
        r = ruido2(i * .7 + semente, k * .8, 5); c = rgb("#d8cfbd") * (1 + .12 * r) * (.86 + .14 * min(1, k * passo / 1.5))
        verde = max(0, min(.75, musgo + .5 * ruido2(i * .33, k * .4, semente + 9) + (.25 if k * passo > max(topo) * .7 else 0)))
        return (c * (1 - verde) + rgb("#6f7a4c") * verde) * t
    for i in range(n):
        for k in range(nz):
            if not cheio(i, k):
                continue
            for s in (1, -1):
                q = [p(i, k, s), p(i + 1, k, s), p(i + 1, k + 1, s), p(i, k + 1, s)]
                cc = [cor(i, k), cor(i + 1, k), cor(i + 1, k + 1), cor(i, k + 1)]
                m.tri(q[::s], cc[::s])
            for di, dk, c0, c1 in ((0, 1, (0, 1), (1, 1)), (0, -1, (1, 0), (0, 0)), (1, 0, (1, 1), (1, 0)), (-1, 0, (0, 0), (0, 1))):
                if cheio(i + di, k + dk) or (dk == -1 and k == 0):
                    continue
                g = [(i + c0[0], k + c0[1]), (i + c1[0], k + c1[1])]
                m.quad(p(*g[0], 1), p(*g[1], 1), p(*g[1], -1), p(*g[0], -1), cor(i, k, .62 if dk == -1 else .95), None if dk == 1 else .85)


def gramado(m, x0, x1, y0, y1, passo=3., z=.05, tons=("#cfcab4", "#e2d3a6", "#d9b98c"), semente=2):
    """Relva com manchas de terra, rente ao chão."""
    nx, ny = max(2, round((x1 - x0) / passo) + 1), max(2, round((y1 - y0) / passo) + 1); t = [rgb(c) for c in tons]
    P, C = [], []
    for x in np.linspace(x0, x1, nx):
        P.append([(x, y, z) for y in np.linspace(y0, y1, ny)]); cc = []
        for y in np.linspace(y0, y1, ny):
            r = ruido2(x * .17 + semente, y * .19, semente); cc.append((t[2] if r > .75 else t[0] * (1 - max(0, r)) + t[1] * max(0, r)) * (1 + .07 * ruido2(x, y, 3)))
        C.append(cc)
    m.grade(P, C)


def rocha(m, x, y, z, r, g, cor="#6d6a5e"):
    """Matacão irregular, claro em cima e escuro no pé."""
    s, gi = g.uniform(0, 99), g.uniform(0, 3); ax, ay, az = r * g.uniform(.95, 1.3), r * g.uniform(.7, 1), r * g.uniform(.5, .75); P, C = [], []
    for i in range(12):
        a = i * math.tau / 12; col, cc = [], []
        for j in range(7):
            b = -.35 + (math.pi / 2 + .35) * j / 6; k = 1 + (.17 * ruido2(math.cos(a) * 2 + s, math.sin(a) * 2 + b * 2, s) + .06 * ruido2(a * 5, b * 6, s)) * (j < 6)
            u, w = ax * math.cos(b) * math.cos(a) * k, ay * math.cos(b) * math.sin(a) * k
            col.append((x + u * math.cos(gi) - w * math.sin(gi), y + u * math.sin(gi) + w * math.cos(gi), z + az * math.sin(b) * k)); cc.append(rgb(cor) * (.6 + .5 * j / 6 + .16 * ruido2(a * 3, b * 6, s)))
        P.append(col); C.append(cc)
    m.grade(P, C, True)


def folhagem_baixa(m, x, y, g, h=1.3, n=26, tons=("#4f7a34", "#6a9440", "#39622a")):
    """Touceira de folhas em lança, como as dracenas e bromélias dos jardins."""
    for k in range(n):
        a, c = g.uniform(0, math.tau), h * g.uniform(.7, 1.1); inc = g.uniform(.25, .8); u = (math.cos(a), math.sin(a)); l = .045 * h / 1.3
        q = lambda t: np.array([x + u[0] * c * inc * t, y + u[1] * c * inc * t, c * (t - .45 * inc * t * t) + .02]); w = np.array([-u[1] * l, u[0] * l, 0])
        cor = g.choice(tons); m.tri([q(0) - w * .6, q(.5) - w, q(1), q(.5) + w, q(0) + w * .6], cor, g.uniform(.75, 1.05))



def junta(m, o, x=0, y=0, z=0, giro=0):
    """Copia a malha o para dentro de m, girada e deslocada."""
    c, s, i = math.cos(math.radians(giro)), math.sin(math.radians(giro)), len(m.v)
    m.v += [(x + a * c - b * s, y + a * s + b * c, z + h) for a, b, h in o.v]; m.c += o.c; m.f += [i + k for k in o.f]


def cubo(m, x0, x1, y0, y1, z0, z1, cor, topo=None):
    m.loft([(z0, (x1 - x0) / 2, (y1 - y0) / 2), (z1, (x1 - x0) / 2, (y1 - y0) / 2, cor)], cor, (x0 + x1) / 2, (y0 + y1) / 2)
    if topo:
        m.quad((x0, y0, z1 + .01), (x1, y0, z1 + .01), (x1, y1, z1 + .01), (x0, y1, z1 + .01), topo)


def vao(m, x, y, z0, z1, w, lado=1, tipo="janela", moldura="#efeae0", cor="#2c3b44"):
    """Porta ou janela numa parede paralela a X, voltada para lado (+1 frente, -1 fundos)."""
    f = lambda u0, u1, a, b, d, c: cubo(m, x + u0, x + u1, min(y, y + lado * d), max(y, y + lado * d), a, b, c)
    f(-w / 2 - .09, w / 2 + .09, z0 - (.09 if tipo == "janela" else 0), z1 + .09, .05, moldura); f(-w / 2, w / 2, z0, z1, .07, cor)
    if tipo == "janela":
        f(-w / 2 - .16, w / 2 + .16, z0 - .16, z0 - .07, .14, moldura); f(-.03, .03, z0, z1, .10, moldura); f(-w / 2, w / 2, (z0 + z1) / 2 - .025, (z0 + z1) / 2 + .025, .10, moldura)
        f(-w / 2 + .06, -.05, (z0 + z1) / 2 + .05, z1 - .06, .085, "#5f7a86")
    elif tipo == "porta":
        f(-w / 2 + .12, w / 2 - .12, z0 + .2, z0 + (z1 - z0) * .45, .09, tuple(rgb(cor) * .82)); f(-w / 2 + .12, w / 2 - .12, z0 + (z1 - z0) * .52, z1 - .15, .09, tuple(rgb(cor) * .82)); f(w / 2 - .14, w / 2 - .08, z0 + 1.0, z0 + 1.08, .12, "#c9b36a")
    elif tipo == "aco":  # porta de enrolar
        for k in range(int((z1 - z0) / .16)):
            f(-w / 2, w / 2, z0 + k * .16, z0 + k * .16 + .11, .09, cor)


def telha_onda(m, x0, x1, y0, y1, z0, z1, cor, passo=.38):
    """Água de telhado em faixas claras e escuras; sobe de y0 para y1. x0 < x1."""
    n = max(2, round((x1 - x0) / passo)); g = random.Random(int(x0 * 7 + y0 * 13)); c = rgb(cor)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; k = g.uniform(.9, 1.07); h = (a + b) / 2
        for u, w, t in ((a, h, .82), (h, b, 1.0)):
            q = [(u, y0, z0), (w, y0, z0), (w, y1, z1), (u, y1, z1)]; m.tri(q if y1 > y0 else q[::-1], c * k * t, 1.0)
            m.tri([(a_, b_, c_ - .07) for a_, b_, c_ in (q[::-1] if y1 > y0 else q)], c * .5, .9)


def casa(l, w, h, parede, barra=None, telhado_cor="#9a5a42", duas=True, porta="#3f6b4e", janelas=2, alt=1.3, varanda=0, moldura="#efeae0", topo=None):
    """Casa térrea de frente para +Y, centrada na origem: barrado, porta, janelas, beiral, varanda."""
    m = Malha(); x, y = l / 2, w / 2
    cubo(m, -x, x, -y, y, 0, h, parede)
    if barra:
        cubo(m, -x - .03, x + .03, -y - .03, y + .03, 0, 1.0, barra)
    n = janelas + 1; pos = [(-x + l * (i + .5) / n) for i in range(n)]
    for i, u in enumerate(pos):
        if i == n // 2:
            vao(m, u, y + .03, 0, 2.1, .95, 1, "porta", moldura, porta)
        else:
            vao(m, u, y + .03, 1.05, 2.05, 1.25, 1, "janela", moldura)
    for i in range(max(1, int(w // 4))):  # laterais
        v = -y + w * (i + .5) / max(1, int(w // 4)); t = Malha(); vao(t, 0, 0, 1.1, 2.0, 1.1, 1, "janela", moldura); junta(m, t, x + .02, v, 0, -90); junta(m, t, -x - .02, v, 0, 90)
    e = .5
    if topo:
        cubo(m, -x - .1, x + .1, -y - .1, y + .1, h, h + .35, topo)
    elif duas:
        telha_onda(m, -x - e, x + e, y + e, 0, h - .08, h + alt, telhado_cor); telha_onda(m, -x - e, x + e, -y - e, 0, h - .08, h + alt, telhado_cor)
        for s in (-1, 1):
            t = [(s * x, -y, h), (s * x, y, h), (s * x, 0, h + alt)]; m.tri(t if s > 0 else t[::-1], parede)
        cubo(m, -x - e, x + e, -.12, .12, h + alt - .04, h + alt + .08, tuple(rgb(telhado_cor) * .8))
    else:
        telha_onda(m, -x - e, x + e, y + e, -y - e, h + .05, h + alt * .6, telhado_cor)
    if varanda:
        telha_onda(m, -x - .3, x + .3, y + varanda, y, h - .55, h - .1, telhado_cor)
        for i in range(4):
            u = -x + l * i / 3; cubo(m, u - .07, u + .07, y + varanda - .25, y + varanda - .11, 0, h - .5, moldura)
    return m


def galpao(l, w, h, telha, poste="#b3322c", mureta="#8fae3c", alt=.9):
    """Rancho aberto: postes, madeiramento e mureta baixa."""
    m = Malha(); x, y = l / 2, w / 2
    for i in range(int(l // 3) + 1):
        for s in (-1, 1):
            u = -x + l * i / int(l // 3); cubo(m, u - .08, u + .08, s * y - .08, s * y + .08, 0, h, poste)
    for s in (-1, 1):
        cubo(m, -x, x, s * y - .07, s * y + .07, h - .16, h, poste); telha_onda(m, -x - .5, x + .5, s * (y + .6), 0, h - .1, h + alt, telha)
    if mureta:
        cubo(m, -x, x, -y - .08, -y + .08, 0, .9, mureta); cubo(m, x - .08, x + .08, -y, y, 0, .9, mureta); cubo(m, -x - .08, -x + .08, -y, y, 0, .9, mureta); cubo(m, x * .2, x, y - .08, y + .08, 0, .9, mureta)
        cubo(m, x * .2 - .06, x + .06, y - .14, y + .14, .9, .97, "#e8e2d2")
    return m


def barco(comp, casco, faixa, dentro="#b98d5c"):
    """Bote de madeira de pesca, proa em +X."""
    m = Malha(); P, C = [], []; b0 = comp * .13
    for i in range(15):
        t = i / 14; b = max(.04, b0 * min(1, 1.15 * (1 - max(0, (t - .55) / .45) ** 2.0) * (.8 + .4 * min(1, t * 3)))); s = .45 * max(0, t - .5) ** 1.5 * 2 + .05
        x = -comp / 2 + comp * t; lin = [(x + .35 * max(0, z) * (t > .9), b * k, z + s * (z > 0)) for k, z in ((-1.05, .62), (-1.0, .48), (-.85, .1), (-.4, -.18), (.4, -.18), (.85, .1), (1.0, .48), (1.05, .62))]
        P.append(lin); C.append([rgb(c) for c in (faixa, casco, casco, casco, casco, casco, casco, faixa)])
    m.grade(P, C)
    for p, q in zip(P, P[1:]):
        for a, b, k in ((0, 1, 1), (1, 2, .85), (2, 5, .7), (5, 6, .85), (6, 7, 1)):
            f = [np.array(p[a]) + (0, 0, .02), np.array(q[a]) + (0, 0, .02), np.array(q[b]) + (0, 0, .02), np.array(p[b]) + (0, 0, .02)]; m.tri(f, rgb(dentro) * k, .95)
    for t in (.2, .42, .64):
        x = -comp / 2 + comp * t; cubo(m, x - .13, x + .13, -b0 * .9, b0 * .9, .34, .39, "#cfa877")
    cubo(m, -comp / 2 - .28, -comp / 2 + .05, -.16, .16, .3, .95, "#2f3338")
    return m


def mesa(m, x, y, cor="#f0eeea", giro=0):
    """Mesa de plástico com quatro cadeiras."""
    t = Malha(); cubo(t, -.4, .4, -.4, .4, .70, .74, cor)
    for a in (-.34, .34):
        for b in (-.34, .34):
            cubo(t, a - .03, a + .03, b - .03, b + .03, 0, .7, cor)
    for k in range(4):
        c = Malha(); cubo(c, -.22, .22, -.22, .22, .40, .44, cor); cubo(c, -.22, .22, -.24, -.20, .44, .85, cor)
        for a in (-.19, .19):
            for b in (-.19, .19):
                cubo(c, a - .02, a + .02, b - .02, b + .02, 0, .4, cor)
        r = math.radians(k * 90); junta(t, c, .72 * math.sin(r), -.72 * math.cos(r), 0, k * 90)
    junta(m, t, x, y, 0, giro)


def tenda(l, cor="#f3f1ec", h=2.4, ponta=1.5):
    """Tenda piramidal de festa."""
    m = Malha(); a = l / 2; q = [(-a, -a), (a, -a), (a, a), (-a, a)]
    for i in range(4):
        p, r = q[i], q[(i + 1) % 4]; f = lambda t, u: (p[0] * (1 - u) + r[0] * u, p[1] * (1 - u) + r[1] * u, 0)
        niv = [(1, h), (.55, h + ponta * .28), (.22, h + ponta * .66), (0, h + ponta)]
        for (k0, z0), (k1, z1) in zip(niv, niv[1:]):
            m.quad((p[0] * k0, p[1] * k0, z0), (r[0] * k0, r[1] * k0, z0), (r[0] * k1, r[1] * k1, z1), (p[0] * k1, p[1] * k1, z1), cor, .93 + .05 * (i % 2)); m.quad((p[0] * k1, p[1] * k1, z1 - .05), (r[0] * k1, r[1] * k1, z1 - .05), (r[0] * k0, r[1] * k0, z0 - .05), (p[0] * k0, p[1] * k0, z0 - .05), cor, .72)
        m.quad((*p, h - .3), (*r, h - .3), (*r, h), (*p, h), cor, .95); cubo(m, p[0] - .05, p[0] + .05, p[1] - .05, p[1] + .05, 0, h, "#c9ccce")
    return m


def rio(m, x0, x1, y0, y1, passo=2.5, z=.08, cor="#2f5a55", claro="#58877f"):
    """Água calma e escura de estuário, com reflexos em faixas."""
    nx, ny = round((x1 - x0) / passo) + 1, round((y1 - y0) / passo) + 1; P, C = [], []
    for x in np.linspace(x0, x1, nx):
        P.append([(x, y, z) for y in np.linspace(y0, y1, ny)]); C.append([rgb(cor) + (rgb(claro) - rgb(cor)) * max(0, min(1, .32 + .5 * ruido2(x * .11, y * .62, 4))) for y in np.linspace(y0, y1, ny)])
    m.grade(P, C)


def trapiche(m, x, y0, y1, larg=2.0, z=.2, cor="#c98b2e", piso="#a8763e"):
    """Ponte de tábuas com guarda-corpo pintado e travessas em X, ao longo de Y."""
    g = random.Random(3); n = round((y1 - y0) / .24)
    for i in range(n):
        y = y0 + (y1 - y0) * i / n; cubo(m, x - larg / 2, x + larg / 2, y, y + (y1 - y0) / n * .86, z - .06, z + g.uniform(-.008, .012), tuple(rgb(piso) * g.uniform(.78, 1.12)))
    k = round((y1 - y0) / 2.2)
    for s in (-1, 1):
        u = x + s * larg / 2
        for i in range(k + 1):
            y = y0 + (y1 - y0) * i / k; cubo(m, u - .07, u + .07, y - .07, y + .07, -.3, z + 1.05, cor)
            if i < k:
                q = y + (y1 - y0) / k; tronco(m, (u, y, z + .12), (u, q, z + .9), .04, .04, cor, 4)
        cubo(m, u - .06, u + .06, y0, y1, z + .96, z + 1.08, cor); cubo(m, u - .04, u + .04, y0, y1, z + .08, z + .16, cor)


# ---------------------------------------------------------------- lugares
def ilha_diana():
    """Frente d'água da vila caiçara: trapiche, cais de pedra, casas, ranchos, barcos e jerivás."""
    g = random.Random(21); centro, giro = [3242.0, -1745.5], 135.0
    m = Malha(); rio(m, -78, 82, 5, 82, z=.05); m.salvar("diana_rio"); malha("diana_rio")
    m = Malha()  # cais caiado, com falhas
    for i in range(56):
        x = -76 + i * 2.8
        if abs(x) > 1.6 and abs(x + 2.8) > 1.6:
            h = .62 + .06 * ruido2(x, 2, 1); cubo(m, x, x + 2.8, 4.5, 5.1, 0, h, tuple(rgb("#cdc8ba") * g.uniform(.84, 1.03))); cubo(m, x, x + 2.8, 5.08, 5.14, 0, .28, "#5d6250")
    trapiche(m, 0, 4.2, 21, z=.10); cubo(m, -3.2, 3.2, 21, 24.4, .02, .10, "#a8763e")
    for x, y in ((-3.1, 21.1), (3.1, 21.1), (-3.1, 24.3), (3.1, 24.3), (0, 24.3)):
        tronco(m, (x, y, -.3), (x, y, 1.5), .11, .1, "#7a6248", 6)
    m.salvar("diana_cais"); malha("diana_cais")
    # Rua de paralelepípedos à beira do rio.
    m = Malha(); gramado(m, -45, 64, -5.5, 4.5, 3, .06, ("#c9c5b8", "#d8d3c4", "#b9b3a2")); m.salvar("diana_rua"); malha("diana_rua", tex="pedra_bruta", escala_uv=-2.2, luz=1.12)
    m = Malha(); gramado(m, -27, 52, -9.5, -5.5, 2, .055, ("#cfcab4", "#e2d3a6", "#d9b98c")); m.salvar("diana_quintal"); malha("diana_quintal", tex="grama", escala_uv=-4, luz=1.15)
    m = Malha()
    P = lambda o, x, y, giro=0: (junta(m, o, x, y, 0, giro))
    P(casa(15, 9, 3.3, "#eceae2", "#2f7a5f", "#7d8078", porta="#1f3f38", janelas=4, alt=1.5), -15.5, -13.5)  # sede da comunidade
    P(galpao(8.5, 8, 2.9, "#8a4a34"), -3.4, -13); P(casa(8.6, 9, 2.8, "#e9eef0", "#2d63a8", "#8b8a84", porta="#2d63a8", alt=1.0, varanda=2.0), 7.8, -13.5)
    P(casa(8.4, 7, 2.8, "#f0ead8", None, "#9a5a42", porta="#7a4a2e", alt=1.2), 20.5, -14); P(casa(6, 7.5, 2.9, "#2f7a4c", "#23603b", "#6f726c", porta="#f0ead8", janelas=2, alt=1.3, moldura="#f3efe2"), 33, -13.8)
    P(casa(6.2, 11, 3.1, "#d99a6c", "#8c3b2c", "#8a4a34", porta="#3f6b4e", alt=1.2, varanda=2.2), 41, -14.2); P(casa(5.4, 8, 2.8, "#f2efe6", None, "#8b8a84", duas=False, porta="#2d63a8"), 48.6, -14.6); P(casa(5.6, 9, 3.0, "#cfe0d6", "#5f9a86", "#9a5a42", porta="#7a4a2e", alt=1.1), -27.6, -14.5)
    P(galpao(7, 5, 2.6, "#7d8078", "#6b5a45", None, .8), 27.6, -2.2)  # rancho de barcos
    m.salvar("diana_casas"); malha("diana_casas")
    for x0, x1, y0, y1 in ((-23, -8, -18, -9), (3.5, 12.1, -18, -9), (16.3, 24.7, -17.5, -10.5), (30, 36, -17.5, -10), (37.9, 44.1, -19.7, -8.7), (45.9, 51.3, -18.6, -10.6), (-30.4, -24.8, -19, -10), (-7.6, .8, -17.2, -16.8)):
        ret(x0, x1, y0, y1)
    m = Malha()  # letreiro da sede e do bar, mesas, bancos
    for x, y, c, a in ((-5, -11.5, "#f0eeea", 12), (-2, -14, "#d8322c", -8), (-5.4, -14.6, "#d8322c", 30), (4.2, -6.4, "#f0eeea", 20), (8, -6.6, "#f0eeea", -14), (12.4, -4, "#2f62b8", 8), (40, -5.6, "#f0eeea", 0), (43.4, -5.2, "#2f62b8", 25)):
        mesa(m, x, y, c, a)
    for x in (-20, 14, 36):
        cubo(m, x - .9, x + .9, 2.7, 3.1, .42, .5, "#b9b3a4"); cubo(m, x - .7, x - .5, 2.75, 3.05, 0, .42, "#a29c8d"); cubo(m, x + .5, x + .7, 2.75, 3.05, 0, .42, "#a29c8d")
    m.salvar("diana_mesas"); malha("diana_mesas", somente_perto=True)
    painel((-21.8, -8.88), (-16.2, -8.88), 2.35, 3.05, "diana_placa")
    im = Image.new("RGB", (512, 64), (47, 90, 168)); d = ImageDraw.Draw(im); d.text((256, 33), "ILHA DIANA", font=_fonte(46), fill=(244, 244, 238), anchor="mm"); im.save(DADOS / "marco-diana-placa.png")
    m = Malha(); junta(m, tenda(5), 14.5, -.5); junta(m, tenda(5), 19.6, -.7); m.salvar("diana_tendas"); malha("diana_tendas")
    m = barco(6.4, "#2b5fa8", "#c8372d"); m.salvar("barco_azul"); m = barco(5.2, "#3f8a5c", "#efe9da"); m.salvar("barco_verde"); m = barco(7.4, "#e9e4d6", "#2b5fa8"); m.salvar("barco_branco")
    for n, x, y, a in (("barco_azul", 6, 8.2, 4), ("barco_verde", 14, 7.6, 176), ("barco_branco", -8, 8.6, -3), ("barco_azul", -18, 9.4, 182), ("barco_verde", 23, 9.2, 8), ("barco_branco", 5.6, 22, 86), ("barco_azul", 33, 14, 20), ("barco_verde", 27, -2, 3)):
        malha(n, x, y, .16 if y > 0 else .3, a)
    for x, y, e in ((-23, 1.6, .85), (-16, 1.2, 1.0), (-10.6, 2, .9), (-5, 1, 1.05), (4.4, 1.6, .95), (10, 2.2, .8), (24, 1.8, 1.0), (33, 1.4, .9), (41, 2, .95), (52, 1.6, .85)):
        malha("palmeira", x, y, 0, g.uniform(0, 360), e); circ(x, y, .35)
    for x, y, e in ((-34, -4, 1.3), (56, -10, 1.3), (14, -21.5, 1.2), (-24, -24, 1.4), (28, -23, 1.25)):
        malha("arvore_alameda", x, y, 0, g.uniform(0, 360), e)
    for x in (-14, -2, 17, 38):
        malha("arbusto", x, -8.4 if x != 17 else -9.6, 0, g.uniform(0, 360), g.uniform(.6, .9), somente_perto=True)
    m = Malha()  # mangue da outra margem
    for k in range(3):
        m.folhas((k * 3.2 - 3.2, 0, 2.6 + k % 2 * .7), (2.8, 2.2, 1.9), 150, .55, ["#3c5b34", "#4a6b3c", "#33502d"], k)
        for q in range(7):
            a = q * .9; tronco(m, (k * 3.2 - 3.2, 0, 1.6), (k * 3.2 - 3.2 + math.cos(a) * 1.2, math.sin(a) * 1.2, -.1), .06, .04, "#5b4a3a", 4)
    m.salvar("mangue")
    for i in range(18):
        malha("mangue", -74 + i * 9.2, 80 + 2 * math.sin(i * 2), 0, g.uniform(-15, 15), g.uniform(.95, 1.35))
    ret(-78, -1.35, 4.5, 82); ret(1.35, 82, 4.5, 21); ret(3.3, 82, 21, 82); ret(-3.3, 3.3, 24.3, 82)
    salvar("ilha-diana", id_cartografia="240", titulo="Ilha Diana", centro=centro, giro_graus=giro, raio_visivel=620, raio_colisao=95, distancia_lod=120,
           excluir_pontos=[[3258.1, -1733.5], [3236.2, -1721.3], [3241.8, -1718.7], [3228.5, -1711.9], [3222.8, -1707.0], [3218.9, -1700.6], [3266.7, -1749.9], [3247.4, -1729.1], [3261.3, -1744.8], [3276.2, -1756.2], [3211.8, -1700.8], [3214.1, -1692.6]],
           sem_arvores=[[0, 0, 26], [-26, 0, 24], [26, 0, 24], [48, 0, 22], [0, 44, 42], [-44, 44, 40], [46, 44, 42]],
           spawn={"pos_local": [0, 1], "park_local": [-38, -2], "foto_frente_local": [-4, 30], "foto_frente_altura": 5, "foto_iso_local": [-40, 50], "foto_iso_altura": 26})


def quadra(m, x0, x1, y0, y1, z=.07, fora="#2f6fb0", dentro="#3fa98a", garrafao="#2a50b4", centro="#d8c3a0"):
    """Quadra poliesportiva pintada, com linhas, cestas e traves. Comprimento ao longo de Y."""
    plano = lambda a, b, c, d, k, cor: m.quad((a, c, z + k), (b, c, z + k), (b, d, z + k), (a, d, z + k), cor, 1.0)
    plano(x0, x1, y0, y1, 0, fora); e = 1.6; a, b, c, d = x0 + e, x1 - e, y0 + e, y1 - e; xm, ym = (a + b) / 2, (c + d) / 2; plano(a, b, c, d, .01, dentro); plano(a + 1.6, b - 1.6, c + 5.4, d - 5.4, .02, centro)
    for y, s in ((c, 1), (d, -1)):
        plano(xm - 2.4, xm + 2.4, min(y, y + s * 5.6), max(y, y + s * 5.6), .03, garrafao)
    L = "#f2f2ee"; w = .06
    for p in ((a, b, c, c + w), (a, b, d - w, d), (a, a + w, c, d), (b - w, b, c, d), (a, b, ym - w / 2, ym + w / 2)):
        plano(*p, .04, L)
    for cx, cy, r in ((xm, ym, 1.8), (xm, c + 5.6, 1.8), (xm, d - 5.6, 1.8), (xm, c + 1.4, 6.4), (xm, d - 1.4, 6.4)):
        for i in range(28):
            t0, t1 = i * math.tau / 28, (i + 1) * math.tau / 28; q = [(cx + (r + k) * math.cos(t), cy + (r + k) * math.sin(t)) for k, t in ((0, t0), (w * 1.3, t0), (w * 1.3, t1), (0, t1))]
            if r < 3 or all(a < u < b and (c < v < ym if cy < ym else ym < v < d) for u, v in q):
                m.tri([(u, v, z + .045) for u, v in q], L, 1.0)
    for y, s in ((c, 1), (d, -1)):
        tronco(m, (xm, y - s * .5, 0), (xm, y - s * .2, 3.6), .08, .07, "#c8372d", 6); tronco(m, (xm, y - s * .2, 3.5), (xm, y + s * .9, 3.5), .05, .05, "#c8372d", 5); cubo(m, xm - .9, xm + .9, y + s * .9 - .03, y + s * .9 + .03, 2.95, 4.0, "#eef0f0")
        for u in (-1.5, 1.5):
            cubo(m, xm + u - .05, xm + u + .05, y - .05, y + .05, 0, 2.05, "#f2f2ee")
        cubo(m, xm - 1.5, xm + 1.5, y - .05, y + .05, 2.0, 2.1, "#f2f2ee")


def piscina(m, x0, x1, y0, y1, raias=0):
    """Piscina com borda clara, água azul e raias ao longo do lado maior."""
    b = 1.6; cubo(m, x0 - b, x1 + b, y0 - b, y1 + b, 0, .10, "#d9d4c6"); cubo(m, x0 - .35, x1 + .35, y0 - .35, y1 + .35, .1, .2, "#eef0ec")
    nx, ny = max(4, int((x1 - x0) / 1.2)), max(4, int((y1 - y0) / 1.2)); P, C = [], []
    for x in np.linspace(x0, x1, nx):
        P.append([(x, y, .21) for y in np.linspace(y0, y1, ny)]); C.append([rgb("#3fb2d4") * (1.02 + .10 * ruido2(x * .8, y * .9, 2)) + max(0, ruido2(x * 1.4, y * 1.7, 6)) * 26 for y in np.linspace(y0, y1, ny)])
    m.grade(P, C)
    longo_x = x1 - x0 > y1 - y0
    for i in range(1, raias):
        for k in range(int(max(x1 - x0, y1 - y0) / 1.0)):
            c = "#d8382e" if k % 4 < 2 else "#f4f4f0"
            if longo_x:
                y = y0 + (y1 - y0) * i / raias; m.quad((x0 + k, y - .07, .24), (x0 + k + .9, y - .07, .24), (x0 + k + .9, y + .07, .24), (x0 + k, y + .07, .24), c, 1)
            else:
                x = x0 + (x1 - x0) * i / raias; m.quad((x - .07, y0 + k, .24), (x + .07, y0 + k, .24), (x + .07, y0 + k + .9, .24), (x - .07, y0 + k + .9, .24), c, 1)
    for i in range(raias):
        t = (i + .5) / raias
        x, y = (x0 - .8, y0 + (y1 - y0) * t) if longo_x else (x0 + (x1 - x0) * t, y0 - .8); cubo(m, x - .28, x + .28, y - .28, y + .28, .1, .62, "#e8ebe8", "#2d63a8")


def alambrado(m, a, b, h=2.2, cor="#2f6b4c", passo=2.4):
    """Tela com montantes e malha aberta."""
    n = max(1, round(math.dist(a, b) / passo)); p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(n + 1):
        tronco(m, (*p(i / n), 0), (*p(i / n), h), .035, .035, cor, 4)
    for z in (.08, h * .5, h):
        tronco(m, (*p(0), z), (*p(1), z), .022, .022, cor, 4)
    k = max(1, round(math.dist(a, b) / .45))
    for i in range(k):
        t = (i + .5) / k; q = p(t); d = ((b[0] - a[0]) / math.dist(a, b) * .008, (b[1] - a[1]) / math.dist(a, b) * .008)
        m.tri([(q[0] - d[0], q[1] - d[1], .08), (q[0] + d[0], q[1] + d[1], .08), (q[0] + d[0], q[1] + d[1], h), (q[0] - d[0], q[1] - d[1], h)], cor, .95)


def onibus(cor="#f1f1ee", faixa="#c9ccd0", comp=11.5):
    """Ônibus rodoviário parado."""
    m = Malha(); L = comp / 2
    m.loft([(.35, L - .1, 1.2), (.6, L, 1.25), (1.5, L, 1.25), (3.0, L - .22, 1.2), (3.2, L - .6, 1.0)], cor)
    for s in (-1, 1):
        y = s * 1.26; q = lambda x0, x1, a, b, c, l=.9: m.tri([(x0, y, a), (x1, y, a), (x1, y - s * .04, b), (x0, y - s * .04, b)][::-s], c, l)
        q(-L + .3, L - .1, .8, 1.05, faixa); q(-L + .35, L - 1.1, 1.62, 2.72, "#232b33"); q(L - .95, L - .15, 1.35, 2.72, "#2c3740")
        for k in range(6):
            x = -L + 1.6 + k * 1.5; q(x, x + .05, 1.62, 2.72, "#3d4750")
        for x in (-L + 2.4, L - 2.3):
            t = Malha(); t.torno([(0, .0), (.001, .5), (.24, .5), (.241, .26), (.20, .02)], "#26282b", lados=14); m2 = Malha(); m2.v = [(x + a, s * (1.04 + c), .5 + b) for a, b, c in t.v]; m2.c, m2.f = t.c, t.f if s < 0 else [i for k in range(0, len(t.f), 3) for i in t.f[k:k + 3][::-1]]; junta(m, m2)
    m.quad((L + .02, 1.1, 1.3), (L + .02, -1.1, 1.3), (L - .19, -1.05, 2.9), (L - .19, 1.05, 2.9), "#232b33", .95)
    return m


def cone(m, x, y):
    cubo(m, x - .2, x + .2, y - .2, y + .2, 0, .05, "#2b2b2b"); m.torno([(.05, .15), (.3, .10, "#e4572e"), (.31, .10, "#f2f2ee"), (.45, .07, "#f2f2ee"), (.46, .07, "#e4572e"), (.72, .02)], "#e4572e", x, y, 10)


def reboucas():
    """Complexo Rebouças: portaria de cascas dobradas, ginásio com friso em relevo, quadras cobertas e piscinas."""
    g = random.Random(4); centro, giro = [4119.0, 5513.0], 178.0
    # Friso do ginásio: relevo geométrico em concreto, desenho próprio.
    im = Image.new("RGB", (1024, 192), (150, 148, 140)); d = ImageDraw.Draw(im); esc, cl = (98, 96, 90), (186, 184, 174)
    def rel(f, *a, **k):
        x = a[0]; f([v + 4 for v in x], outline=esc, width=k.get("w", 9)); f(x, outline=cl, width=k.get("w", 9))
    for i, t in enumerate("oHrobTroHbor"):
        x = 8 + i * 85
        if t == "o":
            rel(d.ellipse, [x + 4, 40, x + 78, 114]); rel(d.ellipse, [x + 26, 62, x + 56, 92], w=6)
        elif t == "H":
            rel(d.rectangle, [x + 6, 26, x + 26, 160]); rel(d.rectangle, [x + 52, 26, x + 72, 160]); rel(d.ellipse, [x + 16, 66, x + 62, 112], w=6)
        elif t == "r":
            rel(d.rectangle, [x + 6, 100, x + 74, 156]); rel(d.rectangle, [x + 24, 30, x + 74, 84])
        elif t == "b":
            rel(d.rectangle, [x + 6, 28, x + 70, 60]); rel(d.ellipse, [x + 10, 76, x + 72, 138])
        else:
            rel(d.rectangle, [x + 6, 30, x + 76, 56]); rel(d.rectangle, [x + 30, 56, x + 54, 160])
    r = ImageDraw.Draw(im, "RGBA")
    for _ in range(60):
        x = g.randint(0, 1020); r.rectangle((x, 0, x + g.randint(2, 9), g.randint(20, 170)), fill=(52, 50, 44, g.randint(20, 70)))
    d.rectangle((0, 0, 1023, 9), fill=(92, 88, 78)); _ruido(im, 7, np.random.default_rng(3)).save(DADOS / "marco-reboucas-friso.png")
    # Ginásio: pórticos de concreto, painéis claros, tubos cor de cobre.
    X0, X1, Y0, Y1, H = -40.8, -6.4, -60, -13.3, 10.0; m = Malha(); CONC, PAN, BEGE = "#a5a299", "#e9e5da", "#c9bd9a"
    cubo(m, X0 + .5, X1 - .5, Y0 + .5, Y1 - .5, 0, H - .3, PAN, "#8f8c84")
    for lado in ("f", "t", "e", "d"):
        a, b = (X0, X1) if lado in "ft" else (Y0, Y1); n = 6 if lado in "ft" else 8
        t = Malha(); c = b - a; cubo(t, 0, c, -.42, 0, 0, 1.9, BEGE); cubo(t, 0, c, -.45, .02, 1.9, 2.15, CONC); cubo(t, 0, c, -.45, .06, 5.1, 5.35, CONC); cubo(t, 0, c, -.5, .1, 8.0, 8.25, "#8b887f")
        for i in range(n + 1):
            u = c * i / n; cubo(t, max(0, u - .38), min(c, u + .38), -.45, .42, 0, 8.1, CONC)
            if lado in "de":
                tronco(t, (u + .55, .16, 0), (u + .55, .16, 8.0), .09, .09, "#b5562e", 6)
            if i < n:
                v0, v1 = u + .75, u + c / n - .55
                if lado in "de":
                    cubo(t, v0, v1, -.2, .03, 5.5, 7.6, "#38393a"); [cubo(t, v0, v1, -.2, .07, z, z + .07, "#75736b") for z in (6.1, 6.7, 7.3)]
                    cubo(t, v0 + .3, v0 + 1.7, -.2, .04, .9, 1.7, "#40505a")
        o = Malha(); o.v = [{"f": (X0 + u, Y1 + w, z), "t": (X1 - u, Y0 - w, z), "d": (X1 + w, Y1 - u, z), "e": (X0 - w, Y0 + u, z)}[lado] for u, w, z in t.v]; o.c, o.f = t.c, t.f; junta(m, o)
    m.salvar("reboucas_ginasio"); malha("reboucas_ginasio")
    for a, b, rep in (((X0, Y1), (X1, Y1), 2), ((X1, Y1), (X1, Y0), 3), ((X1, Y0), (X0, Y0), 2), ((X0, Y0), (X0, Y1), 3)):
        painel(a, b, 8.25, H, "reboucas_friso", rep, off=.12)
    ret(X0, X1, Y0, Y1)
    # Portaria: cascas dobradas sobre pilares redondos, guarita, grade, placas.
    m = Malha(); W, D = 9.2, 3.6; cx, cy = 3.0, 1.5
    tri = lambda u: abs(((u + 1) * 1.0) % 1.0 * 2 - 1)  # 1 nas pontas e no meio, 0 nos apoios
    z = lambda u, v: 3.75 + (1.75 * tri(u) - .1) * abs(v) ** 1.15; N = 24; V = 8
    for dz, cor, sig in ((.16, "#5d5b52", 1), (0, "#8f937f", -1)):
        P = [[(cx + W * (-1 + 2 * i / N), cy + D * (-1 + 2 * j / V), z(-1 + 2 * i / N, -1 + 2 * j / V) + dz) for j in range(V + 1)] for i in range(N + 1)]
        for i in range(N):
            for j in range(V):
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; m.tri(q[::sig], rgb(cor) * (1 + .05 * (i % 2)), None if sig > 0 else .82 + .1 * (i % 2))
    for j in (0, V):
        v = -1 + 2 * j / V
        for i in range(N):
            a, b = [(cx + W * u, cy + D * v, z(u, v)) for u in (-1 + 2 * i / N, -1 + 2 * (i + 1) / N)]; tronco(m, (a[0], a[1], a[2] + .08), (b[0], b[1], b[2] + .08), .11, .11, "#a3a88c", 5)
    for u in (-1, 1):
        for j in range(V):
            a, b = [(cx + W * u, cy + D * v, z(u, v) + .08) for v in (-1 + 2 * j / V, -1 + 2 * (j + 1) / V)]; tronco(m, a, b, .1, .1, "#a3a88c", 5)
    for u in (-.5, .5):
        for t0 in range(-4, 5):  # nervuras que descem para os apoios
            for v in (-1, 1):
                w = u + t0 * .125; tronco(m, (cx + W * u, cy, 3.72), (cx + W * w, cy + D * v * .97, z(w, v * .97) - .02), .045, .045, "#a3a88c", 4)
    for x in (cx - W * .5, cx + W * .5, cx, cx - W * .96, cx + W * .96):
        m.torno([(0, .24), (3.8, .21)], "#b9b5a6", x, cy, 12)
        circ(x, cy, .3)
    m.salvar("reboucas_portaria"); malha("reboucas_portaria")
    m = Malha(); bx, by = cx - W * .75, cy + .3  # guarita
    cubo(m, bx - 1.9, bx + 1.9, by - 1.5, by + 1.5, 0, 1.25, "#1d5a5c"); cubo(m, bx - 1.86, bx + 1.86, by - 1.46, by + 1.46, 1.25, 2.9, "#bfe0cf"); cubo(m, bx - 2.4, bx + 2.4, by - 2.0, by + 2.0, 2.9, 3.05, "#1d5a5c")
    vao(m, bx, by + 1.47, 1.3, 2.35, 1.7, 1, "janela", "#1d5a5c"); cubo(m, bx - .8, bx + .8, by + 1.47, by + 1.52, 2.5, 2.72, "#20363a")
    t = Malha(); vao(t, 0, 0, 1.3, 2.35, 1.2, 1, "janela", "#1d5a5c"); junta(m, t, bx + 1.87, by, 0, -90); ret(bx - 1.9, bx + 1.9, by - 1.5, by + 1.5)
    for a, b in (((-41, 2.2), (-9, 2.2)), ((7.8, 2.2), (11.8, 2.2)), ((12.4, 2.2), (46, 2.2))):
        alambrado(m, a, b); ret(a[0], b[0], 2.1, 2.3)
    cubo(m, 7.9, 9.6, 2.3, 2.38, .3, 2.5, "#17694f"); cubo(m, -13.2, -11.4, 2.3, 2.36, .4, 2.0, "#f0ede4"); cubo(m, -16, -14.2, 2.3, 2.36, .4, 2.0, "#f0ede4")
    for x, y in ((4.4, 3.8), (6.0, 3.4), (1.6, -3)):
        cone(m, x, y)
    junta(m, onibus(), 14.2, -3.4, 0, 180); ret(8.4, 20, -4.7, -2.1); m.salvar("reboucas_guarita"); malha("reboucas_guarita")
    painel((7.95, 2.4), (9.55, 2.4), .9, 2.45, "reboucas_placa")
    im = Image.new("RGB", (256, 256), (23, 105, 79)); d = ImageDraw.Draw(im); [d.text((128, y), t, font=_fonte(s), fill=(240, 244, 238), anchor="mm") for y, t, s in ((40, "SEMES", 52), (92, "SECRETARIA", 28), (124, "MUNICIPAL DE", 28), (156, "ESPORTES", 28))]
    d.ellipse((96, 182, 160, 246), fill=(240, 244, 238)); d.ellipse((108, 194, 148, 234), fill=(23, 105, 79)); im.save(DADOS / "marco-reboucas-placa.png")
    # Quadras cobertas: três naves metálicas abertas embaixo.
    m = Malha(); cubo(m, -16, 57, -142.5, -105, 0, .06, "#b9b6ac"); BR = "#e6e8e6"
    for i in range(3):
        a = -16 + i * 24.4; b = a + 24.2; xm = (a + b) / 2; quadra(m, xm - 9.5, xm + 9.5, -140, -108); arcoz = [(a + (b - a) * k / 12, 8.4 + 2.6 * math.sin(math.pi * k / 12)) for k in range(13)]
        for (u0, z0), (u1, z1) in zip(arcoz, arcoz[1:]):
            m.quad((u0, -143, z0), (u1, -143, z1), (u1, -104.4, z1), (u0, -104.4, z0), "#c3c9cb" if int(u0 * 3) % 2 else "#ccd2d3"); m.quad((u0, -104.4, z0 - .05), (u1, -104.4, z1 - .05), (u1, -143, z1 - .05), (u0, -143, z0 - .05), "#aeb4b6", .8)
            for y in (-143, -104.4):
                q = [(u0, y, 5.2), (u1, y, 5.2), (u1, y, z1), (u0, y, z0)]; m.tri(q, BR, .95)
            for y in (-135, -124, -113):
                tronco(m, (u0, y, z0 - .3), (u1, y, z1 - .3), .09, .09, "#8e969a", 4)
        for y in np.linspace(-142.6, -104.8, 6):
            for x in (a, b):
                cubo(m, x - .16, x + .16, y - .16, y + .16, 0, 8.4, "#8e969a")
    for x, s in ((-16.1, -1), (57.1, 1)):
        q = [(x, -143, 5.2), (x, -104.4, 5.2), (x, -104.4, 8.4), (x, -143, 8.4)]; m.tri(q[::s], BR)
    m.salvar("reboucas_quadras"); malha("reboucas_quadras")
    m = Malha(); alambrado(m, (-16, -104.8), (18, -104.8), 3); alambrado(m, (22, -104.8), (57, -104.8), 3); m.salvar("reboucas_tela"); malha("reboucas_tela", somente_perto=True); ret(-16, 18, -104.9, -104.7); ret(22, 57, -104.9, -104.7); ret(-16.2, -16, -143, -105); ret(57, 57.2, -143, -105); ret(-16, 57, -143.2, -143)
    # Prédio de salas, com faixas de vidro azul.
    m = Malha(); cubo(m, 2, 45.5, -100.6, -92.6, 0, 10, "#e8e6de", "#9a978e")
    for k in range(3):
        z = 1.0 + k * 3.15; cubo(m, 2.8, 44.7, -92.7, -92.52, z, z + 1.55, "#2c7fae"); [cubo(m, 2.8 + i * 2.62, 2.88 + i * 2.62, -92.7, -92.46, z, z + 1.55, "#e8e6de") for i in range(17)]; cubo(m, 2, 45.5, -92.7, -92.2, z + 1.75, z + 1.95, "#cfccc2")
    cubo(m, 21, 26, -92.7, -92.4, 0, 2.6, "#26343c"); cubo(m, 20, 27, -92.6, -89.5, 2.7, 2.9, "#17694f"); ret(2, 45.5, -100.6, -92.6)
    piscina(m, 8, 58, -84, -63, 8); piscina(m, 12, 37, -50, -37.5); piscina(m, 44, 52, -46, -42)
    for x0, x1, y0, y1 in ((8, 58, -84, -63), (12, 37, -50, -37.5), (44, 52, -46, -42)):
        ret(x0, x1, y0, y1)
    m.quad((1.5, -88.5, .05), (62, -88.5, .05), (62, -33, .05), (1.5, -33, .05), "#cfcabc", 1.0); m.salvar("reboucas_piscinas"); malha("reboucas_piscinas")
    for x, y, e in ((-13, 7, .8), (-20, 6, .7), (40, -9, .9), (60, -20, .9), (64, -70, 1), (64, -86, .9)):
        malha("palmeira", x, y, 0, g.uniform(0, 360), e); circ(x, y, .35)
    for x, y, e in ((-16, -3, 1.0), (-28, -4, 1.1), (-38, -4, 1.0), (66, -50, 1.3), (30, -26, 1.1)):
        malha("arvore_alameda", x, y, 0, g.uniform(0, 360), e); circ(x, y, .4)
    salvar("complexo-esportivo-e-recreativo-reboucas", id_cartografia="49", titulo="Complexo Esportivo e Recreativo Rebouças", centro=centro, giro_graus=giro, raio_visivel=700, raio_colisao=160, distancia_lod=150,
           excluir_pontos=[[4143.8, 5548.8], [4087.2, 5610.7], *[[round(v, 1) for v in mundo(centro, giro, x, y)] for x, y in ((-4, -123), (21, -123), (45, -123), (24, -96), (12, -13), (17, -3.5), (26, -14))]],
           sem_arvores=[[3, 0, 14], [20, -60, 30], [45, -70, 26], [0, -123, 22], [21, -123, 22], [45, -123, 22], [-24, -36, 26]],
           spawn={"pos_local": [2, 9], "park_local": [-6, 11], "foto_frente_local": [2, 20], "foto_frente_altura": 3, "foto_iso_local": [60, 30], "foto_iso_altura": 40})


def engenho():
    """Ruínas do Engenho São Jorge dos Erasmos, sobre a planta do levantamento publicado em Novo Milênio."""
    g = random.Random(8); s = .0455
    giro = 243.9 - 4.5; c = mundo((-2300.03, 1840.17), 243.9, -27.1, 22.8)
    centro = [round(v, 1) for v in mundo(c, giro, -(203 - 760) * s, -(783 - 640) * s)]; t = Terreno(centro, giro)
    P = lambda px, py: ((px - 760) * s, (py - 640) * s)
    m = Malha(); perf = lambda h0, h1, sem, q=.55: (lambda t: h0 + (h1 - h0) * t + q * ruido2(t * 9, sem, sem))
    def muro(a, b, h0, h1, esp=.85, vaos=(), sem=1, q=.55, mus=.35):
        A, B = P(*a), P(*b); muro_pedra(m, A, B, esp, perf(h0, h1, sem, q), vaos, .5, mus, sem)
        # Colisão em trechos, com passagem nos vãos que chegam ao chão.
        c = math.dist(A, B); livres = sorted((u0, u1) for u0, u1, z0, _ in vaos if z0 <= 0); x = 0.
        for u0, u1 in livres + [(c, c)]:
            if u0 - x > .3:
                p = [(A[0] + (B[0] - A[0]) * t / c, A[1] + (B[1] - A[1]) * t / c) for t in (x, u0)]
                if min(abs(p[0][0] - p[1][0]), abs(p[0][1] - p[1][1])) < .1:
                    ret(min(p[0][0], p[1][0]) - .42, max(p[0][0], p[1][0]) + .42, min(p[0][1], p[1][1]) - .42, max(p[0][1], p[1][1]) + .42)
                else:
                    for k in range(int((u0 - x) / 1.0) + 1):
                        t = (x + k) / c; circ(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, .7)
            x = u1
    # Parede alta com porta e janela, a que aparece nas fotos.
    muro((695, 590), (1278, 590), 2.4, 4.6, vaos=((12.5, 14.2, 0, 2.9), (17.6, 19.4, 1.4, 3.1)), sem=3); muro((1278, 590), (1622, 583), 4.4, 1.6, vaos=((5.0, 6.4, 0, 2.4),), sem=4)
    muro((325, 370), (1098, 370), 1.3, 3.0, vaos=((20, 21.8, 0, 2.3),), sem=5); muro((325, 370), (325, 436), 1.3, .7, sem=6)
    muro((462, 36), (975, 36), .8, 1.9, sem=7); muro((975, 36), (1098, 250), 1.9, 2.6, sem=8); muro((1098, 250), (1098, 380), 2.6, 3.0, sem=9)
    muro((1098, 256), (1278, 256), 2.6, 3.4, sem=10); muro((1278, 250), (1278, 590), 3.4, 4.4, vaos=((6.4, 7.9, 0, 2.4),), sem=11); muro((1098, 455), (1098, 580), 1.6, 3.4, sem=12)
    muro((1278, 600), (1278, 965), 4.0, 1.5, vaos=((9.5, 11.5, 0, 9),), sem=13); muro((410, 973), (1278, 973), .7, 1.3, vaos=((17, 20, 0, 9),), sem=14, q=.3, mus=.55); muro((1278, 973), (1552, 973), 1.3, .5, sem=15, q=.25, mus=.55)
    muro((1500, 590), (1500, 830), 1.5, .8, sem=16, q=.3); muro((1348, 830), (1500, 830), .6, .9, sem=17, q=.25)
    muro((1160, 755), (1250, 755), 1.4, 1.7, esp=2.0, sem=18, q=.3)
    x0, y0 = P(30, 547); x1, y1 = P(376, 1018); xm, meio = (x0 + x1) / 2, ((x0 + x1) / 2, (y0 + y1) / 2); Z = t(*meio) + 4.1
    H = lambda px, py, f=0: Z - t(*P(px, py)) + f  # o alto da parede fica no nível do telhado, com o chão em declive
    # Casa coberta: paredes caiadas de pedra, pilares e telha de barro.
    muro((72, 585), (72, 835), H(72, 585), H(72, 835), .95, sem=20, q=.05, mus=-.6); muro((72, 590), (165, 590), H(72, 590), H(165, 590, .9), .95, sem=21, q=.05, mus=-.6); muro((72, 823), (335, 823), H(72, 823), H(335, 823), .95, ((4.7, 7.1, 0, 2.5),), 22, .05, -.6)
    muro((235, 590), (462, 590), H(235, 590, .5), H(462, 590, -1.6), .95, sem=23, q=.15, mus=-.3)
    t.malha(m); m.salvar("engenho_muros"); malha("engenho_muros", tex="pedra_bruta", escala_uv=2.6, luz=1.22)
    for px, py, f in ((326, 710, .2), (326, 800, .2), (72, 977, .2), (163, 977, .9), (237, 977, .9), (326, 977, .2), (72, 905, .2)):
        x, y = P(px, py); bloco(x - .45, x + .45, y - .45, y + .45, -.5, H(px, py, f), "#d3cab8"); ret(x - .45, x + .45, y - .45, y + .45)
    telhado(x0, x1, y0, y1, 4.1, 6.5, forma="gable", tex="telha", cor="#7a5a4c", luz=.8)
    for y in np.linspace(y0 + .5, y1 - .5, 8):  # madeiramento
        ramo((x0 + .3, y, 4.02), (xm, y, 6.34), .09, "#5b4634", 5, chao=meio, somente_perto=True); ramo((x1 - .3, y, 4.02), (xm, y, 6.34), .09, "#5b4634", 5, chao=meio, somente_perto=True); ramo((x0 + 1.6, y, 4.3), (x1 - 1.6, y, 4.3), .1, "#5b4634", 5, chao=meio, somente_perto=True)
    for x in (x0 + 1.9, x1 - 2.2):
        bloco(x - .12, x + .12, y0 + .3, y1 - .3, 4.0, 4.3, "#5b4634", chao=meio)
    # Relva dos terraços, pedras soltas e touceiras.
    m = Malha(); gramado(m, -34, 44, -30, 27, 2.); t.malha(m); m.salvar("engenho_relva"); malha("engenho_relva", tex="grama", escala_uv=-5, luz=1.2)
    m = Malha()
    for _ in range(70):
        px, py = g.uniform(440, 1560), g.choice((600, 612, 625, 380, 955, 988)) + g.uniform(-8, 26); x, y = P(px, py); r = g.uniform(.18, .5)
        m.torno([(-.1, r), (r * .4, r * .95), (r * .8, r * .55), (r * .95, .03)], g.choice(PEDRA), x, y, 6, ry=g.uniform(.6, 1), variar=.14, semente=_)
    for x, y, r in ((6, 20, 1.9), (9.4, 21, 1.1), (-14, 21, 1.4), (30, 20, 1.6)):
        rocha(m, x, y, 0, r, g); circ(x, y, r * .7)
    for x, y in ((-6, 23), (-4.6, 24), (-7.2, 24.4), (17, 23.4), (18.6, 24.2), (-20, 18), (33, 12), (12, -21)):
        folhagem_baixa(m, x, y, g, g.uniform(1.2, 1.9), 34)
    t.malha(m); m.salvar("engenho_solto"); malha("engenho_solto", somente_perto=True)
    for x, y, e in ((-24, -24, 1.35), (-10, -27.5, 1.2), (10, -29, 1.4), (24, -26, 1.25), (38, -20, 1.4), (41, -4, 1.2), (42, 12, 1.1), (-33, -12, 1.3)):
        malha("arvore_alameda", x, y, 0, g.uniform(0, 360), e); circ(x, y, .4)
    malha("palmeira", 36, 20, 0, 0, .9); circ(36, 20, .4); malha("palmeira", -31, 24, 0, 70, .8); circ(-31, 24, .4)
    # Placa de entrada ao lado do caminho.
    bloco(-13.2, -10.0, 24.6, 24.75, .7, 2.3, "#33503f"); bloco(-13.0, -12.85, 24.6, 24.75, 0, .7, "#4b4b48"); bloco(-10.35, -10.2, 24.6, 24.75, 0, .7, "#4b4b48")
    painel((-13.1, 24.77), (-10.1, 24.77), .8, 2.2, "engenho_placa")
    im = Image.new("RGB", (512, 240), (47, 78, 60)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 503, 231), outline=(226, 220, 198), width=4)
    d.text((256, 66), "RUÍNAS", font=_fonte(52), fill=(240, 234, 214), anchor="mm"); d.text((256, 126), "Engenho São Jorge", font=_fonte(42), fill=(240, 234, 214), anchor="mm"); d.text((256, 180), "dos Erasmos", font=_fonte(42), fill=(240, 234, 214), anchor="mm")
    im.save(DADOS / "marco-engenho-placa.png")
    t.pecas()
    salvar("antigo-engenho-dos-erasmos", id_cartografia="118", titulo="Engenho São Jorge dos Erasmos", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=60, distancia_lod=130,
           excluir_pontos=[[-2310.2, 1826.4], *[list(mundo(c, giro, x, y)) for x in (-4, 0, 4) for y in (-7, 0, 7)]], sem_arvores=[[0, 0, 34], [25, 0, 30], [-22, 5, 24]],
           spawn={"pos_local": [-2, 30], "park_local": [-8, 34], "foto_frente_local": [-1, 21], "foto_frente_altura": 2, "foto_iso_local": [42, 46], "foto_iso_altura": 20})


def carro(cor="#e9e9e6", comp=4.2):
    """Carro de passeio parado, frente em +X."""
    m = Malha(); L = comp / 2
    m.loft([(.28, L - .08, .8), (.55, L, .86), (.86, L - .06, .84)], cor)
    P = [(-L + .15, .86), (-L + .55, 1.42), (L - 1.75, 1.45), (L - 1.05, .88)]
    for s in (-1, 1):
        q = [(x, s * (.80 if z < 1 else .66), z) for x, z in P]; m.tri(q if s < 0 else q[::-1], "#232a30", .95)
    for (x0, z0), (x1, z1), c in ((P[0], P[1], "#28313a"), (P[1], P[2], cor), (P[2], P[3], "#2c363f")):
        a, b = (.80 if z0 < 1 else .66), (.80 if z1 < 1 else .66); m.quad((x0, -a, z0), (x1, -b, z1), (x1, b, z1), (x0, a, z0), c)
    for x in (-L + .8, L - .85):
        for s in (-1, 1):
            t = [(x + .31 * math.cos(k * math.tau / 10), s * .87, .31 + .31 * math.sin(k * math.tau / 10)) for k in range(10)]; m.tri(t if s < 0 else t[::-1], "#1b1c1e", 1)
            t = [(x + .17 * math.cos(k * math.tau / 8), s * .885, .31 + .17 * math.sin(k * math.tau / 8)) for k in range(8)]; m.tri(t if s < 0 else t[::-1], "#a9adb0", 1)
    for y in (-.62, .62):
        cubo(m, L - .05, L + .01, y - .16, y + .16, .6, .74, "#f3f1e4"); cubo(m, -L - .01, -L + .05, y - .16, y + .16, .62, .78, "#b3261e")
    return m


def grade_ferro(m, a, b, z0, h=.95, cor="#f0eee6", passo=.32):
    """Guarda-corpo leve de barras chatas, visto dos dois lados."""
    dx, dy = b[0] - a[0], b[1] - a[1]; c = math.hypot(dx, dy); n = max(1, round(c / passo)); f = lambda t: (a[0] + dx * t, a[1] + dy * t)
    for z, e in ((z0 + h - .06, .06), (z0 + h * .72, .035), (z0 + .08, .04)):
        m.quad((*a, z), (*b, z), (*b, z + e), (*a, z + e), cor, 1.0)
    for i in range(n + 1):
        t = i / n; k = .02 / c; m.quad((*f(t - k), z0), (*f(t + k), z0), (*f(t + k), z0 + h), (*f(t - k), z0 + h), cor, .97)


def globo(m, x, y, z=0, h=2.6, cor="#2c5b57"):
    tronco(m, (x, y, z), (x, y, z + h), .05, .04, cor, 6); m.torno([(z + h, .05), (z + h + .06, .16), (z + h + .22, .22), (z + h + .38, .16), (z + h + .44, .02)], "#f5f3ea", x, y, 10)


def memorial():
    """Memorial Necrópole Ecumênica: lâmina branca de galerias abertas, com arcos no último andar, na encosta do Marapé."""
    g = random.Random(8); centro, giro = [-313.81, 1933.26], 280.9; t = Terreno(centro, giro)
    # Fundo de um vão da galeria: lóculos com caixilho claro e penumbra.
    im = Image.new("RGB", (256, 192)); d = ImageDraw.Draw(im)
    for y in range(192):
        k = y / 192; d.line((0, y, 256, y), fill=tuple(int(c * (.62 + .30 * k)) for c in (206, 202, 190)))
    for i in range(6):
        x = 6 + i * 41
        for j in range(3):
            y = 44 + j * 48; d.rectangle((x, y, x + 36, y + 42), fill=(236, 233, 222)); d.rectangle((x + 4, y + 4, x + 32, y + 38), fill=(48 + g.randint(-8, 14),) * 3); d.line((x + 18, y + 4, x + 18, y + 38), fill=(120, 120, 116), width=2)
            if g.random() < .3:
                d.ellipse((x + 6, y + 24, x + 15, y + 36), fill=g.choice(((176, 60, 80), (196, 160, 60), (90, 130, 70))))
    d.rectangle((0, 0, 255, 8), fill=(96, 94, 88)); _ruido(im, 5, np.random.default_rng(8)).save(DADOS / "marco-memorial-vao.png")
    CR, SOMB = "#ece6d6", "#cfc8b6"; Z, A, NB, L = 1.6, 3.15, 16, 76.0; X0 = -L / 2; V = L / NB; NA = 10; REC = 1.5; FUND = 13.0
    def lamina(nome, comp, nb, fundo, na, dois=False):
        """Corpo na origem: frente em Y=0, fundos em -fundo. Galerias na frente e, se dois, também atrás."""
        m = Malha(); x0 = -comp / 2; v = comp / nb; topo = na * A
        cubo(m, x0, x0 + comp, -fundo + (REC if dois else 0), -REC, -9, topo + .3, CR, "#8d8a80")
        for s, y in ((1, 0),) + (((-1, -fundo),) if dois else ()):
            y1 = y - s * REC
            for k in range(na + 1):
                cubo(m, x0 - .1, x0 + comp + .1, min(y, y1), max(y, y1), k * A - .42, k * A, CR)
            for i in range(nb + 1):
                x = x0 + i * v; cubo(m, x - .14, x + .14, min(y - s * .5, y + s * .22), max(y - s * .5, y + s * .22), -9, topo, CR)
            for i in range(nb):  # arcos do último andar
                a, b = x0 + i * v + .14, x0 + (i + 1) * v - .14; c, r = (a + b) / 2, (b - a) / 2; zt = topo - .42; h = 1.75
                P = [(c + r * math.cos(math.pi * j / 10), zt - h + (h - .12) * math.sin(math.pi * j / 10)) for j in range(11)]
                for p, q in zip(P, P[1:]):
                    f = [(q[0], y, q[1]), (p[0], y, p[1]), (p[0], y, zt), (q[0], y, zt)]; m.tri(f[::s], CR, 1.0)
        m.salvar(nome); m = Malha()
        for s, y in ((1, 0),) + (((-1, -fundo),) if dois else ()):
            for k in range(1 if s > 0 else 0, na):
                for i in range(nb):
                    a, b = x0 + i * v + .14, x0 + (i + 1) * v - .14; grade_ferro(m, (a, y - s * .12), (b, y - s * .12), k * A)
        m.salvar(nome + "_grades")
    lamina("memorial_a", L, NB, FUND, NA); malha("memorial_a", 0, 0, Z); malha("memorial_a_grades", 0, 0, Z, somente_perto=True)
    for k in range(NA):
        painel((X0, -REC + .02), (X0 + L, -REC + .02), Z + k * A, Z + (k + 1) * A - .42, "memorial_vao", NB)
    # Topos da lâmina: varandas estreitas.
    m = Malha()
    for x, s in ((X0, -1), (X0 + L, 1)):
        for k in range(NA + 1):
            cubo(m, min(x, x + s * 1.3), max(x, x + s * 1.3), -FUND, -.2, k * A - .3, k * A, CR)
            if 0 < k < NA:
                grade_ferro(m, (x + s * 1.25, -FUND), (x + s * 1.25, -.2), k * A, passo=.5)
        for y in (-FUND, -FUND * .66, -FUND * .34, -.3):
            cubo(m, min(x + s * 1.02, x + s * 1.3), max(x + s * 1.02, x + s * 1.3), y - .12, y + .12, -9, NA * A, CR)
    for x in (-14, 20):  # casas de máquinas
        cubo(m, x - 4, x + 4, -10, -4, NA * A, NA * A + 3, "#dcd6c6", "#8d8a80")
    m.salvar("memorial_topos"); malha("memorial_topos", 0, 0, Z); ret(X0 - 1.3, X0 + L + 1.3, -FUND, -REC)
    # Segundo prédio, atrás, na ala que sobe o morro.
    lamina("memorial_b", 40, 9, 26, NA, True); zb = Z + 1; malha("memorial_b", -21, -34, zb, 90); ret(-34, 5, -56, -13)
    # Entrada com letreiro, escada, rampa e hall.
    m = Malha(); ex, w = 7.0, 4.6; HP = "#2f4a2a"
    for a, b in ((ex - w, ex - w + .5), (ex + w - .5, ex + w)):
        cubo(m, a, b, 0, 5.2, -4, 4.3, CR)
    cubo(m, ex - w, ex + w, 0, 5.2, 3.75, 4.9, CR, "#a9a498"); cubo(m, ex - w + .5, ex + w - .5, -.4, 1.8, Z - 4, Z - .02, "#d8d3c6", "#c9c4b6")
    for i in range(13):  # escada que desce do hall ao pátio
        cubo(m, ex - w + .5, ex + w - .5, 1.8 + i * .33, 2.13 + i * .33, -3.4, Z - .2 * (i + 1), "#dedacd", "#efece2")
    cubo(m, ex - w + .5, ex + w - .5, .05, .15, Z, 3.75, "#f1eee6"); cubo(m, ex - 2.7, ex - 1.6, .15, .24, Z, 3.6, "#2e3134"); cubo(m, ex + .4, ex + 2.2, .15, .22, Z + 1.1, Z + 1.9, "#33383b"); cubo(m, ex - .6, ex - .1, .15, .26, Z + .7, Z + 1.7, "#a8241c")
    grade_ferro(m, (ex + .2, 5.0), (ex + w - .5, 5.0), -.3, 1.05); [tronco(m, (ex, 1.8 + i * 1.05, Z - .64 * i), (ex, 1.8 + i * 1.05, Z - .64 * i + .95), .025, .025, "#f4f2ea", 4) for i in range(5)]; tronco(m, (ex, 1.8, Z + .95), (ex, 6.0, Z - 1.6), .03, .03, "#f4f2ea", 4)
    # Muro de hera com grade em cima, à esquerda; jardim e arcos do térreo à direita.
    for x0, x1 in ((X0, ex - w),):
        n = 12
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; zt = Z + .35
            q = [(a + (b - a) * j / 4, 5.0 + .09 * ruido2(a * 3 + j, 1, 3), 0) for j in range(5)]
            P = [[(u, v + .07 * ruido2(u * 2.2, z * 2.6, 5), z) for z in np.linspace(-4.5, zt, 9)] for u, v, _ in q]; m.grade(P[::-1], [[rgb(HP) * (1.05 + .5 * ruido2(u * 3.1, z * 3.3, 2)) for z in np.linspace(-4.5, zt, 9)] for u, _, _ in q][::-1])
            cubo(m, a - .25, a + .25, 4.7, 5.15, zt, zt + 1.05, HP); grade_ferro(m, (a + .25, 4.9), (b - .25, 4.9), zt, 1.0)
        m.quad((x0, 0, zt - .02), (x1, 0, zt - .02), (x1, 5, zt - .02), (x0, 5, zt - .02), "#5f7d40", 1.0)
    for i in range(6):
        x = ex + w + 2.9 + i * V; P = [(x + 1.7 * math.cos(math.pi * j / 10), 1.6 + 1.6 * math.sin(math.pi * j / 10)) for j in range(11)]
        m.tri([(u, .26, z) for u, z in P][::-1], "#fbf9f2", 1.0); m.tri([(x + (u - x) * .88, .29, 1.7 + (z - 1.6) * .84) for u, z in P][::-1], "#5a6a70", 1.0); cubo(m, x - .04, x + .04, .28, .33, 1.7, 3.1, "#fbf9f2"); cubo(m, x - 1.6, x + 1.6, .28, .33, 2.2, 2.27, "#fbf9f2")
    m.salvar("memorial_frente"); malha("memorial_frente"); ret(X0, ex - w, 0, 5.2); ret(ex - w, ex - w + .5, 0, 5.2); ret(ex + w - .5, ex + w, 0, 5.2); ret(ex + w, X0 + L, -REC, .3)
    painel((ex - w + .3, 5.24), (ex + w - .3, 5.24), 3.8, 4.85, "memorial_letreiro"); letra = Image.new("RGB", (1024, 128), (233, 227, 211)); d = ImageDraw.Draw(letra)
    for o, c in ((3, (150, 142, 122)), (0, (252, 251, 246))):
        d.text((512 + o, 62 + o), "MEMORIAL", font=_fonte(76), fill=c, anchor="mm"); d.text((950 + o, 62 + o), "50", font=_fonte(40), fill=c, anchor="mm")
    letra.save(DADOS / "marco-memorial-letreiro.png")
    # Pátio da frente: asfalto, vagas e meio-fio, assentados no relevo.
    m = Malha()
    def chao(x0, x1, y0, y1, cor, z):
        nx, ny = max(2, int((x1 - x0) / 2) + 1), max(2, int((y1 - y0) / 1.2) + 1); m.grade([[(x, y, z) for y in np.linspace(y0, y1, ny)] for x in np.linspace(x0, x1, nx)], [[rgb(cor) * (1 + .09 * ruido2(x * 1.3, y * 1.4, 1)) for y in np.linspace(y0, y1, ny)] for x in np.linspace(x0, x1, nx)])
    chao(X0, ex - w - .4, 5.2, 11.5, "#77725a", .07); chao(ex - w - .4, ex + w + .4, 6.8, 12.5, "#4b4d50", .09); chao(ex + w + .4, 38, 4.0, 11.5, "#5c646b", .07)
    for x in (ex - w - .4, ex + w + .4):
        for i in range(6):
            cubo(m, x - .14, x + .14, 5.4 + i, 6.4 + i, 0, .16, "#eceae2")
    chao(-46, 60, 4.0, 46, "#a59c86", -.14)  # fecha as frestas entre a rua e a calçada na ladeira
    t.malha(m); m.salvar("memorial_patio"); malha("memorial_patio")
    CORES = ("#3b3f44", "#eceded", "#6f6a63", "#23262a", "#f2f2f0", "#53575c", "#5e1f28", "#8f9499", "#1f2226", "#c3c6c8")
    for i in range(len(CORES)):
        carro(CORES[i]).salvar(f"carro_{i}")
    for i, x in enumerate([ex - w - 2.0 - 2.55 * k for k in range(12)] + [ex + w + 2.0 + 2.55 * k for k in range(6)]):
        if i in (4, 9):
            continue
        malha(f"carro_{(i * 7 + 3) % 10}", x, 8.6, 0, 90 if g.random() < .3 else -90); ret(x - .9, x + .9, 6.5, 10.7)
    m = Malha()
    for x, y in ((-24, 5.8), (-9, 5.8), (ex + w + 1.0, 4.6), (30, 4.6)):
        q = Malha(); globo(q, 0, 0); junta(m, q, x, y, t(x, y))
    m.salvar("memorial_globos"); malha("memorial_globos")
    for x, y, e in ((-34, 2.4, .8), (-30, 3, .7), (-26, 2.2, .85), (-4, 2.6, .75), (ex + w + 3, 2.2, .85), (ex + w + 5.4, 1.8, .7), (ex + w + 8, 2.6, .9), (30, 2.4, .8), (34, 2.0, .9)):
        malha("palmeira", x, y, (Z + .3) if x < ex else 0, g.uniform(0, 360), e)
    for x, e in ((-20, 1.5), (-16, 1.7), (-12, 1.4), (ex + w + 1.6, 1.2), (24, 1.4), (27, 1.2)):
        malha("arbusto", x, 2.8, (Z + .3) if x < ex else 0, g.uniform(0, 360), e)
    for p in base.pecas:  # o que está fora do prédio acompanha o terreno; o prédio fica na cota do centro
        if p["tipo"] == "malha" and (p["arq"].startswith("carro") or (p["x"] > ex and p["arq"] in ("palmeira", "arbusto"))):
            p["z"] += t(p["x"], p["y"])
    salvar("museu-de-veiculos-memorial-necropole-ecumenica", id_cartografia="56", titulo="Memorial Necrópole Ecumênica", centro=centro, giro_graus=giro, raio_visivel=900, raio_colisao=75, distancia_lod=190,
           excluir_pontos=[[round(v, 1) for v in mundo(centro, giro, x, y)] for x, y in ((0, -3), (-30, -5), (30, -5), (-20, -30), (36, -20), (35, -35), (28, -40))], sem_arvores=[[0, 0, 42], [-22, -30, 34], [30, 0, 20], [-32, 0, 20]],
           spawn={"pos_local": [6, 13], "park_local": [12, 15], "foto_frente_local": [2, 30], "foto_frente_altura": 3, "foto_iso_local": [-50, 60], "foto_iso_altura": 30})


def palmares():
    """Praça Palmares: os quadrantes da rotatória, com a pista de skate, o busto de Zumbi, jardins e brinquedos."""
    g = random.Random(12); centro, giro = [2416.65, 3366.6], 37.5
    im = Image.new("RGB", (512, 256), (36, 46, 104)); d = ImageDraw.Draw(im)  # mão pintada na lateral da rampa, desenho próprio
    for i in range(26):
        x, y, r = g.randint(0, 512), g.randint(0, 256), g.randint(14, 50); d.ellipse((x - r, y - r, x + r, y + r), fill=g.choice(((36, 46, 104), (52, 70, 140), (28, 34, 80), (226, 150, 46))))
    for e, c in ((9, (16, 16, 20)), (0, (206, 34, 34))):
        for a in ((250, 110, 400, 236), (262, 14, 304, 150), (206, 128, 290, 178), (304, 78, 342, 150), (340, 84, 378, 150), (376, 98, 408, 158)):
            d.rounded_rectangle((a[0] - e, a[1] - e, a[2] + e, a[3] + e), 20, fill=c)
    for x in (304, 340, 376):
        d.line((x, 104, x, 156), fill=(16, 16, 20), width=5)
    d.text((110, 70), "ZUMBI", font=_fonte(58), fill=(247, 206, 60), anchor="mm", stroke_width=5, stroke_fill=(16, 16, 20)); im.save(DADOS / "marco-palmares-mao.png")
    im = Image.new("RGB", (512, 256), (150, 150, 146)); d = ImageDraw.Draw(im); PAL = ((226, 150, 46), (60, 148, 120), (188, 56, 96), (70, 96, 170), (240, 208, 80))
    for i in range(34):
        x, y, r = g.randint(0, 512), g.randint(30, 256), g.randint(16, 60); d.pieslice((x - r, y - r, x + r, y + r), g.randint(0, 360), g.randint(360, 620), fill=g.choice(PAL), outline=(24, 24, 28), width=3)
    im.save(DADOS / "marco-palmares-cor.png")
    letra = Image.new("RGB", (384, 320), (226, 226, 222)); d = ImageDraw.Draw(letra); d.rectangle((5, 5, 378, 314), outline=(120, 120, 118), width=3)
    for y, u, z in ((44, "ZUMBI", 46), (92, "DOS PALMARES", 34), (150, "Líder do Quilombo", 30), (188, "dos Palmares", 30), (250, "20 de novembro", 28), (284, "de 1695", 28)):
        d.text((192, y), u, font=_fonte(z), fill=(38, 38, 40), anchor="mm")
    letra.save(DADOS / "marco-palmares-placa.png")
    im = Image.new("RGB", (768, 192), (62, 61, 64)); d = ImageDraw.Draw(im)  # pichação inventada
    for x, c, e in ((90, (222, 222, 216), 7), (290, (120, 190, 150), 6), (470, (230, 120, 150), 7), (650, (226, 226, 220), 5)):
        for k in range(5):
            u = x - 80 + k * 34; d.line([(u, 150), (u + 12, 40 + 20 * (k % 2)), (u + 24, 120), (u + 30, 60)], fill=c, width=e, joint="curve")
            if k % 2:
                d.ellipse((u + 2, 76, u + 30, 112), outline=c, width=e)
    im.save(DADOS / "marco-palmares-picho.png")
    im = Image.new("RGB", (512, 512), (226, 225, 222)); d = ImageDraw.Draw(im, "RGBA")  # cimento alisado, com juntas, trincas e marcas de roda
    for _ in range(170):
        x, y, r = g.randint(0, 511), g.randint(0, 511), g.randint(14, 70); [d.ellipse((x + a - r, y + b - r, x + a + r, y + b + r), fill=g.choice(((150, 146, 138, 12), (250, 250, 248, 12)))) for a in (-512, 0, 512) for b in (-512, 0, 512)]
    for _ in range(46):
        x, y, a = g.uniform(0, 512), g.uniform(0, 512), g.uniform(0, 6.28)
        for _ in range(g.randint(10, 40)):
            u, v = x + 9 * math.cos(a), y + 9 * math.sin(a); [d.line((x + p, y + q, u + p, v + q), fill=(70, 68, 66, 40), width=2) for p in (-512, 0, 512) for q in (-512, 0, 512)]; x, y = u % 512, v % 512; a += g.uniform(-.09, .09)
    for _ in range(5):
        x, y, a = g.uniform(60, 450), g.uniform(60, 450), g.uniform(0, 6.28)
        for _ in range(26):
            u, v = x + 7 * math.cos(a), y + 7 * math.sin(a); d.line((x, y, u, v), fill=(66, 62, 58, 150), width=2); x, y = u, v; a += g.uniform(-.7, .7)
    d.rectangle((0, 0, 511, 2), fill=(96, 94, 90, 190)); d.rectangle((0, 0, 2, 511), fill=(96, 94, 90, 190)); _ruido(im, 9, np.random.default_rng(4)).save(DADOS / "marco-concreto.png")
    import pista_palmares
    pista_palmares.construir(centro, giro)
    # O restante da praça foi desenhado no eixo do mapa; daqui vai para o eixo da avenida.
    ca, sa = math.cos(math.radians(giro)), math.sin(math.radians(giro)); W = lambda x, y: (ca * (x + 8) + sa * (y - 6), -sa * (x + 8) + ca * (y - 6)); O = (*W(0, 0), 0, -giro)
    # Busto de Zumbi sobre o matacão, no quadrante do Estuário.
    m = Malha(); BX, BY = 31.0, -4.5; P, C = [], []
    for i in range(20):
        a = i * math.tau / 20; col, cc = [], []
        for j in range(10):
            b = (math.pi / 2) * j / 9; k = 1 + .10 * ruido2(math.cos(a) * 1.7 + 3, math.sin(a) * 1.7 + b * 1.5, 6); c = math.cos(b) ** .55
            col.append((BX + 1.25 * c * math.cos(a) * k, BY + .95 * c * math.sin(a) * k, 1.34 * math.sin(b) ** .8 * (1 + .06 * ruido2(a, b, 2)))); v = ruido2(a * 2.2, b * 3.1, 4); cc.append(rgb("#a08a72") * (.74 + .28 * j / 9) * (1 + .15 * v) * (np.array([1.08, .86, .70]) if v > .35 else 1))
        P.append(col); C.append(cc)
    m.grade(P, C, True); m.salvar("palmares_pedra"); malha("palmares_pedra", *O); malha("zumbi", *W(BX, BY), 1.36, -giro, 1.45); circ(*W(BX, BY), 1.2); painel(W(BX + .10, BY + 1.02), W(BX + .72, BY + .97), .30, .82, "palmares_placa")
    # Canteiros, caminhos, bancos e postes dos quatro quadrantes.
    m = Malha(); gr = Malha()
    def canteiro(pts, z=.07):
        gr.tri([(x, y, z) for x, y in pts], "#d9d3b6", 1.0)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            e = Malha(); c = math.dist(a, b); cubo(e, 0, c, -.09, .09, 0, .19, "#cfcbbe"); junta(m, e, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    canteiro([(24, -9), (28, -14), (37, -20), (38.5, -14), (30, -7.6)]); canteiro([(23, -3), (29, -2), (36, 4), (37, 10), (31, 7)]); canteiro([(34, -7), (39, -11), (40.5, -3), (39.5, 3)])
    canteiro([(-5, -18), (-3, -36), (8, -40), (16, -36), (6, -23)]); gr.salvar("palmares_grama"); malha("palmares_grama", *O, tex="grama", escala_uv=-.5)
    for x, y, a in ((27, -4, 80), (33.5, 0, -40), (29, -11, 200), (-2, -22, 100), (8, -30, -60)):
        e = Malha(); cubo(e, -.95, .95, -.24, .24, .40, .50, "#b9b7af"); cubo(e, -.75, -.5, -.2, .2, 0, .4, "#9f9d95"); cubo(e, .5, .75, -.2, .2, 0, .4, "#9f9d95"); junta(m, e, x, y, 0, a); circ(*W(x, y), .5)
    # Brinquedos: balanço, escorregador e gangorra sobre areia.
    e = Malha(); cubo(e, -5.2, 5.2, -3.2, 3.2, 0, .12, "#cfcbbe", "#dcc79b")
    for x in (-4.4, -1.2):
        for y in (-1, 1):
            tronco(e, (x, y, 0), (x, 0, 2.4), .05, .05, "#d43a2f", 6)
    tronco(e, (-4.4, 0, 2.4), (-1.2, 0, 2.4), .05, .05, "#2f63b5", 6)
    for x in (-3.6, -2.0):
        [tronco(e, (x + k, 0, .55), (x + k, 0, 2.4), .012, .012, "#6b6f72", 4) for k in (-.2, .2)]; cubo(e, x - .24, x + .24, -.12, .12, .5, .56, "#f0b92e")
    for y in (-.4, .4):
        for x in (1.0, 1.9):
            tronco(e, (x, y, 0), (x, y, 2.5), .05, .05, "#2f63b5", 6)
    cubo(e, .95, 1.95, -.45, .45, 1.45, 1.53, "#f0b92e"); e.quad((1.95, -.32, 1.53), (4.4, -.32, .25), (4.4, .32, .25), (1.95, .32, 1.53), "#e2512e"); [e.tri([(1.95, y, 1.5), (4.4, y, .22), (4.4, y, .45), (1.95, y, 1.75)][::int(-y / .33)], "#f0b92e") for y in (-.33, .33)]; [tronco(e, (.95, -.4, .3 * k), (.95, .4, .3 * k), .025, .025, "#d43a2f", 4) for k in range(1, 5)]
    junta(m, e, 5.5, -30.5, 0, -62); m.salvar("palmares_jardim"); malha("palmares_jardim", *O); circ(*W(5.5, -30.5), 1.2)
    q = Malha()
    for x, y in ((29.2, -6.0), (32.6, -6.2), (29.0, -3.2), (33.2, -3.0), (31, -7.0), (35.5, -13), (26, -8.6), (0, -34)):
        folhagem_baixa(q, x, y, g, 1.0, 26)
    q.salvar("palmares_folhas"); malha("palmares_folhas", *O, somente_perto=True)
    for x, y, e in ((34, -14.5, 1.35), (28.5, -11.5, 1.1), (35.5, 6, 1.25), (38.6, -4, 1.0), (2, -26, 1.3), (10, -36, 1.2), (0, -34, 1.1)):
        malha("arvore_alameda", *W(x, y), 0, g.uniform(0, 360), e); circ(*W(x, y), .4)
    for x, y in ((25, -6), (3, -20)):
        malha("poste_led", *W(x, y), 0, g.choice((0, 90))); circ(*W(x, y), .2)
    for x, y, e in ((-33, 12, 1.5), (-29.5, 27, 1.4), (-20, 38.6, 1.3), (10, 36.5, 1.4), (22, 30.6, 1.5), (31.5, 21, 1.4), (36, 14.5, 1.2)):  # em volta da pista
        malha("arvore_alameda", x, y, 0, g.uniform(0, 360), e); circ(x, y, .4)
    for x, y, a in ((-24.5, 31.5, 200), (-1, 38.8, 180), (27.5, 25, 140), (-31.8, 9.4, 20), (12.8, 7.7, 0)):
        malha("poste_led", x, y, 0, a); circ(x, y, .2)
    # Arvoredo do lado oposto à pista, nos pontos em que a imagem CBERS-4A mostra copas.
    ja = [(p["x"], p["y"]) for p in base.pecas if p.get("arq") == "arvore_alameda"]; plantar([mundo(centro, giro, x, y) for x, y in ((-40, -14), (42, -14), (42, -52), (-40, -52))], [(g.uniform(9, 12), *mundo(centro, giro, x, y), g.choice(("fixa:inga", "fixa:jambolao", "fixa:setecopas"))) for x, y in ((-32, -21), (-24, -19), (-17, -23), (-25, -30), (-14, -31), (-3, -40), (28, -19), (34, -24), (27, -28), (24, -40)) if all(math.dist((x, y), q) > 4.5 for q in ja)])
    salvar("praca-palmares", id_cartografia="84", titulo="Praça Palmares e pista de skate", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=60, distancia_lod=110,
           excluir_pontos=[], sem_arvores=[[-14, 22, 20], [14, 20, 22], [30, 12, 10], [-28, 14, 10], [24, -32, 14], [-10, -36, 14]],
           spawn={"pos_local": [-2, 28], "park_local": [-6, 42], "foto_frente_local": [-8, 29.5], "foto_frente_altura": 2, "foto_iso_local": [0, 62], "foto_iso_altura": 28})

def tex_paralelepipedo():
    """Calçamento de pedra em fiadas, para ladrilhar."""
    g = random.Random(21); im = Image.new("RGB", (512, 512), (84, 81, 76)); d = ImageDraw.Draw(im); h = 32
    for j in range(16):
        x = -g.randint(0, 40)
        larg = []
        while sum(larg) < 512:
            larg.append(g.randint(38, 62))
        larg[-1] -= sum(larg) - 512; x = (j % 2) * 24
        for w in larg:
            c = g.randint(128, 172); cor = (c, c - 3, c - 9)
            for dx in (-512, 0, 512):
                d.rounded_rectangle((x + dx + 2, j * h + 2, x + dx + max(w, 12) - 3, j * h + h - 3), 7, fill=cor); d.rounded_rectangle((x + dx + 6, j * h + 5, x + dx + max(w, 16) - 9, j * h + h - 12), 5, fill=tuple(v + 12 for v in cor))
            x += w
    _ruido(im, 9, np.random.default_rng(21)).save(DADOS / "marco-paralelepipedo.png")


def garrafao():
    """Praça Antônio Telles, onde ficou o Quilombo do Garrafão, com o prédio da Fazenda e o calçamento de pedra."""
    g = random.Random(15); centro, giro = [1656.1, 174.0], 3.2; tex_paralelepipedo(); W, D = 15.2, 18.7; BR, PD, PC = "#e9e7df", "#8c7a67", "#a08d78"; Z1, A = 5.4, 3.75
    # Vãos: um andar branco e o térreo de granito, com vidros quadriculados.
    def vaos(nome, fundo, moldura, larg, n):
        im = Image.new("RGB", (256, 256), fundo); d = ImageDraw.Draw(im); w = 256 / n
        for i in range(n):
            c = w * (i + .5); a = larg * 256 / 2; x0, x1, y0, y1 = c - a, c + a, 58, 206
            d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 9), fill=moldura); d.rectangle((x0, y0, x1, y1), fill=(34, 40, 44))
            for u in range(3):
                for v in range(4):
                    k = g.randint(38, 74); X = x0 + (x1 - x0) * u / 3; Y = y0 + (y1 - y0) * v / 4; d.rectangle((X + 3, Y + 3, X + (x1 - x0) / 3 - 2, Y + (y1 - y0) / 4 - 2), fill=(k, k + 9, k + 14))
            for u in (1, 2):
                X = x0 + (x1 - x0) * u / 3; d.line((X, y0, X, y1), fill=(214, 214, 208), width=3)
            for v in (1, 2, 3):
                Y = y0 + (y1 - y0) * v / 4; d.line((x0, Y, x1, Y), fill=(214, 214, 208), width=3)
            if n > 1 and g.random() < .5:
                d.rectangle((c - 18, y1 - 44, c + 18, y1 - 14), fill=(222, 222, 216)); d.rectangle((c - 13, y1 - 38, c + 13, y1 - 20), fill=(120, 122, 122))
        r = ImageDraw.Draw(im, "RGBA")
        for _ in range(16):
            x = g.randint(0, 255); r.rectangle((x, 206, x + g.randint(2, 7), 206 + g.randint(8, 50)), fill=(70, 66, 56, 34))
        _ruido(im, 4, np.random.default_rng(3)).save(DADOS / nome)
    vaos("marco-fazenda-vao.png", (233, 231, 223), (246, 245, 240), .30, 2); vaos("marco-fazenda-terreo.png", (140, 122, 103), (112, 96, 80), .27, 2)
    m = Malha(); cubo(m, -W, W, -D, D, 0, 25.2, BR, "#9b988e")
    cubo(m, -W - .25, W + .25, -D - .25, D + .25, 0, 1.3, "#7b6a58"); cubo(m, -W - .3, W + .3, -D - .3, D + .3, Z1 - .35, Z1, PC); cubo(m, -W - .25, W + .25, -D - .25, D + .25, Z1 + 4 * A - .1, Z1 + 4 * A + .16, BR); cubo(m, -W - .45, W + .45, -D - .45, D + .45, Z1 + 4 * A + .16, Z1 + 4 * A + .38, "#d9d6cb")
    cubo(m, -W - .15, W + .15, -D - .15, D + .15, 25.0, 25.5, "#dedbd1", "#9b988e"); cubo(m, -W + .3, W - .3, -D + .3, D - .3, 25.49, 25.52, "#8d8a81")
    cubo(m, -3.2, 3.2, D - 2, D + .22, 24.0, 26.7, BR, "#9b988e"); cubo(m, -3.6, 3.6, D - 2, D + .42, 26.7, 27.0, "#d9d6cb")
    cubo(m, -6, 6, -7, 5, 25.5, 28.6, "#dcd9cf", "#8d8a81"); cubo(m, -2, 2, -4, 1, 28.6, 30.4, "#d2cfc4", "#8d8a81")
    NF, NL = 5, 8; vf, vl = 2 * W / NF, 2 * D / NL
    for i in range(NF + 1):  # pilastras
        for s in (-1, 1):
            x = -W + i * vf; cubo(m, max(-W - .02, x - .38), min(W + .02, x + .38), min(s * D, s * (D + .16)), max(s * D, s * (D + .16)), Z1, Z1 + 4 * A, BR)
    for i in range(NL + 1):
        for s in (-1, 1):
            y = -D + i * vl; cubo(m, min(s * W, s * (W + .16)), max(s * W, s * (W + .16)), max(-D - .02, y - .34), min(D + .02, y + .34), Z1, Z1 + 4 * A, BR)
    # Pórtico: escadaria, quatro colunas e frontão.
    P0, P1 = D + .2, D + 4.0
    for i in range(9):
        cubo(m, -5.2 - .32 * (9 - i) * .55, 5.2 + .32 * (9 - i) * .55, D, P1 + .34 * (9 - i), 0, .155 * (i + 1), "#94836f" if i % 2 else "#a08f7a")
    cubo(m, -5.2, 5.2, D, P1, 0, 1.45, "#94836f", "#a99a86")
    for x in (-4.3, -3.0, 3.0, 4.3):
        cubo(m, x - .5, x + .5, P1 - 1.15, P1 - .15, 1.45, 1.75, PC); m.torno([(1.75, .43), (1.95, .37), (3.2, .37), (6.5, .31), (6.65, .40), (6.8, .43)], PC, x, P1 - .65, 14); cubo(m, x - .48, x + .48, P1 - 1.13, P1 - .17, 6.8, 7.0, PC)
        cubo(m, x - .4, x + .4, D, D + .3, 1.45, 7.0, PD); circ(x, P1 - .65, .5)
    cubo(m, -5.2, 5.2, D, P1, 7.0, 7.75, PC); cubo(m, -5.5, 5.5, D, P1 + .3, 7.75, 7.98, "#ab9983"); m.recorte([(-5.5, 7.98), (5.5, 7.98), (0, 9.75)], D, P1 + .3, "#9c8a75", "#8a7864"); m.recorte([(-4.4, 8.15), (4.4, 8.15), (0, 9.4)], P1 + .3, P1 + .33, "#84725f")
    cubo(m, -2.0, 2.0, D, D + .1, 1.45, 6.3, "#2c2824"); [cubo(m, x - .05, x + .05, D + .1, D + .16, 1.5, 6.2, "#6d6052") for x in (-1.3, -.65, 0, .65, 1.3)]; [cubo(m, -2, 2, D + .1, D + .16, z, z + .1, "#6d6052") for z in (3.9, 5.1)]
    m.salvar("garrafao_predio"); malha("garrafao_predio"); ret(-W, W, -D, D); ret(-5.2, 5.2, D, P1 + .5)
    for a, b, n in (((-W, D + .03), (W, D + .03), NF), ((W + .03, D), (W + .03, -D), NL), ((W, -D - .03), (-W, -D - .03), NF), ((-W - .03, -D), (-W - .03, D), NL)):
        for k in range(4):
            painel(a, b, Z1 + k * A, Z1 + (k + 1) * A - .12, "fazenda_vao", n)
        painel(a, b, Z1 + 4 * A + .4, 25.0, "fazenda_vao", n); painel(a, b, 1.3, Z1 - .35, "fazenda_terreo", n)
    # Calçamento de pedra das ruas em volta da praça, com os trilhos.
    m = Malha(); nx = 24
    for x0, x1, y0, y1 in ((-26, 22, 20.2, 45),):
        xs, ys = np.linspace(x0, x1, nx), np.linspace(y0, y1, 14); m.grade([[(x, y, .045) for y in ys] for x in xs], [[rgb("#e8e4da") * (1 + .13 * ruido2(x * .5, y * .6, 3)) for y in ys] for x in xs])
    m.salvar("garrafao_pedra"); malha("garrafao_pedra", tex="paralelepipedo", escala_uv=-.42, sem_bruma=True)
    m = Malha()
    for y in (22.6, 24.05):
        cubo(m, -26, 22, y - .05, y + .05, .04, .062, "#6f6c68", "#a5a29c")
    # Bancos e placa da memória do quilombo.
    for x, y, a in ((-6, 33, 8), (3, 33, -5), (10, 37, 85)):
        e = Malha(); cubo(e, -.95, .95, -.24, .24, .40, .50, "#b9b7af"); cubo(e, -.75, -.5, -.2, .2, 0, .4, "#9f9d95"); cubo(e, .5, .75, -.2, .2, 0, .4, "#9f9d95"); junta(m, e, x, y, 0, a); circ(x, y, .5)
    cubo(m, -1.75, .25, 36.6, 36.72, .7, 2.0, "#3a2c22"); cubo(m, -1.6, -1.48, 36.6, 36.7, 0, .7, "#3a2c22"); cubo(m, -.02, .1, 36.6, 36.7, 0, .7, "#3a2c22"); ret(-1.75, .25, 36.5, 36.8); m.salvar("garrafao_praca"); malha("garrafao_praca")
    im = Image.new("RGB", (512, 320), (96, 58, 36)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 503, 311), outline=(236, 206, 140), width=4)
    for y, u, z in ((58, "QUILOMBO", 52), (112, "DO GARRAFÃO", 52), (178, "José Theodoro dos Santos Pereira", 26), (232, "Aqui houve resistência", 30), (268, "e liberdade no século XIX", 30)):
        d.text((256, y), u, font=_fonte(z), fill=(246, 226, 176), anchor="mm")
    im.save(DADOS / "marco-garrafao-placa.png"); painel((-1.7, 36.75), (.2, 36.75), .75, 1.95, "garrafao_placa")
    for x, y, e in ((12, 31, 1.9), (14.5, 36, 1.7), (5, 38, 1.5), (-9, 36, 1.4)):
        malha("arvore_alameda", x, y, 0, g.uniform(0, 360), e); circ(x, y, .5)
    salvar("quilombo-jose-theodoro-dos-santos-pereira", id_cartografia="139", titulo="Quilombo do Garrafão (Praça Antônio Telles)", centro=centro, giro_graus=giro, raio_visivel=700, raio_colisao=50, distancia_lod=140,
           excluir_pontos=[[1656.1, 174.0]], sem_arvores=[[0, 0, 24], [2, 34, 20]],
           spawn={"pos_local": [-12, 32], "park_local": [-20, 24], "foto_frente_local": [-14, 44], "foto_frente_altura": 2, "foto_iso_local": [-40, 60], "foto_iso_altura": 28})


def biquinha():
    """Biquinha de Anchieta: chafariz neocolonial com painel de azulejos, volutas, pináculos e as barracas de doces."""
    g = random.Random(17); centro, giro = [-4661.5, 4468.5], 225.0; t = Terreno(centro, giro); CAL, SOMB, TEL = "#f1ece0", "#cfc7b6", "#b8593a"
    im = Image.new("RGB", (256, 256), (92, 84, 88)); d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y, r = g.randint(0, 255), g.randint(0, 255), g.randint(2, 5); c = g.choice(((150, 142, 146), (118, 108, 116), (176, 168, 166), (86, 76, 84), (134, 120, 122)))
        for dx in (-256, 0, 256):
            for dy in (-256, 0, 256):
                d.ellipse((x + dx - r, y + dy - r * .8, x + dx + r, y + dy + r * .8), fill=c)
    im.save(DADOS / "marco-seixo.png")
    # Painel: cena da catequese em azulejos sépia, desenho próprio.
    im = Image.new("RGB", (1024, 640), (247, 238, 224)); d = ImageDraw.Draw(im); E, M_, C = (150, 58, 34), (196, 104, 70), (228, 172, 136)
    d.rectangle((60, 60, 964, 580), fill=(240, 222, 200))
    for i in range(16):  # mata ao fundo
        x = 80 + i * 58; h = g.randint(170, 290); d.line((x, 400, x + g.randint(-14, 14), 400 - h), fill=M_, width=g.randint(6, 12))
        for _ in range(9):
            u, v, r = x + g.randint(-50, 50), 400 - h + g.randint(-50, 60), g.randint(16, 36); d.ellipse((u - r, max(64, v - r * .7), u + r, v + r * .7), fill=g.choice((C, M_, (214, 142, 104))))
    d.polygon([(60, 400), (300, 372), (620, 396), (964, 366), (964, 580), (60, 580)], fill=(232, 190, 154)); d.polygon([(560, 580), (700, 520), (964, 488), (964, 580)], fill=M_)
    d.polygon([(330, 250), (392, 250), (420, 500), (306, 500)], fill=E); d.ellipse((338, 184, 384, 240), fill=(222, 160, 122), outline=E, width=4); d.arc((332, 176, 390, 226), 180, 360, fill=E, width=10); d.line((384, 280, 470, 250), fill=E, width=16); d.line((470, 214, 470, 276), fill=E, width=6); d.line((456, 230, 484, 230), fill=E, width=6)
    for x, y in ((520, 440), (590, 420), (660, 452), (736, 424), (560, 500), (220, 430)):
        d.ellipse((x - 17, y - 66, x + 17, y - 28), fill=(196, 118, 82), outline=E, width=3); d.pieslice((x - 20, y - 72, x + 20, y - 30), 180, 360, fill=E); d.polygon([(x - 24, y - 26), (x + 24, y - 26), (x + 34, y + 40), (x - 38, y + 44)], fill=(206, 132, 96), outline=E); d.line((x - 22, y - 16, x - 50, y + 16), fill=E, width=7)
    for k, c, w in ((26, E, 10), (42, M_, 5), (58, E, 4)):
        d.rounded_rectangle((k, k, 1024 - k, 640 - k), 46, outline=c, width=w)
    for x, y in ((60, 60), (964, 60), (60, 580), (964, 580), (512, 44), (512, 596)):
        for r, c in ((44, E), (32, (247, 238, 224)), (22, M_), (10, (247, 238, 224))):
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    for i in range(0, 1024, 64):
        d.line((i, 0, i, 640), fill=(214, 196, 176), width=2)
    for i in range(0, 640, 64):
        d.line((0, i, 1024, i), fill=(214, 196, 176), width=2)
    im.save(DADOS / "marco-biquinha-azulejo.png")
    # Corpo central: contorno curvo, revestido de seixo; molduras caiadas.
    topo = [(2.9, 3.7), (2.6, 4.05), (2.35, 4.3), (2.35, 4.75), (1.6, 5.05), (.8, 5.25), (0, 5.32)]; cont = [(-2.9, -1.5), (2.9, -1.5)] + topo + [(-x, z) for x, z in topo[-2::-1]]
    s = Malha(); s.recorte(cont, -.75, 0, "#f0eaea"); cubo(s, -8.6, -4.5, -.55, -.1, -1.8, 1.25, "#f0eaea"); cubo(s, 4.5, 8.6, -.55, -.1, -1.8, 1.25, "#f0eaea"); [cubo(s, x * 4.0 - .72, x * 4.0 + .72, -.7, -.02, -1.5, 2.7, "#f0eaea") for x in (-1, 1)]; s.salvar("biquinha_seixo"); malha("biquinha_seixo", tex="seixo", escala_uv=.9)
    m = Malha(); cur = [(-2.45, 4.72), (-1.6, 5.02), (-.8, 5.22), (0, 5.30), (.8, 5.22), (1.6, 5.02), (2.45, 4.72)]
    for (x0, z0), (x1, z1) in zip(cur, cur[1:]):  # cornija e telhas
        q = lambda y0, y1, a, b, cor: (m.quad((x0, y1, z0 + a), (x1, y1, z1 + a), (x1, y1, z1 + b), (x0, y1, z0 + b), cor), m.quad((x0, y0, z0 + b), (x0, y1, z0 + b), (x1, y1, z1 + b), (x1, y0, z1 + b), cor), m.quad((x1, y0, z1 + a), (x1, y1, z1 + a), (x0, y1, z0 + a), (x0, y0, z0 + a), cor, .8), m.quad((x1, y0, z1 + a), (x0, y0, z0 + a), (x0, y0, z0 + b), (x1, y0, z1 + b), cor))
        q(-.85, .16, -.28, .0, CAL); q(-.95, .30, .0, .10, SOMB)
        n = 5
        for i in range(n):
            u, v = (i + .5) / n, .075; x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u + .14; cor = tuple(rgb(TEL) * g.uniform(.82, 1.15)); tronco(m, (x, -1.0, z), (x, .42, z - .03), .078, .085, cor, 7)
    for s_ in (-1, 1):
        voluta(m, s_ * 2.72, 4.02, .42, s_, -.55, .14, CAL, SOMB); voluta(m, s_ * 5.05, 2.35, .36, s_, -.5, .1, CAL, SOMB)
        x = s_ * 3.72  # pilar com pináculo
        for a, b, z0, z1, c in ((.62, .5, -1.5, .5, SOMB), (.46, .38, .5, 2.9, CAL), (.60, .5, 2.9, 3.1, CAL), (.70, .58, 3.1, 3.25, SOMB)):
            cubo(m, x - a, x + a, -.12 - b, -.12 + b, z0, z1, c)
        m.torno([(3.25, .52), (3.42, .56), (3.6, .40), (3.72, .30), (3.8, .44), (3.95, .46), (4.05, .30), (4.3, .26), (4.9, .12), (5.25, .03)], CAL, x, -.12, 14)
        P = [(s_ * 4.3, 1.2), (s_ * 5.6, 1.2), (s_ * 5.6, 1.75), (s_ * 5.3, 2.1), (s_ * 4.7, 2.5), (s_ * 4.3, 2.7)]; m.recorte(P, -.5, -.02, CAL)
        for x in (s_ * 5.95, s_ * 8.6):
            cubo(m, x - .28, x + .28, -.6, .0, -1.8, 1.9, CAL); cubo(m, x - .36, x + .36, -.68, .08, 1.9, 2.02, SOMB); m.torno([(2.02, .12), (2.12, .2), (2.35, .26), (2.55, .18), (2.66, .05)], CAL, x, -.3, 12)
        cubo(m, min(s_ * 4.5, s_ * 8.6), max(s_ * 4.5, s_ * 8.6), -.62, -.02, 1.22, 1.36, CAL)
        # Urna sobre pedestal, com palmeirinha.
        x = s_ * 3.2; cubo(m, x - .5, x + .5, .55, 1.55, -1.5, .42, "#8a8480", CAL); m.torno([(.42, .30), (.5, .2), (.6, .18), (.8, .36), (1.1, .46), (1.3, .47), (1.36, .40)], CAL, x, 1.05, 14)
        q = Malha(); folhagem_baixa(q, 0, 0, g, 1.7, 34, ("#5f8f3e", "#7aa84c", "#46743a")); junta(m, q, x, 1.05, 1.3)
        x = s_ * 4.6; cubo(m, x - .22, x + .22, 2.3, 2.74, -1.2, .45, CAL); tronco(m, (x, 2.52, .45), (x, 2.52, 2.7), .045, .04, "#2f3b38", 6); m.torno([(2.7, .05), (2.75, .13), (2.95, .17, "#f6eecb"), (3.02, .19, "#2f3b38"), (3.14, .03)], "#2f3b38", x, 2.52, 6); circ(x, 2.52, .25)
    # Cartela sobre o painel, friso e bicas.
    m.recorte([(-1.0, 3.62), (1.0, 3.62), (1.05, 3.85), (.8, 4.0), (.72, 4.2), (.3, 4.22), (0, 4.38), (-.3, 4.22), (-.72, 4.2), (-.8, 4.0), (-1.05, 3.85)], 0, .10, CAL, SOMB)
    mold = [(-2.2, 1.18), (2.2, 1.18), (2.25, 2.55), (2.0, 2.85), (1.5, 2.95), (1.2, 3.3), (0, 3.5), (-1.2, 3.3), (-1.5, 2.95), (-2.0, 2.85), (-2.25, 2.55)]; m.recorte(mold, 0, .09, CAL, SOMB); cubo(m, -2.4, 2.4, 0, .22, 1.04, 1.2, "#c99a3c")
    for x in (-1.3, 0, 1.3):
        m.torno([(.38, .05), (.45, .2), (.62, .25), (.78, .18), (.86, .05)], "#a9886a", x, .06, 9); tronco(m, (x, .1, .58), (x, .42, .55), .045, .04, "#8b7a5a", 6); tronco(m, (x, .42, .55), (x, .52, -.35), .022, .03, "#cfe6ee", 5)
    for i in range(18):  # mureta curva do tanque
        a0, a1 = math.pi * i / 18, math.pi * (i + 1) / 18; f = lambda a, r: (r * 2.9 * math.cos(a), .2 + r * 2.2 * math.sin(a))
        p, q, r, u = f(a0, 1), f(a1, 1), f(a1, .86), f(a0, .86); m.quad((*p, -1.8), (*q, -1.8), (*q, .32), (*p, .32), "#a39a8c"); m.quad((*p, .32), (*q, .32), (*r, .32), (*u, .32), "#c9c1b2", 1.0); m.quad((*r, -1.0), (*u, -1.0), (*u, .32), (*r, .32), "#80786c"); m.tri([(0, .2, -.32), (*u, -.32), (*r, -.32)], "#4f7f86", 1.0)
    m.salvar("biquinha_chafariz"); malha("biquinha_chafariz"); painel((-1.95, .12), (1.95, .12), 1.3, 3.05, "biquinha_azulejo"); ret(-8.8, 8.8, -.9, .3); ret(-2.9, 2.9, .2, 2.4); ret(-3.8, -2.6, .4, 1.7); ret(2.6, 3.8, .4, 1.7)
    # Pátio de pedra portuguesa, assentado no relevo, e barracas de doces.
    m = Malha(); xs, ys = np.linspace(-10, 10, 22), np.linspace(-.2, 13, 16); m.grade([[(x, y, .10) for y in ys] for x in xs], [[rgb("#c9b2a2") * (1 + .10 * ruido2(x * 1.7, y * 1.9, 3)) for y in ys] for x in xs]); t.malha(m); m.salvar("biquinha_patio"); malha("biquinha_patio", tex="paralelepipedo", escala_uv=-.5)
    m = Malha()
    for i, (x, y, a) in enumerate(((-8.6, 6.0, -80), (-8.4, 9.8, -80), (8.6, 6.0, 80), (8.4, 9.8, 80))):
        b = Malha(); junta(b, tenda(2.8, ("#f3f1ec", "#e8b23a", "#d9534a", "#5a9a6a")[i], 2.3, .9)); cubo(b, -1.25, 1.25, .75, 1.2, 0, .95, "#a56a3a", "#e9dcc2")
        for k in range(12):
            c = g.choice(("#f3e6d0", "#6b3a22", "#e8c46a", "#d98a9a", "#f7f3ea", "#a85a2a")); b.torno([(.96, .10), (1.06, .10), (1.08, .02)], c, -1.1 + .2 * k, .87 + .2 * (k % 2), 8)
        junta(m, b, x, y, t(x, y) + .1, a); ret(x - 1.2, x + 1.2, y - 1.3, y + 1.3)
    m.salvar("biquinha_barracas"); malha("biquinha_barracas")
    for x, y, e in ((-7.5, -3.5, 1.5), (-4, -5, 1.8), (0, -4.5, 1.7), (3.8, -5, 1.9), (7.5, -3.6, 1.5), (-10.5, -1.5, 1.4), (10.5, -1.5, 1.5), (-2, -8, 2.0), (5.5, -8.5, 2.0)):
        malha("arvore_alameda", x, y, t(x, y) - .2, g.uniform(0, 360), e)
    salvar("praca-da-biquinha-de-anchieta", id_cartografia="241", titulo="Biquinha de Anchieta", centro=centro, giro_graus=giro, raio_visivel=320, raio_colisao=24, distancia_lod=90,
           excluir_pontos=[], sem_arvores=[[0, 4, 14], [0, 14, 9]],
           spawn={"pos_local": [0, 9], "park_local": [2, 16], "foto_frente_local": [0, 11], "foto_frente_altura": 2, "foto_iso_local": [18, 24], "foto_iso_altura": 12})


# ---------------------------------------------------------------- gente sentada e plantio
PELES = ("#e0b089", "#c98f68", "#a46a45", "#7a4a30", "#5a3524", "#ecc3a2")
ROUPAS = ("#b04a6a", "#e9e6de", "#3f5f8f", "#7a8f4a", "#c8553a", "#5a4a6a", "#d9b48a", "#2f3a44", "#8f2f3a", "#6aa0a8", "#cfa24a", "#f3f1ec")


def cadeira(m, x, y, a, cor="#f3f2ee"):
    """Cadeira de plástico com braços."""
    c = Malha(); cubo(c, -.24, .24, -.22, .24, .40, .44, cor); c.quad((-.24, -.22, .44), (.24, -.22, .44), (.22, -.31, .86), (-.22, -.31, .86), cor); c.quad((.24, -.20, .44), (-.24, -.20, .44), (-.22, -.29, .86), (.22, -.29, .86), cor)
    for s in (-1, 1):
        cubo(c, s * .26 - .02, s * .26 + .02, -.26, .20, .62, .65, cor)
        for v in (-.24, .20):
            cubo(c, s * .25 - .022, s * .25 + .022, v - .022, v + .022, 0, .63, cor)
    junta(m, c, x, y, 0, a)


def sentado(g, x, y, a, traje=None, calca=None, tocando=None, z=0):
    """Anota uma pessoa sentada, olhando para +Y local. `tocando`: instrumento ou o que ela segura."""
    r = traje or g.choice(ROUPAS); k = calca or g.choice(("#2f3a44", "#3a3a3e", "#5a5f6a", "#7a6a55", "#4a3a44"))
    pessoa(x, y, z, a, "tocando" if tocando in ("violao", "cavaquinho", "pandeiro", "flauta") else "sentado", tocando or "-", r, k, g.choice(PELES))


def plantar(poli, novas, manter=()):
    """Troca as árvores do mapa dentro do polígono (mundo). `novas`: (altura, x, y, espécie). Repetir dá o mesmo resultado, mesmo com árvore nova fora do polígono."""
    def dentro(x, y):
        c = False
        for (a, b), (d, e) in zip(poli, poli[1:] + poli[:1]):
            if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
                c = not c
        return c
    arq = DADOS / "cidade.txt"; L = arq.read_text(encoding="utf-8").splitlines(); S, pos = [], None
    for l in L:
        q = l.split()
        if q and q[0] == "tree" and (dentro(float(q[3]), float(q[4])) or any(math.dist((float(q[3]), float(q[4])), n[1:3]) < .3 for n in novas)):
            pos = len(S) if pos is None else pos; continue
        S.append(l)
    pos = len(S) if pos is None else pos; S[pos:pos] = [f"tree {h:.2f} 1 {x:.2f} {y:.2f} {e}" for h, x, y, e in novas]; arq.write_text("\n".join(S) + "\n", encoding="utf-8")


def ao_longo(linha, passo, lado, g=None):
    """Pontos a `lado` metros de uma linha quebrada."""
    S, resto = [], passo / 2
    for (a, b), (c, d) in zip(linha, linha[1:]):
        L = math.hypot(c - a, d - b); u, v = (c - a) / L, (d - b) / L; t = resto
        while t < L:
            j = g.uniform(-.5, .5) if g else 0; S.append((a + u * (t + j) - v * lado, b + v * (t + j) + u * lado, math.degrees(math.atan2(v, u)))); t += passo
        resto = t - L
    return S


def longe_de(x, y, linhas):
    m = 1e9
    for l in linhas:
        for (a, b), (c, d) in zip(l, l[1:]):
            k = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))); m = min(m, math.hypot(x - a - k * (c - a), y - b - k * (d - b)))
    return m


def martim_afonso():
    """Casa Martim Afonso: volume ocre de cornija pesada com o mural, jardim com a estátua e o prédio ao lado."""
    g = random.Random(22); centro, giro = [-4731.7, 4211.1], 119.3; OC, OC2, MUSGO = "#dc962f", "#f0b545", "#3f3a30"; X0, X1, Y0, Y1, H = 12.5, 26.0, -23.5, -14.0, 7.6
    im = Image.new("RGB", (512, 768), (118, 160, 178)); d = ImageDraw.Draw(im)  # mural, desenho próprio
    d.rectangle((0, 300, 512, 470), fill=(74, 124, 138)); d.polygon([(0, 310), (90, 236), (190, 290), (300, 220), (420, 284), (512, 240), (512, 330), (0, 330)], fill=(84, 118, 86)); d.rectangle((0, 470, 512, 768), fill=(176, 146, 104))
    for x, y, k in ((110, 350, 1.0), (400, 330, .8)):
        d.polygon([(x - 60 * k, y), (x + 60 * k, y), (x + 42 * k, y + 32 * k), (x - 44 * k, y + 32 * k)], fill=(96, 62, 40)); d.line((x, y, x, y - 110 * k), fill=(80, 56, 40), width=5); d.polygon([(x - 38 * k, y - 100 * k), (x + 38 * k, y - 100 * k), (x + 46 * k, y - 30 * k), (x - 30 * k, y - 30 * k)], fill=(232, 222, 198)); d.line((x + 4 * k, y - 96 * k, x + 8 * k, y - 34 * k), fill=(176, 52, 44), width=9); d.line((x - 20 * k, y - 66 * k, x + 32 * k, y - 66 * k), fill=(176, 52, 44), width=9)
    d.polygon([(196, 300), (316, 300), (346, 470), (330, 520), (180, 520), (168, 470)], fill=(44, 104, 84)); d.polygon([(180, 510), (332, 510), (344, 590), (262, 600), (170, 590)], fill=(52, 122, 96))
    for x in range(186, 336, 24):
        d.line((x, 514, x - 4, 590), fill=(210, 178, 84), width=6)
    d.rectangle((206, 590, 246, 730), fill=(214, 206, 190)); d.rectangle((272, 590, 312, 730), fill=(214, 206, 190)); d.rectangle((200, 700, 250, 742), fill=(60, 42, 34)); d.rectangle((268, 700, 322, 742), fill=(60, 42, 34)); d.ellipse((214, 196, 300, 300), fill=(212, 164, 128)); d.pieslice((214, 236, 300, 330), 10, 170, fill=(66, 44, 34)); d.ellipse((192, 176, 322, 224), fill=(38, 58, 56)); d.polygon([(300, 190), (366, 150), (330, 206)], fill=(226, 222, 210)); d.ellipse((204, 292, 310, 322), fill=(236, 230, 216)); d.line((336, 450, 404, 690), fill=(196, 196, 192), width=8); d.line((178, 330, 130, 470), fill=(44, 104, 84), width=36); d.line((330, 330, 356, 460), fill=(44, 104, 84), width=36); d.rectangle((0, 0, 511, 767), outline=(236, 226, 204), width=10)
    _ruido(im, 7, np.random.default_rng(5)).save(DADOS / "marco-martim-mural.png")
    im = Image.new("RGB", (1024, 96), (220, 150, 48)); d = ImageDraw.Draw(im); d.text((512, 50), "CASA MARTIM AFONSO", font=_fonte(78), fill=(70, 44, 26), anchor="mm"); d.text((509, 47), "CASA MARTIM AFONSO", font=_fonte(78), fill=(104, 66, 36), anchor="mm"); im.save(DADOS / "marco-martim-letreiro.png")
    # Fachadas do prédio vizinho: faixas rosadas, janelas azuis e sacadas.
    im = Image.new("RGB", (512, 256), (232, 206, 192)); d = ImageDraw.Draw(im)
    for i in range(4):
        x = i * 128; d.rectangle((x, 0, x + 26, 256), fill=(206, 140, 122)); d.rectangle((x + 26, 176, x + 128, 256), fill=(238, 224, 210)); d.rectangle((x + 40, 54, x + 114, 172), fill=(246, 244, 238)); d.rectangle((x + 46, 60, x + 108, 166), fill=(70, 104, 128) if i % 2 else (56, 76, 92)); d.line((x + 77, 60, x + 77, 166), fill=(240, 240, 236), width=5); d.line((x + 46, 96, x + 108, 96), fill=(240, 240, 236), width=4)
        if i % 2:
            d.rectangle((x + 46, 60, x + 76, 166), fill=(88, 138, 168)); [d.line((x + 48, y, x + 74, y), fill=(70, 116, 146), width=2) for y in range(64, 166, 7)]
        if i == 2:
            d.rectangle((x + 84, 180, x + 118, 206), fill=(220, 220, 214)); d.rectangle((x + 88, 184, x + 108, 202), fill=(130, 132, 130))
    d.rectangle((0, 0, 512, 10), fill=(200, 176, 164)); _ruido(im, 5, np.random.default_rng(6)).save(DADOS / "marco-martim-predio.png")
    m = Malha()
    cubo(m, X0, X1, Y0, Y1, 0, H, OC, "#6a6458"); cubo(m, X0 - .12, X1 + .12, Y0 - .12, Y1 + .12, 0, .75, "#b9772a")
    for i, (o, z0, z1, c) in enumerate(((.10, 5.75, 5.95, OC2), (.20, 5.95, 6.10, OC), (.34, 6.10, 6.32, OC2), (.50, 6.32, 6.50, OC), (.72, 6.50, 6.72, OC2), (.80, 6.72, 6.80, "#8a6a34"))):
        cubo(m, X0 - o, X1 + o, Y0 - o, Y1 + o, z0, z1, c)
    cubo(m, X0 - .05, X1 + .05, Y0 - .05, Y1 + .05, 6.8, H + .12, OC); cubo(m, X0 - .16, X1 + .16, Y0 - .16, Y1 + .16, H + .12, H + .34, MUSGO, "#2c2a24")
    for a, b, n in (((X0, Y1), (X1, Y1), 4), ((X1, Y1), (X1, Y0), 3), ((X0, Y0), (X0, Y1), 3)):  # almofadas em relevo
        L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); nx, ny = -u[1], u[0]; w = L / n
        for i in range(n):
            if a == (X0, Y1) and i == 1:
                continue
            q = Malha(); r = .55; W = w - .9
            for x0, x1, z0, z1, c in ((0, W, 0, .16, OC2), (0, W, 3.9, 4.06, OC2), (0, .16, 0, 4.06, OC2), (W - .16, W, 0, 4.06, OC2), (.55, W - .55, .55, 3.5, "#e6a53c")):
                cubo(q, x0, x1, 0, .09, 1.25 + z0, 1.25 + z1, c)
            c, s = u; q.v = [(a[0] + u[0] * (w * i + .45 + x) + nx * y, a[1] + u[1] * (w * i + .45 + x) + ny * y, z) for x, y, z in q.v]; junta(m, q)
        for i in range(n + 1):
            p = (a[0] + u[0] * min(max(w * i, .3), L - .3), a[1] + u[1] * min(max(w * i, .3), L - .3)); e = (abs(u[0]) * .28 + abs(nx) * .14, abs(u[1]) * .28 + abs(ny) * .14); cubo(m, p[0] - e[0], p[0] + e[0], p[1] - e[1], p[1] + e[1], .7, 5.8, OC2)
    # Manchas escuras de umidade descendo da cornija.
    for i in range(46):
        x = g.uniform(X0 - .4, X1 + .4); m.quad((x, Y1 + .73, 6.72 - g.uniform(.15, .45)), (x + g.uniform(.1, .35), Y1 + .73, 6.60), (x + .3, Y1 + .815, 6.80), (x, Y1 + .815, 6.80), "#6a4c26")
    P0, P1, Q0, Q1, PH = 1.8, 11.6, -26, -15.5, 27.2  # prédio
    cubo(m, P0, P1, Q0, Q1, 0, PH, "#e8cec0", "#8f8a80"); cubo(m, P0 - .3, P1 + .3, Q0 - .3, Q1 + .3, 3.2, 3.5, "#d9b6a4"); cubo(m, P0 - .2, P1 + .2, Q0 - .2, Q1 + .2, PH, PH + .8, "#ceb0a0", "#8f8a80"); cubo(m, 4, 8, -23, -18, PH + .8, PH + 3.4, "#d9c2b4", "#8f8a80")
    for k in range(8):  # sacadas da frente
        z = 3.5 + 2.96 * k; cubo(m, P0 + .3, P0 + 4.2, Q1, Q1 + 1.0, z, z + .14, "#efe4d8"); cubo(m, P0 + .3, P0 + 4.2, Q1 + .92, Q1 + 1.0, z + .14, z + .95, "#d08a78" if k % 2 else "#8ab2c4")
        cubo(m, P0 + .3, P0 + .38, Q1, Q1 + 1.0, z + .14, z + .95, "#e9d8cc"); cubo(m, P0 + 4.12, P0 + 4.2, Q1, Q1 + 1.0, z + .14, z + .95, "#e9d8cc")
    cubo(m, P0 + .4, P0 + 4.6, Q1, Q1 + .06, .1, 2.8, "#2f4a5a"); cubo(m, P0 + 5.4, P1 - .5, Q1, Q1 + .06, .1, 2.8, "#8a8d90"); cubo(m, P0, P1, Q1, Q1 + 1.3, 2.85, 3.0, "#2f62b8"); m.salvar("martim_casa"); malha("martim_casa"); ret(X0 - .1, X1 + .1, Y0, Y1); ret(P0, P1, Q0, Q1)
    n = 4; w = (X1 - X0) / n; painel((X0 + w + .5, Y1 + .1), (X0 + 2 * w - .5 + 1.2, Y1 + .1), .95, 4.85, "martim_mural"); painel((X0 + .5, Y1 + .17), (X0 + 8.4, Y1 + .17), 5.02, 5.68, "martim_letreiro")
    for a, b, u in (((P0, Q1 + .03), (P1, Q1 + .03), 1), ((P1 + .03, Q1), (P1 + .03, Q0), 1), ((P0 - .03, Q0), (P0 - .03, Q1), 1), ((P1, Q0 - .03), (P0, Q0 - .03), 1)):
        for k in range(8):
            painel(a, b, 3.5 + 2.96 * k, 3.5 + 2.96 * (k + 1), "martim_predio", u)
    m = Malha(); gramado(m, 2.0, 27.5, -14.0, -6.6, 1.5, .10, ("#cfcab4", "#dfe0a8", "#c8cf9a")); m.salvar("martim_grama"); malha("martim_grama", tex="grama", escala_uv=-3, luz=1.12)
    m = Malha()
    for a, b, c, e in ((2.0, 27.5, -6.7, -6.5), (2.0, 2.2, -14, -6.5), (27.3, 27.5, -14, -6.5)):
        cubo(m, a, b, c, e, 0, .2, "#cdc8bc")
    xs = np.linspace(17.5, 21, 5); m.grade([[(x + (y + 14) * .28, y, .115) for y in np.linspace(-14, -6.6, 9)] for x in xs], [[rgb("#c9bfae") * (1 + .08 * ruido2(x * 2, y * 2, 3)) for y in np.linspace(-14, -6.6, 9)] for x in xs])
    cubo(m, 8.2, 9.8, -10.3, -8.7, .05, .32, "#a59c8c"); cubo(m, 8.45, 9.55, -10.05, -8.95, .32, .50, "#8f8778")
    q = Malha()
    for x, y, h, t in ((6.2, -11.8, 1.5, ("#a8283c", "#c83a4a", "#7a2432", "#5a6a34")), (7.0, -11.4, 1.3, ("#b8303f", "#d8505a", "#8a2836")), (11.6, -11.6, 1.6, ("#a8283c", "#c84a4a", "#6a7a3a")), (14.8, -12.7, 1.2, ("#e0a03a", "#5f8f3e"))):
        folhagem_baixa(q, x, y, g, h, 34, t)
    junta(m, q); m.salvar("martim_jardim"); malha("martim_jardim"); malha("navegador", 9.0, -9.5, .5, 0, 1.12); circ(9, -9.5, 1.0)
    for x, y, e in ((5.2, -12.6, 1.5), (12.6, -11.8, 1.55), (10.8, -12.7, 1.2), (22.5, -12.8, .9), (25, -12.6, 1.0)):
        malha("arbusto", x, y, 0, g.uniform(0, 360), e); circ(x, y, .8 * e)
    for x, y, e in ((23.4, -11.6, 1.2), (3.4, -10.4, 1.0)):
        malha("arvore_alameda", x, y, 0, g.uniform(0, 360), e); circ(x, y, .3)
    salvar("casa-martim-afonso", id_cartografia="217", titulo="Casa Martim Afonso", centro=centro, giro_graus=giro, raio_visivel=520, raio_colisao=36, distancia_lod=90,
           excluir_pontos=[[-4734.8, 4230.1], [-4728.4, 4223.6], [-4723.0, 4232.4]], sem_arvores=[[14, -14, 15]],
           spawn={"pos_local": [14, -5.4], "park_local": [4, -2], "foto_frente_local": [5, -1], "foto_frente_altura": 2, "foto_iso_local": [2, 22], "foto_iso_altura": 16})


SESC_CAMINHOS = [
    [(-17.1, -6.5), (11.1, 17.2), (13.4, 19.0), (38.0, 38.1)], [(30.2, -3.7), (32.2, -1.9), (55.2, 17.0), (68.6, 28.0)], [(-19.7, 56.5), (-5.0, 40.3), (13.4, 19.0), (32.2, -1.9), (44.0, -16.1)], [(-48.7, 30.7), (-36.4, 15.7), (-17.1, -6.5)],
    [(67.9, 1.9), (55.2, 17.0), (38.0, 38.1), (26.6, 51.3)], [(26.6, 51.3), (3.0, 31.0)], [(26.6, 51.3), (33.2, 57.4)], [(33.2, 57.4), (33.7, 52.3), (37.4, 45.9), (44.0, 42.5), (50.0, 41.7), (61.2, 46.1), (72.3, 50.8)], [(-17.1, -6.5), (-36.6, -22.9), (-47.5, -10.7)],
    [(32.8, 72.1), (15.6, 57.7), (-5.0, 40.3), (-8.1, 37.7), (-36.4, 15.7), (-44.4, 9.4), (-50.1, 1.4), (-51.0, -6.7), (-51.2, -13.2), (-49.5, -19.6), (-41.2, -30.8), (-30.6, -42.8)],
    [(-30.6, -42.8), (-25.7, -45.9), (-21.1, -46.2), (-17.6, -44.1), (-9.2, -37.8), (-5.5, -33.6), (-4.2, -29.2), (.2, -26.0), (4.2, -25.3), (8.0, -22.9), (20.1, -12.7), (30.2, -3.7)], [(-36.6, -22.9), (-17.6, -44.1), (-8.8, -55.1)]]


def praca_sesc():
    """Praça em frente ao Sesc: palmeiras-imperiais em renque, caminhos de saibro e bancos de concreto."""
    g = random.Random(68); centro, giro = [2803.25, 5046.28], 0.0; C = SESC_CAMINHOS; borda = [(-32, -65), (-76, -8), (30, 82), (34, 80), (88, 14)]
    novas, usados = [], []
    clareira = [(8, 8), (20, 4), (38, -6), (52, 0), (40, 10), (17, 15), (10, 28), (12, 41), (28, 42), (30, 50), (24, 56), (4, 40), (-2, 30), (2, 16)]  # terra batida que aparece na imagem CBERS-4A
    na_clareira = lambda x, y: sum((b > y) != (e > y) and x < (d_ - a) * (y - b) / (e - b) + a for (a, b), (d_, e) in zip(clareira, clareira[1:] + clareira[:1])) % 2 or math.hypot(x + 43, y + 6) < 7.5
    def poe(x, y, h, e, livre, caminho=1.7):
        if na_clareira(x, y):
            return False
        if longe_de(x, y, C) > caminho and all(math.hypot(x - a, y - b) > livre for a, b in usados) and longe_de(x, y, [borda + borda[:1]]) > 3.5:
            usados.append((x, y)); novas.append((h, centro[0] + x, centro[1] + y, e)); return True
    for i in (0, 1, 2, 3, 8, 11):  # renques ao longo dos caminhos retos
        for lado in (-3.4, 3.4):
            for x, y, _ in ao_longo(C[i], 6.0, lado, g):
                poe(x, y, g.uniform(13, 18), "fixa:imperial", 4.2)
    for lado in (-4.2, 4.2):
        for l in C[9:11]:
            for x, y, _ in ao_longo(l, 11, lado, g):
                poe(x, y, g.uniform(9, 13), g.choice(("fixa:imperial", "fixa:imperial", "fixa:inga")), 7)
    k = 0
    while k < 900:
        k += 1; x, y = g.uniform(-74, 84), g.uniform(-60, 78)
        dentro = sum((b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a for (a, b), (d, e) in zip(borda, borda[1:] + borda[:1])) % 2
        if dentro and len(novas) < 215:
            poe(x, y, g.uniform(8, 15), "fixa:imperial" if k % 2 else g.choice(("fixa:inga", "fixa:jambolao", "fixa:setecopas", "fixa:ipe")), 5.5, 3)
    plantar([(centro[0] + x, centro[1] + y) for x, y in borda], novas)
    im = Image.new("RGB", (512, 512), (214, 206, 196)); d = ImageDraw.Draw(im)
    for _ in range(9000):
        x, y, r, c = g.randint(0, 511), g.randint(0, 511), g.choice((1, 1, 1, 2, 3)), g.randint(170, 246); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c - 5, c - 12))
    _ruido(im, 12, np.random.default_rng(8)).save(DADOS / "marco-saibro.png")
    # Saibro: faixas de terra batida, mais largas que o caminho do mapa, com borda irregular.
    m = Malha()
    for l in C:
        for (a, b), (c, d) in zip(l, l[1:]):
            L = math.hypot(c - a, d - b); n = max(1, round(L / 1.6)); u, v = (c - a) / L, (d - b) / L; P, K = [], []
            for i in range(n + 1):
                x, y = a + (c - a) * i / n, b + (d - b) * i / n; w = 1.75 + .25 * ruido2(x * .6, y * .6, 2); P.append([(x + v * w * s, y - u * w * s, .052 + .0004 * (len(m.v) % 9)) for s in (1, .35, -.35, -1)]); K.append([rgb("#c4ab95") * (1 + .16 * ruido2(x * .9 + s, y * .9, 5)) * (.93 if abs(s) == 1 else 1.03) for s in (1, .35, -.35, -1)])
            m.grade(P, K)
        for x, y in l:
            n = 12; w = 1.85; p = [(x + w * math.cos(-i * math.tau / n), y + w * math.sin(-i * math.tau / n)) for i in range(n)]
            for i in range(n):
                m.tri([(x, y, .057), (*p[i], .057), (*p[(i + 1) % n], .057)], "#cbb29b", 1.0)
    from malha_util import orelhas
    for poli in (clareira, [(-43 + 7.5 * math.cos(i * .35), -6 + 6.5 * math.sin(i * .35)) for i in range(18)]):
        anel = [(x + g.uniform(-.7, .7), y + g.uniform(-.7, .7)) for (a, b), (c, d) in zip(poli, poli[1:] + poli[:1]) for n in [max(1, round(math.hypot(c - a, d - b) / 2))] for i in range(n) for x, y in [(a + (c - a) * i / n, b + (d - b) * i / n)]]
        for t in orelhas(anel):
            t = [anel[k] if isinstance(k, (int, np.integer)) else tuple(k)[:2] for k in t]; ar = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]); t = t if ar > 0 else t[::-1]; m.tri([(x, y, .049) for x, y in t], "#cbb29b", 1.0)
    q = Malha()
    for i in range(1500):  # folhas secas
        l = g.choice(C); j = g.randrange(len(l) - 1); t = g.random(); x, y = l[j][0] + (l[j + 1][0] - l[j][0]) * t + g.uniform(-2.6, 2.6), l[j][1] + (l[j + 1][1] - l[j][1]) * t + g.uniform(-2.6, 2.6); a = g.uniform(0, 6); r = g.uniform(.05, .13)
        q.tri([(x + r * math.cos(a), y + r * math.sin(a), .066), (x + r * math.cos(a + 2.2), y + r * math.sin(a + 2.2), .066), (x + r * math.cos(a + 4), y + r * math.sin(a + 4), .068)], g.choice(("#7a4e2c", "#8f6236", "#5f4228", "#a87a44")), 1.0)
    m.salvar("sesc_saibro"); malha("sesc_saibro", tex="saibro", escala_uv=-2.2, sem_bruma=True); q.salvar("sesc_folhas"); malha("sesc_folhas", somente_perto=True)
    # Bancos de concreto em U invertido e postes.
    b = Malha(); cubo(b, -1.0, 1.0, -.24, .24, .40, .54, "#a39e92", "#b8b3a6"); [cubo(b, s * .86 - .11, s * .86 + .11, -.22, .22, 0, .40, "#8e897d") for s in (-1, 1)]; b.salvar("sesc_banco"); f = 0
    for i in (0, 1, 2, 3, 4, 8, 9, 10):
        for x, y, a in ao_longo(C[i], 10, 2.35 if i % 2 else -2.35):
            if longe_de(x, y, C) > 1.9 and all(math.hypot(x - u, y - v) > 1.3 for u, v in usados):
                malha("sesc_banco", x, y, .02, a + g.uniform(-6, 6), somente_perto=False); circ(x, y, .55); f += 1
    p = Malha(); p.torno([(0, .11), (.3, .085), (7.4, .055), (7.5, .05)], "#8d9296", lados=8); cubo(p, -.75, .75, -.045, .045, 7.3, 7.38, "#8d9296"); [cubo(p, s * .95 - .3, s * .95 + .3, -.13, .13, 7.3, 7.42, "#5c6266", "#d9dcdf") for s in (-1, 1)]; p.salvar("sesc_poste")
    for i in (0, 1, 2, 4, 9, 10):
        for x, y, a in ao_longo(C[i], 24, 2.6):
            if longe_de(x, y, C) > 2:
                malha("sesc_poste", x, y, 0, a + 90); circ(x, y, .15)
    for _ in range(26):
        x, y = g.uniform(-60, 70), g.uniform(-45, 62)
        if longe_de(x, y, C) > 4 and longe_de(x, y, [borda + borda[:1]]) > 6 and all(math.hypot(x - u, y - v) > 2 for u, v in usados):
            malha("arbusto", x, y, 0, g.uniform(0, 360), g.uniform(1.0, 1.9)); circ(x, y, 1)
    print("árvores", len(novas), "bancos", f)
    salvar("praca-do-sesc-santos", id_cartografia="68", titulo="Praça do Sesc Santos", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=90, distancia_lod=110, excluir_pontos=[], sem_arvores=[],
           spawn={"pos_local": [-15, -4.6], "park_local": [-52, 38], "foto_frente_local": [-22, -10.6], "foto_frente_altura": 2, "foto_iso_local": [-60, 60], "foto_iso_altura": 45})


def chorinho():
    """Chorinho no Aquário: roda de músicos sob o pergolado de tijolos, plateia em cadeiras de plástico."""
    g = random.Random(50); centro, giro = [3270.1, 6269.8], 270.0; TIJ, VIGA = "#a4573f", "#d8cfbf"
    m = Malha(); R = [0, 2, 4, 6, 8, 9.2]; N = 40  # piso redondo de pedra
    m.grade([[(r * math.cos(-i * math.tau / N), r * math.sin(-i * math.tau / N), .055) for r in R] for i in range(N)], [[rgb("#cfc4b6") * (1 + .07 * ruido2(r * math.cos(i * .157) * 1.3, r * math.sin(i * .157) * 1.3, 3)) for r in R] for i in range(N)], True); m.salvar("chorinho_piso"); malha("chorinho_piso", tex="paralelepipedo", escala_uv=-.7, sem_bruma=True)
    m = Malha(); A = [math.radians(190 + 160 * i / 8) for i in range(9)]; pol = lambda r, a: (r * math.cos(a), r * math.sin(a))
    for a in A:  # pilares duplos de tijolo aparente
        for r in (8.2, 10.6):
            x, y = pol(r, a); q = Malha()
            for k in range(34):
                z = .082 * k; c = tuple(rgb(TIJ) * g.uniform(.86, 1.14)); cubo(q, -.225, .225, -.225, .225, z + .012, z + .082, c); cubo(q, -.21, .21, -.21, .21, z, z + .012, "#b9ab98")
            junta(m, q, x, y, 0, math.degrees(a)); circ(x, y, .32)
    for r in (8.2, 10.6):
        for i in range(32):
            a0, a1 = math.radians(187 + 166 * i / 32), math.radians(187 + 166 * (i + 1) / 32); p, q = pol(r, a0), pol(r, a1); q2 = Malha(); L = math.dist(p, q) / 2 + .02; cubo(q2, -L, L, -.09, .09, 2.79, 3.03, VIGA); junta(m, q2, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
    for i in range(48):  # ripas
        a = math.radians(188 + 164 * i / 47); q = Malha(); cubo(q, 7.6, 11.2, -.05, .05, 3.03, 3.19, VIGA); junta(m, q, 0, 0, 0, math.degrees(a))
    m.salvar("chorinho_pergola"); malha("chorinho_pergola")
    m = Malha()  # trepadeiras e canteiro atrás dos músicos
    for i in range(26):
        a = math.radians(g.uniform(192, 348)); x, y = pol(g.uniform(8.6, 10.6), a); m.folhas((x, y, g.uniform(2.9, 3.35)), (1.0, .8, .42), 46, .15, ["#4f7a34", "#6a9440", "#39622a", "#7fa84c"], i)
    for i in range(15):
        a = math.radians(196 + 148 * i / 14); x, y = pol(9.4, a); m.folhas((x, y, .8), (.95, .75, .85), 95, .17, ["#3f6a30", "#4f7f3a", "#6a9440", "#2f5528"], 60 + i)
        if 3 < i < 11:
            circ(x, y, .8)
    m.salvar("chorinho_folhas"); malha("chorinho_folhas")
    m = Malha(); palco = [(-3.6, "violao", "#e9e6de"), (-2.35, "cavaquinho", "#2f3a44"), (-1.1, "flauta", "#f3f1ec"), (.15, "pandeiro", "#5a7f9f"), (1.4, "violao", "#2a2a2e"), (2.65, "violao", "#a8443a")]
    for x, inst, cor in palco:
        y = -4.6 + .09 * x * x; a = 14 * x / 3; cadeira(m, x, y, a); sentado(g, x, y, a, cor, "#2c2f36", inst); circ(x, y, .4)
        p = Malha(); cubo(p, -.012, .012, -.012, .012, 0, 1.0, "#2a2a2a"); p.quad((.24, 0, .92), (-.24, 0, .92), (-.24, -.0, 1.2), (.24, .0, 1.2), "#f2f0e8"); p.quad((-.24, .012, .90), (.24, .012, .90), (.24, .012, 1.2), (-.24, .012, 1.2), "#2c2c2e"); [tronco(p, (0, 0, .3), (.26 * math.cos(k * 2.09), .26 * math.sin(k * 2.09), 0), .01, .01, "#2a2a2a", 4) for k in range(3)]; junta(m, p, x * .93, y + .85, 0, a)
    for x in (-5.7, 5.2):  # caixas de som
        [tronco(m, (x, -3.6, .8), (x + .45 * math.cos(k * 2.09), -3.6 + .45 * math.sin(k * 2.09), 0), .02, .02, "#1d1d1f", 5) for k in range(3)]; tronco(m, (x, -3.6, .7), (x, -3.6, 1.6), .025, .025, "#1d1d1f", 5); cubo(m, x - .22, x + .22, -3.8, -3.4, 1.6, 2.3, "#17181a"); m.torno([(0, .0), (.001, .15)], "#3a3c40", 0, 0, 3); circ(x, -3.6, .35)
    m.salvar("chorinho_roda"); malha("chorinho_roda"); m = Malha(); n = 0
    for k, r in enumerate((4.3, 5.35, 6.4, 7.45, 8.5)):  # plateia em arcos, com corredor no meio
        q = round(math.radians(150) * r / .78)
        for i in range(q + 1):
            t = 15 + 150 * i / q
            if abs(t - 90) * math.radians(1) * r < .75 or g.random() < .06:
                continue
            x, y = r * math.cos(math.radians(t)), -2.4 + r * math.sin(math.radians(t)); a = math.degrees(math.atan2(-3.6 - y, -x)) - 90 + g.uniform(-6, 6); cadeira(m, x, y, a, "#f3f2ee" if g.random() < .85 else g.choice(("#4a8a6a", "#c84a4a", "#3f62a8"))); circ(x, y, .33); n += 1
            if g.random() < .93:
                sentado(g, x, y, a)
    m.salvar("chorinho_plateia"); malha("chorinho_plateia"); print("plateia", n)
    im = Image.new("RGB", (512, 256), (30, 92, 128)); d = ImageDraw.Draw(im); d.rectangle((0, 196, 512, 256), fill=(236, 178, 72)); d.text((256, 70), "CHORINHO", font=_fonte(78), fill=(250, 246, 234), anchor="mm"); d.text((256, 146), "NO AQUÁRIO", font=_fonte(60), fill=(250, 214, 120), anchor="mm"); d.text((256, 226), "música na praça", font=_fonte(32), fill=(40, 50, 60), anchor="mm"); im.save(DADOS / "marco-chorinho-faixa.png")
    painel((-1.7, -6.75), (1.7, -6.75), .75, 2.45, "chorinho_faixa"); bloco(-1.75, 1.75, -6.84, -6.77, .65, 2.5, "#2c2c2e"); ret(-1.75, 1.75, -6.9, -6.6)
    for x, y in ((-9.8, 4.5), (9.8, 4.5), (-8.8, -9.2), (8.8, -9.2)):
        malha("poste_led", x, y, 0, math.degrees(math.atan2(-y, -x)) - 90); circ(x, y, .2)
    for x, y, e in ((-12.5, -4, 1.0), (12.5, -5, 1.05), (-13, 6, .95), (13, 7, 1.0), (4, -13.6, 1.1), (-5, -13.4, 1.0)):
        malha("palmeira", x, y, 0, g.uniform(0, 360), e); circ(x, y, .35)
    salvar("chorinho-no-aquario", id_cartografia="50", titulo="Chorinho no Aquário", centro=centro, giro_graus=giro, raio_visivel=420, raio_colisao=24, distancia_lod=80, excluir_pontos=[], sem_arvores=[[0, 0, 13]],
           spawn={"pos_local": [0, 3], "park_local": [0, 24], "foto_frente_local": [-1.5, 9.5], "foto_frente_altura": 2, "foto_iso_local": [16, 18], "foto_iso_altura": 13})


LAGOA_MARGEM = [(-100.4, 43.5), (-95.6, 38.7), (-90.7, 34.1), (-85.4, 29.2), (-82.0, 26.3), (-79.0, 22.5), (-74.6, 18.9), (-70.0, 15.4), (-65.5, 12.8), (-61.8, 12.0), (-57.9, 11.5), (-54.3, 12.0), (-52.6, 14.2), (-50.4, 15.1), (-47.5, 20.0), (-43.2, 21.3), (-41.7, 22.2), (-40.8, 25.6), (-38, 27.3), (-35.4, 28.2), (-34.2, 26.9), (-28.9, 25.8), (-24.4, 26.4), (-19, 26.9), (-13.1, 27.9), (-7.9, 29.0), (-1.2, 29.3), (2.3, 30.8), (7.7, 32.7), (10.7, 34.6)]


def lagoa():
    """Lagoa da Saudade: palco flutuante de cobertura curva, arquibancada, píer de pedra, praça de skate, quiosques e ponte pênsil."""
    g = random.Random(219); centro, giro = [-1412.0, 1838.0], 0.0; MAD, CONC, FERRO = "#5a4232", "#cfcac0", "#3a2c24"
    im = Image.new("RGB", (1024, 512), (110, 78, 58)); d = ImageDraw.Draw(im, "RGBA")  # lona do palco: folhagem em marrom
    for _ in range(900):
        x, y, a, r = g.randint(0, 1024), g.randint(0, 512), g.uniform(0, 6.3), g.randint(16, 60); c = g.choice(((74, 50, 38), (142, 104, 76), (96, 66, 48), (164, 122, 88), (60, 42, 34))); d.polygon([(x, y), (x + r * math.cos(a) + r * .25 * math.sin(a), y + r * math.sin(a) - r * .25 * math.cos(a)), (x + 1.9 * r * math.cos(a), y + 1.9 * r * math.sin(a)), (x + r * math.cos(a) - r * .25 * math.sin(a), y + r * math.sin(a) + r * .25 * math.cos(a))], fill=(*c, 150))
    im.save(DADOS / "marco-lagoa-lona.png")
    for nome, linhas, cor, tinta in (("placa", ("LAGOA DA SAUDADE", "Morro da Nova Cintra"), (112, 58, 34), (246, 236, 214)), ("gruta", ("GRUTA SANTA SARA KALI", "Santa Sara Kali Cave"), (112, 58, 34), (246, 236, 214))):
        im = Image.new("RGB", (512, 160), cor); d = ImageDraw.Draw(im); d.rectangle((6, 6, 505, 153), outline=tinta, width=3); d.text((256, 60), linhas[0], font=_fonte(42 if nome == "placa" else 32), fill=tinta, anchor="mm"); d.text((256, 116), linhas[1], font=_fonte(28), fill=tinta, anchor="mm"); im.save(DADOS / f"marco-lagoa-{nome}.png")
    # Palco flutuante.
    PX, PY, L, W, H = -42.0, 36.5, 10.5, 5.2, 6.4; m = Malha(); cubo(m, PX - 7.6, PX + 7.6, PY - 4.6, PY + 4.6, -.1, .62, "#2b2c2e", "#3b3d40")
    for i in range(24):
        cubo(m, PX - 7.6, PX + 7.6, PY - 4.6 + i * .383, PY - 4.6 + i * .383 + .02, .62, .628, "#26282a")
    for s_ in (-1, 1):
        for y in (-4.2, 4.2):
            for dx in (-.16, .16):
                for dy in (-.16, .16):
                    tronco(m, (PX + s_ * 7.2 + dx, PY + y + dy, .6), (PX + s_ * 7.2 + dx, PY + y + dy, 4.3), .03, .03, "#d5d8da", 4)
            for k in range(9):
                tronco(m, (PX + s_ * 7.2 - .16, PY + y + .16, .7 + .4 * k), (PX + s_ * 7.2 + .16, PY + y + .16, 1.1 + .4 * k), .016, .016, "#c3c7ca", 4); tronco(m, (PX + s_ * 7.2 + .16, PY + y - .16, .7 + .4 * k), (PX + s_ * 7.2 + .16, PY + y + .16, 1.1 + .4 * k), .016, .016, "#c3c7ca", 4)
        for y in (-4.6, 4.6):  # flutuadores
            tronco(m, (PX + s_ * 7.6, PY + y, .22), (PX + s_ * (L + .3), PY + y, .22), .16, .16, "#d5d8da", 8); tronco(m, (PX + s_ * 7.6, PY + y, .62), (PX + s_ * (L - .1), PY + y, .62), .05, .05, "#d5d8da", 5)
        for y in np.linspace(-4.6, 4.6, 6):
            tronco(m, (PX + s_ * 7.6, PY + y, .22), (PX + s_ * (L + .2), PY + y, .22), .05, .05, "#d5d8da", 5)
        cubo(m, PX + s_ * 7.2 - .35, PX + s_ * 7.2 + .35, PY - 5.0, PY - 4.55, .62, 2.6, "#17181a")
    for y0 in (PY + 4.55,):  # guarda-corpo do lado da água
        for z in (1.0, 1.35, 1.7):
            tronco(m, (PX - 7.5, y0, z), (PX + 7.5, y0, z), .022, .022, "#d5d8da", 5)
        for i in range(8):
            x = PX - 7.5 + i * 15 / 7; tronco(m, (x, y0, .6), (x, y0, 1.7), .025, .025, "#d5d8da", 5)
    curva = lambda t: (PX + L * math.cos(t), .25 + H * math.sin(t) ** .92)
    ang = [math.pi - math.pi * i / 28 for i in range(29)]
    for y in (-W, W):
        for a, b in zip(ang, ang[1:]):
            (x0, z0), (x1, z1) = curva(a), curva(b); tronco(m, (x0, PY + y, z0), (x1, PY + y, z1), .10, .10, "#2c2320", 6)
    for a in ang[::4]:
        x, z = curva(a); tronco(m, (x, PY - W, z - .08), (x, PY + W, z - .08), .05, .05, "#c3c7ca", 5)
    cubo(m, PX - 1.1, PX + 1.1, 21.4, PY - 4.55, .30, .42, "#8b8f92"); [tronco(m, (PX + s_ * 1.1, 21.4, z), (PX + s_ * 1.1, PY - 4.6, z), .025, .025, "#9aa0a4", 5) for s_ in (-1, 1) for z in (.9, 1.4)]; [tronco(m, (PX + s_ * 1.1, 21.4 + k * 2.5, .4), (PX + s_ * 1.1, 21.4 + k * 2.5, 1.4), .025, .025, "#9aa0a4", 5) for s_ in (-1, 1) for k in range(5)]
    for k, (x, inst, c) in enumerate(((-3.4, "violao", "#2a2a2e"), (-1.1, "cavaquinho", "#e9e6de"), (1.2, "pandeiro", "#c8553a"), (3.4, "violao", "#3f5f8f"))):
        b = Malha(); cadeira(b, 0, 0, 0); junta(m, b, PX + x, PY - .8, .63, 180); sentado(g, PX + x, PY - .8, 180, c, "#2c2f36", inst, z=.63)
    m.salvar("lagoa_palco"); malha("lagoa_palco", z=0)
    m = Malha(); m.grade([[(curva(a)[0], PY + y, curva(a)[1] + .06) for y in (-W, -W / 2, 0, W / 2, W)] for a in ang[::-1]], [[rgb("#ffffff")] * 5] * 29); m.salvar("lagoa_lona"); malha("lagoa_lona", tex="lagoa_lona", escala_uv=-9, luz=1.0)
    # Margem de concreto com mourões de madeira e cabos.
    m = Malha(); mar = LAGOA_MARGEM; ult = None
    for (a, b), (c, d) in zip(mar, mar[1:]):
        Lm = math.hypot(c - a, d - b); u, v = (c - a) / Lm, (d - b) / Lm; q = Malha(); cubo(q, -.12, Lm + .12, -1.9, 0, -.5, .10, "#b9b3a6", CONC); cubo(q, -.12, Lm + .12, -.30, .02, .10, .24, "#c4beb1"); junta(m, q, a, b, 0, math.degrees(math.atan2(v, u)))
    poste = [p for p in ao_longo(mar, 2.3, -.18) if not (-48.5 < p[0] < -33) and p[0] < 5]; ant = None
    for x, y, a in poste:
        q = Malha(); cubo(q, -.09, .09, -.09, .09, .1, 1.18, MAD); cubo(q, -.13, .13, -.13, .13, 1.0, 1.1, "#4a3628"); junta(m, q, x, y, 0, a); circ(x, y, .22)
        if ant and math.dist(ant, (x, y)) < 3.4:
            for z in (.42, .68, .94):
                tronco(m, (*ant, z), (x, y, z), .016, .016, "#8f8a80", 4)
        ant = (x, y)
    # Arquibancada voltada para o palco.
    for i in range(4):
        cubo(m, -47.0, -34.0, 20.2 - 1.15 * i, 21.35 - 1.15 * i, 0, .14 + .30 * i, "#bdb8ac", CONC)
    cubo(m, -47.0, -34.0, 16.0, 16.75, 0, 1.04, "#bdb8ac", CONC); m.salvar("lagoa_margem"); malha("lagoa_margem"); ret(-47, -34, 16, 21.2)
    # Largo redondo, calçadas e relva.
    m = Malha(); [gramado(m, *q, 2, .046, ("#cfcab4", "#dfe0a8", "#c8cf9a")) for q in ((-58, -48, -12, 10), (-48, -34, -12, 19), (-34, 2, -12, 25.5))]; gramado(m, 2, 40, -30, 30, 3, .046, ("#c9b99a", "#d9caa6", "#c8cf9a")); m.salvar("lagoa_relva"); malha("lagoa_relva", tex="grama", escala_uv=-3.2, luz=1.12, sem_bruma=True)
    m = Malha(); disco = lambda x, y, r, z, c, n=30: [m.tri([(x, y, z), (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z), (x + r * math.cos((i + 1) * math.tau / n), y + r * math.sin((i + 1) * math.tau / n), z)], c, 1.0) for i in range(n)]
    faixa = lambda l, w, z, c: [m.quad(*[(x, y, z) for x, y in q], c, 1.0) for (a, b), (e, h) in zip(l, l[1:]) for k in [w / math.hypot(e - a, h - b)] for q in [((a + (h - b) * k, b - (e - a) * k), (e + (h - b) * k, h - (e - a) * k), (e - (h - b) * k, h + (e - a) * k), (a - (h - b) * k, b + (e - a) * k))]]
    caminho = [(-58, 1), (-53.3, 6.8), (-47.9, 10.9), (-40.5, 14.9)], [(-40.5, 14.9), (-32, 13.0), (-26, 10.5), (-20.2, 8.4), (-9.2, 2.6), (-7.8, .2), (-5.8, -8.8), (-1.3, -16.4), (5.7, -20.7), (10.9, -21.4)], [(-33, 13.2), (-31, 19), (-26, 22), (-15.6, 23), (-7.6, 20.9), (1.7, 18), (13.8, 13.7)], [(13.8, 13.7), (21, 8.4), (24.6, 4.9), (25.9, -.7)]
    for l in caminho:
        faixa(l, 1.35, .062, "#c9c2b4"); [disco(x, y, 1.35, .0625, "#c9c2b4", 14) for x, y in l[1:-1]]
    disco(-21, 20.4, 6.0, .066, "#ddd8cc"); disco(-21, 20.4, 5.5, .069, "#d2ccbf"); disco(12, -1, 12.6, .066, "#86ab98", 40); m.salvar("lagoa_calcada"); malha("lagoa_calcada", sem_bruma=True)
    # Praça de skate: caixotes, rampas, escada e corrimão, em verde-água com lados amarelos.
    m = Malha(); VD, AM, VM = "#8fb4a0", "#d3a63a", "#a8452f"; ox, oy = 12, -1
    def cunha(x0, x1, y0, y1, h, eixo="x", s_=1):
        q = Malha(); q.recorte([(0, 0), (1, 0), (1, 1)], 0, 1, AM, VD); lx, ly = x1 - x0, y1 - y0; q.v = [((x0 + x * lx if s_ > 0 else x1 - x * lx), y0 + y * ly, z * h) if eixo == "x" else (x0 + y * lx, (y0 + x * ly if s_ > 0 else y1 - x * ly), z * h) for x, y, z in q.v]; junta(m, q)
        m.quad(*[(x0, y0, .01 + (h if (s_ < 0) else 0)), (x1, y0, .01 + (h if s_ > 0 else 0)), (x1, y1, .01 + (h if s_ > 0 else 0)), (x0, y1, .01 + (h if s_ < 0 else 0))] if eixo == "x" else [(x0, y0, .01 + (h if s_ < 0 else 0)), (x1, y0, .01 + (h if s_ < 0 else 0)), (x1, y1, .01 + (h if s_ > 0 else 0)), (x0, y1, .01 + (h if s_ > 0 else 0))], VD, 1.05)
    cubo(m, ox - 8.5, ox - 3, oy - 9, oy - 5.5, 0, 1.0, "#7ba08c", VD); cunha(ox - 8.5, ox - 3, oy - 5.5, oy - 2.6, 1.0, "y", -1); cunha(ox - 3, ox + .2, oy - 9, oy - 5.5, 1.0, "x", -1); ret(ox - 8.5, ox - 3, oy - 9, oy - 5.5)
    cubo(m, ox - 1.2, ox + 1.2, oy + .4, oy + 2.4, 0, .62, AM, VD); cunha(ox - 4.2, ox - 1.2, oy + .4, oy + 2.4, .62, "x", 1); cunha(ox + 1.2, ox + 4.2, oy + .4, oy + 2.4, .62, "x", -1); ret(ox - 1.2, ox + 1.2, oy + .4, oy + 2.4)
    for x, y, a, b, h, c in ((5.5, -6.5, 3.4, 1.1, .5, VM), (-7.5, 4.6, 4.0, .8, .42, VM), (4.5, 7.6, 3.6, .7, .36, "#4a4d50")):
        cubo(m, ox + x - a / 2, ox + x + a / 2, oy + y - b / 2, oy + y + b / 2, 0, h, c, "#c25a40" if c == VM else "#6a6e72"); ret(ox + x - a / 2, ox + x + a / 2, oy + y - b / 2, oy + y + b / 2)
    for i in range(4):
        cubo(m, ox + 6.0, ox + 10.0, oy - 2 - .38 * i, oy - 1.62 - .38 * i, 0, .16 * (i + 1), "#7ba08c", VD)
    cubo(m, ox + 6.0, ox + 10.0, oy - 4.6, oy - 3.14, 0, .64, "#7ba08c", VD); ret(ox + 6, ox + 10, oy - 4.6, oy - 1.6)
    for a, b in (((8, -3.4, 1.3), (8, -.9, .62)), ((-2.6, 5.4, .45), (.6, 5.4, .45))):
        A_, B_ = (ox + a[0], oy + a[1], a[2]), (ox + b[0], oy + b[1], b[2]); tronco(m, A_, B_, .045, .045, "#26282a", 6); [tronco(m, q, (q[0], q[1], 0), .04, .04, "#26282a", 6) for q in (A_, B_)]
    m.salvar("lagoa_skate"); malha("lagoa_skate")
    # Quiosques de telha com churrasqueira e mesas de pedra; brinquedos.
    m = Malha()
    for x, y, a in ((-7.0, 11.5, 8), (3.5, 21.5, -12), (24.5, 17, 20), (-1, -25, 30)):
        q = Malha()
        for u in (-2.0, 2.0):
            for v in (-1.7, 1.7):
                cubo(q, u - .1, u + .1, v - .1, v + .1, 0, 2.4, "#7a5a40")
        cubo(q, -2.2, 2.2, -1.9, 1.9, 2.36, 2.5, "#6a4c36"); C = [(-2.7, -2.4), (2.7, -2.4), (2.7, 2.4), (-2.7, 2.4)]
        for i in range(4):
            (e, f_), (h, j) = C[i], C[(i + 1) % 4]; n = 8
            for k in range(n):
                p0, p1 = (e + (h - e) * k / n, f_ + (j - f_) * k / n), (e + (h - e) * (k + 1) / n, f_ + (j - f_) * (k + 1) / n); q.tri([(*p0, 2.42), (*p1, 2.42), (0, 0, 3.9)], tuple(rgb("#b85a3a") * (.86 if k % 2 else 1.06)), .9 + .1 * (i % 2)); q.tri([(*p1, 2.40), (*p0, 2.40), (0, 0, 3.8)], "#5f4636", .7)
        cubo(q, -1.9, -.9, -1.6, -1.0, 0, 1.0, "#a4573f"); cubo(q, -1.75, -1.05, -1.55, -1.05, 1.0, 2.2, "#a4573f"); cubo(q, -.2, 1.5, -.4, .4, .68, .78, "#c4beb1"); cubo(q, .4, .9, -.2, .2, 0, .68, "#a9a396"); [cubo(q, -.2, 1.5, s_ * .85 - .17, s_ * .85 + .17, .36, .44, "#c4beb1") for s_ in (-1, 1)]; [cubo(q, u - .1, u + .1, s_ * .85 - .1, s_ * .85 + .1, 0, .36, "#a9a396") for s_ in (-1, 1) for u in (.1, 1.2)]
        junta(m, q, x, y, .02, a); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); [circ(x + ca * u - sa * v, y + sa * u + ca * v, .22) for u in (-2, 2) for v in (-1.7, 1.7)]; circ(x + ca * .65, y + sa * .65, .9)
    AZ, VR, AMR = "#2f7fc0", "#cc3a34", "#e8b83a"; q = Malha()  # brinquedo grande
    for u in (-1.2, 1.2):
        for v in (-1.2, 1.2):
            tronco(q, (u, v, 0), (u, v, 2.9), .07, .07, AZ, 7)
    cubo(q, -1.3, 1.3, -1.3, 1.3, 1.35, 1.47, AMR); [q.tri([(a_, b_, 2.9), (c_, d_, 2.9), (0, 0, 3.8)], VR, .95) for (a_, b_), (c_, d_) in (((-1.6, -1.6), (1.6, -1.6)), ((1.6, -1.6), (1.6, 1.6)), ((1.6, 1.6), (-1.6, 1.6)), ((-1.6, 1.6), (-1.6, -1.6)))]
    for i in range(8):  # escorregador
        y0, y1 = 1.3 + i * .38, 1.3 + (i + 1) * .38; z = lambda k: 1.4 * (1 - k / 8) ** 1.15 + .12; q.quad((-.35, y0, z(i)), (.35, y0, z(i)), (.35, y1, z(i + 1)), (-.35, y1, z(i + 1)), AZ, 1.1)
        for s_ in (-1, 1):
            q.quad((s_ * .35, y0, z(i)), (s_ * .35, y1, z(i + 1)), (s_ * .37, y1, z(i + 1) + .22), (s_ * .37, y0, z(i) + .22), "#2566a0"); q.quad((s_ * .37, y0, z(i) + .22), (s_ * .37, y1, z(i + 1) + .22), (s_ * .35, y1, z(i + 1)), (s_ * .35, y0, z(i)), "#2566a0")
    for i in range(5):
        cubo(q, -1.7, -1.3, -.4, .4, .25 * i, .25 * i + .06, VR)
    junta(m, q, -20.5, 11.8, .02, 20); circ(-20.5, 11.8, 1.9); q = Malha()  # balanço
    for x in (-2.2, 2.2):
        for v in (-.9, .9):
            tronco(q, (x, v, 0), (x, 0, 2.4), .05, .05, VR, 6)
    tronco(q, (-2.2, 0, 2.4), (2.2, 0, 2.4), .06, .06, VR, 6)
    for x in (-1.2, 0, 1.2):
        cubo(q, x - .22, x + .22, -.12, .12, .5, .55, AZ); [tronco(q, (x + k * .2, 0, .55), (x + k * .2, 0, 2.4), .012, .012, "#55595c", 4) for k in (-1, 1)]
    junta(m, q, -29, 6, .02, -12); ret(-31.2, -26.8, 5.2, 6.8); m.salvar("lagoa_praca"); malha("lagoa_praca")
    # Gruta de Santa Sara Kali: pedras empilhadas, imagem no nicho e flores.
    m = Malha(); GX, GY = -49.0, 1.5
    for i in range(16):
        a = math.pi * i / 15; [rocha(m, GX + 1.75 * math.cos(a) + g.uniform(-.1, .1), GY - .3 + g.uniform(-.2, .2), .3 + 2.0 * math.sin(a), .55, g, g.choice(("#7a766c", "#8b867a", "#6a675e"))) for _ in range(1)]
    cubo(m, GX - 1.5, GX + 1.5, GY - 1.0, GY - .7, 0, 2.2, "#4a463e"); cubo(m, GX - .5, GX + .5, GY - .65, GY - .15, 0, .8, "#a39c8c"); m.torno([(.8, .24), (1.1, .21), (1.45, .17), (1.7, .19), (1.78, .07)], "#3f78b8", GX, GY - .4, 10); m.torno([(1.76, .03), (1.80, .085), (1.92, .09), (2.02, .03)], "#4a3024", GX, GY - .4, 9); m.torno([(1.0, .27), (1.7, .22), (1.95, .12), (2.05, .05)], "#e8c04a", GX, GY - .52, 10)
    for _ in range(40):
        m.torno([(0, .05), (.12, .07), (.18, .01)], g.choice(("#d8405a", "#f0d24a", "#f4f0ea", "#c85ab0", "#e87a3a")), GX + g.uniform(-1.3, 1.3), GY + g.uniform(-.1, .7), 5)
    for x, y in ((-44, 5.0), (-52.5, 8.2)):
        [cubo(m, x + s_ * 1.1 - .05, x + s_ * 1.1 + .05, y - .16, y - .06, 0, 2.3, MAD) for s_ in (-1, 1)]; cubo(m, x - 1.35, x + 1.35, y - .06, y - .01, 1.5, 2.36, "#703a22"); ret(x - 1.3, x + 1.3, y - .2, y + .1)
    m.salvar("lagoa_gruta"); malha("lagoa_gruta"); ret(GX - 2, GX + 2, GY - 1, GY); painel((-45.3, 5.0), (-42.7, 5.0), 1.52, 2.34, "lagoa_gruta"); painel((-53.8, 8.2), (-51.2, 8.2), 1.52, 2.34, "lagoa_placa")
    # Ponte pênsil de madeira até a mata.
    m = Malha(); A_, B_ = (-7.6, 20.9), (6.2, 57.1); Lp = math.dist(A_, B_); u, v = (B_[0] - A_[0]) / Lp, (B_[1] - A_[1]) / Lp; q = Malha(); n = 118; zf = lambda t: .09 + .28 * (2 * t - 1) ** 4
    for i in range(n):
        t = i / n; y = 6.5 + (Lp - 7.5) * t; cubo(q, -.95, .95, y, y + (Lp - 7.5) / n * .84, zf(t) - .05, zf(t) + g.uniform(0, .012), tuple(rgb("#6e5847") * g.uniform(.76, 1.12)))
    for s_ in (-1, 1):
        k = 17
        for i in range(k + 1):
            t = i / k; y = 6.5 + (Lp - 7.5) * t; h = 1.12 + .55 * (2 * t - 1) ** 4; cubo(q, s_ * .98 - .06, s_ * .98 + .06, y - .06, y + .06, zf(t) - .1, zf(t) + h, FERRO)
            if i < k:
                t2 = (i + 1) / k; y2 = 6.5 + (Lp - 7.5) * t2; h2 = 1.12 + .55 * (2 * t2 - 1) ** 4
                for f_ in (.28, .62, 1.0):
                    tronco(q, (s_ * .98, y, zf(t) + h * f_), (s_ * .98, y2, zf(t2) + h2 * f_), .045 if f_ == 1 else .035, .045 if f_ == 1 else .035, FERRO, 4)
        for y in (6.5, Lp - 1):
            cubo(q, s_ * 1.0 - .14, s_ * 1.0 + .14, y - .14, y + .14, 0, 2.3, "#2f5f48")
    ang_p = math.degrees(math.atan2(v, u)) - 90; junta(m, q, *A_, 0, ang_p); m.salvar("lagoa_ponte"); malha("lagoa_ponte"); pisos = []
    for i in range(46):
        d_ = 5.0 + (Lp - 5.0) * i / 45; x, y = A_[0] + u * d_, A_[1] + v * d_; pisos.append([round(x, 2), round(y, 2), 1.7, 1.5])
        if 6.5 < d_ < Lp - 1:
            [circ(x - v * s_ * 1.25, y + u * s_ * 1.25, .28) for s_ in (-1, 1)]
    # Jatos de água, pescadores e patos.
    m = Malha()
    for x0, y0, dx, dy, h in ((-52, 52, -30, 18, 13), (-49, 56, 26, 26, 11)):
        P = [(x0 + dx * t, y0 + dy * t, .1 + 4 * h * t * (1 - t)) for t in np.linspace(0, 1, 19)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            tronco(m, a, b, .10 + .014 * i, .114 + .014 * i, "#e6f0f4", 5)
        for _ in range(60):
            t = g.uniform(.55, 1); x, y, z = x0 + dx * t + g.uniform(-.9, .9), y0 + dy * t + g.uniform(-.9, .9), max(.1, .1 + 4 * h * t * (1 - t) - g.uniform(0, 1.6)); r = g.uniform(.05, .13); m.tri([(x - r, y, z), (x + r, y, z), (x, y, z + r * 2)], "#eef5f8", 1.0)
    m.salvar("lagoa_jatos"); malha("lagoa_jatos"); m = Malha()
    for x, y, a in ((-39.5, 20.0, 0), (-37.6, 20.0, 4), (-36, 18.8, -5), (-45.6, 18.8, 8), (-44.6, 20.0, 0)):
        sentado(g, x, y - .1, a, z=-.02 + (0 if y > 19.5 else .28))
    x, y = -20.2, 26.2; sentado(g, x, y, 0, "#2f8fc0", tocando="vara", z=-.12); cubo(m, x - .3, x + .3, y - .3, y + .25, 0, .30, "#8a6a4a")
    for _ in range(7):
        x, y, a = g.uniform(-14, -2), g.uniform(24.4, 27.6), g.uniform(0, 360); q = Malha(); q.torno([(.10, .03), (.16, .13), (.26, .15), (.34, .08), (.36, .01)], "#23272a", 0, 0, 8, ry=1.7); tronco(q, (0, .18, .28), (0, .27, .50), .05, .04, "#f0eeea", 6); q.torno([(.46, .03), (.52, .06), (.58, .02)], "#f0eeea", 0, .29, 6); cubo(q, -.02, .02, .33, .43, .50, .53, "#c8453a"); [cubo(q, s_ * .06 - .012, s_ * .06 + .012, 0, .03, 0, .12, "#c89a3a") for s_ in (-1, 1)]; junta(m, q, x, y, .05, a)
    m.salvar("lagoa_vida"); malha("lagoa_vida")
    for x, y in ((-50, 9), (-38, 11.5), (-28.5, 14.5), (-9.5, 24.5), (-3, 8), (25.5, -12), (27, 8), (3, -17)):
        malha("sesc_poste", x, y, 0, g.choice((0, 90))); circ(x, y, .15)
    # Arvoredo: palmeiras no largo e mata em volta.
    novas, u_ = [], []; C2 = [list(l) for l in caminho]
    def poe(x, y, h, e, livre, folga=2.2):
        if all(math.hypot(x - a, y - b) > livre for a, b in u_) and longe_de(x, y, C2 + [[A_, B_]]) > folga and longe_de(x, y, [mar]) > 3 and math.hypot(x - 12, y + 1) > 14.2 and math.hypot(x + 21, y - 20.4) > 7.2 and not (-48 < x < -33 and 14 < y < 27) and all(math.hypot(x - a, y - b) > 3.6 for a, b in ((-7, 11.5), (3.5, 21.5), (24.5, 17), (-1, -25), (-20.5, 11.8), (-29, 6), (-49, 1.5), (-44, 5))):
            u_.append((x, y)); novas.append((h, centro[0] + x, centro[1] + y, e))
    for _ in range(260):
        poe(g.uniform(-24, 3), g.uniform(-12, 22), g.uniform(9, 14), "fixa:palmeira", 4.2)
    for _ in range(300):
        poe(g.uniform(-54, -24), g.uniform(-14, 12), g.uniform(8, 12), g.choice(("fixa:inga", "fixa:ipe", "fixa:palmeira", "fixa:jambolao")), 6.5)
    mata = [(30, -30), (62, -30), (62, 62), (-3, 62), (2, 54), (14, 50), (22, 50), (22, 36), (28, 24)]
    dentro = lambda x, y, q: sum((b > y) != (e > y) and x < (d_ - a) * (y - b) / (e - b) + a for (a, b), (d_, e) in zip(q, q[1:] + q[:1])) % 2
    for _ in range(900):
        x, y = g.uniform(-3, 62), g.uniform(-30, 62)
        if dentro(x, y, mata):
            poe(x, y, g.uniform(9, 15), g.choice(("fixa:jambolao", "fixa:inga", "fixa:figueira", "fixa:palmeira", "fixa:paineira", "fixa:jambolao")), 5.2, 2.6)
    plantar([(centro[0] + x, centro[1] + y) for x, y in ((-58, 2), (-36, -14), (2, -36), (62, -36), (62, 64), (-5, 64), (-1, 52), (17, 50), (18, 40), (8, 33), (-40, 26))], novas); print("árvores", len(novas))
    salvar("lagoa-da-saudade", id_cartografia="219", titulo="Lagoa da Saudade", centro=centro, giro_graus=giro, raio_visivel=560, raio_colisao=105, distancia_lod=130, excluir_pontos=[[-1435.2, 1842.6]], sem_arvores=[[-42, 4, 17], [-22, 6, 20], [-4, 8, 20], [12, -2, 21], [22, 14, 14], [4, -24, 12]], pisos_sobre_agua=pisos,
           spawn={"pos_local": [-12, 21], "park_local": [-50, -8], "foto_frente_local": [-34, 62], "foto_frente_altura": 9, "foto_iso_local": [-70, 60], "foto_iso_altura": 26})


# ---------------------------------------------------------------- volumes de planta livre
def _anel(poli, desloc=0.):
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    q = Polygon(poli)
    if desloc:
        q = q.buffer(desloc, join_style=2)
    return [tuple(c) for c in orient(q, 1).exterior.coords[:-1]]


def prisma_poli(m, poli, z0, z1, cor, topo=None, fundo=None):
    """Volume de contorno qualquer, com paredes, tampo e, se pedido, forro."""
    from malha_util import orelhas
    q = _anel(poli)
    for a, b in zip(q, q[1:] + q[:1]):
        n = max(1, round(math.dist(a, b) / 4)); e = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(n):
            c, d = e(i / n), e((i + 1) / n); m.quad((*c, z0), (*d, z0), (*d, z1), (*c, z1), tuple(rgb(cor) * (1 + .05 * ruido2(c[0] * .3, c[1] * .3 + z0, 5))))
    for t in orelhas(q):
        if topo:
            m.tri([(x, y, z1) for x, y in t], topo)
        if fundo:
            m.tri([(x, y, z0) for x, y in t[::-1]], fundo)


def faixa_poli(m, poli, z0, z1, esp, cor, topo=None):
    """Guarda-corpo maciço que segue o contorno."""
    a, b = _anel(poli), _anel(poli, -esp)
    prisma = lambda q, inv: [m.quad(*[(*u, z) for u, z in (((c, z0), (d, z0), (d, z1), (c, z1)) if not inv else ((d, z0), (c, z0), (c, z1), (d, z1)))], cor) for c, d in zip(q, q[1:] + q[:1])]
    prisma(a, False); prisma(b, True)
    if len(a) == len(b):
        k = min(range(len(b)), key=lambda i: math.dist(a[0], b[i])); b = b[k:] + b[:k]
        for i in range(len(a)):
            j = (i + 1) % len(a); m.quad((*a[i], z1), (*a[j], z1), (*b[j], z1), (*b[i], z1), topo or cor)


def sesc():
    """Sesc Santos: terraços de concreto aparente em dois níveis, cobertura de dez gomos, bloco do teatro, piscinas e quadras."""
    g = random.Random(67); centro, giro = [2870.0, 4960.0], 38.5; CON, CON2, PISO, VID = "#b9b1a2", "#cdc6b8", "#c9c3b7", "#20272c"
    im = Image.new("RGB", (512, 512), (92, 84, 72)); d = ImageDraw.Draw(im)  # forro de pirâmides de concreto
    for i in range(-1, 3):
        for j in range(-1, 3):
            x, y = i * 256, j * 256
            for t, c in (((0, 0, 256, 0), (74, 66, 56)), ((256, 0, 256, 256), (112, 102, 88)), ((256, 256, 0, 256), (132, 122, 106)), ((0, 256, 0, 0), (88, 80, 68))):
                d.polygon([(x + t[0], y + t[1]), (x + t[2], y + t[3]), (x + 128, y + 128)], fill=c)
            for a in ((0, 0, 256, 0), (0, 0, 0, 256), (0, 0, 256, 256), (256, 0, 0, 256)):
                d.line((x + a[0], y + a[1], x + a[2], y + a[3]), fill=(168, 158, 142), width=14)
    im.save(DADOS / "marco-sesc-trelica.png")
    im = Image.new("RGB", (256, 128), (26, 32, 36)); d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle((i * 64 + 4, 6, i * 64 + 60, 122), fill=(34 + i * 4, 44 + i * 4, 50 + i * 5)); d.polygon([(i * 64 + 10, 122), (i * 64 + 34, 6), (i * 64 + 46, 6), (i * 64 + 22, 122)], fill=(58, 72, 80))
    d.rectangle((0, 46, 255, 50), fill=(20, 22, 24)); im.save(DADOS / "marco-sesc-vidro.png")
    im = Image.new("RGB", (256, 128), (185, 177, 162)); d = ImageDraw.Draw(im); d.text((128, 70), "sesc", font=_fonte(92), fill=(34, 74, 140), anchor="mm"); d.arc((60, -40, 200, 60), 20, 160, fill=(226, 140, 40), width=8); im.save(DADOS / "marco-sesc-letreiro.png")
    T1 = [(-15, -3), (-15, 14), (17, 47), (46, 47.5), (53, 54.5), (81, 55), (88, 48), (88, 36), (74, 36), (74, -42), (60, -49), (17, -51), (-5.5, -29), (-5.5, -4)]
    T2 = [(-2, -27), (-2, 2), (8, 14), (24, 29), (46, 30), (52, 36), (74, 36), (74, -40), (58, -46), (18, -47)]
    CX, CY, R = 37.0, -16.0, 30.0; gomo = [(CX + R * math.cos(math.radians(18 + 36 * i)), CY + R * math.sin(math.radians(18 + 36 * i))) for i in range(10)]
    m = Malha(); prisma_poli(m, T1, 3.5, 3.9, CON, PISO); faixa_poli(m, T1, 3.3, 5.0, .45, CON, CON2); prisma_poli(m, T2, 7.0, 7.4, CON, PISO); faixa_poli(m, T2, 6.8, 8.5, .45, CON, CON2)
    # Colunas facetadas e muro baixo entre elas.
    for poli, z0, z1, rec in ((T1, 0, 3.5, -1.6), (T2, 3.9, 7.0, -1.6)):
        q = _anel(poli, rec)
        for a, b in zip(q, q[1:] + q[:1]):
            n = max(1, round(math.dist(a, b) / 7.5))
            for i in range(n):
                x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; m.loft([(z0, .38, .38), (z1 - .9, .38, .38), (z1, .85, .85)], CON2, x, y, .08)
    # Cobertura: dez gomos claros entre nervuras grossas, com cume cortado.
    ZE, ZT, r0 = 10.6, 17.6, 3.2; ap = [(CX + r0 * math.cos(math.radians(18 + 36 * i)), CY + r0 * math.sin(math.radians(18 + 36 * i))) for i in range(10)]
    for i in range(10):
        a, b, c, e = gomo[i], gomo[(i + 1) % 10], ap[(i + 1) % 10], ap[i]; tons = ("#bfc3c6", "#cfd2d3", "#b4b8bb")
        for k in range(6):
            u, v = k / 6, (k + 1) / 6; P = lambda t, w: tuple(np.array([*a, ZE]) * (1 - t) * (1 - w) + np.array([*b, ZE]) * t * (1 - w) + np.array([*c, ZT]) * t * w + np.array([*e, ZT]) * (1 - t) * w)
            m.quad(P(0, u), P(1, u), P(1, v), P(0, v), tuple(rgb(tons[k % 3]) * g.uniform(.96, 1.04)))
        # nervura radial
        rx, ry = math.cos(math.radians(18 + 36 * i)), math.sin(math.radians(18 + 36 * i)); nx, ny = -ry, rx; L0, L1, w0, w1 = R + 2.4, r0 - .6, 1.25, .75; zz = lambda r: ZE + (ZT - ZE) * (R - r) / (R - r0)
        pt = lambda r, s, w, dz: (CX + rx * r + nx * s * w, CY + ry * r + ny * s * w, zz(r) + dz)
        m.quad(pt(L0, -1, w0, 1.0), pt(L0, 1, w0, 1.0), pt(L1, 1, w1, 1.0), pt(L1, -1, w1, 1.0), CON2); m.quad(pt(L0, 1, w0, -1.2), pt(L1, 1, w1, -.4), pt(L1, 1, w1, 1.0), pt(L0, 1, w0, 1.0), CON); m.quad(pt(L1, -1, w1, -.4), pt(L0, -1, w0, -1.2), pt(L0, -1, w0, 1.0), pt(L1, -1, w1, 1.0), CON); m.quad(pt(L0, -1, w0, -1.2), pt(L0, 1, w0, -1.2), pt(L0, 1, w0, 1.0), pt(L0, -1, w0, 1.0), CON)
        # viga de borda e pilar inclinado
        q = Malha(); L = math.dist(a, b); cubo(q, 0, L, -.5, .5, ZE - .9, ZE + .35, CON, CON2); junta(m, q, a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); m.loft([(7.4, .55, .55), (ZE - .6, .7, .7)], CON2, a[0], a[1], .1)
    m.torno([(ZT - .5, 3.3), (ZT + 1.1, 3.0), (ZT + 1.3, 2.4), (ZT + 1.5, .1)], CON2, CX, CY, 10)
    # Bloco do teatro e do palco, cego, de cobertura em faixas.
    prisma_poli(m, [(75, -43), (101, -43), (101, 35), (75, 35)], 0, 13.5, CON, "#8d8a84"); prisma_poli(m, [(76, -43.5), (101.4, -43.5), (101.4, -22), (76, -22)], 0, 20.0, CON2, "#9a968e")
    for i in range(12):
        y = -20 + 4.55 * i; cubo(m, 75.3, 100.7, y, y + 2.2, 13.5, 13.9, "#a9a59d", "#b9b5ad")
    for z in (4.5, 9.0):  # juntas de forma
        cubo(m, 74.95, 101.05, 34.98, 35.06, z, z + .10, "#8d8676")
    # Escada helicoidal de concreto no terraço e jardineiras curvas.
    for i in range(26):
        a, b = math.radians(i * 15), math.radians((i + 1) * 15); z = 3.9 + i * .135; f = lambda r, t: (15 + r * math.cos(t), 24 + r * math.sin(t))
        m.quad((*f(2.0, a), z - .3), (*f(2.0, b), z - .16), (*f(2.0, b), z + 1.1), (*f(2.0, a), z + .96), CON2); m.quad((*f(1.9, b), z - .16), (*f(1.9, a), z - .3), (*f(1.9, a), z + .96), (*f(1.9, b), z + 1.1), CON); m.quad((*f(.4, a), z), (*f(1.95, a), z), (*f(1.95, b), z + .1), (*f(.4, b), z + .1), CON2)
    m.torno([(3.9, .4), (8.3, .4)], CON, 15, 24, 12); folh = Malha()
    for x, y, r, z in ((1, 21, 2.6, 3.9), (12, 33, 3.0, 3.9), (22, 40, 2.4, 3.9), (33, 39, 3.2, 3.9), (45, 40, 2.6, 3.9), (62, 46, 3.4, 3.9), (76, 46, 2.8, 3.9), (-10, 8, 2.2, 3.9), (3, 5, 1.8, 7.4), (20, 21, 2.4, 7.4), (34, 24.5, 2.6, 7.4), (60, 28, 3, 7.4), (68, 20, 2.4, 7.4)):
        m.torno([(z, r), (z + .55, r), (z + .56, r - .3), (z + .45, r - .32, "#4f6f36"), (z + .46, .01, "#5d8040")], CON2, x, y, 18)
        for _ in range(3):
            a, u = g.uniform(0, 6.3), g.uniform(0, r * .6); q = Malha(); folhagem_baixa(q, 0, 0, g, g.uniform(.9, 1.5), 20, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#8a2f3c", "#b04a4a", "#6a3a34"), ("#7fa84c", "#a8c06a", "#5f8a3c")))); junta(folh, q, x + u * math.cos(a), y + u * math.sin(a), z + .45)
    for i in range(64):  # plantas que pendem dos terraços
        q = _anel(T1 if i % 2 else T2, -.6); j = g.randrange(len(q)); a, b = q[j], q[(j + 1) % len(q)]; t = g.random(); x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; folh.folhas((x, y, 5.0 if i % 2 else 8.5), (1.1, 1.1, .45), 22, .20, ["#4f7a34", "#6a9440", "#39622a", "#7fa84c"], i)
    m.salvar("sesc_predio"); malha("sesc_predio"); folh.salvar("sesc_jardins"); malha("sesc_jardins")
    from malha_util import orelhas
    m = Malha(); [m.tri([(x, y, z) for x, y in t[::-1]], "#ffffff", 1.0) for poli, z in ((T1, 3.46), (T2, 6.96), (_anel(gomo, -.4), ZE - .3)) for t in orelhas(_anel(poli))]; m.salvar("sesc_forro"); malha("sesc_forro", tex="sesc_trelica", escala_uv=-6.5)
    for poli, z0, z1, rec in ((T1, .0, 3.45, -2.2), (T2, 3.9, 6.95, -2.2), (gomo, 7.4, ZE - .3, -1.0)):
        q = _anel(poli, rec)
        for a, b in zip(q, q[1:] + q[:1]):
            painel(b, a, z0, z1, "sesc_vidro", max(1, round(math.dist(a, b) / 7)))
            if z0 == 0:
                base.parede_circ(a, b, .9)
    ret(74.5, 101.5, -43.5, 35)
    q = _anel(T1); a, b = (17, 47), (46, 47.5); painel((22, 47.2), (27, 47.28), 3.45, 4.9, "sesc_letreiro")
    # Conjunto aquático, quadras e parquinho, nas posições da imagem CBERS-4A.
    m = Malha(); cubo(m, -57, 6, 22, 57.5, 0, .10, "#d8c4b2", "#dccabb"); cubo(m, -57, -26, 3, 22, 0, .10, "#d8c4b2", "#dccabb")
    agua = lambda poli, z: [m.tri([(x, y, z) for x, y in t], "#35aed0", 1.05) for t in orelhas(_anel(poli))]
    G = [(-50, 27), (-37, 27), (-34, 34), (2, 34), (9, 44), (4, 52.5), (-44, 52.5), (-50, 47)]; faixa_poli(m, _anel(G, .5), .1, .24, .5, "#eef0ec"); agua(G, .21)
    for x in range(-30, 0, 5):
        cubo(m, x - .08, x + .08, 34.6, 52, .211, .222, "#1f7ea6")
    for x, y, r in ((-24, 47, 3.6), (-13, 48, 3.0)):  # ilhas redondas escuras
        m.torno([(.2, r * .55), (.55, r * .6), (.62, r), (.86, r), (.87, .01)], "#3a3532", x, y, 26)
    c = [(-42 + 7 * math.cos(i * math.tau / 28), 12 + 7 * math.sin(i * math.tau / 28)) for i in range(28)]; faixa_poli(m, _anel(c, .5), .1, .22, .5, "#eef0ec"); agua(c, .2); base.parede_circ((-50, 27), (-50, 52), 1.2); ret(-50, 6, 27.5, 52.5); circ(-42, 12, 7.4)
    for i in range(26):  # guarda-sóis e espreguiçadeiras
        x, y = (-10 + (i % 13) * 1.9, 24.5 + (i % 13) * 1.75 + (i // 13) * -3.0) if i < 26 else (0, 0)
        if x < 12 and not (-16 < x < 17 and y > 47 - (17 - x)):
            m.torno([(.1, .22), (.18, .2), (.19, .03), (2.3, .03)], "#d9d6cd", x, y, 7); m.torno([(2.05, 1.5), (2.12, 1.45), (2.55, .1), (2.6, .02)], "#f4f1ea", x, y, 8); circ(x, y, .3)
    for i in range(22):
        x = -47 + i * 2.2; q = Malha(); cubo(q, -.32, .32, -.2, 1.2, .28, .36, "#f3f2ee"); q.quad((-.32, -.2, .36), (.32, -.2, .36), (.32, -.75, .85), (-.32, -.75, .85), "#f3f2ee"); q.quad((.32, -.2, .33), (-.32, -.2, .33), (-.32, -.75, .82), (.32, -.75, .82), "#dedcd4"); [cubo(q, u - .03, u + .03, v - .03, v + .03, 0, .28, "#dedcd4") for u in (-.28, .28) for v in (-.1, 1.1)]; junta(m, q, x, 54.4, .1, 180)
    QU = (((-54, -24, -20.5, .5), "#6a5a8f", "#4f5fa0", "#7a6a9a"), ((-34, -13, -48, -23.5), "#7f8f9c", "#4a86b8", "#b8574a"), ((-56, -37, -48, -23.5), "#5f7f6a", "#3f8fc0", "#4f7a5f"))
    quadra(m, -54, -24, -20.5, .5, .07, "#a8483c", "#3f74b8", "#3f74b8", "#4f86c8"); quadra(m, -34, -13, -48, -23.5, .07, "#7d9a80", "#3f8fc4", "#3f8fc4", "#4a9ad0"); quadra(m, -56, -37, -48, -23.5, .07, "#6d8f74", "#3b86bc", "#3b86bc", "#4a94c8")
    m.salvar("sesc_lazer"); malha("sesc_lazer"); m = Malha()
    for a, b in (((-54.5, 1), (-23.5, 1)), ((-23.5, 1), (-23.5, -21)), ((-54.5, 1), (-54.5, -21)), ((-54.5, -21), (-12.5, -21)), ((-12.5, -21), (-12.5, -48.5)), ((-12.5, -48.5), (-56.5, -48.5)), ((-56.5, -48.5), (-56.5, -21)), ((-35.5, -21), (-35.5, -48.5))):
        alambrado(m, a, b, 4.2, "#2c3a34", 3.4); base.parede_circ(a, b, .5) if False else ret(min(a[0], b[0]) - .1, max(a[0], b[0]) + .1, min(a[1], b[1]) - .1, max(a[1], b[1]) + .1)
    m.salvar("sesc_tela"); malha("sesc_tela"); m = Malha(); TR = "#5a3f30"  # parque de troncos
    disc = [(-13 + 7.6 * math.cos(i * math.tau / 20), -9 + 8.6 * math.sin(i * math.tau / 20)) for i in range(20)]; prisma_poli(m, disc, 0, .07, "#b8693c", "#b8693c")
    for x, y in ((-15, -13), (-10, -5)):
        [tronco(m, (x + u, y + v, 0), (x + u, y + v, 3.2), .13, .12, TR, 7) for u in (-1.2, 1.2) for v in (-1.2, 1.2)]; cubo(m, x - 1.4, x + 1.4, y - 1.4, y + 1.4, 1.35, 1.5, TR); m.torno([(3.0, 2.1), (3.05, 2.1), (4.2, .25), (4.3, .02)], "#4a3428", x, y, 6)
    for k in range(9):
        t = k / 8; x, y = -14 + 3.4 * t, -12 + 6 * t; tronco(m, (x - .7, y + .4, 1.4 - .3 * math.sin(math.pi * t)), (x + .7, y - .4, 1.4 - .3 * math.sin(math.pi * t)), .1, .1, TR, 6)
    for s_ in (-1, 1):
        [tronco(m, (-14 + 3.4 * k / 6 + s_ * .7, -12 + 6 * k / 6 - s_ * .4, 2.2 - .3 * math.sin(math.pi * k / 6)), (-14 + 3.4 * (k + 1) / 6 + s_ * .7, -12 + 6 * (k + 1) / 6 - s_ * .4, 2.2 - .3 * math.sin(math.pi * (k + 1) / 6)), .05, .05, "#8a7a5a", 5) for k in range(6)]
    for i in range(7):
        y0, y1 = -3.6 + i * .42, -3.6 + (i + 1) * .42; z = lambda k: 1.45 * (1 - k / 7) + .1; m.quad((-10.35, y0, z(i)), (-9.65, y0, z(i)), (-9.65, y1, z(i + 1)), (-10.35, y1, z(i + 1)), "#cc3a34", 1.05)
    m.salvar("sesc_parque"); malha("sesc_parque"); circ(-15, -13, 1.8); circ(-10, -5, 1.8)
    # Entrada: calçadão de pedra portuguesa em ondas, canteiros e gradil.
    im = Image.new("RGB", (256, 256), (226, 220, 206)); d = ImageDraw.Draw(im)
    for j in range(-1, 5):
        P = [(x, j * 64 + 18 * math.sin(x / 256 * math.tau * 2)) for x in range(0, 257, 4)]; d.polygon(P + [(x, y + 32) for x, y in P[::-1]], fill=(66, 64, 62))
    im.save(DADOS / "marco-sesc-ondas.png"); m = Malha(); m.grade([[(x, y, .055) for y in np.linspace(48, 68, 6)] for x in np.linspace(19, 37, 6)], [[rgb("#ffffff")] * 6] * 6); m.salvar("sesc_ondas"); malha("sesc_ondas", tex="sesc_ondas", escala_uv=-2.6, sem_bruma=True)
    m = Malha(); [gramado(m, *q, 2.5, .05, ("#cfcab4", "#dfe0a8", "#c8cf9a")) for q in ((-57, 18.5, 57.5, 67), (37.5, 101, 56, 65.5), (6, 18.5, 48, 57.5), (-60, -6, -56, -49), (17, 74, -60, -51.5))]; m.salvar("sesc_grama"); malha("sesc_grama", tex="grama", escala_uv=-3, luz=1.1)
    m = Malha(); [grade_ferro(m, a, b, .4, 1.6, "#3d4448", .5) or cubo(m, min(a[0], b[0]) - .1, max(a[0], b[0]) + .1, min(a[1], b[1]) - .12, max(a[1], b[1]) + .12, 0, .42, CON2) for a, b in (((-60, 68), (19, 68)),)]; m.salvar("sesc_gradil"); malha("sesc_gradil"); ret(-60, 19, 67.8, 68.2)
    novas = []
    for x in range(-56, 18, 6):
        novas.append((g.uniform(8, 12), *mundo(centro, giro, x + g.uniform(-1, 1), 62 + g.uniform(-1.5, 2)), g.choice(("fixa:inga", "fixa:jambolao", "fixa:palmeira", "fixa:palmeira"))))
    for x in range(41, 100, 8):
        novas.append((g.uniform(7, 10), *mundo(centro, giro, x, 61 + g.uniform(-2, 2)), g.choice(("fixa:inga", "fixa:ipe", "fixa:palmeira"))))
    for x in range(-56, 72, 9):
        novas.append((g.uniform(7, 10), *mundo(centro, giro, x, -54.5), g.choice(("fixa:inga", "fixa:jambolao"))))
    plantar([mundo(centro, giro, x, y) for x, y in ((-62, 69), (103, 66), (103, -58), (-62, -58))], novas)
    for x, y, e in ((-3, 26, .8), (4, 19.5, .85), (13, 52, .9)):
        malha("palmeira", x, y, 0, g.uniform(0, 360), e); circ(x, y, .35)
    salvar("sesc-santos", id_cartografia="67", titulo="Sesc Santos", centro=centro, giro_graus=giro, raio_visivel=620, raio_colisao=125, distancia_lod=150, excluir_pontos=[[2914.0, 4987.3]], sem_arvores=[],
           spawn={"pos_local": [28, 64], "park_local": [28, 73], "foto_frente_local": [22, 66], "foto_frente_altura": 2, "foto_iso_local": [-30, 90], "foto_iso_altura": 45})


SAPO = [(27.3, 1.0, 8.4, 7.1, 118), (-23.7, 29.9, 13.9, 9.4, 36), (24.7, -13.6, 6.1, 3.6, 31), (32.9, 23.0, 12.5, 5.7, 118), (12.4, -5.1, 14.0, 5.1, 47), (3.2, -11.4, 8.9, 5.5, 128), (13.5, -13.0, 5.2, 4.7, 136), (8.2, -17.8, 5.4, 5.4, 128), (3.2, 1.5, 8.6, 6.3, 38), (36.9, 26.4, 11.7, 2.8, 117),
        (20.2, -8.4, 5.5, 4.4, 128), (30.7, 41.9, 8.7, 7.2, 109), (-2.6, -4.5, 6.7, 6.2, 128), (34.7, -15.8, 7.5, 6.8, 21), (18.2, -17.6, 6.3, 4.7, 136), (32.5, -7.1, 8.1, 5.6, 110), (-15.2, 9.9, 8.1, 4.0, 38), (-18.0, 13.7, 9.0, 5.1, 39), (-5.6, 13.0, 6.7, 2.6, 37), (12.4, 11.1, 8.8, 6.0, 119),
        (17.5, 22.8, 18.0, 10.9, 118), (20.9, 12.9, 7.7, 2.8, 28), (16.2, 42.9, 8.3, 5.9, 119), (18.4, 36.6, 4.5, 3.6, 118), (33.2, 34.5, 18.1, 6.1, 20), (23.2, 40.1, 9.7, 6.4, 115), (26.7, 23.4, 8.9, 3.6, 117), (27.1, -18.1, 6.1, 4.7, 121), (38.6, 8.0, 20.2, 6.7, 25), (19.7, 1.3, 6.9, 6.4, 25),
        (17.6, -40.7, 8.0, 3.2, 125), (14.0, -26.8, 9.9, 8.3, 124), (7.2, -3.4, 9.9, 4.0, 47), (.2, -15.9, 6.5, 3.5, 128), (0, 6.9, 11.0, 4.8, 38), (-11.5, 5.3, 8.7, 6.7, 38), (-4.5, 9.3, 6.8, 4.0, 39)]


def vila_sapo():
    """Vila Sapo: casas baixas de bloco e telha ondulada, no lugar das do mapa, e o Residencial Novo Horizonte na esquina."""
    g = random.Random(45); centro, giro = [4600.0, 5729.0], 0.0
    im = Image.new("RGB", (512, 512), (150, 148, 142)); d = ImageDraw.Draw(im)  # bloco de concreto aparente
    for j in range(12):
        for i in range(-1, 6):
            x = i * 85.33 + (j % 2) * 42.67; c = g.randint(136, 172); d.rectangle((x + 3, j * 42.67 + 3, x + 82, j * 42.67 + 39), fill=(c, c - 2, c - 8))
    _ruido(im, 9, np.random.default_rng(4)).save(DADOS / "marco-bloco-cimento.png")
    # Fachada do residencial: cinza claro com faixas escuras e uma laranja, um andar por repetição.
    im = Image.new("RGB", (512, 128), (206, 206, 204)); d = ImageDraw.Draw(im)
    for i in range(4):
        x = i * 128
        if i in (1, 3):
            d.rectangle((x, 0, x + 46, 128), fill=(104, 106, 110))
        if i == 2:
            d.rectangle((x + 8, 0, x + 24, 128), fill=(222, 150, 62))
        d.rectangle((x + 60, 34, x + 108, 84), fill=(240, 240, 238)); d.rectangle((x + 63, 37, x + 105, 81), fill=(66, 78, 88)); d.rectangle((x + 63, 37, x + 84, 81), fill=(214, 216, 214) if i % 2 else (84, 98, 108)); d.line((x + 84, 37, x + 84, 81), fill=(240, 240, 238), width=3)
    d.line((0, 1, 512, 1), fill=(178, 178, 176), width=2); im.save(DADOS / "marco-novo-horizonte.png")
    m = Malha(); bl = Malha(); PAR = ("#e6e0d2", "#8fb0b8", "#d8b98a", "#c98f7a", "#a8b89a", "#e9d9a0", "#d5d2ca"); POR = ("#6fb0a4", "#e9ebe8", "#8a4a3a", "#3f62a8", "#7a7f82", "#b0563e")
    for i, (x, y, l, w, a) in enumerate(SAPO):
        h = g.uniform(2.6, 3.0); dois = i in (1, 13, 20, 24); bloco_ = i % 3 != 0; q, k = Malha(), Malha(); X, Y = l / 2 - .08, w / 2 - .08
        cubo(k if bloco_ else q, -X, X, -Y, Y, 0, h, "#e9e6e0" if bloco_ else g.choice(PAR))
        if dois:
            cubo(k, -X, X * .3, -Y, Y, h, h + 2.6, "#e9e6e0"); cubo(q, -X - .3, X * .3 + .3, -Y - .3, Y + .3, h + 2.6, h + 2.72, "#a9a59c"); cubo(q, X * .3, X, -Y, Y, h, h + .12, "#a9a59c")
            for u in (-X + .2, X * .3 - .2):
                [cubo(q, u - .1, u + .1, v - .1, v + .1, h, h + 2.6, "#b9b5ac") for v in (-Y, Y)]
        else:
            telha_onda(q, -X - .3, X + .3, Y + .35, -Y - .35, h + .02, h + .55, g.choice(("#8f8a80", "#a39c90", "#7f7a72", "#9a5a42", "#8a7f74")), .5)
            for _ in range(5):
                u, v = g.uniform(-X, X), g.uniform(-Y, Y); z = h + .02 + .53 * (Y + .35 - v) / (2 * Y + .7) + .10; junta(q, (lambda b: (cubo(b, -.2, .2, -.1, .1, 0, .12, "#a4573f"), b)[1])(Malha()), u, v, z - .04, g.uniform(0, 90))
            if g.random() < .45:
                u = g.uniform(-X * .6, X * .6); q.torno([(h + .5, .5), (h + 1.3, .62), (h + 1.36, .64), (h + 1.5, .3), (h + 1.52, .02)], "#3f7fc0", u, -Y * .3, 12)
        for s_ in (-1, 1):  # portas, janelas e remendos nas duas fachadas compridas
            t = Malha(); n = max(1, int(l // 2.6))
            for j in range(n):
                u = -X + 2 * X * (j + .5) / n
                if (j + i) % 2 == 0:
                    vao(t, u, Y + .02, 0, 2.05, .85, 1, "porta", "#c9c4b8", g.choice(POR))
                elif g.random() < .75:
                    vao(t, u, Y + .02, 1.05, 1.95, 1.0, 1, "janela", "#d9d5ca")
                else:
                    cubo(t, u - .7, u + .7, Y, Y + .04, .2, 1.9, g.choice(("#b08a62", "#8fa6a8", "#9a8a72")))
            junta(q, t, giro=0 if s_ > 0 else 180)
        junta(m, q, x, y, 0, a); junta(bl, k, x, y, 0, a); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); n = max(1, round(l / w)); [circ(x + ca * t, y + sa * t, w * .46) for t in ([0] if n == 1 else [(-l / 2 + w / 2) + (l - w) * j / n for j in range(n + 1)])]
    m.salvar("sapo_casas"); malha("sapo_casas"); bl.salvar("sapo_blocos"); malha("sapo_blocos", tex="bloco_cimento", escala_uv=2.4)
    # Muro comprido da rua, com portões, tábuas e a placa azul, como na foto.
    a, b = (-21.8, 5), (23.2, -51); L = math.dist(a, b); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); m, bl = Malha(), Malha(); x = 0
    while x < L - 2:
        c = g.uniform(3.0, 6.5); t = g.choice(("bloco", "bloco", "cal", "tabua")); h = g.uniform(1.8, 2.5); c = min(c, L - x)
        if t == "bloco":
            cubo(bl, x, x + c, -.08, .08, 0, h, "#e9e6e0")
        elif t == "cal":
            cubo(m, x, x + c, -.08, .08, 0, h, g.choice(("#dcd6c8", "#cfc6b4", "#b8c4bc"))); cubo(m, x, x + c, -.1, .1, 0, .5, "#a4573f")
        else:
            [cubo(m, x + k * .3, x + k * .3 + .28, -.04, .04, 0, h + g.uniform(-.2, .15), tuple(rgb(g.choice(("#8a7458", "#a08a6a", "#7a6a58"))) * g.uniform(.85, 1.1))) for k in range(int(c / .3))]
        x += c
        if x < L - 4:
            cubo(m, x + .06, x + 1.5, -.05, .05, .05, 2.2, g.choice(POR)); cubo(m, x, x + .08, -.12, .12, 0, 2.4, "#c98a2e"); x += 1.56
    q = Malha(); junta(q, m, a[0], a[1], 0, an); m = q; q = Malha(); junta(q, bl, a[0], a[1], 0, an); bl = q; ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); base.parede_circ(a, b, .5)
    fora = lambda t, o: (a[0] + ca * t + sa * o, a[1] + sa * t - ca * o)
    for k in range(34):  # entulho, caixotes e mato na calçada
        x, y = fora(g.uniform(1, L - 1), -g.uniform(.4, 1.3)) if False else fora(g.uniform(1, L - 1), g.uniform(.4, 1.3)); e = Malha(); c = g.choice(("#a4573f", "#8d8374", "#b9a78a", "#6d6a5e")); r = g.uniform(.10, .30); cubo(e, -r, r, -r * .7, r * .7, 0, r * .8, c); junta(m, e, x, y, 0, g.uniform(0, 90))
        if k % 3 == 0:
            folhagem_baixa(m, x, y, g, .5, 10)
    m.salvar("sapo_muro"); malha("sapo_muro"); bl.salvar("sapo_muro_bloco"); malha("sapo_muro_bloco", tex="bloco_cimento", escala_uv=2.4)
    # Residencial Novo Horizonte: térreo e onze andares, na posição da imagem CBERS-4A.
    m = Malha(); RX, RY, RA, RL, RW, H = -21.5, 69.0, 41.0, 66.0, 13.0, 34.0; q = Malha(); X, Y = RL / 2, RW / 2; CL, ES = "#cfcfcd", "#6b6d71"
    for x0, x1, dy in ((-X, -4.5, 0), (4.5, X, 0)):
        cubo(q, x0, x1, -Y + dy, Y + dy, 0, H, CL, "#a9a69e"); cubo(q, x0 - .05, x1 + .05, -Y - .05 + dy, Y + .05 + dy, 0, 2.9, ES); cubo(q, x0 - .1, x1 + .1, -Y - .1, Y + .1, H, H + .9, CL, "#8f8c84"); cubo(q, x0 + .25, x1 - .25, -Y + .25, Y - .25, H + .5, H + .92, "#a3a098")
    cubo(q, -4.5, 4.5, -Y + 1.6, Y - 1.6, 0, H + 4.2, ES, "#8f8c84"); cubo(q, -3, 3, -Y - 1.6, -Y + 1.6, 2.5, 2.8, "#d9d6cd"); cubo(q, -2.2, 2.2, -Y + 1.5, -Y + 1.6, 0, 2.5, "#2c3740"); junta(m, q, RX, RY, 0, RA); W = lambda x, y: mundo((RX, RY), RA, x, y)
    m.salvar("sapo_residencial"); malha("sapo_residencial")
    for x0, x1 in ((-X, -4.5), (4.5, X)):
        for u, v in ((W(x0, Y + .06), W(x1, Y + .06)), (W(x1, -Y - .06), W(x0, -Y - .06))):
            for k in range(11):
                painel(u, v, 2.95 + 2.82 * k, 2.95 + 2.82 * (k + 1), "novo_horizonte", 2)
    for s_ in (-1, 1):
        u, v = W(s_ * (X + .06), s_ * Y), W(s_ * (X + .06), -s_ * Y)
        for k in range(11):
            painel(u, v, 2.95 + 2.82 * k, 2.95 + 2.82 * (k + 1), "novo_horizonte", .75)
    base.parede_circ(W(-X + 6, 0), W(X - 6, 0), 6.3)
    m = Malha(); q = Malha(); cubo(q, -X - 3, X + 3, -Y - 9.5, -Y, 0, .07, "#a9a69e", "#b5b1a8")  # pátio e vagas
    [cubo(q, -X + 3 + i * 2.7, -X + 3.1 + i * 2.7, -Y - 9, -Y - 4.6, .07, .078, "#eceae2") for i in range(20)]; junta(m, q, RX, RY, 0, RA); m.salvar("sapo_patio"); malha("sapo_patio")
    for i, t in enumerate((1, 2, 5, 6, 9, 12, 13, 17)):
        x, y = W(-X + 4.4 + t * 2.7, -Y - 6.8); malha(f"carro_{(i * 3 + 2) % 10}", x, y, .07, RA + 90); circ(x, y, 1.2)
    im = Image.new("RGB", (512, 96), (32, 84, 160)); d = ImageDraw.Draw(im); d.text((256, 34), "Rua República do Equador", font=_fonte(34), fill="white", anchor="mm"); d.text((256, 72), "VILA SAPO", font=_fonte(28), fill=(236, 226, 170), anchor="mm"); im.save(DADOS / "marco-sapo-placa.png")
    x, y = fora(9, 1.6); cilindro(x, y, 0, 3.1, .04, .04, "#8d9296", 8); circ(x, y, .15); u = (ca * .85, sa * .85); painel((x - u[0], y - u[1]), (x + u[0], y + u[1]), 2.55, 2.9, "sapo_placa"); painel((x + u[0], y + u[1]), (x - u[0], y - u[1]), 2.55, 2.9, "sapo_placa")
    novas = [(h, 4600 + x, 5729 + y, e) for h, x, y, e in ((11, -10, 32, "fixa:inga"), (10, -4, 41, "fixa:jambolao"), (11, 28, 60, "fixa:inga"), (9, 40, -34, "fixa:jambolao"), (9, 33, -40, "fixa:inga"), (8, 6, 27, "fixa:setecopas"), (9, 44, 18, "fixa:palmeira"))]
    plantar([(4600 + x, 5729 + y) for x, y in ((-30, 4), (22, -56), (58, -20), (46, 60), (2, 104), (-52, 46))], novas)
    pts = [[round(4600 + x, 1), round(5729 + y, 1)] for x, y, *_ in SAPO] + [[4566.8, 5789.8], [4568.3, 5782.3]]
    salvar("vila-sapo", id_cartografia="45", titulo="Vila Sapo", centro=centro, giro_graus=giro, raio_visivel=620, raio_colisao=105, distancia_lod=130, excluir_pontos=pts, sem_arvores=[],
           spawn={"pos_local": [-10, -18], "park_local": [-16, -10], "foto_frente_local": [-22, -4], "foto_frente_altura": 2, "foto_iso_local": [-60, -40], "foto_iso_altura": 40})


LUGARES = {"sesc-santos": sesc, "vila-sapo": vila_sapo, "lagoa-da-saudade": lagoa, "casa-martim-afonso": martim_afonso, "praca-do-sesc-santos": praca_sesc, "chorinho-no-aquario": chorinho, "quilombo-jose-theodoro-dos-santos-pereira": garrafao, "praca-da-biquinha-de-anchieta": biquinha, "praca-palmares": palmares, "museu-de-veiculos-memorial-necropole-ecumenica": memorial, "complexo-esportivo-e-recreativo-reboucas": reboucas, "ilha-diana": ilha_diana, "antigo-engenho-dos-erasmos": engenho}

if __name__ == "__main__":
    tex_pedra()
    for nome in sys.argv[1:] or LUGARES:
        LUGARES[nome]()
