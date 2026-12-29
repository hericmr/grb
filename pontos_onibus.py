"""Desenha dados/pontos-onibus.png: cartaz, adesivos e placas dos abrigos (pontos_onibus.h)."""
from PIL import Image, ImageDraw, ImageFont

K = 4
im = Image.new('RGB', (512*K, 512*K), '#808080')
d = ImageDraw.Draw(im)
fonte = lambda t: ImageFont.truetype('DejaVuSans-Bold.ttf', t*K)
s = lambda *v: [x*K for x in v]

# Cartaz com o esquema das linhas, inventado para o jogo.
d.rectangle(s(0, 0, 256, 320), '#f4f5ef')
d.rectangle(s(0, 0, 256, 44), '#8cc63f')
d.text(s(12, 9), 'LINHAS DE ÔNIBUS', 'white', fonte(21))
d.polygon(s(20, 70, 236, 58, 240, 205, 150, 222, 30, 196), '#dfe5df')
for cor, p in (('#d2473a', (30, 90, 90, 84, 128, 130, 210, 190)), ('#2f7dbd', (40, 180, 100, 150, 170, 150, 228, 80)),
               ('#3b9a4a', (60, 72, 66, 150, 120, 205)), ('#e2a22c', (150, 66, 160, 120, 140, 212))):
    d.line(s(*p), cor, 4*K, 'curve')
    for i in range(0, len(p), 2):
        d.ellipse(s(p[i]-5, p[i+1]-5, p[i]+5, p[i+1]+5), 'white', cor, 2*K)
for i in range(8):
    y = 236+i*10
    d.rectangle(s(14, y, 24, y+6), ('#d2473a', '#2f7dbd', '#3b9a4a', '#e2a22c')[i % 4])
    d.rectangle(s(30, y+1, 105+(i*37) % 50, y+5), '#8b918c')
for i in range(13):
    for j in range(13):
        if (i*7+j*5+i*j) % 3 == 0 or (min(i, 12-i) < 3 and min(j, 12-j) < 3 and not (i > 9 and j > 9)):
            d.rectangle(s(176+i*5, 238+j*5, 180+i*5, 242+j*5), '#20241f')

# Adesivo de acessibilidade.
d.rectangle(s(256, 0, 384, 128), '#1f6fb5')
d.ellipse(s(303, 14, 319, 30), 'white')
d.line(s(311, 34, 314, 68, 340, 68, 352, 98, 362, 94), 'white', 8*K, 'curve')
d.line(s(313, 48, 334, 48), 'white', 6*K)
d.arc(s(283, 52, 337, 106), 20, 262, 'white', 7*K)


def onibus(x, y, t):
    r = lambda a, b, c, e: s(x+a*t, y+b*t, x+c*t, y+e*t)
    d.rounded_rectangle(r(-.30, -.36, .30, .27), .08*t*K, 'white')
    d.rectangle(r(-.23, -.22, .23, .05), '#1f5fa6')
    for a in (-.22, .13):
        d.ellipse(r(a, .11, a+.09, .20), '#1f5fa6')
        d.rectangle(r(a-.01, .27, a+.10, .36), 'white')


# Placa redonda dos pilares verdes, da Praça Mauá, e placa das estacas.
d.rectangle(s(384, 0, 512, 128), '#149f2b')
d.ellipse(s(390, 6, 506, 122), '#1f5fa6', '#dfe9f2', 3*K)
onibus(448, 64, 88)
d.rectangle(s(256, 128, 384, 320), '#1f5fa6')
onibus(320, 196, 96)
d.text(s(320, 268), 'PONTO', 'white', fonte(25), anchor='mm')
d.text(s(320, 296), 'DE ÔNIBUS', 'white', fonte(17), anchor='mm')

# Lateral da lixeira.
d.rectangle(s(384, 128, 512, 320), '#1f5c3f')
d.text(s(448, 176), 'LIXO', '#e9efe6', fonte(32), anchor='mm')
d.rectangle(s(384, 212, 512, 218), '#8a7a4c')
d.text(s(448, 262), 'Santos', '#c9d8cb', fonte(22), anchor='mm')
im.resize((512, 512), Image.LANCZOS).save('dados/pontos-onibus.png')
