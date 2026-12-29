"""Eixo suavizado da orla: s corre de José Menino à Ponta da Praia e v aponta para o mar, em metros."""
import re
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

RAIZ = Path(__file__).resolve().parent
LON, LAT, EX, EY = -46.340332, -23.931034, 8960*.545/.048065, 11520*.545/.056473
_t = (RAIZ/"calcada_orla.h").read_text(encoding="utf-8").split("eixo={")[1].split("};")[0]
_e = np.array([[float(a), float(b)] for a, b in re.findall(r"\{(-?[\d.]+),(-?[\d.]+)\}", _t)])
_l = np.r_[0, np.cumsum(np.hypot(*np.diff(_e, axis=0).T))]
_s = np.arange(0, _l[-1], 2.)
_p = gaussian_filter1d(np.c_[np.interp(_s, _l, _e[:, 0]), np.interp(_s, _l, _e[:, 1])], 15, axis=0, mode="nearest")
_d = np.gradient(_p, axis=0)
_d /= np.hypot(*_d.T)[:, None]
_arvore = cKDTree(_p)


def mundo(s, v):
    s, v = np.asarray(s, float), np.asarray(v, float)
    x, y, a, b = (np.interp(s, _s, c) for c in (_p[:, 0], _p[:, 1], _d[:, 0], _d[:, 1]))
    n = np.hypot(a, b)
    return x-b/n*v, y+a/n*v


def faixa(p):
    p = np.atleast_2d(p)
    _, i = _arvore.query(p)
    q = p-_p[i]
    return np.c_[_s[i]+(q*_d[i]).sum(1), -q[:, 0]*_d[i][:, 1]+q[:, 1]*_d[i][:, 0]]
