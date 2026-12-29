"""Converte a cartografia original em cenário e texturas locais."""
import json,zipfile,random,math
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
from math import hypot,cos,sin,atan2
z=zipfile.ZipFile('../gta-main.zip')
def ler(p):return json.loads(z.read('gta-main/'+p+'.json'))
m=ler('maps/santos'); f=ler('maps/santos_features')
random.seed(41)
out=Path('dados');out.mkdir(exist_ok=True)
file=open(out/'cidade.txt','w')
S=.545
def coords(a):return [(round(x*S,2),round(y*S,2)) for x,y in a]
def emit(k,h,p,name='-'):
 print(k,round(h,2),len(p),*(v for pt in p for v in pt),name or '-',file=file)
mask=Image.new('L',(5100,8200));d=ImageDraw.Draw(mask)
areas=[]; roads=[];build=[];trees=[];lights=[]
for k,c in [('mar','#418c93'),('praia','#e2c69d'),('verde','#85984e'),('agua','#43a5ad'),('porto','#abaea6')]:
 for a in f[k]:
  p=coords(a['poly_px']); areas.append((p,c));d.polygon(p,1)
  if k in ['mar','agua']:emit('water',0,p)
for a in f['canais']:
 p=coords(a['pontos']);roads.append((p,7,'canal'));d.line(p,1,10)
asfalto=Image.new('L',mask.size);ad=ImageDraw.Draw(asfalto)
for a in m['ruas']:
 p=coords(a['pontos']);w=min(13,a['largura']*1.13);name=a['nome']
 if len(p)<2:continue
 roads.append((p,w,a['tipo']));d.line(p,1,int(w+6),joint='curve')
 if a['tipo']=='cycleway':emit('cycle',w,p)
 if w>=3:
  emit('road',w,p,name);ad.line(p,1,int(w+3),joint='curve')
 if name in ['Avenida Vicente de Carvalho','Avenida Bartholomeu de Gusmão','Avenida Presidente Wilson'] and p[-1][0]>p[0][0]:
  emit('route',0,p)
for a in ler('maps/santos_predios_godot')['predios']:
 p=coords(a['poly_px'])
 if len(p)<3:continue
 h=min(80,a['altura_m']);build.append((p,h));d.polygon(p,2)
def free(x,y,r):
 return x>r and y>r and x<4883-r and y<8092-r and not mask.crop((x-r,y-r,x+r,y+r)).getbbox()
# Preenche lacunas do levantamento com volumes alinhados às vias.
for p,w,t in sorted(roads,key=lambda a:-a[1]):
 if w<5 or t=='canal':continue
 for (x,y),(u,v) in zip(p,p[1:]):
  L=hypot(u-x,v-y)
  if L<15:continue
  a,b=(u-x)/L,(v-y)/L
  for j in range(9,int(L),21):
   for side in [-1,1]:
    r=random.randint(6,9);off=side*(w/2+r+6)
    X=x+a*j-b*off;Y=y+b*j+a*off
    if not free(X,Y,r+2):continue
    block=[(round(X+a*i-b*k,2),round(Y+b*i+a*k,2)) for i,k in [(-r,-r),(r,-r),(r,r),(-r,r)]]
    h=random.choice([5,7,10,15,22,30,36] if w<9 else [20,32,38,45,54,60])
    build.append((block,h));d.polygon(block,2)
for p,h in build:emit('house',h,p)
for p,w,t in roads:
 if w<5 or t=='canal':continue
 for (x,y),(u,v) in zip(p,p[1:]):
  L=hypot(u-x,v-y)
  if L<10:continue
  a,b=(u-x)/L,(v-y)/L
  for j in range(6,int(L),15 if w>8 else 32):
   for side in [1,-1]:
    off=side*(w/2+2.2);X=x+a*j-b*off;Y=y+b*j+a*off
    if 0<X<4883 and 0<Y<8092 and mask.getpixel((int(X),int(Y)))!=2:
     if w>8 and j%30==6 and side==-1:lights.append((X,Y,atan2(b,a)))
     elif random.random()<.78:trees.append((X,Y,random.uniform(6,11)))
jardim=Image.new('L',mask.size)
jd=ImageDraw.Draw(jardim)
for p,c in areas:
 if c!='#85984e':continue
 jd.polygon(p,1)
 xs,ys=zip(*p)
 for i in range(int((max(xs)-min(xs))*(max(ys)-min(ys))/140)):
  x=random.uniform(min(xs),max(xs));y=random.uniform(min(ys),max(ys))
  if 0<x<4883 and 0<y<8092 and jardim.getpixel((int(x),int(y))) and mask.getpixel((int(x),int(y)))==1:trees.append((x,y,random.uniform(5,12)))
def clear(x,y):return not asfalto.getpixel((int(x),int(y)))
trees=[(x,y,h) for x,y,h in trees if clear(x,y) and hypot(x-725.55,y-4315.4)>23]
# Evitar copas sobrepostas e manter o mesmo porte na sombra e na malha.
grid={}; especies={}
def plantar(x,y,h,tipo):
 key=(int(x//6),int(y//6))
 for i in range(key[0]-1,key[0]+2):
  for j in range(key[1]-1,key[1]+2):
   if any(hypot(x-u,y-v)<5.8 for u,v in grid.get((i,j),[])):return
 grid.setdefault(key,[]).append((x,y))
 especies[x,y]=(round(h,2),tipo)
for i in range(9):
 a=.5+.32*i
 plantar(725.55+21*cos(a),4315.41+21*sin(a),10.7+1.4*sin(i*2.4),'imperial')
for x,y,h in trees:
 k=int(x*7+y*13)%100
 tipo='catappa' if k%10<6 else 'imperial' if k<40 else 'leque' if k<60 else 'pluma'
 altura={'catappa':6+h*.46,'imperial':5+h*.76,'leque':2+h*.52,'pluma':1.3+h*.32}[tipo]
 plantar(x,y,altura,tipo)
trees=[(x,y,h) for (x,y),(h,_) in especies.items()]
lights=[t for t in lights if clear(*t[:2])]
for x,y,h in trees:emit('tree',h,[(round(x,2),round(y,2))],especies[x,y][1])
for x,y,a in lights:emit('lamp',a,[(round(x,2),round(y,2))])
for a in ler('newdata/bairros')['bairros']:
 for p in a['poligonos_px']:
  if len(p)>2:emit('bairro',0,coords(p),a['nome'])
print(len(build),len(trees),flush=True)
# Células de 256 metros. O mapa geral é desenhado em paralelo.
chunks={}
def add(p,kind,data,pad=0):
 xs,ys=zip(*p)
 for i in range(max(0,int((min(xs)-pad)//256)),min(20,int((max(xs)+pad)//256)+1)):
  for j in range(max(0,int((min(ys)-pad)//256)),min(32,int((max(ys)+pad)//256)+1)):
   chunks.setdefault((i,j),[[],[],[],[]])[kind].append((p,data))
for p,c in areas:add(p,0,c)
for p,w,t in roads:add(p,1,(w,t),12)
for p,h in build:add(p,2,h,40)
for x,y,h in trees:add([(x,y)],3,h,22)
mini=Image.new('RGB',(2560,4096),'#202f3e');md=ImageDraw.Draw(mini)
for p,c in areas:md.polygon([(x/2,y/2) for x,y in p],{'#418c93':'#164c60','#85984e':'#246458'}.get(c,'#50616a'))
for p,w,t in roads:
 if t=='canal':md.line([(x/2,y/2) for x,y in p],'#3cacc8',4)
 elif w>=3:md.line([(x/2,y/2) for x,y in p],'#afc2c6' if w>8 else '#617587',max(1,int(w/2)))
mini.save(out/'mapa.png')
for (i,j),(ar,rs,bs,ts) in chunks.items():
 im=Image.new('RGB',(1024,1024),'#cdbda7');D=ImageDraw.Draw(im)
 def local(p):return [(round((x-i*256)*4),round((y-j*256)*4)) for x,y in p]
 for p,c in ar:D.polygon(local(p),c)
 for p,(w,t) in rs:
  if w>=3:D.line(local(p),'#dedacf',int(w*4)+16,joint='curve')
 for p,(w,t) in sorted(rs,key=lambda x:x[1][0]):
  q=local(p);W=int(4*w)
  col='#cdc4ae' if t=='canal' else '#bb5141' if t=='cycleway' else '#e5dfca' if w<3 else '#646266'
  D.line(q,col,W,joint='curve')
  for x,y in q:D.ellipse((x-W//2,y-W//2,x+W//2,y+W//2),col)
 sh=Image.new('L',im.size);sd=ImageDraw.Draw(sh)
 for p,h in bs:
  q=local(p)
  for (x,y),(u,v) in zip(q,q[1:]+q[:1]):sd.polygon([(x,y),(u,v),(u+h*2.3,v+h*1.7),(x+h*2.3,y+h*1.7)],70)
 for p,h in ts:
  x,y=local(p)[0];tipo=especies[p[0]][1]
  rng=random.Random(str(p[0]))
  z=h*.77 if tipo=='catappa' else h
  sd.line((x,y,x+z*2.3,y+z*1.7),109,3 if tipo=='catappa' else 2);x+=z*2.3;y+=z*1.7
  if tipo=='catappa':
   for k in range(78):
    r=rng.uniform(2,h*2.3);u=x+r*cos(k*2.4);v=y+r*sin(k*2.4)
    a=rng.uniform(2,6)
    sd.ellipse((u-a,v-a*.8,u+a,v+a*.8),rng.randint(68,139))
  else:
   for k in range(23):
    r=rng.uniform(8,14 if tipo=='leque' else 21)
    sd.line((x,y,x+r*cos(k*2.4),y+r*sin(k*2.4)),rng.randint(80,125),rng.choice([2,3,4]))
 im.paste((16,33,57),mask=sh.filter(ImageFilter.GaussianBlur(.95)))
 im.save(out/f'{i}_{j}.png',compress_level=2)
