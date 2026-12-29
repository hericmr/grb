"""Gera o terreno inicial, quadrantes de 1 km e blocos do minimapa."""
from pathlib import Path
from struct import unpack_from
import json
from PIL import Image

dados = Path(__file__).resolve().parent.parent / 'dados'
pasta = dados / 'partes'
pasta.mkdir(exist_ok=True)
raw = (dados / 'terreno.bin').read_bytes()
inicio = bytearray(raw[:4])
partes = {}
i = 4
while i < len(raw):
    x, y, cor, n = unpack_from('<hhII',raw,i)
    fim = i + 12 + n*12
    if 0 <= x <= 5 and 13 <= y <= 19:
        destino = inicio
    else:
        destino = partes.setdefault(f'{x//4}_{y//4}', bytearray(raw[:4]))
    destino.extend(raw[i:fim])
    i = fim
assert i == len(raw)
(dados/'inicio.bin').write_bytes(inicio)
for chave, bloco in partes.items():
    (pasta/f'{chave}.bin').write_bytes(bloco)
with Image.open(dados/'mapa.png') as mapa:
    for y in range(0, mapa.height, 512):
        for x in range(0, mapa.width, 512):
            mapa.crop((x,y,min(x+512,mapa.width),min(y+512,mapa.height))).save(pasta/f'm{ x//512 }_{ y//512 }.png')
(pasta/'indice.js').write_text('window.setoresSantos = new Set('+json.dumps(sorted(partes))+')\n')
