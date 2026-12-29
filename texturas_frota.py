"""Texturas de la flota a 512 px con paleta de 256 colores."""
from pathlib import Path
from PIL import Image
AQUI = Path(__file__).resolve().parent
for n in ('uno','civic','corolla','hilux','bus'):
    im = Image.open(AQUI.parent/f'modelos-origem/{n}.png').convert('RGB')
    if n == 'hilux': im = im.point(lambda v: round(255*(v/255)**.55))  # Venía casi negra.
    im = im.resize((512, 512*im.height//im.width), Image.LANCZOS).quantize(256, dither=Image.Dither.NONE)
    im.save(AQUI/f'dados/frota-{n}.png', optimize=True); print(n, im.size, (AQUI/f'dados/frota-{n}.png').stat().st_size)
