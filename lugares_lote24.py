"""Lote 24: entrada da cidade, Zona Noroeste, porto e o resto do índice do Novo Milênio.

Uso: python3 lugares_lote24.py [slug ...]; depois python3 compilar_marcos.py.
"""
from __future__ import annotations

import json
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import lugares_lote1

from compilar_marcos import _fonte
from esculpir import bola, osso
from estatuas import braco, busto, pregas, tronco_corpo
from lugares_lote1 import circ, malha, painel, ret, tronco
from lugares_lote2 import cubo, folhagem_baixa, junta, plantar, prisma_poli
from lugares_lote3 import grava
from lugares_lote4 import cabeca
from lugares_lote10 import face
from lugares_lote19 import banco_praca, faixa, frusto, tex_pedra, tex_placa
from lugares_lote20 import extrude_x, figura, pedra_bruta, roda
from lugares_lote21 import RELVA, capim, entrega
from lugares_lote22 import chapa, cica, curva, engrenagem, fita
from lugares_lote23 import GRAMA, GRAMA2, VERMELHAS, arco_c, esfera, gramado, herma, placa
from malha_util import Malha

CONC, CONC2 = "#a9a69b", "#bcb9ae"


def pedrao(m, x, y, z, h, l, w, cor, sem, k=3., passo=.09):
    """Matacão grande: esculpe em escala reduzida e amplia."""
    o = Malha(); pedra_bruta(o, 0, 0, h / k, l / k, w / k, cor, sem, passo); o.v = [(a * k, b * k, c * k) for a, b, c in o.v]; junta(m, o, x, y, z, 0)


class Ladeira:
    """Chão do jogo em volta de um lugar inclinado, em malha de 1 m no eixo local e com zero no centro.

    As cotas vêm de `./santos --cotas` e ficam em marcos_3d/cotas/<nome>.json; apague o arquivo se o relevo ou o centro mudar.
    """

    def __init__(self, nome, centro, giro, x0, x1, y0, y1):
        arq = Path(__file__).parent / "marcos_3d" / "cotas" / f"{nome}.json"; chave = [centro, giro, x0, x1, y0, y1]; self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        if not arq.exists() or json.loads(arq.read_text())["chave"] != chave:
            a = math.radians(giro); c, s = math.cos(a), math.sin(a); P = [(0, 0)] + [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
            e = "\n".join(f"{centro[0] + c * x - s * y} {centro[1] + s * x + c * y}" for x, y in P); v = [float(q) for q in subprocess.run(["./santos", "--cotas"], input=e, capture_output=True, text=True, check=True, cwd=Path(__file__).parent).stdout.split()[-len(P):]]
            arq.parent.mkdir(exist_ok=True); arq.write_text(json.dumps({"chave": chave, "cotas": [round(q - v[0], 3) for q in v[1:]]}))
        self.q = json.loads(arq.read_text())["cotas"]

    def z(self, x, y):
        x, y = min(max(x, self.x0), self.x1 - 1e-6) - self.x0, min(max(y, self.y0), self.y1 - 1e-6) - self.y0; i, j = int(x), int(y); u, w = x - i, y - j; n = self.x1 - self.x0 + 1; q = lambda a, b: self.q[b * n + a]
        return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - w) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * w

    def deita(self, m):
        """Leva cada ponto da malha à altura do chão logo abaixo dele."""
        m.v = [(x, y, h + self.z(x, y)) for x, y, h in m.v]

    def piso(self, m, x0, x1, y0, y1, h, cor, lado, passo=1., larg=lambda y: 1.):
        """Piso que acompanha o terreno, com saia para baixo. `larg` estreita o piso ao longo de y."""
        nx, ny = max(1, round((x1 - x0) / passo)), max(1, round((y1 - y0) / passo)); P = lambda i, j: (lambda y: (lambda x: (x, y, self.z(x, y) + h))((x0 + (x1 - x0) * i / nx) * larg(y)))(y0 + (y1 - y0) * j / ny); B = lambda q: (q[0], q[1], q[2] - h - .35)
        for i in range(nx):
            for j in range(ny): face(m, [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], cor, (0, 0, 1))
        for i in range(nx): [face(m, [P(i, j), P(i + 1, j), B(P(i + 1, j)), B(P(i, j))], lado, (0, d, 0)) for j, d in ((0, -1), (ny, 1))]
        for j in range(ny): [face(m, [P(i, j), P(i, j + 1), B(P(i, j + 1)), B(P(i, j))], lado, (d, 0, 0)) for i, d in ((0, -1), (nx, 1))]


# ------------------------------------------------------------------ entrada da cidade
def o_peixe():
    """O Peixe, de Ricardo Campos Mota: duas hastes de aço de 25 m que se cruzam no pé e se dobram no alto."""
    g = random.Random(17); p, v = Malha(), Malha(); C, D = "#cfccc0", "#b2afa4"; prisma_poli(p, [(9.5 * math.cos(i * math.tau / 40), 23 * math.sin(i * math.tau / 40)) for i in range(40)], -1., .05, GRAMA, GRAMA2); prisma_poli(p, roda(8.2, 48), -1., .10, "#8c8a84", "#a3a099"); prisma_poli(p, roda(6.6, 48), .10, .16, "#5e4a38", "#6b5541")
    A = curva((3.3, .0), (1.7, 1.9), (-.2, 4.3), (-2.2, 7.6), (-3.7, 12.0), (-3.6, 16.2), (-2.3, 20.4), (-.75, 23.9), n=9)
    for s in (1, -1): fita(p, [(s * x, z) for x, z in A], 1.05, .85, C, 0, s * .56, 0, 0, borda=D)
    # As pontas: a haste esquerda dobra para baixo e volta a subir até encostar na direita.
    fita(p, [(-.75, 23.9), (-.62, 24.5), (.10, 22.3), (.72, 24.9), (.75, 23.9)], 1.05, .42, C, borda=D)
    for i in range(9):
        a = i * math.tau / 9; x, y = 5.9 * math.cos(a), 5.9 * math.sin(a); cubo(p, x - .22, x + .22, y - .16, y + .16, .16, .50, "#2f3133"); circ(x, y, .25)
    for _ in range(90): a, r = g.uniform(0, math.tau), g.uniform(2.4, 5.4); folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.5, .9), 11, RELVA if g.random() < .6 else VERMELHAS)
    for s in (-1, 1): ret(s * 3.0 - .9, s * 3.0 + .9, -1.1, 1.1); ret(s * 1.3 - .9, s * 1.3 + .9, -1.1, 1.1)
    circ(0, 0, 1.); entrega("peixe", {"aco": p, "plantas": v}, "O Peixe (Via Anchieta, km 64)", [-2698., -283.], 80., 900, 9, slug="o-peixe", spawn={"pos_local": [2, 10.5], "foto_frente_local": [-6, 30], "foto_frente_altura": 3, "foto_iso_local": [18, 26], "foto_iso_altura": 12})


def rotary_santos():
    """Marco do Rotary Club de Santos: lâminas de concreto dobradas em leque, com a roda dentada escura."""
    p = Malha(); gramado(p, 1.95); frusto(p, (1.75, 1.05, 0), (1.25, .55, .42), "#8f8c81", tampa="#9b988d"); S, D = "#a39f90", "#6f6c61"
    for s in (1, -1):
        o = Malha(); chapa(o, [(-.95, .42), (-.35, .42), (.12, 1.35), (.55, .42), (.95, .42), (.95, 4.55), (.05, 3.35), (-.95, 4.35)], 0, .16, S, D); chapa(o, [(-.95, 2.35), (.95, .55), (.95, 4.55)], .16, .30, "#b0ac9d", D)
        for t in (.12, .24, .36, .64, .76, .88):
            z = .55 + 4.0 * t; a, b = (-.70, 2.35 + (z - 2.35) * .13), (.95, z); d = math.dist(a, b); n = (-(b[1] - a[1]) / d * .014, (b[0] - a[0]) / d * .014); chapa(o, [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], .30, .306, D)
        engrenagem(o, .12, .31, 2.38, .52, "#2d2e30", "#46474a", .07); junta(p, o, 0, 0, 0, 0 if s > 0 else 180)
    tex_placa("nm-rsantos-nome", ["ROTARY", "CLUB DE", "SANTOS"], 160, 128, fundo=(176, 172, 157), cor=(38, 38, 40), tam=34, borda=(176, 172, 157)); painel((.28, .30), (.92, .30), 3.10, 3.62, "nm_rsantos_nome", off=.012); painel((-.28, -.30), (-.92, -.30), 3.10, 3.62, "nm_rsantos_nome", off=.012)
    for x in (-.75, 0, .75): face(p, [(x - .30, .98, .075), (x + .30, .98, .075), (x + .30, .64, .355), (x - .30, .64, .355)], "#54564f", (0, .6, .8))
    ret(-1.7, 1.7, -1.0, 1.0); entrega("rsantos", {"pedra": p}, "Marco do Rotary Club de Santos (Avenida Martins Fontes)", [-741.2, -25.7], 75., slug="rotary-club-de-santos", spawn={"pos_local": [2.2, 3.2], "foto_frente_local": [-1.5, 6.5]})


# ------------------------------------------------------------------ Zona Noroeste
def tambores():
    """Marco Santos-São Vicente: coluna de 8 m com 22 tambores abertos voltados para os quatro pontos cardeais."""
    p = Malha(); C, D, L = "#c9c6b6", "#a9a698", "#dedbcc"; T = [(-2.9, -.60), (2.9, -.60), (3.3, 0), (2.9, .60), (-2.9, .60), (-3.3, 0)]; prisma_poli(p, T, -.1, .17, "#e8e6df", "#bdb8aa"); cubo(p, -.48, .48, -.48, .48, .1, 2.35, "#b9b5a4", C); cubo(p, -.30, .30, -.30, .30, 2.35, 7.7, D, C)
    def tambor(a, lado, z, d=0.):
        o = Malha(); R, H = .275, .58; y = lado; tronco(o, (-H, y, 0), (H, y, 0), R, R, L, 18)
        for x in (-.2, .2): tronco(o, (x - .015, y, 0), (x + .015, y, 0), R + .014, R + .014, C, 18)
        for s in (-1, 1):
            q = lambda r, x: [(x, y + r * math.cos(i * math.tau / 18), r * math.sin(i * math.tau / 18)) for i in range(18)]; E, I = q(R, s * H), q(R * .90, s * H)
            for i in range(18): j = (i + 1) % 18; face(o, [E[i], E[j], I[j], I[i]], L, (s, 0, 0))
            face(o, q(R * .90, s * (H - .001)), "#3a3a37", (s, 0, 0))
        t = math.radians(a); junta(p, o, d * math.cos(t), d * math.sin(t), z, a)
    for i, a in enumerate((0, 90, 0, 0, 90, 90, 0, 90, 90, 0, 90)):
        z = 2.62 + i * .49; cubo(p, -.42, .42, -.42, .42, z - .06, z + .06, C) if i % 2 else None; [tambor(a, s * (.30 + (.0, .16, .06, .20)[i % 4]), z, ((.22, -.18), (-.1, .24), (.0, .2), (-.24, -.02))[i % 4][s > 0]) for s in (-1, 1)]
    cubo(p, -.34, .34, -.34, .34, 7.7, 7.86, C, L); placa(p, "tambores", ["MARCO RODOVIÁRIO", "SANTOS - SÃO VICENTE", "1967"], -.34, .34, .485, 1.35, 1.75, (120, 122, 118), (236, 234, 226), 20)
    for s in (-1, 1): cubo(p, s * 2.7 - .10, s * 2.7 + .10, -.45, .45, .17, .42, "#f0eee8")
    ret(-.5, .5, -.5, .5); entrega("tambores", {"pedra": p}, "Monumento dos Tambores (divisa com São Vicente)", [-3356., 2245.], 307., 420, 6, slug="monumento-dos-tambores", spawn={"pos_local": [1.6, 1.5], "foto_frente_local": [-3, 12], "foto_iso_local": [8, 13], "foto_iso_altura": 6})


def tex_migrante():
    """Painéis de bronze do migrante, em desenho próprio: jangada, rendeira e o padre de batina com o mandacaru."""
    B, L = (62, 58, 48), (134, 124, 98)
    for k in range(3):
        im = Image.new("RGB", (192, 192), B); d = ImageDraw.Draw(im); g = random.Random(k); [d.point((g.randrange(192), g.randrange(192)), (76, 70, 58)) for _ in range(2500)]; d.rectangle((4, 4, 187, 187), outline=L, width=4)
        if k == 0:
            d.polygon([(98, 26), (98, 128), (40, 122)], fill=L); d.polygon([(104, 40), (104, 128), (150, 126)], fill=(112, 104, 82)); d.polygon([(30, 138), (164, 138), (150, 152), (44, 152)], fill=L); [d.arc((12 + i * 44, 152, 60 + i * 44, 180), 200, 340, fill=L, width=4) for i in range(4)]
        elif k == 1:
            d.ellipse((72, 30, 108, 68), fill=L); d.polygon([(62, 74), (118, 74), (140, 164), (44, 164)], fill=L); d.ellipse((104, 104, 164, 150), fill=(112, 104, 82), outline=L, width=3); [d.line((112 + i * 9, 108, 122 + i * 7, 146), fill=B, width=2) for i in range(5)]
        else:
            d.ellipse((58, 28, 92, 62), fill=L); d.rectangle((48, 24, 102, 32), fill=L); d.polygon([(54, 66), (96, 66), (112, 172), (38, 172)], fill=L); d.line((75, 70, 75, 168), fill=B, width=3); [d.line(q, fill=L, width=11) for q in ((146, 172, 146, 66), (124, 112, 146, 124), (124, 84, 124, 112), (166, 98, 146, 112), (166, 72, 166, 98))]
        grava(im, f"nm-migrante-{k}")


def migrante():
    """Monumento ao Migrante do Norte e Nordeste: obelisco escalonado com painéis, na praça redonda do Rádio Clube."""
    g = random.Random(117); tex_migrante(); p, q, v = Malha(), Malha(), Malha(); G, B, S = "#8d877b", "#423e34", "#cfcabd"; cubo(p, -1.5, 1.5, -1.3, 1.3, -.4, .12, "#b7b2a5", "#c6c1b4")
    frusto(p, (.92, .74, .12), (.78, .62, 1.38), G); cubo(p, -.84, .84, -.68, .68, 1.38, 1.50, "#a5a093"); frusto(p, (.26, .24, 1.5), (.07, .07, 4.05), S); placa(p, "migrante", ["AO MIGRANTE", "DO NORTE E NORDESTE", "1-9-2002"], -.5, .5, .72, .62, 1.05, (70, 64, 52), (206, 188, 140), 22)
    for x0, x1, z0, z1 in ((-.74, -.18, 1.5, 2.12), (-.56, -.15, 2.20, 2.78), (-.38, -.12, 2.86, 3.30), (.18, .74, 1.5, 2.30), (.15, .52, 2.38, 2.92), (.12, .32, 3.0, 3.36)):
        cubo(p, x0, x1, -.20, .20, z0, z1, B, S); cubo(p, x0 - .02, x1 + .02, -.22, .22, z1, z1 + .05, S)
    for k, (x0, x1, z0, z1) in enumerate(((-.74, -.18, 1.5, 2.12), (.18, .74, 1.6, 2.22), (-.56, -.15, 2.24, 2.74))): painel((x0, .20), (x1, .20), z0, z1, f"nm_migrante_{k}", off=.014); painel((x1, -.20), (x0, -.20), z0, z1, f"nm_migrante_{k}", off=.014)
    # Quadra de concreto vista de cima, girada em relação à praça, com a linha e as traves.
    c, s = math.cos(math.radians(38)), math.sin(math.radians(38)); K = (-22., -19.); R = lambda a, b: (K[0] + a * c - b * s, K[1] + a * s + b * c); prisma_poli(q, [R(-12, -7), R(12, -7), R(12, 7), R(-12, 7)], -.4, .06, "#8f918d", "#9b9d99")
    [faixa(q, [R(*a) for a in P], .08, .075, "#e6e4da") for P in ([(-11, -6), (11, -6), (11, 6), (-11, 6), (-11, -6)], [(0, -6), (0, 6)], [(2 * math.cos(i * math.tau / 20), 2 * math.sin(i * math.tau / 20)) for i in range(21)])]
    for e in (-1, 1):
        for a, b in (((11 * e, -1.5, 0), (11 * e, -1.5, 2.1)), ((11 * e, 1.5, 0), (11 * e, 1.5, 2.1)), ((11 * e, -1.5, 2.1), (11 * e, 1.5, 2.1))): tronco(q, (*R(*a[:2]), a[2]), (*R(*b[:2]), b[2]), .05, .05, "#e9e7df", 6)
        for b in (-1.5, 1.5): circ(*R(11 * e, b), .15)
    for a, x, y in ((180, 0, 5.2), (120, 5, 3.4), (240, -5, 3.4)): banco_praca(p, x, y, a, "#4f7a4a")
    capim(v, g, [(g.choice((-1, 1)) * g.uniform(1.8, 2.6), g.uniform(-1.6, 1.4)) for _ in range(26)], (.3, .55)); ret(-.95, .95, -.78, .78)
    entrega("migrante", {"pedra": p, "quadra": q, "plantas": v}, "Migrante do Norte e Nordeste (Rádio Clube)", [-4587., 1020.], 0., 300, 30, slug="migrante-do-norte-e-nordeste", spawn={"pos_local": [1.8, 3.0], "foto_frente_local": [-2, 7.5], "foto_iso_local": [9, 14], "foto_iso_altura": 6})


def maria_coelho():
    """Maria Coelho Lopes: busto esverdeado sobre bloco cor de telha, com as mesas verdes da praça."""
    g = random.Random(122); b, p, v = Malha(), Malha(), Malha(); T, V = "#b9604a", "#5c8a68"; cubo(p, -.46, .46, -.40, .40, -.1, 1.28, T); frusto(p, (.46, .40, 1.28), (.34, .30, 1.44), "#c26c55")
    busto(b, 0, 0, 1.44, 0, 1.02, "#5f7a6a", cabelo="#4b6455", traje="blusa", mulher=True)
    placa(p, "mcoelho", ["MARIA COELHO LOPES", "HOMENAGEM DOS", "MORADORES DO BAIRRO"], -.30, .30, .405, .78, 1.12, (72, 82, 74), (206, 210, 198), 18)
    for x, y in ((-2.6, 1.6), (2.7, 1.9)):
        for u in (-.45, .45): cubo(p, x + u - .09, x + u + .09, y - .14, y + .14, 0, .66, T); circ(x + u, y, .25)
        for i in range(8): a = x - .85 + i * .2125; cubo(p, a, a + .2125, y - .34, y + .34, .66 + .03 * math.sin(i * 1.57), .74 + .03 * math.sin(i * 1.57), V)
    for x, y in ((-1.2, .6), (1.3, .4), (-.9, -.6)): folhagem_baixa(v, x, y, g, 1.0, 22)
    ret(-.5, .5, -.44, .44); entrega("mcoelho", {"bronze": b, "pedra": p, "plantas": v}, "Maria Coelho Lopes (Jardim Santa Maria)", [-2919., 1042.], 270., slug="maria-coelho-lopes", spawn={"pos_local": [1.0, 3.4], "foto_frente_local": [-1.0, 5.5]})


def marco_1921():
    """Marco divisório de 1921: a lápide de pedra encostada no painel de granito vermelho da loja."""
    p, q = Malha(), Malha(); tex_pedra("nm-r-granito-vermelho", (146, 84, 70), 14); cubo(q, -.95, .95, -.16, .06, -.1, 2.35, "#ffffff"); cubo(q, -.55, .55, .06, .44, -.1, .34, "#ffffff"); q.salvar("marco21_granito"); malha("marco21_granito", tex="nm_r_granito_vermelho", escala_uv=1.2)
    P = [(-.34, .34), (.34, .34), (.34, 1.42)] + [(.34 * math.cos(math.radians(a)), 1.42 + .24 * math.sin(math.radians(a))) for a in range(15, 180, 15)] + [(-.34, 1.42)]; chapa(p, P, .10, .32, "#a8a496", "#8f8b7d")
    tex_placa("nm-marco21", ["E. E.", "1920 - 1924", "PRESIDENTE DO ESTADO", "DR. WASHINGTON LUÍS", "SECRETÁRIO DA AGRICULTURA", "DR. HEITOR T. PENTEADO", "", "S. VICENTE     SANTOS", "<---          --->"], 256, 384, fundo=(168, 164, 150), cor=(66, 62, 54), tam=26, borda=(168, 164, 150)); painel((-.31, .32), (.31, .32), .42, 1.40, "nm_marco21", off=.012)
    ret(-.95, .95, -.2, .46); entrega("marco21", {"pedra": p}, "Marco divisório de 1921 (Avenida Nossa Senhora de Fátima, 814)", [-2898.4, 1600.8], 304., slug="marco-divisorio-de-1921", spawn={"pos_local": [.8, 2.6], "foto_frente_local": [-.8, 4.6]})


def fatima():
    """Nossa Senhora de Fátima: imagem branca de 2,5 m sobre o matacão, com varais de bandeirinhas."""
    g = random.Random(95); b, p, v = Malha(), Malha(), Malha(); R = "#8a8172"; pedrao(p, 0, -1.2, -1.2, 7.2, 8.6, 6.4, R, 95); pedrao(p, 5.2, .6, -.8, 2.6, 3.4, 2.8, "#7b7365", 96); pedrao(p, -5.0, 1.2, -.8, 2.0, 2.8, 2.4, "#92897a", 97)
    T = 5.9; cubo(p, -.95, .95, -2.1, -.3, T - 1.0, T + .22, "#e7e5df"); cubo(p, -.62, .62, -1.82, -.58, T + .22, T + .60, "#efede8"); M, S = "#eeece6", "#cfccc3"
    st = tronco_corpo(.95, M, True) + [osso((0, 0, 1.15), (0, .02, .06), .17, .27, M, k=.06), osso((0, -.06, 1.74), (0, -.10, .10), .15, .28, M, k=.04), osso((-.19, .02, 1.42), (-.22, .02, .35), .07, .10, M, k=.05), osso((.19, .02, 1.42), (.22, .02, .35), .07, .10, M, k=.05), osso((0, -.03, 1.80), (0, .0, 1.86), .10, .085, M, k=.03)] + braco((-.18, 0, 1.43), (-.25, .12, 1.18), (-.02, .24, 1.32), .95, M, M) + braco((.18, 0, 1.43), (.25, .12, 1.18), (.02, .24, 1.32), .95, M, M) + cabeca((0, .03, 1.665), (8, 0, 0), False, S)
    figura(b, st, 0, -1.2, T + .60, 0, 1.36, M, 0, .040, pregas(12, .014, .02, 1.1))
    P = [(-9.5, 5.5), (9.5, 6.0)]
    for x, y in P: tronco(p, (x, y, -1), (x, y, 6.2), .08, .06, "#8d8f8e", 8); circ(x, y, .2)
    for a, c in (((-9.5, 5.5, 6.0), (0, -.9, T + .5)), ((9.5, 6.0, 6.0), (0, -.9, T + .5)), ((-9.5, 5.5, 5.4), (9.5, 6.0, 5.4))):
        n = 26; Q = [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * t - 3.2 * t * (1 - t)) for t in (i / n for i in range(n + 1))]
        for i, (u, w) in enumerate(zip(Q, Q[1:])): tronco(v, u, w, .012, .012, "#e9e9e6", 3); k = ("#f1f1ee", "#5f94c8")[i % 2]; mx = [(u[j] + w[j]) / 2 for j in range(3)]; d = [(w[j] - u[j]) * .32 for j in range(3)]; t = [(mx[0] - d[0], mx[1] - d[1], mx[2] - d[2]), (mx[0] + d[0], mx[1] + d[1], mx[2] + d[2]), (mx[0] + d[0], mx[1] + d[1], mx[2] - .34), (mx[0] - d[0], mx[1] - d[1], mx[2] - .34)]; v.tri(t, k); v.tri(t[::-1], k)
    for _ in range(95): a = g.uniform(-.25, math.pi + .25); r = g.uniform(5.2, 7.4); x, y = r * math.cos(a) * 1.05, r * math.sin(a) * .72; abs(x) > .9 and folhagem_baixa(v, x, y, g, g.uniform(.9, 1.7), 15, ("#4f7a34", "#6a9440", "#39622a"))
    ret(-3.9, 3.9, -3.9, 1.5); circ(5.2, .6, 1.5); circ(-5., 1.2, 1.2)
    entrega("fatima", {"imagem": b, "pedra": p, "plantas": v}, "Nossa Senhora de Fátima (Zona Noroeste)", [-2118., 456.], 150., 450, 11, slug="nossa-senhora-de-fatima", spawn={"pos_local": [0, 8.5], "foto_frente_local": [-1, 15], "foto_frente_altura": 2.2, "foto_iso_local": [10, 15], "foto_iso_altura": 7})


def marco_curvo(p, nome, linhas, x=0, y=0, esc=1.):
    """Marco municipal de praça: placa de concreto em curva, com o quadro de metal na frente."""
    P = curva((-.30, -.05), (.06, .16), (.17, .55), (.18, .95), (.17, 1.32), (.04, 1.62), n=7); fita(p, [(a * esc, z * esc) for a, z in P], .80 * esc, .15 * esc, CONC, x, y, 0, 90, borda=CONC2); placa(p, nome, linhas, x - .28 * esc, x + .28 * esc, y + .265 * esc, .84 * esc, 1.28 * esc, (150, 164, 184), (34, 44, 70), 19); ret(x - .42, x + .42, y - .35, y + .28)


def antonio_guilherme():
    """Praça Dr. Antônio Guilherme Gonçalves: marco no centro de um disco de paralelepípedos."""
    p, q = Malha(), Malha(); tex_pedra("nm-r-paralelepipedo", (136, 130, 120), 15); prisma_poli(q, roda(2.4, 36), -.2, .06, "#ffffff", "#ffffff"); q.salvar("aguilherme_piso"); malha("aguilherme_piso", tex="nm_r_paralelepipedo", escala_uv=-.9); prisma_poli(p, roda(.95, 24), .06, .08, GRAMA, GRAMA2)
    for k in range(3, 6): r = k * .42; faixa(p, [(r * math.cos(i * math.tau / 36), r * math.sin(i * math.tau / 36)) for i in range(37)], .035, .068, "#5b564c")
    for i in range(28): a = i * math.tau / 28; faixa(p, [(1.0 * math.cos(a), 1.0 * math.sin(a)), (2.36 * math.cos(a), 2.36 * math.sin(a))], .03, .068, "#5b564c")
    marco_curvo(p, "aguilherme", ["PREFEITURA DE SANTOS", "PRAÇA DR. ANTÔNIO", "GUILHERME GONÇALVES", "6 DE ABRIL DE 2002"]); entrega("aguilherme", {"pedra": p}, "Marco da Praça Dr. Antônio Guilherme Gonçalves", [-4224., -428.], 5., slug="praca-antonio-guilherme-goncalves", spawn={"pos_local": [1.4, 3.0]})


def ruth_mahfuz():
    p = Malha(); gramado(p, 2.6); cubo(p, -.7, .7, -.4, 1.3, -.1, .10, "#c9c6bc", "#d5d2c8"); marco_curvo(p, "mahfuz", ["PRAÇA", "RUTH ALEXANDRE MAHFUZ", "UMA VIDA DEDICADA", "AO PRÓXIMO", "23 DE JULHO DE 1996"]); entrega("mahfuz", {"pedra": p}, "Marco da Praça Ruth Alexandre Mahfuz", [-3076., 1834.], 304., slug="praca-ruth-alexandre-mahfuz", spawn={"pos_local": [1.4, 3.0]})


def aloysio():
    g = random.Random(114); p, v = Malha(), Malha(); gramado(p, 3.0); arco_c(p, 0, 0, 90, .92, CONC); capim(v, g, [(s * g.uniform(1.0, 2.1), g.uniform(-1.6, -.2)) for s in (-1, 1) for _ in range(9)], (.8, 1.2)); ret(-.5, .5, -.95, 1.3)
    entrega("aloysio", {"pedra": p, "plantas": v}, "Marco da Praça Aloysio Álvares Cruz", [1444., 2874.], 180., slug="praca-aloysio-alvares-cruz", spawn={"pos_local": [1.6, 3.4]})


# ------------------------------------------------------------------ Morro São Bento e José Menino
def acrino():
    """Largo do São Bento: busto de Acrino Barboza de Freitas ao lado do quiosque redondo de telhas em volta da mangueira."""
    b, p, q = Malha(), Malha(), Malha(); prisma_poli(p, roda(4.3, 36), -1.5, .10, "#a9a59a", "#b8b4a9"); B, M = "#e3e1da", "#7a4f30"
    X = (0, 2.9); frusto(p, (.44, .40, .10), (.40, .36, .24), B, *X); frusto(p, (.34, .30, .24), (.24, .22, 1.46), B, *X); cubo(p, X[0] - .28, X[0] + .28, X[1] - .26, X[1] + .26, 1.46, 1.52, "#eceae4"); busto(b, *X, 1.52, 0, 1.0, "#6f6250", cabelo="#574c3e"); ret(-.46, .46, 2.48, 3.32)
    placa(p, "acrino", ["ACRINO BARBOZA", "DE FREITAS", "FUNDADOR DA", "ESTRADA TRANSPORTES"], -.19, .19, 3.165, .92, 1.30, (96, 84, 62), (222, 202, 150), 19)
    # Quiosque: anel de telhas sobre oito pés de madeira, aberto no meio para a mangueira.
    N = 24; R0, R1, z0, z1 = 1.0, 3.0, 3.15, 2.45
    for i in range(N):
        a, c = i * math.tau / N, (i + 1) * math.tau / N; P = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z); face(q, [P(R0, a, z0), P(R1, a, z1), P(R1, c, z1), P(R0, c, z0)], ("#a85f3e", "#b86c48")[i % 2], (math.cos(a) * .3, math.sin(a) * .3, 1)); face(q, [P(R0, a, z0 - .06), P(R1, a, z1 - .06), P(R1, c, z1 - .06), P(R0, c, z0 - .06)], M, (0, 0, -1)); face(q, [P(R1, a, z1 - .10), P(R1, c, z1 - .10), P(R1, c, z1), P(R1, a, z1)], "#8c4c30", (math.cos(a), math.sin(a), 0)); face(q, [P(R0, a, z0 - .10), P(R0, c, z0 - .10), P(R0, c, z0), P(R0, a, z0)], "#8c4c30", (-math.cos(a), -math.sin(a), 0))
    for i in range(8): a = (i + .5) * math.tau / 8; x, y = 2.55 * math.cos(a), 2.55 * math.sin(a); tronco(p, (x, y, 0), (x, y, 2.6), .08, .08, M, 8); circ(x, y, .14)
    tronco(p, (0, 0, -.5), (.05, 0, 3.3), .36, .26, "#5b4a3a", 10); circ(0, 0, .4)
    g = random.Random(124); o = Malha()
    for _ in range(720):
        a, t = g.uniform(0, math.tau), math.acos(g.uniform(-.55, 1)); r = g.uniform(.82, 1.02); c = (2.9 * r * math.sin(t) * math.cos(a), 2.9 * r * math.sin(t) * math.sin(a), 5.0 + 1.9 * r * math.cos(t)); e = g.uniform(.45, .8); u = (g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.5, .5)); w = (g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.5, .5)); T = [tuple(c[j] + e * (s * u[j] + k * w[j]) * .6 for j in range(3)) for s, k in ((1, 0), (0, 1), (-1, 0), (0, -1))]; k = g.choice(("#2f5a26", "#3c6d2f", "#285020", "#4a7c38")); o.tri(T, k); o.tri(T[::-1], k)
    for i in range(5): a = i * 1.3; tronco(p, (.05, 0, 3.1), (1.6 * math.cos(a), 1.6 * math.sin(a), 4.9), .14, .06, "#5b4a3a", 6)
    for a in (40, 140, 220, 320):
        x, y = 1.75 * math.cos(math.radians(a)), 1.75 * math.sin(math.radians(a)); tronco(p, (x, y, .1), (x, y, .72), .10, .10, CONC, 8); tronco(p, (x, y, .72), (x, y, .78), .36, .36, "#5f7f68", 14); face(p, [(x + .36 * math.cos(i * math.tau / 14), y + .36 * math.sin(i * math.tau / 14), .78) for i in range(14)], "#6d8f77", (0, 0, 1)); circ(x, y, .36)
    entrega("acrino", {"bronze": b, "pedra": p, "telhado": q, "copa": o}, "Acrino Barboza de Freitas (Largo do São Bento)", [314., 789.5], 0., 260, 8, slug="acrino-barboza-de-freitas", spawn={"pos_local": [1.6, 4.0], "foto_frente_local": [-1.5, 6.5], "foto_iso_local": [8, 9]})


def gruta():
    """Gruta de Nossa Senhora de Lourdes: pedras pintadas de azul claro na encosta, a Virgem no alto e Bernadette embaixo."""
    g = random.Random(27); b, p, v = Malha(), Malha(), Malha(); L = Ladeira("gruta", [-1317.5, 3891.], 230., -6, 6, -5, 8); f = Malha(); E = ("#6b665a", "#5c584d", "#777164"); A = ("#c9dde6", "#b4cedb", "#dbe8ee")
    for i, (x, y, z, h, l, w) in enumerate(((0, -2.4, -1.5, 6.2, 6.4, 4.0), (-2.9, -1.2, -1.2, 3.5, 3.0, 3.0), (2.6, -1.3, -1.2, 3.2, 3.0, 3.0), (-1.6, -.2, -1.5, 3.0, 2.8, 2.2), (1.7, -.1, -1.5, 2.7, 2.8, 2.2))): pedrao(p, x, y, z, h, l, w, E[i % 3], 30 + i)
    def nicho(x, y, z, r, n, sem):
        o = Malha(); q = random.Random(sem)
        for i in range(n):
            a = math.pi * i / (n - 1); e = q.uniform(.85, 1.15); k = Malha(); pedra_bruta(k, 0, 0, r * .50 * e, r * .46 * e, r * .62, q.choice(A), sem + i, .06); junta(o, k, r * math.cos(a), 0, r * 1.15 * math.sin(a) - r * .18, q.uniform(-20, 20))
        chapa(o, [(r * .98 * math.cos(math.pi * i / 14), r * 1.12 * math.sin(math.pi * i / 14)) for i in range(15)], -r * .42, -r * .30, "#8fb0c0"); cubo(o, -r * 1.05, r * 1.05, -r * .4, r * .45, -.5, .06, "#b9ced8"); junta(p, o, x, y, z, 0)
    nicho(0, .45, 2.75, 1.25, 13, 200); nicho(-2.6, 1.75, .22, .62, 9, 240); M, S, Z = "#f0eeea", "#d6d3cb", "#7fa8d0"
    virgem = tronco_corpo(.93, M, True) + [osso((0, 0, 1.15), (0, .02, .06), .16, .25, M, k=.06), osso((0, -.05, 1.74), (0, -.09, .15), .14, .25, M, k=.04), osso((0, .13, 1.06), (.03, .22, .45), .035, .045, Z, k=.01)] + braco((-.18, 0, 1.43), (-.25, .12, 1.18), (-.02, .24, 1.32), .95, M, M) + braco((.18, 0, 1.43), (.25, .12, 1.18), (.02, .24, 1.32), .95, M, M) + cabeca((0, .03, 1.665), (10, 0, 0), False, S)
    figura(b, virgem, 0, .45, 2.81, 0, .70, M, 0, .040); menina = [osso((0, -.05, .30), (0, .0, .95), .24, .17, M, k=.06), osso((0, -.34, .14), (0, .06, .18), .13, .20, M, k=.06), osso((0, -.02, .95), (0, .03, 1.14), .12, .08, M, k=.04), osso((0, -.02, 1.30), (0, -.10, .85), .11, .15, S, k=.03)] + braco((-.17, 0, 1.03), (-.22, .16, .82), (-.03, .28, .98), .85, M, M) + braco((.17, 0, 1.03), (.22, .16, .82), (.03, .28, .98), .85, M, M) + [bola((0, .04, 1.24), (.085, .095, .115), M, k=.02)]
    figura(b, menina, -2.6, 1.85, .28, -30, .72, M, 0, .040)
    # Altar claro, calçada e grade azul na frente.
    cubo(p, -1.15, 1.15, 1.75, 2.30, -.9, .92, "#dfe6e8", "#eef2f3"); L.piso(p, -3.7, 3.7, 1.6, 6.6, .05, "#aba79c", "#9f9b90", .5, lambda y: 1 - (y - 1.6) * .03)
    for z in (.45, .95): tronco(f, (-3.4, 3.6, z), (-1.0, 3.6, z), .03, .03, "#4f86bd", 6); tronco(f, (1.0, 3.6, z), (3.4, 3.6, z), .03, .03, "#4f86bd", 6)
    for s in (-1, 1): [tronco(f, (s * (1.0 + i * .8), 3.6, 0), (s * (1.0 + i * .8), 3.6, 1.02), .035, .035, "#4f86bd", 6) for i in range(4)]; ret(min(s, s * 3.4), max(s, s * 3.4), 3.52, 3.68)
    for _ in range(120):
        x, y = g.uniform(-3.5, 3.5), g.uniform(2.0, 3.4)
        if abs(x) > 1.4 and not (-3.4 < x < -1.8): folhagem_baixa(v, x, y, g, g.uniform(.6, 1.15), 13, g.choice((("#4f7a34", "#6a9440", "#39622a"), ("#3f6d3a", "#58884a", "#2f5630"), VERMELHAS)))
    for x, y in ((3.0, 2.9),): cica(v, x, y, .7, g, 1.2)
    L.deita(f); junta(p, f); L.deita(v)
    ret(-3.9, 3.9, -4.4, 2.35); entrega("gruta", {"imagem": b, "pedra": p, "plantas": v}, "Gruta de Nossa Senhora de Lourdes", [-1317.5, 3891.], 230., 300, 10, slug="gruta-de-lourdes", spawn={"pos_local": [0, 5.0], "foto_frente_local": [-.5, 8.5], "foto_iso_local": [2, 13], "foto_iso_altura": 5})


# ------------------------------------------------------------------ porto (praça interna da administração)
def centenario_porto():
    """I Centenário do Porto: proa de concreto com cabeço de amarração, sobre mosaico de pedra."""
    p, q = Malha(), Malha(); prisma_poli(q, roda(4.4, 40), -.15, .05, "#ffffff", "#ffffff"); q.salvar("cporto_piso"); tex_pedra("nm-r-paralelepipedo", (136, 130, 120), 15); malha("cporto_piso", tex="nm_r_paralelepipedo", escala_uv=-1.1)
    extrude_x(p, [(1.75, .05), (2.05, .78), (-1.6, 1.12), (-1.6, .05)], -.58, .58, CONC, "#98958a"); extrude_x(p, [(1.70, .82), (-1.5, 1.115), (-1.5, 1.15), (1.70, .855)], -.40, .40, "#34332f"); extrude_x(p, [(-1.2, .05), (-2.9, .05), (-3.35, 2.75), (-2.75, 2.80), (-1.2, 1.55)], -.24, .24, CONC2, CONC)
    extrude_x(p, [(1.80, .05), (2.55, .05), (2.20, .92), (1.95, .92)], -.72, .72, "#c4c1b6"); tex_placa("nm-cporto", ["PORTO DE SANTOS", "1892 - 1992", "I CENTENÁRIO", "DO PORTO DE SANTOS"], 224, 128, fundo=(92, 84, 66), cor=(206, 190, 150), tam=24); face(p, [(-.60, 2.525, .14), (.60, 2.525, .14), (.60, 2.225, .88), (-.60, 2.225, .88)], "#5c5442", (0, .9, .35)); painel((-.50, 2.52), (.50, 2.52), .20, .62, "nm_cporto", off=.02)
    tronco(p, (0, 1.35, .85), (0, 1.35, 1.10), .10, .08, "#6e6a5e", 12); esfera(p, 0, 1.35, 1.20, .17, "#7a7668", 8); tronco(p, (0, 1.35, .84), (0, 1.35, .89), .19, .17, "#6e6a5e", 12)
    ret(-.75, .75, -3.3, 2.6); entrega("cporto", {"pedra": p}, "I Centenário do Porto de Santos", [3080., 2795.], 300., 260, 8, slug="centenario-do-porto", spawn={"pos_local": [1.8, 4.2], "foto_frente_local": [4.0, 6.0], "foto_iso_local": [7, 4]})


def guilherme_weinschenck():
    """Guilherme Weinschenck: busto de gravata borboleta sobre fuste de granito rústico, com três degraus."""
    g = random.Random(91); b, p, v = Malha(), Malha(), Malha(); G, C = "#9c978b", "#aca79b"; [cubo(p, -w, w, -w * .9, w * .9, z, z + .24, G, C) for w, z in ((1.25, -.05), (.95, .19), (.70, .43))]; frusto(p, (.46, .42, .67), (.36, .33, 1.20), G)
    for i in range(6): z = 1.2 + i * .28; e = .30 + .025 * (i % 2); cubo(p, -e, e, -e * .92, e * .92, z, z + .28, ("#a39e92", "#938e82", "#aaa599")[i % 3])
    placa(p, "gwein2", ["1864 - 1949"], -.26, .26, .40, .82, 1.02, tam=24); placa(p, "gwein", ["AO EXMO. SNR. DR.", "G. B. WEINSCHENCK", "DIRECTOR ENGENHEIRO CHEFE", "DA COMPANHIA DOCAS DE SANTOS", "O PESSOAL"], -.31, .31, .315, 2.28, 2.70, (58, 60, 58), (176, 178, 170), 17)
    for x in (-.10, 0, .10): cubo(b, x - .012, x + .012, .30, .325, 1.72, 2.26, "#3f4140"); esfera(b, x, .325, 1.70, .04, "#3f4140", 6)
    busto(b, 0, 0, 2.88, 0, 1.15, "#4c4b46", cabelo="#393833", bigode=True, barba=True); [folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(.9, 1.5), 13, VERMELHAS) for r, a in ((g.uniform(1.6, 2.4), g.uniform(0, math.tau)) for _ in range(22)) if math.sin(a) < .75]
    ret(-1.25, 1.25, -1.15, 1.15); entrega("gwein", {"bronze": b, "pedra": p, "plantas": v}, "Guilherme B. Weinschenck (Porto)", [3072., 2801.], 330., slug="guilherme-weinschenck", spawn={"pos_local": [1.6, 3.2]})


def oscar_weinschenck():
    g = random.Random(92); b, p, v = Malha(), Malha(), Malha(); G, C = "#a19b8e", "#b0aa9d"; cubo(p, -1.0, 1.0, -.95, .95, -.1, .22, G, C); cubo(p, -.70, .70, -.65, .65, .22, .46, G, C); cubo(p, -.37, .37, -.34, .34, .46, 2.75, G, C)
    placa(p, "owein", ["A OSCAR WEINSCHENCK", "DIRETOR DA COMPANHIA", "DOCAS DE SANTOS", "14-7-1952"], -.28, .28, .345, 2.12, 2.50, (52, 50, 44), (186, 180, 160), 18); busto(b, 0, 0, 2.75, 0, 1.12, "#4b4740", cabelo="#39362f", oculos=True, calvo=True)
    [folhagem_baixa(v, r * math.cos(a), r * math.sin(a), g, g.uniform(1.0, 1.7), 13, g.choice((VERMELHAS, ("#8fae3c", "#b5c85a", "#5f8a30")))) for r, a in ((g.uniform(1.4, 2.2), g.uniform(0, math.tau)) for _ in range(26)) if math.sin(a) < .7]
    ret(-1., 1., -.95, .95); entrega("owein", {"bronze": b, "pedra": p, "plantas": v}, "Oscar Weinschenck (Porto)", [3088., 2787.], 300., slug="oscar-weinschenck", spawn={"pos_local": [1.5, 3.0]})


# ------------------------------------------------------------------ Centro e Gonzaga
def ogando(): herma("ogando", "jose-ogando", "José Augusto Martins Ogando dos Santos", [843.4, 3149.3], 270., ["AO", "DR. JOSÉ AUGUSTO MARTINS", "OGANDO DOS SANTOS,", "VICE-CÔNSUL DE PORTUGAL", "12 DE ABRIL DE 2016"], (.36, .34), 1.80, "#a3a4a2", "#aeafad", bronze="#5f5348", cabelo="#83796c", afina=1., oculos=True, calvo=True, degrau=False)


def estrela_do_oriente():
    """Praça Estrela do Oriente: a estrela de cinco cores entre os marcos das Meninas do Arco-Íris e das Filhas de Jó."""
    g = random.Random(123); p, v, q, d = Malha(), Malha(), Malha(), Malha(); L = Ladeira("estrela", [741., 566.], 190., -14, 14, -6, 8); K, B, S = "#a4a39c", "#efeeea", "#8f8e88"; L.piso(q, -13, 13, -4.6, 6.5, .05, GRAMA2, GRAMA); [cubo(d, x, x + 1, -5.0, -4.6, -.6, 2.6, "#c9bda2", "#d5cab1") for x in range(-13, 13)]; [cubo(d, x - .03, x + .03, -4.6, -4.585, 0, 2.6, "#ab9f86") for x in range(-12, 13, 2)]; ret(-13, 13, -5.0, -4.55)
    for x in (-7, 0, 7): L.piso(q, x - .85, x + .85, 1.7, 6.4, .075, "#969184", "#8b867a", .4); [faixa(d, [(x - .85, 1.7 + i * .39), (x + .85, 1.7 + i * .39)], .03, .09, "#6d685d") for i in range(13)]; [cubo(d, x + s * .92 - .07, x + s * .92 + .07, 1.7 + j * .47, 2.17 + j * .47, -.2, .14, "#8d6a55") for s in (-1, 1) for j in range(10)]
    for x in (-7, 7): [(prisma_poli(p, roda(r, 36, x), z, z + .20, B, S)) for r, z in ((1.7, 0), (1.3, .2), (.9, .4))]; circ(x, 0, 1.7)
    # Arco-Íris: pedra angular com a fita de cores e o escudo.
    cubo(p, -7.62, -6.38, -.28, .22, .60, 1.12, K); chapa(p, [(-.42, .9), (.42, .9), (.36, 1.55), (.22, 1.72), (.42, 1.95), (.42, 2.55), (.14, 2.55), (.10, 2.40), (-.10, 2.40), (-.14, 2.55), (-.42, 2.55)], -.10, .10, B, K, -7, 0); chapa(p, [(-.34, .98), (.34, .98), (.29, 1.52), (.14, 1.72), (.34, 1.98), (.34, 2.47), (.19, 2.47), (.14, 2.32), (-.14, 2.32), (-.19, 2.47), (-.34, 2.47)], .10, .115, K, None, -7, 0)
    for i, c in enumerate(("#c8453c", "#e08a3a", "#e6cc4a", "#5fa65a", "#4a86c0", "#6a5a9c")): R = 1.02 - i * .055; P = [(-.42 + R * math.cos(t), .98 + R * math.sin(t)) for t in (math.radians(18 + j * 9) for j in range(9))]; Q = [(-.42 + (R - .055) * math.cos(t), .98 + (R - .055) * math.sin(t)) for t in (math.radians(18 + j * 9) for j in range(9))]; [chapa(p, [P[j], P[j + 1], Q[j + 1], Q[j]], .115, .135, c, None, -7, 0) for j in range(8)]
    chapa(p, [(-.20, 1.08), (-.20, .78), (0, .58), (.20, .78), (.20, 1.08)], .22, .28, B, None, -7, 0)
    # Estrela do Oriente: pontas coloridas no chão, vela curva e a estrela no alto.
    CO = ("#e9e8e3", "#d9b43c", "#3f5fa8", "#b8433c", "#3f8a58"); Z = lambda r, i: (r * math.sin(i * math.pi / 5), r * math.cos(i * math.pi / 5))
    for i in range(5): prisma_poli(d, [Z(.85, 2 * i - 1), Z(2.3, 2 * i), Z(.85, 2 * i + 1)][::-1], -.2, .24 if i == 0 else .20, CO[i], CO[i])
    prisma_poli(p, [Z(.86, 2 * i + 1) for i in range(5)][::-1], 0, .30, B, "#b9b8b1"); chapa(p, [(-.42, .3), (.12, .3)] + curva((.14, .9), (.34, 1.35), (.60, 1.95), (.58, 2.5), (.22, 3.0), n=5) + [(-.42, 3.0)], -.07, .07, K, S)
    E = lambda r, i: (r * math.sin(i * math.pi / 5) - .05, 2.95 + r * math.cos(i * math.pi / 5))
    chapa(p, [E(.66 if i % 2 == 0 else .26, i) for i in range(10)][::-1], .07, .12, B)
    for i in range(5): T = [E(.21, 2 * i - 1), E(.55, 2 * i), E(.21, 2 * i + 1)][::-1]; chapa(p, T, .12, .135, ("#3f6fb8", "#d9b43c", "#e2e1dc", "#3f8a58", "#b8433c")[i]); chapa(p, [E(.20, 2 * i + 1), E(.20, 2 * i - 1), (-.05, 2.95)], .12, .14, "#f2f1ec")
    cubo(p, -.13, .03, .14, .15, 2.88, 3.0, "#3a3a3a"); circ(0, 0, 1.0)
    # Filhas de Jó: triângulo de moldura branca com o monograma.
    chapa(p, [(-.92, .60), (.92, .60), (0, 2.35)], -.12, .10, B, "#d8d7d2", 7, 0); chapa(p, [(-.70, .72), (.70, .72), (0, 2.06)], .10, .11, K, None, 7, 0); chapa(p, [(-.50, .82), (.50, .82), (0, 1.78)], .11, .12, "#1f2022", None, 7, 0)
    im = Image.new("RGB", (128, 128), (31, 32, 34)); w = ImageDraw.Draw(im); w.text((52, 70), "J", font=_fonte(84), fill=(236, 235, 230), anchor="mm"); w.text((76, 74), "D", font=_fonte(58), fill=(236, 235, 230), anchor="mm"); grava(im, "nm-filhas-jo"); painel((6.80, .12), (7.20, .12), .88, 1.26, "nm_filhas_jo", off=.012)
    cubo(p, 2.3, 3.7, 2.6, 3.6, 0, .10, "#d3d0c7", "#dedbd2"); cubo(p, 2.62, 3.38, 2.95, 3.12, .1, 1.05, "#c6cac4"); placa(p, "estrela", ["PREFEITURA DE SANTOS", "PRAÇA", "ESTRELA DO ORIENTE", "23 DE OUTUBRO DE 2009"], 2.68, 3.32, 3.13, .55, .98, (238, 238, 236), (40, 42, 50), 21); ret(2.6, 3.4, 2.9, 3.15)
    for x in (-10.5, -8.6, -5.2, -2.6, 2.4, 4.8, 9.2, 11.4): cica(v, x, -3.2 + g.uniform(-.4, .4), g.uniform(.7, 1.3), g, 1.35)
    [folhagem_baixa(v, g.uniform(-12.6, 12.6), g.uniform(-4.4, -3.9), g, g.uniform(.6, 1.0), 12, VERMELHAS) for _ in range(75)]
    # Cada marco fica em nível na sua cota, com a base enterrada; gramado, caminhos, muro e plantas seguem o terreno.
    B0 = [L.z(-7, 0), L.z(0, 0), L.z(7, 0), L.z(3, 3.1)]; alto = lambda x, y: B0[3] if 2.2 < x < 3.8 and y > 2.5 else B0[0] if x < -4 else B0[2] if x > 4.5 else B0[1]
    p.v = [(x, y, (h if h > .02 else h - .9) + alto(x, y)) for x, y, h in p.v]; [c.update(z0=c["z0"] + alto(*c["a"]), z1=c["z1"] + alto(*c["a"])) for c in lugares_lote1.pecas if c["tipo"] == "painel"]; L.deita(v); L.deita(d); junta(p, q); junta(p, d)
    entrega("estrela", {"pedra": p, "plantas": v}, "Ordem da Estrela do Oriente (Rodoviária)", [741., 566.], 190., 300, 15, slug="estrela-do-oriente", excluir_pontos=CASAS, spawn={"pos_local": [1.4, 5.0], "foto_frente_local": [-1.5, 11], "foto_iso_local": [9, 13], "foto_iso_altura": 5})


# Prédios sem dado real que o jogo tinha inventado dentro das praças Azevedo Júnior e Quinze de Novembro da Rua João Pessoa.
CASAS = [[976.4, 48.5], [1741, 1506], [1760, 1519]]
LUGARES = {"o-peixe": o_peixe, "rotary-club-de-santos": rotary_santos, "monumento-dos-tambores": tambores, "migrante-do-norte-e-nordeste": migrante, "maria-coelho-lopes": maria_coelho, "marco-divisorio-de-1921": marco_1921, "nossa-senhora-de-fatima": fatima, "praca-antonio-guilherme-goncalves": antonio_guilherme, "praca-ruth-alexandre-mahfuz": ruth_mahfuz, "praca-aloysio-alvares-cruz": aloysio, "acrino-barboza-de-freitas": acrino, "gruta-de-lourdes": gruta, "centenario-do-porto": centenario_porto, "guilherme-weinschenck": guilherme_weinschenck, "oscar-weinschenck": oscar_weinschenck, "jose-ogando": ogando, "estrela-do-oriente": estrela_do_oriente}

if __name__ == "__main__":
    for s in sys.argv[1:] or LUGARES: LUGARES[s]()
