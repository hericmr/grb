"""Extrai coberturas e vãos do GLB sem alterar as plantas do Santos3D."""
import json
import math
import struct
import xml.etree.ElementTree as ET
from collections import Counter
from gerar_osm2world import PASTA, DADOS, ESCALA_X, ESCALA_Y, ORIGEM_LAT, coordenada
from gonzaga_ampliado import fontes


def modelos():
    raiz = ET.parse(PASTA/'gonzaga-ampliado.osm')
    nos = {p.get('id'):coordenada(dict(lon=float(p.get('lon')), lat=float(p.get('lat'))))
           for p in raiz.findall('node')}
    plantas = {'w'+p.get('id'):[nos[n.get('ref')] for n in p.findall('nd')[:-1]]
               for p in raiz.findall('way')}
    x0,y0 = [(min(v)+max(v))/2 for v in zip(*nos.values())]
    metro = math.pi*6378137/180
    sx = ESCALA_X/(metro*math.cos(math.radians(ORIGEM_LAT-y0/ESCALA_Y)))
    sy = ESCALA_Y/metro
    with (PASTA/'gonzaga-ampliado.glb').open('rb') as f:
        magic,versao,total,n,tipo = struct.unpack('<4sIIII',f.read(20))
        assert magic==b'glTF' and versao==2
        d=json.loads(f.read(n))
        inicio=f.tell()+8
        for node in d['nodes'][1:]:
            if 'children' not in node:
                continue
            partes={}
            for j in node['children']:
                mesh=d['meshes'][d['nodes'][j]['mesh']]
                for p in mesh['primitives']:
                    mat=d['materials'][p['material']]['name']
                    if mat not in ('GLASS','RoofingTiles010'):
                        continue
                    a=d['accessors'][p['attributes']['POSITION']]
                    buf=d['bufferViews'][a['bufferView']]
                    assert 'indices' not in p and a['componentType']==5126 and p['mode']==4
                    f.seek(inicio+buf['byteOffset']+a.get('byteOffset',0))
                    partes[mat]=[(x0+x*sx,y0+y*sy,z) for x,z,y in
                                 struct.iter_unpack('<fff',f.read(12*a['count']))]
            yield node['name'],plantas[node['extras']['osmId']],partes


def chave(pts):
    return tuple(sorted((round(x*1000),round(y*1000)) for x,y in pts))


def janela(vs,pts):
    # O vidro fica recuado no GLB. Projetar os extremos na parede correspondente.
    a,b=vs[0][:2],max((p[:2] for p in vs),key=lambda p:math.dist(vs[0][:2],p))
    baixo,alto=min(p[2] for p in vs),max(p[2] for p in vs)
    for i,(x,y) in enumerate(pts):
        dx,dy=pts[i-1][0]-x,pts[i-1][1]-y
        l=math.hypot(dx,dy)
        if l<.1:
            continue
        dx,dy=dx/l,dy/l
        if max(abs((u-x)*dy-(v-y)*dx) for u,v in (a,b))>.18:
            continue
        r,s=sorted((u-x)*dx+(v-y)*dy for u,v in (a,b))
        if .02<r<s<l-.02 and s-r>.2:
            return i,round(r*100),round(s*100),round(baixo*100),round(alto*100)


def gerar():
    bases={chave(p):(p,float(t['height'])) for origem,p,t in fontes()
           if origem!='OSM' and 150<p[0][0]<1300 and 3300<p[0][1]<4500}
    resumo=Counter()
    registros=[]
    usados=set()
    for nome,pol,partes in modelos():
        k=chave(pol)
        if k not in bases or k in usados:
            resumo['sem correspondência']+=1
            continue
        pts,h=bases[k]
        teto=partes['RoofingTiles010']
        vidro=partes.get('GLASS',[])
        if abs(min(v[2] for v in teto)-h)>.03 or not vidro:
            resumo['altura diferente ou sem janelas']+=1
            continue
        # Exigir que todos os cantos da cobertura coincidam com as paredes.
        if any(min(math.dist((x,y,h),v) for v in teto)>.03 for x,y in pts):
            resumo['cobertura desalinhada']+=1
            continue
        janelas=[janela(vidro[i:i+6],pts) for i in range(0,len(vidro),6)]
        if None in janelas:
            resumo['vãos incompatíveis']+=1
            continue
        if any(z>h+.02 or z<0 for x,y,z in vidro):
            resumo['fora do muro']+=1
            continue
        usados.add(k)
        resumo[nome.split()[1] if nome.startswith(('Building Regional ','Building Cenario ')) else 'OSM']+=1
        resumo['janelas']+=len(janelas)
        resumo['triângulos']+=len(teto)//3
        rec=bytearray(struct.pack('<4H',len(pts),round(h*100),len(janelas),len(teto)))
        for p in pts:
            rec.extend(struct.pack('<ii',*(round(c*1000) for c in p)))
        for j in janelas:
            rec.extend(struct.pack('<5H',*j))
        for x,y,z in teto:
            rec.extend(struct.pack('<3f',x,y,z))
        registros.append(rec)
    print(resumo,len(registros))
    assert len(registros)>500
    (DADOS/'gonzaga.bin').write_bytes(struct.pack('<4sI',b'GON1',len(registros))+b''.join(registros))


if __name__=='__main__':
    gerar()
