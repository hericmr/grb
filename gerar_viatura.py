"""Malha da viatura M-16021. A prancha RGBA original é o atlas UV, sem recortes.
Gera um GLB independente e os mesmos triângulos para o Santos3D.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt
import struct
from exportar_malha import salvar

base = Path(__file__).resolve().parent
atlas = (base/'dados/forca-tatica.png').read_bytes()
assert struct.unpack('>II', atlas[16:24]) == (1344, 756)
partes = {}
centros = {}
def parte(nome, centro=(0,0,0)):
    global grupo
    grupo = partes[nome] = []
    centros[nome] = centro

def tex(p, u, v, luz=1):
    return (*p, u/1344, v/756, *([int(255*luz)]*3), 255)

def cor(p, c):
    return (*p, 0, 0, c>>16, (c>>8)&255, c&255, 255)

def face(a,b,c,d=None):
    grupo.extend([a,b,c])
    if d is not None:
        grupo.extend([a,c,d])

def caixa(x,y,z,l,w,h,c):
    pts = [cor((x+i*l/2,y+j*w/2,z+k*h/2),c)
           for k in (-1,1) for j in (-1,1) for i in (-1,1)]
    for ids in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)):
        face(*(pts[i] for i in ids))

def haste(a,b,r,c):
    # Base ortonormal para antenas, quebra-mato e barras de teto.
    def cruz(u,v):
        return (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    def unit(u):
        return [x/sqrt(sum(t*t for t in u)) for x in u]
    f=unit([y-x for x,y in zip(a,b)])
    g=unit(cruz(f,(0,1,0) if abs(f[1])<.9 else (1,0,0)))
    h=cruz(f,g)
    def ponto(p,i):
        t=i*pi/4
        return cor(tuple(v+r*(g[k]*cos(t)+h[k]*sin(t)) for k,v in enumerate(p)),c)
    for i in range(8):
        face(ponto(a,i),ponto(a,i+1),ponto(b,i+1),ponto(b,i))

def X(u):return (334-u)*.008
def Z(v):return (332-v)*.0079

# Seções transversais da carroceria. Cada uma define teto, cintura, soleira e larguras.
secoes=[
 (48,199,218,274,.75,.83),(63,187,208,278,.843,.918),
 (91,180,201,281,.896,.974),(115,176,197,281,.91,.987),
 (152,171,194,281,.918,.993),(181,169,192,281,.92,.985),
 (205,165,188,281,.912,.974),(225,154,177,279,.898,.96),
 (249,137,174,279,.868,.965),(278,118,172,279,.827,.966),
 (307,107,171,279,.79,.966),(332,103,170,279,.782,.966),
 (366,102,169,279,.78,.966),(417,101,166,279,.78,.967),
 (468,101,164,279,.78,.972),(516,102,163,279,.783,.99),
 (552,103,162,279,.788,.988),(578,105,162,279,.79,.975),
 (598,108,163,278,.773,.958),(610,136,165,278,.804,.943),
 (624,166,176,276,.833,.914),(632,204,215,272,.827,.876)]
def interp(u):
    for a,b in zip(secoes,secoes[1:]):
        if a[0]<=u<=b[0]:
            t=(u-a[0])/(b[0]-a[0])
            return tuple(v+(w-v)*t for v,w in zip(a,b))
    raise ValueError(u)

eixos=(152,516)
def arco(u):
    d=min(abs(u-e) for e in eixos)
    return 277-sqrt(max(0,58**2-d**2))*1.07

def perfil(u,s):
    _,t,c,b,w0,w=interp(u)
    b=min(b,arco(u))
    return [(X(u),s*l,Z(v)) for v,l in
            ((t,w0),(t+(c-t)*.15,w0+.026),(c,w-.012),
             (c+(b-c)*.35,w),(b,w-.022))]
def lateral(u,i,s):
    p=perfil(u,s)[i]
    return tex(p,u if s<0 else 1344-u,332-p[2]/.0079)
us=sorted(set([a[0] for a in secoes]+[e+d for e in eixos for d in (-58,-56,-51,-42,-30,-15,15,30,42,51,56,58)]))
def painel(s,porta):
    for u,v in zip(us,us[1:]):
        if (225<=u<366)!=porta:continue
        for j in range(4):
            face(lateral(u,j,s),lateral(v,j,s),lateral(v,j+1,s),lateral(u,j+1,s))
        a,b=perfil(u,s)[-1],perfil(v,s)[-1]
        face(cor(a,0x16191d),cor(b,0x16191d),cor((b[0],s*.62,b[2]),0x0e1215),cor((a[0],s*.62,a[2]),0x0e1215))

parte('Carroceria')
caixa(0,0,.49,4.57,1.31,.27,0x171b21)
for s in (-1,1):
    painel(s,False)
    # Fundo da cabine e caixas de roda
    # Revestimento interno segue a inclinação do para-brisa.
    def interno(u,i):
        x,y,z=perfil(u,s)[i]
        return cor((x,s*.72,z-.012),0x20262c if i else 0x32393f)
    for u,v in zip(us,us[1:]):
        if 225<=u<366:
            face(interno(u,0),interno(v,0),interno(v,4),interno(u,4))
            for i in (0,4):
                face(interno(u,i),interno(v,i),cor(perfil(v,s)[i],0x303436),cor(perfil(u,s)[i],0x303436))
    caixa(.02,s*.932,.34,1.96,.12,.075,0x171b21)
    caixa(.02,s*.985,.37,1.94,.038,.016,0x575d60)
    for e in eixos:
        caixa(X(e),s*.594,.55,.95,.09,.57,0x101318)
    # Longarinas do teto
    haste((.23,s*.682,1.828),(-1.89,s*.682,1.831),.026,0x23292c)
    for a in (.23,-1.89):
        caixa(a,s*.682,1.806,.14,.072,.067,0x191e20)
    caixa(-.205,s*.46,1.861,.155,.112,.088,0x14191e)
    caixa(-.205,s*.282,1.922,.158,.56,.088,0x143362 if s==1 else 0x731619)
    caixa(-.205,s*.282,1.972,.163,.561,.015,0x899497)
    for k in range(4):
        caixa(-.205,s*(.071+.137*k),1.923,.16,.114,.034,0x547bb7 if s==1 else 0xb8443e)
haste((-1.10,0,1.84),(-1.13,0,2.23),.006,0x222528)
haste((-1.68,.34,1.83),(-1.81,.34,2.14),.007,0x222528)
caixa(-2.009,0,1.79,.17,1.52,.047,0x30373b)

# Projeção da vista superior sobre capô, para-brisa e teto abaulado.
def topo(u,j,teto=False):
    _,t,_,_,w,_=interp(u)
    p=(X(u),j*w,Z(t)+(.033 if u<206 else .055)*(1-j*j))
    faixas=[(48,731),(205,853),(307,954),(332,963),(366,995),(417,1080),
            (516,1162),(598,1248)]
    for (a,x),(b,y) in zip(faixas,faixas[1:]):
        if a<=u<=b:
            px=x+(y-x)*(u-a)/(b-a)
            if u<91: px+=max(0,abs(j)-.7)*55*(91-u)/43
            if teto: px=1075+(u-332)*.44
            return tex(p,px,565-j*(90 if u<=205 else 63))
js=(-1,-.93,-.7,0,.7,.93,1)
for u,v in zip(us,us[1:]):
    if v>598:break
    for a,b in zip(js,js[1:]):
        teto=332<=u<516
        face(topo(u,a,teto),topo(u,b,teto),topo(v,b,teto),topo(v,a,teto))

# Frente e tampa traseira com curvatura independente e placas na própria textura.
def extremidade(frente):
    if frente:
        linhas=[(48,0,549,108,38),(48,1,551,109,38),(48,2,569,116,35),
                (48,3,590,119,31),(48,4,645,114,34)]
    else:
        linhas=[(598,0,461,77,601),(610,0,489,91,612),
                (624,0,523,106,627),(632,0,557,114,635),
                (632,1,560,115,636),(632,2,573,117,637),
                (632,3,596,119,638),(632,4,642,115,639)]
    def vert(i,j):
        u,k,v,w,m=linhas[i]
        x,y,z=perfil(u,1)[k]
        if i==0:
            p=topo(u,j)[:3]
        else:
            p=(x+(X(m)-x)*(1-j**4),j*y,z+.014*(1-j*j))
        return tex(p,(170-j*w) if frente else (503+j*w),v)
    for i in range(len(linhas)-1):
        for a,b in zip(js,js[1:]):
            face(vert(i,a),vert(i,b),vert(i+1,b),vert(i+1,a))
extremidade(True)
extremidade(False)
# Protetor frontal
haste((2.46,-.75,.43),(2.46,.75,.43),.044,0x202429)
for s in (-1,1):
    haste((2.455,s*.68,.43),(2.455,s*.62,.79),.044,0x1a1d20)
    haste((2.455,s*.62,.79),(2.365,s*.62,.82),.04,0x25292c)
    caixa(2.40,s*.64,.436,.14,.16,.105,0x24292c)
    # Faces internas das portas e retrovisores.
    parte('Porta esquerda' if s<0 else 'Porta direita',(X(225),s*.95,1))
    painel(s,True)
    haste((.81,s*.88,1.31),(.81,s*1.06,1.36),.034,0x21282c)
    caixa(.805,s*1.087,1.36,.125,.182,.119,0x20262a)
    caixa(.739,s*1.088,1.36,.008,.15,.084,0x8e9da2)
    if s<0: grupo=partes['Carroceria']
for u in eixos:
    for s in (-1,1):
        centro=(X(u),s*.812,.404)
        parte(('Dianteira' if u==152 else 'Traseira')+(' esquerda' if s<0 else ' direita'),centro)
        def pneu(i,r,l):
            a=i*pi/12
            p=(centro[0]+cos(a)*r,centro[1]+s*l,centro[2]+sin(a)*r)
            return tex(p,(u if s<0 else 1344-u)+s*cos(a)*r*121,280-sin(a)*r*121)
        anel=[(.004,.152),(.287,.151),(.37,.145),(.405,.102),(.405,-.11),(.362,-.144),(.004,-.144)]
        for i in range(24):
            for j in range(len(anel)-1):
                face(pneu(i,*anel[j]),pneu(i+1,*anel[j]),pneu(i+1,*anel[j+1]),pneu(i,*anel[j+1]))

salvar(partes, centros, atlas, base/'dados/forca-tatica.bin', base/'referencias/viatura/Forca-Tatica-M16021.glb')
