"""Reamostra os blocos Terrarium no sistema métrico do jogo."""
import argparse
import gzip
import json
import math
import subprocess
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mapa import DADOS, ORIGEM_LAT, ORIGEM_LON, ESCALA_X, ESCALA_Y, MIN_X, MIN_Y, coordenada

PASTA = DADOS / 'altitude'
PASSO = 32
X0, Y0 = -32768, -10240


def bloco(x, y, baixar):
    arquivo = PASTA / f'{x}-{y}.png'
    if baixar:
        url = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{x}/{y}.png'
        subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(arquivo)], check=True)
    with Image.open(arquivo) as im:
        if im.size != (256,256):
            raise ValueError(arquivo)
        r,g,b = np.asarray(im.convert('RGB'),dtype=np.float32).transpose(2,0,1)
        return r*256+g+b/256-32768


def corrigir_ilhas(h, x, y):
    arquivo = DADOS / 'relevo-correcoes.json'
    if not arquivo.exists():
        return h

    correcoes = json.loads(arquivo.read_text(encoding='utf-8'))
    try:
        elementos = json.loads(gzip.decompress(
            (DADOS / 'osm' / 'camadas.json.gz').read_bytes()
        ))['elements']
    except FileNotFoundError:
        print('Correcao de relevo ignorada: cache OSM ausente')
        return h

    for item in correcoes.get('ilhas', []):
        if not item.get('ativa', False):
            continue
        elemento = next((
            o for o in elementos
            if o.get('tags', {}).get('name') == item['nome_osm']
            and o.get('geometry')
        ), None)
        if elemento is None:
            print('Ilha nao encontrada no cache OSM:', item['nome_osm'])
            continue

        poligono = [
            ((p['lon'] + 46.340332) * ESCALA_X,
             (ORIGEM_LAT - p['lat']) * ESCALA_Y)
            for p in elemento['geometry']
        ]
        if poligono[0] != poligono[-1]:
            poligono.append(poligono[0])

        xs = [p[0] for p in poligono]
        ys = [p[1] for p in poligono]
        margem = item.get('transicao_m', 48)
        xmin, ymin, xmax, ymax = min(xs) - margem, min(ys) - margem, max(xs) + margem, max(ys) + margem
        ii = np.where((x >= xmin) & (x <= xmax))[0]
        jj = np.where((y >= ymin) & (y <= ymax))[0]
        if len(ii) == 0 or len(jj) == 0:
            continue

        costa = item.get('cota_costa_m', 2.0)
        pico = item.get('cota_maxima_m', 12.0)

        def dentro(px, py):
            dentro = False
            for (ax, ay), (bx, by) in zip(poligono[:-1], poligono[1:]):
                if (ay > py) != (by > py):
                    cruzamento = ax + (py - ay) * (bx - ax) / (by - ay)
                    if px < cruzamento:
                        dentro = not dentro
            return dentro

        def distancia_segmento(px, py, ax, ay, bx, by):
            dx, dy = bx - ax, by - ay
            if dx == 0 and dy == 0:
                return math.hypot(px - ax, py - ay)
            t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
            t = max(0.0, min(1.0, t))
            return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

        def distancia_limite(px, py):
            return min(
                distancia_segmento(px, py, ax, ay, bx, by)
                for (ax, ay), (bx, by) in zip(poligono[:-1], poligono[1:])
            )

        internos = [
            (float(x[i]), float(y[j]))
            for j in jj
            for i in ii
            if dentro(float(x[i]), float(y[j]))
        ]
        if not internos:
            continue
        distancia_max = max(distancia_limite(px, py) for px, py in internos)
        if distancia_max <= 0:
            distancia_max = 1

        for j in jj:
            for i in ii:
                px, py = float(x[i]), float(y[j])
                if dentro(px, py):
                    distancia = distancia_limite(px, py)
                    fator = min(1.0, distancia / distancia_max)
                    cota = costa + (pico - costa) * fator ** item.get('expoente', 0.55)
                else:
                    continue
                h[j, i] = max(h[j, i], cota)

        print(
            'Correcao provisoria aplicada:',
            item['nome_osm'],
            'pico',
            f'{pico:.1f} m',
            'fonte',
            item.get('fonte', 'nao informada'),
        )
    return h


# Torres da Ponte Pênsil. A rua sobe até a pista, a 3,30 m do nível das ruas.
CABECEIRAS = [(-4935.9, 5032.5), (-4917.7, 4846.8)]
PATAMAR, RAIO_PATAMAR, RAIO_RAMPA = 3.4, 45, 165
FOLGA_LAGO = .35  # Igual a terreno::folgaLago, em terreno.h.


def vizinhos(m, n=1):
    for _ in range(n):
        m = np.asarray(Image.fromarray(m.astype('uint8')*255).filter(ImageFilter.MaxFilter(3))) > 0
    return m


def solo_exposto(z):
    """Separa os morros dos prédios da planície e desconta a copa e os telhados no sopé.

    O radar mede o topo de prédios e árvores: a planície de Santos, que fica abaixo
    de 3 m, aparece com 7 a 22 m. Nos morros a leitura bate com as altitudes reais.
    """
    alto = z > 24
    morro = z > 50
    while True:
        novo = vizinhos(morro) & alto
        if (novo == morro).all():
            break
        morro = novo
    peso = np.zeros(z.shape)
    for k in range(4):
        peso = np.where((peso == 0) & morro, 1-k/4, peso)
        morro = vizinhos(morro)
    desconto = 14*np.clip(1-(z-24)/60, 0, 1)
    return np.maximum(0, z-desconto)*peso


def suavizar_ruas(h, limite=.18, corte=12):
    """Corta o relevo sob as ruas para nenhuma ladeira passar muito de 18%.

    Os túneis ficam fora, senão o morro abriria um cânion. O corte tem até 12 m.
    """
    ignorar = {'corridor','construction','proposed','footway','steps','path','pedestrian','cycleway','track'}
    mapa = Image.new('1',(h.shape[1],h.shape[0]))
    d = ImageDraw.Draw(mapa)
    for obj in json.loads(gzip.decompress((DADOS/'osm'/'camadas.json.gz').read_bytes()))['elements']:
        t = obj['tags']
        if t.get('highway') and t['highway'] not in ignorar and t.get('tunnel') in (None,'no') and t.get('indoor') != 'yes':
            d.line([((q[0]-X0)/PASSO,(q[1]-Y0)/PASSO) for q in map(coordenada,obj['geometry'])],1,width=1)
    rua = vizinhos(np.asarray(mapa))
    z = np.where(rua,h,np.inf)
    for _ in range(300):
        p = np.pad(z,1,constant_values=np.inf)
        novo = z
        for a in (-1,0,1):
            for b in (-1,0,1):
                if a or b:
                    novo = np.minimum(novo,p[1+a:p.shape[0]-1+a,1+b:p.shape[1]-1+b]+limite*PASSO*math.hypot(a,b))
        novo = np.where(rua,novo,np.inf)
        if np.array_equal(novo,z):
            break
        z = novo
    return np.where(rua,np.maximum(z,h-corte),h)


def lagos_internos(agua):
    """Águas sem ligação com o mar, em caixas de coordenadas do jogo (1 pixel = 4 m)."""
    livre = agua.copy()
    caixas = []
    linhas, colunas = np.nonzero(livre)
    for j, i in zip(linhas.tolist(), colunas.tolist()):
        if not livre[j, i]:
            continue
        pilha, pontos = [(j, i)], []
        livre[j, i] = False
        while pilha:
            a, b = pilha.pop()
            pontos.append((a, b))
            for c in range(max(0, a-1), min(livre.shape[0], a+2)):
                for e in range(max(0, b-1), min(livre.shape[1], b+2)):
                    if livre[c, e]:
                        livre[c, e] = False
                        pilha.append((c, e))
        # Os trechos grandes são rios e braços de mar que as pontes separam no mapa.
        if len(pontos) > 5600:
            continue
        a = np.array(pontos)
        caixas.append((a[:, 1].min(), a[:, 0].min(), a[:, 1].max()+1, a[:, 0].max()+1))
    return caixas


def gerar(baixar=False):
    PASTA.mkdir(exist_ok=True)
    dem = np.block([[bloco(i,j,baixar) for i in range(1517,1523)] for j in range(2327,2331)])
    x = np.arange(X0, 16384+1, PASSO)
    y = np.arange(Y0, 20480+1, PASSO)
    lon = ORIGEM_LON+x/ESCALA_X
    lat = np.radians(ORIGEM_LAT-y/ESCALA_Y)
    u = ((lon+180)/360*4096-1517)*256-.5
    v = ((1-np.arcsinh(np.tan(lat))/np.pi)*2048-2327)*256-.5
    assert 0 <= u.min() and u.max() < dem.shape[1]-1
    assert 0 <= v.min() and v.max() < dem.shape[0]-1
    # Mediana e transição suave para manter a planície urbana nivelada.
    dem = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(dem,1,'edge'),(3,3)),axis=(-2,-1))
    i,j = u.astype(int),v.astype(int)
    linhas = dem[:,i]*(1-(u-i))+dem[:,i+1]*(u-i)
    h = linhas[j]+(linhas[j+1]-linhas[j])*(v-j)[:,None]
    h = solo_exposto(h)
    for _ in range(2):
        h = np.lib.stride_tricks.sliding_window_view(np.pad(h,1,'edge'),(3,3)).mean(axis=(-2,-1))

    # As margens e os canais 3D precisam permanecer na cota zero.
    with Image.open(DADOS/'mapa.png') as mapa:
        agua = np.all(np.asarray(mapa.convert('RGB')) == [65,140,147],axis=2)
    mar = agua.copy()
    lagos = []
    for i0,j0,i1,j1 in lagos_internos(agua):
        caixa = (MIN_X+i0*4,MIN_Y+j0*4,MIN_X+i1*4,MIN_Y+j1*4)
        # Um lago a até 60 m do mar ou de um rio acompanha a maré.
        if mar[max(0,j0-15):j1+15,max(0,i0-15):i1+15].sum() > agua[j0:j1,i0:i1].sum():
            continue
        lagos.append(caixa)
        mar[j0:j1,i0:i1] = False
        # O terreno em volta do lago fica plano, na altura da margem mais baixa.
        ii = slice((caixa[0]-X0)//PASSO-1,(caixa[2]-X0)//PASSO+3)
        jj = slice((caixa[1]-Y0)//PASSO-1,(caixa[3]-Y0)//PASSO+3)
        h[jj,ii] = np.percentile(h[jj,ii],20)
    mascara = Image.new('L',(len(x),len(y)))
    mascara.paste(Image.fromarray(mar.astype('uint8')*255).resize((800,528),Image.Resampling.BOX),((MIN_X-X0)//PASSO,(MIN_Y-Y0)//PASSO))
    d = ImageDraw.Draw(mascara)
    for linha in (DADOS/'canais.txt').read_text().splitlines():
        a,b,c,e = map(float,linha.split()[2:6])
        d.line(((a-X0)/PASSO,(b-Y0)/PASSO,(c-X0)/PASSO,(e-Y0)/PASSO),255,width=3)
    h[np.asarray(mascara.filter(ImageFilter.MaxFilter(3)))>0] = 0
    h = suavizar_ruas(h)
    h = corrigir_ilhas(h, x, y)
    h[h<2] = 0
    # A rampa das cabeceiras vem depois do corte, para começar rente à rua.
    for px,py in CABECEIRAS:
        t = np.clip((np.hypot(x-px,y[:,None]-py)-RAIO_PATAMAR)/(RAIO_RAMPA-RAIO_PATAMAR),0,1)
        s = 1-t*t*(3-2*t)
        h = np.where(s>0,np.maximum(h*(1-s)+PATAMAR*s,np.where(t<=0,PATAMAR,0)),h)
    with (DADOS.parent/'lagos.h').open('w',encoding='utf-8') as f:
        f.write('// Gerado por relevo.py. Lagos fora do alcance da maré: x e y mínimos, x e y máximos.\n')
        f.write('namespace terreno {\nconstexpr double lagos[][4]={\n')
        f.write(''.join(' {%d,%d,%d,%d},\n' % c for c in lagos))
        f.write('};\n}\n')
        # O mar visto de longe: faixas de 64 m por linha, em unidades de 64 m.
        lin,col = np.nonzero(np.asarray(Image.fromarray(mar.astype('uint8')*255).resize((mar.shape[1]//16,mar.shape[0]//16),Image.Resampling.BOX))>127)
        faixas = []
        for j,i in zip(lin.tolist(),col.tolist()):
            if faixas and faixas[-1][0]==j and faixas[-1][2]==i:
                faixas[-1][2] = i+1
            else:
                faixas.append([j,i,i+1])
        f.write('// Mar do segundo plano: linha, início e fim, em blocos de 64 m a partir do canto do mapa.\n')
        f.write('namespace relevo {\nconst short marLonge[][3]={')
        f.write(''.join(('\n ' if n%12==0 else '')+'{%d,%d,%d},' % tuple(q) for n,q in enumerate(faixas)))
        f.write('\n};\n}\n')
    print(len(lagos),'lagos internos e',len(faixas),'faixas de mar')
    with (DADOS/'relevo.bin').open('wb') as f:
        f.write(struct.pack('<4siiIII',b'DEM1',X0,Y0,PASSO,len(x),len(y)))
        f.write(np.round(h*10).astype('<u2').tobytes())
    # Ruído periódico em várias escalas para as copas vistas de longe.
    rng = np.random.default_rng(545)
    ruido = np.zeros((512,512))
    for n,peso in [(4,10),(13,13),(35,19),(76,17),(155,14),(380,13)]:
        grade = rng.standard_normal((n,n))
        uv = np.arange(512)*n/512
        a = uv.astype(int)
        b = (a+1)%n
        t = uv-a
        r = grade[:,a]*(1-t)+grade[:,b]*t
        ruido += peso*(r[a]*(1-t[:,None])+r[b]*t[:,None])
    Image.fromarray(np.clip(203+ruido,50,255).astype('uint8')).convert('RGB').save(DADOS/'mata.png')
    print('Grade',h.shape,'máxima regional',h.max())
    for a,b,c,e in [(-3000,-500,0,4200),(-6000,3000,-3000,6000),(0,2800,4500,5800)]:
        z = np.where((x>=a)&(x<=c)&(y[:,None]>=b)&(y[:,None]<=e),h,0)
        j,i = np.unravel_index(z.argmax(),z.shape)
        print(x[i],y[j],z[j,i])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--baixar', action='store_true')
    gerar(parser.parse_args().baixar)
