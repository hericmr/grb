"""Arte estática do mapa aberto com M, em coordenadas da tela de 1280 × 720."""
import gzip
import json
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mapa import DADOS, MIN_X, MIN_Y, coordenada

S = 4
W, H = 960, 634
def projetar(p):
    x, y = coordenada(p)
    return round((x-MIN_X)*.0375*S), round(((y-MIN_Y)*.0375+.2)*S)

def gerar():
    mar = '#0b3146'
    terra = '#233647'
    mapa = Image.new('RGB', (W*S, H*S), terra)
    d = ImageDraw.Draw(mapa)
    elementos = json.loads(gzip.decompress((DADOS/'osm/camadas.json.gz').read_bytes()))['elements']
    costa, zonas, vias = {}, [], []
    classes = {'motorway':3,'trunk':3,'primary':3,'secondary':2,'tertiary':2,
               'residential':1,'unclassified':1,'living_street':1,'service':0}
    for obj in elementos:
        t = obj['tags']
        pts = [projetar(p) for p in obj['geometry']]
        natural = t.get('natural')
        via = t.get('highway','').removesuffix('_link')
        if natural == 'coastline':
            costa[obj['nodes'][0]] = (obj['nodes'][-1],pts)
        elif via in classes and t.get('indoor') != 'yes':
            vias.append((classes[via],pts))
        elif natural in ('wood','grassland') or t.get('landuse') in ('grass','forest','recreation_ground') or t.get('leisure') in ('park','garden'):
            zonas.append(('#20534f',pts))
        elif natural in ('sand','beach'):
            zonas.append(('#cfae78',pts))
        elif natural == 'water':
            zonas.append((mar,pts))

    # A costa aberta delimita o oceano ao sul. Os anéis fechados são ilhas.
    inicio, = costa.keys() - {fim for fim,_ in costa.values()}
    while costa:
        i = inicio if inicio in costa else next(iter(costa))
        linha = []
        while i in costa:
            i, parte = costa.pop(i)
            linha.extend(parte)
        if linha[0] != linha[-1]:
            linha.extend([(W*S,H*S),(0,H*S)])
            d.polygon(linha,mar)
        else:
            d.polygon(linha,terra)
        d.line(linha,'#418d99',S)
    for cor, pts in zonas:
        if len(pts)>2:d.polygon(pts,cor)
    with (DADOS/'relevo.bin').open('rb') as arq:
        _,x0,y0,passo,nx,ny = struct.unpack('<4siiIII',arq.read(24))
        z = np.fromfile(arq,dtype='<u2').reshape(ny,nx)*.1
    i,j = (MIN_X-x0)//passo,(MIN_Y-y0)//passo
    h = z[j:j+528,i:i+800]
    dy,dx = np.gradient(h,passo)
    luz = np.clip(1+.85*(dx+dy),.48,1.65)
    mata = np.clip(luz[:,:,None]*[44,111,88],0,255).astype('uint8')
    alpha = (np.clip(h/32,0,1)*239).astype('uint8')
    mapa.paste(Image.fromarray(mata).resize(mapa.size),(0,0),Image.fromarray(alpha).resize(mapa.size))
    grid = ImageDraw.Draw(mapa,'RGBA')
    for i in range(0,W*S,64*S):grid.line((i,0,i,H*S),(150,217,233,19),2)
    for j in range(0,H*S,64*S):grid.line((0,j,W*S,j),(150,217,233,19),2)
    for nivel,pts in sorted(vias,key=lambda v:v[0]):
        d.line(pts,('#425668','#6b8496','#9fb5bf','#dfebea')[nivel],(1,2,3,5)[nivel],joint='curve')

    def texto(x,y,s,tam,cor='#f6fafb',borda=0,negrito=True,anchor='mm'):
        fonte = ImageFont.truetype('DejaVuSans-Bold.ttf' if negrito else 'DejaVuSans.ttf',tam*S)
        d.text((x*S,y*S),s,cor,font=fonte,anchor=anchor,stroke_width=borda*S,stroke_fill='#102333')
    texto(542,202,'SÃO VICENTE',17,borda=2)
    texto(758,180,'SANTOS',19,borda=2)
    texto(257,481,'PRAIA GRANDE',17,borda=2)
    texto(731,407,'B A Í A   D E   S A N T O S',12,'#78baca',negrito=False)
    texto(410,565,'O C E A N O    A T L Â N T I C O',13,'#70acbe',negrito=False)
    texto(33,24,'N',13)
    d.polygon([(33*S,36*S),(24*S,60*S),(33*S,54*S),(42*S,60*S)],'#59efd1')
    texto(887,582,'2 km',12,borda=1)
    d.line([(850*S,594*S),(850*S,600*S),(925*S,600*S),(925*S,594*S)],'white',2*S)

    fundo = Image.new('RGB',(1280*S,720*S),'#0b1521')
    fundo.paste(mapa,(300*S,43*S))
    d = ImageDraw.Draw(fundo)
    menta,cinza = '#56edce','#a5bacb'
    def titulo(y,s,tam=14,cor='#f4f7fa',x=30,bold=True):
        texto(x,y,s,tam,cor,negrito=bold,anchor='lm')
    def tecla(y,k,s):
        d.rounded_rectangle((30*S,(y-13)*S,58*S,(y+13)*S),6*S,'#223649')
        texto(44,y,k,14,menta)
        titulo(y,s,15,x=71,bold=False)
    titulo(55,'M A P A   R E G I O N A L',13,menta)
    titulo(103,'Santos',36)
    titulo(141,'e São Vicente',25)
    titulo(191,'Selecione uma rua para',16,cinza,bold=False)
    titulo(215,'ir até lá.',16,cinza,bold=False)
    for y in (249,377,591):
        d.line((30*S,y*S,264*S,y*S),'#2a4052',S)
    for y,cor,nome in [(282,menta,'Você'),(317,'#ff5268','Destino'),(352,'#ffbd50','Ônibus e paradas')]:
        if y==282:
            d.polygon([(44*S,273*S),(36*S,290*S),(44*S,286*S),(52*S,290*S)],cor)
        else:
            d.ellipse((38*S,(y-6)*S,50*S,(y+6)*S),cor)
        titulo(y,nome,15,x=68,bold=False)
    tecla(470,'B','Próxima linha')
    tecla(510,'N','Inverter sentido')
    tecla(550,'V','Ir ao ponto')
    tecla(629,'M','Voltar ao jogo')
    titulo(673,'© OpenStreetMap contributors',13,cinza,bold=False)
    fundo.resize((1280,720),Image.Resampling.LANCZOS).save(DADOS/'regiao.png')

if __name__=='__main__':
    gerar()
