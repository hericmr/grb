#!/usr/bin/env python3
"""Santa Casa, Ponte dos Práticos, Cemitério do Paquetá e Fortaleza da Barra Grande.

Pinta as texturas e escreve os quatro modelos em marcos_3d/. Depois rode compilar_marcos.py.
Cada lugar segue as fotos da cartografia social e outras fotos de vários ângulos, só como referência
visual (fontes em PIPELINE_3D.md). A planta vem dos contornos que já estão em dados/.
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from compilar_marcos import DADOS, MARCOS_DIR, _fonte, _ruido, np
from malha_util import Malha, arco, rgb, ruido2

pecas: list[dict] = []
colisao: list[dict] = []
gente: list[dict] = []


def bloco(x0, x1, y0, y1, z0, z1, cor, **k):
    pecas.append({"tipo": "bloco", "x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "z": z0, "l": x1 - x0, "w": y1 - y0, "h": z1 - z0, "cor": cor, **k})


def cilindro(x, y, z0, z1, r0, r1, cor, lados=12, **k):
    pecas.append({"tipo": "cilindro", "x": x, "y": y, "z0": z0, "z1": z1, "r0": r0, "r1": r1, "cor": cor, "lados": lados, **k})


def ramo(a, b, r, cor, lados=6, **k):
    pecas.append({"tipo": "ramo", "a": list(a), "b": list(b), "r0": r, "cor": cor, "lados": lados, **k})


def oval(x, y, z, rx, ry, rz, cor, **k):
    pecas.append({"tipo": "oval", "x": x, "y": y, "z": z, "rx": rx, "ry": ry, "rz": rz, "cor": cor, **k})


def painel(a, b, z0, z1, tex, u=1.0, v=1.0, **k):
    pecas.append({"tipo": "painel", "a": list(a), "b": list(b), "z0": z0, "z1": z1, "tex": tex, "u1": u, "v0": v, **k})


def telhado(x0, x1, y0, y1, z0, z1, **k):
    pecas.append({"tipo": "telhado", "x0": x0, "x1": x1, "y0": y0, "y1": y1, "z0": z0, "z1": z1, **k})


def prisma(pts, z0, z1, topo, tex=None, cor="#ffffff", escala=6, **k):
    """Base convexa com paredes. Os pontos vão no sentido em que as faces olham para fora."""
    p = {"tipo": "prisma", "pts": [list(q) for q in pts], "z0": z0, "z1": z1, "cor": cor, "cor_topo": topo, "escala_uv": escala, **k}
    if tex:
        p["tex"] = tex
    pecas.append(p)


def ret(x0, x1, y0, y1):
    colisao.append({"tipo": "ret", "x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "l": x1 - x0, "w": y1 - y0})


def circ(x, y, r):
    colisao.append({"tipo": "circ", "x": x, "y": y, "r": r})


def parede_circ(a, b, r=0.6):
    """Colisão de um muro oblíquo."""
    n = max(1, math.ceil(math.dist(a, b) / r))
    for i in range(n + 1):
        circ(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, r)


def cruz(x, y, z, h, cor, r=0.09, **k):
    ramo((x, y, z), (x, y, z + h), r, cor, **k)
    ramo((x - h * .32, y, z + h * .64), (x + h * .32, y, z + h * .64), r, cor, **k)


def malha(nome, x=0, y=0, z=0, giro=0, escala=1, **k):
    pecas.append({"tipo": "malha", "arq": nome, "x": x, "y": y, "z": z, "giro": giro, "escala": escala, **k})


def pessoa(x, y, z, giro, pose, objeto="-", camisa="-", calca="-", pele="-"):
    """Anota quem fica no lugar (eixo local). O jogo desenha e anima; o modelo não leva figura parada.

    pose: em_pe, sentado, tocando ou cao. z: piso sob a pessoa, também para quem está sentado.
    """
    gente.append({"x": x, "y": y, "z": z, "giro": giro, "pose": pose, "objeto": objeto, "camisa": camisa, "calca": calca, "pele": pele})


def _no_piso(piso, x, y):
    """Diz se o ponto está dentro da borda convexa de um piso."""
    b = piso["borda"]; lados = [(d[0] - a[0]) * (y - a[1]) - (d[1] - a[1]) * (x - a[0]) for a, d in zip(b, b[1:] + b[:1])]
    return min(lados) >= 0 or max(lados) <= 0


def salvar(slug, **dados):
    global pecas, colisao, gente
    # Quem está em pé passa a se mover, então a colisão fixa sai; cadeira e banco continuam sólidos.
    colisao = [c for c in colisao if not (c["tipo"] == "circ" and c["r"] <= .4 and any(p["pose"] == "em_pe" and math.dist((c["x"], c["y"]), (p["x"], p["y"])) < .01 for p in gente))]
    for p in gente:
        p["z"] = max([p["z"]] + [q["z"] for q in dados.get("pisos", ()) if _no_piso(q, p["x"], p["y"])])
    if gente:
        dados["gente"] = gente
    arred = lambda o: {k: arred(v) for k, v in o.items()} if isinstance(o, dict) else [arred(v) for v in o] if isinstance(o, list) else round(o, 3) if isinstance(o, float) else o
    spec = {"slug_asset": slug, **dados, "colisao": colisao, "pecas": pecas}
    (MARCOS_DIR / f"{slug}.json").write_text(json.dumps(arred(spec), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(slug, len(pecas), "peças,", len(colisao), "colisões")
    pecas, colisao, gente = [], [], []


# ---------------------------------------------------------------- texturas
def letreiro(nome, linhas, w, h, fundo, cor, tam, fonte=None):
    im = Image.new("RGB", (w, h), fundo)
    d = ImageDraw.Draw(im)
    f = fonte or _fonte(tam)
    passo = h / len(linhas)
    for i, t in enumerate(linhas):
        d.text((w / 2, passo * (i + .5)), t, font=f, fill=cor, anchor="mm")
    im.save(DADOS / nome)


def janela_ar(d, x0, y0, x1, y1, rng, ar=True):
    """Janela da Santa Casa: moldura rasa, aparelho de ar em cima e veneziana escura."""
    d.rectangle((x0 - 7, y0 - 7, x1 + 7, y1 + 7), fill=(206, 197, 176)); d.rectangle((x0 - 3, y0 - 3, x1 + 7, y1 + 7), fill=(240, 234, 219))
    d.rectangle((x0, y0, x1, y1), fill=(43, 42, 41)); d.rectangle((x0, y0, x1, y0 + 9), fill=(24, 23, 22))
    meio = y0 + (y1 - y0) * (.42 if ar else 0)
    tom = int(rng.integers(74, 128))
    for y in range(int(meio) + 6, int(y1) - 3, 9):
        d.line((x0 + 3, y, x1 - 3, y), fill=(tom, tom - 5, tom - 14), width=4)
    d.line(((x0 + x1) // 2, meio, (x0 + x1) // 2, y1), fill=(30, 29, 28), width=4)
    if ar:
        w = (x1 - x0) * .36
        c = (x0 + x1) / 2
        d.rectangle((x0, y0 + 9, x1, meio), fill=(222, 217, 204))
        d.rectangle((c - w, y0 + 14, c + w, meio + 5), fill=(236, 235, 230)); d.rectangle((c - w + 6, y0 + 22, c + w - 14, meio - 4), fill=(150, 150, 147))
        for y in range(int(y0) + 25, int(meio) - 4, 6):
            d.line((c - w + 7, y, c + w - 15, y), fill=(96, 97, 96), width=2)
        d.rectangle((c - w, meio + 5, c + w, meio + 9), fill=(24, 23, 22))


def pintar():
    rng = np.random.default_rng(1945)
    REB, REC = (226, 219, 201), (214, 205, 184)
    # Quatro vãos vizinhos da Santa Casa por andar, para a fachada não repetir a mesma janela.
    im = Image.new("RGB", (1024, 320), REB)
    d = ImageDraw.Draw(im)
    for i in range(4):
        c = i * 256 + 128
        janela_ar(d, c - 50, 72, c + 50, 236, rng, bool(rng.random() < .72) or i == 0)
        d.rectangle((c - 64, 245, c + 64, 255), fill=(244, 239, 226)); d.rectangle((c - 60, 255, c + 60, 260), fill=(176, 166, 145))
        for x in (c - 58, c + 40, c + 57):  # escorrido de chuva sob o peitoril
            h = int(rng.integers(14, 54)); d.line((x, 260, x, 260 + h), fill=(208, 199, 178), width=3)
    _ruido(im, 2.0, rng).save(DADOS / "marco-santacasa-vao.png")
    # Par de janelinhas dos cantos e janelinhas do porão.
    im = Image.new("RGB", (256, 320), REB)
    d = ImageDraw.Draw(im)
    for x in (58, 140):
        janela_ar(d, x, 104, x + 56, 214, rng, False)
    d.rectangle((44, 222, 210, 230), fill=(244, 239, 226)); d.rectangle((48, 230, 206, 234), fill=(176, 166, 145))
    _ruido(im, 2.0, rng).save(DADOS / "marco-santacasa-par.png")
    # Grade de ferro geométrica da porta e das janelas do saguão.
    im = Image.new("RGB", (256, 384), (24, 25, 27))
    d = ImageDraw.Draw(im)
    for x in (10, 128):
        for k in (0, 14, 30, 48):
            d.rectangle((x + k, 10 + k, x + 118 - k, 374 - k), outline=(72, 72, 70), width=4)
        d.line((x + 59, 58, x + 59, 326), fill=(72, 72, 70), width=5)
        for y in range(70, 326, 32):
            d.line((x + 48, y, x + 70, y), fill=(86, 85, 82), width=4)
    d.line((128, 0, 128, 384), fill=(110, 108, 102), width=6)
    im.save(DADOS / "marco-santacasa-grade.png")
    # Letras de metal: cada uma com a sombra que faz na parede.
    im = Image.new("RGB", (1536, 128), REB)
    d = ImageDraw.Draw(im)
    f = _fonte(104)
    d.text((776, 72), "SANTA CASA DE SANTOS", font=f, fill=(176, 170, 158), anchor="mm"); d.text((768, 64), "SANTA CASA DE SANTOS", font=f, fill=(96, 112, 136), anchor="mm")
    d.text((766, 61), "SANTA CASA DE SANTOS", font=f, fill=(132, 148, 170), anchor="mm")
    im.save(DADOS / "marco-santacasa-nome.png")
    # Placas da inscrição do pedestal, em três blocos salientes.
    im = Image.new("RGB", (512, 900), (217, 208, 192))
    d = ImageDraw.Draw(im)
    for (x0, y0, x1, y1), linhas in (((110, 26, 402, 220), ["VINDE", "A MIM"]), ((24, 236, 488, 566), ["TODOS QUE", "SOFREIS E", "ESTAIS", "OPRIMIDOS"]), ((110, 582, 402, 874), ["E EU", "VOS", "ALIVIAREI"])):
        d.rectangle((x0 + 7, y0 + 7, x1 + 7, y1 + 7), fill=(160, 150, 134)); d.rectangle((x0, y0, x1, y1), fill=(226, 220, 207))
        for i, t in enumerate(linhas):
            y = y0 + (y1 - y0) * (i + .5) / len(linhas)
            g = _fonte(66 if t != "ALIVIAREI" else 46)
            d.text(((x0 + x1) / 2 + 3, y + 3), t, font=g, fill=(150, 140, 124), anchor="mm"); d.text(((x0 + x1) / 2, y), t, font=g, fill=(56, 52, 47), anchor="mm")
    _ruido(im, 3, rng).save(DADOS / "marco-santacasa-cristo.png")
    # Imagem em mosaico do nicho das torres.
    im = Image.new("RGB", (96, 192), (150, 208, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 48, 82, 186), fill=(196, 152, 82)); d.ellipse((14, 8, 82, 92), fill=(196, 152, 82))
    for y in range(20, 186, 8):
        for x in range(18, 80, 8):
            if (x - 48) ** 2 + max(0, 50 - y) ** 2 < 30 ** 2:
                t = int(rng.integers(-28, 28)); d.rectangle((x, y, x + 5, y + 5), fill=(206 + t // 2, 170 + t, 104 + t))
    d.ellipse((38, 44, 58, 66), fill=(232, 204, 170)); d.polygon(((48, 62), (28, 168), (68, 168)), fill=(120, 96, 88))
    im.save(DADOS / "marco-paqueta-nicho.png")
    # Cal envelhecida da fortaleza: escorridos escuros e pedra aparente.
    im = Image.new("RGB", (512, 512), (236, 234, 227))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(150):
        x, y, a, b = int(rng.integers(0, 512)), int(rng.integers(0, 512)), int(rng.integers(2, 9)), int(rng.integers(30, 170))
        for dx in (-512, 0, 512):
            d.rectangle((x + dx, y, x + dx + a, y + b), fill=(96, 92, 84, int(rng.integers(5, 20))))
    for _ in range(160):
        x, y, a, b = int(rng.integers(0, 512)), int(rng.integers(0, 512)), int(rng.integers(4, 13)), int(rng.integers(5, 16))
        d.ellipse((x, y, x + a, y + b), fill=(118, 112, 101, int(rng.integers(8, 34))))
    _ruido(im, 5, rng).save(DADOS / "marco-forte-cal.png")
    # Painel do fundo do mar na parede do térreo da ponte.
    im = Image.new("RGB", (1024, 256), (38, 128, 170))
    d = ImageDraw.Draw(im)
    for y in range(256):
        t = y / 255; d.line((0, y, 1024, y), fill=(int(70 - 52 * t), int(176 - 86 * t), int(206 - 66 * t)))
    for i in range(46):
        x, y, s = int(rng.integers(20, 1000)), int(rng.integers(24, 180)), int(rng.integers(9, 26))
        c = [(244, 190, 66), (236, 112, 76), (240, 240, 236), (92, 210, 190)][i % 4]
        d.ellipse((x - s, y - s // 2, x + s, y + s // 2), fill=c); d.polygon(((x - s + 3, y), (x - s * 2, y - s // 2), (x - s * 2, y + s // 2)), fill=c)
        d.ellipse((x + s // 2, y - 3, x + s // 2 + 4, y + 1), fill=(20, 30, 40))
    d.ellipse((430, 66, 590, 166), fill=(64, 128, 92)); d.ellipse((580, 92, 630, 130), fill=(92, 156, 112))
    for p in ((450, 150, 410, 200), (560, 150, 600, 200)):
        d.line(p, fill=(92, 156, 112), width=20)
    for i in range(60):
        x = int(rng.integers(0, 1024)); h = int(rng.integers(20, 78))
        d.line((x, 256, x + int(rng.integers(-14, 14)), 256 - h), fill=[(228, 98, 112), (244, 154, 92), (54, 148, 98)][i % 3], width=9)
    im.save(DADOS / "marco-pratico-mar.png")
    # Painel fotográfico dos veleiros, em preto e branco.
    im = Image.new("RGB", (1024, 448), (150, 152, 154))
    d = ImageDraw.Draw(im)
    for y in range(448):
        t = y / 447; k = int(176 - 60 * t) if t < .72 else int(112 - 40 * (t - .72)); d.line((0, y, 1024, y), fill=(k, k + 1, k + 3))
    d.polygon([(0, 322), (160, 292), (380, 312), (610, 284), (860, 306), (1024, 290), (1024, 326), (0, 326)], fill=(92, 94, 97))
    for i in range(17):
        x, y = int(40 + i * 59 + rng.integers(-14, 14)), int(330 + rng.integers(-6, 46)); h = int(rng.integers(120, 240)) + (y - 330) * 2; k = int(rng.integers(196, 250)); esc = int(rng.integers(38, 84))
        d.polygon([(x, y - 8), (x, y - h), (x + h // 4, y - 14)], fill=(k, k, k)); d.polygon([(x - 4, y - 10), (x - 3, y - int(h * .86)), (x - h // 6, y - 12)], fill=(esc,) * 3 if i % 4 == 0 else (k - 34,) * 3)
        d.line((x - 1, y, x - 1, y - h - 6), fill=(40, 40, 42), width=2); d.polygon([(x - h // 6, y - 8), (x + h // 4, y - 8), (x + h // 5, y + 4), (x - h // 8, y + 4)], fill=(58, 58, 62) if i % 3 else (232, 232, 230))
        d.line((x - h // 7, y + 8, x + h // 5, y + 8), fill=(170, 172, 174), width=2)
    for x in (256, 512, 768):
        d.line((x, 0, x, 448), fill=(70, 71, 73), width=3)
    _ruido(im, 4, rng).save(DADOS / "marco-pratico-vela.png")
    # Nome na fachada e os desenhos a traço das torres.
    im = Image.new("RGB", (1024, 192), (241, 241, 238))
    d = ImageDraw.Draw(im)
    it = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", t)
    d.text((512, 74), "Ponte  Edgard  Perdigão", font=it(98), fill=(38, 38, 40), anchor="mm"); d.text((512, 152), "TERMINAL DE PASSAGEIROS", font=_fonte(34), fill=(52, 52, 54), anchor="mm")
    im.save(DADOS / "marco-pratico-nome.png")
    im = Image.new("RGB", (384, 384), (241, 241, 238))
    d = ImageDraw.Draw(im)
    tr = (60, 62, 66)
    for p in ([(40, 210), (120, 60), (250, 40), (236, 96), (330, 90)], [(120, 60), (116, 250), (40, 300)], [(250, 40), (262, 262), (330, 250), (330, 90)], [(150, 262), (150, 170), (200, 140), (212, 262)], [(30, 318), (120, 296), (210, 322), (290, 300), (356, 318)], [(66, 346), (150, 330), (236, 350)]):
        d.line(p, fill=tr, width=5, joint="curve")
    for y in range(120, 250, 26):
        d.line((268, y, 324, y - 4), fill=tr, width=3)
    im.save(DADOS / "marco-pratico-traco.png")
    # Placas de concreto dos píeres, com juntas e manchas de maresia.
    im = Image.new("RGB", (512, 512), (196, 190, 178))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(4):
        for j in range(4):
            t = int(rng.integers(-9, 10)); d.rectangle((i * 128, j * 128, i * 128 + 127, j * 128 + 127), fill=(200 + t, 194 + t, 182 + t, 255))
    for _ in range(90):
        x, y, a = int(rng.integers(0, 512)), int(rng.integers(0, 512)), int(rng.integers(8, 44)); d.ellipse((x, y, x + a, y + a * .6), fill=(110, 104, 92, int(rng.integers(10, 34))))
    for i in range(0, 512, 128):
        d.line((i, 0, i, 512), fill=(120, 114, 104, 255), width=4); d.line((0, i, 512, i), fill=(120, 114, 104, 255), width=4)
    _ruido(im, 4, rng).save(DADOS / "marco-laje-mar.png")
    letreiro("marco-paqueta-frase.png", ['"IN PACE IN IDIPSUM', 'DORMIAM ET REQUIESCAM"'], 1024, 200, (161, 208, 230), (34, 62, 120), 62)


# ---------------------------------------------------------------- vegetação e peças comuns
VERDE = ["#2f5a2a", "#3a6a31", "#4b7d3a", "#27491f", "#5a8a44"]


def comuns():
    """Arbusto, árvore, palmeira e balaústre usados em mais de um lugar."""
    m = Malha()
    m.folhas((0, 0, .75), (1.15, 1.0, .85), 620, .20, VERDE, 3); m.salvar("arbusto")
    m = Malha()
    for i, (x, y, z, r) in enumerate(((0, 0, 4.5, 1.7), (1.2, .4, 3.9, 1.3), (-1.2, .2, 4.0, 1.4), (.2, -1.1, 4.0, 1.3), (.1, 1.2, 3.8, 1.2))):
        m.folhas((x, y, z), (r, r, r * .72), 430, .225, VERDE, 10 + i)
    for a, b, r in (((0, 0, 0), (.05, 0, 2.6), .16), ((.05, 0, 2.6), (1.0, .4, 3.8), .09), ((.05, 0, 2.6), (-1.0, .2, 3.8), .09), ((.05, 0, 2.6), (.1, -.7, 4.0), .08), ((.05, 0, 2.6), (.1, .9, 3.7), .08)):
        tronco(m, a, b, r, r * .7, "#6d5b49")
    m.salvar("arvore_alameda")
    # Palmeira de folhas longas e folíolos caídos (jerivá), como a que aparece atrás do portão do Paquetá.
    m = Malha()
    sorte = random.Random(7)
    m.torno([(0, .30), (.4, .23), (3, .19), (6, .18), (8.2, .17), (8.7, .24), (9.3, .14)], "#8d8273", lados=10, variar=.08)
    for i in range(19):
        a = i * math.tau * .382 + sorte.uniform(-.1, .1)
        alto, comp = 1.0 - .055 * i, sorte.uniform(3.3, 4.0)
        u, w = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        q = lambda t: np.array([0, 0, 9.0]) + u * comp * (t - .12 * t * t) + np.array([0, 0, 1]) * ((1.5 + 1.7 * alto) * t - (2.5 + .6 * (1 - alto)) * t * t)
        for k in range(9):
            p0, p1 = q(k / 9), q((k + 1) / 9)
            m.quad(p0 - w * .045, p1 - w * .035, p1 + w * .035, p0 + w * .045, "#7d8a4a")
        tom = sorte.choice(["#46683a", "#53773f", "#3b5a31", "#5f8347"])
        for k in range(4, 40):
            t = k / 40
            p = q(t); l = 1.05 * math.sin(math.pi * (.13 + .80 * t)) ** .7
            for s in (-1, 1):
                j = sorte.uniform(.75, 1.1)
                meio, fim = p + w * s * l * .45 * j + u * .10 + [0, 0, .03], p + w * s * l * .72 * j + u * .20 - np.array([0, 0, l * .72 * j])
                e = u * .045
                m.tri([p - e, meio - e, fim, meio + e, p + e], tom, .78 + .22 * alto * (1 if k % 2 else .86))
    for k in range(3):
        m.folhas((.35 * math.cos(k * 2.1), .35 * math.sin(k * 2.1), 8.2), (.16, .16, .55), 40, .09, ["#c58a34", "#d6a04a"], 40 + k)
    m.salvar("palmeira")
    m = Malha()
    m.torno([(0, .11), (.05, .11), (.07, .06), (.2, .105), (.34, .06), (.5, .045), (.56, .08), (.62, .1)], "#ece5d5", lados=8); m.salvar("balaustre")


def tronco(m, a, b, r0, r1, cor, lados=7):
    a, b = np.array(a, float), np.array(b, float)
    e = b - a; e /= np.linalg.norm(e)
    s = np.cross(e, [0, 0, 1.] if abs(e[2]) < .9 else [1., 0, 0]); s /= np.linalg.norm(s); t = np.cross(e, s)
    P = [[a + (s * math.cos(q) + t * math.sin(q)) * r0, b + (s * math.cos(q) + t * math.sin(q)) * r1] for q in [-i * math.tau / lados for i in range(lados)]]
    m.grade(P, [[rgb(cor)] * 2] * lados, True)


def balaustrada(x0, x1, y, z, h=.95, cor="#ece5d5", pilar=4.0):
    """Balaustrada reta ao longo de X, com pilaretes."""
    bloco(x0, x1, y - .16, y + .16, z, z + .14, cor); bloco(x0, x1, y - .17, y + .17, z + h - .16, z + h, cor)
    n = max(1, round((x1 - x0) / pilar))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; bloco(x - .22, x + .22, y - .2, y + .2, z, z + h + .04, cor)
        if i < n:
            q = max(1, int((x1 - x0) / n / .34))
            for k in range(1, q):
                malha("balaustre", x + (x1 - x0) / n * k / q, y, z + .14, 0, (h - .3) / .62, somente_perto=True)


# ---------------------------------------------------------------- Santa Casa
CREME, CLARO, SOMBRA, BEIRAL = "#e2dbc9", "#efe9da", "#c4bba7", "#a58f74"
PORAO, ANDAR, ALA_H = 1.6, 3.7, 14.0
TELHA = "#b0502f"


def fachada_sc(a, b, z0, andares, alt, vaos, tex="sc_vao", quadro=4, detalhe=True):
    """Pano de janelas, um andar por vez, começando em vãos sorteados."""
    g = random.Random(repr((a, b, z0)))
    for k in range(andares):
        s = g.randrange(quadro) / quadro
        painel(a, b, z0 + k * alt, z0 + (k + 1) * alt, tex, s + vaos / quadro, 1, u0=s)
    if detalhe and tex == "sc_vao" and abs(a[1] - b[1]) < .01:
        # Peitoris e aparelhos de ar em relevo, nas fachadas da frente.
        sent = 1 if a[0] < b[0] else -1
        for k in range(andares):
            for i in range(vaos):
                x = a[0] + (b[0] - a[0]) * (i + .5) / vaos; z = z0 + k * alt
                bloco(x - .8, x + .8, a[1] + sent * .05, a[1] + sent * .24, z + alt * .21, z + alt * .235, CLARO, somente_perto=True)
                if g.random() < .62:
                    bloco(x - .38, x + .38, a[1] + sent * .05, a[1] + sent * .42, z + alt * .555, z + alt * .70, "#e8e6df", somente_perto=True)
                    bloco(x - .30, x + .22, a[1] + sent * .42, a[1] + sent * .44, z + alt * .58, z + alt * .68, "#8d8e8c", somente_perto=True)


def telhado_sc(x0, x1, y0, y1, z, h, recuo, aba=1.1):
    """Beiral largo de madeira clara, calha e telhado de quatro águas."""
    bloco(x0 - aba, x1 + aba, y0 - aba, y1 + aba, z, z + .16, "#d9cfba"); bloco(x0 - aba - .08, x1 + aba + .08, y0 - aba - .08, y1 + aba + .08, z + .16, z + .34, "#8b6f56")
    telhado(x0 - aba, x1 + aba, y0 - aba, y1 + aba, z + .34, z + .34 + h, recuo=recuo, tex="telha", cor=TELHA)


def bloco_sc(x0, x1, y0, y1, lados, topo=ALA_H, passo=3.3, telha=True):
    """Ala comum: porão baixo e três andares de janelas."""
    bloco(x0, x1, y0, y1, 0, topo, CREME); ret(x0, x1, y0, y1)
    bloco(x0 - .10, x1 + .10, y0 - .10, y1 + .10, 0, 1.0, SOMBRA); bloco(x0 - .09, x1 + .09, y0 - .09, y1 + .09, 2.62, 2.80, CLARO)
    alt = (topo - 2.8) / 3
    for lado in lados:
        a, b = {"f": ((x0, y1), (x1, y1)), "d": ((x1, y1), (x1, y0)), "t": ((x1, y0), (x0, y0)), "e": ((x0, y0), (x0, y1))}[lado]
        n = max(1, round(math.dist(a, b) / passo))
        fachada_sc(a, b, 2.8, 3, alt, n, detalhe=lado == "f")
        painel(a, b, .35, 2.6, "sc_par", n, 1)
        if lado == "f":
            for i in range(0, n + 1, 3):
                x = x0 + (x1 - x0) * i / n; x = min(max(x, x0 + .15), x1 - .15)
                ramo((x, y1 + .12, .2), (x, y1 + .12, topo - .5), .06, "#d3c9b4", 5, somente_perto=True); ramo((x, y1 + .12, topo - .5), (x, y1 + 1.0, topo + .1), .06, "#d3c9b4", 5, somente_perto=True)
    if telha:
        telhado_sc(x0, x1, y0, y1, topo, 3.1, min(x1 - x0, y1 - y0) / 2)


def santa_casa():
    TOPO, TORRE = 21.4, 22.2
    B = 6.4  # piso do primeiro andar de quartos, sobre o saguão
    # Corpo central recuado: saguão, três andares e a galeria de arcos.
    bloco(-15, 15, -8, 9.2, 0, TOPO, CREME); bloco(-15, 15, 9.2, 11, 0, 17.5, CREME); ret(-15, 15, -8, 11)
    fachada_sc((-11.55, 11), (11.55, 11), B, 3, ANDAR, 7)
    for s in (-1, 1):
        a, b = sorted((s * 11.55, s * 15)); painel((a, 11), (b, 11), B, 17.5, "sc_par", 1, 3); painel((a, 11), (b, 11), 17.5, TOPO, "sc_par", 1, 1)
        bloco(a, b, 9.2, 11, 17.5, TOPO, CREME)
        ramo((s * 11.7, 11.15, 5.6), (s * 11.7, 11.15, TOPO - .4), .07, "#d3c9b4", 6)
    # Galeria do último andar: parede funda escura, arcos vazados e balaústres.
    painel((-11.55, 9.2), (11.55, 9.2), 17.5, TOPO, "sc_vao", 7 / 4, 1, luz=.62)
    m = Malha()
    for i in range(7):
        c = -11.55 + 3.3 * (i + .5)
        contorno = [(c - 1.65, 17.5), (c - 1.05, 17.5)] + arco(c, 19.55, 1.05, 1.05, 180, 0, 14) + [(c + 1.05, 17.5), (c + 1.65, 17.5), (c + 1.65, TOPO), (c - 1.65, TOPO)]
        m.recorte(contorno, 10.62, 11, "#e2dbc9", "#cfc6b1")
        aro = arco(c, 19.55, 1.25, 1.25, 180, 0, 14) + arco(c, 19.55, 1.05, 1.05, 0, 180, 14); m.recorte(aro, 11, 11.09, "#f1ebdd")
        for s in (-1, 1):
            m.recorte([(c + s * 1.05, 17.5), (c + s * 1.25, 17.5), (c + s * 1.25, 19.55), (c + s * 1.05, 19.55)], 11, 11.09, "#f1ebdd")
    m.salvar("sc_arcos"); malha("sc_arcos")
    bloco(-11.55, 11.55, 9.2, 11, 17.42, 17.56, "#cfc6b1")
    bloco(-11.9, 11.9, 10.95, 11.55, 17.2, 17.5, CLARO)
    for i in range(24):  # mísulas sob a sacada dos arcos
        x = -11.5 + i; bloco(x - .12, x + .12, 11, 11.45, 16.95, 17.2, CLARO, somente_perto=True)
    for i in range(7):
        c = -11.55 + 3.3 * (i + .5); balaustrada(c - 1.0, c + 1.0, 10.85, 17.55, .85, pilar=9)
    telhado_sc(-15, 15, -8, 11, TOPO, 2.6, 8)
    # Torres laterais, à frente do corpo central.
    for s in (-1, 1):
        x0, x1 = sorted((s * 15, s * 27.6))
        bloco(x0, x1, -8, 15, 0, TORRE, CREME); ret(x0, x1, -8, 15)
        alt = (17.9 - 2.8) / 4
        fachada_sc((x0, 15), (x1, 15), 2.8, 4, alt, 3); fachada_sc((x0, 15), (x1, 15), 18.25, 1, TORRE - 18.25, 3)
        a, b = ((x1, 15), (x1, 8)) if s > 0 else ((x0, 8), (x0, 15)); fachada_sc(a, b, 14.4, 2, 3.8, 2)
        fachada_sc((x1, -8), (x0, -8), 2.8, 5, 3.85, 4, detalhe=False)
        painel((x0, 15), (x1, 15), .35, 2.6, "sc_par", 3, 1)
        for z, h, e in ((1.0, .0, 0), (2.62, .18, .1), (17.75, .22, .28), (18.02, .14, .16)):
            if h:
                bloco(x0 - e, x1 + e, -8 - e, 15 + e, z, z + h, CLARO)
        bloco(x0 - .12, x1 + .12, -8.12, 15.12, 0, 1.0, SOMBRA)
        for i in range(3):  # medalhões rasos acima da quarta fila
            c = x0 + 4.2 * (i + .5); bloco(c - .55, c + .55, 15, 15.09, 17.15, 17.55, CLARO, somente_perto=True)
        for x in (x0 + 4.2, x1 - 4.2):
            ramo((x, 15.12, .3), (x, 15.12, TORRE - .6), .065, "#d3c9b4", 6); ramo((x, 15.12, TORRE - .6), (x, 16, TORRE + .1), .065, "#d3c9b4", 6)
        telhado_sc(x0, x1, -8, 15, TORRE, 3.0, 6.3, 1.4)
    # Saguão: pano liso, porta alta entre pilastras rasas, janelas com grade de ferro.
    bloco(-15, 15, 11, 14.2, 0, B, CLARO); ret(-15, 15, 11, 14.2)
    bloco(-15, 15, 14.2, 14.3, 0, PORAO, "#d8cfbb"); bloco(-15, 15, 11, 14.75, B - .16, B + .12, "#f3eee2"); bloco(-15, 15, 14.2, 14.42, B - .5, B - .16, "#e6decc")
    balaustrada(-14.8, 14.8, 14.35, B + .12, 1.0, pilar=4.2)
    def abertura(x, w, z0, z1, tex="sc_grade", u=1):
        for e, s, c in ((.55, .10, "#f4efe4"), (.34, .17, "#ddd4c0"), (.18, .23, "#f4efe4")):
            for p, q, r, t in ((x - w / 2 - e, x - w / 2 - e + .17, z0, z1 + e), (x + w / 2 + e - .17, x + w / 2 + e, z0, z1 + e), (x - w / 2 - e, x + w / 2 + e, z1 + e - .17, z1 + e)):
                bloco(p, q, 14.2, 14.2 + s, r, t, c)
        painel((x - w / 2, 14.2), (x + w / 2, 14.2), z0, z1, tex, u, 1, off=.05)
    abertura(0, 2.7, PORAO, 5.3)
    for s in (-1, 1):
        for x in (3.9, 7.3):
            abertura(s * x, 1.5, 2.55, 5.05); bloco(s * x - 1.2, s * x + 1.2, 14.2, 14.55, 2.35, 2.5, "#f4efe4")
        for x in (10.7, 13.6):
            a, b = sorted((s * (x - 1.25), s * (x + 1.25))); painel((a, 14.2), (b, 14.2), 2.1, 5.7, "sc_vao", .25, 1)
    for x in (-13.9, -9.3, -4.6, 0, 4.6, 9.3, 13.9):
        ramo((x, 14.9, B), (x, 15.5, B + 8.6), .045, "#c9cccd", 6)  # mastros das bandeiras
    # Escadaria central com guarda-corpo que se abre embaixo.
    for i in range(9):
        z = PORAO * (9 - i) / 9; bloco(-4.6 - i * .05, 4.6 + i * .05, 14.2, 15.0 + i * .36, 0, z, "#cbbfa9" if i % 2 else "#d6cab4")
    for s in (-1, 1):
        bloco(s * 5.1 - .3, s * 5.1 + .3, 14.2, 15.3, 0, 2.6, CLARO); bloco(s * 5.4 - .3, s * 5.4 + .3, 15.3, 18.0, 0, 1.0, CLARO); bloco(s * 5.4 - .42, s * 5.4 + .42, 17.6, 18.4, 0, 1.5, CLARO)
        for k in range(8):
            malha("balaustre", s * 5.4, 15.5 + k * .27, 1.0, 0, 1.0, somente_perto=True)
        bloco(s * 5.4 - .2, s * 5.4 + .2, 15.3, 17.7, 1.62, 1.78, CLARO); a, b = sorted((s * 5, s * 14.8)); balaustrada(a, b, 14.95, PORAO, .95, pilar=4.8); bloco(a, b, 14.2, 15.2, 0, PORAO, "#d8cfbb")
    ramo((0, 15.0, 2.5), (0, 18.0, .95), .04, "#9ba0a2", 6); ramo((0, 18.0, 0), (0, 18.0, .95), .04, "#9ba0a2", 6); ramo((0, 15, 1.6), (0, 15, 2.5), .04, "#9ba0a2", 6)
    ret(-15, 15, 14.2, 15.2); ret(-5.8, 5.8, 15.2, 18.4)
    # Nome em letras de metal e a cruz.
    painel((-6.3, 11), (6.3, 11), 13.66, 14.62, "sc_nome", off=.16)
    bloco(1.55, 1.8, 11.1, 11.3, 9.9, 12.4, "#a9b4c4"); bloco(.95, 2.4, 11.1, 11.3, 11.45, 11.7, "#a9b4c4")
    # Casa de máquinas com beiral largo no topo.
    bloco(-7.5, 7.5, -5.5, 4.2, TOPO, 26.6, CREME); painel((-7.5, 4.2), (7.5, 4.2), 23.8, 26.4, "sc_par", 6, 1)
    telhado_sc(-7.5, 7.5, -5.5, 4.2, 26.6, 2.0, 4.8, 1.7)
    ramo((0, 0, 29), (0, 0, 33), .05, "#8f9293", 5)
    # Alas da frente e de trás, em H, como na vista aérea.
    for s in (-1, 1):
        a, b = sorted((s * 27.6, s * 93)); bloco_sc(a, b, -7, 8, "fdt" if s > 0 else "fet")
        # Varandas empilhadas na ponta de cada ala.
        for k in range(4):
            z = 2.7 + k * 3.72; p, q = sorted((s * 93, s * 95.6)); bloco(p, q, -4.5, 5.5, z, z + .2, CLARO)
            if k < 3:
                bloco(*sorted((s * 95.45, s * 95.55)), -4.5, 5.5, z + .9, z + 1.0, "#c9c0ad")
        for y in (-4.4, .5, 5.4):
            bloco(*sorted((s * 95.3, s * 95.6)), y - .15, y + .15, 0, ALA_H, CLARO)
        ret(*sorted((s * 93, s * 95.6)), -4.5, 5.5)
        a, b = sorted((s * 26, s * 40)); bloco_sc(a, b, -89, -7.2, "tde")
    bloco_sc(-93, 93, -59, -42.2, "fdte")
    bloco_sc(-7.5, 7.5, -42, -8.2, "de", 12.6)
    cilindro(-46, -66, 0, 27, 1.1, .8, "#9a5b45", 14)  # chaminé da lavanderia
    # Praça da frente: Cristo de bronze no pedestal, canteiros e guarita de telha.
    px, py = 6.2, 32
    m = Malha()
    m.loft([(0, 1.9, 1.9), (.25, 1.9, 1.9), (.25, 1.55, 1.55), (.7, 1.5, 1.5), (.8, 1.16, 1.16), (4.55, 1.10, 1.10), (4.62, 1.22, 1.22), (4.85, 1.5, 1.5), (4.95, 1.62, 1.62), (5.3, 1.62, 1.62), (5.36, 1.5, 1.5)], "#ddd3c1", chanfro=.06)
    m.torno([(5.3, 1.15), (5.5, 1.08), (5.72, .82), (5.86, .5)], "#d9d4c8", lados=16, variar=.07); m.salvar("sc_pedestal")
    malha("sc_pedestal", px, py); painel((px - 1.0, py + 1.13), (px + 1.0, py + 1.13), .95, 4.45, "sc_cristo", off=.03)
    malha("cristo", px, py, 5.72, 0, 1.18); ret(px - 1.9, px + 1.9, py - 1.9, py + 1.9)
    for i in range(20):  # auréola
        a, b = i * math.tau / 20, (i + 1) * math.tau / 20
        ramo((px + math.cos(a) * .33, py - .08, 8.62 + math.sin(a) * .33), (px + math.cos(b) * .33, py - .08, 8.62 + math.sin(b) * .33), .018, "#6d675c", 4, somente_perto=True)
    gx = -5.6
    bloco(gx - 2, gx + 2, 28.6, 31.2, 0, 2.2, "#cfc4ae"); bloco(gx - 1.5, gx + 1.5, 31.2, 31.26, .9, 2.0, "#31363a"); telhado(gx - 2.8, gx + 2.8, 27.7, 32.1, 2.2, 3.3, recuo=1.6, tex="telha", cor=TELHA); ret(gx - 2, gx + 2, 28.6, 31.2)
    def canteiro(x0, x1, y0, y1, plantas):
        bloco(x0, x1, y0, y1, 0, .22, "#cfc8ba"); bloco(x0 + .2, x1 - .2, y0 + .2, y1 - .2, .2, .27, "#5c7f43")
        for x, y, e, tipo in plantas:
            malha(tipo, x, y, .2, (x * 53) % 360, e)
            circ(x, y, 1.0 * e if tipo == "arbusto" else .3)
    canteiro(9.6, 21, 29, 37, [(11.5, 33.5, 1.5, "arbusto"), (14.4, 34.6, 1.7, "arbusto"), (17.4, 33.6, 1.5, "arbusto"), (19.4, 35, 1.2, "arbusto"), (17.5, 30.8, .95, "arvore_alameda")])
    canteiro(-12, -8.2, 28, 38, [(-10, 36, 1.2, "arbusto"), (-10.3, 33.2, 1.4, "arbusto"), (-10, 30, 1.0, "arvore_alameda")])
    for x0, x1 in ((-80, -27), (32, 100)):
        n = round((x1 - x0) / 10)
        bloco(x0, x1, 28, 36, 0, .2, "#cfc8ba"); bloco(x0 + .2, x1 - .2, 28.2, 35.8, .18, .24, "#5f8446")
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            t = "palmeira" if i % 2 else "arvore_alameda"; malha(t, x, 32, .2, i * 77 % 360, .82 if i % 2 else 1.15); circ(x, 32, .35)
            if all(abs(x + 4 - q) > 1.9 for q in (-58.8, -37.6, 41.7)):  # lugar das hermas e do cruzeiro (lugares_lote23.py)
                malha("arbusto", x + 4, 33.6, .2, i * 40 % 360, .8, somente_perto=True)
    ex = [[442, 1569], [452, 1579], [456, 1599], [460, 1549], [429, 1541], [390, 1529], [390, 1564], [378, 1563], [385, 1539], [375, 1535], [406, 1516], [392, 1510],
          [406, 1503], [416, 1495], [407, 1493], [398, 1491], [416, 1468], [408, 1482], [412, 1436], [426, 1433], [437, 1417], [419, 1412], [418, 1485]] + EXTRA_SC
    salvar("santa-casa-da-misericordia-de-santos", id_cartografia="17", titulo="Santa Casa da Misericórdia de Santos",
           centro=[456.2, 1512.9], giro_graus=-75.08, raio_visivel=560, raio_colisao=132, distancia_lod=190, excluir_pontos=ex,
           sem_arvores=[[0, 0, 34], [-60, 0, 36], [60, 0, 36], [0, 30, 24], [-60, -50, 36], [0, -50, 40], [60, -50, 36]],
           spawn={"pos_local": [0, 39], "park_local": [-6, 47], "foto_frente_local": [2, 44], "foto_frente_altura": 2.0, "foto_iso_local": [70, 95], "foto_iso_altura": 52})


# Contornos genéricos que ficam dentro dos volumes acima.
EXTRA_SC: list = [[442, 1569.2], [438.3, 1505.2], [407.2, 1493.4], [418, 1484.5], [389.9, 1529.2], [406.3, 1516.4], [390.2, 1564], [449.7, 1580.7], [459.5, 1548.7], [429.4, 1540.7],
                  [415.8, 1468.2], [408.2, 1482.2], [391.1, 1465.1], [406.3, 1503.5], [415.7, 1495.4], [426.2, 1432.5], [482.2, 1466.7], [436.9, 1417.2], [478.3, 1448.1]]


# ---------------------------------------------------------------- Ponte dos Práticos
INOX, BRANCO = "#b4babd", "#f1f1ee"


def corrimao(a, b, z=0.04, vidro=False, solido=True):
    """Guarda-corpo de aço inox com quatro barras."""
    n = max(1, round(math.dist(a, b) / 1.5))
    p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(n + 1):
        x, y = p(i / n); ramo((x, y, z), (x, y, z + 1.08), .035, INOX, 5, somente_perto=True)
    for h in (.35, .6, .84):
        ramo((*a, z + h), (*b, z + h), .018, INOX, 4, somente_perto=True)
    ramo((*a, z + 1.08), (*b, z + 1.08), .04, INOX, 5)
    if solido:
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1])); ret(x0 - .08, x1 + .08, y0 - .08, y1 + .08)


def mureta(a, b, z=0.0):
    """Mureta branca vazada em arcos, como as da orla de Santos."""
    m_l = math.dist(a, b); n = max(1, round(m_l / 1.1)); g = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i in range(n):
        t = (i + .5) / n; malha("mureta_arco", a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z, g, m_l / n / 1.1)
    parede_circ(a, b, .22)


def escuna():
    """Escuna de passeio atracada: casco branco e madeira, dois mastros, toldo e bandeirinhas."""
    m = Malha()
    L, secoes = 17.0, 22
    def meia(t):  # meia boca no convés
        return 2.3 * min(1, (1 - abs(2 * t - .92) ** 3.2)) if .0 < t < .98 else .06
    P, C = [], []
    perfil = [(0, -1.0), (.55, -.75), (.86, -.1), (1.0, .55), (1.03, .95), (1.0, 1.25)]
    for i in range(secoes + 1):
        t = i / secoes; b = max(.05, meia(max(.02, min(.985, t)))); tos = .9 * (2 * t - 1) ** 2 + (.8 * max(0, t - .75) * 3)
        x = -L / 2 + L * t
        linha = [(x + (1.4 * max(0, z) * max(0, t - .8)), -b * k, z + tos * max(0, z + .4) / 1.6) for k, z in perfil[::-1]] + [(x + (1.4 * max(0, z) * max(0, t - .8)), b * k, z + tos * max(0, z + .4) / 1.6) for k, z in perfil]
        cores = ["#7a4a2c", "#f2efe6", "#f2efe6", "#2f5d86", "#8c3b2f", "#7b352b"]
        P.append(linha); C.append([rgb(c) for c in cores + cores[::-1]])
    m.grade(P, C)
    for p, q in zip(P, P[1:]):  # convés
        m.quad(np.array(p[0]) - [0, 0, .3], np.array(q[0]) - [0, 0, .3], np.array(q[-1]) - [0, 0, .3], np.array(p[-1]) - [0, 0, .3], "#a97c52", .95)
    m.loft([(1.1, 2.6, 1.3), (2.9, 2.5, 1.2), (3.0, 2.8, 1.5), (3.1, 2.8, 1.5)], "#eee9dc", -4.2, 0)
    for x in np.arange(-6.2, -2.1, .85):
        for s in (-1, 1):
            m.quad((x - .28, s * 1.29, 1.9), (x + .28, s * 1.29, 1.9), (x + .28, s * 1.27, 2.5), (x - .28, s * 1.27, 2.5), "#2b4452")
    m.quad((-1.2, -1.9, 3.1), (4.6, -1.9, 3.1), (4.6, 0, 3.55), (-1.2, 0, 3.55), "#2a5c9a"); m.quad((4.6, 1.9, 3.1), (-1.2, 1.9, 3.1), (-1.2, 0, 3.55), (4.6, 0, 3.55), "#326bb0")
    for x in (-1.1, 1.7, 4.5):
        for s in (-1, 1):
            tronco(m, (x, s * 1.85, 1.0), (x, s * 1.85, 3.1), .04, .04, "#ddd8ca", 5)
    for x, h in ((3.2, 12.2), (-2.4, 10.8)):
        tronco(m, (x, 0, 1), (x - .3, 0, h), .15, .06, "#8f5f38", 8); tronco(m, (x, 0, 3.9), (x - 3.9, 0, 4.2), .07, .05, "#8f5f38", 6)
        tronco(m, (x - .1, 0, 4.05), (x - 3.8, 0, 4.3), .17, .12, "#e7dfcc", 7)
        for s in (-1, 1):
            tronco(m, (x + .9, s * 2.1, 1.5), (x - .25, 0, h * .9), .015, .015, "#4c4840", 3); tronco(m, (x - .9, s * 2.1, 1.5), (x - .25, 0, h * .9), .015, .015, "#4c4840", 3)
    tronco(m, (8.4, 0, 2.9), (12.2, 0, 4.1), .13, .05, "#8f5f38", 7); tronco(m, (12.1, 0, 4.1), (2.9, 0, 12), .014, .014, "#4c4840", 3); tronco(m, (2.9, 0, 12), (-2.7, 0, 10.6), .014, .014, "#4c4840", 3)
    for k in range(26):
        t = (k + .5) / 26; p = np.array([12.1, 0, 4.1]) * (1 - t) + np.array([2.9, 0, 12]) * t - np.array([0, 0, .5 * math.sin(math.pi * t)])
        m.tri([p, p + [-.24, 0, .2], p + [.02, .0, -.34]], ["#e0483c", "#f2c94c", "#3f8fd0", "#f4f4f0", "#4caf6a"][k % 5], 1)
    m.salvar("escuna")


def praticos():
    escuna()
    m = Malha()  # módulo de mureta com arco duplo
    m.recorte([(-.55, 0), (.55, 0), (.55, .16), (.42, .16)] + arco(.0, .16, .42, .40, 0, 180, 10) + [(-.55, .16)], -.09, .09, "#f0efea")
    m.recorte([(-.55, .16), (-.42, .16)] + arco(0, .16, .42, .40, 180, 0, 10) + [(.42, .16), (.55, .16), (.55, .66), (-.55, .66)], -.09, .09, "#f0efea")
    m.loft([(.66, .55, .15), (.80, .55, .15)], "#f8f7f2"); m.salvar("mureta_arco")
    m = Malha()  # poste de LED branco e baixo
    m.torno([(0, .11), (.08, .11), (.1, .055), (3.0, .045)], "#eceff0", lados=8); m.loft([(2.98, .5, .10), (3.06, .5, .10)], "#e6eaeb", .38); m.quad((.1, .09, 2.975), (.8, .09, 2.975), (.8, -.09, 2.975), (.1, -.09, 2.975), "#fff8dc", 1.1); m.salvar("poste_led")
    m = Malha()  # mesa com quatro bancos do café
    m.torno([(0, .24), (.03, .24), (.05, .04), (.70, .04), (.72, .40), (.76, .40)], "#b98449", lados=12)
    for k in range(4):
        a = k * math.pi / 2 + .5; m.torno([(0, .15), (.42, .15), (.44, .19), (.48, .19)], "#8a5c34", math.cos(a) * .8, math.sin(a) * .8, 8)
    m.salvar("mesa_cafe")
    MAR = -2.8
    # Terrapleno de pedra que avança do calçadão, com a mureta branca em volta.
    curva = [(-9.2, -29.5), (-9.2, -21.5)] + [(-9.2 + 5.4 * (1 - math.cos(t)), -21.5 + 6.2 * math.sin(t)) for t in np.linspace(.25, math.pi / 2, 6)]
    base = curva + [(-x, y) for x, y in curva[::-1]]
    prisma(base[::-1], MAR, .03, "#d6d2c8", "concreto_mar", escala=5)
    for a, b in list(zip(curva[1:], curva[2:])) + [((-x, y), (-u, w)) for (x, y), (u, w) in zip(curva[1:], curva[2:])]:
        mureta(a, b, .03)
    for s in (-1, 1):
        mureta((s * 9.1, -27.8), (s * 9.1, -21.5), .03)
    # Duas torres brancas e o pano central com a foto dos veleiros, voltados para a rua.
    YF = -27.6
    for s in (-1, 1):
        x0, x1 = sorted((s * 2.55, s * 5.95))
        bloco(x0, x1, YF, -21.6, 0, 8.5, BRANCO, luz_frente=.93); ret(x0, x1, YF, -21.6)
        bloco(x0 - .03, x1 + .03, YF - .03, -21.57, 8.42, 8.52, "#d9dad6"); bloco(x0 + .25, x1 - .25, YF + .25, -21.85, 8.5, 8.53, "#a9aaa6")
        for i in range(6):  # brises
            z = 4.45 + i * .27; bloco(x0 + .35, x1 - .35, YF - .07, YF, z, z + .15, "#fbfbf9"); bloco(x0 + .35, x1 - .35, YF - .02, YF, z + .15, z + .27, "#a7adb0")
        painel((x1 - .5, YF), (x0 + .5, YF), 2.2, 4.2, "pratico_traco", off=.03, luz=.86, u0=0 if s < 0 else 1, u=1 if s < 0 else 0)
        for k in range(4):  # frestas verticais na lateral para o mar
            y = -26.2 + k * 1.15; bloco(*sorted((s * 5.95, s * 5.98)), y, y + .42, 5.0, 7.4, "#30383c"); k in (0, 3) and bloco(*sorted((s * 5.95, s * 5.98)), y, y + .42, 1.6, 3.8, "#30383c")
        for k in range(1, 9):  # juntas do porcelanato
            bloco(x0 - .004, x1 + .004, YF - .012, YF, k * .95, k * .95 + .015, "#d3d5d2", somente_perto=True)
        # Vaso com folhagem ao pé de cada torre.
        cilindro(s * 3.2, YF - .55, .03, .75, .26, .36, "#6f6b64", 10); malha("arbusto", s * 3.2, YF - .55, .65, 40, .48); circ(s * 3.2, YF - .55, .4)
    cilindro(-4.2, -24, 8.5, 9.3, .5, .5, "#d5d6d2", 12); bloco(3.6, 4.8, -24.6, -23.6, 8.5, 9.1, "#c9cac6")
    bloco(-2.55, 2.55, YF + .5, -21.6, 2.75, 6.3, BRANCO); painel((2.4, YF + .5), (-2.4, YF + .5), 3.75, 5.85, "pratico_vela", off=.05, luz=.92); painel((2.45, YF + .5), (-2.45, YF + .5), 2.82, 3.7, "pratico_nome", off=.05, luz=.87)
    bloco(-2.55, 2.55, YF + .1, YF + .55, 2.62, 2.78, "#dfe0dc")
    # Saguão: bilheterias, bancos e o corredor livre até o mar.
    bloco(-5.9, 5.9, -21.6, -16.6, 3.95, 4.2, BRANCO)
    for s in (-1, 1):
        x = s * 5.7; bloco(*sorted((x, x - s * .12)), -21.6, -16.6, 0, 3.95, "#39434a"); ret(*sorted((x, x - s * .12)), -21.6, -16.6)
        for y in np.arange(-21.6, -16.5, 1.25):
            bloco(*sorted((x + s * .05, x - s * .17)), y - .04, y + .04, 0, 3.95, "#1d2327")
        bloco(*sorted((s * 3.3, s * 5.6)), -16.75, -16.6, 0, 3.95, "#39434a"); ret(*sorted((s * 3.3, s * 5.6)), -16.75, -16.6)
        bloco(*sorted((s * 3.6, s * 5.4)), -20.8, -20.0, 0, 1.05, "#e8e4da"); ret(*sorted((s * 3.6, s * 5.4)), -20.8, -20.0)
        painel((-2.55, -21.7) if s < 0 else (2.55, YF + .6), (-2.55, YF + .6) if s < 0 else (2.55, -21.7), .4, 2.6, "pratico_mar", off=.03 if s < 0 else .03)
    # Passarela em dois níveis: embaixo vidro escuro, em cima o mirante do café.
    bloco(-3.6, 3.6, -18, 14.2, -.6, .03, "#d3cfc5"); pecas.append({"tipo": "piso", "x0": -3.55, "x1": 3.55, "y0": -29, "y1": 8, "z": .05, "tex": "laje_mar", "escala_uv": 4})
    for s in (-1, 1):
        bloco(*sorted((s * 3.42, s * 3.3)), -16.6, 5.6, .25, 3.75, "#2d2622"); ret(*sorted((s * 3.45, s * 3.25)), -16.6, 5.6)
        bloco(*sorted((s * 3.5, s * 3.2)), -16.6, 5.6, .03, .27, "#dedbd2")
        for y in np.arange(-16.6, 5.7, 1.85):
            bloco(*sorted((s * 3.47, s * 3.25)), y - .04, y + .04, .25, 3.75, "#6d655c", somente_perto=True)
        for y in (-16.4, -9, -1.6, 5.8, 13.4):
            bloco(*sorted((s * 3.65, s * 3.2)), y - .22, y + .22, -.2, 4.2, BRANCO); ret(*sorted((s * 3.65, s * 3.2)), y - .22, y + .22)
        bloco(*sorted((s * 2.3, s * 2.85)), -14, 4, .03, .48, "#cdc8bd"); ret(*sorted((s * 2.3, s * 2.85)), -14, 4)
        corrimao((s * 3.55, -21.4), (s * 3.55, 14), 4.48, solido=False)
    bloco(-3.75, 3.75, -21.6, 14.2, 4.2, 4.46, BRANCO); bloco(-3.8, 3.8, -21.6, 14.25, 4.12, 4.26, "#dadbd7")
    corrimao((-3.55, 14.05), (3.55, 14.05), 4.48, solido=False)
    # Café envidraçado e pergolado de madeira sobre pórticos brancos.
    bloco(-2.9, 2.9, -20.6, -13.2, 4.46, 7.15, "#3a454b"); bloco(-3.3, 3.3, -21.5, -12.4, 7.15, 7.4, BRANCO)
    for y in np.arange(-20.6, -13.1, 1.48):
        bloco(-2.94, 2.94, y - .05, y + .05, 4.46, 7.15, "#eceeec")
    bloco(-2.95, 2.95, -20.6, -13.2, 4.46, 4.9, BRANCO)
    for y in (-11.2, -6.2, -1.2, 3.8):
        for s in (-1, 1):
            bloco(s * 2.9 - .16, s * 2.9 + .16, y - .16, y + .16, 4.46, 7.25, BRANCO)
        bloco(-3.2, 3.2, y - .1, y + .1, 7.1, 7.3, "#a8713f")
    for s in (-1, 1):
        bloco(s * 2.9 - .09, s * 2.9 + .09, -11.8, 4.4, 7.28, 7.46, "#9a6638")
    for i in range(33):
        y = -11.7 + i * .5; bloco(-3.5, 3.5, y - .05, y + .05, 7.45, 7.62, "#b57c47", somente_perto=True)
    bloco(-3.45, 3.45, -11.8, 4.4, 7.62, 7.68, "#6b3d31")
    for x, y in ((-1.5, -9.6), (1.6, -8.4), (-1.6, -4.6), (1.5, -3.4), (-1.5, .8), (1.6, 2)):
        malha("mesa_cafe", x, y, 4.46, somente_perto=True)
    for x, y in ((0, 9.4), (0, 12.2)):
        bloco(x - 1.6, x + 1.6, y - .25, y + .25, 4.46, 4.9, "#d0ccc2")
    # Os dois píeres em T, de placas de concreto sobre estacas.
    X0, X1 = -30, 30
    bloco(X0, X1, 8, 14, -.42, .03, "#c6c1b4"); pecas.append({"tipo": "piso", "x0": X0, "x1": X1, "y0": 8, "y1": 14, "z": .045, "tex": "laje_mar", "escala_uv": 4})
    for y in (8.6, 13.4):
        bloco(X0, X1, y - .25, y + .25, -.85, -.42, "#a8a294")
    for x in range(X0 + 1, X1, 4):
        bloco(x - .25, x + .25, 8, 14, -.8, -.42, "#aaa496")
        for y in (8.7, 13.3):
            cilindro(x, y, MAR, -.4, .32, .32, "#8e8778", 8); cilindro(x, y, MAR, -1.35, .36, .35, "#4c4a3e", 8)
    for x in (-2.8, 2.8):
        for y in range(-14, 8, 4):
            cilindro(x, y, MAR, -.5, .34, .34, "#8e8778", 8); cilindro(x, y, MAR, -1.35, .38, .37, "#4c4a3e", 8)
    for s in (-1, 1):
        corrimao((s * 3.6, 8.1), (s * 29.9, 8.1)); corrimao((s * 29.9, 8.1), (s * 29.9, 13.9))
        for a, b in ((3.6, 12), (14.4, 21), (23.4, 29.9)):  # aberturas para o embarque
            corrimao((s * a, 13.9), (s * b, 13.9))
        ret(*sorted((s * 3.6, s * 29.9)), 13.85, 14)
        for x in (6, 13.2, 20, 27):
            malha("poste_led", s * x, 8.5, .03, 90); circ(s * x, 8.5, .1)
            bloco(s * x - .22, s * x + .22, 13.55, 13.72, .05, .2, "#aeb3b5"); bloco(s * x - .06, s * x + .06, 13.58, 13.69, .04, .14, "#8f9496")
        for x in (9.6, 23.6):
            bloco(s * x - 1.3, s * x + 1.3, 8.5, 9.0, .03, .47, "#cfcabf"); ret(s * x - 1.3, s * x + 1.3, 8.5, 9.0)
    ret(-3.6, 3.6, 13.95, 14.2)
    # Píer flutuante acessível com passarela articulada.
    bloco(-24, -14, 17.0, 19.6, -2.05, -1.55, "#d7d9d6"); bloco(-24.1, -13.9, 16.9, 19.7, -2.2, -2.0, "#2f3437")
    for x in (-24.4, -13.6):
        cilindro(x, 18.3, MAR, 1.2, .18, .18, "#e3e5e3", 8)
    m = Malha(); m.quad((-22.2, 14, .02), (-22.2, 15.3, .02), (-15.5, 17.3, -1.5), (-15.5, 16.2, -1.5), "#aab0b2"); m.quad((-15.5, 16.2, -1.5), (-15.5, 17.3, -1.5), (-22.2, 15.3, .02), (-22.2, 14, .02), "#8d9395"); m.salvar("rampa_pier"); malha("rampa_pier")
    ramo((-22.2, 15.3, 1.0), (-15.5, 17.3, -.5), .04, INOX, 5)
    malha("escuna", 17, 17.4, -1.95, 4)
    # Bicicletários e bicicletas junto da rua.
    for i in range(6):
        x = 6.9 + i * .8
        for a, b in (((x, -31.6, .02), (x, -31.6, .8)), ((x, -31.6, .8), (x, -30.8, .8)), ((x, -30.8, .8), (x, -30.8, .02))):
            ramo(a, b, .03, INOX, 5, somente_perto=True)
        if i in (0, 1, 3, 4):
            c = ["#b5342b", "#2b2d30", "", "#2f6f9f", "#d8d8d4"][i]; u = x + .25
            for y in (-31.75, -30.65):
                for k in range(12):
                    a, b = k * math.tau / 12, (k + 1) * math.tau / 12
                    ramo((u, y + .32 * math.cos(a), .36 + .32 * math.sin(a)), (u, y + .32 * math.cos(b), .36 + .32 * math.sin(b)), .018, "#1c1d1f", 4, somente_perto=True)
            for a, b in (((u, -31.75, .36), (u, -31.3, .85)), ((u, -31.3, .85), (u, -30.75, .85)), ((u, -31.2, .34), (u, -30.75, .85)), ((u, -31.2, .34), (u, -31.35, .98)), ((u, -30.65, .36), (u, -30.8, 1.02)), ((u - .25, -30.85, 1.02), (u + .25, -30.85, 1.02)), ((u, -31.75, .36), (u, -31.2, .34))):
                ramo(a, b, .022, c, 5, somente_perto=True)
    ret(6.7, 11.4, -32, -30.4)
    bloco(-7.8, -7.4, -30.2, -29.6, 0, 2.3, "#d9dcdb"); circ(-7.6, -29.9, .35)
    salvar("ponte-dos-praticos", id_cartografia="78", titulo="Ponte dos Práticos", centro=[3804.7, 6752.5], giro_graus=-7.0,
           raio_visivel=520, raio_colisao=46, distancia_lod=150, excluir_pontos=[], sem_arvores=[[0, -31, 9]],
           pisos_sobre_agua=[[0, -23, 18, 14], [0, -2, 7.2, 33], [0, 11, 60, 6]],
           spawn={"pos_local": [0, -33], "park_local": [-9, -46], "foto_frente_local": [-3, -42], "foto_frente_altura": 1.7, "foto_iso_local": [34, -48], "foto_iso_altura": 20})


# ---------------------------------------------------------------- Cemitério do Paquetá
AZUL, AZULC, ANIL, ANIL2 = "#9fd0e8", "#bfe2f1", "#26458f", "#1b3270"


def voluta(m, x, z, r, sx, y0, y1, cor, cor2, voltas=1.35):
    """Caracol em relevo: espiral de seção chata."""
    pts, n = [], 22
    for i in range(n + 1):
        t = i / n; a = math.pi * .5 + t * voltas * math.tau; k = r * (1 - .78 * t); pts.append((x + sx * math.cos(a) * k, z + math.sin(a) * k, r * (.22 - .12 * t)))
    for (a, b, e), (c, d, f) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b) or 1; nx, nz = -(d - b) / L, (c - a) / L
        m.recorte([(a - nx * e, b - nz * e), (c - nx * f, d - nz * f), (c + nx * f, d + nz * f), (a + nx * e, b + nz * e)], y0, y1, cor)
    m.recorte([(x + math.cos(k * math.tau / 14) * r * .9, z + math.sin(k * math.tau / 14) * r * .9) for k in range(14)], y0, y0 + (y1 - y0) * .55, cor2)


def torre_portao():
    """Torre do portão: corpo chanfrado, óculo, cornija e lanternim de volutas com nicho e cruz."""
    m = Malha()
    m.loft([(0, 1.52, 1.40), (.62, 1.52, 1.40), (.66, 1.42, 1.30)], "#94c7e1", chanfro=.36)
    m.loft([(.66, 1.32, 1.22), (2.4, 1.30, 1.20, "#a3d3ea"), (4.7, 1.27, 1.17), (5.62, 1.26, 1.16)], AZUL, chanfro=.40)
    m.loft([(5.05, 1.31, 1.21), (5.13, 1.31, 1.21)], AZULC, chanfro=.40)
    m.loft([(5.62, 1.32, 1.22), (5.74, 1.42, 1.32), (5.84, 1.42, 1.32), (5.90, 1.5, 1.4)], AZULC, chanfro=.40)
    m.loft([(5.90, 1.46, 1.36), (6.02, 1.62, 1.52), (6.16, 1.66, 1.56), (6.24, 1.56, 1.46), (6.36, 1.50, 1.40), (6.46, 1.56, 1.46), (6.56, 1.44, 1.34)], ANIL, chanfro=.40)
    # Lanternim que se estreita, com o nicho em mosaico.
    m.loft([(6.56, .98, .92), (7.2, .90, .84), (8.12, .78, .72)], AZUL, chanfro=.30)
    # Capelo ondulado, com as pontas levantadas.
    m.loft([(8.12, .84, .78), (8.22, 1.10, 1.04), (8.32, 1.14, 1.08), (8.40, .96, .90), (8.58, .62, .58), (8.74, .40, .38), (8.80, .44, .42), (8.90, .42, .40), (9.02, .26, .25), (9.10, .14, .14)], ANIL2, chanfro=.34)
    for s in (-1, 1):
        for face in (0, 1):
            g = Malha()
            # Grande caracol canelado apoiado na cornija, e a voluta menor que sobe até o capelo.
            curva = [(.0, 0), (.62, 0)] + arco(.42, .40, .40, .40, -60, 100, 9) + [(.16, 1.0), (.10, 1.36), (.0, 1.5)]
            g.recorte(curva, -.17, .17, ANIL, ANIL2); voluta(g, .40, .40, .33, 1, -.24, .24, ANIL, ANIL2)
            for k in range(5):
                a = math.radians(100 + 34 * k); tronco(g, (.36 + .1 * math.cos(a), .0, .42 + .1 * math.sin(a)), (.36 + .42 * math.cos(a), .0, .42 + .42 * math.sin(a)), .05, .085, ANIL, 5)
            g.recorte(arco(.16, 1.45, .2, .16, 0, 360, 10)[:-1], -.2, .2, ANIL2)
            ang = (0 if s > 0 else math.pi) if face == 0 else (s * math.pi / 2)
            for i in range(0, len(g.f), 3):
                p = []
                for q in g.f[i:i + 3]:
                    a, b, z = g.v[q]; r = a + (.84 if face == 0 else .78)
                    p.append((r * math.cos(ang) - b * math.sin(ang), r * math.sin(ang) + b * math.cos(ang), z + 6.56))
                if face == 1 and s > 0:
                    continue  # a frente fica livre para o nicho
                j = len(m.v); m.v += p; m.c += [g.c[q] for q in g.f[i:i + 3]]; m.f += [j, j + 1, j + 2]
        # Volutas diagonais que emolduram o nicho.
        m.recorte([(s * .62, 6.56), (s * 1.02, 6.56), (s * 1.10, 6.86), (s * .96, 7.16), (s * .74, 7.36), (s * .66, 7.9), (s * .80, 8.12), (s * .54, 8.12), (s * .52, 7.5), (s * .60, 7.1)], .62, 1.02, ANIL, ANIL2)
        voluta(m, s * .86, 6.92, .25, s, .98, 1.10, "#2f529f", ANIL2); voluta(m, s * .70, 7.98, .13, s, .98, 1.08, "#2f529f", ANIL2)
        # Pontas do capelo.
        voluta(m, s * 1.02, 8.34, .15, s, .72, 1.10, ANIL, ANIL2, 1.0)
        # Consolos enrolados ao pé da torre.
        c = [(s * 1.18, .62), (s * 1.62, .62), (s * 1.62, .82), (s * 1.50, 1.0), (s * 1.34, 1.3), (s * 1.30, 1.72), (s * 1.42, 1.86), (s * 1.18, 1.92)]
        m.recorte(c, .55, 1.12, "#aedaed", AZULC); voluta(m, s * 1.45, .86, .19, s, 1.10, 1.2, AZULC, "#8fc3de", 1.2); voluta(m, s * 1.33, 1.78, .1, s, 1.10, 1.18, AZULC, "#8fc3de", 1.0)
        for k in range(3):
            m.recorte([(s * (1.22 + .08 * k), 1.0), (s * (1.25 + .08 * k), 1.0), (s * (1.24 + .03 * k), 1.72), (s * (1.21 + .03 * k), 1.72)], 1.12, 1.16, AZULC)
    m.recorte([(-.5, 8.0), (0, 7.86), (.5, 8.0), (.62, 8.2), (-.62, 8.2)], .80, 1.06, ANIL2)
    # Concha sobre o nicho.
    for k in range(7):
        a = math.radians(20 + 23.3 * k); tronco(m, (0, .80, 7.62), (.30 * math.cos(a), .82, 7.62 + .30 * math.sin(a)), .02, .045, "#8fc6e0", 4)
    # Óculo oval com moldura de quatro pontas e veneziana.
    for rx, rz, y, c in ((.52, .68, 1.27, AZULC), (.45, .60, 1.33, "#8dc1dc"), (.36, .50, 1.345, "#2d3237")):
        q = [(x * (1 + .07 * max(0, math.cos(4 * math.radians(i * 15)))), 4.42 + (z - 4.42) * (1 + .07 * max(0, math.cos(4 * math.radians(i * 15))))) for i, (x, z) in enumerate(arco(0, 4.42, rx, rz, 0, 360, 24)[:-1])]
        m.recorte(q, 1.0, y, c)
    for k in range(6):
        z = 4.06 + k * .135; w = .33 * math.sqrt(max(.1, 1 - ((z - 4.42) / .5) ** 2)); m.quad((-w, 1.40, z), (-w, 1.36, z + .085), (w, 1.36, z + .085), (w, 1.40, z), "#6d6a64")
    # Cruz de braços abertos.
    cz = [(-.055, 9.05), (.055, 9.05), (.05, 9.62), (.23, 9.60), (.30, 9.56), (.30, 9.78), (.23, 9.74), (.05, 9.72), (.06, 9.92), (.11, 9.99), (-.11, 9.99), (-.06, 9.92), (-.05, 9.72), (-.23, 9.74), (-.30, 9.78), (-.30, 9.56), (-.23, 9.60), (-.05, 9.62)]
    m.recorte(cz, -.05, .05, "#8fd0e8"); m.salvar("pq_torre")


def portao(y):
    torre_portao()
    for s in (-1, 1):
        x = s * 5.15; malha("pq_torre", x, y); painel((x - .24, y + .84), (x + .24, y + .84), 6.72, 7.74, "paqueta_nicho", off=.03); ret(x - 1.55, x + 1.55, y - 1.4, y + 1.45)
    m = Malha()
    # Pano central com o vão em arco abatido de cantos recortados.
    vao = [(1.50, 0), (1.50, 3.02), (1.34, 3.10)] + arco(0, 3.02, 1.30, .78, 12, 168, 16) + [(-1.34, 3.10), (-1.50, 3.02), (-1.50, 0)]
    m.recorte([(-4.0, 0), (-4.0, 5.3), (4.0, 5.3), (4.0, 0)] + vao, -.34, .34, AZUL)
    fora = [(1.86, .42), (1.86, 3.36), (1.52, 3.40)] + arco(0, 3.10, 1.50, 1.04, 18, 162, 16) + [(-1.52, 3.40), (-1.86, 3.36), (-1.86, .42)]
    dentro = [(1.50, .42), (1.50, 3.02), (1.34, 3.10)] + arco(0, 3.02, 1.30, .78, 12, 168, 16) + [(-1.34, 3.10), (-1.50, 3.02), (-1.50, .42)]
    for i in range(len(fora) - 1):
        m.recorte([fora[i], fora[i + 1], dentro[i + 1], dentro[i]], .30, .50, "#23408a", ANIL2)
        k = lambda p, q: (p[0] * .55 + q[0] * .45, p[1] * .55 + q[1] * .45)
        m.recorte([fora[i], fora[i + 1], k(fora[i + 1], dentro[i + 1]), k(fora[i], dentro[i])], .50, .58, "#2e519f", ANIL)
    for s in (-1, 1):
        m.loft([(0, .34, .46), (.42, .34, .46)], "#94c7e1", s * 1.72, 0)
        m.loft([(0, .60, .12), (.40, .60, .12), (.44, .52, .08)], "#94c7e1", s * 3.3, .38)
        # Estípite: pé moldurado, fuste em escamas que se alarga, capitéis canelados.
        X, Y = s * 2.52, .52
        m.loft([(0, .46, .42), (.42, .46, .42), (.44, .40, .36)], "#94c7e1", X, Y)
        m.loft([(.42, .42, .36), (.62, .42, .36), (.64, .34, .30), (.78, .34, .30), (.84, .28, .24), (.98, .28, .24)], ANIL2, X, Y)
        perf = []
        for k in range(17):
            t = k / 16; z = .98 + 2.02 * t; w = .20 + .20 * math.sin(math.pi * .62 * t ** 1.15) + (.0 if t < .93 else -.03); perf += [(z, w, w * .82, "#27468f" if k % 2 else "#223f86")]
        m.loft(perf, ANIL, X, Y)
        for k in range(8):  # escamas em leque na frente do fuste
            t = (k + .6) / 9; z = 1.0 + 2.0 * t; w = .20 + .20 * math.sin(math.pi * .62 * t ** 1.15)
            for j in range(-1 - k % 2, 2):
                u = X + (j + .5 * (k % 2)) * w * .72
                m.recorte([(u - w * .32, z)] + arco(u, z, w * .32, .11, 180, 360, 5)[1:], Y + w * .82 - .02, Y + w * .82 + .02, "#31559f", ANIL2)
        m.loft([(3.02, .40, .34), (3.10, .42, .36), (3.24, .42, .36), (3.28, .36, .30)], ANIL2, X, Y)
        for z0, z1, w0, w1 in ((3.28, 3.92, .30, .37), (4.18, 4.86, .28, .36)):
            m.loft([(z0, w0, w0 * .8), (z0 + (z1 - z0) * .45, w0 + .06, w0 * .8 + .06), (z0 + (z1 - z0) * .55, w0, w0 * .8), (z1, w1, w1 * .82)], "#a9d8ec", X, Y)
            for j in range(5):
                u = X + (j - 2) * .13
                tronco(m, (u, Y + w0 * .8 + .03, z0 + .03), (u, Y + w0 * .8 + .08, z0 + (z1 - z0) * .42), .045, .06, AZULC, 6); tronco(m, (u, Y + w0 * .8 + .01, z0 + (z1 - z0) * .56), (u, Y + w1 * .82 + .02, z1), .04, .06, AZULC, 6)
        m.loft([(3.92, .43, .37), (4.18, .43, .37)], ANIL, X, Y)
        m.loft([(4.86, .40, .34), (4.98, .50, .44), (5.06, .54, .48), (5.12, .60, .54), (5.24, .64, .58), (5.30, .60, .54)], "#b3dcee", X, Y - .1)
        # Pináculo em urna.
        m.loft([(5.30, .40, .34), (5.42, .40, .34), (5.46, .28, .24), (5.60, .22, .20)], ANIL2, X, Y - .15)
        m.torno([(5.60, .11), (5.68, .09), (5.78, .20), (5.92, .27), (6.06, .23), (6.16, .11), (6.22, .10), (6.27, .13), (6.32, .08), (6.52, .045), (6.62, .075), (6.72, .01)], ANIL2, X, Y - .15, 14, gomos=7, fundo=.10)
        # Lampião de ferro.
        L = s * 3.55; tronco(m, (L, .34, 3.98), (L, .72, 4.02), .025, .02, "#3b3d3a", 5)
        m.torno([(3.22, .03), (3.30, .10), (3.34, .11), (3.84, .20), (3.86, .25), (3.92, .23), (4.04, .08), (4.10, .03)], "#5d6250", L, .74, 6)
        for k in range(6):
            a = k * math.tau / 6; b = a + math.tau / 6; m.quad(*[(L + math.cos(q) * r, .74 + math.sin(q) * r, z) for q, r, z in ((a + .12, .118, 3.38), (b - .12, .118, 3.38), (b - .12, .198, 3.80), (a + .12, .198, 3.80))], "#b9b48f")
    # Entablamento, faixa anil, chave do arco e frontão de volutas com quadrifólio.
    m.loft([(5.0, 4.02, .40), (5.06, 4.02, .44), (5.12, 4.02, .50), (5.24, 4.02, .54), (5.32, 4.02, .50)], "#b3dcee")
    m.recorte([(-2.1, 4.14), (2.1, 4.14), (2.1, 4.28), (-2.1, 4.28)], .30, .46, ANIL)
    m.recorte([(-.24, 3.62), (.24, 3.62), (.32, 3.92), (.24, 4.18), (.10, 4.28), (-.10, 4.28), (-.24, 4.18), (-.32, 3.92)], .30, .62, ANIL, ANIL2)
    for k in range(7):
        a = math.radians(-20 + 36.6 * k); tronco(m, (0, .60, 3.88), (.36 * math.cos(a), .58, 3.90 + .32 * math.sin(a)), .03, .055, "#31559f", 5)
    f = [(0, 6.62), (.20, 6.60), (.30, 6.44), (.52, 6.38), (.66, 6.18), (.70, 5.90), (.92, 5.70), (1.12, 5.66), (1.38, 5.62), (1.44, 5.44), (1.30, 5.32), (0, 5.32)]
    m.recorte(f + [(-a, b) for a, b in f[1:-1]][::-1], -.16, .28, ANIL, ANIL2)
    for s in (-1, 1):
        voluta(m, s * 1.22, 5.50, .17, s, .26, .38, "#2e519f", ANIL2); voluta(m, s * .72, 5.62, .24, s, .26, .40, "#2e519f", ANIL2); voluta(m, s * .44, 6.30, .15, -s, .26, .38, "#2e519f", ANIL2)
        for k in range(5):
            a = math.radians(-70 + 38 * k); tronco(m, (s * .42 * math.cos(a), .30, 5.95 + .46 * math.sin(a)), (s * .42 * math.cos(a + .5), .30, 5.95 + .46 * math.sin(a + .5)), .06, .06, "#31559f", 5)
    for a, b in ((0, .11), (.13, 0), (0, -.13), (-.13, 0)):
        m.recorte([(a + .13 * math.cos(k * math.tau / 10), 5.95 + b + .15 * math.sin(k * math.tau / 10)) for k in range(10)], .28, .345, AZULC)
    m.recorte([(-.22, 5.44), (.22, 5.44), (.24, 5.24), (.14, 5.05), (0, 4.98), (-.14, 5.05), (-.24, 5.24)], .50, .72, ANIL2); m.recorte([(.07 * math.cos(k * .785), 5.24 + .12 * math.sin(k * .785)) for k in range(8)], .72, .75, "#a9d8ec")
    cz = [(-.045, 6.58), (.045, 6.58), (.045, 6.86), (.17, 6.84), (.21, 6.80), (.21, 7.00), (.17, 6.96), (.045, 6.94), (.05, 7.06), (.09, 7.13), (-.09, 7.13), (-.05, 7.06), (-.045, 6.94), (-.17, 6.96), (-.21, 7.0), (-.21, 6.80), (-.17, 6.84), (-.045, 6.86)]
    m.recorte(cz, -.04, .04, "#9fd6ea"); m.salvar("pq_centro"); malha("pq_centro", 0, y)
    painel((-1.98, y + .34), (1.98, y + .34), 4.32, 4.98, "paqueta_frase", off=.015)
    for s in (-1, 1):
        ret(min(s * 1.5, s * 4.0), max(s * 1.5, s * 4.0), y - .5, y + .95)
    # Grade: folha esquerda fechada, com caracóis; a direita, aberta para dentro.
    F = "#2b417c"
    for i in range(11):
        t = i / 10 * 1.5; h = 2.95 + .5 * (i / 10) ** 1.5
        ramo((-1.5 + t, y, .08), (-1.5 + t, y, h), .016, F, 4, somente_perto=True); ramo((1.48, y - t, .08), (1.48, y - t, h), .016, F, 4, somente_perto=True)
        for k in range(1, 3):  # barras curtas do rodapé
            i < 10 and ramo((-1.5 + t + .05 * k, y, .08), (-1.5 + t + .05 * k, y, .62), .011, F, 4, somente_perto=True)
    for z in (.10, .66, 1.05, 1.95, 2.88):
        ramo((-1.5, y, z), (0, y, z), .024, F, 4); ramo((1.48, y, z), (1.48, y - 1.5, z), .024, F, 4)
    ramo((0, y, .05), (0, y, 3.62), .035, F, 6); ramo((1.48, y - 1.5, .05), (1.48, y - 1.5, 3.62), .035, F, 6)
    for cx, cz_, r in ((-1.12, 1.5, .30), (-.40, 1.5, .30), (-.76, .86, .16)):
        for v in (0, 1):
            for k in range(14):
                a, b = k / 14 * 1.3 * math.tau + v * math.pi, (k + 1) / 14 * 1.3 * math.tau + v * math.pi; p, q = r * (1 - .8 * k / 14), r * (1 - .8 * (k + 1) / 14)
                ramo((cx + math.cos(a) * p, y, cz_ + math.sin(a) * p), (cx + math.cos(b) * q, y, cz_ + math.sin(b) * q), .012, F, 4, somente_perto=True)
    ret(-1.6, 0, y - .06, y + .06); ret(1.42, 1.56, y - 1.5, y)


def muro(x0, y0, x1, y1):
    a, b = (min(x0, x1), max(x0, x1)), (min(y0, y1), max(y0, y1))
    e = .16
    bloco(a[0] - e, a[1] + e, b[0] - e, b[1] + e, 0, 2.3, "#d4d3ce"); bloco(a[0] - e - .06, a[1] + e + .06, b[0] - e - .06, b[1] + e + .06, 0, .5, "#bab8b1")
    bloco(a[0] - e - .08, a[1] + e + .08, b[0] - e - .08, b[1] + e + .08, 2.3, 2.42, "#e9e8e3"); bloco(a[0] - e, a[1] + e, b[0] - e, b[1] + e, 2.42, 2.62, "#c4c2bb")
    for z in (.95, 1.4, 1.85):  # fiadas dos blocos
        bloco(a[0] - e - .012, a[1] + e + .012, b[0] - e - .012, b[1] + e + .012, z, z + .035, "#a9a7a0")
    ret(a[0] - e, a[1] + e, b[0] - e, b[1] + e)


# Cores de granito e mármore vistas nas fotos: muito preto polido, marrom, vermelho e mármore velho.
PRETO, CINZA, VERM, MARROM, MARM, CONC = "#2b2c30", "#7d7f82", "#7c4038", "#8d6a58", "#d9d4c7", "#a9a69c"


def tumulos_comuns():
    """Doze túmulos-modelo, repetidos pelas quadras em tamanhos diferentes. A cabeceira fica em -X."""
    def base(m, c, h=.55, L=1.05, W=.48):
        m.loft([(0, L, W), (.14, L, W), (.16, L - .07, W - .06), (h - .10, L - .07, W - .06), (h - .08, L + .01, W + .01), (h, L + .01, W + .01), (h + .02, L - .03, W - .03)], c)
    def cruz_m(m, x, z, h, c, e=.055, cristo=False):
        w = h * .30
        m.recorte([(-e, z), (e, z), (e, z + h * .60), (w, z + h * .60), (w, z + h * .60 + 2 * e), (e, z + h * .60 + 2 * e), (e, z + h), (-e, z + h), (-e, z + h * .60 + 2 * e), (-w, z + h * .60 + 2 * e), (-w, z + h * .60), (-e, z + h * .60)], -e, e, c, eixo="y", c=(x, 0))
        if cristo:
            b = "#4a4a40"; tronco(m, (x + e + .03, 0, z + h * .30), (x + e + .035, 0, z + h * .62), .02, .035, b, 5); tronco(m, (x + e + .02, -w * .8, z + h * .70), (x + e + .03, 0, z + h * .62), .014, .018, b, 4); tronco(m, (x + e + .02, w * .8, z + h * .70), (x + e + .03, 0, z + h * .62), .014, .018, b, 4); m.torno([(z + h * .64, .01), (z + h * .67, .03), (z + h * .70, .012)], b, x + e + .05, 0, 6)
    for i in range(12):
        m = Malha(); c = [PRETO, PRETO, CINZA, VERM, MARM, PRETO, MARROM, CONC, PRETO, MARM, VERM, CINZA][i]
        base(m, c, [.55, .72, .48, .62, .58, .85, .66, .42, .50, .78, .70, .6][i])
        h = [.55, .72, .48, .62, .58, .85, .66, .42, .50, .78, .70, .6][i]
        if i == 0:
            m.loft([(h, .17, .40), (h + .62, .15, .40), (h + .74, .15, .30)], c, -.82); cruz_m(m, -.82, h + .74, .75, "#3a3b3f", .045, True)
        elif i == 1:
            m.loft([(h, .26, .44), (h + .2, .26, .44), (h + .22, .19, .37), (h + 1.0, .17, .35), (h + 1.03, .22, .41), (h + 1.12, .22, .41), (h + 1.2, .12, .28)], c, -.76); m.quad((-.57, -.25, h + .45), (-.57, .25, h + .45), (-.58, .25, h + .8), (-.58, -.25, h + .8), "#8f7a45")
        elif i == 2:
            m.recorte([(-.42, h), (.42, h), (.42, h + .5)] + arco(0, h + .5, .42, .32, 0, 180, 8)[1:], -.08, .08, "#93959a", eixo="y", c=(-.88, 0)); m.torno([(h, .05), (h + .05, .10), (h + .2, .13), (h + .3, .10)], "#5d5f63", .6, 0, 10); m.folhas((.6, 0, h + .4), (.17, .17, .13), 34, .07, ["#c04a5a", "#e6d6c0", "#4d7a3e"], 5)
        elif i == 3:
            m.loft([(h, .24, .42), (h + .55, .22, .40), (h + .6, .28, .46), (h + .7, .28, .46)], c, -.74); m.torno([(h + .7, .10), (h + .76, .07), (h + .9, .17), (h + 1.06, .19), (h + 1.16, .10), (h + 1.2, .13), (h + 1.3, .02)], "#5a6a60", -.74, 0, 12)
        elif i == 4:
            m.loft([(h, .24, .36), (h + .3, .24, .36), (h + .33, .17, .28), (h + .85, .15, .25), (h + .9, .2, .3), (h + .98, .2, .3)], c, -.74); cruz_m(m, -.74, h + .98, .9, "#e4dfd2", .06)
        elif i == 5:
            m.loft([(h, .95, .36), (h + .1, .95, .36), (h + .12, .82, .28), (h + .24, .8, .26)], c); m.loft([(h, .16, .40), (h + .95, .13, .34)], c, -.84); cruz_m(m, -.84, h + .95, .6, "#6b6d6f", .035)
        elif i == 6:
            for s in (-1, 1):
                m.recorte([(s * .02, h), (s * .44, h), (s * .44, h + .32), (s * .34, h + .40), (s * .30, h + .62), (s * .14, h + .80), (s * .02, h + .84)], -.12, .12, c, "#765444", eixo="y", c=(-.80, 0))
            m.loft([(h + .84, .14, .16), (h + 1.0, .12, .14)], "#a07c68", -.8)
        elif i == 7:
            m.loft([(h - .02, .84, .30), (h, .84, .30)], "#5d4d38"); m.folhas((0, 0, h + .08), (.8, .28, .22), 90, .10, ["#6f8f45", "#a9a24a", "#4f7038", "#cfb23e"], 8); cruz_m(m, -.95, h, .8, "#c9c6bc", .05)
        elif i == 8:
            m.recorte([(-.44, h), (.44, h), (.44, h + .78), (.2, h + .66), (0, h + .74), (-.2, h + .9), (-.44, h + .84)], -.06, .06, "#b7aea0", "#26272a", eixo="y", c=(-.86, 0)); m.quad((-.79, -.22, h + .36), (-.79, .22, h + .36), (-.79, .22, h + .5), (-.79, -.22, h + .5), "#5b544a")
        elif i == 9:
            m.loft([(h, .27, .27), (h + .16, .27, .27), (h + .18, .2, .2), (h + 1.5, .12, .12), (h + 1.7, .0, .0)], c, -.7)
        elif i == 10:
            m.loft([(h, .30, .30), (h + .1, .30, .30), (h + .12, .22, .22), (h + .8, .2, .2), (h + .86, .28, .28), (h + .96, .28, .28)], c, -.68)
        elif i == 11:
            for q, (l, w) in enumerate(((.8, .38), (.6, .30), (.42, .23))):
                m.loft([(h + q * .14, l, w), (h + (q + 1) * .14, l, w)], c, -.05); 
            cruz_m(m, -.1, h + .42, 1.15, "#88898c", .06, True)
        m.salvar(f"tumulo_{i}")
    # Jazigo-capela de família.
    m = Malha()
    m.loft([(0, 1.0, .82), (.3, 1.0, .82), (.32, .9, .74), (2.5, .9, .74), (2.55, 1.02, .86), (2.7, 1.02, .86)], "#cbc6b9")
    m.recorte([(-.8, 2.7), (.8, 2.7), (.62, 2.86), (.40, 3.22), (.18, 3.42), (0, 3.46), (-.18, 3.42), (-.40, 3.22), (-.62, 2.86)], -.95, .95, "#c2bdaf", eixo="y")
    m.recorte([(-.34, .32), (.34, .32), (.34, 1.65)] + arco(0, 1.65, .34, .36, 0, 180, 8)[1:], .90, .95, "#23272b", eixo="y", c=(1.85, 0)) if False else m.quad((.915, -.34, .34), (.915, .34, .34), (.915, .34, 1.95), (.915, -.34, 1.95), "#23272b")
    for w in (-.17, 0, .17):
        m.quad((.92, w - .012, .34), (.92, w + .012, .34), (.92, w + .012, 1.95), (.92, w - .012, 1.95), "#7f7a68")
    for s in (-1, 1):
        m.loft([(.32, .07, .09), (2.5, .06, .08)], "#d9d5ca", .93, s * .58)
    cruz_m(m, 0, 3.44, .7, "#dcd8cd", .05); m.salvar("jazigo")
    # Sacrário de colunas: coroa de quatro arcos enrolados sobre o anjo de mármore.
    m = Malha()
    m.loft([(0, 2.3, 2.3), (.18, 2.3, 2.3), (.2, 2.05, 2.05), (.36, 2.05, 2.05)], "#bcb8ac"); m.loft([(.36, 1.0, .8), (.62, .95, .76), (.64, .8, .62), (.92, .76, .58)], "#d5d0c2")
    for a in (-1, 1):
        for b in (-1, 1):
            X, Y = a * 1.7, b * 1.7
            m.loft([(.36, .27, .27), (.52, .27, .27)], "#cfc9ba", X, Y); m.torno([(.52, .23), (.58, .24), (.63, .18), (2.0, .175), (3.45, .15), (3.5, .19), (3.55, .16)], "#7e8794", X, Y, 14, variar=.03)
            m.loft([(3.55, .17, .17), (3.62, .24, .24), (3.74, .26, .26)], "#d8cfb8", X, Y)
            pts = [(1 - .92 * t ** 1.4, 3.74 + 1.5 * math.sin(t * math.pi / 2) ** .9 + .12 * math.sin(t * 9)) for t in [k / 14 for k in range(15)]]
            for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
                tronco(m, (X * r0, Y * r0, z0), (X * r1, Y * r1, z1), .15, .14, "#d3c7a9", 7)
            for s in (-1, 1):
                for k in range(9):
                    t0, t1 = k / 9 * 5.6, (k + 1) / 9 * 5.6; r0, r1 = .20 * (1 - t0 / 7), .20 * (1 - t1 / 7)
                    u = (a / math.sqrt(2), b / math.sqrt(2)); g = lambda t, r: (X + u[0] * (.05 + r * math.cos(t)) - u[1] * s * .16, Y + u[1] * (.05 + r * math.cos(t)) + u[0] * s * .16, 3.86 + r * math.sin(t))
                    tronco(m, g(t0, r0), g(t1, r1), .055, .05, "#ded4ba", 5)
    m.torno([(5.0, .42), (5.12, .55), (5.26, .5), (5.4, .3), (5.52, .34), (5.7, .12), (5.95, .02)], "#d3c7a9", lados=14, gomos=7, fundo=.12); m.salvar("sacrario")
    # Túmulo de granito vermelho em degraus que sustenta os bronzes.
    m = Malha()
    m.loft([(0, 1.7, 1.05), (.22, 1.7, 1.05), (.24, 1.55, .92), (.62, 1.5, .88)], "#8a5648"); m.loft([(.62, .95, .62), (1.28, .85, .56), (1.32, .92, .62), (1.40, .92, .62)], "#7d4238", .15)
    m.loft([(.62, .55, .8), (1.9, .46, .66), (1.96, .54, .74), (2.1, .54, .74), (2.12, .30, .36), (3.0, .24, .28), (3.06, .32, .36), (3.16, .32, .36)], "#c39a7d", -1.0); m.salvar("jazigo_bronze")


def paqueta():
    sorte = random.Random(1853)
    Y = 95
    portao(Y); tumulos_comuns()
    # Muros: rua do portão, ruas laterais e o recorte dos imóveis da esquina sul.
    for m in ((-17, Y, -6.7, Y), (6.7, Y, 28, Y), (28, Y, 28, 37), (28, 37, 81, 37), (81, 37, 81, -85), (81, -85, -17, -85), (-17, -85, -17, Y)):
        muro(*m)
    # Alameda de concreto claro, meio-fio branco, grama, piso tátil amarelo, árvores e postes, como na foto.
    bloco(-2.6, 2.6, 9, Y + 3.6, 0, .05, "#dcd8cd"); bloco(1.05, 1.32, 9, Y - 1, .05, .06, "#dcb548")
    for s in (-1, 1):
        bloco(*sorted((s * 2.6, s * 2.78)), 10, Y - 3, 0, .22, "#eeede8"); bloco(*sorted((s * 2.78, s * 4.5)), 10, Y - 3, 0, .12, "#64874a")
        ret(*sorted((s * 2.6, s * 4.4)), 10, Y - 3)
        for k in range(9):
            y = Y - 8 - k * 8.6 - (2.5 if s > 0 else 0); y > 13 and malha("arvore_alameda", s * 3.6, y, .1, k * 71 % 360, sorte.uniform(.95, 1.25))
            y - 4 > 13 and malha("arbusto", s * 3.6, y - 4.2, .1, k * 47 % 360, .62, somente_perto=True)
        for k in range(5):
            x, y = s * 3.0, Y - 14 - k * 17; cilindro(x, y, 0, 3.6, .05, .04, "#5b6062", 6); oval(x, y, 3.75, .16, .16, .16, "#f3f0e2")
    bloco(-3.9, -2.95, Y - 6, Y - 5.92, .9, 1.7, "#f2f2ee"); ramo((-3.4, Y - 5.96, 0), (-3.4, Y - 5.96, .9), .03, "#8c8f90", 5)
    for i in range(9):  # listras do piso na entrada
        bloco(-1.5, 1.5, Y + 1.0 + i * .0, Y + 1.12, .05, .062, "#8b897f") if i == 0 else None
    esculturas = [(-9.4, 81, 3.2), (9.6, 70, 2.8), (9.6, 52, 2.8), (-9.6, 44, 3.0)]
    ocupado = [(13, 83, 11), (52.7, -14.8, 13), (71, -15, 12), (71, -25, 9), (71, -4, 8), (64.9, 5.2, 12), (35.7, -28.7, 10), (28, -26, 9), (0, 0, 13)] + esculturas
    malha("sacrario", -9.4, 81, 0, 0); malha("anjo", -9.4, 81, .92, -80, .95); ret(-11.7, -7.1, 78.7, 83.3)
    malha("jazigo_bronze", 9.6, 70, 0, 180); malha("debrucada", 9.35, 70, 1.62, 180, 1.05); malha("busto", 10.6, 70, 3.2, 90, 1.25); malha("querubim", 10.35, 69.45, 2.12, 60, .98); malha("querubim", 10.35, 70.55, 2.12, 120, .98); ret(7.9, 11.3, 68.95, 71.05)
    for x, y, g in ((9.6, 52, 95),):
        bloco(x - 1.3, x + 1.3, y - .9, y + .9, 0, .3, "#a9a59a"); bloco(x - .95, x + .95, y - .68, y + .68, .3, 1.35, "#cdbfa2"); bloco(x - 1.05, x + 1.05, y - .78, y + .78, 1.35, 1.5, "#ded2b8"); malha("pensativa", x, y, 1.5, g, 1.25); ret(x - 1.3, x + 1.3, y - .9, y + .9)
    bloco(-11, -8.2, 43, 45, 0, .5, "#6f5a50"); bloco(-10.8, -9.9, 43.4, 44.6, .5, 1.7, "#97705c"); malha("busto", -10.35, 44, 1.8, -90, 1.3); ret(-11, -8.2, 43, 45)  # busto como o de Benedicto Calixto
    for y in (60, 28, -20, -52):
        bloco(-16, 27 if y > 37 else 80, y - 1.4, y + 1.4, 0, .04, "#cbc6ba")
    for x in (30, 56):
        bloco(x - 1.4, x + 1.4, -84, 36, 0, .045, "#cbc6ba")
    bloco(-3, 3, -84, -9, 0, .05, "#d6d1c6")
    # Capela no fim da alameda. Sem foto de referência: volume simples, posição suposta.
    bloco(-4, 4, -8, 7, 0, 5, "#eeece4"); telhado(-4.5, 4.5, -8.5, 6.9, 5, 7.4, forma="gable", tex="telha", cor="#ad5238")
    for s in (-1, 1):
        bloco(s * 3.8 - .3, s * 3.8 + .3, 6.8, 7.2, 0, 5.1, "#a4d6ee"); painel((4.0, 5 - 4 * (s + 1)), (4.0, 3 - 4 * (s + 1)), 1.6, 4.0, "janela_colonial"); painel((-4.0, 3 - 4 * (s + 1)), (-4.0, 5 - 4 * (s + 1)), 1.6, 4.0, "janela_colonial")
    pecas.append({"tipo": "frontao", "x": 0, "y": 7.1, "z0": 5, "z1": 7.7, "largura": 8.8, "cor": "#eeece4", "cor_borda": "#a4d6ee"})
    painel((-1.1, 7.0), (1.1, 7.0), 0, 3.4, "porta_colonial", off=.1); painel((-.6, 7.4), (.6, 7.4), 5.3, 6.5, "oculo_colonial", off=.02); cruz(0, 7.1, 7.7, 1.1, "#1f3f94"); ret(-4.1, 4.1, -8, 7.2)
    faixas = [(Y - 3.5, 62.5), (57.5, 30.5), (25.5, -17.5), (-22.5, -49.5), (-54.5, -83)]
    for ya, yb in faixas:
        for x0 in range(-16, 80, 4):
            xc = x0 + 1.35
            if abs(xc) < 5.7 or (ya > 40 and xc > 26) or xc > 79 or min(abs(xc - 30), abs(xc - 56)) < 2.7:
                continue
            fila = [ya - .9 - i * 1.62 for i in range(int((ya - yb) / 1.62))]
            fila = [y for y in fila if not any(math.hypot(xc - a, y - b) < r for a, b, r in ocupado) and not (ya < 37 and y > 34)]
            grupos: list[list[float]] = []
            for y in fila:
                grupos[-1].append(y) if grupos and grupos[-1][-1] - y < 1.8 else grupos.append([y])
            for g in grupos:
                bloco(xc - 1.3, xc + 1.3, g[-1] - .75, g[0] + .75, 0, .12, "#a29f95"); ret(xc - 1.25, xc + 1.25, g[-1] - .7, g[0] + .7)
            vira = 180 if xc > 0 else 0
            for y in fila:
                t = sorte.random()
                if t < .06:
                    malha("jazigo", xc, y, .12, vira, sorte.uniform(.85, 1.0)); continue
                if t < .10:
                    malha("arbusto", xc, y, .1, t * 9999 % 360, .7, somente_perto=True); continue
                k = sorte.randrange(12); e = sorte.uniform(.92, 1.12)
                malha(f"tumulo_{k}", xc, y, .12, vira, e, somente_perto=True)
                if t > .975:
                    malha(sorte.choice(["anjo", "busto"]), xc - (.7 if vira == 0 else -.7), y, .8, 90 if vira else -90, .55, somente_perto=True)
    malha("palmeira", 3.3, Y - 10, 0, 20, 1.18); circ(3.3, Y - 10, .35)
    salvar("cemiterio-do-paqueta", id_cartografia="80", titulo="Cemitério do Paquetá", centro=[2299.0, 795.8], giro_graus=101.3,
           raio_visivel=420, raio_colisao=130, distancia_lod=120,
           excluir_pontos=[[2234, 773], [2255, 778], [2275, 782], [2359, 801], [2380, 806], [2210, 776], [2258, 865], [2278, 872], [2298, 876], [2319, 881], [2339, 885], [2366, 892]] + EXTRA_CP,
           sem_arvores=[[0, Y + 6, 7], [0, 85, 6], [0, 70, 6], [0, 55, 6], [0, 40, 6], [0, 25, 6]],
           spawn={"pos_local": [0, Y + 7], "park_local": [-6, Y + 11], "foto_frente_local": [-.6, Y + 13], "foto_frente_altura": 1.7, "foto_iso_local": [-20, Y + 38], "foto_iso_altura": 34})


EXTRA_CP: list = []


# ---------------------------------------------------------------- Fortaleza da Barra Grande
CAL = np.array([236, 233, 224.])


def mancha(x, y, z, z0, z1):
    """Cal da muralha: mais suja no pé, com escorridos sob o parapeito e pedra aparente."""
    t = (z - z0) / max(.1, z1 - z0)
    k = 1 - .16 * max(0, .28 - t) / .28 - .07 * (.5 + .5 * ruido2(x * .55, y * .55 + z * .12, 2)) - .05 * (.5 + .5 * ruido2(x * 1.9 + y, z * .35, 5))
    c = CAL * k
    if ruido2(x * .8 + y * .3, z * .9 + y * .7, 9) > .80 - .35 * max(0, .4 - t):
        c = c * .82 + np.array([120, 108, 92]) * .14
    return c


def muralha(m, a, b, z0a, z0b, z1a, z1b, talude=.13, esp=.9, piso=None):
    """Muralha inclinada. A face de fora fica à direita de quem vai de b para a (os contornos seguem a frente, da esquerda para a direita)."""
    L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux
    n = max(1, round(L / 1.3)); H = max(z1a - z0a, z1b - z0b); q = max(2, round(H / 1.0))
    P, C = [], []
    for i in range(n + 1):
        t = i / n; x, y, z0, z1 = a[0] + ux * L * t, a[1] + uy * L * t, z0a + (z0b - z0a) * t, z1a + (z1b - z1a) * t
        col, cc = [], []
        for j in range(q + 1):
            z = z0 + (z1 - z0) * j / q; d = (z1 - z) * talude; col.append((x + nx * d, y + ny * d, z)); cc.append(mancha(x, y, z, z0, z1))
        P.append(col); C.append(cc)
    m.grade(P[::-1], C[::-1])
    for i in range(n):  # cordão, crista e face interna
        (x, y, z), (u, w, v) = P[i][-1], P[i + 1][-1]
        for h, s, c in ((1.15, .16, "#e9e5da"),):
            m.quad((x + nx * s, y + ny * s, z - h), (u + nx * s, w + ny * s, v - h), (u + nx * s, w + ny * s, v - h + .22), (x + nx * s, y + ny * s, z - h + .22), "#f0ece2", .98)
            m.quad((x + nx * s, y + ny * s, z - h + .22), (u + nx * s, w + ny * s, v - h + .22), (u, w, v - h + .26), (x, y, z - h + .26), "#d8d3c6", 1.0); m.quad((x, y, z - h - .02), (u, w, v - h - .02), (u + nx * s, w + ny * s, v - h), (x + nx * s, y + ny * s, z - h), "#8f897d", .8)
        e = esp; g = CAL * (.93 + .05 * ruido2(x, y, 4))
        m.quad((x, y, z), (u, w, v), (u - nx * e, w - ny * e, v + .02), (x - nx * e, y - ny * e, z + .02), g, 1.02)
        fundo = piso if piso is not None else None
        m.quad((u - nx * e, w - ny * e, (v - 1.2) if fundo is None else fundo), (x - nx * e, y - ny * e, (z - 1.2) if fundo is None else fundo), (x - nx * e, y - ny * e, z + .02), (u - nx * e, w - ny * e, v + .02), CAL * .94, .84)


def guarita_malha():
    """Guarita cilíndrica: bojo de apoio, cordões, cúpula e pináculo em ponta."""
    m = Malha()
    c = lambda z, r, k=1.: (z, r, CAL * k)
    m.torno([c(-1.7, .10, .8), c(-1.35, .38, .84), c(-.95, .66, .88), c(-.55, .84, .92), c(-.40, .92, .98), c(-.26, .92), c(-.18, .82, .95), c(.6, .80, .97), c(1.5, .80), c(1.95, .80, .96), c(2.0, .95, 1.), c(2.14, .97, 1.), c(2.18, .86, .9), c(2.42, .82, .94), c(2.72, .66, .96), c(2.94, .42, .97), c(3.04, .20, .94), c(3.10, .22, .97), c(3.18, .11, .95), c(3.28, .19, .97), c(3.36, .20, .95), c(3.66, .08, .95), c(3.86, .01)], CAL, lados=18, variar=.025)
    for g in (30, 90, 150):
        a = math.radians(g); u = (math.cos(a), math.sin(a)); w = (-u[1], u[0]); r = .815
        m.quad(*[(u[0] * r + w[0] * s, u[1] * r + w[1] * s, z) for s, z in ((-.09, .85), (.09, .85), (.09, 1.45), (-.09, 1.45))], "#2b2a28")
    m.salvar("guarita")


def morro_e_encosta(muro):
    """Relevo da ponta: mata fechada no morro, capim entre a muralha e a pedra, rochas na beira d'água."""
    g = random.Random(5)
    costa = [(-49, 57), (-38, 60), (-20, 58), (-3, 56), (10, 55), (21, 48), (33, 42.5), (48, 36), (57, 33.8), (65, 33.2), (73, 31.4), (86, 26), (101, 25.5), (116, 19), (124, 16)]
    linha = lambda pts, x: float(np.interp(x, [p[0] for p in pts], [p[1] for p in pts]))
    # Encosta gramada, da muralha até a faixa de rocha.
    m = Malha(); xs = np.arange(20, 124.1, 1.6); nv = 15; P, C = [], []
    for x in xs:
        y0 = linha([(p[0], p[1]) for p in muro], x) + .8; y1 = linha(costa, x) - .5; h = linha([(p[0], p[2]) for p in muro], x); col, cc = [], []
        for j in range(nv):
            t = j / (nv - 1); y = y0 + (y1 - y0) * t; z = max(-.4, h * (1 - t) ** 1.25 * (1 + .10 * ruido2(x * .3, y * .3, 1)) + .25 * ruido2(x * .7, y * .6, 3) * (1 - t))
            r = ruido2(x * .35, y * .4, 7); pedra = t > .80 + .12 * r
            c = np.array([134, 104, 80.]) * (1 + .14 * r) if pedra else np.array([92, 122, 58.]) * (1 + .18 * r) if r > -.35 else np.array([70, 98, 46.])
            col.append((float(x), y, z)); cc.append(c)
        P.append(col); C.append(cc)
    m.grade(P[::-1], C[::-1]); m.salvar("forte_encosta"); malha("forte_encosta", sem_bruma=True)
    # Morro: soma de lombadas, com a copa das árvores como relevo miúdo. De longe entra a versão simples.
    lomb = [(34, -52, 46, 36), (62, -40, 38, 30), (6, -58, 34, 26), (88, -38, 30, 22), (108, -46, 24, 14), (-14, -62, 26, 15)]
    arv = [(g.uniform(-48, 136), g.uniform(-104, 6), g.uniform(1.7, 3.3), g.uniform(-.2, .35), g.uniform(0, 1)) for _ in range(2300)]
    caixa: dict = {}
    for a in arv:
        caixa.setdefault((int(a[0] // 5), int(a[1] // 5)), []).append(a)
    yb = lambda x: linha([(-60, -30), (-27, -26), (-20, -17), (17, -17), (22, -8), (30, -1), (42, -4), (56, -6), (74, -2), (87, -2), (100, -15), (112, -28), (140, -40)], x)
    def alt(x, y, copa=True):
        b = sum(h * math.exp(-((x - a) ** 2 + (y - c) ** 2) / (r * r) * 1.7) for a, c, r, h in lomb) * .80
        borda = min(1, max(0, (yb(x) - y) / 9)) * min(1, max(0, (y + 108) / 14)) * min(1, max(0, (x + 48) / 10)) * min(1, max(0, (136 - x) / 12))
        z, cor = b * borda ** .7, None
        if copa and borda > 0:
            i, j = int(x // 5), int(y // 5); melhor = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for a in caixa.get((i + di, j + dj), ()):
                        d2 = ((x - a[0]) ** 2 + (y - a[1]) ** 2) / (a[2] * a[2])
                        if d2 < 1:
                            k = a[2] * math.sqrt(1 - d2) * (1.0 + a[3])
                            if k > melhor:
                                melhor, cor = k, (a[4], k / a[2])
            z += (melhor * 1.1 + 2.2) * min(1, borda * 2.2)
        return z, cor
    tons = [np.array(rgb(c)) for c in ("#2b3f24", "#34492a", "#425532", "#26381f", "#4d5f38", "#3a4a2c")]
    for nome, passo in (("forte_mata", 1.25), ("forte_mata_longe", 3.4)):
        m = Malha(); P, C = [], []
        for x in np.arange(-48, 136.1, passo):
            col, cc = [], []
            for y in np.arange(-108, 4.1, passo):
                z, cor = alt(x, y); base = tons[int((cor[0] if cor else .5) * 5.99)] * ((.34 + .74 * cor[1]) if cor else .30)
                col.append((float(x), float(y), z - .25)); cc.append(base * (1.05 if nome.endswith("longe") else 1.12))
            P.append(col); C.append(cc)
        m.grade(P, C)
        f = []
        for i in range(0, len(m.f), 3):  # descarta o que ficaria rente ao chão
            if max(m.v[q][2] for q in m.f[i:i + 3]) > .15:
                f += m.f[i:i + 3]
        m.f = f; m.salvar(nome)
    malha("forte_mata", somente_perto=True, sem_bruma=True); malha("forte_mata_longe", somente_longe=True, sem_bruma=True)
    for a, c, r in ((34, -52, 36), (62, -40, 29), (6, -58, 27), (88, -38, 22), (108, -46, 13), (-14, -62, 14), (48, -20, 13), (70, -14, 9), (88, -14, 8)):
        circ(a, c, r)
    # Rochas: matacões arredondados na linha d'água, blocos ao pé da muralha.
    m = Malha()
    def rocha(x, y, z, r, cor):
        s = g.uniform(0, 99); P, C = [], []
        ax, ay, az = r * g.uniform(.9, 1.35), r * g.uniform(.7, 1.1), r * g.uniform(.45, .8); gi = g.uniform(0, 3)
        for i in range(7):
            a = i * math.tau / 7; col, cc = [], []
            for j in range(5):
                b = -.5 + (math.pi / 2 + .5) * j / 4; k = 1 + .20 * ruido2(math.cos(a) * 2 + s, math.sin(a) * 2 + b * 2, s)
                u, w = ax * math.cos(b) * math.cos(a) * k, ay * math.cos(b) * math.sin(a) * k
                col.append((x + u * math.cos(gi) - w * math.sin(gi), y + u * math.sin(gi) + w * math.cos(gi), z + az * math.sin(b) * k)); cc.append(rgb(cor) * (.62 + .42 * j / 4 + .10 * ruido2(a * 2, b * 5, s)))
            P.append(col); C.append(cc)
        m.grade(P, C, True)
    CORES = ["#a77d5c", "#b88a63", "#8f6d54", "#9d8369", "#7d6553"]
    x = -47.
    while x < 121:
        yc = linha(costa, x)
        for _ in range(2 if x < 24 else 3):
            r = g.uniform(.7, 2.1) if x < 24 else g.uniform(.8, 2.4); rocha(x + g.uniform(-1, 1), yc + g.uniform(-5.0 if x < 24 else -4, 1.8), g.uniform(-.3, .25), r, g.choice(CORES))
        x += 1.75
    for a, b in (((-36.6, 45.6), (10, 45.4)), ((11.5, 44.6), (26.5, 15))):
        n = round(math.dist(a, b) / 1.25)
        for i in range(n):
            t = i / n; rocha(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + g.uniform(-.2, .25), .05, g.uniform(.5, .95), g.choice(CORES))
    m.salvar("forte_rochas"); malha("forte_rochas")
    for i in range(14):  # moitas e arbustos na encosta e no pé da mata
        x = 26 + i * 6.6; h = linha([(p[0], p[2]) for p in muro], x); y = linha(muro_xy(muro), x)
        malha("arbusto", x, y + 5 + (i % 3) * 2.2, h * .62 - (i % 3) * h * .11, i * 50, 1.1 + .4 * (i % 2))


muro_xy = lambda muro: [(p[0], p[1]) for p in muro]


def fortaleza():
    guarita_malha()
    ZB, ZA = 6.2, 12.6  # pisos da bateria baixa e do terrapleno do quartel
    # Contornos seguidos da esquerda para a direita de quem olha do mar.
    baixa = [(-34.6, 28.5), (-36, 36.6), (-33.4, 44.8), (10.6, 43.4), (13, 38.8), (25.4, 17)]
    alta = [(-29, -14), (-29, 8), (-27.4, 28), (5.6, 27.2), (20, 14.4), (20.4, -14)]
    m = Malha()
    capim = lambda x, y: np.array([112, 134, 70.]) * (1 + .16 * ruido2(x * .4, y * .5, 6)) if ruido2(x * .22, y * .3, 11) < .55 else np.array([158, 140, 104.])
    def piso(pts, z, tri=2.2):
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); q = pts + pts[:1]
        for x in np.arange(x0, x1, tri):
            faixa = []
            for u in (x + 1e-4, min(x + tri, x1) - 1e-4):
                ys = sorted(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(q, q[1:]) if (a[0] - u) * (b[0] - u) < 0); faixa.append((ys[0], ys[-1]) if len(ys) > 1 else None)
            if None in faixa:
                continue
            n = 9
            for j in range(n):
                p = [(x, faixa[0][0] + (faixa[0][1] - faixa[0][0]) * j / n), (min(x + tri, x1), faixa[1][0] + (faixa[1][1] - faixa[1][0]) * j / n), (min(x + tri, x1), faixa[1][0] + (faixa[1][1] - faixa[1][0]) * (j + 1) / n), (x, faixa[0][0] + (faixa[0][1] - faixa[0][0]) * (j + 1) / n)]
                m.tri([(a, b, z) for a, b in p], [capim(a, b) for a, b in p])
    piso(baixa + [(20, 14), (-29, 14)], ZB); piso(alta, ZA)
    for a, b in zip(baixa, baixa[1:]):
        fim = 3.6 if b == baixa[-1] else 0  # o muro sobe a rampa até a cota da muralha comprida
        muralha(m, a, b, -.3, -.3, ZB + 1.15, ZB + 1.15 + fim, piso=None)
    for a, b in list(zip(alta, alta[1:])):
        muralha(m, a, b, ZB - .1 if b[1] > 13 and a != alta[0] else -.2, ZB - .1 if b[1] > 13 else -.2, ZA + 1.05, ZA + 1.05, .10)
    # Fundos do terrapleno, encostados no morro, e a rampa entre os dois níveis.
    m.quad((20.4, -14, 0), (-29, -14, 0), (-29, -14, ZA), (20.4, -14, ZA), CAL * .8)
    m.quad((-34.6, 28.5, 0), (-29, 14, 0), (-29, 14, ZA), (-34.6, 28.5, ZB + 1.1), CAL * .92); m.quad((-34.4, 29, ZB), (-32.2, 31, ZB), (-27.2, 15, ZA), (-29, 14, ZA), "#b9ab90")
    m.quad((25.4, 17, 0), (25.4, 17, ZB + 4.7), (20.2, 13, ZA + 1), (20.2, 13, 0), CAL * .9)
    for q, h0, h1, tal in ((baixa, -.3, ZB + 1.15, .13), (alta, ZB - .1, ZA + 1.05, .10)):
        for a, b, c in zip(q, q[1:], q[2:]):  # quinas das muralhas inclinadas
            f = lambda p, r: (-(r[1] - p[1]) / math.dist(p, r) * (h1 - h0) * tal, (r[0] - p[0]) / math.dist(p, r) * (h1 - h0) * tal)
            u, w = f(a, b), f(b, c); e = (u[0] + w[0], u[1] + w[1]); k = math.hypot(*u) / math.hypot(*e) * 1.02
            v0, v1, v2, t = (b[0] + u[0], b[1] + u[1], h0), (b[0] + e[0] * k, b[1] + e[1] * k, h0), (b[0] + w[0], b[1] + w[1], h0), (b[0], b[1], h1)
            m.tri([v0, v1, t], CAL * .9, .95); m.tri([v1, v2, t], CAL * .9, .95)
    m.salvar("forte_muralhas"); malha("forte_muralhas", tex="forte_cal", escala_uv=6, luz=1.13)
    m = Malha(); P, C = [], []  # terra, capim e areia em volta das muralhas
    costa = [(-49, 57), (-38, 60), (-20, 58), (-3, 56), (10, 55), (21, 48), (33, 42.5)]
    for x in np.arange(-44, 32.1, 1.5):
        y1 = float(np.interp(x, [p[0] for p in costa], [p[1] for p in costa])) - .8; ys = np.linspace(-18, y1, 40); P.append([(float(x), float(y), .055) for y in ys]); cc = []
        for y in ys:
            n = ruido2(x * .23, y * .27, 8) + .5 * ruido2(x * .7, y * .8, 3); k = 1 + .10 * ruido2(x * 1.3, y * 1.1, 5)
            cc.append((np.array([112, 132, 70.]) if n > .25 else np.array([150, 132, 96.]) if n > -.45 else np.array([176, 156, 118.])) * k)
        C.append(cc)
    m.grade(P, C); m.salvar("forte_chao"); malha("forte_chao")
    ret(-36, 11, 13, 45.4); ret(-29.5, 20.6, -14.5, 14); parede_circ((11, 41), (24, 18), 3.0); parede_circ((14, 24), (22, 14), 4)
    for x, y, z in ((-33.4, 44.8, ZB + 1.15), (10.6, 43.4, ZB + 1.15), (-27.4, 28, ZA + 1.05), (5.6, 27.2, ZA + 1.05)):
        malha("guarita", x, y, z + .25, 0, 1.0)
    # Quartel: parede caiada, alpendre de cinco arcos no centro e janelas verdes dos dois lados.
    z = ZA; H = 4.5; q = Malha(); PAR = "#efece3"
    bloco(-14.2, 14.2, -12.5, 9.4, z, z + H, PAR)
    frente = [(-14.2, z), (-7.6, z)]
    vaos = [-7.0 + 2.8 * i for i in range(6)]
    for i in range(5):
        a, b = vaos[i] + .32, vaos[i + 1] - .32; c, r = (a + b) / 2, (b - a) / 2
        q.recorte([(vaos[i], z), (a, z)] + [(a, z + 2.35)] + arco(c, z + 2.35, r, .92, 180, 0, 12)[1:-1] + [(b, z + 2.35), (b, z), (vaos[i + 1], z), (vaos[i + 1], z + H), (vaos[i], z + H)], 11.9, 12.5, PAR, "#d9d4c7")
        q.recorte(arco(c, z + 2.35, r + .16, 1.08, 180, 0, 12) + arco(c, z + 2.35, r, .92, 0, 180, 12), 12.5, 12.56, "#fbf9f3")
        bloco(c - .6, c + .6, 9.4, 9.48, z + .1, z + 2.7, "#3f5a48" if i != 2 else "#4a3a2c")
    for s in (-1, 1):
        q.recorte([(s * 7.0, z), (s * 14.2, z), (s * 14.2, z + H), (s * 7.0, z + H)], 11.9, 12.5, PAR); bloco(*sorted((s * 14.2, s * 13.7)), 9.4, 12.5, z, z + H, PAR); bloco(*sorted((s * 7.0, s * 7.3)), 9.4, 11.9, z, z + H, "#ddd8cb")
        for x in (8.9, 12.0):
            for y, k, c in ((12.5, .09, "#fbf9f3"), (12.5, .12, "#3f5a48")):
                e = .62 if c == "#fbf9f3" else .47; q.recorte([(s * x - e, z + 1.0 + (.62 - e)), (s * x + e, z + 1.0 + (.62 - e)), (s * x + e, z + 2.75 - (.62 - e))] + arco(s * x, z + 2.75 - (.62 - e), e, .24, 0, 180, 6)[1:], y, y + k, c)
    q.loft([(z + H - .32, 14.3, 12.6), (z + H - .2, 14.38, 12.68), (z + H - .1, 14.55, 12.85), (z + H, 14.75, 13.05)], "#fbf9f3")
    q.salvar("forte_quartel"); malha("forte_quartel"); bloco(-7.0, 7.0, 9.4, 12.6, z, z + .14, "#b3a288")
    for i in range(3):
        bloco(-1.6, 1.6, 12.5, 13.6 - i * .3, z, z + .05 + i * .05, "#b9ac95")
    for a, b in (((14.2, 11.5), (14.2, -12.5)), ((-14.2, -12.5), (-14.2, 11.5))):
        pecas.append({"tipo": "fachada", "a": list(a), "b": list(b), "z0": z, "z1": z + H, "cor_parede": PAR, "janelas": [{"tex": "janela_colonial", "qtd": 7, "w": 1.1, "z0": z + 1.0, "z1": z + 3.1}]})
    telhado(-15.1, 15.1, -13.4, 13.4, z + H, z + H + 3.6, recuo=10.5, tex="telha", cor="#a84f35")
    # Capela de Santo Amaro: empena recortada, porta, janela do coro e telhado de duas águas.
    k = Malha(); bloco(-26, -18.6, -5, 5.1, z, z + 3.9, PAR); telhado(-26.4, -18.2, -5.3, 5.0, z + 3.9, z + 5.9, forma="gable", tex="telha", cor="#a84f35")
    meia = [(3.7, z), (3.7, z + 4.0), (3.3, z + 4.15), (2.7, z + 4.5), (2.2, z + 5.2), (1.4, z + 5.5), (1.0, z + 6.1), (.45, z + 6.45), (0, z + 6.5)]
    emp = meia + [(-a, b) for a, b in meia[:-1]][::-1]
    k.recorte(emp, 5.0, 5.55, PAR, "#ffffff"); borda = [(a * 1.0, b) for a, b in emp[1:-1]]
    for a, b in zip(borda, borda[1:]):
        tronco(k, (a[0], 5.35, a[1]), (b[0], 5.35, b[1]), .15, .15, "#ffffff", 6)
    k.recorte([(-.85, z), (.85, z), (.85, z + 2.4)] + arco(0, z + 2.4, .85, .35, 0, 180, 8)[1:], 5.55, 5.62, "#d8c9a8"); k.recorte([(-.68, z), (.68, z), (.68, z + 2.3)] + arco(0, z + 2.3, .68, .28, 0, 180, 8)[1:], 5.62, 5.66, "#47604f")
    k.recorte([(.42 * math.cos(i * .524), z + 4.5 + .42 * math.sin(i * .524)) for i in range(12)], 5.55, 5.62, "#d8c9a8"); k.recorte([(.3 * math.cos(i * .524), z + 4.5 + .3 * math.sin(i * .524)) for i in range(12)], 5.62, 5.65, "#33393c")
    for s in (-1, 1):
        k.torno([(z + 4.0, .28), (z + 4.2, .3), (z + 4.3, .16), (z + 4.7, .24), (z + 5.2, .02)], PAR, s * 3.35, 5.3, 8)
    tronco(k, (0, 5.3, z + 6.45), (0, 5.3, z + 7.5), .06, .06, "#8b8a84", 5); tronco(k, (-.35, 5.3, z + 7.15), (.35, 5.3, z + 7.15), .06, .06, "#8b8a84", 5); k.salvar("forte_capela"); malha("forte_capela", -22.3, 0)
    cilindro(1, 21, z, z + 9.5, .08, .05, "#e4e4e0", 8); bloco(1.05, 3.0, 20.98, 21.02, z + 8.0, z + 9.3, "#2f8a4b"); bloco(1.65, 2.4, 20.96, 21.04, z + 8.35, z + 8.95, "#e9c93d")
    # Canhões da bateria baixa, em carretas de madeira, voltados para o canal.
    c = Malha(); c.loft([(0, .30, .75), (.38, .26, .68), (.50, .18, .60)], "#6a4a34")
    for a in (-1, 1):
        for b in (-.5, .45):
            for i in range(10):
                t, u = i * math.tau / 10, (i + 1) * math.tau / 10; c.tri([(a * .38, b, .24), (a * .38, b + .24 * math.cos(t), .24 + .24 * math.sin(t)), (a * .38, b + .24 * math.cos(u), .24 + .24 * math.sin(u))], "#4c3626")
    for y0, y1, r0, r1 in ((-.95, -.88, .06, .10), (-.88, -.2, .24, .22), (-.2, 1.5, .19, .135), (1.5, 1.62, .18, .18)):
        tronco(c, (0, y0, .68 + (y0 + .9) * .05), (0, y1, .68 + (y1 + .9) * .05), r0, r1, "#33363a", 10)
    c.salvar("canhao")
    for x in (-27, -20, -13, -6, 1, 7):
        malha("canhao", x, 41.0, ZB, 0, 1.15, somente_perto=True)
    for x in (-18, -9, 0):
        malha("canhao", x, 25.2, ZA, 0, 1.15, somente_perto=True)
    # Muralha comprida que acompanha a encosta e termina na última guarita.
    trecho = [(25.4, 17, 6.4), (28, 11.5, 7.0), (42, 4.5, 7.6), (56, 2.4, 7.4), (74, 6, 9.4), (87, 6.4, 11.4), (100, -7.5, 13.4), (112, -20, 14.2)]
    w = Malha()
    for a, b in zip(trecho, trecho[1:]):
        muralha(w, a[:2], b[:2], a[2] - 1.2, b[2] - 1.2, a[2] + 4.3 if a[0] < 26 else a[2] + 3.0, b[2] + 3.0, .06, .8); parede_circ(a[:2], b[:2], 1.6)
    w.salvar("forte_muro_longo"); malha("forte_muro_longo", tex="forte_cal", escala_uv=6, luz=1.13); malha("guarita", 112, -20, 17.4, 0, 1.0)
    morro_e_encosta(trecho)
    for x0, y0, x1, y1 in ((27, 15, 30, 40), (30, 12, 60, 31), (60, 10, 90, 27), (90, 6, 122, 20)):
        ret(x0, x1, y0, y1)
    ret(-50, 24, 51.5, 62)
    # Ancoradouro da foto aérea: passarela fina que sai das pedras à esquerda.
    for i in range(9):
        ramo((-38 - i * 3.2, 27 + i * .9, -2.5), (-38 - i * 3.2, 27 + i * .9, .3), .13, "#7d766a", 6)
    m = Malha(); m.quad((-36, 25.6, .32), (-66, 34.0, .32), (-66, 35.6, .32), (-36, 27.2, .32), "#b9b3a5"); m.salvar("forte_passarela"); malha("forte_passarela")
    salvar("fortaleza-da-barra-grande", id_cartografia="227", titulo="Fortaleza da Barra Grande", centro=[3394.7, 7100.1], giro_graus=158.1,
           raio_visivel=1100, raio_colisao=140, distancia_lod=260, excluir_pontos=[[3395, 7100], [3414, 7092.5]], sem_arvores=[[0, 0, 60], [60, -30, 60], [40, 20, 40], [-10, 40, 40]],
           # O polígono de água do mapa antigo cobre esta ponta do Guarujá. Só estes trechos de terra ficam livres para andar.
           pisos_sobre_agua=[[-13, 38, 66, 24], [8, 31, 104, 10], [25, -12, 142, 76]],
           spawn={"pos_local": [-8, 49], "park_local": [-38, 36], "foto_frente_local": [20, 150], "foto_frente_altura": 13, "foto_iso_local": [-62, 92], "foto_iso_altura": 44})


if __name__ == "__main__":
    pintar(); comuns(); santa_casa(); praticos(); paqueta(); fortaleza()
