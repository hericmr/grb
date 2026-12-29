"""Converte os telhados OBJ do OSM2World para triângulos do Santos3D."""
import math
import re
from gerar_osm2world import PASTA, RAIZ, casas, coordenada, ESCALA_X, ESCALA_Y


def ler_obj():
    vertices = [None]
    grupos = {}
    teto = False
    for linha in (PASTA/'casas.obj').read_text().splitlines():
        if linha.startswith('# Coordinate origin'):
            lat,lon = map(float,re.search(r'lat ([-.0-9]+), lon ([-.0-9]+)',linha).groups())
            x0,y0 = coordenada(dict(lat=lat,lon=lon))
            metro = math.pi*6378137/180
        if linha.startswith('o '):
            grupo = grupos.setdefault(linha,[])
            teto = False
        if linha.startswith('usemtl '):
            teto = linha.startswith('usemtl ROOF')
        if linha.startswith('v '):
            x,z,y = map(float,linha.split()[1:])
            vertices.append((x0+x*ESCALA_X/(metro*math.cos(math.radians(lat))),y0+y*ESCALA_Y/metro,z))
        if teto and linha.startswith('f '):
            tri = [vertices[int(v.split('/')[0])] for v in linha.split()[1:]]
            assert len(tri)==3
            grupo.append(tri)
    return grupos.values()


def gerar():
    candidatos = list(casas())
    saida = []
    indices = {}
    for faces in ler_obj():
        if not faces:
            continue
        pontos = [p for f in faces for p in f]
        # Associar pelo contorno, pois o OBJ não conserva a ordem das vias.
        # Comparar os quatro cantos com a borda do telhado.
        borda = [p for p in pontos if p[2]==min(q[2] for q in pontos)]
        def distancia(casa):
            _, pts, h = casa
            return max(min(math.dist((x,y,h),p) for p in borda) for x,y in pts)
        casa = min(candidatos,key=distancia)
        if distancia(casa)>.06:
            continue
        candidatos.remove(casa)
        i,pts,h = casa
        if abs(max(p[2] for p in pontos)-h-2)>.01:
            continue
        chave = tuple(round(c*100) for p in pts for c in p)+(round(h*100),)
        inicio = len(saida)
        for tri in faces:
            a,b,c = tri
            u,v = [[s-t for s,t in zip(p,a)] for p in (b,c)]
            nx,ny,nz = (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
            if abs(nz)<1e-9:
                continue
            luz = .87-.24*math.copysign(1,nz)*(nx+ny)/math.hypot(nx,ny,nz)
            cor = (0xb76b50,0xa55840,0x956253)[i%3]
            coords = ','.join(f'{n:.4f}' for x,y,z in tri for n in (x,y,z))
            saida.append(f'{{0x{cor:x},{luz:.3f},{{{coords}}}}},')
        indices[chave] = inicio,len(saida)
    assert indices
    with (RAIZ/'coberturas_geradas.h').open('w') as f:
        print('// Gerado por coberturas.py com OSM2World 0.4.0',file=f)
        print('namespace coberturas {\nstruct Face { int cor; double luz, xyz[9]; };\nconstexpr Face faces[]={',file=f)
        print(*saida,sep='\n',file=f)
        print('};\nconst map<array<int,9>,pair<int,int>> faixas={',file=f)
        for k,(a,b) in sorted(indices.items()):
            print('{{'+','.join(map(str,k))+'},{'+str(a)+','+str(b)+'}},',file=f)
        print('};\n}',file=f)
    print(len(indices),'coberturas,',len(saida),'triângulos')


if __name__=='__main__':
    gerar()
