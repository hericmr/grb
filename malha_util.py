"""Malhas feitas por conta: torneados, recortes extrudados, relevos, folhagem. Usadas por lugares_lote1.py."""

from __future__ import annotations

import json
import math
import random

import numpy as np

from compilar_marcos import MARCOS_DIR


def rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) if isinstance(c, str) else np.array(c, float)


class Malha:
    def __init__(self):
        self.v, self.c, self.f = [], [], []

    def tri(self, pts, cor, luz=None):
        """Face plana com a luz do jogo: topo claro, frente (+Y) média, fundo mais escuro."""
        p = np.array(pts, float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        k = np.linalg.norm(n)
        if k < 1e-9:
            return
        n /= k
        l = .87 + .16 * n[2] + .05 * n[1] + .07 * n[0] if luz is None else luz
        i = len(self.v)
        self.v += [tuple(q) for q in p]
        cc = [rgb(x) for x in cor] if isinstance(cor, list) else [rgb(cor)] * len(p)
        self.c += [tuple(np.clip(x * l, 0, 255).astype(int)) for x in cc]
        for a in range(1, len(p) - 1):
            self.f += [i, i + a, i + a + 1]

    def quad(self, a, b, c, d, cor, luz=None):
        self.tri([a, b, c, d], cor, luz)

    def grade(self, pts, cores, fecha_u=False, ao=1.0):
        """Superfície lisa sobre uma grade [i][j] de pontos, com sombra suave por vértice."""
        p, c = np.array(pts, float), np.array(cores, float)
        nu, nv = p.shape[:2]
        if fecha_u:
            du = np.roll(p, -1, 0) - np.roll(p, 1, 0)
        else:
            du = np.gradient(p, axis=0)
        n = np.cross(du, np.gradient(p, axis=1))
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        l = .80 + .22 * n[..., 2] + .10 * n[..., 1] + .10 * n[..., 0]
        c = np.clip(c * (l * ao)[..., None], 0, 255).astype(int)
        i0 = len(self.v)
        self.v += [tuple(q) for q in p.reshape(-1, 3)]
        self.c += [tuple(q) for q in c.reshape(-1, 3)]
        for i in range(nu if fecha_u else nu - 1):
            for j in range(nv - 1):
                a, b = i0 + i * nv + j, i0 + ((i + 1) % nu) * nv + j
                self.f += [a, b, b + 1, a, b + 1, a + 1]

    def torno(self, perfil, cor, x=0, y=0, lados=16, gomos=0, fundo=0., ry=1., variar=0., semente=1):
        """Peça torneada. perfil = [(z, raio)] ou [(z, raio, cor)]. gomos abre caneluras."""
        r = random.Random(semente)
        P, C = [], []
        for i in range(lados):
            a = i * math.tau / lados
            k = 1 - fundo * (.5 + .5 * math.cos(a * gomos)) if gomos else 1
            P.append([(x + math.cos(a) * q[1] * k, y + math.sin(a) * q[1] * k * ry, q[0]) for q in perfil])
            C.append([rgb(q[2] if len(q) > 2 else cor) * (1 + r.uniform(-variar, variar)) for q in perfil])
        self.grade(P, C, True)

    def loft(self, perfil, cor, x=0, y=0, chanfro=0.):
        """Seções retangulares empilhadas: [(z, meia largura, meia profundidade[, cor])]."""
        def sec(q):
            z, a, b = q[:3]
            k = chanfro * min(a, b)
            pts = [(-a, -b), (a, -b), (a, b), (-a, b)] if not k else [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]
            return [(x + u, y + w, z) for u, w in pts]
        for q0, q1 in zip(perfil, perfil[1:]):
            s0, s1 = sec(q0), sec(q1)
            for i in range(len(s0)):
                j = (i + 1) % len(s0)
                self.quad(s0[i], s0[j], s1[j], s1[i], q1[3] if len(q1) > 3 else cor)
        self.tri(sec(perfil[-1]), perfil[-1][3] if len(perfil[-1]) > 3 else cor)

    def recorte(self, contorno, y0, y1, cor, borda=None, eixo="x", c=(0, 0)):
        """Contorno simples no plano vertical (horizontal, z), com espessura de y0 a y1."""
        q = [tuple(p) for p in contorno]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))
        if area < 0:
            q = q[::-1]
        leva = (lambda u, w, z: (c[0] + u, c[1] + w, z)) if eixo == "x" else (lambda u, w, z: (c[0] - w, c[1] + u, z)) if eixo == "y" else \
            (lambda u, w, z: (c[0] + u * math.cos(eixo) - w * math.sin(eixo), c[1] + u * math.sin(eixo) + w * math.cos(eixo), z))
        for a, b, d in orelhas(q):
            self.tri([leva(d[0], y1, d[1]), leva(b[0], y1, b[1]), leva(a[0], y1, a[1])], cor)
            self.tri([leva(a[0], y0, a[1]), leva(b[0], y0, b[1]), leva(d[0], y0, d[1])], cor)
        for a, b in zip(q, q[1:] + q[:1]):
            self.quad(leva(a[0], y0, a[1]), leva(b[0], y0, b[1]), leva(b[0], y1, b[1]), leva(a[0], y1, a[1]), borda or cor)

    def folhas(self, centro, raios, n, tam, tons, semente=1, cai=.15, casca=.55):
        """Copa de folhas soltas, mais escuras por dentro e por baixo."""
        r = random.Random(semente)
        for _ in range(n):
            t = r.uniform(0, math.tau)
            s = r.uniform(-.75, 1)
            k = r.uniform(casca, 1) ** .5
            u = np.array([math.cos(t) * math.sqrt(1 - s * s), math.sin(t) * math.sqrt(1 - s * s), s])
            p = np.array(centro) + u * np.array(raios) * k
            a = np.array([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.5, .5)])
            a /= np.linalg.norm(a)
            b = np.cross(a, u)
            b /= max(np.linalg.norm(b), 1e-6)
            h = tam * r.uniform(.7, 1.3)
            q = [p - a * h, p + b * h * .55, p + a * h - np.array([0, 0, cai * h]), p - b * h * .55]
            self.tri(q, r.choice(tons), (.62 + .30 * s) * (.55 + .45 * k) + .16 + .06 * u[1])

    def salvar(self, nome):
        """Junta vértices iguais e grava em marcos_3d/malhas/."""
        mapa, v, c, f = {}, [], [], []
        for i in self.f:
            ch = (*(round(x * 1000) for x in self.v[i]), *self.c[i])
            if ch not in mapa:
                mapa[ch] = len(mapa)
                v += ch[:3]
                c.append((int(ch[3]) << 16) | (int(ch[4]) << 8) | int(ch[5]))
            f.append(mapa[ch])
        (MARCOS_DIR / "malhas").mkdir(exist_ok=True)
        (MARCOS_DIR / "malhas" / f"{nome}.json").write_text(json.dumps({"v": v, "c": c, "f": f}, separators=(",", ":")), encoding="utf-8")
        print(" malha", nome, len(f) // 3, "triângulos")


def orelhas(q):
    """Triangulação de um polígono simples em sentido anti-horário."""
    q = [p for i, p in enumerate(q) if p != q[i - 1]]
    x = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    out = []
    while len(q) > 3:
        for i in range(len(q)):
            a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]
            if x(a, b, c) <= 1e-12:
                continue
            if any(p not in (a, b, c) and x(a, b, p) >= 0 and x(b, c, p) >= 0 and x(c, a, p) >= 0 for p in q):
                continue
            out.append((a, b, c))
            break
        else:
            i = 0
        q.pop(i)
    out.append(tuple(q))
    return out


def arco(cx, cz, rx, rz, a0, a1, n=12):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ruido2(x, y, s=0):
    """Ruído suave barato, de -1 a 1."""
    return (math.sin(x * 1.7 + s) * math.cos(y * 1.3 - s * 2) + .6 * math.sin(x * 3.9 - y * 2.7 + s * 3) + .4 * math.cos(y * 6.1 + x * 5.3 + s)) / 2
