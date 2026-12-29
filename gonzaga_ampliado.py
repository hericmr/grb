"""Prévia combinada do Gonzaga para Blender. Não enviar este recorte ao OSM."""
from collections import Counter
import struct
from PIL import Image, ImageDraw
from gerar_osm2world import (DADOS, ESCALA_X, ESCALA_Y, ORIGEM_LON, ORIGEM_LAT,
                             coordenada, converter, perto, recorte)


def fontes():
    for _, coords, tags in recorte():
        pts = [coordenada(dict(lon=x, lat=y)) for x,y in coords]
        yield 'OSM', pts, tags
    for linha in (DADOS/'cidade.txt').read_text().splitlines():
        a = linha.split()
        if a[0]!='house':
            continue
        v = list(map(float,a[3:3+2*int(a[2])]))
        yield 'Cenario',list(zip(v[::2],v[1::2])),{'building':'yes','height':a[1]}
    with (DADOS/'edificacoes.bin').open('rb') as f:
        magic,n = struct.unpack('<4sI',f.read(8))
        assert magic==b'EDI1'
        for _ in range(n):
            i,j,h,k = struct.unpack('<hhBB',f.read(6))
            dados = f.read(4*k)
            if (abs(i*64+32-730)>432 or abs(j*64+32-3900)>432):
                continue
            pts = [(64*i+x/8,64*j+y/8) for x,y in struct.iter_unpack('<hh',dados)]
            yield 'Regional',pts,{'building':'yes','height':str(h/2)}


def combinar():
    # Máscara a 25 cm por pixel. Preservar os objetos OSM originais.
    mapa = Image.new('1',(4000,4000))
    desenhar = ImageDraw.Draw(mapa)
    contagem = Counter()
    for origem,pts,tags in fontes():
        if origem!='OSM' and not perto(*(sum(e)/len(pts) for e in zip(*pts))):
            continue
        p = [(round((x-230)*4),round((y-3400)*4)) for x,y in pts]
        x,y = map(min,zip(*p))
        u,v = map(max,zip(*p))
        if u<=x or v<=y:
            continue
        if origem!='OSM':
            mascara = Image.new('1',(u-x+1,v-y+1))
            ImageDraw.Draw(mascara).polygon([(a-x,b-y) for a,b in p],1)
            if mapa.crop((x,y,u+1,v+1)).histogram(mask=mascara)[1]:
                continue
            h=float(tags['height'])
            tags.update({'building:levels':str(max(1,round(h/3.1))),
                         'name':f'{origem} {contagem[origem]+1}'})
            if len(pts)==4 and h<=10:
                tags.update({'roof:shape':'hipped','roof:height':'2','height':str(h+2)})
        desenhar.polygon(p,1)
        contagem[origem]+=1
        yield sum(contagem.values()),[(ORIGEM_LON+x/ESCALA_X,ORIGEM_LAT-y/ESCALA_Y) for x,y in pts],tags
    print(contagem,flush=True)


if __name__=='__main__':
    converter('gonzaga-ampliado',combinar(),'.glb')
