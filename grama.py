"""Recorta o gramado da orla nas camadas vetoriais do terreno."""
import struct
from collections import defaultdict
import numpy as np
import shapely as geo
from PIL import Image
from mapa import DADOS


def textura():
    # Ruído periódico para variar o tom da grama sem emendas entre repetições.
    rng = np.random.default_rng(138)
    n = 512
    def campo(m):
        a = rng.standard_normal((m,m))
        u = np.arange(n)*m/n
        i = u.astype(int)
        t = (u-i)**2*(3-2*(u-i))
        r = a[:,i]*(1-t)+a[:,(i+1)%m]*t
        return r[i]*(1-t[:,None])+r[(i+1)%m]*t[:,None]
    tom = campo(4)*7+campo(11)*6+campo(29)*7+campo(110)*9+campo(512)*11
    seco = campo(6)*9+campo(55)*5
    rgb = np.stack((100+tom+seco,148+tom,65+tom*.65-seco*.3),axis=-1)
    # Folhas claras, sombras e pequenas áreas de palha.
    for _ in range(3):
        x,y = rng.integers(n,size=(2,19000))
        a = rng.random(len(x))*6.283
        l = rng.uniform(1,5,len(x))
        luz = rng.uniform(-36,37,len(x))[:,None]
        for t in (0,.33,.66,1):
            rgb[(y+np.rint(l*t*np.sin(a)).astype(int))%n,(x+np.rint(l*t*np.cos(a)).astype(int))%n] += luz+t*16
    Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save(DADOS/'grama.png')


def gramado():
    # A faixa do lado do mar complementa os polígonos ausentes no Gonzaga.
    recorte = geo.box(-1050,4050,3300,6260)
    rota,excluir = [],[]
    for nome in ('cidade.txt','ruas-sv.txt'):
        for linha in (DADOS/nome).read_text().splitlines():
            tipo,h,n,*campos = linha.split()
            if tipo not in ('route','house','cycle'):continue
            pts = np.array(campos[:int(n)*2],float).reshape(-1,2)
            if tipo=='route':
                rota.extend((x,y) for x,y in pts if y<5980)
            elif recorte.intersects(geo.Point(pts[0])):
                excluir.append(geo.Polygon(pts).buffer(.35) if tipo=='house' else
                               geo.LineString(pts).buffer(max(1.2,float(h)*.62)+.1))
    faixa = geo.LineString(sorted(set(rota))).buffer(54,single_sided=True)
    for nome,k,r in [('canais.txt',2,3.9),('passeios.txt',0,1.15)]:
        for linha in (DADOS/nome).read_text().splitlines():
            a,b,c,d = map(float,linha.split()[k:k+4])
            if max(b,d)>4000:excluir.append(geo.LineString([(a,b),(c,d)]).buffer(r,quad_segs=3))
    excluir.append(geo.Point(725.55,4315.41).buffer(9))
    indice = geo.STRtree(excluir)
    setores = defaultdict(dict)
    with (DADOS/'terreno.bin').open('rb') as f:
        if f.read(4)!=b'OSM1':raise ValueError('Terreno inválido')
        while cab := f.read(12):
            i,j,cor,n = struct.unpack('<hhII',cab)
            dados = f.read(n*12)
            if cor==0xcdbda7 or not (-5<=i<=12 and 15<=j<=24):continue
            pontos = np.frombuffer(dados,'<u2').reshape(-1,3,2)/128+[i*256,j*256]
            setores[i,j][cor] = geo.union_all(geo.polygons(pontos),grid_size=1/128)
    total = area = 0
    with (DADOS/'grama.bin').open('wb') as f:
        f.write(b'GRA1')
        for (i,j),camadas in sorted(setores.items()):
            caixa = geo.box(i*256,j*256,i*256+256,j*256+256)
            verde = camadas.pop(0x85984e,geo.Polygon())
            jardim = verde.union(faixa.intersection(caixa)).intersection(recorte)
            if jardim.is_empty:continue
            obstaculos = list(camadas.values())+list(indice.geometries[indice.query(jardim)])
            jardim = jardim.difference(geo.union_all(obstaculos,grid_size=.01).buffer(.045,quad_segs=2)).simplify(.065)
            if jardim.is_empty:continue
            area+=jardim.area
            malha = geo.constrained_delaunay_triangles(jardim)
            pts = geo.get_coordinates(malha).reshape(-1,4,2)[:,:3]
            total+=len(pts)
            f.write(struct.pack('<hhI',i,j,len(pts)))
            f.write(np.round((pts-[i*256,j*256])*128).astype('<u2').tobytes())
    print(round(area),'m² de gramado,',total,'triângulos')


if __name__=='__main__':
    gramado()
    textura()
