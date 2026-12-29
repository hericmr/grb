#!/usr/bin/env python3
"""Refaz a ciclovia da orla: guia elevada dos dois lados, faixa de jardim junto da calçada, pintura, bancos e postes.

Rode depois de jardim_orla.py e jardim_aquario.py. Entradas: linhas "cycle" de dados/cidade.txt (OpenStreetMap), a cor da
ciclovia em dados/terreno.bin, as copas do satélite (referencias/orla) e as faixas de pedestres da avenida. Saídas:
dados/ciclovia-orla.txt, uma linha contínua "cycle ... orla" e os chapéus-de-sol da faixa em dados/cidade.txt, e as guias
do jardim que ficariam por cima da nova, retiradas de dados/jardim-orla.txt. O que sai de cidade.txt fica anotado no
arquivo de saída, para rodar de novo sem perder nada.

As medidas seguem quatro fotos que a pessoa mandou. O lugar de cada arbusto, banco e poste é estimado.
"""
import json
import math

import numpy as np
from scipy import ndimage
from shapely import contains_xy, get_parts, prepare
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import linemerge, substring, unary_union

import jardim_orla as orla
from eixo_orla import RAIZ, faixa, mundo
from jardim_orla import DADOS, partes

SAIDA = DADOS/"ciclovia-orla.txt"
INICIO, EMENDA = 508, 1694       # trecho em que o mapa só tem a cor do chão, sem a linha
LARGURA, MEIA = 2.26, 1.4        # bikeLane pinta 1,4 m para cada lado da linha
GUIA, CANTEIRO = .16, .9
ABRIGO = {0: (.2, .2, .2), 1: (1.8, .82, .8), 2: (2.6, 1.25, .85), 3: (1.55, .8, .7)}  # meio comprimento, frente e fundo, como em pontos_onibus.h
# Nos canais 4 e 6 a linha do mapa passa por cima da ponta da mureta: a pista desvia para o lado da avenida
# (x, y do meio do obstáculo, metros de desvio, meia extensão).
DESVIOS = (  # negativo: para o lado do mar
    (1919.5, 4803.5, 2.2, 6.5), (3141.5, 5881.5, 2.2, 6.5),
    # Depois de sair do asfalto: um monumento, a esquina de um prédio e um obstáculo no jardim do Aquário.
    (-569.7, 4117.6, -2.3, 1.5), (3220.2, 6143.2, -.9, 4), (3257.3, 6274.8, -2.5, 2))
DESVIO = 5.4  # maior passo lateral para tirar a pista do asfalto
PRACA = orla.BANDEIRAS.buffer(40)  # na Praça das Bandeiras não há guia, e sim uma borda de blocos claros


def linhas(prefixo, texto):
    return [l[len(prefixo):] for l in texto if l.startswith(prefixo)]


def pontos(l):
    a = l.split()
    return np.array(a[3:3+2*int(a[2])], float).reshape(-1, 2)


def rastro(ciclo):
    """Meio da faixa cor de ciclovia no terreno, onde falta a linha."""
    testes, antes, r = np.arange(-4, 45, .1), 27., []
    for s in np.arange(INICIO, EMENDA-6, 4.):
        x, y = mundo(np.full(len(testes), s), testes)
        dentro = np.flatnonzero(contains_xy(ciclo, x, y))
        grupos = np.split(dentro, np.flatnonzero(np.diff(dentro) > 1)+1) if len(dentro) else []
        meios = [testes[g].mean() for g in grupos if 1.7 < len(g)/10 < 3.2]
        if meios:
            m = min(meios, key=lambda q: abs(q-antes))
            if abs(m-antes) < 3.2 or not r:
                r.append((s, m))
                antes = m
        elif r:
            antes = r[-1][1]
    r = np.array(r)
    return np.c_[mundo(r[:, 0], r[:, 1])]


def eixo(cidade, ciclo):
    """Junta os trechos da orla em uma linha só, do José Menino à balsa. Devolve a linha e o que ela substitui."""
    trechos = []
    for l in cidade:
        if l.startswith("cycle"):
            p = pontos(l)
            f = faixa(p)
            if np.abs(f[:, 1]).max() < 30 and np.abs(np.c_[mundo(f[:, 0], f[:, 1])]-p).max() < 15:
                trechos.append((l, p, f))
    comeco = rastro(ciclo)
    caminho, usados = [], []
    ponta = min((p[k] for _, p, f in trechos for k in (0, -1)), key=lambda q: abs(faixa(q)[0][0]-EMENDA))
    while True:
        melhor = None
        for l, p, f in trechos:
            if l in usados:
                continue
            for q, g in ((p, f), (p[::-1], f[::-1])):
                if math.dist(q[0], ponta) < .8 and (melhor is None or g[-1, 0] > melhor[2]):
                    melhor = (l, q, g[-1, 0])
        if melhor is None or melhor[2] < faixa(ponta)[0][0]:
            break
        usados.append(melhor[0])
        caminho.append(melhor[1])
        ponta = melhor[1][-1]
    p = np.concatenate([comeco]+caminho)
    p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .3]]
    return desviar(LineString(p), DESVIOS[:2]).simplify(.04), usados


def travessias(cidade):
    """Pontas das faixas de pedestres da avenida, como em asfalto.h e em waterfront()."""
    rotas = np.concatenate([pontos(l) for l in cidade if l.startswith("route")])
    rotas = rotas[np.argsort(rotas[:, 0], kind="stable")]
    rotas = rotas[np.r_[True, np.hypot(*np.diff(rotas, axis=0).T) >= .1]]
    dist = np.r_[0, np.cumsum(np.hypot(*np.diff(rotas, axis=0).T))]
    r = []
    for i in range(20, 4090, 20):
        if i % 160 == 60 and i < dist[-1]:
            k = int(np.clip(np.searchsorted(dist, i, "right"), 1, len(rotas)-1))
            f = (rotas[k]-rotas[k-1])/np.hypot(*(rotas[k]-rotas[k-1]))
            p = rotas[k-1]+f*(i-dist[k-1])+f*1.65
            r += [p+np.array([-f[1], f[0]])*5.3, p-np.array([-f[1], f[0]])*5.3]
    nos, ruas = {}, []
    for l in cidade:
        if l.startswith("road") and float(l.split()[1]) >= 5:
            p = pontos(l)
            if p[:, 1].max() > 4000:
                ruas += [(p[k-1], p[k], float(l.split()[1])) for k in range(1, len(p)) if math.dist(p[k-1], p[k]) > .1]

    def chave(p):
        return tuple(np.round(p*2).astype(int))
    for a, b, h in ruas:
        f = (b-a)/math.dist(a, b)
        nos.setdefault(chave(a), []).append((f, h))
        nos.setdefault(chave(b), []).append((-f, h))

    def recuo(p, f):
        n = nos[chave(p)]
        if len(n) < 3:
            return 0
        lado = np.array([-f[1], f[0]])
        maior = max([h*.5/abs(g@lado) for g, h in n if abs(g@lado) > .5], default=0)
        return maior+2.1 if maior else 0
    for a, b, h in ruas:
        tam = math.dist(a, b)
        f = (b-a)/tam
        x, y = recuo(a, f), recuo(b, -f)
        if h >= 5.5 and tam > x+y+14:
            lado = np.array([-f[1], f[0]])*h*.5
            for o in ([a+f*(x+1.3)] if x else [])+([b-f*(y+1.3)] if y else []):
                r += [o+lado, o-lado]
    return r


def pontos_de_onibus():
    r, l, i = [], (DADOS/"linhas.txt").read_text(encoding="utf-8").splitlines(), 0
    while i+1 < len(l):
        n, q = int(l[i].split()[3]), np.array(l[i+1].split(), float).reshape(-1, 2)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        for p in l[i+2:i+2+n]:
            a = float(p.split()[0])
            r.append((np.interp(a, d, q[:, 0]), np.interp(a, d, q[:, 1])))
        i += 2+n
    return r


def juntar(vaos, folga):
    r = []
    for a, b in sorted(vaos):
        if r and a-r[-1][1] < folga:
            r[-1][1] = max(b, r[-1][1])
        else:
            r.append([a, b])
    return r


def desviar(linha, desvios):
    """Contorna obstáculos com uma curva suave de 12 m de cada lado."""
    for x, y, desvio, meia in desvios:
        q0 = linha.project(Point(x, y))
        q = np.r_[np.array([linha.project(Point(z)) for z in linha.coords]), np.arange(q0-meia-12, q0+meia+12, 1.)]
        q = np.unique(np.round(q, 2))
        novo = []
        for z in q:
            o = np.array(linha.interpolate(z).coords[0])
            d = np.array(linha.interpolate(z+3).coords[0])-np.array(linha.interpolate(z-3).coords[0]) if 3 < z < linha.length-3 else np.array([1., 0])
            d /= np.hypot(*d)
            k = np.clip((meia+12-abs(z-q0))/12, 0, 1)
            novo.append(o-np.array([-d[1], d[0]])*desvio*k*k*(3-2*k))
        linha = LineString(novo)
    return linha


def fora_da_rua(linha, rua, ocupado):
    """Afasta a pista da avenida onde o traço do mapa invade o asfalto. As travessias, com rua dos dois lados, ficam."""
    prepare(rua)
    prepare(ocupado)
    q = np.arange(0, linha.length, 1.)
    o = np.array([linha.interpolate(z).coords[0] for z in q])
    d = np.array([linha.interpolate(z+1).coords[0] for z in q])-np.array([linha.interpolate(max(z-1, 0)).coords[0] for z in q])
    d /= np.hypot(*d.T)[:, None]
    n = np.c_[-d[:, 1], d[:, 0]]
    borda = MEIA+GUIA
    r = np.arange(-borda-DESVIO, borda+DESVIO+.01, .1)
    p = o[:, None]+n[:, None]*r[None, :, None]
    asfalto = contains_xy(rua, p[..., 0], p[..., 1])
    cheio = contains_xy(ocupado, p[..., 0], p[..., 1])
    pede = np.zeros(len(q))
    for i in range(len(q)):
        dentro = r[asfalto[i] & (abs(r) <= borda)]
        if not len(dentro):
            continue
        # O menor passo lateral que deixa a pista e as guias em chão livre.
        for anda in sorted(np.arange(-DESVIO, DESVIO+.01, .1), key=abs):
            nova = abs(r-anda) <= borda-.05
            if not ((asfalto[i] | cheio[i]) & nova).any():
                pede[i] = anda
                break
    # Trechos curtos são travessias da avenida.
    pede[ndimage.binary_opening(ndimage.binary_closing(pede != 0, np.ones(9)), np.ones(12)) == 0] = 0
    # O maior desvio pedido em 6 m vale para o trecho, com entrada e saída suaves.
    alto = np.array([max(pede[max(i-6, 0):i+7], key=abs) for i in range(len(q))])
    k = np.hanning(15)
    suave = np.convolve(np.pad(alto, 7, mode="edge"), k/k.sum(), "valid")
    return LineString(o+n*suave[:, None]).simplify(.04)


def sem_furos(g, menor):
    """Pedaços simples: corta pelo meio de cada furo, porque o jogo só preenche contornos."""
    fila, r = partes(g, menor), []
    while fila:
        z = fila.pop()
        if not z.interiors:
            r.append(z)
            continue
        x0, y0, x1, y1 = z.bounds
        x = z.interiors[0].centroid.x
        fila += partes(z.intersection(box(x0-1, y0-1, x, y1+1)), .01)+partes(z.intersection(box(x, y0-1, x1+1, y1+1)), .01)
    return r


def main():
    rng = np.random.default_rng(1980)
    arquivo = DADOS/"cidade.txt"
    cidade = arquivo.read_text(encoding="utf-8").splitlines()
    antes = SAIDA.read_text(encoding="utf-8").splitlines() if SAIDA.exists() else []
    # Desfaz a rodada anterior: tira o que ela pôs e devolve o que ela tirou.
    postas = set(linhas("# posta ", antes))
    cidade = [l for l in cidade if l not in postas]+linhas("# tirada ", antes)

    _, terreno = orla.ler(DADOS/"terreno.bin", True)
    camada = orla.camadas([q for q in terreno if -1200 < q[0]*256+256 and q[0]*256 < 4500 and 3700 < q[1]*256+256 and q[1]*256 < 7900])
    linha, tirar = eixo(cidade, camada[orla.CICLO])
    rua, concreto = camada[orla.RUA], camada[orla.CONCRETO]
    agua = orla.canais().buffer(.9)
    outras = unary_union([LineString(pontos(l)).buffer(MEIA+1) for l in cidade if l.startswith("cycle") and l not in tirar])
    ocupado = unary_union([Polygon(p) for p in json.loads((RAIZ/"referencias/orla/ocupado-ciclovia.json").read_text())])
    abrigos = []
    for l in (DADOS/"pontos-onibus.txt").read_text().splitlines():
        tipo, x, y, a, lixeira = map(float, l.split())
        if y > 3900:
            meio, frente, fundo = ABRIGO[int(tipo)]
            abrigos.append(translate(rotate(box(-meio, -frente, 2.9 if lixeira else meio, fundo), a, origin=(0, 0), use_radians=True), x, y))
    ocupado = unary_union([ocupado, *(q.buffer(.1) for q in abrigos)])
    linha = desviar(fora_da_rua(linha, rua, ocupado), DESVIOS[2:]).simplify(.04)
    L = linha.length
    for g in (rua, concreto, agua, outras, ocupado):
        prepare(g)

    # Amostras a cada meio metro ao longo da linha.
    t = np.arange(0, L, .5)
    c = np.array([linha.interpolate(q).coords[0] for q in t])
    d = np.array([linha.interpolate(min(L, q+.6)).coords[0] for q in t])-np.array([linha.interpolate(max(0, q-.6)).coords[0] for q in t])
    d /= np.hypot(*d.T)[:, None]
    n = np.c_[-d[:, 1], d[:, 0]]  # aponta para o mar

    def ao_lado(m, q):
        return c+n*(m*q)

    def dentro(g, p):
        return contains_xy(g, p[:, 0], p[:, 1])

    def corridas(marca):
        i = np.flatnonzero(np.diff(np.r_[0, marca.astype(int), 0]))
        return [[t[a], t[min(b, len(t)-1)]] for a, b in zip(i[::2], i[1::2])]

    # Largura da calçada até a rua, de cada lado: a faixa de jardim fica do lado mais perto da avenida.
    folga = {}
    for m in (1, -1):
        w = np.full(len(t), 99.)
        for q in np.arange(MEIA, 14, .2)[::-1]:
            w[dentro(rua, ao_lado(m, q))] = q-MEIA
        folga[m] = w
    lado_rua = np.where(folga[1] < folga[-1], 1, -1)

    # Passagens. As do jardim são as bocas dos caminhos; as da avenida, as faixas de pedestres.
    cruza_rua = juntar([[a-.6, b+.6] for a, b in corridas(dentro(rua, c) | dentro(rua, ao_lado(1, 1)) & dentro(rua, ao_lado(-1, 1)))], 3)
    ponte = corridas(dentro(agua, c))
    ramal = corridas(dentro(outras, ao_lado(1, MEIA+.4)) | dentro(outras, ao_lado(-1, MEIA+.4)))
    praca = corridas(dentro(PRACA, c))
    livre_total = juntar(cruza_rua+ponte+ramal+praca, .8)
    bocas = {m: [q for q in corridas(dentro(concreto, ao_lado(m, MEIA+1.2))) if q[1]-q[0] > 1] for m in (1, -1)}
    centros = []
    for m in (1, -1):
        for a, b in bocas[m]:
            centros += [(a+b)/2] if b-a < 9 else list(np.linspace(a+2, b-2, max(2, round((b-a)/28))))
    for p in travessias(cidade):
        q = linha.project(Point(p))
        if 1 < q < L-1 and linha.distance(Point(p)) < 11:
            centros.append(q)
    # Onde não há caminho nem faixa por perto, uma passagem a cada 70 m, no máximo.
    livres = [x for v in livre_total for x in v]
    marcos = sorted(centros+livres+[0, L])
    for a, b in zip(marcos, marcos[1:]):
        if b-a > 70 and not any(x <= (a+b)/2 <= y for x, y in livre_total):
            k = math.ceil(b/70-a/70)
            centros += [a+(b-a)*j/k for j in range(1, k)]
    passagens = []
    for q in sorted(centros):
        if any(a-2.4 < q < b+2.4 for a, b in livre_total):
            continue
        if passagens and q-passagens[-1] < 9:
            continue
        passagens.append(q)

    def tirar_vaos(vaos, a=0, b=L):
        r, x = [], a
        for i, j in juntar([[max(a, i), min(b, j)] for i, j in vaos if j > a and i < b], 0):
            if i > x:
                r.append((x, i))
            x = max(x, j)
        return r+([(x, b)] if x < b else [])

    vaos_comuns = livre_total+[[q-1.6, q+1.6] for q in passagens]
    impede_faixa = unary_union([ocupado, rua.buffer(1.8), agua, outras, *(abrigo.buffer(.15) for abrigo in abrigos)])
    prepare(impede_faixa)
    guias, terra, arbustos = [], [], []
    for m in (1, -1):
        # Boca larga de praça: sem guia em toda a extensão.
        vaos = juntar(vaos_comuns+[q for q in bocas[m]], .8)
        curva = linha.offset_curve(m*(MEIA+GUIA/2))
        for a, b in tirar_vaos(vaos):
            if b-a < .8:
                continue
            u, v = (curva.project(linha.interpolate(q)) for q in (a, b))
            g = substring(curva, min(u, v), max(u, v))
            if g.length > .5:
                guias.append(("k", np.array(g.coords)))
        # Faixa de jardim: 90 cm, ou 60 cm onde a calçada é estreita.
        w = np.minimum.reduce([np.roll(folga[m], k) for k in range(-6, 7)])
        larga = np.where((lado_rua == m) & (w < 13), np.where(w >= 3.7, CANTEIRO, np.where(w >= 3., .6, 0)), 0)
        for tamanho in (CANTEIRO, .6):
            for a, b in corridas(larga == tamanho):
                for x, y in tirar_vaos(vaos, a, b):
                    if y-x < 1.6:
                        continue
                    i, j = np.searchsorted(t, [x, y])
                    j = min(j, len(t)-1)
                    p, q = ao_lado(m, MEIA+GUIA-.02)[i:j+1], ao_lado(m, MEIA+GUIA+tamanho)[i:j+1]
                    g = Polygon(np.r_[p, q[::-1]]).buffer(0)
                    g = g.difference(impede_faixa.intersection(g.envelope.buffer(1)))
                    for z in partes(g.buffer(-.15).buffer(.15), 1):
                        terra.append((m, z.simplify(.02)))
    faixa_verde = unary_union([z for _, z in terra])
    prepare(faixa_verde)

    # Bancos e postes ficam junto da faixa; perto dos pontos de ônibus nada é posto.
    onibus = [linha.project(Point(p)) for p in [q.centroid.coords[0] for q in abrigos]+pontos_de_onibus() if linha.distance(Point(p)) < 13]
    perto_onibus = lambda q, r: any(abs(q-o) < r for o in onibus)
    fixas = [Point(pontos(l)[0]) for l in cidade if l.startswith("tree") and pontos(l)[0][1] > 3900]
    fixas = [p for p in fixas if linha.distance(p) < 9]
    # Troncos sobre a pista ou a guia andam para fora dela.
    movidas, afastadas, lampadas = [], [], []
    for l in cidade:
        if l.startswith("lamp") and pontos(l)[0][1] > 3900:
            p = Point(pontos(l)[0])
            if linha.distance(p) < MEIA+.35:
                q = linha.project(p)
                k = min(int(q*2), len(t)-1)
                a = l.split(None, 5)
                for lado in (lado_rua[k], -lado_rua[k]):
                    e = c[k]+n[k]*lado*(MEIA+.5)
                    if not contains_xy(rua, *e):
                        movidas.append(l)
                        lampadas.append(f"lamp {a[1]} 1 {e[0]:.2f} {e[1]:.2f} {a[5]}")
                        break
    for l in cidade:
        if l.startswith("tree") and pontos(l)[0][1] > 3900:
            p = Point(pontos(l)[0])
            if linha.distance(p) < MEIA+.75:
                q = linha.project(p)
                k = min(int(q*2), len(t)-1)
                m = 1 if (np.array(p.coords[0])-c[k])@n[k] > 0 else -1
                e = c[k]+n[k]*m*(MEIA+.95)
                a = l.split(None, 5)
                movidas.append(l)
                if not rua.buffer(.5).contains(Point(e)) and all(abs(q-u) > 2.2 for u in passagens):
                    afastadas.append(f"tree {a[1]} 1 {e[0]:.2f} {e[1]:.2f} {a[5]}")
    cidade = [l for l in cidade if l not in set(movidas)]+afastadas+lampadas
    fixas = [f for f in fixas if linha.distance(f) >= MEIA+.75]+[Point(pontos(l)[0]) for l in afastadas]
    postes, bancos, usados = [], [], []

    def no_meio(q, m, r):
        k = min(int(q*2), len(t)-1)
        return Point(c[k]+n[k]*m*r), d[k]
    q = 14.
    while q < L-6:
        m = lado_rua[min(int(q*2), len(t)-1)]
        achou = False
        for z in np.arange(0, 9, 1.):
            p, _ = no_meio(q+z, m, MEIA+GUIA+.3)
            if faixa_verde.contains(p.buffer(.18)) and min((p.distance(x) for x in fixas), default=9) > 1.5:
                postes.append((p.x, p.y, math.atan2(*(-n[min(int((q+z)*2), len(t)-1)]*m)[::-1])))
                usados.append(q+z)
                achou = True
                break
        q += (z if achou else 0)+25
    # Chapéus-de-sol: as copas que o satélite mostra sobre a faixa ou a calçada.
    copas = [a[:4] for a in json.loads((RAIZ/"referencias/orla/copas.json").read_text())["copas"]]
    copas += [a[:4] for a in json.loads((RAIZ/"referencias/orla/copas-ponta.json").read_text())["copas"]]
    copas = sorted((a for a in copas if a[3] > .1 and linha.distance(Point(a[:2])) < 6.5), key=lambda a: -a[2])
    novas, saem = [], []
    por_ponto = {}
    for l in cidade:
        if l.startswith("tree") and "fixa:setecopas" in l:
            por_ponto[tuple(pontos(l)[0])] = l
    for x, y, r, _ in copas:
        p = Point(x, y)
        q = linha.project(p)
        k = min(int(q*2), len(t)-1)
        m = lado_rua[k]
        if (np.array([x, y])-c[k])@n[k]*m < -1 or perto_onibus(q, 8) or r < 1.9:
            continue
        alvo = None
        for z in (0, 1, -1, 2, -2, 3, -3):
            e, _ = no_meio(q+z, m, MEIA+GUIA+.45)
            if faixa_verde.contains(e.buffer(.3)) and all(abs(q+z-u) > 2.6 for u in usados):
                alvo = e
                break
        if alvo is None or any(alvo.distance(o) < 6 for o in novas):
            continue
        # A copa tinha sido levada para o gramado, quando a faixa não existia: ela volta para o lugar.
        vizinhas = [f for f in fixas if f.distance(alvo) < 6 and (f.x, f.y) in por_ponto]
        volta = [por_ponto[(f.x, f.y)] for f in vizinhas]
        if any(f.distance(alvo) < 3 for f in fixas if f not in vizinhas):
            continue
        saem += volta
        fixas = [f for f in fixas if f not in vizinhas]
        novas.append(alvo)
        por_ponto[(alvo.x, alvo.y)] = f"tree {4.2+1.1*r+rng.uniform(-.4, .5):.1f} 1 {alvo.x:.2f} {alvo.y:.2f} fixa:setecopas"
    arvores = [por_ponto[(p.x, p.y)] for p in novas]
    impede = unary_union([ocupado, rua.buffer(1.2), faixa_verde.buffer(-.02), *(abrigo.buffer(.8) for abrigo in abrigos)])
    prepare(impede)
    # Bancos na calçada, de costas para a faixa e de frente para a avenida.
    q = 22.
    while q < L-6:
        k = min(int(q*2), len(t)-1)
        m = lado_rua[k]
        p, e = no_meio(q, m, MEIA+GUIA+CANTEIRO+.75)
        base = LineString([(p.x-e[0]*1.1, p.y-e[1]*1.1), (p.x+e[0]*1.1, p.y+e[1]*1.1)]).buffer(.5)
        atras, _ = no_meio(q, m, MEIA+GUIA+.4)
        if folga[m][k] > 4.4 and faixa_verde.contains(atras) and not base.intersects(impede) \
           and not perto_onibus(q, 9) and all(abs(q-u) > 3 for u in passagens) and all(base.distance(f) > .6 for f in fixas):
            f = n[k]*m
            bancos.append((p.x, p.y, math.atan2(f[1], f[0])))
            q += rng.uniform(24, 38)
        else:
            q += 2
    # Arbustos baixos (pingo-de-ouro) em trechos da faixa; no resto, grama.
    for m, z in terra:
        a, b = sorted(linha.project(Point(p)) for p in z.exterior.coords)[::len(z.exterior.coords)-1]
        q = a+rng.uniform(0, 8)
        while q < b-2:
            tam = rng.uniform(3.5, 9)
            i, j = np.searchsorted(t, [q, min(b, q+tam)])
            j = min(j, len(t)-1)
            if j-i > 4:
                faixa_a = Polygon(np.r_[ao_lado(m, MEIA+GUIA+.12)[i:j+1], ao_lado(m, MEIA+GUIA+.72)[i:j+1][::-1]]).buffer(0)
                faixa_a = faixa_a.intersection(z.buffer(-.1)).buffer(-.12).buffer(.12)
                faixa_a = faixa_a.difference(unary_union([p.buffer(.45) for p in novas if p.distance(faixa_a) < 1] or [Point(0, 0)]))
                arbustos += [g.simplify(.02) for g in partes(faixa_a, .8)]
            q += tam+rng.uniform(7, 20)

    # Pintura. Linha amarela cheia perto das passagens e tracejada no resto; na praça, cheia, com blocos nas bordas.
    tintas = []

    def tira(a, b, r, meia, cor):
        """Retângulo comprido que acompanha a curva, de a até b, no afastamento r."""
        q = np.unique(np.r_[a, np.arange(math.ceil(a/2)*2, b, 2.), b])
        k = np.minimum((q*2).round().astype(int), len(t)-1)
        for i in range(len(q)-1):
            u, w = ((np.array(linha.interpolate(q[x]).coords[0]), n[k[x]]) for x in (i, i+1))
            tintas.append((cor, [u[0]+u[1]*(r-meia), u[0]+u[1]*(r+meia), w[0]+w[1]*(r+meia), w[0]+w[1]*(r-meia)]))
    sem_linha = juntar([[a, b] for a, b in cruza_rua]+[[q-1.9, q+1.9] for q in passagens], .5)
    cheias = juntar([[q-14, q+14] for q in passagens if min((abs(q-u) for u in passagens if u != q), default=99) > 30]+praca, 0)
    for a, b in tirar_vaos(sem_linha):
        q = a
        while q < b-.4:
            fim = next((y for x, y in cheias if x <= q < y), None)
            fim = min(b, fim) if fim else min(b, q+2.2)
            if fim-q > .3:
                tira(q, fim, 0, .06, "amarela")
            q = fim+1.4
    for q in passagens:
        for i in range(4):
            tira(q-1.2, q+1.2, (i-1.5)*.7, .17, "branca")
        for s in (1, -1):
            # Seta de quem acabou de passar pela faixa, na mão direita.
            if not 3 < q+s*5.5 < L-3 or any(a-1 < q+s*x < b+1 for a, b in sem_linha for x in (3.6, 5.5)):
                continue
            k = int((q+s*3.6)*2)
            o, f, l = c[k], d[k]*s, n[k]*s
            o = o+l*.7
            tintas.append(("branca", [o-l*.05, o+l*.05, o+f*1.2+l*.05, o+f*1.2-l*.05]))
            tintas.append(("branca", [o+f*1.2-l*.22, o+f*1.2+l*.22, o+f*1.8, o+f*1.8]))
    for a, b in praca:
        for k, q in enumerate(np.arange(a, b-.4, .45)):
            for m in (1, -1):
                tira(q, q+.45, m*(MEIA-.09), .09, "branca" if k % 2 else "vermelha")

    # Entre a guia nova e o gramado do jardim sobrava uma tira de concreto: ela vira grama.
    _, grama = orla.ler(DADOS/"grama.bin", False)
    perto = linha.buffer(MEIA+6)
    grama = orla.camadas([[i, j, 0, x] for i, j, _, x in grama if box(i*256, j*256, i*256+256, j*256+256).intersects(perto)])[0].intersection(perto)
    lajes = unary_union([LineString(p).buffer(GUIA/2, cap_style="flat") for _, p in guias])
    vao = unary_union([grama, lajes]).buffer(.62, join_style="mitre").buffer(-.62, join_style="mitre")
    vao = vao.difference(unary_union([grama.buffer(-.05), linha.buffer(MEIA+GUIA-.02, cap_style="flat"), faixa_verde.buffer(.05), rua, agua, ocupado]))
    vao = [z.simplify(.02) for z in sem_furos(vao.buffer(-.04).buffer(.04), .2)]

    # O terreno ainda tem a cor da ciclovia antiga onde a linha nova não passa: ali volta a calçada.
    sobra = camada[orla.CICLO].intersection(linha.buffer(MEIA+9))
    sobra = sobra.difference(unary_union([linha.buffer(MEIA-.05), outras.buffer(-.95), rua, orla.canais().buffer(-.8), faixa_verde]+vao))
    sobra = [z.simplify(.02) for z in sem_furos(sobra.buffer(-.04).buffer(.06), .1)]

    # As guias vermelhas do jardim dão lugar à de concreto onde encostam na ciclovia.
    jardim = DADOS/"jardim-orla.txt"
    borda = linha.buffer(MEIA+1.1, cap_style="flat")
    prepare(borda)
    texto = []
    for l in jardim.read_text(encoding="utf-8").splitlines():
        if l.startswith("guia "):
            a = l.split()
            g = LineString(np.array(a[3:], float).reshape(-1, 2))
            if g.intersects(borda):
                g = g.difference(borda)
                resto = [q for q in get_parts(g) if q.geom_type == "LineString" and q.length > .4]
                resto = get_parts(linemerge(MultiLineString(resto))) if resto else []
                texto += [f"guia {a[1]} {len(q.coords)} "+" ".join(f"{x:.2f} {y:.2f}" for x, y in q.coords) for q in resto]
                continue
        texto.append(l)
    jardim.write_text("\n".join(texto)+"\n", encoding="utf-8")

    nova = f"cycle {LARGURA} {len(linha.coords)} "+" ".join(f"{x:.2f} {y:.2f}" for x, y in linha.coords)+" orla"
    saem_antes = [l for l in saem if l not in set(afastadas)]
    arvores = [l for l in afastadas if l not in set(saem)]+arvores
    fora = set(tirar+saem+afastadas+lampadas)
    arquivo.write_text("\n".join([l for l in cidade if l not in fora]+[nova]+arvores+lampadas)+"\n", encoding="utf-8")

    def poli(p):
        return f"{len(p)} "+" ".join(f"{x:.2f} {y:.2f}" for x, y in p)
    with open(SAIDA, "w", encoding="utf-8") as f:
        f.write("# Gerado por ciclovia_orla.py. guia cor n x y...; relva, gramado e piso n x y...; canteiro planta n x y...; tinta cor n x y...; banco e luminaria x y frente\n")
        for cor, p in guias:
            f.write(f"guia {cor} {poli(p)}\n")
        for _, z in terra:
            f.write(f"relva {poli(z.exterior.coords[:-1])}\n")
        for nome, pedacos in (("gramado", vao), ("piso", sobra)):
            for z in pedacos:
                f.write(f"{nome} {poli(z.exterior.coords[:-1])}\n")
        for z in arbustos:
            f.write(f"canteiro forracao {poli(z.exterior.coords[:-1])}\n")
        for cor, p in tintas:
            f.write(f"tinta {cor} {len(p)} "+" ".join(f"{x:.3f} {y:.3f}" for x, y in p)+"\n")
        for nome, itens in (("banco", bancos), ("luminaria", postes)):
            for x, y, a in itens:
                f.write(f"{nome} {x:.2f} {y:.2f} {a:.3f}\n")
        f.write("".join(f"# tirada {l}\n" for l in tirar+movidas+saem_antes)+"".join(f"# posta {l}\n" for l in [nova]+arvores+lampadas))
    print(f"{L:.0f} m, {len(tirar)} trechos do mapa juntados, {sum(g.length for g in [LineString(p) for _, p in guias]):.0f} m de guia, "
          f"{sum(z.length/2 for _, z in terra):.0f} m de faixa de jardim, {len(arbustos)} conjuntos de arbustos, {len(passagens)} passagens, "
          f"{len(arvores)} chapéus-de-sol ({len(saem)} voltaram do gramado, {len(afastadas)} saíram de cima da pista), {len(bancos)} bancos, {len(postes)} postes ({len(lampadas)} da avenida saíram da pista), {len(tintas)} pinturas")


if __name__ == "__main__":
    main()
