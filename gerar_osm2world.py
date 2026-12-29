"""Recorte OSM do Gonzaga e coberturas para os volumes do cenário."""
import gzip
import json
import subprocess
import xml.etree.ElementTree as ET
from mapa import DADOS, ORIGEM_LAT, ORIGEM_LON, ESCALA_X, ESCALA_Y, coordenada

RAIZ = DADOS.parent
PASTA = RAIZ / 'referencias/osm2world'
PASTA.mkdir(parents=True, exist_ok=True)


def perto(x, y):
    return abs(x-730) < 400 and abs(y-3900) < 400


def recorte():
    with gzip.open(DADOS/'osm/camadas.json.gz') as f:
        for e in json.load(f)['elements']:
            pts = e.get('geometry', [])
            tags = e.get('tags', {})
            if (tags.get('building', 'no') != 'no' and len(pts)>=4
                    and pts[0]==pts[-1] and perto(*coordenada(pts[0]))):
                yield e['id'], [(p['lon'],p['lat']) for p in pts[:-1]], tags


def casas():
    for i, linha in enumerate((DADOS/'cidade.txt').read_text().splitlines(),1):
        a = linha.split()
        if a[0]!='house' or a[2]!='4' or a[-1]!='-' or float(a[1])>10:
            continue
        pts = list(zip(map(float,a[3:11:2]),map(float,a[4:11:2])))
        if all(perto(*p) for p in pts):
            yield i, pts, float(a[1])


def converter(nome, objetos, ext):
    raiz = ET.Element('osm',version='0.6',generator='Santos3D')
    nodes = {}
    ways = []
    for i, pts, tags in objetos:
        way = ET.Element('way',id=str(i),version='1')
        for lon,lat in pts+[pts[0]]:
            ident = nodes.setdefault((lon,lat),str(len(nodes)+1))
            ET.SubElement(way,'nd',ref=ident)
        for k,v in tags.items():
            ET.SubElement(way,'tag',k=k,v=v)
        ways.append(way)
    for (lon,lat),ident in nodes.items():
        ET.SubElement(raiz,'node',id=ident,version='1',lon=str(lon),lat=str(lat))
    raiz.extend(ways)
    entrada = PASTA/(nome+'.osm')
    ET.ElementTree(raiz).write(entrada,encoding='utf-8',xml_declaration=True)
    print(nome,len(ways),flush=True)
    subprocess.run(['java','-Xmx2G','-jar','OSM2World.jar','-i',entrada,'-o',
                    PASTA/(nome+ext)],cwd=RAIZ/'deps/osm2world',check=True)


def volumes():
    for i, pts, h in casas():
        coords = [(ORIGEM_LON+x/ESCALA_X,ORIGEM_LAT-y/ESCALA_Y) for x,y in pts]
        yield i, coords, {'building':'yes','height':str(h+2),'roof:shape':'hipped',
                          'roof:height':'2','roof:material':'roof_tiles'}


if __name__ == '__main__':
    converter('gonzaga',recorte(),'.glb')
    converter('casas',volumes(),'.obj')
