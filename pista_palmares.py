#!/usr/bin/env python3
"""Pista de skate da Praça Palmares: bowl afundado, minirrampa, espinha, funbox, escadaria e muretas.

Eixo local da praça: +X ao longo da avenida Afonso Pena, +Y para a avenida Siqueira Campos, em metros.
Grava as malhas e também pistas_geradas.h, com o recorte do chão e as cotas por onde se anda.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from lugares_lote1 import circ, malha, painel, ret, tronco
from malha_util import Malha, orelhas, rgb, ruido2

AREA = [(-31, 8.2), (37.5, 8.2), (33, 17), (26, 25), (16, 32), (6, 36.5), (-4, 38.5), (-17, 37), (-24, 29.5), (-30, 22)]
PISO, PASSO = .02, .25
CZ = rgb("#c3c1bb")
FUNDO, RAIO = 1.75, 1.95


def concreto(x, y, k=1.0):
    """Cimento gasto: manchas largas, marcas de roda e um tom mais quente onde junta areia."""
    n = ruido2(x * .33, y * .37, 9); return CZ * k * (1 + .08 * ruido2(x * .8, y * .9, 3) - max(0, n - .25) * .22) * np.array([1.02 + .05 * n, 1.0, .985 - .05 * n])


# ---------------------------------------------------------------- formas
def contorno_bowl():
    """Feijão de dois lobos; a quina entre eles avança do lado da avenida."""
    a, b = Point(-21.0, 21.6).buffer(5.3, 48), Point(-12.0, 22.9).buffer(4.5, 48)
    ponte = Polygon([(-21, 21.6), (-12, 22.9), (-11.4, 27.35), (-21.7, 26.85)])
    f = unary_union([a, b, ponte]).buffer(1.6, 32).buffer(-3.2, 32).buffer(1.6, 32)
    r = f.exterior; n = 132; return Polygon([r.interpolate(i / n, normalized=True).coords[0] for i in range(n)])


BOWL = contorno_bowl()


def fundo_bowl(d):
    """Cota a uma distância d da borda, para dentro."""
    if d >= RAIO:
        return -FUNDO
    return -FUNDO + (RAIO - math.sqrt(max(0, RAIO ** 2 - (RAIO - d) ** 2))) * FUNDO / RAIO


class Quarter:
    """Rampa curva. (x, y) é o meio da parede de trás; ela desce no rumo ang (graus)."""

    def __init__(self, x, y, ang, w, h, r=2.3, patamar=1.0, crista=0.):
        self.x, self.y, self.ang, self.w, self.h, self.r, self.p, self.crista = x, y, ang, w, h, r, patamar, crista
        self.c, self.s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); self.comp = patamar + math.sqrt(r * r - (r - h) ** 2)

    def topo(self, v):
        return self.h + self.crista * max(0, math.cos(math.pi * v / self.w)) ** 1.3

    def z(self, u, v):
        h = self.topo(v); r = max(self.r, h * 1.02); L = math.sqrt(r * r - (r - h) ** 2); k = self.comp / (self.p + L)
        if u <= self.p * k:
            return h
        t = min(L, (u - self.p * k) / k); return r - math.sqrt(max(0, r * r - (L - t) ** 2))

    def local(self, x, y):
        dx, dy = x - self.x, y - self.y; return dx * self.c + dy * self.s, -dx * self.s + dy * self.c

    def cota(self, x, y):
        u, v = self.local(x, y); return self.z(u, v) if 0 <= u <= self.comp and abs(v) <= self.w / 2 else 0

    def mundo(self, u, v):
        return self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c

    def pe(self):
        return Polygon([self.mundo(u, v) for u, v in ((0, -self.w / 2), (self.comp, -self.w / 2), (self.comp, self.w / 2), (0, self.w / 2))])

    def desenhar(self, m, pintura=None, lateral="#8f8e88", coping=True):
        us = [0, self.p * .5] + [self.p + (self.comp - self.p) * i / 14 for i in range(15)]; vs = np.linspace(-self.w / 2, self.w / 2, max(5, int(self.w / .6)) + 1)
        P, C = [], []
        for u in us:
            linha, cor = [], []
            for v in vs:
                x, y = self.mundo(u, v); z = self.z(u, v); linha.append((x, y, z + PISO)); k = min(1, max(0, (self.comp - u) / (self.comp - self.p))) * (u >= self.p); c = concreto(x, y, 1.08 - .10 * (1 - k) * (u > self.p) + .22 * k * (self.c * .55 + self.s * .83))
                t = pintura(u, v, z) if pintura else None; cor.append(c if t is None else rgb(t) * (1 + .06 * ruido2(x * 2, y * 2, 4)))
            P.append(linha); C.append(cor)
        m.grade(P, C)
        for lado, i in ((-1, 0), (1, -1)):
            for a, b in zip(P, P[1:]):
                p, q = a[i], b[i]; f = [(p[0], p[1], 0), (q[0], q[1], 0), q, p]; m.tri(f[::-lado], lateral, .92)
        for a, b in zip(P[0], P[0][1:]):
            m.quad((b[0], b[1], 0), (a[0], a[1], 0), a, b, lateral, .85)
        if coping:
            i = 2
            for a, b in zip(P[i], P[i][1:]):
                tronco(m, (a[0], a[1], a[2] + .015), (b[0], b[1], b[2] + .015), .04, .04, "#7c8185", 6)


def onda_azul(u, v, z):
    """Mural de ondas do quarter que fica junto à Siqueira Campos."""
    k = z + .16 * math.sin(v * 2.6) + .10 * math.sin(v * 5.3 + 1)
    return "#e8eef0" if .72 < k < .84 or .30 < k < .37 else "#2d6fb4" if k > .84 else "#5fa6d6" if k > .37 else None


ONDA = Quarter(5.0, 34.2, -90, 7.5, 1.25, 2.1, 1.0)
MINI_A = Quarter(15.2, 13.0, 0, 6.4, 1.55, 2.3, 1.2)
MINI_B = Quarter(28.4, 13.0, 180, 6.4, 1.55, 2.3, 1.2)
CRISTA = Quarter(21.8, 9.0, 90, 5.6, 1.35, 2.2, .5, .95)
ESPINHA_A = Quarter(24.6, 20.6, 0, 4.2, 1.15, 1.7, .06)
ESPINHA_B = Quarter(24.6, 20.6, 180, 4.2, 1.15, 1.7, .06)
PRETO = Quarter(7.4, 9.1, 90, 4.2, 1.7, 2.4, 1.0)
QUARTERS = [ONDA, MINI_A, MINI_B, CRISTA, ESPINHA_A, ESPINHA_B, PRETO]
# Caixas: x0, x1, y0, y1, altura, cor do corpo, cor do topo.
MURETAS = [(-20.5, -7.6, 31.2, 31.75, .48, "#6d6b66", "#8f8d86"), (-20.5, -7.6, 31.75, 32.3, .92, "#35343a", "#77756f"), (-5.4, -4.8, 21.0, 25.6, .46, "#7b7872", "#a5a29a"), (10.0, 13.4, 26.0, 28.0, .28, "#8d8b85", "#bdbbb4"), (3.0, 8.4, 24.2, 24.8, .42, "#8d8b85", "#aeaca4")]
FUNBOX = (1.6, 9.6, 15.0, 21.0, 3.6, 7.6, 16.8, 19.2, .68)  # base e topo
CUNHA = (-10.2, -6.6, 13.6, 16.0, .62)  # sobe de x0 para x1
PLAT = (-6.6, -4.9, 13.6, 16.0); DEGRAUS = 4
BANCO = (-.6, 3.4, 8.8, 12.6, 1.05)  # rampa reta com patamar atrás


def cota(x, y):
    if not Polygon(AREA).contains(Point(x, y)):
        return PISO
    p = Point(x, y)
    if BOWL.contains(p):
        return fundo_bowl(BOWL.exterior.distance(p)) + PISO
    h = max(q.cota(x, y) for q in QUARTERS)
    for x0, x1, y0, y1, a, *_ in MURETAS:
        if x0 <= x <= x1 and y0 <= y <= y1:
            h = max(h, a)
    x0, x1, y0, y1, a0, a1, b0, b1, a = FUNBOX
    if x0 < x < x1 and y0 < y < y1:
        h = max(h, a * min(1, (x - x0) / (a0 - x0), (x1 - x) / (x1 - a1), (y - y0) / (b0 - y0), (y1 - y) / (y1 - b1)))
    x0, x1, y0, y1, a = CUNHA
    if y0 <= y <= y1:
        if x0 <= x <= x1:
            h = max(h, a * (x - x0) / (x1 - x0))
        elif x1 < x <= PLAT[1]:
            h = max(h, a)
        elif PLAT[1] < x < PLAT[1] + DEGRAUS * .36:
            h = max(h, a * (1 - (int((x - PLAT[1]) / .36) + 1) / (DEGRAUS + 1)))
    x0, x1, y0, y1, a = BANCO
    if x0 <= x <= x1 and y0 <= y <= y1:
        h = max(h, a * min(1, (y1 - y) / (y1 - y0 - 1.1)))
    return h + PISO


# ---------------------------------------------------------------- malhas
def piso(m, forma, z=PISO, passo=1.0, k=1.0):
    """Cobre uma forma plana com quadros; os da borda são cortados na linha exata."""
    x0, y0, x1, y1 = forma.bounds
    for i in range(math.floor(x0 / passo), math.ceil(x1 / passo)):
        for j in range(math.floor(y0 / passo), math.ceil(y1 / passo)):
            c = box(i * passo, j * passo, (i + 1) * passo, (j + 1) * passo)
            if not forma.intersects(c):
                continue
            partes = [c] if forma.contains(c) else [g for g in getattr(forma.intersection(c), "geoms", [forma.intersection(c)]) if g.geom_type == "Polygon"]
            for g in partes:
                q = list(g.exterior.coords)[:-1]
                if g.area < 1e-4:
                    continue
                if not g.exterior.is_ccw:
                    q = q[::-1]
                for t in orelhas(q):
                    m.tri([(x, y, z) for x, y in t], [concreto(x, y, k) for x, y in t], 1.0)


def bowl(m):
    pts = np.array(BOWL.exterior.coords[:-1]); n = len(pts)
    if not BOWL.exterior.is_ccw:
        pts = pts[::-1]
    t = np.roll(pts, -1, 0) - np.roll(pts, 1, 0); nor = np.stack([-t[:, 1], t[:, 0]], 1); nor /= np.linalg.norm(nor, axis=1)[:, None]
    prof = [RAIO * (1 - math.cos(math.pi / 2 * i / 12)) for i in range(13)]; P, C = [], []
    for i in range(n):
        lin, cor = [], []
        for d in prof:
            x, y = pts[i] + nor[i] * d; z = fundo_bowl(d); k = 1.10 - .26 * (-z / FUNDO) + .24 * float(nor[i] @ (.55, .83)) * math.sin(math.pi / 2 * min(1, (RAIO - d) / RAIO + .15)); marca = .10 * max(0, ruido2(i * .9, d * .7, 5)) * (0 < d < RAIO * .8)
            lin.append((x, y, z + PISO)); cor.append(concreto(x, y, k) * (1 + marca))
        P.append(lin); C.append(cor)
    m.grade(P, C, True)
    miolo = Polygon([tuple(p[-1][:2]) for p in P]).buffer(0); piso(m, miolo, PISO - FUNDO, .9, .86)
    for a, b in zip(P, P[1:] + P[:1]):  # borda de aço
        tronco(m, (a[0][0], a[0][1], .045), (b[0][0], b[0][1], .045), .042, .042, "#6e7377", 6)
    # Trecho de parede mais alto, que abraça a ponta oeste.
    alto = [i for i in range(n) if pts[i][0] < -22.2 or (pts[i][1] > 25.2 and pts[i][0] < -18.0)]
    ini = next(i for i in alto if (i - 1) % n not in alto); seq = [(ini + k) % n for k in range(len(alto))]; H = .85
    g0 = [[(*(pts[i] - nor[i] * (.02 + .10 * (z / H) ** 2 * -1)), z + PISO) for z in (0, .3, .6, H)] for i in seq]; m.grade(g0, [[concreto(p[0], p[1], 1.10) for p in l] for l in g0])
    for a, b in zip(seq, seq[1:]):
        f = lambda i, d, z: (*(pts[i] - nor[i] * d), z); m.quad(f(a, -.08, H + PISO), f(a, .38, H + PISO), f(b, .38, H + PISO), f(b, -.08, H + PISO), "#c6c4bc", 1.0); m.quad(f(b, .38, 0), f(b, .38, H + PISO), f(a, .38, H + PISO), f(a, .38, 0), "#8e8c86", .9)
    for i in (seq[0], seq[-1]):
        a, b = pts[i] + nor[i] * .06, pts[i] - nor[i] * .38; m.quad((*a, 0), (*b, 0), (*b, H + PISO), (*a, H + PISO), "#9b9992", .95)
    for i in seq[2:-2:4]:
        x, y = pts[i] - nor[i] * .25; circ(float(x), float(y), .3)


def caixa(m, x0, x1, y0, y1, h, cor, topo, z0=0.):
    m.loft([(z0, (x1 - x0) / 2, (y1 - y0) / 2), (h, (x1 - x0) / 2, (y1 - y0) / 2, cor)], cor, (x0 + x1) / 2, (y0 + y1) / 2); m.quad((x0, y0, h + .006), (x1, y0, h + .006), (x1, y1, h + .006), (x0, y1, h + .006), topo, 1.0)


def corrimao(m, pts, h, cor="#2fbf5a", n=6, r=.035):
    """Corrimão com balaústres, sobre os pontos (x, y, z do chão)."""
    for a, b in zip(pts, pts[1:]):
        tronco(m, (a[0], a[1], a[2] + h), (b[0], b[1], b[2] + h), r, r, cor, 6)
        for i in range(n):
            t = i / (n - 1); p = [a[k] + (b[k] - a[k]) * t for k in range(3)]; tronco(m, (p[0], p[1], p[2]), (p[0], p[1], p[2] + h), r * .7, r * .7, cor, 5)


def rampas(m):
    for q, pint in ((ONDA, onda_azul), (MINI_A, None), (MINI_B, None), (CRISTA, None), (ESPINHA_A, None), (ESPINHA_B, None), (PRETO, None)):
        q.desenhar(m, pint, "#3a3b40" if q is PRETO else "#9a9891")


def obstaculos(m):
    from lugares_lote2 import folhagem_baixa
    g = random.Random(31)
    # Parede de wallride atrás do quarter escuro.
    caixa(m, 5.3, 9.5, 8.75, 9.1, 2.9, "#37383e", "#55565b"); ret(5.3, 9.5, 8.75, 9.1)
    for x0, x1, y0, y1, h, c, t in MURETAS:
        caixa(m, x0, x1, y0, y1, h, c, t)
        for y in (y0 + .02, y1 - .02):  # cantoneira de aço
            if x1 - x0 > y1 - y0:
                caixa(m, x0, x1, y - .025, y + .025, h + .018, "#6e7377", "#8a8f93", h - .04)
    x0, x1, y0, y1, a0, a1, b0, b1, h = FUNBOX; B, T = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    for i in range(4):
        j = (i + 1) % 4; m.tri([(*B[i], PISO), (*B[j], PISO), (*T[j], h + PISO), (*T[i], h + PISO)], [CZ * .84, CZ * .82, CZ * .94, CZ * .94])
    m.tri([(*p, h + PISO) for p in T], CZ * .92, 1.0); caixa(m, a0 + .3, a1 - .3, b1 - .75, b1 - .25, h + .36, "#86847d", "#b0aea6", h)
    # Cunha pintada, patamar e escadaria com corrimão verde.
    x0, x1, y0, y1, h = CUNHA; n = 12
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; z = lambda x: h * (x - x0) / (x1 - x0) + PISO; c = "#79a893" if i < 4 else "#d9d9d3" if i == 4 else "#8f6d86"
        m.quad((a, y0, z(a)), (b, y0, z(b)), (b, y1, z(b)), (a, y1, z(a)), c, 1.0)
        for y, s in ((y0, 1), (y1, -1)):
            for k in range(2):
                u, w = a + (b - a) * k / 2, a + (b - a) * (k + 1) / 2; f = [(u, y, 0), (w, y, 0), (w, y, z(w)), (u, y, z(u))]; m.tri(f[::s], "#ece9e0" if k else "#1e1f22", 1.0)
    caixa(m, PLAT[0], PLAT[1], y0, y1, h + PISO, "#77756e", "#a9a79f")
    for i in range(DEGRAUS):
        caixa(m, PLAT[1] + .36 * i, PLAT[1] + .36 * (i + 1), y0, y1, h * (1 - (i + 1) / (DEGRAUS + 1)) + PISO, "#8b8982", "#b3b1a9")
    e = PLAT[1] + .36 * DEGRAUS; corrimao(m, [(PLAT[1] - .1, y1 + .12, h), (e + .5, y1 + .12, 0)], .8, n=7); caixa(m, PLAT[0], PLAT[1], y1, y1 + .3, h + .06, "#77756e", "#a9a79f")
    m.recorte([(PLAT[1], 0), (e + .3, 0), (e + .3, .12), (PLAT[1], h + .06)], y0 - .45, y0, "#7b7972", "#a9a79f")
    # Rampa reta com barra em cima e o corrimão solto da foto.
    x0, x1, y0, y1, h = BANCO; yp = y0 + 1.1
    m.quad((x0, yp, h + PISO), (x1, yp, h + PISO), (x1, y1, PISO), (x0, y1, PISO), "#aeaca5"); m.quad((x0, y0, h + PISO), (x1, y0, h + PISO), (x1, yp, h + PISO), (x0, yp, h + PISO), "#a9a7a0", 1.0); m.quad((x1, y0, 0), (x0, y0, 0), (x0, y0, h), (x1, y0, h), "#8f8e88")
    for x, s in ((x0, -1), (x1, 1)):
        f = [(x, y0, 0), (x, y1, 0), (x, yp, h + PISO), (x, y0, h + PISO)]; m.tri(f[::s], "#8f8e88")
    tronco(m, (x0 + .2, yp - .1, h + .45), (x1 - .2, yp - .1, h + .45), .035, .035, "#cfd2d4", 6); [tronco(m, (x, yp - .1, h), (x, yp - .1, h + .45), .03, .03, "#cfd2d4", 5) for x in (x0 + .3, x1 - .3)]
    for x, z in ((18.4, .70), (21.0, .70), (22.6, .28)):
        tronco(m, (x, 17.4, 0), (x, 17.4, z), .05, .05, "#1f7a4d", 6)
    tronco(m, (18.1, 17.4, .72), (21.0, 17.4, .72), .05, .05, "#1f7a4d", 6); tronco(m, (21.0, 17.4, .72), (22.8, 17.4, .27), .05, .05, "#1f7a4d", 6)
    for x in (12.6, 14.2, 15.8):  # barra reta
        tronco(m, (x, 22.4, 0), (x, 22.4, .32), .03, .03, "#8a8f93", 5)
    tronco(m, (12.4, 22.4, .33), (16.0, 22.4, .33), .035, .035, "#8a8f93", 6)
    # Canteiros com palmeiras imperiais, dentro da pista.
    for x0, x1, y0, y1 in ((-7.6, -3.0, 10.6, 13.1), (12.2, 15.2, 18.3, 20.6)):
        caixa(m, x0 - .12, x1 + .12, y0 - .12, y1 + .12, .10, "#8c8a83", "#8c8a83"); caixa(m, x0, x1, y0, y1, .13, "#4d6b2f", "#5d8038")
        for _ in range(5):
            folhagem_baixa(m, g.uniform(x0 + .4, x1 - .4), g.uniform(y0 + .3, y1 - .3), g, .45, 9)
    # Alambrado baixo em volta, com duas entradas.
    c = LineString(AREA + AREA[:1]); L = c.length; k = 0.; COR = "#3b4144"
    livre = lambda d: min(abs(d - e_) for e_ in (6.0, L * .52)) < 1.6
    while k < L:
        a, b = c.interpolate(k).coords[0], c.interpolate(min(L, k + 1.6)).coords[0]
        if not livre(k + .8):
            tronco(m, (*a, 0), (*a, 1.05), .03, .03, COR, 5); [tronco(m, (*a, z), (*b, z), .022, .022, COR, 4) for z in (.12, .58, 1.05)]
            for i in range(1, 5):
                p = [a[j] + (b[j] - a[j]) * i / 5 for j in (0, 1)]; tronco(m, (*p, .12), (*p, 1.05), .009, .009, COR, 3)
            for i in range(2):
                circ(*[round(a[j] + (b[j] - a[j]) * (i + .5) / 2, 2) for j in (0, 1)], .12)
        k += 1.6
    for q in (MINI_A, MINI_B, CRISTA, ONDA, BANCO):  # paredes de trás: não se atravessa
        if isinstance(q, Quarter):
            for i in range(int(q.w / .7)):
                circ(*[round(v, 2) for v in q.mundo(-.12, -q.w / 2 + .35 + i * .7)], .18)
    ret(BANCO[0], BANCO[1], BANCO[2] - .2, BANCO[2])


def cabecalho(centro, giro):
    x0, y0, x1, y1 = Polygon(AREA).bounds; nx, ny = math.ceil((x1 - x0) / PASSO) + 1, math.ceil((y1 - y0) / PASSO) + 1
    z = [round(cota(x0 + i * PASSO, y0 + j * PASSO) * 100) for j in range(ny) for i in range(nx)]
    pol = AREA if Polygon(AREA).exterior.is_ccw else AREA[::-1]
    t = ["// Gerado por pista_palmares.py. Cotas em centímetros, no eixo local de cada pista.", "namespace pistas {",
         "const int16_t zPalmares[]={" + ",".join(map(str, z)) + "};",
         f"const Pista lista[]={{{{P{{{centro[0]},{centro[1]}}},{giro}*PI/180,{x0},{y0},{PASSO},{nx},{ny},zPalmares,{{" + ",".join(f"P{{{x},{y}}}" for x, y in pol) + "}}};", "}"]
    (Path(__file__).parent / "pistas_geradas.h").write_text("\n".join(t) + "\n", encoding="utf-8"); print("pistas_geradas.h", nx, "x", ny)


def construir(centro, giro):
    obst = [q.pe() for q in QUARTERS] + [box(*(FUNBOX[i] for i in (0, 2, 1, 3))), box(CUNHA[0], CUNHA[2], PLAT[1] + DEGRAUS * .36, CUNHA[3]), box(BANCO[0], BANCO[2], BANCO[1], BANCO[3])]
    m = Malha(); piso(m, Polygon(AREA).difference(unary_union([BOWL, *obst])), passo=1.5); m.salvar("palmares_piso"); malha("palmares_piso", tex="concreto", escala_uv=-4)
    m = Malha(); bowl(m); m.salvar("palmares_bowl"); malha("palmares_bowl", tex="concreto", escala_uv=-4)
    m = Malha(); rampas(m); m.salvar("palmares_quarters"); malha("palmares_quarters", tex="concreto", escala_uv=-4)
    m = Malha(); obstaculos(m); m.salvar("palmares_rampas"); malha("palmares_rampas")
    # Pinturas: mão erguida e grafites nas laterais da minirrampa, pichação nas muretas e no wallride.
    a, b = MINI_B, MINI_A
    painel((a.x + .03, a.y + 3.2), (a.x + .03, a.y - 3.2), .06, 1.57, "palmares_mao", 2); painel((b.x - .03, b.y - 3.2), (b.x - .03, b.y + 3.2), .06, 1.57, "palmares_cor", 2)
    painel((a.x - 1.2, a.y + 3.23), (a.x, a.y + 3.23), .06, 1.55, "palmares_mao", .5); painel((b.x, b.y + 3.23), (b.x + 1.2, b.y + 3.23), .06, 1.55, "palmares_cor", .5)
    painel((5.3, 9.13), (9.5, 9.13), 1.74, 2.88, "palmares_picho", 1); painel((-20.5, 32.33), (-7.6, 32.33), .04, .9, "palmares_picho", 3)
    painel((-7.6, 31.72), (-20.5, 31.72), .5, .9, "palmares_picho", 3)
    for x, y, e in ((-6.4, 11.8, 1.35), (-4.2, 12.0, 1.25), (13.7, 19.4, 1.3)):
        malha("palmeira", x, y, .1, x * 50 % 360, e); circ(x, y, .35)
    cabecalho(centro, giro)
