"""Corpos, bustos e pedestais que os monumentos têm em comum. Frente para +Y, medidas em metros."""
from __future__ import annotations

import math

import numpy as np

from esculpir import bola, caixa, corrente, espelha, esculpir, osso
from lugares_lote4 import cabeca, dedos, gira, move
from lugares_lote5 import pousa, rosto
from malha_util import Malha

BRONZE, ESCURO, MARMORE = "#5a5a4c", "#403f37", "#d6d0c3"


def braco(ombro, cotovelo, mao, f=1., cor=None, manga=None, punho=.6):
    """Braço de pessoa com 1,8 m; `manga` cobre até `punho` do antebraço."""
    o, c, m = (np.array(q, float) for q in (ombro, cotovelo, mao)); u = (m - c) / max(np.linalg.norm(m - c), 1e-6)
    p = [osso(o, c, .056 * f, .045 * f, cor, k=.03), osso(c, m, .044 * f, .031 * f, cor, k=.02), bola(m + u * .045, (.040 * f, .030 * f, .040 * f), cor, k=.02), osso(m + u * .03, m + u * .115, .026 * f, .016 * f, cor, k=.02)]
    return p + ([osso(o, c, .070 * f, .062 * f, manga, k=.03), osso(c, c + (m - c) * punho, .062 * f, .054 * f, manga, k=.02)] if manga else [])


def perna(quadril, joelho, tornozelo, giro=0, f=1., cor=None, calca=None, sapato=None):
    q, j, t = (np.array(v, float) for v in (quadril, joelho, tornozelo)); a = math.radians(giro); d = np.array((-math.sin(a), math.cos(a), 0))
    p = [osso(q, j, .088 * f, .060 * f, cor, k=.05), osso(j, j + (t - j) * .35, .058 * f, .060 * f, cor, k=.03), osso(j + (t - j) * .35, t, .060 * f, .036 * f, cor, k=.03), osso(t + (0, 0, -.03), t + d * .15 + (0, 0, -.055), .042, .030, sapato or cor, k=.02), bola(t - d * .03 + (0, 0, -.045), (.036, .042, .035), sapato or cor, k=.02)]
    return p + ([osso(q, j, .100 * f, .080 * f, calca, k=.05), osso(j, t + (0, 0, .02), .080 * f, .072 * f, calca, k=.03)] if calca else [])


def tronco_corpo(f=1., cor=None, mulher=False, cintura=0., z=0.):
    p = [bola((0, -.005, 1.30 + z), (.172 * f, .112 * f, .185), cor, k=.05), osso((-.155 * f, -.01, 1.435 + z), (.155 * f, -.01, 1.435 + z), .058, .058, cor, k=.06), osso((0, 0, 1.22 + z), (0, 0, 1.02 + z), (.128 + cintura) * f, (.122 + cintura) * f, cor, k=.06), bola((0, -.01, .97 + z), (.160 * f, .118 * f, .125), cor, k=.06)]
    return p + ([bola((s * .075, .085, 1.31 + z), (.062, .058, .060), cor, k=.03) for s in (-1, 1)] if mulher else [])


def pregas(n=16, prof=.012, z0=.0, z1=1.2):
    """Dobras verticais de tecido em volta do corpo, entre duas alturas."""
    def r(P):
        a = np.arctan2(P[..., 1], P[..., 0]); z = P[..., 2]; w = 1 / (1 + np.exp(-(z - z0) * 25)) / (1 + np.exp((z - z1) * 14))
        return prof * w * (np.sin(n * a + 1.7 * np.sin(z * 3.1)) + .4 * np.sin(2.3 * n * a + z * 5))
    return r


def busto(m, x, y, z, giro=0, esc=1., cor=BRONZE, cabelo=None, barba=False, bigode=False, oculos=False, traje="terno", calvo=False, brilho=.22, passo=.021, corte=0., mulher=False, chapeu=None, extra=()):
    """Busto heroico de 1 m com base em z. traje: terno, batina, toga, farda ou nu."""
    C2 = cabelo or ESCURO; C1 = cor; Z = .765
    corpo = [osso((-.30, -.03, .36), (.30, -.03, .36), .112, .112, k=.12), bola((0, -.01, .26), (.29, .180, .25), k=.1), osso((0, -.01, .02), (0, -.01, .26), .17, .24, k=.12), osso((0, -.03, .44), (0, .0, .60), .105 if traje == "nu" else .118, .100 if mulher else .108, k=.06)]
    f = lambda a, b, e=.0: (a, pousa(corpo, a, b, e), b); d = []
    if traje == "terno":
        d = [osso(f(0, .47, .004), f(0, .20, .004), .030, .040, C2, k=.004), bola(f(0, .485, .010), (.036, .022, .026), C2, k=.004)]
        d += sum([[osso(f(s * .055, .545, .008), f(s * .025, .47, .008), .026, .018, C1, k=.004), osso(f(s * .13, .50, .006), f(s * .125, .33, .008), .044, .040, C1, k=.006), osso(f(s * .125, .33, .008), f(s * .03, .12, .006), .036, .018, C1, k=.006)] for s in (-1, 1)], [])
    elif traje in ("batina", "farda"):
        d = [osso(f(-.09, .55, .008), f(.09, .55, .008), .030, .030, C1, k=.006)] + [bola(f(0, .48 - i * .065, .006), (.013, .012, .013), C1, k=.003) for i in range(7)]
        if traje == "farda":  # gola alta, dragonas, bordado do peito, faixa e medalhas
            d = d[1:] + [osso((0, -.03, .52), (0, -.01, .60), .128, .122, C1, k=.008), osso((0, -.01, .60), (0, -.01, .605), .130, .124, C2, k=.004)]
            for q in (-1, 1):
                d += [bola((q * .33, -.03, .445), (.115, .105, .035), C2, k=.012)] + [osso((q * (.35 + .085 * math.cos(a)), -.03 + .10 * math.sin(a), .43), (q * (.36 + .095 * math.cos(a)), -.03 + .108 * math.sin(a), .345), .020, .017, C1, k=.012) for a in (i * math.pi / 9 - math.pi / 2 for i in range(10))]
                d += [osso(f(q * .03, .47 - i * .055, .002), f(q * (.17 - i * .008), .455 - i * .052, .002), .012, .010, C2, k=.006) for i in range(6)]
            d += [osso(f(-.25, .40, .002), f(.10, .10, .002), .034, .034, C1, k=.008)] + [bola(f(.13 + .055 * i, .30 - .03 * (i % 2), .008), (.026, .014, .026), C2, k=.004) for i in range(3)]
    elif traje == "toga":
        d = [osso(f(-.24 + i * .05, .42 - i * .012, .004), f(.10 + i * .035, .06 + i * .045, .004), .022, .026, C1, k=.02) for i in range(5)]
    c = rosto(Z, C2, not calvo)
    if mulher: c += [bola((0, -.06, Z + .05), (.185, .185, .180), C2, k=.02)] + [bola((s * .145, -.02, Z - .02), (.055, .10, .12), C2, k=.03) for s in (-1, 1)]
    if calvo: c += [bola((s * .135, -.04, Z + .03), (.030, .11, .07), C2, k=.02) for s in (-1, 1)] + [bola((0, -.15, Z), (.11, .04, .08), C2, k=.02)]
    if barba: c += [bola((0, .110, Z - .145), (.128, .105, .105), C2, k=.02), bola((0, .120, Z - .21), (.09, .07, .055), C2, k=.03)] + [bola((s * .128, .03, Z - .08), (.032, .06, .085), C2, k=.02) for s in (-1, 1)]
    if bigode or barba: c += [osso((s * .010, .180, Z - .070), (s * .075, .142, Z - .095), .022, .016, C2, k=.010) for s in (-1, 1)]
    if chapeu: c += [bola((0, -.01, Z + .13), (.30, .31, .022), C1, k=.01), bola((0, -.01, Z + .21), (.165, .19, .11), C1, k=.012)]
    n = esculpir(m, corpo + c + list(extra), passo, cor, chao=corte, onde=(x, y, z, giro), esc=esc, oclusao=.6, brilho=brilho)
    fino = list(d)
    if oculos:
        for s in (-1, 1):
            q = [(s * .058 + .044 * math.cos(a), .172 - abs(math.cos(a)) * .008, Z + .022 + .036 * math.sin(a)) for a in (i * math.tau / 12 for i in range(13))]; fino += [osso(a, b, .0065, .0065, C2, k=.002) for a, b in zip(q, q[1:])] + [osso((s * .10, .162, Z + .03), (s * .165, .0, Z + .02), .006, .006, C2, k=.002)]
        fino += [osso((-.016, .178, Z + .028), (.016, .178, Z + .028), .006, .006, C2, k=.002)]
    if fino: n += esculpir(m, fino, .0125, cor, chao=corte, onde=(x, y, z, giro), esc=esc, oclusao=0., brilho=brilho)
    return n
