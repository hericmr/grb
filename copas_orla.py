#!/usr/bin/env python3
"""Acha as copas do jardim e os coqueiros da areia no satélite e grava referencias/orla/copas.json.

CBERS-4A/WPM de 2026-01-08 (INPE, CC BY 4.0), banda pancromática de 2 m. Cada copa é uma mancha escura;
o tamanho da mancha dá o raio. Abaixo de uns 3 m de diâmetro a copa não aparece. A espécie não sai da imagem.
"""
import json
import os

import numpy as np
import rasterio
from rasterio.warp import transform
from rasterio.windows import Window
from scipy import ndimage as nd

from eixo_orla import EX, EY, LAT, LON, RAIZ, faixa, mundo

CENA = "20260108"
BASE = ("/vsicurl/https://brazil-eosats.s3.amazonaws.com/CBERS4A/WPM/202/143/"
        f"CBERS_4A_WPM_{CENA}_202_143_L4/CBERS_4A_WPM_{CENA}_202_143_L4_BAND")
S0, S1, V0, V1, K = 520, 5480, -14, 104, 2


def banda(k, x, y, cena=CENA):
    with rasterio.open(f"{BASE}{k}.tif".replace(CENA, cena)) as f:
        a, b = transform("EPSG:4326", f.crs, (LON+x/EX).ravel(), (LAT-y/EY).ravel())
        c, l = ~f.transform*(np.array(a), np.array(b))
        c0, l0 = int(c.min())-4, int(l.min())-4
        d = f.read(1, window=Window(c0, l0, int(c.max())-c0+5, int(l.max())-l0+5)).astype(float)
        return nd.map_coordinates(d, [l-l0-.5, c-c0-.5], order=3 if k == 0 else 1).reshape(x.shape)


def manchas(lum, pan, ndvi, s, v):
    """Mancha escura em várias escalas; a resposta normalizada escolhe o raio."""
    raios = np.array([1.5, 2, 2.6, 3.3, 4.2, 5.2])
    pilha = np.stack([(r/1.414*K)**2*nd.gaussian_laplace(lum, r/1.414*K) for r in raios])
    alto = pilha.max(0)
    pico = (alto == nd.maximum_filter(alto, size=2*K+1)) & (alto > .055)
    achadas = [(alto[l, c], raios[pilha[:, l, c].argmax()], s[l, c], v[l, c], ndvi[l, c], pan[l, c]) for l, c in zip(*np.nonzero(pico))]
    achadas.sort(reverse=True)
    fica = []
    for a in achadas:
        if all((a[2]-b[2])**2+(a[3]-b[3])**2 > (.62*(a[1]+b[1]))**2 for b in fica[-4000:]):
            fica.append(a)
    return fica, pilha


def ponta():
    """Copas do canal 6 até a balsa: jardim do Aquário, do lado da cidade, e calçadão da Ponta da Praia."""
    s, v = np.meshgrid(5400+(np.arange(2130*K)+.5)/K, -80+(np.arange(110*K)+.5)/K)
    x, y = mundo(s, v)
    pan, vermelho, infra = (banda(k, x, y) for k in (0, 3, 4))
    fica, _ = manchas(np.log(np.maximum(pan, 1)), pan, (infra-vermelho)/(infra+vermelho+1), s, v)
    copas = [[round(float(q), 2) for q in (*mundo(a[2], a[3]-.8), a[1], a[0], a[4])] for a in fica]
    (RAIZ/"referencias/orla/copas-ponta.json").write_text(json.dumps(
        {"fonte": f"CBERS-4A/WPM {CENA}, INPE, CC BY 4.0", "campos": ["x", "y", "raio", "contraste", "ndvi"], "copas": copas}, separators=(",", ":")))
    print(len(copas), "copas na Ponta da Praia")


def main():
    os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR")
    s, v = np.meshgrid(S0+(np.arange((S1-S0)*K)+.5)/K, V0+(np.arange((V1-V0)*K)+.5)/K)
    x, y = mundo(s, v)
    pan, azul, verde, vermelho, infra = (banda(k, x, y) for k in range(5))
    ndvi = (infra-vermelho)/(infra+vermelho+1)
    lum = np.log(np.maximum(pan, 1))
    fica, pilha = manchas(lum, pan, ndvi, s, v)
    # Na areia, guarda-sóis também são manchas. Os coqueiros se repetem na cena de 2024, com a sombra ao sul.
    outra = np.log(np.maximum(banda(0, x, y, "20240529"), 1))
    escuro = nd.maximum_filter((1.5/1.414*K)**2*nd.gaussian_laplace(outra, 2/1.414*K), size=(9*K, 6*K), origin=(-4*K, 0))
    sombra = nd.gaussian_filter(outra, 5*K) < np.median(outra)-.45
    repete = np.where(sombra, 1, escuro)
    # Coqueiros pequenos e juntos: só as escalas finas, com vizinhos a partir de 2,6 m.
    fino = pilha[:3].max(0)
    pico = (fino == nd.maximum_filter(fino, size=2*K+1)) & (fino > .055) & (repete > .055) & (v > 25)
    juntos = []
    for l, c in sorted(zip(*np.nonzero(pico)), key=lambda q: -fino[q]):
        if all((s[l, c]-a[0])**2+(v[l, c]-a[1])**2 > 2.6**2 for a in juntos):
            juntos.append((s[l, c], v[l, c], fino[l, c], repete[l, c]))
    coqueiros = [[round(float(q), 2) for q in (*mundo(a[0], a[1]-.8), a[2], a[3])] for a in juntos]
    # A luz do satélite faz a sombra puxar a mancha cerca de 1 m para o sul (o mar).
    saida = [[round(float(q), 2) for q in (*mundo(a[2], a[3]-.8), a[1], a[0], a[4], repete[int((a[3]-V0)*K), int((a[2]-S0)*K)])] for a in fica]
    (RAIZ/"referencias/orla/copas.json").write_text(json.dumps(
        {"fonte": f"CBERS-4A/WPM {CENA}, INPE, CC BY 4.0", "campos": ["x", "y", "raio", "contraste", "ndvi", "repete"], "copas": saida, "coqueiros": coqueiros}, separators=(",", ":")))
    # Manchas avermelhadas no gramado: palpite de onde há folhagem colorida.
    rosa = vermelho/np.maximum(verde, 1)
    rosa = nd.gaussian_filter(rosa, K)-nd.gaussian_filter(rosa, 9*K)
    np.save(RAIZ/"referencias/orla/rubor.npy", np.round(rosa[::4, ::4]*1000).astype("i2"))
    # Piso: claro e sem verde. As bandas de cor têm 8 m, então só valem áreas grandes.
    claro = nd.gaussian_filter(lum, K)-np.median(lum[(v > 15) & (v < 35) & (ndvi > .3)])
    piso = nd.binary_opening((ndvi < .3) & (claro > .16), np.ones((3*K, 3*K)))
    np.save(RAIZ/"referencias/orla/piso.npy", np.packbits(piso[::2, ::2], axis=1))
    np.save(RAIZ/"referencias/orla/verde.npy", np.round(nd.gaussian_filter(ndvi, K)[::4, ::4]*100).astype("i1"))
    print(len(coqueiros), "coqueiros possíveis;", len(saida), "copas")


if __name__ == "__main__":
    main()
    ponta()
