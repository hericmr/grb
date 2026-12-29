"""Gera dados/copa-morro.png, a textura das copas dos morros, a partir das fotos da Ilha Urubuqueçaba.

A fonte é dados/ilha.png, feita por gerar_ilha.py com o modelo de Emilio Cid (CC BY 4.0).
Requer numpy, pillow e scipy. Uso: python3 gerar_morros.py
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, minimum_filter

DADOS = Path(__file__).resolve().parent / 'dados'
LADO, PEDACO, PASSO = 1024, 64, 32   # em pixels, na mesma escala da ilha (cerca de 7 px por metro)
rng = np.random.default_rng(195773474)


def folhagem(foto):
    """Só a mata. Rocha, espuma e água ficam de fora."""
    r, g, b = (gaussian_filter(foto[..., k], 2) for k in range(3))
    return (g > r + 3) & (g > b + 12) & (g < 190)


def costurar(foto, mata):
    """Cobre um quadrado sem emendas com pedaços da ilha, escolhidos pela semelhança com os vizinhos."""
    cheio = minimum_filter(mata, PEDACO, origin=-(PEDACO // 2), mode='constant', cval=0)
    lugares = np.argwhere(cheio)
    if len(lugares) < 200:   # aceita pequenas falhas quando há poucos trechos inteiros
        soma = np.pad(mata.astype(float), 1).cumsum(0).cumsum(1)
        n = PEDACO
        parte = (soma[n:-1, n:-1] - soma[:-n-1, n:-1] - soma[n:-1, :-n-1] + soma[:-n-1, :-n-1]) / n**2
        lugares = np.argwhere(parte > .985)
    print(len(lugares), 'trechos de mata disponíveis')
    rampa = np.clip((np.arange(PEDACO) + .5) / (PEDACO - PASSO), 0, 1)
    rampa = np.minimum(rampa, rampa[::-1]); rampa = rampa * rampa * (3 - 2 * rampa)
    peso = np.outer(rampa, rampa)[..., None] + 1e-4
    total, pesos = np.zeros((LADO, LADO, 3)), np.zeros((LADO, LADO, 1))
    for y in range(0, LADO, PASSO):
        for x in range(0, LADO, PASSO):
            quadro = np.ix_((y + np.arange(PEDACO)) % LADO, (x + np.arange(PEDACO)) % LADO)
            feito = pesos[quadro]; alvo = total[quadro] / np.maximum(feito, 1e-9); usa = feito > .01
            melhor = None
            for a, b in lugares[rng.integers(len(lugares), size=48)]:
                p = foto[a:a+PEDACO, b:b+PEDACO]
                if rng.random() < .5:
                    p = p[:, ::-1]
                erro = (((p - alvo) ** 2) * usa).sum() / max(1, usa.sum())
                if melhor is None or erro < melhor[0]:
                    melhor = erro, p
            # Peso alto deixa um pedaço dominar cada ponto e preserva o recorte das folhas.
            w = peso ** 3
            total[quadro] += melhor[1] * w; pesos[quadro] += w
    return total / pesos


if __name__ == '__main__':
    foto = np.asarray(Image.open(DADOS / 'ilha.png').convert('RGB')).astype(float)
    mata = folhagem(foto)
    media, desvio = foto[mata].mean(0), foto[mata].std(0)
    print('Cor média da mata da ilha:', media.round(1))
    im = costurar(foto, mata)
    # Tira manchas grandes, que se repetiriam na encosta, e devolve a média e o contraste da ilha.
    im -= .7 * (gaussian_filter(im, (40, 40, 0), mode='wrap') - im.mean((0, 1)))
    im = (im - im.mean((0, 1))) / im.std((0, 1)) * desvio + media
    Image.fromarray(im.clip(0, 255).astype('u1')).quantize(200, dither=Image.Dither.FLOYDSTEINBERG).save(
        DADOS / 'copa-morro.png', optimize=True)
