"""Completa o cenário com Open Buildings V3 e contornos locais do OSM."""
import argparse
import gzip
import json
from pathlib import Path
import struct
import subprocess

import numpy as np
import shapely as geo
from mapa import (DADOS, MIN_X, MIN_Y, MAX_X, MAX_Y, ESCALA_X, ESCALA_Y,
                  ORIGEM_LON, ORIGEM_LAT, coordenada, altura_predio)

URL = 'https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_6_gzip_no_header/'
LIMITES = geo.box(MIN_X, MIN_Y, MAX_X, MAX_Y)


def recortar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta/'regiao.csv'
    with destino.with_suffix('.part').open('wb') as saida:
        for setor in ('94cf', '94d1'):
            arquivo = pasta/f'santos{setor}.csv.gz'
            if not arquivo.exists():
                subprocess.run(['curl','-fLsS','--retry','3',URL+setor+'_buildings.csv.gz',
                                '-o',str(arquivo)+'.part'], check=True)
                Path(str(arquivo)+'.part').replace(arquivo)
            with gzip.open(arquivo) as linhas:
                for linha in linhas:
                    lat, lon, *_ = linha.split(b',',2)
                    if -24.051 <= float(lat) <= -23.898 and -46.543 <= float(lon) <= -46.289:
                        saida.write(linha)
    destino.with_suffix('.part').replace(destino)


def obstaculos():
    # Proteger também elementos criados à mão na Ana Costa, orla e Cine Arte.
    fixos = [geo.Point(730,4131).buffer(8),geo.box(788,3999,815,4028),geo.box(734,4009,784,4079),
             geo.Point(725.55,4315.41).buffer(10),geo.Point(1021.38,4418.3).buffer(15)]
    for nome in ('cidade.txt','ruas-sv.txt'):
        for linha in (DADOS/nome).read_text().splitlines():
            tipo,h,n,*resto = linha.split()
            pts = np.array(resto[:2*int(n)],float).reshape(-1,2)
            if tipo == 'house':
                fixos.append(geo.Polygon(pts).buffer(.25,quad_segs=2))
            elif tipo in ('road','cycle'):
                fixos.append(geo.LineString(pts).buffer(float(h)/2+.65,quad_segs=3))
    for nome,k,r in [('canais.txt',2,4.4),('passeios.txt',0,1.2)]:
        for linha in (DADOS/nome).read_text().splitlines():
            pts = np.array(linha.split()[k:k+4],float).reshape(2,2)
            fixos.append(geo.LineString(pts).buffer(r,quad_segs=3))
    # As mesmas malhas já recortadas usadas pelo renderizador.
    blocos = [np.array(fixos)]
    for nome,formato in [('terreno.bin','<hhII'),('grama.bin','<hhI')]:
        with (DADOS/nome).open('rb') as f:
            assert f.read(4) in (b'OSM1',b'GRA1')
            while cab := f.read(struct.calcsize(formato)):
                i,j,*cor,n = struct.unpack(formato,cab)
                dados = f.read(n*12)
                if cor and cor[0] in (0xcdbda7,0xabaea6):  # solo e porto
                    continue
                pts = np.frombuffer(dados,'<u2').reshape(-1,3,2)/128+[i*256,j*256]
                blocos.append(geo.polygons(pts))
    return geo.STRtree(np.concatenate(blocos))


def candidatos(arquivo):
    with gzip.open(DADOS/'osm/camadas.json.gz') as f:
        for obj in json.load(f)['elements']:
            tags = obj.get('tags',{})
            pts = obj.get('geometry',[])
            if tags.get('building','no') not in ('no','roof','construction') and len(pts)>=4 and pts[0]==pts[-1]:
                yield 2., geo.Polygon([coordenada(p) for p in pts]), altura_predio(tags)
    geometrias, notas = [], []
    for linha in arquivo.read_text().splitlines():
        _,_,area,nota,wkt = linha.split(',',4)
        if float(nota)>=.72 and 23<=float(area)<=6500:
            notas.append(float(nota))
            geometrias.append(wkt.split('"')[1])
    poligonos = geo.from_wkt(geometrias)
    locais = geo.transform(poligonos,lambda xy: (xy-[ORIGEM_LON,ORIGEM_LAT])*[ESCALA_X,-ESCALA_Y])
    for nota,pol in zip(notas,locais):
        yield nota,pol,0


def gerar(arquivo):
    indice = obstaculos()
    volumes, atributos = [], []
    for nota,pol,h in candidatos(arquivo):
        if not pol.is_valid or not LIMITES.contains(pol) or not 20<=pol.area<=6500:
            continue
        # Os telhados são desenhados como polígonos convexos. Limitar a
        # diferença de área para não fechar pátios e passagens grandes.
        casco = pol.convex_hull
        if casco.area > pol.area*1.16:
            continue
        p = casco.simplify(.35).buffer(-.45 if not h else -.08,join_style='mitre')
        p = geo.set_precision(p,.125).convex_hull
        if p.area<18 or p.minimum_clearance<.3 or len(p.exterior.coords)>13:
            continue
        x,y,X,Y = p.bounds
        if max(X-x,Y-y)>105 or p.area/p.length<.95:
            continue
        volumes.append(p)
        atributos.append((nota,h))
    if not volumes:
        raise ValueError('Recorte vazio')
    volumes = np.array(volumes)
    livres = np.ones(len(volumes),bool)
    livres[indice.query(volumes,predicate='intersects')[0]] = False
    vizinhos = geo.STRtree(volumes)
    saida = bytearray()
    total = osm = oeste = 0
    for i in sorted(np.flatnonzero(livres),key=lambda i:-atributos[i][0]):
        if not livres[i]:
            continue
        p = volumes[i]
        livres[vizinhos.query(p,predicate='intersects')] = False
        _,h = atributos[i]
        x,y = p.centroid.coords[0]
        oeste += int(x<0)
        if h:
            osm += 1
        else:
            # Altura cenográfica estável. Não há andares medidos na fonte.
            sorteio = (round(x*8)*31+round(y*8)*17)%100
            if p.area<140:
                h = 3.5 if sorteio<72 else 6.5
            elif p.area<500:
                h = 4 if sorteio<25 else 7 if sorteio<85 else 10
            else:
                h = 9 if sorteio<70 or p.area>1400 else 15
        pts = np.round(geo.get_coordinates(p)[:-1]*8).astype(int)
        a,b = int(x//64),int(y//64)
        saida.extend(struct.pack('<hhBB',a,b,round(h*2),len(pts)))
        saida.extend((pts-[a*512,b*512]).astype('<i2').tobytes())
        total += 1
    print(len(volumes),'candidatos,',total,'adicionados,',osm,'OSM,',total-osm,'Google,',oeste,'a oeste de X=0')
    (DADOS/'edificacoes.bin').write_bytes(struct.pack('<4sI',b'EDI1',total)+saida)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache',type=Path,help='diretório para os CSVs temporários')
    parser.add_argument('--baixar',action='store_true',help='baixar setores ausentes e extrair a região')
    args = parser.parse_args()
    if args.baixar:
        recortar(args.cache)
    gerar(args.cache/'regiao.csv')
