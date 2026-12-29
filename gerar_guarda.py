"""Uniforme azul da guarda municipal, a partir do atlas da PM. Brasão e letreiro são genéricos."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base = Path(__file__).resolve().parent
atlas = Image.open(base/'dados/pm.png').convert('RGB')
rgb = np.asarray(atlas).astype(float)/255
luz = rgb @ [.3,.59,.11]
croma = rgb.max(2)-rgb.min(2)
# O tecido cinza da farda tem pouca cor e brilho médio. Colete, botas e pele ficam como estão.
tecido = np.clip((luz-.17)/.07,0,1)*np.clip((.12-croma)/.04,0,1)
tecido[:,1536:] = 0
tecido[885:] = 0  # botas
azul = np.clip(luz[...,None]*[.42,.76,1.5],0,1)
novo = Image.fromarray(((rgb*(1-tecido[...,None])+azul*tecido[...,None])*255).astype('uint8'))
d = ImageDraw.Draw(novo)
FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def escudo(x,y,l,a):
    """Escudo liso, com uma onda e um ponto. Não copia nenhum emblema oficial."""
    pontos = [(x-l,y-a),(x+l,y-a),(x+l,y+a*.25),(x,y+a),(x-l,y+a*.25)]
    d.polygon(pontos,fill=(236,240,244))
    d.polygon([(x+(px-x)*.78,y+(py-y)*.78) for px,py in pontos],fill=(28,74,150))
    d.line([(x-l*.6,y+a*.1),(x-l*.2,y-a*.1),(x+l*.2,y+a*.1),(x+l*.6,y-a*.1)],fill=(236,240,244),width=max(2,int(a*.14)))
    d.ellipse([x-l*.2,y-a*.62,x+l*.2,y-a*.62+l*.4],fill=(245,205,80))

farda = (40,72,142)
d.rectangle([312,232,378,282],fill=(16,30,66))
d.rectangle([314,234,376,280],outline=(236,240,244),width=2)
for i,t in enumerate(('GUARDA','MUNICIPAL')):
    f = ImageFont.truetype(FONTE,13 if i==0 else 9)
    d.text((345,248+i*18),t,font=f,fill=(240,243,246),anchor='mm')
# Cobre a bandeira e os brasões das mangas e do boné.
d.polygon([(130,215),(160,210),(176,250),(145,262)],fill=farda)
d.polygon([(1372,215),(1400,216),(1402,262),(1378,258)],fill=farda)
d.rectangle([432,218,474,274],fill=farda);escudo(452,246,13,17)
d.ellipse([722,216,776,274],fill=farda);escudo(749,246,17,22)
d.ellipse([278,10,322,46],fill=(34,64,128));escudo(300,29,11,14)
d.polygon([(796,14),(816,18),(816,44),(800,40)],fill=(34,64,128))
novo.resize((1024,512),Image.LANCZOS).save(base/'dados/gm.png',optimize=True)
