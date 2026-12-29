"""Roupas dos moradores de cada lugar: dados/moradores.png e dados/trajes.txt.

Parte das malhas e do atlas CC0 de dados/pessoas.* e pinta tudo por script, sem foto.
Cada traje usa uma das 13 malhas ("base") e troca pele, cabelo, camisa, calça e calçado.
Os acessórios (chapéu, saia, avental) são desenhados pelo jogo; veja trajes.h.
Uso: python3 gerar_moradores.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).parent / "dados"
W, H, COLUNAS = 256, 512, 8
CELULA = 192, 384  # tamanho final de cada traje no atlas
PESSOAS = np.array(Image.open(D / "pessoas.png").convert("RGB")).astype(np.float32)
base = lambda k: PESSOAS[k // 4 * H:(k // 4 + 1) * H, k % 4 * W:(k % 4 + 1) * W].copy()
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
lum = lambda a: a @ np.array([.3, .59, .11], np.float32)
PELE = {k: tuple(np.median(base(k)[100:135, 134:160].reshape(-1, 3), 0)) for k in (0, 1, 2, 3, 6, 7, 9, 11)}
PELE.update({k: tuple(np.median(base(k)[318:330, 20:50].reshape(-1, 3), 0)) for k in (4, 5, 8, 10, 12)})
FONTE = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf") if Path(p).exists()), None)
fonte = lambda t: ImageFont.truetype(FONTE, t) if FONTE else ImageFont.load_default(t)


def sombra(x0, x1, y0, y1):
    """Dobras e luz da camiseta lisa e da calça da malha 1, sem a cor."""
    a = lum(base(1)[y0:y1, x0:x1]); return np.clip(a / np.median(a), .55, 1.25)[..., None]


def estampa(w, h, cor, tipo, g):
    im = Image.new("RGB", (w, h), "#" + cor); d = ImageDraw.Draw(im); nome, *p = tipo.split(":")
    if nome == "listras":
        for y in range(0, h, 10): d.rectangle((0, y, w, y + 4), fill="#" + p[0])
    elif nome == "verticais":
        for x in range(2, w, 12): d.rectangle((x, 0, x + 5, h), fill="#" + p[0])
    elif nome == "flores":
        for _ in range(w * h // 95):
            x, y, r, c = g.integers(w), g.integers(h), g.integers(3, 6), "#" + p[g.integers(len(p))]
            for a in np.arange(5) * 1.257: d.ellipse((x + r * np.cos(a) - 2, y + r * np.sin(a) - 2, x + r * np.cos(a) + 2, y + r * np.sin(a) + 2), fill=c)
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill="#fff2b0")
    elif nome == "grafismo":
        for j in range(0, h, 12):
            for i in range(0, w, 12):
                c = "#" + p[(i // 12 + j // 12) % len(p)]; d.polygon([(i, j + 12), (i + 6, j + 1), (i + 12, j + 12)], fill=c) if j // 12 % 2 else d.rectangle((i + 2, j + 3, i + 9, j + 9), outline=c, width=2)
    elif nome == "tinta":
        for _ in range(w * h // 170):
            x, y, r = g.integers(w), g.integers(h), g.integers(1, 5); d.ellipse((x - r, y - r, x + r, y + r), fill="#" + p[g.integers(len(p))])
    elif nome == "xadrez":
        for x in range(0, w, 14): d.rectangle((x, 0, x + 4, h), fill="#" + p[0])
        for y in range(0, h, 14): d.rectangle((0, y, w, y + 4), fill="#" + p[0])
    return np.array(im, np.float32)


def escrever(im, x, y, texto, tinta, tam, larg=28, espelho=False):
    """Texto centrado, apertado na parte do peito que se vê de frente."""
    m = Image.new("L", (300, 40)); ImageDraw.Draw(m).text((150, 20), texto, font=fonte(tam), fill=255, anchor="mm"); m = m.crop(m.getbbox())
    if m.width > larg: m = m.resize((larg, m.height), Image.LANCZOS)
    if espelho: m = m.transpose(Image.FLIP_LEFT_RIGHT)  # a frente do modelo lê a textura ao contrário
    im.paste("#" + tinta, (int(x - m.width / 2), int(y - m.height / 2)), m)


def vestir(t, g):
    k = t["base"]; c = base(k); pele = np.array(PELE[k]); nova = rgb(t["pele"]) if "pele" in t else pele; cab = np.median(c[180:225, 10:120].reshape(-1, 3), 0)
    # Pele e cabelo trocam de cor pela proximidade com a cor original, mantendo a luz.
    L = lum(c)[..., None] + 1e-3; tom = lambda q: np.abs(c / L - q / lum(q)).sum(-1)
    ehpele = (tom(pele) < .30) & (lum(c) > lum(pele) * .5)
    if k in (0, 2, 5, 11): ehpele = (np.abs(c - pele).sum(-1) < np.abs(c - cab).sum(-1)) & (tom(pele) < .45)
    zona = np.zeros((H, W), bool); zona[:97, :128] = zona[176:232, :128] = zona[:97, 208:] = zona[256:300, :128] = True
    if k in (8, 11): zona[300:, :] = True
    ehcab = zona & ~ehpele & (np.abs(c - cab).sum(-1) < 95) & (np.arange(H)[:, None] != -1); s = c.copy()
    if "pele" in t: s[ehpele] = np.clip(c / lum(pele) * lum(nova) * 0 + nova * (L / lum(pele)), 0, 255)[ehpele]
    if "cabelo" in t: q = rgb(t["cabelo"]); s[ehcab] = np.clip(q * np.clip(L / lum(cab), .6, 1.5), 0, 255)[ehcab]
    if "bone" in t: q = rgb(t["bone"]); f = c[232:256, 16:32]; s[232:256, 16:32] = q * np.clip(lum(f)[..., None] / np.median(lum(f)), .7, 1.2)
    # Camisa: peito e costas em volta de x=64, que é a frente.
    cor = t["camisa"]; tipo = t.get("estampa", "liso"); topo = 97 if t.get("gola") == "careca" else 90
    pano = estampa(128, 157 - topo, cor, tipo, g); im = Image.fromarray(pano.astype(np.uint8)); d = ImageDraw.Draw(im); y0 = topo
    F = lambda h: h - y0
    if t.get("gola") == "social":
        d.line((64, 0, 64, 70), fill=tuple(int(v * .72) for v in rgb(cor)), width=1)
        [d.ellipse((66, y, 68, y + 2), fill="#f6f2e6") for y in range(8, 64, 11)]; d.polygon([(52, 0), (64, 10), (76, 0)], fill=tuple(int(v) for v in nova)); d.line([(50, 0), (63, 12), (78, 0)], fill=tuple(int(v * .82) for v in rgb(cor)), width=3)
    if "aberta" in t:  # colete, blazer ou jaqueta por cima de outra peça
        q = "#" + t["aberta"]; d.polygon([(52, 0), (76, 0), (72, 70), (56, 70)], fill=q); [d.line([(x, 0), (x2, 70)], fill=tuple(int(v * .7) for v in rgb(cor)), width=2) for x, x2 in ((52, 56), (76, 72))]
    if "gravata" in t: q = "#" + t["gravata"]; d.polygon([(56, 3), (64, 7), (56, 11)], fill=q); d.polygon([(72, 3), (64, 7), (72, 11)], fill=q)
    if "faixa" in t: q = "#" + t["faixa"]; d.rectangle((0, F(128), 128, F(134)), fill=q)
    if "cracha" in t: d.line([(56, 0), (66, 30), (74, 0)], fill="#" + t["cracha"], width=1); d.rectangle((62, 30, 71, 42), fill="#f4f4f0"); d.rectangle((64, 32, 69, 36), fill="#" + t["cracha"])
    if "peito" in t:
        q, tinta, tam = t["peito"]; [escrever(im, 64, 26 + 13 * i, l, tinta, tam, espelho=True) for i, l in enumerate(q.split("|"))]
    if "costas" in t:
        q, tinta, tam = t["costas"]
        meio = Image.new("RGBA", (64, 64)); [escrever(meio, 32, 24 + 13 * i, l, tinta, tam, 40, espelho=True) for i, l in enumerate(q.split("|"))]; meio = meio.convert("RGBA")
        im.paste(meio.crop((32, 0, 64, 64)), (0, 0), meio.crop((32, 0, 64, 64))); im.paste(meio.crop((0, 0, 32, 64)), (96, 0), meio.crop((0, 0, 32, 64)))
    s[topo:157, :128] = np.array(im, np.float32) * sombra(0, 128, 97, 157)[np.linspace(0, 59, 157 - topo).astype(int)]
    if t.get("semcamisa"):
        p = nova * sombra(0, 128, 97, 157) * np.clip(.96 + .04 * g.random((60, 128, 1)), 0, 1.1); q = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(q); e = tuple(int(v * .82) for v in nova)
        [d.arc((x - 13, 6, x + 13, 24), 20, 160, fill=e) for x in (49, 79)]; d.line((64, 14, 64, 48), fill=e); [d.line((57, y, 71, y), fill=e) for y in (30, 37)]; [d.ellipse((x - 1, 17, x + 1, 19), fill=tuple(int(v * .7) for v in nova)) for x in (48, 80)]
        s[97:157, :128] = np.array(q, np.float32)
    # Braços e pernas têm a pele da malha 1 como luz, para funcionar com qualquer manga.
    b1 = base(1); luz = lum(b1[45:160, 128:168]); luz = np.vstack([luz[:45], luz]); s[2:160, 128:168] = np.clip(nova * (luz / np.median(luz))[2:160, :, None], 0, 255)
    fim = {"longa": 138, "curta": 44, "regata": 0}[t.get("manga", "curta")]
    if fim and not t.get("semcamisa"):
        m = estampa(40, fim, t.get("mangas", cor), "liso" if "mangas" in t else tipo, g); z = lum(b1[2:40, 128:168]).mean(0); m *= (z / np.median(z))[None, :, None]; m[-3:] *= .84; s[:fim, 128:168] = m
    luz = lum(b1[20:178, 168:208]).mean(0); luz = (luz / np.median(luz))[None, :, None]; s[2:209, 168:208] = np.clip(nova * luz * np.ones((207, 1, 1)), 0, 255)
    q = t["calca"]; fim = {"longa": 180, "bermuda": 86, "short": 56, "dobrada": 134}[t.get("perna", "longa")]; m = estampa(40, fim, q, t.get("estampa_calca", "liso"), g) * luz; m[-3:] *= .8; m *= np.clip(.97 + .06 * g.random((fim, 40, 1)), 0, 1.1); s[:fim, 168:208] = m
    if "listra_calca" in t: s[20:fim, 186:189] = rgb(t["listra_calca"])
    s[157:177, :128] = estampa(128, 20, q, t.get("estampa_calca", "liso"), g) * sombra(0, 128, 157, 177)[:, :, :]; cinto = rgb(t.get("cinto", "2a2018")); s[157:160, :128] = cinto
    pe, cp = (t.get("pe", "tenis:20242c") + ":").split(":")[:2]
    if pe == "tenis": s[180:209, 168:208] = rgb(cp or "20242c"); s[203:209, 168:208] = (235, 235, 230); s[184:198:5, 172:178] = (240, 240, 240)
    elif pe == "bota": s[158:209, 168:208] = rgb(cp or "4a3020"); s[204:209, 168:208] = (30, 24, 20); s[158:161, 168:208] *= .8
    elif pe == "sapato": s[186:209, 168:208] = rgb(cp or "2a1c16"); s[205:209, 168:208] *= .5
    elif pe == "chinelo": s[205:209, 168:208] = rgb(cp or "2f62b8"); s[196:199, 168:208] = rgb(cp or "2f62b8")
    return np.clip(s, 0, 255).astype(np.uint8)


NEGRA, PARDA, MORENA, CLARA, RETINTA = "6e4630", "9a6a48", "b98a64", "e2b591", "4a2e20"
BRANCO, CINZA, PRETO = "ece9e2", "a9a6a0", "17151a"
# nome, base, acessórios (veja trajes.h) e pintura
TRAJES = [
    ("piloto", dict(base=1, pele=MORENA, camisa="1f6f8f", manga="longa", mangas="d3de3c", calca="1d2430", faixa="d3de3c", costas=("VOO", "d3de3c", 14), pe="bota:2b2b2e"), "capacete:e8e8e4 selete:d2452f"),
    ("instrutora", dict(base=2, pele=PARDA, camisa="e8641e", calca="3d4a5c", peito=("VOO|LIVRE", "ffffff", 12), costas=("INSTRUTORA", "ffffff", 9), perna="bermuda", pe="tenis:44505c"), "oculos:16181c radio:f0c020"),
    ("turista", dict(base=9, pele=CLARA, cabelo="d8b060", camisa="f0c84a", estampa="flores:d8402f:ffffff:2f8f6a", manga="regata", calca="f2efe6", perna="short", pe="chinelo:e05a8a"), "chapeu:e8d6a4:aba camera:222428"),
    ("mochileiro", dict(base=3, pele=CLARA, camisa="5f7f5a", calca="8a7a5c", perna="bermuda", pe="bota:6a4a30"), "mochila:c8553a"),
    ("pescador", dict(base=4, pele=PARDA, camisa="e9e6da", estampa="listras:2d5f9a", manga="longa", calca="3f4f63", perna="dobrada", pe="descalco"), ""),
    ("pescador-velho", dict(base=7, pele=NEGRA, cabelo=BRANCO, bone="2d5f9a", camisa="efece2", calca="7a6a50", perna="bermuda", pe="chinelo:2f62b8", manga="regata"), ""),
    ("marisqueira", dict(base=2, pele=NEGRA, camisa="e0705a", manga="regata", calca="3a5a8a", pe="descalco"), "saia:3a5a8a:e9d9a0 lenco:f0c84a"),
    ("barqueiro", dict(base=0, pele=MORENA, camisa="c8372d", manga="regata", calca="2b5fa8", perna="bermuda", pe="chinelo:1e1e22", costas=("ILHA DIANA", "ffffff", 9)), "bone:efe9da"),
    ("dona-do-bar", dict(base=5, pele=PARDA, cabelo="3a2c24", camisa="4c9a7a", estampa="flores:ffffff:f0c84a", calca="5a3f4a", pe="chinelo:c8372d"), "avental:f4f0e4 saia:5a3f4a:5a3f4a"),
    ("viuva", dict(base=2, pele=CLARA, cabelo=CINZA, camisa=PRETO, manga="longa", calca=PRETO, pe="sapato:141216"), "saia:17151a:2a2730 veu:1c1a20 flores:f2f0ea"),
    ("coveiro", dict(base=1, pele=NEGRA, cabelo="2a211c", camisa="6f7a70", manga="longa", gola="social", calca="565f58", pe="bota:2a2622", costas=("PAQUETÁ", "e8e6da", 11)), "bone:4a524c"),
    ("enlutado", dict(base=6, pele=MORENA, cabelo=BRANCO, camisa="26262c", manga="longa", aberta="efeee8", calca="26262c", pe="sapato:141216"), "flores:f2d8dc"),
    ("florista", dict(base=5, pele=NEGRA, cabelo=CINZA, camisa="f0e4ea", estampa="flores:c84a7a:6a9440", calca="4a6a4a", pe="chinelo:6a9440"), "avental:4f8a4a saia:4a6a4a:4a6a4a"),
    ("capoeirista", dict(base=11, pele=RETINTA, camisa=BRANCO, semcamisa=True, calca="f4f2ea", pe="descalco", cinto="e8b52c"), "corda:e8b52c"),
    ("capoeirista-2", dict(base=0, pele=NEGRA, camisa="f4f2ea", calca="f4f2ea", peito=("JABAQUARA", "1c6848", 10), pe="descalco", cinto="2f6fb0"), "corda:2f6fb0"),
    ("mestre", dict(base=5, pele=RETINTA, cabelo=CINZA, camisa="c43034", estampa="grafismo:e8ac2c:1c6848:17151a", manga="curta", calca="f4f2ea", pe="descalco"), "turbante:e8ac2c colar:f4f2ea"),
    ("dancarina", dict(base=2, pele=NEGRA, camisa="f4f2ea", manga="curta", calca="e8ac2c", estampa_calca="grafismo:c43034:1c6848", pe="descalco"), "saia:e8ac2c:c43034 turbante:c43034 colar:e8ac2c"),
    ("grafiteira", dict(base=9, pele=PARDA, cabelo="2f7ad0", camisa="2a2c33", estampa="tinta:c43034:e8ac2c:2f6fb0:f4f2ea", calca="5a6270", estampa_calca="tinta:c43034:e8ac2c:2f6fb0", pe="tenis:c43034"), "mascara:e8e6e0"),
    ("violonista", dict(base=6, pele=PARDA, cabelo=CINZA, camisa="f1efe6", gola="social", manga="longa", calca="26282e", pe="sapato:2a1c16"), "chapeu:f1ead2:panama"),
    ("cavaquinista", dict(base=0, pele=NEGRA, camisa="f4f2ea", estampa="listras:c8372d", calca="f1efe6", pe="sapato:f1efe6"), "chapeu:efe2b8:palheta"),
    ("flautista", dict(base=2, pele=MORENA, cabelo="5a3524", camisa="1f5f7f", calca="1f5f7f", pe="sapato:2a1c16", manga="regata"), "saia:1f5f7f:2f7f9f flor:e0486a colar:efe2b8"),
    ("pandeirista", dict(base=11, pele=NEGRA, camisa="3a2a4a", aberta="f1efe6", manga="longa", mangas="f1efe6", calca="2a2a2e", pe="sapato:141216"), "chapeu:3a2a4a:panama"),
    ("senhora-lilas", dict(base=9, pele=CLARA, cabelo=BRANCO, camisa="a888c0", estampa="flores:ffffff:6a4a8a", calca="4a4458", pe="sapato:4a3a44"), "oculos-grau:2a2a30 colar:f4f2ea"),
    ("senhor-polo", dict(base=6, pele=MORENA, cabelo=BRANCO, camisa="cdb98a", gola="social", calca="5a5348", pe="sapato:4a3426"), "chapeu:f1efe6:boina"),
    ("senhora-azul", dict(base=5, pele=PARDA, cabelo=CINZA, camisa="3f6ab0", calca="33394a", pe="sapato:2a2a30", manga="longa"), "colar:efe2b8 leque:c8372d"),
    ("sambista", dict(base=1, pele=PARDA, camisa="f4f2ea", peito=("CHORO|SANTISTA", "1f6f8f", 11), calca="3a4a66", pe="tenis:f1efe6"), "chapeu:2a2c33:panama"),
    ("garcom", dict(base=6, pele=NEGRA, cabelo="1c1816", camisa="f4f2ea", gola="social", gravata="17151a", manga="longa", calca="1c1c20", pe="sapato:141216"), "avental:1c1c20"),
    ("surfista", dict(base=3, pele=PARDA, cabelo="d8b878", camisa=BRANCO, semcamisa=True, calca="1f8fa8", estampa_calca="flores:ffffff:f0c84a", perna="bermuda", pe="chinelo:f0c84a", cinto="1f8fa8"), "colar:efe2b8"),
    ("boemia", dict(base=5, pele=MORENA, cabelo="6a2a20", camisa="c0264a", manga="regata", calca="1c1c20", pe="sapato:c0264a"), "brincos:f0c84a"),
    ("torcedor", dict(base=8, pele=PARDA, bone="17151a", camisa="f6f5f0", estampa="verticais:1a1a1e", calca="1a1a1e", costas=("13", "c8372d", 26), perna="bermuda", pe="chinelo:1a1a1e"), ""),
    ("skatista", dict(base=3, pele=CLARA, cabelo="3a2a20", camisa="17151a", peito=("ZUMBI", "f0c84a", 13), costas=("SK8", "f0c84a", 24), calca="b09a70", pe="tenis:c8372d"), "bone:5a2a6a"),
    ("skatista-2", dict(base=9, pele=PARDA, cabelo="e0489a", camisa="4a8a8a", manga="longa", calca="2a2c33", perna="bermuda", pe="tenis:f1efe6", costas=("PALMARES", "f4f2ea", 10)), "joelheira:17151a"),
    ("skatista-3", dict(base=11, pele=RETINTA, camisa="d8a030", manga="regata", calca="3a4a66", pe="tenis:17151a", peito=("013", "17151a", 16)), "bone:c8372d joelheira:17151a"),
    ("monitora", dict(base=2, pele=NEGRA, camisa="22242c", manga="longa", aberta="f4f2ea", calca="22242c", cracha="e07a1e", pe="sapato:141216"), "oculos-grau:c0264a prancheta:8a5a34"),
    ("pintor", dict(base=8, pele=CLARA, cabelo=CINZA, bone="7a2a34", camisa="e4e0d2", manga="longa", estampa="tinta:2f6fb0:4c9a5c:d8402f:e8a52c", calca="4a4a52", pe="sapato:4a3426"), "chapeu:7a2a34:boina paleta:b07a44"),
    ("visitante", dict(base=5, pele=CLARA, cabelo="8a4a2a", camisa="e8dcc4", manga="longa", calca="7a4a3a", pe="sapato:7a4a3a"), "saia:7a4a3a:9a6a4a bolsa:c89a4a"),
    ("poeta", dict(base=6, pele=MORENA, cabelo="6a6660", camisa="c8b48a", aberta="f4f2ea", gravata="7a2a34", manga="longa", calca="c8b48a", pe="sapato:5a3a24"), "chapeu:d8c49a:panama"),
    ("corredora", dict(base=2, pele=PARDA, camisa="e83a7a", manga="regata", calca="1f2430", listra_calca="e83a7a", perna="bermuda", pe="tenis:d3f04a"), "viseira:f4f2ea"),
    ("batuqueiro", dict(base=0, pele=RETINTA, camisa="2f8f4a", peito=("ARTE NO|DIQUE", "f0c84a", 12), costas=("PERCUSSÃO", "f0c84a", 10), calca="f4f2ea", pe="tenis:f4f2ea"), "bone:f0c84a"),
    ("batuqueira", dict(base=5, pele=NEGRA, camisa="f0c030", peito=("ARTE NO|DIQUE", "1c6848", 12), costas=("PERCUSSÃO", "1c6848", 10), calca="2f8f4a", pe="tenis:f4f2ea"), "colar:c8372d brincos:f4f2ea"),
    ("punk", dict(base=1, pele=CLARA, cabelo="1c1816", camisa="17151a", manga="regata", peito=("RUÍDO", "e8e6e0", 14), costas=("013", "c8372d", 22), calca="2a2c33", listra_calca="c8372d", pe="bota:141216"), "moicano:3ac84a brincos:c8ccd0"),
    ("roqueira", dict(base=9, pele=CLARA, cabelo="141216", camisa="7a1a2a", estampa="xadrez:17151a", aberta="17151a", manga="longa", calca="1c1c20", pe="bota:141216"), "colar:c8ccd0"),
    ("filha-de-santo", dict(base=5, pele=NEGRA, cabelo="1c1816", camisa="f6f4ee", manga="curta", calca="f6f4ee", pe="descalco"), "saia:f8f6f0:e6e2d6 turbante:f8f6f0 colar:2f6fb0"),
    ("oga", dict(base=11, pele=RETINTA, camisa="f6f4ee", manga="curta", gola="social", calca="f6f4ee", pe="descalco"), "gorro:f8f6f0 colar:c43034"),
    ("guarda-vidas", dict(base=1, pele=PARDA, cabelo="2a211c", camisa="f0c020", peito=("GUARDA|VIDAS", "c8372d", 12), costas=("GUARDA|VIDAS", "c8372d", 14), calca="c8372d", perna="bermuda", pe="chinelo:17151a", cinto="c8372d"), "bone:c8372d apito:f4f2ea"),
    ("professora", dict(base=9, pele=NEGRA, cabelo="2a1a14", camisa="f0a060", estampa="flores:ffffff:7a3a5a", calca="3a4a66", pe="sapato:7a3a2a", cracha="2f6fb0"), "oculos-grau:2a2a30 bolsa:7a3a5a"),
    ("funcionario", dict(base=12, pele=PARDA, cabelo="2a211c", camisa="4a7ab0", manga="longa", calca="36435a", pe="bota:2a2622", costas=("LIMPEZA", "f4f2ea", 12)), "bone:4a7ab0"),
    ("porteiro", dict(base=10, pele=NEGRA, cabelo=CINZA, camisa="9fb8cc", gola="social", calca="22304a", pe="sapato:141216", cracha="22304a"), "radio:202328 bone:22304a"),
    ("instrutor-surfe", dict(base=3, pele=MORENA, cabelo="d8b878", camisa="1f6fb0", manga="longa", peito=("ESCOLA|DE SURFE", "ffffff", 11), costas=("SURFE", "f0c84a", 18), calca="17202c", perna="bermuda", pe="descalco"), "apito:f0c84a"),
    ("banhista", dict(base=2, pele=PARDA, camisa="17202c", manga="longa", mangas="e0486a", calca="17202c", perna="short", pe="descalco"), ""),
    ("guia-do-aquario", dict(base=5, pele=NEGRA, camisa="1f8fa0", peito=("AQUÁRIO", "ffffff", 11), costas=("AQUÁRIO", "ffffff", 14), calca="2a3a4a", cracha="f0c84a", pe="tenis:f1efe6"), "radio:202328"),
    ("menino-de-ouro", dict(base=0, pele=PARDA, cabelo="1c1816", camisa="f1efe6", peito=("SANTOS|AMADA", "2f6fb0", 11), calca="4a5a7a", perna="bermuda", pe="chinelo:2f6fb0"), "oculos:16181c"),
]
TRAJES[-1] = ("morador",) + TRAJES[-1][1:]
TRAJES += [
    ("cavaleiro", dict(base=1, pele=PARDA, camisa="1f2a4a", peito=("EQUO", "4fc07a", 15), costas=("EQUOTERAPIA", "f4f2ea", 10), calca="1f2024", listra_calca="e8e8e4", pe="tenis:f1efe6"), "capacete:22252b"),
    ("condutor", dict(base=6, pele=NEGRA, camisa="1f2a4a", peito=("EQUO", "4fc07a", 15), costas=("EQUOTERAPIA", "f4f2ea", 10), calca="3a5a8a", pe="bota:5a3a26"), "bone:1c1c20"),
    ("terapeuta", dict(base=5, pele=PARDA, camisa="1f2a4a", peito=("EQUO", "4fc07a", 15), costas=("EQUOTERAPIA", "f4f2ea", 10), calca="1c1c22", pe="tenis:f1efe6"), ""),
    ("veterinaria", dict(base=9, pele=PARDA, camisa="5ab8a0", peito=("VET", "ffffff", 14), costas=("CODEVIDA", "ffffff", 13), calca="4a9a88", cracha="f0c84a", pe="tenis:f1efe6"), "oculos-grau:2a2a30"),
]


def main():
    linhas = (len(TRAJES) + COLUNAS - 1) // COLUNAS; w, h = CELULA; atlas = Image.new("RGB", (COLUNAS * w, linhas * h)); txt = ["# Gerado por gerar_moradores.py: nome malha acessórios. A ordem é a do atlas dados/moradores.png."]
    for i, (nome, t, acess) in enumerate(TRAJES):
        g = np.random.default_rng(100 + i); atlas.paste(Image.fromarray(vestir(t, g)).resize(CELULA, Image.LANCZOS), (i % COLUNAS * w, i // COLUNAS * h)); txt.append(f"{nome} {t['base']} {acess}".strip())
    atlas.save(D / "moradores.png", optimize=True); (D / "trajes.txt").write_text("\n".join(txt) + "\n", encoding="utf-8"); print(len(TRAJES), "trajes", (D / "moradores.png").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
