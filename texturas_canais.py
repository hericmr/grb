"""Gera dados/talude.png e dados/talude-concreto.png, as paredes inclinadas dos canais.

Textura própria, desenhada por código a partir do que as fotos mostram: blocos de pedra com limo
na parte alta, uma fiada de drenos na quebra do talude e concreto com juntas verticais perto da água.
U cobre 12 m ao longo do canal. V vai da borda (0) ao fundo (1), com a quebra em QUEBRA e a água em AGUA.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

L, A = 2048, 512
QUEBRA, AGUA = .50, .76

def ruido(rng, nx, ny):
    """Ruído suave que se repete na horizontal, entre 0 e 1."""
    n = rng.random((ny + 1, nx)).astype("float32")
    n = np.concatenate([n[:, -2:], n, n[:, :2]], 1)
    largura = L * (nx + 4) // nx
    im = Image.fromarray((n * 255).astype("uint8")).resize((largura, A), Image.BICUBIC)
    corte = 2 * L // nx
    return np.asarray(im.crop((corte, 0, corte + L, A)), "float32") / 255

def gerar(nome, semente, pedra):
    rng = np.random.default_rng(semente)
    tom = np.full((A, L, 3), (134, 131, 120) if pedra else (122, 120, 112), "float32")
    kq, ka = int(A * QUEBRA), int(A * AGUA)
    blocos = Image.new("L", (L, A), 128); d = ImageDraw.Draw(blocos)
    if pedra:
        # Lajes de pedra em fiadas, com emendas desencontradas.
        fiadas = 6; h = kq / fiadas
        for j in range(fiadas):
            n = 22 + j % 3; w = L / n; desvio = (j % 2) * w / 2
            for i in range(-1, n + 1):
                x = i * w + desvio; c = 128 + int(rng.integers(-20, 21))
                for k in (0, L, -L):
                    d.rectangle((x + k + 1, j * h + 1, x + k + w - 2, (j + 1) * h - 1), fill=c)
                    d.line((x + k, j * h, x + k, (j + 1) * h), fill=74)
            d.line((0, j * h, L, j * h), fill=80)
    for x in range(0, L, L // (4 if pedra else 5) + 1):
        d.line((x, kq if pedra else 0, x, A), fill=66, width=3)  # juntas de concretagem
    tom *= (np.asarray(blocos.filter(ImageFilter.GaussianBlur(.6)), "float32") / 128)[..., None]
    grande, medio = ruido(rng, 6, 3), ruido(rng, 24, 12)
    fino = .5 * ruido(rng, 128, 48) + .5 * ruido(rng, 512, 170)
    tom *= (.72 + .22 * medio + .36 * fino)[..., None]
    v = (np.arange(A, dtype="float32") / A)[:, None]
    # Limo: forte no talude alto, ralo no concreto, contínuo na linha da água.
    alto = np.clip((v - .03) / .10, 0, 1) * np.clip((QUEBRA - v) / .05, 0, 1)
    limo = alto * np.clip(((.62 if pedra else .30) * grande + .5 * medio + .3 * fino - .50) * 3.6, 0, .88)
    limo = np.maximum(limo, np.clip(1 - abs(v - AGUA + .02) / .07, 0, 1) * (.35 + .4 * medio))
    verde = np.stack([58 + 38 * fino, 66 + 44 * fino, 30 + 20 * fino], -1)
    tom = tom * (1 - limo[..., None]) + verde * limo[..., None]
    # Escorridos escuros descem dos drenos e das juntas.
    colunas = np.clip(ruido(rng, 64, 1) - .58, 0, 1) * 1.5
    tom *= (1 - colunas * np.clip((v - .04) * 3, 0, 1) * .55)[..., None]
    tom *= (1 - .50 * np.clip((v - AGUA + .09) / .12, 0, 1))[..., None]
    im = Image.fromarray(np.clip(tom, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    d.rectangle((0, kq - 1, L, kq + 3), fill=(76, 75, 66)); d.line((0, kq + 4, L, kq + 4), fill=(158, 154, 141))
    for i in range(4):
        x = int((i + .5) * L / 4 + rng.integers(-48, 48)); y = kq - 17
        d.rectangle((x - 26, y - 2, x + 26, y + 13), fill=(104, 101, 92)); d.rectangle((x - 21, y, x + 21, y + 12), fill=(16, 18, 15))
    im.quantize(200, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(nome)

gerar("dados/talude.png", 7, True)
gerar("dados/talude-concreto.png", 19, False)
