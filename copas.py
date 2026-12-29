"""Atlas dados/copas.png: folhagem verde e as floradas de flamboyant, cássia e paineira."""
from random import Random
from math import cos, sin, pi, sqrt
from PIL import Image, ImageDraw

L, E = 256, 3
r = Random(1945)
# Folhas, flores e fração de flores em cada quadrante.
tipos = [(('#4f7a34','#5f8d3c','#3f682c','#77a04a'),(),0),
         (('#4c7a35','#5d8a3c'),('#e2401f','#f05a2a','#c92e18','#f77b3c'),.72),
         (('#55823a','#6a9441'),('#f4c81e','#ffdb48','#e0ad12'),.62),
         (('#58803e','#6d9348'),('#e58ab4','#f3aecb','#cf6e9e'),.62)]
atlas = Image.new('RGBA',(2*L,2*L))
for k,(folhas,flores,parte) in enumerate(tipos):
    fundo = (flores or folhas)[0]
    im = Image.new('RGBA',(L*E,L*E),fundo+'00'); d = ImageDraw.Draw(im)
    c = L*E/2
    for a in range(9):
        ang = a*2*pi/9+r.uniform(-.2,.2)
        d.line((c,c,c+cos(ang)*c*.72,c+sin(ang)*c*.72),'#5a4a38',5)
    grumos = [(c+cos(a)*q*c*.62,c+sin(a)*q*c*.62) for a,q in ((r.uniform(0,2*pi),sqrt(r.random())) for _ in range(46))]
    for i in range(1500):
        gx,gy = grumos[i%len(grumos)]
        a,q = r.uniform(0,2*pi),sqrt(r.random())*c*.26
        x,y = gx+cos(a)*q,gy+sin(a)*q
        flor = r.random()<parte
        cor = r.choice(flores if flor else folhas)
        # Folhas de trás são desenhadas primeiro e ficam mais escuras.
        luz = .62+.38*i/1500+r.uniform(-.06,.06)
        cor = tuple(min(255,int(int(cor[j:j+2],16)*luz)) for j in (1,3,5))
        t,w = (r.uniform(11,17),r.uniform(9,14)) if flor else (r.uniform(20,32),r.uniform(8,12))
        b = r.uniform(0,pi)
        if hypot := sqrt((x-c)**2+(y-c)**2):
            if hypot+t>c*.97: continue
        d.polygon([(x+cos(b)*t*cos(u)-sin(b)*w*sin(u),y+sin(b)*t*cos(u)+cos(b)*w*sin(u)) for u in (j*pi/5 for j in range(10))],cor)
    pequeno = im.resize((L,L),Image.Resampling.LANCZOS)
    # Mantém a cor nas bordas transparentes para não surgir contorno escuro à distância.
    base = Image.new('RGB',(L,L),fundo); base.paste(pequeno.convert('RGB'),mask=pequeno.getchannel('A').point(lambda v:255 if v>40 else 0))
    base.putalpha(pequeno.getchannel('A'))
    atlas.paste(base,(k%2*L,k//2*L))
atlas.save('dados/copas.png')
