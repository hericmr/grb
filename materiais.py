"""Materiais procedurais para a cena OpenGL."""
from PIL import Image,ImageDraw,ImageFilter,ImageOps,ImageChops,ImageFont
from random import Random
from math import *
rng=Random(14)
U=rng.uniform
def save(im,k):im.save('dados/'+k+'.png')
def noise(w,h,d):
 return Image.frombytes('L',(w,h),rng.randbytes(w*h)).resize(d,Image.Resampling.BICUBIC)
def tint(c,f):return tuple(min(255,int(v*f)) for v in c)
# Céu panorâmico
size=(3072,640)
n=noise(22,7,size)
for i in range(1,8):n=Image.blend(n,noise(22*2**i,7*2**i,size),.34*(.76**(i-1)))
sky=Image.new('RGB',size);d=ImageDraw.Draw(sky)
for y in range(640):
 t=(y/639)**1.6
 d.line((0,y,3072,y),tuple(int(a+(b-a)*t) for a,b in zip((56,137,184),(255,232,199))))
cloud=ImageOps.colorize(n,'#d2cfcc','#fffcf2',blackpoint=105,whitepoint=165)
sky.paste(cloud,mask=n.point(lambda v:max(0,min(234,(v-124)*6))))
save(sky,'ceu')
size=(512,512)
n=noise(512,512,size)
for i in (136,64,21,6):n=Image.blend(n,noise(i,i,size),.19)
save(n.point(lambda x:128+(x-128)*.27).convert('RGB'),'granito')
# Textura de uma ponta de ramo, com folhas largas agrupadas em rosetas.
for k in range(3):
 im=Image.new('RGBA',(512,256));d=ImageDraw.Draw(im)
 for i in range(65):
  a=U(0,2*pi);r=sqrt(U(0,1))
  x=256+r*210*cos(a);y=127+r*86*sin(a)
  d.line((256,192,x,y),'#524432',2)
  for j in range(6):
   b=j*pi/3+U(-.4,.4);l=U(18,42)
   u=cos(b)*l;v=sin(b)*l*.8
   c=[(75,107,46),(96,124,47),(116,128,49)][k]
   if U(0,1)<[.016,.06,.19][k]:c=rng.choice([(188,72,31),(219,151,34),(149,55,21)])
   br=(1.44-y/258)*U(.7,1.32)
   for s in [-1,1]:
    pts=[(x+u*t-v*w*s,y+v*t+u*w*s) for t,w in [(0,0),(.42,.19),(.73,.26),(.93,.17),(1,0)]]
    d.polygon(pts,tint(c,br*(1+s*.14)))
 save(im,'copa'+str(k))
im=Image.new('RGBA',(512,256));d=ImageDraw.Draw(im)
for i in range(110):
 x=i*4;w=117*sin(i*pi/118)**.65
 for side in [-1,1]:
  e=w*side*U(.72,1.04)
  d.polygon([(x,128),(x+5,128),(x+50,128+e*.64),(x+71,128+e),(x+41,128+e*.64)],tint((87,114,51),U(.55,1.38)+side*.14))
d.line((0,128,506,128),'#aca053',3);save(im,'folha')
# Janelas, persianas, unidades de ar e revestimentos
for k in range(6):
 im=Image.new('RGB',(512,512),'#ede8de');d=ImageDraw.Draw(im)
 for i in range(4):
  for j in range(4):
   x=i*128;y=j*128
   def rec(a,b,w,h,c):d.rectangle((x+a,y+b,x+a+w-1,y+b+h-1),c)
   rec(0,0,128,128,['#f6efdf','#ede5d9','#ededdf','#ece2cf','#ebece6','#dadad3'][k])
   rec(0,0,128,6,'#b3a799');rec(0,6,128,2,'#fffbea')
   a=[17,3,9,24,5,12][k]
   if k in (2,3,5):rec(0,0,12,128,['#9c5b43','#708681','#a77245'][k%3])
   rec(a,16,128-2*a,90,'#484a49')
   for t in range(3):
    w=(122-2*a)//3
    u=a+3+t*w
    rec(u,19,w-2,81,tint((81,108,122),U(.6,1.37)))
    rec(u,19,w-2,10,'#384448')
    if rng.random()<.65:
     h=rng.randint(8,76)
     rec(u,19,w-2,h,'#c5bdb1')
     for l in range(20,18+h,4):rec(u,l,w-2,1,'#aaa7a0')
   rec(a-3,103,134-2*a,6,'#fffbee')
   if rng.random()<.32:
    rec(64,90,36,25,'#8f867c');rec(67,89,34,21,'#e2ddd0')
    for l in range(92,108,3):rec(71,l,18,1,'#676762')
   if k in (1,4):rec(0,109,128,19,'#aaa59c')
 save(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM),'predio'+str(k))
for i,name in enumerate(['GONZAGA','BOQUEIRÃO','EMBARÉ','APARECIDA','PONTA DA PRAIA']):
 im=Image.new('RGB',(512,128),'#11615e');d=ImageDraw.Draw(im)
 d.rounded_rectangle((5,5,506,122),12,outline='white',width=4)
 d.text((235,66),name,'white',font=ImageFont.truetype('DejaVuSans-Bold.ttf',44),anchor='mm')
 d.line([(440,76),(463,52),(486,76)],'white',7);d.line((463,53,463,94),'white',7)
 save(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM),'placa'+str(i))
im=Image.new('RGB',(512,512),'#948c7c');d=ImageDraw.Draw(im)
for y in range(0,512,12):
 for x in range(-6,512,12):
  a=x+y%24//2
  d.rectangle((a,y,a+10,y+10),tint((222,212,197),U(.83,1.1)))
save(im,'mosaico')

# Areia compacta de Santos, periódica: grão fino, marolas de vento, pegadas e conchas.
import numpy as np
nrng=np.random.default_rng(2026)
N=1024
def campo_areia(m):
 a=nrng.standard_normal((m,m))
 u=np.arange(N)*m/N
 i=u.astype(int);f=u-i;t=f*f*(3-2*f)
 r=a[:,i]*(1-t)+a[:,(i+1)%m]*t
 return r[i]*(1-t[:,None])+r[(i+1)%m]*t[:,None]
yy,xx=np.mgrid[0:N,0:N]/N
# Altura do solo em centímetros. A luz sai da inclinação, como no resto do cenário.
desvio=campo_areia(5)*.30+campo_areia(13)*.10
marola=np.sin(2*pi*(yy*26+xx*3+desvio))*np.clip(.55+campo_areia(6)*.45,0,1)
alt=marola*.34+campo_areia(9)*.55+campo_areia(40)*.16+campo_areia(120)*.07
def carimbo(cx,cy,a,comp,larg,fundo):
 dx=(xx*N-cx+N/2)%N-N/2;dy=(yy*N-cy+N/2)%N-N/2
 u=(dx*cos(a)+dy*sin(a))/comp;v=(-dx*sin(a)+dy*cos(a))/(larg*(1+.22*u))
 r=np.sqrt(u*u+v*v)
 return -fundo*np.clip(1-r**4,0,1)+fundo*.38*np.exp(-((r-1.16)/.16)**2)
# Um ponto equivale a cerca de 6 mm. Três rastros cruzam o ladrilho e saem pela borda oposta.
for x,y,a in [(120,40,1.26),(700,900,-2.55),(420,300,.30)]:
 for k in range(9):
  lado=17*(1 if k%2 else -1)
  px=x+cos(a)*k*112-sin(a)*lado+nrng.uniform(-7,7);py=y+sin(a)*k*112+cos(a)*lado+nrng.uniform(-7,7)
  alt+=carimbo(px,py,a+nrng.uniform(-.12,.12),21,8.5,nrng.uniform(.9,1.5))
gx=np.roll(alt,-2,1)-np.roll(alt,2,1);gy=np.roll(alt,-2,0)-np.roll(alt,2,0)
luz=np.clip(gx*20+gy*26,-46,34)
grao=campo_areia(512)*4.5+nrng.standard_normal((N,N))*6.5
escuro=(nrng.random((N,N))<.012)*nrng.uniform(-34,-14,(N,N))
delta=luz+grao+escuro+campo_areia(4)*3.5+campo_areia(11)*3
areia_rgb=np.stack((231+delta,211+delta*.97,178+delta*.90),axis=-1)
im=Image.fromarray(np.clip(areia_rgb,0,255).astype('uint8'));d=ImageDraw.Draw(im)
for i in range(34):
 x,y,r=nrng.uniform(8,N-8),nrng.uniform(8,N-8),nrng.uniform(1.6,3.6)
 d.ellipse((x-r+1,y-r*.7+2,x+r+1,y+r*.7+2),(150,130,104));d.ellipse((x-r,y-r*.7,x+r,y+r*.7),[(250,244,232),(238,214,194),(205,190,176)][i%3])
im.resize((512,512),Image.Resampling.LANCZOS).save('dados/areia.png')
# Textura de lajotas de concreto das calçadas (256x256, periódica).
im=Image.new('RGB',(256,256),(244,241,235));d=ImageDraw.Draw(im)
lrng=np.random.default_rng(77)
for j in range(4):
 for i in range(4):
  v=int(241+((i*7+j*13)%11)-5);x0,y0=i*64,j*64
  d.rectangle((x0+2,y0+2,x0+61,y0+61),(v,v-2,v-6))
  d.line((x0+2,y0+2,x0+61,y0+2),(253,251,247),2)
  d.line((x0+2,y0+2,x0+2,y0+61),(252,250,245),2)
  d.line((x0+2,y0+62,x0+62,y0+62),(192,186,176),2)
  d.line((x0+62,y0+2,x0+62,y0+62),(192,186,176),2)
arr=np.clip(np.array(im,float)+lrng.standard_normal((256,256,1))*5.5,0,255).astype('uint8')
Image.fromarray(arr).save('dados/lajota.png')
