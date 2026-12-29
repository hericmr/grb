"""Gera dados do GRB sem embutir fotos. Requer OpenCV e NumPy."""
import argparse, json, math, re
from pathlib import Path
import cv2 as cv
import numpy as np

def fachada(im):
    # Descartar barras laterais uniformes, céu, árvores, rua e cores saturadas.
    if im is None: raise ValueError('Foto inválida')
    col=np.flatnonzero(im.std(axis=0).mean(axis=1)>8)
    if not col.size:
        if im.std(axis=(0,1)).mean()<8: raise ValueError('Imagem sem contraste')
        col=[0,im.shape[1]-1]
    im=im[:,col[0]:col[-1]+1]
    h,w=im.shape[:2]
    amostra=im[int(.19*h):int(.64*h),int(.18*w):int(.82*w)]
    r,g,b=amostra[:,:,::-1].astype(float).transpose(2,0,1)
    mask=(r>b+5)&(r<b+75)&(g>=b-4)&(r>=g)&(r<247)&(b>50)
    if mask.mean()<.08:raise ValueError('Pouca superfície de alvenaria em tom quente')
    pixels=amostra[:,:,::-1][mask]
    cores=np.percentile(pixels,[78,18],axis=0).round().astype(int)
    # Intervalo horizontal em pixels. Exigir repetição em três faixas independentes.
    periodos=[]
    for faixa in np.array_split(cv.cvtColor(amostra,cv.COLOR_BGR2GRAY),3):
        v=np.abs(cv.Sobel(faixa,cv.CV_32F,1,0)).mean(axis=0)
        v-=v.mean()
        c=np.correlate(v,v,'full')[len(v)-1:]
        c/=max(c[0],1e-6)
        p=[i for i in range(max(8,len(v)//10),len(v)//2) if c[i]>.32 and c[i-1]<c[i]>=c[i+1]]
        if p:periodos.append(max(p,key=lambda i:c[i]))
    passo=None
    if len(periodos)==3 and max(periodos)<min(periodos)*1.15:passo=int(np.median(periodos))
    return dict(parede='%02x%02x%02x'%tuple(cores[0]),friso='%02x%02x%02x'%tuple(cores[1]),
                amostras=len(pixels),periodo_janelas_px=passo)

def gerar(arquivo,cores):
    s=arquivo.read_text()
    dados=s.split('const OSM_DATA =')[1].split('function getProjectedWays')[0]
    nos={k:((float(x)+46.340332)*8960*.545/.048065,(-23.931034-float(y))*11520*.545/.056473)
         for k,y,x in re.findall(r'"(\d+)":\s*\{lat: (-[.\d]+),\s*lon: (-[.\d]+)',dados)}
    # Ajustar à mesma origem da quadra na camada cidade.txt.
    dx,dy=np.array([3318.06,6315.24])-nos['2428764503']
    def ponto(x,y):return '{%.3f,%.3f}'%(x+dx,y+dy)
    txt='// Gerado por gerar_estuario.py. Contornos © colaboradores do OpenStreetMap.\nnamespace estuario {\n'
    for i,(n,h,refs) in enumerate(re.findall(r'levels: (\d+), height: ([.\d]+),\s*refs: (\[.*?\])',dados)):
        ids=json.loads(refs)
        assert ids[0]==ids[-1]
        txt+=f'const int pisos{i}={n};\nconst Shape bloco{i}={{{h},{{'+','.join(ponto(*nos[k]) for k in ids[:-1])+'},"estuario'+str(i)+'"};\n'
    x,y=np.mean(list(nos.values()),axis=0)
    u,v=map(float,re.search(r'const CAIXA_DAGUA_CALIBRADA = \{ x: ([-.\d]+), y: ([-.\d]+)',s).groups())
    txt+='const P tanque='+ponto(x+u,y-v)+';\n'
    txt+=f"constexpr int parede=0x{cores['parede']},friso=0x{cores['friso']};\n}}\n"
    return txt

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--modelo',type=Path,default=Path.home()/'Documentos/projetos/dossie_desperdicio_de_agua/coletor-3d.html')
    ap.add_argument('--foto',help='foto local ou - para entrada padrão')
    ap.add_argument('--saida',type=Path)
    a=ap.parse_args()
    if a.foto:
        import sys
        im=cv.imdecode(np.frombuffer(sys.stdin.buffer.read(),np.uint8),1) if a.foto=='-' else cv.imread(a.foto)
        cores=fachada(im)
    else:cores=json.loads(Path(__file__).with_name('estuario_cores.json').read_text())
    print(json.dumps(cores,indent=2))
    if a.saida:a.saida.write_text(gerar(a.modelo,cores))
