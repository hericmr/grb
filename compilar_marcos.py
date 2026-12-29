#!/usr/bin/env python3
"""Compila specs declarativos marcos_3d/*.json em texturas e marcos_gerados.h.

Uso:
  python3 compilar_marcos.py
"""

from __future__ import annotations

import csv
import json
import math
import re
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
DADOS = BASE / "dados"
MARCOS_DIR = BASE / "marcos_3d"
OUT_H = BASE / "marcos_gerados.h"
OUT_PISOS = BASE / "pisos_gerados.h"
OUT_MALHAS = BASE / "marcos_malhas.h"
OUT_MALHAS_BIN = BASE / "dados" / "marcos.bin"
OUT_GENTE = BASE / "dados" / "gente.txt"
OUT_JSON = DADOS / "monumentos.json"
# Modelos alternativos: marcos_3d/versoes/<slug_asset>/<nome>.json, com "pecas" e "colisao".
# O arquivo original não muda. O editor oferece cada um em "Modelo".
VERSOES_DIR = MARCOS_DIR / "versoes"
# Lugares feitos em arquivos próprios. O editor mostra onde ficam, mas ainda não cria versões deles.
FIXOS = [
    ("Cine Arte Posto 4", 1021.38, 4418.30, "cine_arte.h"),
    ("Museu de Pesca", 3450.31, 6562.96, "museu_pesca.h"),
    ("Pista de skate do Quebra-Mar", -1019.6, 4480.6, "quebra_mar.h"),
    ("Ilha Urubuqueçaba", -1246, 4784, "urubuquecaba.h"),
    ("Ilha Porchat", -3010, 5340, "porchat.h"),
    ("Ponte Pênsil", -4926.9, 4939.6, "ponte_tracado.h"),
]
CSV_PATH = BASE / "locais_cartografia_3d.csv"

TEXTURAS = {
    "placa_iemanja": ("marco-placa-iemanja.png", False),
    "placa_zito": ("marco-placa-zito.png", False),
    "placa_portuario": ("marco-placa-portuario.png", False),
    "mac_praia": ("marco-mac-praia.png", False),
    "sobremesas": ("marco-sobremesas.png", False),
    "drive": ("marco-drive.png", False),
    "placa_biblioteca": ("marco-placa-biblioteca.png", False),
    "bonde": ("marco-bonde.png", False),
    "coliseu": ("marco-coliseu.png", False),
    "relogio": ("marco-relogio.png", False),
    "bolsa_granito": ("marco-bolsa-granito.png", True),
    "bolsa_janela": ("marco-bolsa-janela.png", False),
    "bolsa_vitral": ("marco-bolsa-vitral.png", False),
    "pinacoteca_vitral": ("marco-pinacoteca-vitral.png", False),
    "vila_escudo": ("marco-vila-escudo.png", False),
    "concha_painel": ("marco-concha-painel.png", True),
    "placa_pinacoteca": ("marco-placa-pinacoteca.png", False),
    "posto6": ("marco-posto6.png", False),
    "bib_cartaz": ("marco-bib-cartaz.png", False),
    "outeiro_parede": ("marco-outeiro-parede.png", True),
    "outeiro_janela": ("marco-outeiro-janela.png", False),
    "concreto_mar": ("marco-concreto-mar.png", True),
    "placa_orquidario": ("marco-placa-orquidario.png", False),
    "concreto_bruto": ("marco-concreto-bruto.png", True),
    "placa_teatro_mun": ("marco-placa-teatro-mun.png", False),
    "placa_patricia": ("marco-placa-patricia.png", False),

    "reboco_branco": ("marco-reboco-branco.png", True),
    # Pintadas por lugares_lote1.py, que também escreve os modelos.
    "sc_vao": ("marco-santacasa-vao.png", True),
    "sc_par": ("marco-santacasa-par.png", True),
    "sc_grade": ("marco-santacasa-grade.png", False),
    "sc_nome": ("marco-santacasa-nome.png", False),
    "sc_cristo": ("marco-santacasa-cristo.png", False),
    "paqueta_frase": ("marco-paqueta-frase.png", False),
    "paqueta_nicho": ("marco-paqueta-nicho.png", False),
    "forte_cal": ("marco-forte-cal.png", True),
    "laje_mar": ("marco-laje-mar.png", True),
    "pratico_mar": ("marco-pratico-mar.png", False),
    "pratico_vela": ("marco-pratico-vela.png", False),
    "pratico_nome": ("marco-pratico-nome.png", False),
    "pratico_traco": ("marco-pratico-traco.png", False),
    "copa_morro": ("copa-morro.png", True),
    # Pintadas por lugares_lote2.py.
    "pedra_bruta": ("marco-pedra-bruta.png", True),
    "grama": ("grama.png", True),
    "diana_placa": ("marco-diana-placa.png", False),
    "reboucas_friso": ("marco-reboucas-friso.png", True),
    "reboucas_placa": ("marco-reboucas-placa.png", False),
    "memorial_vao": ("marco-memorial-vao.png", True),
    "memorial_letreiro": ("marco-memorial-letreiro.png", False),
    "palmares_mao": ("marco-palmares-mao.png", True),
    "palmares_cor": ("marco-palmares-cor.png", True),
    "palmares_picho": ("marco-palmares-picho.png", True),
    "concreto": ("marco-concreto.png", True),
    "palmares_placa": ("marco-palmares-placa.png", False),
    "paralelepipedo": ("marco-paralelepipedo.png", True),
    "fazenda_vao": ("marco-fazenda-vao.png", True),
    "fazenda_terreo": ("marco-fazenda-terreo.png", True),
    "garrafao_placa": ("marco-garrafao-placa.png", False),
    "seixo": ("marco-seixo.png", True),
    "biquinha_azulejo": ("marco-biquinha-azulejo.png", False),
    "martim_mural": ("marco-martim-mural.png", False),
    "martim_letreiro": ("marco-martim-letreiro.png", False),
    "martim_predio": ("marco-martim-predio.png", True),
    "saibro": ("marco-saibro.png", True),
    "lagoa_lona": ("marco-lagoa-lona.png", True),
    "lagoa_placa": ("marco-lagoa-placa.png", False),
    "lagoa_gruta": ("marco-lagoa-gruta.png", False),
    "sesc_trelica": ("marco-sesc-trelica.png", True),
    "sesc_vidro": ("marco-sesc-vidro.png", True),
    "sesc_letreiro": ("marco-sesc-letreiro.png", False),
    "sesc_ondas": ("marco-sesc-ondas.png", True),
    "bloco_cimento": ("marco-bloco-cimento.png", True),
    "novo_horizonte": ("marco-novo-horizonte.png", True),
    # Monumentos do Novo Milênio: entram sozinhos; nm-r-* repetem.
    **{q.stem[6:].replace("-", "_"): (q.name, q.stem.startswith("marco-nm-r-")) for q in sorted(DADOS.glob("marco-nm-*.png"))},
    **{f"trabulsi_{n}": (f"marco-trabulsi-{n}.png", True) for n in ("laranja", "verde", "creme", "lojas", "botecos", "mosaico", "paver")},
    **{n.replace("-", "_"): (f"marco-{n}.png", n in ("andradas-granito", "orla-pedrinhas", "orla-ondas", "orla-relogio", "orla-granito-verde", "orla-chegada", "orla-paralelepipedo", "quilombo-tijolo", "quilombo-marco", "busto-granito", "jabaquara-piso", "lamec-pastilha", "escolaverde-tijolo", "escolaverde-tela", "estivadores-brise", "estivadores-vidro", "upa-pastilha", "upa-verde", "upa-branca", "poli-petroleo", "poli-jade", "poli-pedra", "poli-chumbo", "poli-agua", "poli-preta", "poli-musgo", "poli-turquesa", "poli-branca", "poli-escura", "poli-brise")) for n in ("andradas-granito", "andradas-calabouco", "andradas-povo", "andradas-tribuna", "andradas-1822", "andradas-santos", "orla-pedrinhas", "orla-ondas", "orla-relogio", "orla-martins", "orla-imigrantes", "orla-esta-terra", "orla-vicente", "orla-granito-verde", "orla-tamandare", "orla-chegada", "orla-dumont", "orla-paralelepipedo", "orla-assinatura", "quilombo-tijolo", "quilombo-placa", "quilombo-marco", "busto-fabio", "busto-granito", "busto-feb", "jabaquara-1", "jabaquara-2", "jabaquara-3", "jabaquara-4", "jabaquara-5", "jabaquara-piso", "jabaquara-marco", "voturua-placa", "escola-andradas", "escola-centro", "primo-muro", "primo-mural", "primo-nome", "lamec-pastilha", "lamec-nome", "lamec-ensino", "lamec-cartaz", "porchat-placa", "carmelita-placa", "aquario-golfinhos", "aquario-manta", "aquario-letreiro", "aquario-banco", "aquario-escotilhas", "canada-nome", "lourdes-nome", "paulogomes-nome", "paulogomes-muro", "escolaverde-tijolo", "escolaverde-tela", "escolaverde-nome", "estivadores-brise", "estivadores-vidro", "estivadores-logo", "upa-pastilha", "upa-24h", "upa-santos", "upa-sus", "upa-leste-nome", "upa-verde", "upa-branca", "upa-central-nome", "upa-central-totem", "upa-noroeste-nome", "poli-pontapraia", "poli-embare", "poli-jade", "poli-jabaquara", "poli-lusiada", "poli-estuario", "poli-turquesa", "poli-branca", "poli-saobento", "poli-escura", "poli-brise", "poli-petroleo", "poli-instituto", "poli-pedra", "poli-monteserrat", "poli-novacintra", "poli-chumbo", "poli-conselheiro", "poli-gonzaga", "poli-mathias", "poli-agua", "poli-preta", "poli-musgo")},
    **{n.replace("-", "_"): (f"marco-{n}.png", n.startswith(("past", "tijol", "ripa", "pina-pa", "pina-pi", "pina-te", "pina-vi"))) for n in ("tijolo-dique", "ripa-dique", "dique-placa", "dique-grafite", "brecho-placa", "brecho-lateral", "pastilha-branca", "tenda-faixa", "tenda-numero", "tijolinho-branco", "pastilha-marrom", "burakos-lambe", "burakos-placa", "choro-painel", "choro-retrato", "choro-placa", "pastilha-vinho", "posto-1", "posto-2", "posto-3", "posto-5", "posto-7", "posto-bombeiros", "posto-cruz", "posto-mural", "posto-gibiteca", "posto-radical", "posto-adaptado", "posto-nautica", "posto-onda", "posto-pedra-azul", "posto-pedra-branca", "pina-parede", "pina-janela", "pina-vitral", "pina-nome", "pina-faixa", "pina-piso", "pina-telha")},
    "sapo_placa": ("marco-sapo-placa.png", False),
    "chorinho_faixa": ("marco-chorinho-faixa.png", False),
    "engenho_placa": ("marco-engenho-placa.png", False),
    # Pintadas por embare.py, que também escreve o modelo da basílica.
    "embare_frente": ("marco-embare-frente.png", False),
    "embare_torre": ("marco-embare-torre.png", False),
    "embare_galeria": ("marco-embare-galeria.png", False),
    "embare_janela": ("marco-embare-janela.png", False),
    "embare_pedra": ("marco-embare-pedra.png", True),
    "embare_telha": ("marco-embare-telha.png", True),
    "pedra_gotica": ("marco-pedra-gotica.png", True),
    "pedra_clara": ("marco-pedra-clara.png", True),
    "telha": ("marco-telha.png", True),
    "azulejo": ("marco-azulejo.png", True),
    "porta_vinho": ("marco-porta-vinho.png", False),
    "janela_colonial": ("marco-janela-colonial.png", False),
    "janela_gotica": ("marco-janela-gotica.png", False),
    "porta_colonial": ("marco-porta-colonial.png", False),
    "porta_gotica": ("marco-porta-gotica.png", False),
    "rosacea": ("marco-rosacea.png", False),
    "oculo_colonial": ("marco-oculo-colonial.png", False),
    "aquario_parede": ("marco-aquario-parede.png", True),
    "aquario_placa": ("marco-aquario-placa.png", False),
}


def _ruido(im: Image.Image, ganho: float, rng: np.random.Generator, escalas=(512, 160, 48, 16)) -> Image.Image:
    t = np.asarray(im, dtype=float)
    h, w = t.shape[:2]
    for n, f in zip(escalas, (1.0, 0.72, 0.55, 0.4)):
        gh = max(2, min(h, n))
        gw = max(2, min(w, n))
        a = Image.fromarray(rng.standard_normal((gh, gw)).astype("float32")).resize((w, h), Image.Resampling.BICUBIC)
        t += np.asarray(a)[:, :, None] * ganho * f
    return Image.fromarray(np.clip(t, 0, 255).astype("uint8"))


def _fonte(tamanho: int, negrito: bool = True):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "DejaVuSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(p, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def gerar_texturas() -> None:
    DADOS.mkdir(exist_ok=True)
    rng = np.random.default_rng(7701)

    # 1) Reboco colonial branco
    im = Image.new("RGB", (512, 512), (244, 241, 234))
    _ruido(im, 4.0, rng).save(DADOS / "marco-reboco-branco.png")

    # 2) Pedra cinza-azulada neogótica (alvenaria regular)
    im = Image.new("RGB", (512, 512), (104, 114, 124))
    d = ImageDraw.Draw(im)
    for r in range(16):
        y0, y1 = r * 32, (r + 1) * 32
        x = -int(rng.integers(0, 48))
        while x < 512:
            w = int(rng.integers(56, 112))
            dv = int(rng.integers(-14, 15))
            cor = (max(0, min(255, 128 + dv)), max(0, min(255, 138 + dv)), max(0, min(255, 148 + dv)))
            d.rectangle((x + 2, y0 + 2, x + w - 2, y1 - 2), fill=cor)
            d.line((x + 2, y0 + 2, x + w - 2, y0 + 2), fill=(154, 162, 170), width=1)
            x += w
    _ruido(im, 5.5, rng).save(DADOS / "marco-pedra-gotica.png")

    # 3) Pedra lavrada clara (embasamentos, pilastras, escadarias)
    im = Image.new("RGB", (512, 512), (176, 163, 144))
    d = ImageDraw.Draw(im)
    for r in range(12):
        y0, y1 = r * (512 // 12), (r + 1) * (512 // 12)
        x = -int(rng.integers(0, 60))
        while x < 512:
            w = int(rng.integers(64, 128))
            dv = int(rng.integers(-11, 12))
            cor = (max(0, min(255, 188 + dv)), max(0, min(255, 173 + dv)), max(0, min(255, 150 + dv)))
            d.rectangle((x + 2, y0 + 2, x + w - 2, y1 - 2), fill=cor)
            x += w
    _ruido(im, 4.5, rng).save(DADOS / "marco-pedra-clara.png")

    # 4) Telhas cerâmicas Marselha vermelhas (repetível)
    im = Image.new("RGB", (512, 512), (168, 66, 38))
    d = ImageDraw.Draw(im)
    th, tw = 32, 32
    for r in range(16):
        y0, y1 = r * th, (r + 1) * th
        shift = 16 if (r % 2) else 0
        for c in range(-1, 17):
            x0 = c * tw + shift
            x1 = x0 + tw
            dv = int(rng.integers(-16, 17))
            base = (max(0, min(255, 198 + dv)), max(0, min(255, 86 + dv // 2)), max(0, min(255, 50 + dv // 3)))
            escuro = (max(0, base[0] - 42), max(0, base[1] - 28), max(0, base[2] - 20))
            d.rectangle((x0, y0, x1, y1), fill=base)
            d.rectangle((x0 + 8, y0 + 2, x0 + 24, y1 - 3), fill=escuro)
            d.rectangle((x0 + 12, y0 + 2, x0 + 20, y1 - 3), fill=base)
            d.line((x0, y1 - 3, x1, y1 - 3), fill=(112, 36, 20), width=3)
    _ruido(im, 4.0, rng).save(DADOS / "marco-telha.png")

    # 5) Janela colonial em arco com moldura de pedra quente (Cadeia Velha)
    W, H = 256, 512
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.pieslice((16, 16, W - 16, 176), 180, 360, fill=(176, 152, 126))
    d.rectangle((16, 96, W - 16, H - 14), fill=(176, 152, 126))
    d.pieslice((34, 34, W - 34, 170), 180, 360, fill=(38, 46, 42))
    d.rectangle((34, 102, W - 34, H - 30), fill=(36, 46, 42))
    # Grade / veneziana escura sutil
    for x in range(56, W - 40, 26):
        d.line((x, 42, x, H - 30), fill=(26, 30, 30), width=4)
    for y in range(118, H - 30, 34):
        d.line((36, y, W - 36, y), fill=(26, 30, 30), width=4)
    d.rectangle((10, H - 32, W - 10, H - 8), fill=(192, 170, 144), outline=(128, 112, 92), width=3)
    _ruido(im, 2.2, rng, (256, 64, 24)).save(DADOS / "marco-janela-colonial.png")

    # Módulo floral repetido da Frontaria Azulejada.
    tile = Image.new("RGB", (128, 128), "#e4dfcc")
    pincel = ImageDraw.Draw(tile)
    pincel.rectangle((0, 0, 127, 127), outline="#52668d", width=4)
    for x, y in [(0, 0), (128, 0), (0, 128), (128, 128), (64, 64)]:
        pincel.ellipse((x-31, y-31, x+31, y+31), fill="#586e9f")
        for dx, dy in [(0, 15), (0, -15), (15, 0), (-15, 0)]:
            pincel.ellipse((x+dx-8, y+dy-8, x+dx+8, y+dy+8), fill="#eee9dc")
        pincel.ellipse((x-6, y-6, x+6, y+6), fill="#c3a157")
    tile.save(DADOS / "marco-azulejo.png")

    # 6) Porta colonial em arco (Cadeia Velha)
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.pieslice((10, 12, W - 10, 180), 180, 360, fill=(170, 146, 120))
    d.rectangle((10, 96, W - 10, H), fill=(170, 146, 120))
    d.pieslice((30, 30, W - 30, 174), 180, 360, fill=(28, 42, 36))
    d.rectangle((30, 102, W - 30, H), fill=(30, 46, 40))
    d.line((W // 2, 102, W // 2, H), fill=(20, 28, 24), width=8)
    for sx in (40, W // 2 + 12):
        d.rectangle((sx, 140, sx + 76, 300), fill=(46, 62, 54), outline=(22, 32, 28), width=4)
        d.rectangle((sx, 322, sx + 76, 492), fill=(46, 62, 54), outline=(22, 32, 28), width=4)
    _ruido(im, 2.0, rng, (256, 64, 24)).save(DADOS / "marco-porta-colonial.png")

    vinho = np.array(im)
    madeira = vinho[:, :, 0] < 100
    vinho[madeira, 0] = vinho[madeira, 0] * 3
    vinho[madeira, 1] //= 2
    Image.fromarray(vinho).save(DADOS / "marco-porta-vinho.png")

    # 7) Óculo circular colonial (laterais da Cadeia Velha)
    im = Image.new("RGB", (256, 256), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.ellipse((24, 24, 232, 232), fill=(176, 152, 126))
    d.ellipse((46, 46, 210, 210), fill=(34, 42, 40))
    d.line((128, 46, 128, 210), fill=(22, 26, 26), width=8)
    d.line((46, 128, 210, 128), fill=(22, 26, 26), width=8)
    _ruido(im, 2.0, rng, (256, 64, 24)).save(DADOS / "marco-oculo-colonial.png")

    # 8) Janela ogival neogótica (Basílica do Embaré)
    im = Image.new("RGB", (W, H), (128, 138, 148))
    d = ImageDraw.Draw(im)
    arco = [(30, 195), (38, 135), (62, 82), (96, 42), (128, 18), (160, 42), (194, 82), (218, 135), (226, 195), (226, H - 18), (30, H - 18)]
    d.polygon(arco, fill=(88, 96, 106), outline=(170, 176, 182))
    inner = [(46, 198), (52, 142), (72, 95), (102, 58), (128, 38), (154, 58), (184, 95), (204, 142), (210, 198), (210, H - 34), (46, H - 34)]
    d.polygon(inner, fill=(44, 58, 72))
    # Vitral colorido sutil + mainel central neogótico
    d.ellipse((98, 90, 158, 150), fill=(156, 128, 76), outline=(38, 44, 50), width=6)
    d.line((128, 150, 128, H - 34), fill=(68, 76, 84), width=10)
    for y in (230, 310, 390):
        d.line((46, y, 210, y), fill=(48, 56, 64), width=6)
    _ruido(im, 2.5, rng, (256, 64, 24)).save(DADOS / "marco-janela-gotica.png")

    # 9) Portal ogival neogótico (Basílica do Embaré)
    im = Image.new("RGB", (W, H), (128, 138, 148))
    d = ImageDraw.Draw(im)
    for k, cor in enumerate(((162, 166, 170), (112, 118, 124), (78, 84, 90))):
        pad = 12 + k * 14
        poly = [(pad, 210), (pad + 10, 140), (pad + 38, 80), (128, 14 + k * 18), (W - pad - 38, 80), (W - pad - 10, 140), (W - pad, 210), (W - pad, H), (pad, H)]
        d.polygon(poly, fill=cor)
    # Tímpano esculpido + portas de madeira escura
    d.polygon([(62, 210), (74, 150), (128, 74), (182, 150), (194, 210)], fill=(156, 150, 138))
    d.rectangle((62, 214, 194, H), fill=(66, 44, 32))
    d.line((128, 214, 128, H), fill=(36, 22, 16), width=8)
    _ruido(im, 2.5, rng, (256, 64, 24)).save(DADOS / "marco-porta-gotica.png")

    # 10) Rosácea circular neogótica (Basílica do Embaré)
    S = 512
    im = Image.new("RGB", (S, S), (128, 138, 148))
    d = ImageDraw.Draw(im)
    d.ellipse((14, 14, S - 14, S - 14), fill=(160, 156, 144), outline=(74, 82, 90), width=8)
    d.ellipse((42, 42, S - 42, S - 42), fill=(52, 68, 86), outline=(146, 142, 128), width=10)
    # 12 pétalas de vitral
    for i in range(12):
        ang = i * 2 * math.pi / 12.0
        px = 256 + 132 * math.cos(ang)
        py = 256 + 132 * math.sin(ang)
        cor = (176, 136, 74) if i % 2 == 0 else (76, 118, 148)
        d.ellipse((px - 32, py - 32, px + 32, py + 32), fill=cor, outline=(170, 166, 154), width=6)
        x2 = 256 + 206 * math.cos(ang)
        y2 = 256 + 206 * math.sin(ang)
        d.line((256, 256, x2, y2), fill=(162, 158, 146), width=10)
    d.ellipse((196, 196, 316, 316), fill=(184, 148, 84), outline=(162, 158, 146), width=12)
    d.ellipse((228, 228, 284, 284), fill=(62, 86, 116), outline=(182, 176, 160), width=6)
    _ruido(im, 2.5, rng).save(DADOS / "marco-rosacea.png")

    # 11) Parede verde com frisos horizontais (Aquário Municipal)
    im = Image.new("RGB", (512, 512), (56, 114, 62))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 64):
        d.line((0, y, 512, y), fill=(40, 86, 46), width=5)
        d.line((0, y + 5, 512, y + 5), fill=(76, 136, 80), width=3)
    _ruido(im, 3.0, rng).save(DADOS / "marco-aquario-parede.png")

    # 12) Letreiro curvo "AQUÁRIO DE SANTOS" com peixes estilizados
    PW, PH = 1024, 384
    im = Image.new("RGB", (PW, PH), (56, 114, 62))
    d = ImageDraw.Draw(im)
    # Faixa perfurada superior característica do Aquário de Santos
    d.rectangle((0, 14, PW, 46), fill=(214, 212, 198))
    for x in range(12, PW, 24):
        d.rectangle((x, 20, x + 12, 40), fill=(42, 62, 46))
    for y in (96, 184, 272, 356):
        d.line((0, y, PW, y), fill=(40, 86, 46), width=4)
    f_sub = _fonte(52, True)
    f_big = _fonte(102, True)
    d.text((PW // 2, 128), "AQUÁRIO DE", fill=(238, 240, 232), font=f_sub, anchor="mm")
    d.text((PW // 2, 214), "SANTOS", fill=(246, 248, 240), font=f_big, anchor="mm")
    # Onda branca sob o nome
    pts = [(290 + t * 444, 272 + 12 * math.sin(t * math.pi * 2)) for t in np.linspace(0, 1, 24)]
    d.line(pts, fill=(232, 236, 228), width=10)
    # Dois peixinhos estilizados
    for fx, fy, s in ((455, 326, 20), (565, 314, 15)):
        d.ellipse((fx - s, fy - s * 0.65, fx + s, fy + s * 0.65), outline=(232, 236, 228), width=5)
        d.polygon([(fx + s * 0.85, fy), (fx + s * 1.55, fy - s * 0.55), (fx + s * 1.55, fy + s * 0.55)], outline=(232, 236, 228), fill=(56, 114, 62))
        d.ellipse((fx - s * 0.55, fy - 4, fx - s * 0.3, fy + 4), fill=(232, 236, 228))
    im.save(DADOS / "marco-aquario-placa.png")

    for nome, fundo, tinta, linhas in [
        ("mac-praia", "#202127", "#ffffff", ["MacLixo"]),
        ("sobremesas", "#f8f6ef", "#ae283a", ["SOBREMESAS"]),
        ("drive", "#202127", "#ffffff", ["Drive Thru"]),
        ("bonde", "#204332", "#f7d79c", ["SANTOS"]),
        ("coliseu", "#3b3937", "#ffdda4", ["TEATRO COLISEU"]),
    ]:
        placa = Image.new("RGB", (1024, 256), fundo)
        d = ImageDraw.Draw(placa)
        if nome not in ("mac-praia", "drive"):
            d.rectangle((9, 9, 1014, 246), outline=tinta, width=6)
        for i, texto in enumerate(linhas):
            fonte = _fonte(100)
            tamanho = min(140, int(93500 / d.textlength(texto, font=fonte)))
            d.text((512, (i+.5)*256/len(linhas)), texto, font=_fonte(tamanho),
                   fill=tinta, anchor="mm")
        placa.save(DADOS / f"marco-{nome}.png")

    # Placa oficial da Biblioteca Municipal Mário Faria (Posto 6), mesma identidade municipal do Cine Arte Posto 4
    im = Image.new("RGB", (1024, 344), "#fff9e9")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 305, 1024, 344), fill="#145840")
    d.polygon([(0, 305), (360, 305), (425, 344), (0, 344)], fill="#e9b34a")
    d.line((318, 41, 318, 265), fill="#b0ad95", width=3)
    d.text((670, 96), "Biblioteca Municipal", fill="#153b32", anchor="mm", font=_fonte(60))
    d.text((670, 178), "Mário Faria", fill="#153b32", anchor="mm", font=_fonte(82))
    d.text((670, 252), "Posto 6", fill="#145840", anchor="mm", font=_fonte(52))
    d.text((160, 232), "Santos", fill="#343b35", anchor="mm", font=_fonte(58))
    d.polygon([(107, 81), (212, 81), (212, 151), (160, 183), (107, 151)], fill="#b52c29")
    for x in (111, 152, 193):
        d.rectangle((x, 55, x + 16, 84), fill="#ba994f")
    d.rectangle((103, 70, 216, 88), fill="#cfad63")
    d.ellipse((133, 97, 187, 152), fill="#fff9e9")
    d.polygon([(137, 133), (181, 133), (169, 145), (147, 145)], fill="#145840")
    d.polygon([(159, 103), (159, 129), (141, 129)], fill="#b52c29")
    im.save(DADOS / "marco-placa-biblioteca.png")

    # Letreiro "POSTO 6" da torre de salvamento (idêntico ao cine-posto.png)
    im = Image.new("RGB", (640, 128), "#f4ecdc")
    d = ImageDraw.Draw(im)
    d.text((320, 65), "POSTO 6", fill="#b52c29", anchor="mm", font=_fonte(112))
    im.save(DADOS / "marco-posto6.png")

    # Cartazes culturais/literários da Biblioteca Mário Faria
    im = Image.new("RGB", (512, 640), "#f3ede0")
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 498, 626), outline="#254448", width=8)
    d.rectangle((34, 34, 478, 280), fill="#1b5448")
    d.ellipse((166, 78, 346, 238), fill="#e9b84a")
    d.polygon([(190, 210), (256, 178), (322, 210), (322, 132), (256, 162), (190, 132)], fill="#fff9e9", outline="#153b32")
    d.text((256, 348), "LEIA NA ORLA", fill="#153b32", anchor="mm", font=_fonte(48))
    d.text((256, 412), "ACERVO LIVRE", fill="#b52c29", anchor="mm", font=_fonte(38))
    d.text((256, 488), "POESIA & LITERATURA", fill="#344642", anchor="mm", font=_fonte(28))
    d.text((256, 548), "PRAIA DA APARECIDA • POSTO 6", fill="#54625e", anchor="mm", font=_fonte(22))
    im.save(DADOS / "marco-bib-cartaz.png")

    # Texturas Lote 2:
    # A) Parede acastelada do Outeiro de Santa Catarina (estuque ocre envelhecido + tijolo aparente)
    im = Image.new("RGB", (512, 512), (218, 198, 158))
    d = ImageDraw.Draw(im)
    # Manchas de tijolos aparentes nos cantos e faixas
    for r in range(16):
        y0, y1 = r * 32, (r + 1) * 32
        shift = 24 if (r % 2) else 0
        for c in range(-1, 12):
            x0 = c * 48 + shift
            # Exibe tijolo aparente nas bordas laterais e em manchas orgânicas
            if x0 < 72 or x0 > 416 or ((r * 7 + c * 13) % 19 < 3):
                dv = int(rng.integers(-16, 17))
                cor_t = (max(0, min(255, 164 + dv)), max(0, min(255, 84 + dv // 2)), max(0, min(255, 56 + dv // 3)))
                d.rectangle((x0 + 2, y0 + 2, x0 + 44, y1 - 2), fill=cor_t, outline=(188, 168, 136), width=1)
    _ruido(im, 8.0, rng, (512, 160, 48, 16)).save(DADOS / "marco-outeiro-parede.png")

    # B) Janela romântica/medieval em arco com tijolos e venezianas de madeira (Outeiro)
    W, H = 256, 512
    im = Image.new("RGB", (W, H), (218, 198, 158))
    d = ImageDraw.Draw(im)
    # Arco de tijolos aparentes
    d.pieslice((24, 24, W - 24, 192), 180, 360, fill=(158, 78, 50), outline=(112, 52, 34), width=3)
    for ang in range(192, 355, 18):
        ra = math.radians(ang)
        d.line((128, 108, 128 + 104 * math.cos(ra), 108 + 84 * math.sin(ra)), fill=(204, 184, 148), width=3)
    d.pieslice((48, 48, W - 48, 188), 180, 360, fill=(32, 36, 38))
    d.rectangle((48, 116, W - 48, H - 48), fill=(30, 34, 36), outline=(92, 62, 42), width=5)
    d.line((128, 50, 128, H - 48), fill=(104, 72, 48), width=7)
    for y in (168, 248, 328, 400):
        d.line((48, y, W - 48, y), fill=(104, 72, 48), width=5)
    # Venezianas de madeira abertas nas laterais
    for sx0, sx1 in ((8, 46), (W - 46, W - 8)):
        d.rectangle((sx0, 118, sx1, H - 50), fill=(96, 62, 38), outline=(58, 36, 22), width=3)
        for ly in range(130, H - 56, 18):
            d.line((sx0 + 4, ly, sx1 - 4, ly), fill=(62, 38, 22), width=3)
    d.rectangle((18, H - 48, W - 18, H - 20), fill=(168, 154, 128), outline=(112, 100, 82), width=3)
    _ruido(im, 3.5, rng, (256, 64, 24)).save(DADOS / "marco-outeiro-janela.png")

    # C) Concreto marítimo corroído com marcas de fôrma, ferrugem e cracas (Farol Quebrado)
    im = Image.new("RGB", (512, 512), (174, 172, 162))
    d = ImageDraw.Draw(im)
    for r in range(8):
        y0, y1 = r * 64, (r + 1) * 64
        dv = int(rng.integers(-10, 11))
        # Faixas inferiores mais escuras/esverdeadas pela maresia e limo
        limo = max(0, r - 4) * 18
        cor = (max(0, 176 + dv - limo), max(0, 174 + dv - int(limo * 0.7)), max(0, 164 + dv - limo))
        d.rectangle((0, y0, 512, y1), fill=cor)
        d.line((0, y0, 512, y0), fill=(122, 120, 112), width=3)
    # Escorridos de ferrugem do aço exposto
    for _ in range(18):
        rx = int(rng.integers(12, 500))
        ry0 = int(rng.integers(0, 180))
        ry1 = ry0 + int(rng.integers(80, 260))
        d.line((rx, ry0, rx + int(rng.integers(-6, 7)), min(511, ry1)), fill=(126, 78, 48), width=int(rng.integers(2, 6)))
    _ruido(im, 11.0, rng, (512, 160, 48, 12)).save(DADOS / "marco-concreto-mar.png")

    # D) Placa arquitetônica do Orquidário Municipal de Santos
    im = Image.new("RGB", (1024, 256), "#f6f3e8")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1024, 28), fill="#215938")
    d.rectangle((0, 228, 1024, 256), fill="#215938")
    d.rectangle((14, 14, 1009, 241), outline="#8c6d32", width=4)
    # Flor de orquídea estilizada à esquerda
    ox, oy = 112, 128
    for ang in (0, 72, 144, 216, 288):
        ra = math.radians(ang - 90)
        px, py = ox + 34 * math.cos(ra), oy + 34 * math.sin(ra)
        d.ellipse((px - 22, py - 22, px + 22, py + 22), fill="#a1357e", outline="#6d1d53", width=2)
    d.ellipse((ox - 16, oy - 16, ox + 16, oy + 16), fill="#f0c244", outline="#7a215c", width=3)
    d.text((555, 96), "ORQUIDÁRIO MUNICIPAL", fill="#1c4d30", anchor="mm", font=_fonte(62))
    d.text((555, 174), "PARQUE ZOOBOTÂNICO • SANTOS • 1945", fill="#4a5848", anchor="mm", font=_fonte(34))
    im.save(DADOS / "marco-placa-orquidario.png")

    # E) Concreto bruto aparente ripado (Escola Paulista / Centro Cultural Patrícia Galvão)
    im = Image.new("RGB", (512, 512), (162, 160, 153))
    d = ImageDraw.Draw(im)
    for r in range(16):
        y0, y1 = r * 32, (r + 1) * 32
        dv = int(rng.integers(-9, 10))
        d.rectangle((0, y0, 512, y1), fill=(162 + dv, 160 + dv, 153 + dv))
        d.line((0, y0, 512, y0), fill=(128, 126, 120), width=2)
        for tx in range(32, 512, 64):
            if r % 2 == 0:
                d.ellipse((tx - 4, y0 + 12, tx + 4, y0 + 20), fill=(112, 110, 104))
    _ruido(im, 6.5, rng, (512, 160, 48, 16)).save(DADOS / "marco-concreto-bruto.png")

    # F) Placas modernistas do Teatro Municipal Braz Cubas & Centro de Cultura Patrícia Galvão
    for arq, l1, l2 in [
        ("marco-placa-teatro-mun.png", "TEATRO MUNICIPAL BRAZ CUBAS", "CENTRO DE CULTURA PATRÍCIA GALVÃO"),
        ("marco-placa-patricia.png", "CENTRO DE CULTURA PATRÍCIA GALVÃO", "TEATRO • GALERIA DE ARTE • SANTOS"),
    ]:
        im = Image.new("RGB", (1024, 224), "#2a2e33")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 22, 224), fill="#c7392c")
        d.rectangle((10, 10, 1013, 213), outline="#9ea3a8", width=3)
        d.text((524, 78), l1, fill="#f2efe8", anchor="mm", font=_fonte(48))
        d.text((524, 154), l2, fill="#cfd3d6", anchor="mm", font=_fonte(32))
        im.save(DADOS / arq)

    # --- Texturas arquitetônicas sob medida do Lote 1 ---
    # 13) Granito vermelho apicoado do embasamento da Bolsa Oficial de Café
    im = Image.new("RGB", (512, 512), (58, 28, 26))
    d = ImageDraw.Draw(im)
    for r in range(8):
        y0, y1 = r * 64, (r + 1) * 64
        x = -int(rng.integers(0, 64))
        while x < 512:
            w = int(rng.integers(88, 152))
            dv = int(rng.integers(-18, 19))
            cor = (max(0, min(255, 128 + dv)), max(0, min(255, 66 + dv // 2)), max(0, min(255, 60 + dv // 2)))
            d.rectangle((x + 5, y0 + 5, x + w - 5, y1 - 5), fill=cor)
            d.line((x + 5, y0 + 5, x + w - 5, y0 + 5), fill=(166, 98, 90), width=3)
            d.line((x + 5, y1 - 6, x + w - 5, y1 - 6), fill=(64, 28, 26), width=3)
            d.line((x + 5, y0 + 5, x + 5, y1 - 5), fill=(156, 90, 82), width=3)
            d.line((x + w - 6, y0 + 5, x + w - 6, y1 - 5), fill=(68, 30, 28), width=3)
            x += w
    _ruido(im, 8.5, rng, (512, 256, 96, 24)).save(DADOS / "marco-bolsa-granito.png")

    # 14) Janela eclética em arco da Bolsa do Café (creme + pedra lavrada + ferro + vidro)
    W, H = 256, 512
    im = Image.new("RGB", (W, H), (229, 223, 210))
    d = ImageDraw.Draw(im)
    d.pieslice((16, 18, W - 16, 178), 180, 360, fill=(202, 194, 176), outline=(146, 138, 122), width=4)
    d.rectangle((16, 98, W - 16, H - 30), fill=(202, 194, 176), outline=(146, 138, 122), width=4)
    # Fecho de arco (pedra-chave) e pilastrinhas laterais
    d.polygon([(112, 8), (144, 8), (138, 52), (118, 52)], fill=(216, 208, 192), outline=(136, 128, 112))
    d.pieslice((34, 38, W - 34, 174), 180, 360, fill=(32, 42, 48))
    d.rectangle((34, 106, W - 34, H - 46), fill=(30, 40, 46))
    # Reflexo sutil de vidro + esquadria de madeira/ferro
    d.polygon([(46, 120), (104, 120), (62, 340), (40, 340)], fill=(52, 68, 76))
    d.line((W // 2, 42, W // 2, H - 46), fill=(72, 62, 52), width=7)
    for y in (138, 226, 314, 402):
        d.line((34, y, W - 34, y), fill=(72, 62, 52), width=6)
    # Bandeira radial em arco
    for ang in (210, 240, 270, 300, 330):
        ra = math.radians(ang)
        d.line((128, 106, 128 + 86 * math.cos(ra), 106 + 66 * math.sin(ra)), fill=(86, 74, 62), width=4)
    d.rectangle((8, H - 46, W - 8, H - 14), fill=(214, 206, 190), outline=(136, 128, 112), width=4)
    d.rectangle((24, H - 14, W - 24, H - 2), fill=(166, 158, 142))
    _ruido(im, 2.5, rng, (256, 64, 24)).save(DADOS / "marco-bolsa-janela.png")

    # 15) Portal de bronze com bandeira de vitral dourado/esmeralda (Bolsa do Café)
    im = Image.new("RGB", (W, H), (110, 58, 52))
    d = ImageDraw.Draw(im)
    d.pieslice((10, 12, W - 10, 228), 180, 360, fill=(198, 186, 162), outline=(122, 106, 86), width=6)
    d.rectangle((10, 120, W - 10, H), fill=(198, 186, 162), outline=(122, 106, 86), width=6)
    # Bandeira de vitral luminoso com brasão estilizado e ramos de café
    d.pieslice((28, 30, W - 28, 222), 180, 360, fill=(198, 164, 72), outline=(56, 44, 34), width=5)
    for ang in range(195, 355, 22):
        ra = math.radians(ang)
        d.line((128, 126, 128 + 94 * math.cos(ra), 126 + 90 * math.sin(ra)), fill=(62, 48, 34), width=3)
    d.ellipse((94, 70, 162, 138), fill=(52, 122, 82), outline=(232, 202, 104), width=5)
    d.ellipse((110, 86, 146, 122), fill=(214, 174, 68), outline=(72, 46, 26), width=3)
    # Folhas duplas de bronze trabalhado
    d.rectangle((28, 128, W - 28, H), fill=(56, 40, 28))
    d.line((W // 2, 128, W // 2, H), fill=(28, 20, 14), width=8)
    for sx in (40, W // 2 + 12):
        d.rectangle((sx, 146, sx + 74, 290), fill=(76, 56, 38), outline=(136, 106, 68), width=4)
        d.rectangle((sx + 12, 162, sx + 62, 274), fill=(92, 68, 46), outline=(42, 28, 18), width=3)
        d.rectangle((sx, 312, sx + 74, 486), fill=(70, 50, 34), outline=(136, 106, 68), width=4)
        d.ellipse((sx + 22, 376, sx + 52, 422), fill=(182, 142, 74))
    _ruido(im, 2.2, rng, (256, 64, 24)).save(DADOS / "marco-bolsa-vitral.png")

    # 16) Vitral Art Nouveau Casa Conrado (Pinacoteca Benedicto Calixto)
    im = Image.new("RGB", (W, H), (247, 246, 242))
    d = ImageDraw.Draw(im)
    d.pieslice((18, 20, W - 18, 168), 180, 360, fill=(224, 222, 214), outline=(176, 174, 166), width=4)
    d.rectangle((18, 94, W - 18, H - 18), fill=(224, 222, 214), outline=(176, 174, 166), width=4)
    d.pieslice((34, 34, W - 34, 162), 180, 360, fill=(44, 96, 112))
    d.rectangle((34, 98, W - 34, H - 32), fill=(48, 86, 98))
    # Vitral floral colorido (âmbar, esmeralda, turquesa, rubi)
    cores_vit = [(222, 168, 56), (52, 152, 114), (62, 174, 182), (176, 56, 68)]
    for i, r in enumerate((62, 44, 26)):
        d.pieslice((128 - r, 98 - r, 128 + r, 98 + r), 180, 360, fill=cores_vit[i], outline=(238, 232, 212), width=3)
    for sx in (42, 134):
        d.rectangle((sx, 108, sx + 80, H - 40), fill=(238, 198, 110), outline=(42, 52, 58), width=4)
        for row, cor in enumerate(((62, 158, 124), (218, 162, 66), (72, 168, 184), (176, 68, 72), (62, 148, 108))):
            y0 = 116 + row * 72
            d.rectangle((sx + 8, y0, sx + 72, y0 + 60), fill=cor, outline=(242, 238, 224), width=3)
            d.ellipse((sx + 24, y0 + 14, sx + 56, y0 + 46), fill=(244, 214, 128), outline=(58, 48, 42), width=2)
    d.line((W // 2, 96, W // 2, H - 32), fill=(244, 242, 236), width=8)
    _ruido(im, 1.8, rng, (256, 64, 24)).save(DADOS / "marco-pinacoteca-vitral.png")

    # 17) Escudo & fachada emblemática alvinegra (Vila Belmiro)
    EW, EH = 512, 256
    im = Image.new("RGB", (EW, EH), (242, 242, 238))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, EW, 26), fill=(22, 24, 28))
    d.rectangle((0, EH - 26, EW, EH), fill=(22, 24, 28))
    # Escudo estilizado Santos F.C. central
    sh = [(216, 46), (296, 46), (296, 134), (256, 186), (216, 134)]
    d.polygon(sh, fill=(24, 24, 28), outline=(228, 228, 222))
    for k in range(4):
        sx = 224 + k * 17
        if k % 2 == 0:
            d.rectangle((sx, 54, sx + 10, 152), fill=(242, 242, 238))
    d.rectangle((216, 46, 296, 86), fill=(242, 242, 238), outline=(24, 24, 28), width=4)
    d.text((256, 66), "S.F.C.", font=_fonte(22), fill=(22, 24, 28), anchor="mm")
    d.text((256, 208), "ESTÁDIO URBANO CALDEIRA • VILA BELMIRO", font=_fonte(18), fill=(20, 22, 26), anchor="mm")
    d.text((108, 118), "1916", font=_fonte(46), fill=(24, 24, 28), anchor="mm")
    d.text((404, 118), "SANTOS", font=_fonte(32), fill=(24, 24, 28), anchor="mm")
    im.save(DADOS / "marco-vila-escudo.png")

    # 18) Painel acústico ripado em madeira ipê (Concha Acústica)
    im = Image.new("RGB", (512, 512), (62, 42, 26))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 16):
        dv = int(rng.integers(-12, 13))
        cor = (max(0, min(255, 162 + dv)), max(0, min(255, 112 + dv // 2)), max(0, min(255, 68 + dv // 3)))
        d.rectangle((x + 2, 0, x + 13, 512), fill=cor)
        d.line((x + 2, 0, x + 2, 512), fill=(min(255, cor[0] + 24), min(255, cor[1] + 18), min(255, cor[2] + 10)), width=1)
        d.line((x + 13, 0, x + 13, 512), fill=(44, 28, 18), width=2)
    for y in (128, 256, 384):
        d.line((0, y, 512, y), fill=(52, 34, 22), width=3)
    _ruido(im, 4.0, rng, (512, 128, 32, 12)).save(DADOS / "marco-concha-painel.png")

    # 19) Placa discreta de bronze no muro do jardim da Pinacoteca Benedicto Calixto
    im = Image.new("RGB", (512, 256), (52, 42, 30))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 501, 245), outline=(206, 174, 96), width=5)
    d.rectangle((20, 20, 491, 235), outline=(146, 122, 68), width=2)
    d.text((256, 76), "PINACOTECA", font=_fonte(48), fill=(236, 208, 126), anchor="mm")
    d.text((256, 134), "BENEDICTO CALIXTO", font=_fonte(34), fill=(244, 232, 192), anchor="mm")
    d.text((256, 190), "FUNDAÇÃO • 1900", font=_fonte(24), fill=(198, 172, 108), anchor="mm")
    im.save(DADOS / "marco-placa-pinacoteca.png")

    # Inscrições resumidas para leitura em jogo.
    for nome, fundo, tinta, linhas in [
        ("iemanja", "#f1ebd9", "#4b584f", [("IEMANJÁ", 86), ("RAINHA DO MAR", 47), ("PRAÇA LUIZ LA SCALA", 34)]),
        ("zito", "#232630", "#f4f0e9", [("ZITO", 115), ("JOSÉ ELY DE MIRANDA", 35), ("ETERNO CAPITÃO", 42), ("SANTOS F.C.", 40), ("1952 – 1967", 32)]),
        ("portuario", "#443d32", "#e8d2ac", [("O PORTUÁRIO", 56), ("SANTOS", 42), ("1996", 36)]),
    ]:
        im = Image.new("RGB", (512, 512), fundo)
        d = ImageDraw.Draw(im)
        if nome != "zito":
            d.rectangle((10, 10, 501, 501), outline=tinta, width=4)
        for i, (texto, tamanho) in enumerate(linhas):
            d.text((256, 86+i*350/(len(linhas)-1)), texto, font=_fonte(tamanho), fill=tinta, anchor="mm")
        im.save(DADOS / f"marco-placa-{nome}.png")

    relogio = Image.new("RGB", (256, 256), "#e8bc71")
    d = ImageDraw.Draw(relogio)
    d.ellipse((6, 6, 250, 250), fill="#fff8df", outline="#554539", width=10)
    for a in np.arange(12)*np.pi/6:
        x, y = np.cos(a), np.sin(a)
        d.line((128+x*90, 128+y*90, 128+x*106, 128+y*106), fill="#41372f", width=6)
    d.line((79, 96, 128, 128, 204, 83), fill="#282420", width=9)
    relogio.save(DADOS / "marco-relogio.png")


def _fmt(v: float) -> str:
    return f"{float(v):.3f}".rstrip("0").rstrip(".") or "0"


def _hex(c) -> str:
    if isinstance(c, int):
        return f"0x{c:06x}"
    s = str(c).strip()
    if s.startswith("#"):
        return f"0x{s[1:]}"
    if s.startswith("0x"):
        return s
    return f"0x{s}"


MALHAS_USADAS: dict[str, None] = {}


def gravar_malhas() -> None:
    """Junta em dados/marcos.bin as malhas de marcos_3d/malhas/ usadas pelos modelos (cor e sombra por vértice).

    marcos_malhas.h guarda só os nomes. Formato: "GRBM", quantidade e soma de verificação; depois, por malha,
    vértices, índices e unidade em micrômetros, seguidos das cores (int32), posições (3 int16) e índices (uint16).
    """
    corpo = bytearray(); ln = ["// ARQUIVO GERADO AUTOMATICAMENTE por compilar_marcos.py. As malhas ficam em dados/marcos.bin.", "namespace malhas {",
                               "struct Malha{const short* v;const int* c;const unsigned short* f;int n;double u;};"]
    for nome in MALHAS_USADAS:
        m = json.loads((MARCOS_DIR / "malhas" / f"{nome}.json").read_text(encoding="utf-8"))
        maior = max(map(abs, m["v"]))
        div = max(1, math.ceil(maior / 32000))
        if len(m["c"]) > 65535:
            raise ValueError(f"Malha grande demais: {nome}")
        corpo += struct.pack("<3I", len(m["c"]), len(m["f"]), div * 1000)
        corpo += np.array(m["c"], "<i4").tobytes() + np.array([round(x / div) for x in m["v"]], "<i2").tobytes() + np.array(m["f"], "<u2").tobytes()
        corpo += b"\0" * (-len(corpo) % 4)
    soma = zlib.crc32(corpo)
    OUT_MALHAS_BIN.write_bytes(b"GRBM" + struct.pack("<2I", len(MALHAS_USADAS), soma) + corpo)
    ln.append(f"static Malha todas[{max(1, len(MALHAS_USADAS))}];")
    ln.extend(f"static const Malha &{nome}=todas[{i}];" for i, nome in enumerate(MALHAS_USADAS))
    ln.extend(["bool carregar(){", ' static vector<char> d;ifstream f("dados/marcos.bin",ios::binary);d.assign(istreambuf_iterator<char>(f),{});',
               " size_t p=12;unsigned h[3];", f' if(d.size()<p||memcmp(d.data(),"GRBM",4)||(memcpy(h,&d[4],8),h[0]!={len(MALHAS_USADAS)}u||h[1]!={soma}u))throw runtime_error("dados/marcos.bin não combina com esta versão do jogo");',
               f" for(int i=0;i<{len(MALHAS_USADAS)};i++){{", '  if(p+12>d.size())throw runtime_error("dados/marcos.bin incompleto");', "  memcpy(h,&d[p],12);p+=12;size_t t=(h[0]*10ull+h[1]*2ull+3)&~size_t(3);",
               '  if(p+t>d.size())throw runtime_error("dados/marcos.bin incompleto");',
               "  todas[i]={(const short*)&d[p+h[0]*4ull],(const int*)&d[p],(const unsigned short*)&d[p+h[0]*10ull],int(h[1]),h[2]/1e6};p+=t;", " }", " return true;", "}"])
    ln.append("}")
    ln.extend(["void malhaM(const malhas::Malha &m,double x,double y,double z,double giro,double esc,double luz,GLuint tex=0,double uv=6){",
               " static const bool pronto=malhas::carregar();(void)pronto;",
               " double c=cos(giro*PI/180)*esc*m.u,s=sin(giro*PI/180)*esc*m.u;",
               " if(tex){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,tex);}glBegin(GL_TRIANGLES);",
               " for(int i=0;i<m.n;i++){int k=m.f[i];double a=m.v[k*3],b=m.v[k*3+1];color(m.c[k],luz);double h=m.v[k*3+2]*esc*m.u;",
               "  if(tex&&uv<0)glTexCoord2d(a*m.u/-uv,b*m.u/-uv);else if(tex)glTexCoord2d((a*.83-b*.56)*m.u/uv,-h/uv);",  # uv negativo: chão, visto de cima
               "  v({x+a*c-b*s,y+a*s+b*c},z+h);}",
               " glEnd();if(tex)glDisable(GL_TEXTURE_2D);", "}"])
    OUT_MALHAS.write_text("\n".join(ln) + "\n", encoding="utf-8")


def _emit_prim(p: dict, perto_only_wrap: bool = False) -> list[str]:
    tipo = p["tipo"]
    out: list[str] = []
    if p.get("somente_perto") and not perto_only_wrap:
        out.append(" if(perto){")
        out.extend(" " + ln for ln in _emit_prim(p, True))
        out.append(" }")
        return out

    if p.get("somente_longe"):
        out.append(" if(!perto){")
        out.extend(" " + ln for ln in _emit_prim({**p, "somente_longe": False}, True))
        out.append(" }")
        return out

    if tipo == "bloco":
        x, y, z = _fmt(p["x"]), _fmt(p["y"]), _fmt(p["z"])
        l, w, h = _fmt(p["l"]), _fmt(p["w"]), _fmt(p["h"])
        cor = _hex(p["cor"])
        lf = _fmt(p.get("luz_frente", 0.90))
        rot = float(p.get("rot_z", 0.0))
        if abs(rot) > 1e-4:
            out.append(f" glPushMatrix();glTranslated({x},{y},0);glRotated({_fmt(rot)},0,0,1);blocoM(0,0,{z},{l},{w},{h},{cor},{lf});glPopMatrix();")
        else:
            out.append(f" blocoM({x},{y},{z},{l},{w},{h},{cor},{lf});")
    elif tipo == "cilindro":
        x, y = _fmt(p["x"]), _fmt(p["y"])
        z0, z1 = _fmt(p["z0"]), _fmt(p["z1"])
        r0, r1 = _fmt(p["r0"]), _fmt(p.get("r1", p["r0"]))
        n = int(p.get("lados", 24))
        cor = _hex(p.get("cor", "#ffffff"))
        luz = _fmt(p.get("luz", 1.0))
        tex = p.get("tex")
        if tex:
            urep, vrep = _fmt(p.get("u_rep", 4.0)), _fmt(p.get("v_rep", 1.0))
            out.append(f" cilindroTex({{{x},{y}}},{z0},{z1},{r0},{r1},{n},tex_{tex},{urep},{vrep},{luz});")
        else:
            out.append(f" cilindroCor({{{x},{y}}},{z0},{z1},{r0},{r1},{n},{cor},{luz});")
    elif tipo == "oval":
        out.append(" oval(" + ",".join(_fmt(p[k]) for k in ("x", "y", "z", "rx", "ry", "rz")) + f",{_hex(p['cor'])});")
    elif tipo == "malha":
        MALHAS_USADAS.setdefault(p["arq"], None)
        out.append(f" malhaM(malhas::{p['arq']},{_fmt(p['x'])},{_fmt(p['y'])},{_fmt(p['z'])},{_fmt(p.get('giro', 0))},{_fmt(p.get('escala', 1))},{_fmt(p.get('luz', 1))}" + (f",tex_{p['tex']},{_fmt(p.get('escala_uv', 6))}" if p.get("tex") else "") + ");")
        if p.get("sem_bruma"):  # relevo com a mesma nitidez dos morros do jogo
            out[-1] = " glDisable(GL_FOG);" + out[-1].strip() + "glEnable(GL_FOG);"
    elif tipo == "piso":
        out.append(" pisoM(" + ",".join(_fmt(p[k]) for k in ("x0", "x1", "y0", "y1", "z")) + f",tex_{p['tex']},{_fmt(p.get('escala_uv', 4))});")
    elif tipo == "prisma":
        # Base convexa, com as paredes viradas para fora do sentido dos pontos.
        pts = [f"{{{_fmt(x)},{_fmt(y)}}}" for x, y in p["pts"]]
        tex = f"tex_{p['tex']}" if p.get("tex") else "0"
        out.append(
            f" prismaM({{{','.join(pts)}}},{_fmt(p['z0'])},{_fmt(p['z1'])},{tex},{_hex(p.get('cor', '#ffffff'))},"
            f"{_hex(p['cor_topo'])},{_fmt(p.get('escala_uv', 6))});"
        )
    elif tipo == "anel":
        out.append(
            f" anelM({{{_fmt(p['x'])},{_fmt(p['y'])}}},{_fmt(p['z0'])},{_fmt(p['z1'])},"
            f"{_fmt(p['r_in'])},{_fmt(p['r_out'])},{int(p.get('lados', 28))},{_hex(p['cor'])},{_fmt(p.get('luz', 1.0))});"
        )
    elif tipo == "ramo":
        ax, ay, az = p["a"]
        bx, by, bz = p["b"]
        r0 = _fmt(p["r0"])
        r1 = _fmt(p.get("r1", p["r0"]))
        out.append(
            f" ramo({{{_fmt(ax)},{_fmt(ay)}}},{_fmt(az)},{{{_fmt(bx)},{_fmt(by)}}},{_fmt(bz)},"
            f"{r0},{r1},{_hex(p['cor'])},{int(p.get('lados', 8))});"
        )
    elif tipo == "telhado":
        tex = f"tex_{p['tex']}" if p.get("tex") else "0"
        forma = p.get("forma", "hipped")
        cor = _hex(p.get("cor", "#a84226"))
        recuo = _fmt(p.get("recuo", 6.0))
        luz = _fmt(p.get("luz", 1.0))
        if forma == "piramide":
            out.append(
                f" telhadoPiramide({_fmt(p['x0'])},{_fmt(p['x1'])},{_fmt(p['y0'])},{_fmt(p['y1'])},"
                f"{_fmt(p['z0'])},{_fmt(p['z1'])},{tex},{cor},{luz});"
            )
        elif forma == "gable":
            out.append(
                f" telhadoGable({_fmt(p['x0'])},{_fmt(p['x1'])},{_fmt(p['y0'])},{_fmt(p['y1'])},"
                f"{_fmt(p['z0'])},{_fmt(p['z1'])},{tex},{cor},{luz});"
            )
        else:
            out.append(
                f" telhadoHipped({_fmt(p['x0'])},{_fmt(p['x1'])},{_fmt(p['y0'])},{_fmt(p['y1'])},"
                f"{_fmt(p['z0'])},{_fmt(p['z1'])},{recuo},{tex},{cor},{luz});"
            )
    elif tipo == "painel":
        ax, ay = p["a"]
        bx, by = p["b"]
        off = _fmt(p.get("off", 0.06))
        u0, u1 = _fmt(p.get("u0", 0.0)), _fmt(p.get("u1", 1.0))
        v0, v1 = _fmt(p.get("v0", 1.0)), _fmt(p.get("v1", 0.0))
        luz = _fmt(p.get("luz", 1.0))
        out.append(
            f" painelOff(tex_{p['tex']},{{{_fmt(ax)},{_fmt(ay)}}},{{{_fmt(bx)},{_fmt(by)}}},"
            f"{_fmt(p['z0'])},{_fmt(p['z1'])},{off},{u0},{u1},{v0},{v1},{luz});"
        )
    elif tipo == "painel_curvo":
        out.append(
            f" painelCurvo(tex_{p['tex']},{{{_fmt(p['x'])},{_fmt(p['y'])}}},{_fmt(p['r'])},"
            f"{_fmt(p['z0'])},{_fmt(p['z1'])},{_fmt(p['ang0'])},{_fmt(p['ang1'])},"
            f"{int(p.get('segs', 18))},{_fmt(p.get('luz', 1.0))});"
        )
    elif tipo == "parede_escotilhas":
        ax, ay = p["a"]
        bx, by = p["b"]
        out.append(
            f" paredeEscotilhas({{{_fmt(ax)},{_fmt(ay)}}},{{{_fmt(bx)},{_fmt(by)}}},"
            f"{_fmt(p['z0'])},{_fmt(p['z1'])},{_fmt(p.get('esp', 0.45))},{_hex(p['cor'])},"
            f"{int(p['qtd'])},{_fmt(p['raio'])},{_fmt(p.get('luz', 1.0))});"
        )
    elif tipo == "frontao":
        forma = 1 if p.get("forma") == "ogival" else 0
        cor = _hex(p.get("cor", "#e8e4da"))
        cor_b = _hex(p.get("cor_borda", cor))
        out.append(
            f" frontaoM({forma},{_fmt(p['x'])},{_fmt(p['y'])},{_fmt(p['z0'])},{_fmt(p['z1'])},"
            f"{_fmt(p['largura'])},{_fmt(p.get('esp', 0.6))},{cor},{cor_b});"
        )
    elif tipo in ("iemanja", "zito", "portuario"):
        out.append(f" esculturas::{tipo}(perto);")
    elif tipo in ("imigracao", "maes", "memorial"):
        out.append(f" monumentos::{tipo}(perto);")
    elif tipo == "fonte_sapo":
        out.append(" sapo::modelo(perto);")
    elif tipo in ("bolsa_cafe", "pinacoteca", "vila_belmiro", "concha_acustica"):
        out.append(f" lote1::{tipo}(perto);")
    elif tipo in ("biblioteca_mario_faria", "outeiro_santa_catarina", "farol_quebrado", "orquidario", "teatro_municipal", "teatro_patricia"):
        out.append(f" lote2::{tipo}(perto);")
    elif tipo == "agua":
        out.append(
            f" aguaM({_fmt(p['x0'])},{_fmt(p['x1'])},{_fmt(p['y0'])},{_fmt(p['y1'])},"
            f"{_fmt(p['z'])},{_hex(p.get('cor', '#3fa8ad'))},{_fmt(p.get('alfa', 0.80))});"
        )
    elif tipo == "fachada":
        ax, ay = p["a"]
        bx, by = p["b"]
        z0, z1 = _fmt(p["z0"]), _fmt(p["z1"])
        luz = _fmt(p.get("luz", 1.0))
        a_s = f"{{{_fmt(ax)},{_fmt(ay)}}}"
        b_s = f"{{{_fmt(bx)},{_fmt(by)}}}"
        if p.get("tex_parede"):
            esc = _fmt(p.get("escala_uv", 6.0))
            out.append(f" paredeTex(tex_{p['tex_parede']},{a_s},{b_s},{z0},{z1},{esc},{luz});")
        else:
            out.append(f" color({_hex(p.get('cor_parede', '#f0ece4'))},{luz});quad({a_s},{b_s},{z0},{z1});")
        if p.get("embasamento"):
            e = p["embasamento"]
            out.append(f" faixaM({a_s},{b_s},{z0},{_fmt(float(p['z0']) + float(e['h']))},{_fmt(e.get('saliencia', 0.10))},{_hex(e['cor'])},{luz});")
        if p.get("friso"):
            fr = p["friso"]
            out.append(f" faixaM({a_s},{b_s},{_fmt(fr['z0'])},{_fmt(fr['z1'])},{_fmt(fr.get('saliencia', 0.14))},{_hex(fr['cor'])},{luz});")
        if p.get("cimalha"):
            cm = p["cimalha"]
            out.append(f" faixaM({a_s},{b_s},{_fmt(cm['z0'])},{_fmt(cm['z1'])},{_fmt(cm.get('saliencia', 0.24))},{_hex(cm['cor'])},{luz});")
        if p.get("platibanda"):
            pl = p["platibanda"]
            ph = float(pl["h"])
            pz1 = float(p["z1"]) + ph
            out.append(f" faixaM({a_s},{b_s},{z1},{_fmt(pz1)},{_fmt(pl.get('saliencia', 0.16))},{_hex(pl['cor'])},{luz});")
            if pl.get("ameias"):
                out.append(f" ameiasM({a_s},{b_s},{_fmt(pz1)},{_fmt(pl.get('saliencia', 0.16))},{_hex(pl['cor'])},perto);")
        if p.get("pilastras"):
            pi = p["pilastras"]
            cond = " if(perto)" if pi.get("somente_perto", False) else ""
            out.append(
                f"{cond} pilastrasM({a_s},{b_s},{int(pi['qtd'])},{_fmt(pi['z0'])},{_fmt(pi['z1'])},"
                f"{_fmt(pi.get('saliencia', 0.12))},{_fmt(pi.get('largura', 0.34))},{_hex(pi['cor'])},{luz});"
            )
        for j in p.get("janelas", []):
            cond = " if(perto)" if j.get("somente_perto", False) else ""
            sac = _hex(j["sacada_cor"]) if j.get("sacada_cor") else "-1"
            out.append(
                f"{cond} serieVaos(tex_{j['tex']},{a_s},{b_s},{int(j['qtd'])},{_fmt(j['w'])},"
                f"{_fmt(j['z0'])},{_fmt(j['z1'])},{_fmt(j.get('off', 0.08))},{sac},{luz},perto);"
            )
    else:
        raise ValueError(f"Tipo de primitiva desconhecido: {tipo}")
    return out


def gerar_header(specs: list[dict]) -> None:
    linhas: list[str] = [
        "// ARQUIVO GERADO AUTOMATICAMENTE por compilar_marcos.py — não edite à mão.",
        "// Edite marcos_3d/*.json e execute: python3 compilar_marcos.py",
        "namespace marcos {",
    ]

    # Declarações de textura
    tex_nomes = list(TEXTURAS.keys()) + ["cine_salva", "cine_pedra", "cine_reboco"]
    linhas.append("GLuint " + ",".join(f"tex_{k}=0" for k in tex_nomes) + ";")
    linhas.append("bool carregado=false;")
    linhas.append("void carregarTexturas(){")
    linhas.append(" if(carregado)return;")
    linhas.append(" carregado=true;")
    for k, (arq, rep) in TEXTURAS.items():
        nome_sem_ext = arq[:-4]
        linhas.append(f' tex_{k}=material("{nome_sem_ext}",{"true" if rep else "false"});')
    linhas.append(' tex_cine_salva=material("cine-salva",false);')
    linhas.append(' tex_cine_pedra=material("cine-pedra",true);')
    linhas.append(' tex_cine_reboco=material("cine-reboco",true);')
    linhas.append("}")

    # Primitivas auxiliares compatíveis com OpenGL nativo e wasm/grafico.h
    linhas.extend([
        "void blocoM(double x,double y,double z,double l,double w,double h,int c,double lf=.90){",
        " P a{x-l/2,y-w/2},b{x+l/2,y-w/2},d{x-l/2,y+w/2},e{x+l/2,y+w/2};",
        " color(c,.86);quad(a,b,z,z+h);color(c,lf);quad(d,e,z,z+h);",
        " color(c,.80);quad(a,d,z,z+h);color(c,.95);quad(b,e,z,z+h);",
        " color(c,1.03);glBegin(GL_QUADS);v(a,z+h);v(b,z+h);v(e,z+h);v(d,z+h);glEnd();",
        "}",
        "void cilindroCor(P p,double z0,double z1,double r0,double r1,int n,int c,double luz=1){",
        " glBegin(GL_QUAD_STRIP);",
        " for(int i=0;i<=n;i++){P d=dir(i*2*PI/n);color(c,luz*(.86-.14*d.y+.08*d.x));v(p+d*r0,z0);v(p+d*r1,z1);}",
        " glEnd();",
        " if(r1>.01){color(c,luz*1.04);glBegin(GL_POLYGON);for(int i=0;i<n;i++)v(p+dir(i*2*PI/n)*r1,z1);glEnd();}",
        "}",
        "void cilindroTex(P p,double z0,double z1,double r0,double r1,int n,GLuint id,double uRep,double vRep,double luz=1){",
        " glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);",
        " glBegin(GL_QUAD_STRIP);",
        " for(int i=0;i<=n;i++){double t=double(i)/n;P d=dir(t*2*PI);glTexCoord2d(t*uRep,vRep);v(p+d*r0,z0);glTexCoord2d(t*uRep,0);v(p+d*r1,z1);}",
        " glEnd();glDisable(GL_TEXTURE_2D);",
        " if(r1>.01){color(0xb0b4aa,luz*.9);glBegin(GL_POLYGON);for(int i=0;i<n;i++)v(p+dir(i*2*PI/n)*r1,z1);glEnd();}",
        "}",
        "void anelM(P p,double z0,double z1,double ri,double ro,int n,int c,double luz=1){",
        " glBegin(GL_QUAD_STRIP);",
        " for(int i=0;i<=n;i++){P d=dir(i*2*PI/n);color(c,luz*(.90-.12*d.y));v(p+d*ro,z0);v(p+d*ro,z1);}",
        " glEnd();glBegin(GL_QUAD_STRIP);",
        " for(int i=0;i<=n;i++){P d=dir(i*2*PI/n);color(c,luz*.78);v(p+d*ri,z0);v(p+d*ri,z1);}",
        " glEnd();color(c,luz*1.05);glBegin(GL_QUAD_STRIP);",
        " for(int i=0;i<=n;i++){P d=dir(i*2*PI/n);v(p+d*ri,z1);v(p+d*ro,z1);}",
        " glEnd();",
        "}",
        "void painelOff(GLuint id,P a,P b,double z0,double z1,double off,double u0,double u1,double v0,double v1,double luz){",
        " P d=b-a;double l=d.len();if(l<.01)return;P n=d.right()*(off/l);",
        " P p0=a+n,p1=b+n;",
        " glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);",
        " glBegin(GL_QUADS);",
        " glTexCoord2d(u0,v0);v(p0,z0);glTexCoord2d(u1,v0);v(p1,z0);",
        " glTexCoord2d(u1,v1);v(p1,z1);glTexCoord2d(u0,v1);v(p0,z1);",
        " glEnd();glDisable(GL_TEXTURE_2D);",
        "}",
        "void painelCurvo(GLuint id,P c,double r,double z0,double z1,double ang0,double ang1,int segs,double luz){",
        " glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);",
        " glBegin(GL_QUAD_STRIP);",
        " for(int i=0;i<=segs;i++){double t=double(i)/segs;double a=(ang0+(ang1-ang0)*t)*PI/180.;P q=c+dir(a)*r;",
        "  glTexCoord2d(t,1);v(q,z0);glTexCoord2d(t,0);v(q,z1);}",
        " glEnd();glDisable(GL_TEXTURE_2D);",
        "}",
        "void paredeTex(GLuint id,P a,P b,double z0,double z1,double esc,double luz){",
        " double l=(b-a).len();",
        " painelOff(id,a,b,z0,z1,0,0,l/esc,(z1-z0)/esc,0,luz);",
        "}",
        "void prismaM(const vector<P> &pts,double z0,double z1,GLuint id,int c,int topo,double esc){",
        " for(size_t i=0;i<pts.size();i++){P a=pts[i],b=pts[(i+1)%pts.size()],n=(b-a).right()*(1/(b-a).len());double luz=.92-.05*n.x+.07*n.y;",
        "  if(id)paredeTex(id,a,b,z0,z1,esc,luz);else{color(c,luz);quad(a,b,z0,z1);}}",
        " color(topo,1.02);glBegin(GL_POLYGON);for(P p:pts)v(p,z1);glEnd();",
        "}",
        "void pisoM(double x0,double x1,double y0,double y1,double z,GLuint id,double esc){",
        " glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,1);glBegin(GL_QUADS);",
        " glTexCoord2d(x0/esc,y0/esc);v({x0,y0},z);glTexCoord2d(x1/esc,y0/esc);v({x1,y0},z);glTexCoord2d(x1/esc,y1/esc);v({x1,y1},z);glTexCoord2d(x0/esc,y1/esc);v({x0,y1},z);",
        " glEnd();glDisable(GL_TEXTURE_2D);",
        "}",
        "void faixaM(P a,P b,double z0,double z1,double sal,int c,double luz){",
        " P d=b-a;double l=d.len();if(l<.01)return;P n=d.right()*(sal/l);P A=a+n,B=b+n;",
        " color(c,luz);quad(A,B,z0,z1);",
        " color(c,luz*1.06);glBegin(GL_QUADS);v(a,z1);v(b,z1);v(B,z1);v(A,z1);glEnd();",
        " color(c,luz*.76);glBegin(GL_QUADS);v(a,z0);v(b,z0);v(B,z0);v(A,z0);glEnd();",
        "}",
        "void ameiasM(P a,P b,double zBase,double off,int c,bool perto){",
        " double l=(b-a).len();if(l<.8)return;P u=(b-a)*(1/l),n=u.right();",
        " int qtd=max(1,int(l/(perto?1.0:1.9)));",
        " for(int i=0;i<qtd;i++){P p=a+u*((i+.5)*l/qtd),q=p+n*off;P p0=p-u*.20,p1=p+u*.20,q0=q-u*.20,q1=q+u*.20;",
        "  color(c,1.02);quad(q0,q1,zBase,zBase+.30);quad(p0,p1,zBase,zBase+.30);",
        "  color(c,.90);quad(p0,q0,zBase,zBase+.30);quad(p1,q1,zBase,zBase+.30);",
        "  color(c,1.06);glBegin(GL_QUADS);v(p0,zBase+.30);v(p1,zBase+.30);v(q1,zBase+.30);v(q0,zBase+.30);glEnd();}",
        "}",
        "void pilastrasM(P a,P b,int qtd,double z0,double z1,double sal,double larg,int c,double luz){",
        " P d=b-a;double l=d.len();if(l<.5||qtd<1)return;P u=d*(larg*.5/l),n=d.right()*(sal/l);",
        " for(int i=0;i<=qtd;i++){P p=a+d*(double(i)/qtd);P p0=p-u,p1=p+u,q0=p0+n,q1=p1+n;",
        "  color(c,luz*.96);quad(q0,q1,z0,z1);color(c,luz*.84);quad(p0,q0,z0,z1);quad(p1,q1,z0,z1);}",
        "}",
        "void serieVaos(GLuint id,P a,P b,int qtd,double w,double z0,double z1,double off,int sacCor,double luz,bool perto){",
        " P d=b-a;double l=d.len();if(l<.2||qtd<1)return;double ht=w/l;P n=d.right()*(1/l);",
        " for(int i=0;i<qtd;i++){double tc=(i+.5)/qtd,t0=tc-ht*.5,t1=tc+ht*.5;",
        "  painelOff(id,a+d*t0,a+d*t1,z0,z1,off,0,1,1,0,luz);",
        "  if(sacCor>=0){P p0=a+d*t0,p1=a+d*t1,s0=p0+n*(off+.48),s1=p1+n*(off+.48);",
        "   color(0x8a7d6c,luz);glBegin(GL_QUADS);v(p0,z0);v(p1,z0);v(s1,z0);v(s0,z0);glEnd();",
        "   color(sacCor,luz);quad(s0,s1,z0,z0+.10);quad(s0,s1,z0+.78,z0+.84);",
        "   if(perto){for(int k=0;k<=5;k++){double f=k/5.;P bp=s0+(s1-s0)*f;ramo(bp,z0+.10,bp,z0+.78,.025,.025,sacCor,6);}",
        "    quad(p0,s0,z0+.78,z0+.84);quad(p1,s1,z0+.78,z0+.84);}}",
        " }",
        "}",
        "void paredeEscotilhas(P a,P b,double z0,double z1,double esp,int c,int qtd,double raio,double luz){",
        " P d=b-a;double l=d.len();if(l<.5||qtd<1)return;P u=d*(1/l),n=u.right()*esp;double zc=(z0+z1)*.5;",
        " for(int k=0;k<qtd;k++){",
        "  double s0=k*l/qtd,s1=(k+1)*l/qtd,sc=(s0+s1)*.5;",
        "  auto emitir=[&](double o,double lt){P nn=u.right()*o;color(c,luz*lt);",
        "   glBegin(GL_QUAD_STRIP);const int seg=20;",
        "   for(int i=0;i<=seg;i++){double ang=i*2*PI/seg;P cir=a+u*(sc+raio*cos(ang))+nn;double cz=zc+raio*sin(ang);",
        "    double sx=clamp(sc+raio*1.6*cos(ang),s0,s1);double sy=clamp(zc+(z1-z0)*.52*sin(ang),z0,z1);",
        "    if(abs(cos(ang))>=abs(sin(ang)))sx=cos(ang)>0?s1:s0;else sy=sin(ang)>0?z1:z0;",
        "    v(cir,cz);v(a+u*sx+nn,sy);}",
        "   glEnd();};",
        "  emitir(0,.88);emitir(esp,1.02);",
        "  // Anel interno da escotilha",
        "  color(c,luz*.70);glBegin(GL_QUAD_STRIP);",
        "  for(int i=0;i<=20;i++){double ang=i*2*PI/20.;P cir=a+u*(sc+raio*cos(ang));double cz=zc+raio*sin(ang);v(cir,cz);v(cir+n,cz);}",
        "  glEnd();",
        " }",
        " color(c,luz*1.06);glBegin(GL_QUADS);v(a,z1);v(b,z1);v(b+n,z1);v(a+n,z1);glEnd();",
        " color(c,luz*.86);quad(a,a+n,z0,z1);quad(b,b+n,z0,z1);",
        "}",
        "void panoT(P a,double za,P b,double zb,P c,double zc,P d,double zd,GLuint id,int cor,double luz){",
        " if(id){double u=max(1.,(b-a).len()/3.),vv=max(1.,hypot((d-a).len(),zd-za)/3.);",
        "  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);",
        "  glBegin(GL_QUADS);glTexCoord2d(0,0);v(a,za);glTexCoord2d(u,0);v(b,zb);glTexCoord2d(u,vv);v(c,zc);glTexCoord2d(0,vv);v(d,zd);glEnd();",
        "  glDisable(GL_TEXTURE_2D);}",
        " else{color(cor,luz);glBegin(GL_QUADS);v(a,za);v(b,zb);v(c,zc);v(d,zd);glEnd();}",
        "}",
        "void triT(P a,double za,P b,double zb,P c,double zc,GLuint id,int cor,double luz){",
        " if(id){double u=max(1.,(b-a).len()/3.),vv=max(1.,hypot((c-(a+b)*.5).len(),zc-za)/3.);",
        "  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);",
        "  glBegin(GL_TRIANGLES);glTexCoord2d(0,0);v(a,za);glTexCoord2d(u,0);v(b,zb);glTexCoord2d(u*.5,vv);v(c,zc);glEnd();",
        "  glDisable(GL_TEXTURE_2D);}",
        " else{color(cor,luz);glBegin(GL_TRIANGLES);v(a,za);v(b,zb);v(c,zc);glEnd();}",
        "}",
        "void telhadoHipped(double x0,double x1,double y0,double y1,double z0,double z1,double rec,GLuint id,int cor,double luz){",
        " P A{x0,y0},B{x1,y0},C{x1,y1},D{x0,y1};double lx=x1-x0,ly=y1-y0;",
        " if(lx>=ly){double rc=min(rec,lx*.42);P R0{x0+rc,(y0+y1)*.5},R1{x1-rc,(y0+y1)*.5};",
        "  panoT(A,z0,B,z0,R1,z1,R0,z1,id,cor,luz*.90);panoT(C,z0,D,z0,R0,z1,R1,z1,id,cor,luz*1.04);",
        "  triT(B,z0,C,z0,R1,z1,id,cor,luz*.96);triT(D,z0,A,z0,R0,z1,id,cor,luz*.86);",
        "  ramo(R0,z1+.04,R1,z1+.04,.11,.11,0x7d321f,6);}",
        " else{double rc=min(rec,ly*.42);P R0{(x0+x1)*.5,y0+rc},R1{(x0+x1)*.5,y1-rc};",
        "  panoT(B,z0,C,z0,R1,z1,R0,z1,id,cor,luz*.98);panoT(D,z0,A,z0,R0,z1,R1,z1,id,cor,luz*.88);",
        "  triT(A,z0,B,z0,R0,z1,id,cor,luz*.92);triT(C,z0,D,z0,R1,z1,id,cor,luz*1.02);",
        "  ramo(R0,z1+.04,R1,z1+.04,.11,.11,0x7d321f,6);}",
        "}",
        "void telhadoGable(double x0,double x1,double y0,double y1,double z0,double z1,GLuint id,int cor,double luz){",
        " P A{x0,y0},B{x1,y0},C{x1,y1},D{x0,y1};double lx=x1-x0,ly=y1-y0;",
        " if(lx>=ly){P R0{x0,(y0+y1)*.5},R1{x1,(y0+y1)*.5};",
        "  panoT(A,z0,B,z0,R1,z1,R0,z1,id,cor,luz*.90);panoT(C,z0,D,z0,R0,z1,R1,z1,id,cor,luz*1.04);",
        "  triT(B,z0,C,z0,R1,z1,0,cor,luz*.94);triT(D,z0,A,z0,R0,z1,0,cor,luz*.86);}",
        " else{P R0{(x0+x1)*.5,y0},R1{(x0+x1)*.5,y1};",
        "  panoT(B,z0,C,z0,R1,z1,R0,z1,id,cor,luz*.98);panoT(D,z0,A,z0,R0,z1,R1,z1,id,cor,luz*.88);",
        "  triT(A,z0,B,z0,R0,z1,0,cor,luz*.92);triT(C,z0,D,z0,R1,z1,0,cor,luz*1.00);}",
        "}",
        "void telhadoPiramide(double x0,double x1,double y0,double y1,double z0,double z1,GLuint id,int cor,double luz){",
        " P A{x0,y0},B{x1,y0},C{x1,y1},D{x0,y1},T{(x0+x1)*.5,(y0+y1)*.5};",
        " triT(A,z0,B,z0,T,z1,id,cor,luz*.90);triT(B,z0,C,z0,T,z1,id,cor,luz*.96);",
        " triT(C,z0,D,z0,T,z1,id,cor,luz*1.05);triT(D,z0,A,z0,T,z1,id,cor,luz*.86);",
        "}",
        "void frontaoM(int forma,double x,double y,double z0,double z1,double larg,double esp,int c,int cb){",
        " double hw=larg*.5,y0=y-esp*.5,y1=y+esp*.5;",
        " if(forma==0){",
        "  color(c,1.0);glBegin(GL_TRIANGLES);v({x-hw,y1},z0);v({x+hw,y1},z0);v({x,y1},z1);",
        "  v({x+hw,y0},z0);v({x-hw,y0},z0);v({x,y0},z1);glEnd();",
        "  color(cb,.90);glBegin(GL_QUADS);v({x-hw,y0},z0);v({x-hw,y1},z0);v({x,y1},z1);v({x,y0},z1);",
        "  v({x+hw,y1},z0);v({x+hw,y0},z0);v({x,y0},z1);v({x,y1},z1);glEnd();",
        " }else{",
        "  for(double yy:{y0,y1}){color(c,yy==y1?1.0:.9);glBegin(GL_POLYGON);",
        "   for(int i=0;i<=12;i++){double t=-1.+2.*i/12.;double h=z0+(z1-z0)*pow(max(0.,1.-abs(t)),.75);v({x+t*hw,yy},h);}",
        "   glEnd();}",
        "  color(cb,.92);glBegin(GL_QUAD_STRIP);",
        "  for(int i=0;i<=12;i++){double t=-1.+2.*i/12.;double h=z0+(z1-z0)*pow(max(0.,1.-abs(t)),.75);v({x+t*hw,y0},h);v({x+t*hw,y1},h);}",
        "  glEnd();",
        " }",
        "}",
        "void aguaM(double x0,double x1,double y0,double y1,double z,int c,double alfa){",
        " glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);",
        " glColor4d((c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.,alfa);",
        " glBegin(GL_QUADS);v({x0,y0},z);v({x1,y0},z);v({x1,y1},z);v({x0,y1},z);glEnd();",
        " glDepthMask(GL_TRUE);glDisable(GL_BLEND);",
        "}",
    ])

    linhas.append('#include "marcos_malhas.h"')
    linhas.append('#include "volume_oval.h"')
    linhas.append('#include "fonte_sapo.h"')
    linhas.append('#include "esculturas.h"')
    linhas.append('#include "monumentos.h"')
    linhas.append('#include "marcos_lote1.h"')
    linhas.extend(['#if __has_include("marcos_lote2.h")', '#include "marcos_lote2.h"', '#endif'])
    # Para cada marco, gerar funções de desenho (perto/longe)
    for i, sp in enumerate(specs):
        linhas.append(f"// #{sp.get('id_cartografia', 'local')} — {sp['titulo']} ({sp['slug_asset']})")
        linhas.append(f"void desenhar_m{i}(bool perto){{")
        linhas.append(" (void)perto;")
        for p in sp["pecas"]:
            linhas.extend(_emit_prim(p))
        linhas.append("}")
        for k, alt in enumerate(sp["_alternativos"], 1):
            linhas.append(f"void desenhar_m{i}_{k}(bool perto){{ // {alt['nome']}")
            linhas.append(" (void)perto;")
            for p in alt["pecas"]:
                linhas.extend(_emit_prim(p))
            linhas.append("}")

    # Tabela de metadados + listas + API pública
    linhas.append("struct InfoMarco{const char* slug;const char* nome;P centro;double giro;double raio;P visPos;P visPark;P fotoFrente;double hFrente;P fotoIso;double hIso;};")
    linhas.append(f"InfoMarco tabela[{len(specs)}]={{")
    for sp in specs:
        cx, cy = sp["centro"]
        sp_info = sp["spawn"]
        vp = sp_info["pos_local"]
        pk = sp_info["park_local"]
        ff = sp_info.get("foto_frente_local", [vp[0], vp[1]])
        fh = sp_info.get("foto_frente_altura", 4.5)
        fi = sp_info.get("foto_iso_local", [vp[0] + 24, vp[1] + 18])
        ih = sp_info.get("foto_iso_altura", 22.0)
        linhas.append(
            f' {{"{sp["slug_asset"]}",{json.dumps(sp["titulo"], ensure_ascii=False)},{{{_fmt(cx)},{_fmt(cy)}}},{_fmt(sp["giro_graus"])}*PI/180,{_fmt(sp.get("raio_visivel", 450))},'
            f'{{{_fmt(vp[0])},{_fmt(vp[1])}}},{{{_fmt(pk[0])},{_fmt(pk[1])}}},'
            f'{{{_fmt(ff[0])},{_fmt(ff[1])}}},{_fmt(fh)},{{{_fmt(fi[0])},{_fmt(fi[1])}}},{_fmt(ih)}}},'
        )
    linhas.append("};")

    linhas.append(f"inline int total(){{return {len(specs)};}}")
    linhas.append("// Modelos de cada marco. O primeiro é o original.")
    modelos = [["original"] + [a["nome"] for a in sp["_alternativos"]] for sp in specs]
    linhas.append(f"const vector<string> modelos[{len(specs)}]={{" + ",".join("{" + ",".join(f'"{n}"' for n in m) + "}" for m in modelos) + "};")
    linhas.append('#include "marcos_versoes.h"')
    linhas.append("inline string nome(int i){return tabela[i].nome;}")
    linhas.append("inline string slug(int i){return tabela[i].slug;}")
    linhas.append("inline P centroMarco(int i){return tabela[i].centro;}")
    linhas.append("inline P localDe(int i,P q){P e=dir(tabela[i].giro),f=e.right();return tabela[i].centro+(e*q.x+f*q.y)*estado[i].escala;}")
    linhas.append("inline void posicoesVisita(int i,P &posOut,double &angOut,P &parkOut,double &parkAngOut){")
    linhas.append(" posOut=localDe(i,tabela[i].visPos);angOut=(tabela[i].centro-posOut).angle();")
    linhas.append(" parkOut=localDe(i,tabela[i].visPark);parkAngOut=tabela[i].giro;}")
    linhas.append("inline void posicoesFoto(int i,bool iso,P &posOut,double &angOut,double &alturaOut){")
    linhas.append(" posOut=localDe(i,iso?tabela[i].fotoIso:tabela[i].fotoFrente);angOut=(tabela[i].centro-posOut).angle();")
    linhas.append(" alturaOut=iso?tabela[i].hIso:tabela[i].hFrente;}")

    linhas.append("bool semArvores(P p){")
    for i, sp in enumerate(specs):
        for x, y, raio in sp.get("sem_arvores", []):
            linhas.append(f" if((p-localDe({i},{{{_fmt(x)},{_fmt(y)}}})).len()<{_fmt(raio)}*estado[{i}].escala)return true;")
    linhas.append(" return false;}")
    # volume()
    linhas.append("bool volume(const Shape &s){")
    for sp in specs:
        for px, py in sp.get("excluir_pontos", []):
            linhas.append(f" if(s.inside({{{_fmt(px)},{_fmt(py)}}}))return true;")
    linhas.append(" return false;")
    linhas.append("}")

    # O piso libera somente a água. Guarda-corpos continuam sólidos.
    linhas.append("bool pisoSobreAgua(P p){")
    for i, sp in enumerate(specs):
        pisos = sp.get("pisos_sobre_agua", [])
        if not pisos:
            continue
        linhas.append(f" {{P d=p-tabela[{i}].centro,e=dir(tabela[{i}].giro);")
        linhas.append(f"  double k=1/estado[{i}].escala,x=d.dot(e)*k,y=d.dot(e.right())*k;")
        for x, y, l, w in pisos:
            linhas.append(f"  if(abs(x-({_fmt(x)}))<={_fmt(l/2)}&&abs(y-({_fmt(y)}))<={_fmt(w/2)})return true;")
        linhas.append(" }")
    linhas.append(" return false;}")
    # colisao()
    linhas.append(f"const double alcanceColisao[{len(specs)}]={{" + ",".join(_fmt(sp.get("raio_colisao", 50.0)) for sp in specs) + "};")
    linhas.append('#include "marcos_quadras.h"')
    linhas.append("bool colisaoEm(int i,P p,double r){")
    linhas.append(" switch(i){")
    for i, sp in enumerate(specs):
        linhas.append(f" case {i}:{{P d=p-tabela[{i}].centro;")
        max_r = sp.get("raio_colisao", 50.0)
        linhas.append(f"  double k=estado[{i}].escala,q=r/k;")
        linhas.append(f"  if(abs(d.x)<{_fmt(max_r)}*k+r&&abs(d.y)<{_fmt(max_r)}*k+r){{")
        linhas.append(f"   P e=dir(tabela[{i}].giro),f=e.right();double x=d.dot(e)/k,y=d.dot(f)/k;")
        for m, formas in enumerate([sp.get("colisao", [])] + [a["colisao"] for a in sp["_alternativos"]]):
            linhas.append(f"   if(estado[{i}].modelo=={m}){{")
            for c in formas:
                if c["tipo"] == "ret":
                    linhas.append(
                        f"    if(hypot(max(0.,abs(x-({_fmt(c['x'])}))-{_fmt(c['l']/2)}),max(0.,abs(y-({_fmt(c['y'])}))-{_fmt(c['w']/2)}))<=q)return true;"
                    )
                elif c["tipo"] == "circ":
                    linhas.append(
                        f"    if(hypot(x-({_fmt(c['x'])}),y-({_fmt(c['y'])}))<={_fmt(c['r'])}+q)return true;"
                    )
            linhas.append("   }")
        linhas.append("  }}return false;")
    linhas.append(" }")
    linhas.append(" return false;}")
    linhas.append("bool colisao(P p,double r){")
    linhas.append(" if(r>folgaQuadra){for(int i=0;i<total();i++)if(colisaoEm(i,p,r))return true;}")
    linhas.append(" else for(int i:pertoDe(p))if(colisaoEm(i,p,r))return true;")
    linhas.append(" return colisaoPecas(p,r);")
    linhas.append("}")

    # desenhar(): os níveis e a memória ficam em marcos_listas.h
    linhas.append("void modelar(int i,int modelo,bool perto){switch(i*16+modelo){")
    for i, sp in enumerate(specs):
        for k in range(1 + len(sp["_alternativos"])):
            linhas.append(f" case {i * 16 + k}:desenhar_m{i}" + (f"_{k}" if k else "") + "(perto);break;")
    linhas.append("}}")
    linhas.append(f"const double lodDe[{len(specs)}]={{" + ",".join(_fmt(sp.get("distancia_lod", 140.0)) for sp in specs) + "};")
    # Lugares caros de montar ficam prontos desde a carga, para não travar na chegada.
    caros = {"cemiterio-do-paqueta"}
    linhas.append(f"const bool fixo[{len(specs)}]={{" + ",".join(str(int(sp["slug_asset"] in caros)) for sp in specs) + "};")
    jatos = [i for i, sp in enumerate(specs) if any(p["tipo"] == "fonte_sapo" for p in sp["pecas"])]
    assert len(jatos) <= 1, "marcos_listas.h trata um só lugar com jatos"
    linhas.append(f"constexpr int comJatos={jatos[0] if jatos else -1};")
    linhas.append('#include "marcos_listas.h"')
    linhas.append("}")

    OUT_H.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def gerar_pisos(specs: list[dict]) -> None:
    """Pisos dos marcos um pouco acima do chão da cidade ("pisos": contorno convexo no eixo local e cota), para os pés não afundarem.

    Com "plano", a cota vale a partir do centro do marco, e não do chão sob a pessoa: serve a platô em rua inclinada.
    """
    ln = ["// Gerado por compilar_marcos.py a partir de \"pisos\" em marcos_3d/*.json. Contornos no eixo do mundo.", "namespace pistas {", "const Piso pisos[]={"]
    for sp in specs:
        a = math.radians(sp["giro_graus"]); c, s = math.cos(a), math.sin(a); cx, cy = sp["centro"]
        for q in sp.get("pisos", []):
            b = q["borda"]; area = sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(b, b[1:] + b[:1]))
            m = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in (b if area > 0 else b[::-1])]; xs, ys = zip(*m)
            ln.append(f" {{{min(xs):.2f},{min(ys):.2f},{max(xs):.2f},{max(ys):.2f},{q['z']:.3f},{{" + ",".join(f"P{{{x:.2f},{y:.2f}}}" for x, y in m) + "}" + (f",P{{{cx:.2f},{cy:.2f}}},true" if q.get("plano") else "") + "},")
    OUT_PISOS.write_text("\n".join(ln + ["};", "}"]) + "\n", encoding="utf-8")


def atualizar_csv(specs: list[dict]) -> None:
    if not CSV_PATH.exists():
        return
    mapa_specs = {str(sp["id_cartografia"]): f"marcos_3d/{sp['slug_asset']}.json" for sp in specs if "id_cartografia" in sp}
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    for r in rows:
        cid = r["id_cartografia"].strip()
        if cid in mapa_specs:
            slug = r["slug_asset"].strip()
            nb_png = BASE / "referencias" / "nano_banana" / f"{slug}.png"
            if nb_png.exists():
                r["status_nano_banana"] = "concluido"
            r["status_3d"] = "ja_no_jogo"
            r["arquivo_modelo_3d"] = mapa_specs[cid]
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(rows)


def ler_alternativos(slug: str) -> list[dict]:
    saida = []
    for arq in sorted((VERSOES_DIR / slug).glob("*.json")):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", arq.stem) or arq.stem in ("original", "nenhum"):
            raise ValueError(f"{arq}: use só letras minúsculas, números e hífen no nome.")
        alt = json.loads(arq.read_text(encoding="utf-8"))
        saida.append({"nome": arq.stem, "titulo": alt.get("titulo", arq.stem), "pecas": alt["pecas"], "colisao": alt.get("colisao", [])})
    return saida


def gerar_lista(specs: list[dict]) -> None:
    """Lista usada pelo editor: onde fica cada monumento, o contorno e os modelos disponíveis."""
    forma = lambda c: {k: round(v, 3) if isinstance(v, float) else v for k, v in c.items()}
    lista = [{
        "slug": sp["slug_asset"], "nome": sp["titulo"], "x": sp["centro"][0], "y": sp["centro"][1], "giro": sp["giro_graus"],
        "visita": sp["spawn"]["pos_local"],
        "modelos": [{"nome": "original", "titulo": "Original", "contorno": [forma(c) for c in sp.get("colisao", [])]}]
        + [{"nome": a["nome"], "titulo": a["titulo"], "contorno": [forma(c) for c in a["colisao"]]} for a in sp["_alternativos"]],
    } for sp in specs]
    fixos = [{"nome": n, "x": x, "y": y, "arquivo": a} for n, x, y, a in FIXOS]
    OUT_JSON.write_text(json.dumps({"monumentos": lista, "fixos": fixos}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def gravar_gente(specs) -> None:
    """Grava dados/gente.txt: slug x y z giro pose objeto camisa calca pele, uma pessoa (ou cão) por linha.

    Posição e giro no eixo local do lugar; z é o piso sob a pessoa. "-" deixa o jogo escolher.
    """
    ln = [f'{sp["slug_asset"]} {p["x"]:.2f} {p["y"]:.2f} {p["z"]:.2f} {p["giro"] % 360:.0f} {p["pose"]} {p["objeto"]} ' + " ".join(p[k].lstrip("#").lower() for k in ("camisa", "calca", "pele"))
          for sp in specs for p in sp.get("gente", ())]
    OUT_GENTE.write_text("\n".join(ln) + "\n", encoding="utf-8")


def main() -> None:
    MARCOS_DIR.mkdir(exist_ok=True)
    gerar_texturas()
    specs = []
    for arq in sorted(MARCOS_DIR.glob("*.json")):
        sp = json.loads(arq.read_text(encoding="utf-8"))
        sp["_alternativos"] = ler_alternativos(sp["slug_asset"])
        specs.append(sp)
    specs.sort(key=lambda s: int(s.get("id_cartografia", 10**9)))
    gerar_header(specs)
    gerar_pisos(specs)
    gravar_malhas()
    gravar_gente(specs)
    gerar_lista(specs)
    atualizar_csv(specs)
    print(f"Compilados {len(specs)} marcos -> {OUT_H.name} ({len(TEXTURAS)} texturas geradas).")


if __name__ == "__main__":
    main()
