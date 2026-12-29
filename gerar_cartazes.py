"""Cartazes inventados da fachada do Cine Arte: dados/cine-cartaz.png e dados/cine-meia-noite.png.

Não use cartazes de filmes reais no repositório: a arte deles tem dono.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent/'dados'
F = lambda n: ImageFont.truetype('DejaVuSans-Bold.ttf', n)

def cartaz(nome, tam, fundo, cor, linhas, desenho):
    w, h = tam; im = Image.new('RGBA', (w*3, h*3), fundo); d = ImageDraw.Draw(im); desenho(d, w*3, h*3)
    d.rectangle((12, 12, w*3-13, h*3-13), outline=cor, width=9)
    for texto, y, n in linhas: d.text((w*1.5, h*3*y), texto, fill=cor, anchor='mm', font=F(n))
    im.resize(tam, Image.Resampling.LANCZOS).save(D/nome)

def mar(d, w, h):
    d.ellipse((w*.28, h*.2, w*.72, h*.2+w*.44), fill='#f2b134')
    for i in range(5):
        y = h*(.5+i*.07)
        d.polygon([(0, y)]+[(x, y+(18 if (x//60+i) % 2 else -18)) for x in range(0, w+60, 60)]+[(w, h*.86), (0, h*.86)], fill=('#1f6f78', '#2a8a8f')[i % 2])

def noite(d, w, h):
    d.ellipse((w*.55, h*.1, w*.83, h*.1+w*.28), fill='#e8e3c8'); d.ellipse((w*.49, h*.08, w*.77, h*.08+w*.28), fill='#15172b')
    for i in range(9): d.rectangle((w*i/9, h*(.48+.05*(i*5 % 4)), w*(i+1)/9-6, h*.74), fill='#2c3054')

if __name__ == '__main__':
    cartaz('cine-cartaz.png', (230, 345), '#fff3d9', '#8c2f1b', [('MARÉ', .1, 110), ('ALTA', .91, 90)], mar)
    cartaz('cine-meia-noite.png', (322, 500), '#15172b', '#e8e3c8', [('ÚLTIMA', .81, 120), ('SESSÃO', .9, 120)], noite)
