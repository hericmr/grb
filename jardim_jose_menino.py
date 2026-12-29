#!/usr/bin/env python3
"""Completa o gramado da orla do José Menino, que faltava em dados/grama.bin.

Usa o chão sem uso de dados/terreno.bin entre a ciclovia e a areia e desconta ruas, passeios e ciclovia.
A extensão foi conferida em imagem CBERS-4A/WPM (INPE, CC BY 4.0). Rodar de novo dá o mesmo resultado.
"""

from __future__ import annotations

import collections
import struct
from pathlib import Path

import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

DADOS = Path(__file__).resolve().parent / "dados"
AREA = box(-962, 4060, -622, 4215)
CHAO, PRACA = 0xcdbda7, 0x85984e


def setores(arq, cab, com_cor):
    b = arq.read_bytes(); o = 4; t = struct.calcsize(cab)
    while o < len(b):
        q = struct.unpack_from(cab, b, o); o += t; n = q[-1]
        yield q[0], q[1], (q[2] if com_cor else None), np.frombuffer(b, "<u2", n * 6, o).reshape(-1, 3, 2) / 128.0
        o += n * 12


def main():
    solo, resto = [], []
    for i, j, cor, tri in setores(DADOS / "terreno.bin", "<hhII", True):
        if i * 256 > AREA.bounds[2] or i * 256 + 256 < AREA.bounds[0] or j * 256 > AREA.bounds[3] or j * 256 + 256 < AREA.bounds[1]:
            continue
        for t in tri + (i * 256, j * 256):
            p = Polygon(t)
            if p.area > 1e-4 and p.intersects(AREA):
                (solo if cor == CHAO else resto).append(p)
    livre = unary_union(solo).intersection(AREA).difference(unary_union(resto).buffer(.03)).buffer(-.25).buffer(.25)
    partes = [p for p in getattr(livre, "geoms", [livre]) if p.area > 6 and p.centroid.y > linha(p.centroid.x)]
    alvo = unary_union(partes)
    guarda = collections.OrderedDict()
    for i, j, _, tri in setores(DADOS / "grama.bin", "<hhI", False):
        g = tri + (i * 256, j * 256); c = g.mean(1)
        fica = [k for k in range(len(g)) if not (AREA.contains(Point(c[k])) and c[k][1] > linha(c[k][0]))]
        guarda.setdefault((i, j), []).extend(tri[k] for k in fica)
    for i in range(int(AREA.bounds[0] // 256), int(AREA.bounds[2] // 256) + 1):
        for j in range(int(AREA.bounds[1] // 256), int(AREA.bounds[3] // 256) + 1):
            q = alvo.intersection(box(i * 256, j * 256, i * 256 + 256, j * 256 + 256))
            for p in getattr(q, "geoms", [q]):
                if p.geom_type != "Polygon" or p.area < .5:
                    continue
                for t in constrained_delaunay_triangles(p.simplify(.05)).geoms:
                    guarda.setdefault((i, j), []).append(np.array(t.exterior.coords[:3]) - (i * 256, j * 256))
    s = b"GRA1"
    for (i, j), tri in guarda.items():
        if tri:
            s += struct.pack("<hhI", i, j, len(tri)) + np.clip(np.round(np.array(tri) * 128), 0, 65535).astype("<u2").tobytes()
    (DADOS / "grama.bin").write_bytes(s); print(f"{alvo.area:.0f} m2 de gramado, {sum(map(len, guarda.values()))} triângulos no total")


def linha(x):
    """Lado da praia da avenida Presidente Wilson: y mínimo do jardim em cada x."""
    return float(np.interp(x, (-962, -900, -860, -780, -720, -622), (4150, 4132, 4116, 4101, 4100, 4106)))


if __name__ == "__main__":
    main()
