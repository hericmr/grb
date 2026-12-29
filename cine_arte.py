"""Materiais procedurais e tipografia do Cine Arte Posto 4."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

out=Path(__file__).resolve().parent/'dados'
marfim='#fff9e9'
verde='#145840'
rubro='#b52c29'
rng=np.random.default_rng(4418)

def texto(x,y,s,n,cor):
    d.text((x,y),s,fill=cor,anchor='mm',font=ImageFont.truetype('DejaVuSans-Bold.ttf',n))

im=Image.new('RGB',(1024,344),marfim)
d=ImageDraw.Draw(im)
d.rectangle((0,305,1024,344),verde)
d.polygon([(0,305),(360,305),(425,344),(0,344)],'#e9b34a')
d.line((328,41,328,265),'#b0ad95',3)
texto(669,113,'Cine Arte',110,'#153b32')
texto(665,228,'Posto 4',75,verde)
texto(162,232,'Santos',60,'#343b35')
d.polygon([(109,81),(214,81),(214,151),(162,183),(109,151)],rubro)
for x in [113,154,195]:d.rectangle((x,55,x+16,84),'#ba994f')
d.rectangle((105,70,218,88),'#cfad63')
d.ellipse((135,97,189,152),marfim)
d.polygon([(139,133),(183,133),(171,145),(149,145)],verde)
d.polygon([(161,103),(161,129),(143,129)],rubro)
im.save(out/'cine-arte.png')

im=Image.new('RGB',(512,560),marfim)
d=ImageDraw.Draw(im)
d.rectangle((195,75,317,397),rubro)
d.rectangle((95,175,417,297),rubro)
d.ellipse((236,167,276,207),marfim)
d.line([(173,275),(231,220),(290,245),(339,202)],marfim,20)
texto(256,482,'SALVAMENTO',47,rubro)
im.save(out/'cine-salva.png')
im=Image.new('RGB',(640,128),'#f4ecdc')
d=ImageDraw.Draw(im)
texto(320,65,'POSTO 4',112,rubro)
im.save(out/'cine-posto.png')

# Tijolos com bordas irregulares e juntas rebaixadas.
im=Image.new('RGB',(768,768),'#575349')
d=ImageDraw.Draw(im)
for j in range(14):
    y=j*768//14
    x=-int(rng.integers(20,160))
    while x<768:
        w=int(rng.integers(78,195))
        yt,yb=y+3,(j+1)*768//14-2
        v=int(rng.integers(92,133))
        p=[(x+4,yt+3),(x+w*.4,yt),(x+w-6,yt+2),(x+w-2,yb-6),(x+w-10,yb),(x+7,yb-2),(x+2,yb-9)]
        d.polygon(p,(v+5,v,v-9))
        d.line(p[:3],(v+43,v+39,v+28),4)
        d.line(p[3:6],(v-27,v-29,v-32),4)
        x+=w
def ruido(im,nome,ganho):
    t=np.asarray(im,dtype=float)
    for n,f in [(768,1),(200,.7),(48,.85),(14,.6)]:
        a=Image.fromarray(rng.standard_normal((n,n)).astype('float32')).resize(im.size,Image.Resampling.BICUBIC)
        t+=np.asarray(a)[:,:,None]*ganho*f
    Image.fromarray(np.clip(t,0,255).astype('uint8')).save(out/nome)
ruido(im,'cine-pedra.png',11)
im=Image.new('RGB',(512,384),'#f6efdf')
d=ImageDraw.Draw(im)
for j in range(384):
    k=int(46*np.exp(-j/27)+62*np.exp((j-384)/21))
    d.line((0,j,512,j),fill=(246-k,239-k,223-k))
ruido(im,'cine-reboco.png',4)
