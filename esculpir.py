"""Escultura por volumes: junta cápsulas e elipsoides com emenda macia e tira a malha. Usada por lugares_lote4.py.

Peças: osso(a, b, ra, rb, cor, k) e bola(c, raios, cor, k, giro). Medidas em metros, frente para +Y.
"""

from __future__ import annotations

import math

import numpy as np
from skimage.measure import marching_cubes

from malha_util import rgb


def osso(a, b, ra, rb, cor=None, k=.04):
    a, b = np.array(a, float), np.array(b, float); u = b - a; n = max(u @ u, 1e-9)
    def d(P):
        t = np.clip((P - a) @ u / n, 0, 1); return np.linalg.norm(P - a - t[..., None] * u, axis=-1) - (ra + (rb - ra) * t)
    return d, cor, k


def bola(c, r, cor=None, k=.04, giro=(0, 0, 0)):
    """giro em graus: em volta de X (inclina para a frente), de Y e de Z."""
    c, r = np.array(c, float), np.array(r, float); x, y, z = (math.radians(q) for q in giro)
    X = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]); Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]); Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]); M = Z @ Y @ X
    def d(P):
        q = (P - c) @ M; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    return d, cor, k


def caixa(c, meia, r=.05, cor=None, k=.04):
    """Bloco de cantos arredondados."""
    c, h = np.array(c, float), np.array(meia, float) - r
    def d(P):
        q = np.abs(P - c) - h; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return d, cor, k


def corrente(pts, cor=None, k=.04):
    """Vários ossos seguidos: [(x, y, z, raio), ...]."""
    return [osso(a[:3], b[:3], a[3], b[3], cor, k) for a, b in zip(pts, pts[1:])]


def espelha(pecas):
    return [((lambda P, f=f: f(P * np.array([-1, 1, 1]))), c, k) for f, c, k in pecas]


def esculpir(m, pecas, passo, cor, corta=(), relevo=None, chao=None, onde=(0, 0, 0, 0), esc=1., oclusao=.5, tinge=None, brilho=0.):
    """Soma as peças, tira as de `corta`, aplica relevo(P) em metros e põe a malha em m. onde = x, y, z, giro."""
    def campo(P, quem=False):
        d, dono, melhor = None, np.zeros(P.shape[:-1], int), np.full(P.shape[:-1], 1e9)
        for i, (f, _, k) in enumerate(pecas):
            e = f(P); dono = np.where(e < melhor, i, dono); melhor = np.minimum(melhor, e)
            if d is None:
                d = e; continue
            h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d + (e - d) * h - k * h * (1 - h)
        if relevo is not None:
            d = d - relevo(P)
        for f, _, k in corta:
            d = np.maximum(d, -f(P))
        if chao is not None:
            d = np.maximum(d, chao - P[..., 2])
        return (d, dono) if quem else d
    # Caixa achada numa grade grossa.
    L = 3.2; g = np.arange(-L, L + .01, .12); G = np.stack(np.meshgrid(g, g, np.arange(-.6, 5.2, .12), indexing="ij"), -1); D = campo(G); p = G[D < .12]; a, b = p.min(0) - .10, p.max(0) + .10
    ej = [np.arange(a[i], b[i] + passo, passo) for i in range(3)]; G = np.stack(np.meshgrid(*ej, indexing="ij"), -1); D = campo(G)
    v, f, _, _ = marching_cubes(D, 0, spacing=(passo,) * 3); v = v + a
    e = passo * .5; n = np.stack([campo(v + np.eye(3)[i] * e) - campo(v - np.eye(3)[i] * e) for i in range(3)], -1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    h = passo * 3.2; ao = np.clip(campo(v + n * h) / h, 0, 1); _, dono = campo(v, True)
    base = np.array([rgb(q[1] or cor) for q in pecas])[dono]
    if tinge is not None:
        base = tinge(v, n, base)
    x, y, z, gi = onde; t = math.radians(gi); R = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]); w = v * esc @ R.T + (x, y, z); nn = n @ R.T
    luz = (.76 + .24 * nn[:, 2] + .10 * nn[:, 1] + .08 * nn[:, 0]) * (1 - oclusao + oclusao * ao); c = np.clip(base * luz[:, None], 0, 255).astype(int)
    if brilho:  # reflexo do céu no bronze
        c = np.clip(c + (255 * brilho * np.maximum(nn @ np.array((.30, .52, .80)), 0) ** 7 * ao)[:, None], 0, 255).astype(int)
    q = w[f]; fora = np.einsum("ij,ij->i", np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), nn[f[:, 0]]).sum() > 0; f = f if fora else f[:, ::-1]
    i0 = len(m.v); m.v += [tuple(q) for q in w]; m.c += [tuple(q) for q in c]; m.f += [int(q) + i0 for q in f.reshape(-1)]
    return len(f)
