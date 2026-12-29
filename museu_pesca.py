"""Materiais procedurais do Museu de Pesca de Santos."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parent / 'dados'
out.mkdir(exist_ok=True)
rng = np.random.default_rng(2220)


def ruido(im: Image.Image, ganho: float, escalas=(512, 160, 48, 16)) -> Image.Image:
    t = np.asarray(im, dtype=float)
    h, w = t.shape[:2]
    for n, f in zip(escalas, (1.0, 0.72, 0.55, 0.4)):
        gh = max(2, min(h, n))
        gw = max(2, min(w, n))
        a = Image.fromarray(rng.standard_normal((gh, gw)).astype('float32')).resize((w, h), Image.Resampling.BICUBIC)
        t += np.asarray(a)[:, :, None] * ganho * f
    return Image.fromarray(np.clip(t, 0, 255).astype('uint8'))


# 1) Reboco histórico creme/ocre-claro (repetível 512x512)
im = Image.new('RGB', (512, 512), (239, 224, 186))
d = ImageDraw.Draw(im)
for j in range(512):
    # Sutil variação vertical suave e repetível nas bordas
    wave = int(6 * np.sin(j * 2 * np.pi / 512.0))
    d.line((0, j, 512, j), fill=(239 + wave, 224 + wave, 186 + wave))
im = ruido(im, 4.5, (512, 180, 64, 24))
# Pequenas juntas horizontais bem sutis de estuque
arr = np.asarray(im, dtype=float)
for y in range(0, 512, 64):
    arr[y:y+2] *= 0.96
Image.fromarray(np.clip(arr, 0, 255).astype('uint8')).save(out / 'museu-reboco.png')


# 2) Telhas cerâmicas vermelhas tipo Marselha (repetível 512x512)
im = Image.new('RGB', (512, 512), (168, 66, 38))
d = ImageDraw.Draw(im)
rows, cols = 16, 16
th = 512 // rows
tw = 512 // cols
for r in range(rows):
    y0 = r * th
    y1 = (r + 1) * th
    shift = (tw // 2) if (r % 2) else 0
    for c in range(-1, cols + 1):
        x0 = c * tw + shift
        x1 = x0 + tw
        dv = int(rng.integers(-16, 17))
        base = (max(0, min(255, 196 + dv)), max(0, min(255, 86 + dv // 2)), max(0, min(255, 52 + dv // 3)))
        escuro = (max(0, base[0] - 42), max(0, base[1] - 28), max(0, base[2] - 20))
        claro = (min(255, base[0] + 24), min(255, base[1] + 18), min(255, base[2] + 14))
        d.rectangle((x0, y0, x1, y1), fill=base)
        # Canal central / relevo ondulado da telha Marselha
        d.rectangle((x0 + tw // 4, y0 + 2, x0 + tw * 3 // 4, y1 - 3), fill=escuro)
        d.rectangle((x0 + tw * 3 // 8, y0 + 2, x0 + tw * 5 // 8, y1 - 3), fill=base)
        d.line((x0 + 2, y0 + 2, x0 + 2, y1 - 3), fill=claro, width=2)
        d.line((x0, y1 - 3, x1, y1 - 3), fill=(115, 38, 22), width=3)
        d.line((x0, y0 + 1, x1, y0 + 1), fill=claro, width=1)
im = ruido(im, 4.0, (512, 128, 32, 12))
im.save(out / 'museu-telha.png')


# 3) Janela alta em arco com caixilho escuro e moldura branca (256x512)
W, H = 256, 512
im = Image.new('RGB', (W, H), (239, 224, 186))  # Fundo creme da parede
d = ImageDraw.Draw(im)
# Moldura branca saliente
d.rounded_rectangle((12, 14, W - 12, H - 10), radius=116, fill=(247, 243, 232), outline=(198, 190, 170), width=4)
d.rectangle((12, 130, W - 12, H - 10), fill=(247, 243, 232))
d.line((12, 130, 12, H - 10), fill=(198, 190, 170), width=4)
d.line((W - 12, 130, W - 12, H - 10), fill=(198, 190, 170), width=4)
# Sombra da moldura / vão interno
d.pieslice((28, 28, W - 28, 228), 180, 360, fill=(40, 49, 53))
d.rectangle((28, 128, W - 28, H - 30), fill=(40, 49, 53))
# Vidro escuro com leve reflexo azulado/céu
d.pieslice((38, 38, W - 38, 224), 180, 360, fill=(52, 70, 78))
d.rectangle((38, 131, W - 38, H - 40), fill=(44, 58, 66))
# Reflexo diagonal suave
poly = [(44, 240), (140, 135), (195, 135), (44, 305)]
d.polygon(poly, fill=(68, 88, 96))
d.polygon([(90, 430), (218, 285), (218, 330), (125, 430)], fill=(60, 78, 86))
# Bandeira superior radial e caixilhos
d.line((W // 2, 34, W // 2, H - 38), fill=(30, 36, 40), width=10)
d.line((34, 136, W - 34, 136), fill=(30, 36, 40), width=12)
for ang_deg in (215, 245, 295, 325):
    ang = np.radians(ang_deg)
    d.line((W // 2, 136, W // 2 + int(92 * np.cos(ang)), 136 + int(96 * np.sin(ang))), fill=(30, 36, 40), width=5)
for y_bar in (225, 315, 405):
    d.line((36, y_bar, W - 36, y_bar), fill=(30, 36, 40), width=7)
# Moldura inferior (peitoril)
d.rectangle((4, H - 36, W - 4, H - 6), fill=(250, 247, 238), outline=(182, 174, 154), width=3)
im = ruido(im, 2.0, (256, 64, 24))
im.save(out / 'museu-janela.png')


# 4) Porta alta em arco de madeira escura almofadada (256x512)
im = Image.new('RGB', (W, H), (239, 224, 186))
d = ImageDraw.Draw(im)
d.pieslice((10, 14, W - 10, 234), 180, 360, fill=(247, 243, 232), outline=(198, 190, 170), width=4)
d.rectangle((10, 124, W - 10, H), fill=(247, 243, 232))
# Vão da porta
d.pieslice((26, 28, W - 26, 228), 180, 360, fill=(44, 34, 28))
d.rectangle((26, 128, W - 26, H), fill=(76, 52, 38))
# Bandeira envidraçada superior
d.pieslice((36, 38, W - 36, 218), 180, 360, fill=(52, 66, 72))
for ang_deg in (210, 240, 270, 300, 330):
    ang = np.radians(ang_deg)
    d.line((W // 2, 128, W // 2 + int(90 * np.cos(ang)), 128 + int(88 * np.sin(ang))), fill=(28, 30, 32), width=5)
d.line((26, 128, W - 26, 128), fill=(36, 26, 20), width=14)
# Folhas duplas de madeira com almofadas
d.line((W // 2, 134, W // 2, H), fill=(34, 22, 16), width=8)
for sx in (38, W // 2 + 12):
    ex = sx + (W // 2 - 50)
    for y0, y1 in ((158, 285), (305, 430), (446, 496)):
        d.rectangle((sx, y0, ex, y1), fill=(94, 65, 46), outline=(44, 28, 20), width=4)
        d.rectangle((sx + 10, y0 + 10, ex - 10, y1 - 10), fill=(80, 54, 38), outline=(112, 80, 58), width=2)
# Maçanetas metálicas discretas
d.ellipse((W // 2 - 20, 335, W // 2 - 10, 355), fill=(210, 186, 124))
d.ellipse((W // 2 + 10, 335, W // 2 + 20, 355), fill=(210, 186, 124))
im = ruido(im, 2.2, (256, 64, 24))
im.save(out / 'museu-porta.png')

print('Geradas 4 texturas do Museu de Pesca em', out)
