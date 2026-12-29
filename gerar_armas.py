"""Seis armas de formas simples, feitas para o GRB: grava dados/armas.bin.

Eixos em metros: x para a frente, y para o lado, z para cima. A origem fica no punho e o cano em z=0.
Cada arma é uma lista de perfis laterais (extrudados em y) e cilindros (ao longo de x).
"""
from math import cos, pi, sin, sqrt
from pathlib import Path
from struct import pack

ACO, ESCURO, PRETO, MADEIRA, VERDE = 0x758492, 0x48545f, 0x283139, 0x965738, 0x61744c

def perfil(cor, larg, *p): return ('p', cor, larg, p)
def tubo(cor, x0, x1, z, r): return ('t', cor, x0, x1, z, r)
def caixa(cor, larg, x0, x1, z0, z1): return perfil(cor, larg, (x0, z0), (x1, z0), (x1, z1), (x0, z1))
def punho(cor, larg, x, z, alt=.1, inclina=.03): return perfil(cor, larg, (x-inclina-.02, z-alt), (x-inclina+.025, z-alt), (x+.03, z), (x-.02, z))
def guarda(x, z): return [caixa(PRETO, .008, x, x+.055, z-.04, z-.034), caixa(PRETO, .008, x+.05, x+.056, z-.04, z), caixa(ACO, .006, x+.02, x+.026, z-.028, z)]

ARMAS = [
    # Pistola
    [caixa(ACO, .03, -.055, .15, -.018, .016), caixa(ESCURO, .028, -.05, .14, -.04, -.018), tubo(PRETO, .15, .2, 0, .008), punho(PRETO, .032, 0, -.04, .105), caixa(PRETO, .006, .135, .143, .016, .022), *guarda(.03, -.04)],
    # Submetralhadora compacta
    [perfil(ESCURO, .05, (-.26, -.09), (-.05, -.09), (-.02, -.045), (.12, -.045), (.16, -.02), (.16, .03), (-.26, .03)), caixa(PRETO, .055, -.22, .1, .035, .058), tubo(PRETO, .16, .28, 0, .012), punho(PRETO, .04, .02, -.045, .06, .01), punho(PRETO, .036, .11, -.03, .055, -.005), caixa(PRETO, .02, 0, .08, .062, .082)],
    # Revólver
    [tubo(ACO, .07, .26, 0, .011), caixa(ACO, .012, .07, .24, -.02, -.012), tubo(ESCURO, .012, .068, -.012, .024), perfil(ACO, .024, (-.04, -.045), (.075, -.045), (.075, -.036), (.01, -.034), (.01, .016), (-.03, .016)), punho(MADEIRA, .032, -.015, -.04, .095, .025), caixa(PRETO, .006, .235, .247, .01, .022), *guarda(.02, -.042)],
    # Espingarda
    [tubo(ACO, .1, .635, 0, .012), tubo(ESCURO, .1, .55, -.028, .011), caixa(ESCURO, .04, -.06, .12, -.045, .016), caixa(MADEIRA, .042, .22, .4, -.048, -.012), perfil(MADEIRA, .036, (-.29, -.155), (-.28, -.045), (-.05, -.005), (-.05, -.045), (-.09, -.07)), *guarda(.0, -.045)],
    # Fuzil
    [caixa(ESCURO, .04, -.07, .2, -.05, .02), caixa(MADEIRA, .042, .2, .46, -.03, .014), tubo(PRETO, .46, .76, 0, .009), perfil(MADEIRA, .034, (-.255, -.1), (-.255, -.012), (-.07, .005), (-.07, -.04)), punho(PRETO, .032, -.02, -.05, .09), perfil(PRETO, .024, (.07, -.05), (.12, -.05), (.17, -.145), (.115, -.15)), caixa(PRETO, .006, .7, .708, .008, .026), *guarda(.0, -.05)],
    # Fuzil de precisão
    [caixa(VERDE, .042, -.05, .36, -.042, -.004), perfil(VERDE, .038, (-.275, -.115), (-.275, -.005), (-.13, .006), (-.05, -.012), (-.05, -.045), (-.09, -.075)), caixa(ESCURO, .03, -.06, .2, -.012, .014), tubo(PRETO, .2, .78, 0, .01), tubo(ESCURO, .78, .84, 0, .014), tubo(PRETO, -.02, .2, .052, .016), tubo(PRETO, .17, .23, .052, .022), caixa(PRETO, .012, .03, .045, .012, .04), caixa(PRETO, .012, .14, .155, .012, .04), punho(VERDE, .032, -.02, -.042, .075), caixa(PRETO, .026, .06, .12, -.075, -.042), *guarda(.0, -.042)],
]

def triangulos(peca):
    if peca[0] == 'p':
        _, cor, larg, p = peca
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) < 0: p = p[::-1]
        aneis = [[(x, y, z) for x, z in p] for y in (-larg/2, larg/2)]
    else:
        _, cor, x0, x1, z, r = peca
        aneis = [[(x, cos(k*pi/5)*r, z+sin(k*pi/5)*r) for k in range(10)] for x in (x0, x1)]
    a, b = aneis; n = len(a); c = tuple(sum(v[i] for v in a+b)/(2*n) for i in range(3))
    def orelhas(face):
        # Perfis côncavos: recorta uma orelha de cada vez no plano x, z.
        if peca[0] == 't': return [(face[0], face[i], face[i+1]) for i in range(1, n-1)]
        f = list(face); out = []; area = lambda p, q, r: (q[0]-p[0])*(r[2]-p[2])-(q[2]-p[2])*(r[0]-p[0])
        while len(f) > 3:
            for i in range(len(f)):
                p, q, r = f[i-1], f[i], f[(i+1) % len(f)]
                if area(p, q, r) > 0 and not any(min(area(p, q, s), area(q, r, s), area(r, p, s)) > 0 for s in f): out.append((p, q, r)); f.pop(i); break
            else: raise ValueError('perfil cruzado')
        return out+[tuple(f)]
    tampa0, tampa1 = orelhas(a), orelhas(b)
    if peca[0] == 'p': tampa1 = [t[::-1] for t in tampa1]
    else: tampa0 = [t[::-1] for t in tampa0]
    for t in tampa0+tampa1: yield cor, t
    for i in range(n):
        j = (i+1) % n; q = (a[i], b[i], b[j], a[j]) if peca[0] == 'p' else (a[i], a[j], b[j], b[i])
        yield cor, (q[0], q[1], q[2]); yield cor, (q[0], q[2], q[3])

def arma(pecas):
    dados = bytearray(); boca = 0
    for cor, t in (x for p in pecas for x in triangulos(p)):
        u, v = ([p[i]-t[0][i] for i in range(3)] for p in t[1:])
        n = [u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]; m = sqrt(sum(k*k for k in n))
        if m < 1e-12: continue
        luz = .78+(.12*n[0]-.16*n[1]+.29*n[2])/m
        rgb = [min(255, round(((cor >> s) & 255)*luz)) for s in (16, 8, 0)]
        for p in t: dados += pack('<5f4B', *p, 0, 0, *rgb, 255); boca = max(boca, p[0])
    return pack('<3fII', boca, 0, 0, len(dados)//24, 0)+dados

if __name__ == '__main__':
    d = [arma(a) for a in ARMAS]
    (Path(__file__).resolve().parent/'dados/armas.bin').write_bytes(b''.join(d))
    print([(len(x)-20)//72 for x in d], 'triângulos')
