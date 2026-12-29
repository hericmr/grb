#!/usr/bin/env python3
"""Refaz o jardim da orla de Santos: calçadão, caminhos, gramado, canteiros, bancos, árvores e coqueiros.

Entradas: dados/terreno.bin e dados/cidade.txt, traçado dos caminhos no OpenStreetMap (dados/osm/camadas.json.gz),
copas achadas no satélite por copas_orla.py (referencias/orla/copas.json) e áreas ocupadas por construções
(referencias/orla/ocupado.json). Saídas: dados/terreno.bin, dados/grama.bin, dados/cidade.txt e dados/jardim-orla.txt.

O traçado dos caminhos vem do mapa e foi conferido no satélite. A posição, a forma e a espécie dos canteiros são
estimadas: a Prefeitura conta cerca de 920, mas a imagem de 2 m não mostra cada um. Rodar de novo refaz tudo.
"""
import collections
import gzip
import json
import math
import struct

import numpy as np
from shapely import constrained_delaunay_triangles, contains_xy, get_parts, prepare
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

from eixo_orla import EX, EY, LAT, LON, RAIZ, faixa, mundo

DADOS = RAIZ/"dados"
S0, S1 = 532, 5440
RUA, AREIA, AGUA, CICLO = 0x646266, 0xe2c69d, 0x418c93, 0xb85f42
CHAO, MOSAICO, CONCRETO = 0xcdbda7, 0xe5dfca, 0xd3ccc0
CINE, BANDEIRAS, SAPO = Point(1021.38, 4418.30), Point(725.55, 4315.41), Point(2750.59, 5480.5)
COBERTAS = {("1565.3", "4641.0"): "pergolado", ("1618.46", "4664.76"): "pergolado", ("1913.68", "4823.84"): "quiosque",
            ("1972.33", "4865.36"): "quiosque", ("2007.72", "4886.63"): "quiosque"}
LARGURA_CALCADAO, MEIO_CAMINHO = 5., 1.55


def ler(arquivo, com_cor):
    b, o, h = arquivo.read_bytes(), 4, "<hhII" if com_cor else "<hhI"
    t, r = struct.calcsize(h), []
    while o < len(b):
        q = struct.unpack_from(h, b, o)
        o += t
        r.append([q[0], q[1], q[2] if com_cor else 0, np.frombuffer(b, "<u2", q[-1]*6, o).reshape(-1, 3, 2)])
        o += q[-1]*12
    return b[:4], r


def gravar(arquivo, assinatura, setores, com_cor):
    s = assinatura
    for i, j, cor, t in setores:
        if len(t):
            s += (struct.pack("<hhII", i, j, cor, len(t)) if com_cor else struct.pack("<hhI", i, j, len(t)))+t.astype("<u2").tobytes()
    arquivo.write_bytes(s)


def partes(g, menor=0.):
    return [p for p in get_parts(g) if p.geom_type == "Polygon" and p.area > menor]


def malha(g, i, j):
    """Triângulos do recorte de g no setor (i, j), em 1/128 m."""
    r = []
    for p in partes(g.intersection(box(i*256, j*256, i*256+256, j*256+256)), .02):
        for t in constrained_delaunay_triangles(p).geoms:
            r.append(np.array(t.exterior.coords[:3])-(i*256, j*256))
    return np.clip(np.round(np.array(r).reshape(-1, 3, 2)*128), 0, 32768).astype("<u2")


def suave(pontos, voltas=2):
    """Arredonda as quinas de uma linha do mapa (Chaikin), sem mexer nas pontas."""
    p = np.array(pontos)
    fechada = np.allclose(p[0], p[-1])
    for _ in range(voltas):
        a, b = p[:-1], p[1:]
        q = np.stack([a*.75+b*.25, a*.25+b*.75], 1).reshape(-1, 2)
        p = np.r_[q, q[:1]] if fechada else np.r_[p[:1], q[1:-1], p[-1:]]
    return p


def caminhos_do_mapa(s0=S0, s1=S1, v0=4, v1=100):
    linhas, rodas = [], []
    for e in json.load(gzip.open(DADOS/"osm/camadas.json.gz"))["elements"]:
        g, t = e.get("geometry"), e.get("tags", {})
        if not g or t.get("highway") not in ("footway", "path", "pedestrian") or t.get("footway") in ("crossing", "sidewalk"):
            continue
        p = np.array([((q["lon"]-LON)*EX, -(q["lat"]-LAT)*EY) for q in g])
        f = faixa(p)
        if len(p) < 2 or f[:, 0].max() < s0-20 or f[:, 0].min() > s1+20 or f[:, 1].max() < v0 or f[:, 1].min() > v1:
            continue
        if np.abs(np.c_[mundo(f[:, 0], f[:, 1])]-p).max() > 12:
            continue
        # Losangos e trapézios do mapa são retos também no satélite; só as curvas são suavizadas.
        d = np.diff(p, axis=0)
        giro = np.abs((np.diff(np.arctan2(d[:, 1], d[:, 0]))+math.pi) % (2*math.pi)-math.pi)
        curva = suave(p) if len(p) > 4 and np.median(giro) < math.radians(50) and np.median(giro) > math.radians(4) else p
        linhas.append(LineString(curva))
        if np.allclose(p[0], p[-1]) and 60 < Polygon(p).area < 2300:
            rodas.append(Polygon(curva))
    return linhas, rodas


def canais():
    r = [((1942.6, 4773), (1892.13, 4839.27)), ((3171.46, 5857.06), (3117.89, 5900.99))]
    for l in (DADOS/"canais.txt").read_text().splitlines():
        a = l.split()
        if len(a) >= 6 and float(a[3]) > 3900 or len(a) >= 6 and float(a[5]) > 3900:
            r.append(((float(a[2]), float(a[3])), (float(a[4]), float(a[5]))))
    return unary_union([LineString(q).buffer(3.95, cap_style="flat") for q in r])


def monumentos():
    """Pisos próprios dos monumentos (ficam sem gramado nem guia) e o espaço que cada um ocupa."""
    import re
    codigo = (RAIZ/"marcos_gerados.h").read_text(encoding="utf-8")
    pisos, espaco = [], []
    for slug, base, tem_piso in (("vicente-de-carvalho", "vicente_piso", 1), ("santos-dumont", "dumont_piso", 1), ("relogio-de-sol", "relogio_piso", 1),
                                 ("o-pneu-furou", "pneu_piso", 1), ("leoes-do-gonzaga", "leoes_piso", 1), ("saturnino-de-brito", "saturnino_cerca", 0),
                                 ("martins-fontes", "martins_cerca", 0), ("almirante-tamandare", "tamandare_cerca", 0), ("os-imigrantes", "os_imigrantes", 0),
                                 ("cristovao-colombo", "colombo_conjunto", 0), ("joao-otavio-dos-santos", "joao_otavio", 0)):
        m = re.search(r'\{"'+slug+r'","[^"]*",\{(-?[\d.]+),(-?[\d.]+)\},(-?[\d.]+)', codigo)
        d = json.load(open(RAIZ/f"marcos_3d/malhas/{base}.json"))
        v = np.array(d["v"], float).reshape(-1, 3)[:, :2]/1000
        g = math.radians(float(m[3]))
        w = np.c_[v[:, 0]*math.cos(g)-v[:, 1]*math.sin(g)+float(m[1]), v[:, 0]*math.sin(g)+v[:, 1]*math.cos(g)+float(m[2])]
        f = w[np.array(d["f"], int).reshape(-1, 3)]
        chao = unary_union([Polygon(q).buffer(.01) for q in f if Polygon(q).area > 1e-5])
        espaco.append(chao.convex_hull if base != "leoes_piso" else chao)
        if tem_piso:
            pisos.append(chao.buffer(1).buffer(-.6))
    return unary_union(pisos), unary_union(espaco)


def ciclovias():
    """O jogo pinta a ciclovia sobre a linha do mapa, com 1,4 m para cada lado: a guia fica fora dela."""
    pistas = []
    for l in open(DADOS/"cidade.txt", encoding="utf-8"):
        if l.startswith("cycle"):
            a = l.split()
            p = np.array(a[3:3+2*int(a[2])], float).reshape(-1, 2)
            pistas.append(LineString(p).buffer(max(1.15, float(a[1])*.62)+.1))
    return pistas


def bolha(rng, tipo, area):
    """Contorno de canteiro centrado na origem, com a área pedida."""
    if tipo == "roda":
        g = Point(0, 0).buffer(1)
    elif tipo == "rim":
        l = LineString([(math.cos(a)*1.5, math.sin(a)*1.5) for a in np.linspace(.5, 2.6, 14)])
        g = l.buffer(.55)
    elif tipo == "trevo":
        g = unary_union([LineString([(0, 0), (math.cos(a+k)*1.6, math.sin(a+k)*1.6)]).buffer(.5)
                         for a, k in zip((0, 2.1, 4.2), rng.uniform(-.25, .25, 3))]).buffer(.35).buffer(-.35)
    elif tipo == "gota":
        g = unary_union([Point(0, 0).buffer(1), Point(1.5, .15).buffer(.5)]).convex_hull
    else:
        g = LineString([(x, .45*math.sin(x*1.3)) for x in np.linspace(-2.6, 2.6, 16)]).buffer(.6)
    g = translate(g, -g.centroid.x, -g.centroid.y)
    k = math.sqrt(area/g.area)
    return scale(g, k, k, origin=(0, 0))


def por_canteiros(rng, verde, ocupado, novas, rodas, sorteio, total):
    # Canteiros. Perto de um milhar, quase todos à beira dos caminhos, com alguns no meio do gramado.
    canteiros, usado = [], []
    livre = verde.buffer(-.55).difference(unary_union([ocupado.buffer(1.2), SAPO.buffer(15)]))
    prepare(livre)
    troncos = unary_union([Point(x, y).buffer(1.1) for x, y, h, e, a, r in novas if not a and e != "palmeira"] or [Point(0, 0)])
    prepare(troncos)
    from shapely import STRtree

    def cabe(g, folga=1.1):
        return livre.contains(g) and not troncos.intersects(g) and all(g.distance(u) > folga for u in usado if abs(u.centroid.x-g.centroid.x)+abs(u.centroid.y-g.centroid.y) < 40)

    def por(g, tipo):
        g = Polygon(g.simplify(.06).exterior)
        usado.append(g)
        canteiros.append((tipo, g))
    # Rodas do traçado: cerca viva de pingo-de-ouro e dracenas no meio, como na foto do Saturnino de Brito.
    for roda in rodas:
        c = roda.centroid
        raio = min(3.6, math.sqrt(roda.area/math.pi)-MEIO_CAMINHO-1.6)
        # O Saturnino de Brito já tem a cerca viva e as flores no próprio modelo.
        if raio < 1.6 or c.distance(Point(-719.7, 4121.8)) < 8 or c.distance(SAPO) < 25 or c.distance(BANDEIRAS) < 40:
            continue
        fora_, meio = c.buffer(raio), c.buffer(raio-.75)
        alvo = ocupado.intersection(fora_)
        if not verde.buffer(-.2).contains(fora_) or alvo.area > 9:
            continue
        if alvo.area > .2:
            meio = meio.difference(alvo.buffer(.5))
        usado.append(fora_)
        canteiros.append(("anel", fora_))
        for g in partes(meio, .5):
            canteiros.append(("dracena", Polygon(g.exterior)))
    # O satélite indica onde a folhagem é mais avermelhada: esses pontos vêm primeiro.
    rubor = np.load(RAIZ/"referencias/orla/rubor.npy").astype(float)

    def vermelho(p):
        s, v = faixa((p.x, p.y))[0]
        l, c = int((v+14)/2), int((s-520)/2)
        return rubor[l, c] if 0 <= l < rubor.shape[0] and 0 <= c < rubor.shape[1] else -99
    especies = ["dracena", "lirio", "pingo", "biri", "agapanto", "coleus", "margarida", "crino"]
    pesos = np.array([.22, .2, .13, .11, .09, .13, .06, .06])
    beira = verde.buffer(-1).boundary
    comprimento = beira.length
    candidatos = [beira.interpolate(rng.uniform(0, comprimento)) for _ in range(5200)]
    x0, y0, x1, y1 = verde.bounds
    meio = [Point(*q) for q in sorteio()]
    candidatos = [(vermelho(p)+rng.normal(0, 45), p, True) for p in candidatos]+[(vermelho(p)+rng.normal(-25, 45), p, False) for p in meio if verde.contains(p)]
    candidatos.sort(key=lambda q: -q[0])
    # Vizinhos no mesmo gramado repetem a planta, para as cores formarem conjuntos.
    escolha = {}
    for _, p, na_beira in candidatos:
        if len(canteiros) >= total:
            break
        tipo = rng.choice(["fita", "rim", "trevo", "gota", "roda"], p=[.36, .24, .14, .16, .10] if na_beira else [.1, .3, .3, .15, .15])
        tam = float(rng.uniform(9, 34)) if tipo in ("fita", "rim") else float(rng.uniform(5, 18))
        g = bolha(rng, tipo, tam)
        if na_beira:
            d = beira.project(p)
            a, b = beira.interpolate(max(0, d-.5)), beira.interpolate(d+.5)
            ang = math.degrees(math.atan2(b.y-a.y, b.x-a.x))
            g = rotate(g, ang+(180 if rng.random() < .5 else 0), origin=(0, 0))
            alt = min(g.bounds[3]-g.bounds[1], g.bounds[2]-g.bounds[0])/2
            n = np.array([-(b.y-a.y), b.x-a.x])
            n = n/(np.hypot(*n)+1e-9)
            tentativas = [translate(g, p.x+n[0]*k*(alt+.2), p.y+n[1]*k*(alt+.2)) for k in (1, -1)]
        else:
            g = rotate(g, rng.uniform(0, 360), origin=(0, 0))
            tentativas = [translate(g, p.x, p.y)]
        for t in tentativas:
            if cabe(t, 1.1 if na_beira else 3):
                bloco = tuple((np.array([t.centroid.x, t.centroid.y])//42).astype(int))
                e = escolha.setdefault(bloco, rng.choice(especies, 2, replace=False, p=pesos))
                por(t, str(e[int(rng.random() < .35)]))
                break
    return canteiros, usado


def por_bancos(rng, verde, caminho, ocupado, usado, longe):
    # Bancos voltados para o caminho, com a base de concreto encostada na guia.
    bancos = []
    flores = unary_union(usado)
    prepare(flores)
    borda = verde.buffer(-.75).boundary
    alvo_banco = caminho.buffer(1.6)
    prepare(alvo_banco)
    for l in get_parts(borda):
        d = float(rng.uniform(4, 20))
        while d < l.length-3:
            a, p, b = l.interpolate(d-1.1), l.interpolate(d), l.interpolate(d+1.1)
            d += float(rng.uniform(24, 40))
            u = np.array([b.x-a.x, b.y-a.y])
            if np.hypot(*u) < 2.12 or not alvo_banco.contains(p):
                continue
            u /= np.hypot(*u)
            frente = nearest_points(caminho, p)[0]
            f = np.array([frente.x-p.x, frente.y-p.y])
            n = np.array([-u[1], u[0]])
            n = n if n@f > 0 else -n
            pe = LineString([a, b]).buffer(.75)
            if flores.intersects(pe) or ocupado.distance(p) < 2 or any((p.x-x)**2+(p.y-y)**2 < 81 for x, y, _ in bancos) \
               or any((p.x-x)**2+(p.y-y)**2 < 1.7**2 for x, y in longe):
                continue
            bancos.append((p.x, p.y, math.atan2(n[1], n[0])))
    return bancos


def por_guias(verde, zona_clara, fora):
    # Guias vermelhas entre o gramado e os caminhos; claras junto ao mosaico.
    guias = []
    for g in partes(verde):
        for anel in (g.exterior, *g.interiors):
            vermelha = anel.simplify(.05).difference(unary_union([zona_clara, fora]))
            for cor, trecho in (("v", vermelha), ("c", anel.simplify(.05).intersection(zona_clara))):
                if trecho.geom_type != "LineString":
                    trecho = [q for q in get_parts(trecho) if q.geom_type == "LineString"]
                    from shapely.ops import linemerge
                    trecho = linemerge(MultiLineString(trecho)) if trecho else LineString()
                for q in get_parts(trecho):
                    if q.length > .4:
                        guias.append((cor, np.array(q.coords)))
    return guias


def camadas(setores):
    camada = collections.defaultdict(list)
    for i, j, cor, t in setores:
        w = t/128.+(i*256, j*256)
        a, b = w[:, 1]-w[:, 0], w[:, 2]-w[:, 0]
        area = np.abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0])/2
        camada[cor].extend(Polygon(q) for q in w[area > 1e-4])
    return {c: unary_union(v).buffer(.01) for c, v in camada.items()}


def trocar_chao(terreno, grama, ass_t, ass_g, area, verde, calcadao, concreto):
    """Retira o que havia na área e põe gramado, mosaico e concreto."""
    quadros = {(i, j) for i, j, _, _ in terreno if box(i*256, j*256, i*256+256, j*256+256).intersects(area)}
    novo = []
    for i, j, cor, t in terreno:
        if (i, j) in quadros:
            w = t/128.+(i*256, j*256)
            toca = np.array([area.intersects(Polygon(q)) for q in w]) if len(w) else np.zeros(0, bool)
            if cor != AGUA and toca.any():
                sobra = unary_union([Polygon(q).buffer(0) for q in w[toca]]).difference(area)
                t = np.concatenate([t[~toca], malha(sobra, i, j)])
        novo.append([i, j, cor, t])
    for i, j in sorted(quadros):
        for cor, g in ((CHAO, verde), (MOSAICO, calcadao), (CONCRETO, concreto)):
            novo.append([i, j, cor, malha(g, i, j)])
    # Um registro por cor e setor.
    junto = collections.OrderedDict()
    for i, j, cor, t in novo:
        junto.setdefault((i, j, cor), []).append(t)
    chaves = sorted(junto, key=lambda k: k[:2])
    gravar(DADOS/"terreno.bin", ass_t, [[*k, np.concatenate(junto[k])] for k in chaves], True)
    relva = collections.OrderedDict()
    for i, j, _, t in grama:
        if (i, j) in quadros and len(t):
            c = (t/128.+(i*256, j*256)).mean(1)
            w = t/128.+(i*256, j*256)
            toca = np.array([area.intersects(Polygon(q)) for q in w])
            sobra = unary_union([Polygon(q).buffer(0) for q in w[toca]]).difference(area.buffer(.05)) if toca.any() else Polygon()
            t = np.concatenate([t[~toca], malha(unary_union(partes(sobra, 3)), i, j)])
        relva.setdefault((i, j), []).append(t)
    for i, j in quadros:
        relva.setdefault((i, j), []).append(malha(verde, i, j))
    gravar(DADOS/"grama.bin", ass_g, [[*k, 0, np.concatenate(v)] for k, v in relva.items()], False)


def especies():
    nomes = {"palmeira": "palmeira", "sete": "sete-copas", "figueira": "figueira"}
    import re
    fonte = (RAIZ/"arvores.h").read_text(encoding="utf-8")
    for k, c in (("palmeira", "PALMEIRA"), ("sete", "SETE"), ("figueira", "FIGUEIRA")):
        nomes[k] = re.search(r"\b"+c+r'\s*=\s*"([^"]+)"', fonte)[1]
    return nomes


def escrever(f, guias, canteiros, bancos):
    for cor, p in guias:
        f.write(f"guia {cor} {len(p)} "+" ".join(f"{a:.2f} {b:.2f}" for a, b in p)+"\n")
    for tipo, g in canteiros:
        p = np.array(g.exterior.coords[:-1])
        f.write(f"canteiro {tipo} {len(p)} "+" ".join(f"{a:.2f} {b:.2f}" for a, b in p)+"\n")
    for x, y, a in bancos:
        f.write(f"banco {x:.2f} {y:.2f} {a:.3f}\n")


def main():
    rng = np.random.default_rng(1914)  # ano do plano de Saturnino de Brito
    ass_t, terreno = ler(DADOS/"terreno.bin", True)
    ass_g, grama = ler(DADOS/"grama.bin", False)
    perto = [q for q in terreno if -5*256 <= q[0]*256 <= 3400 and 4000-256 < q[1]*256 < 6200]
    camada = camadas(perto)
    vaos = canais()

    # Limite do lado da avenida: a borda da ciclovia ou, onde ela falta, da pista principal.
    eixo_s = np.arange(S0, S1+1, 2.)
    lado = []
    testes = np.arange(-6, 32, .25)
    for s in eixo_s:
        x, y = mundo(np.full(len(testes), s), testes)
        c = testes[contains_xy(camada[CICLO], x, y)]
        r = testes[contains_xy(camada[RUA], x, y) & (testes < 14)]
        lado.append((c.max()+.3) if len(c) else (r.max()+4) if len(r) else np.nan)
    lado = np.array(lado)
    ok = ~np.isnan(lado)
    lado = np.interp(eixo_s, eixo_s[ok], lado[ok])
    from scipy.ndimage import median_filter
    lado = np.where(np.abs(lado-median_filter(lado, 31)) > 2.5, median_filter(lado, 31), lado)
    dentro = np.c_[mundo(eixo_s, lado)]
    fora = np.c_[mundo(eixo_s, np.full(len(eixo_s), 100.))]
    # Na curva da Ponta da Praia a faixa larga cruzaria a si mesma: monta por pedaços.
    faixa_jardim = unary_union([Polygon([dentro[k], dentro[k+1], fora[k+1], fora[k]]).buffer(.02) for k in range(len(eixo_s)-1)])

    ocupado = unary_union([Polygon(p) for p in json.load(open(RAIZ/"referencias/orla/ocupado.json"))["areas"]])
    fica = unary_union([BANDEIRAS.buffer(37), vaos])
    jardim = faixa_jardim.difference(unary_union([camada[AREIA], camada[AGUA], fica, camada[CICLO]]))
    jardim = unary_union([p for p in partes(jardim.buffer(-.3).buffer(.3), 150)])
    servico = camada[RUA].intersection(jardim)
    calcadao = jardim.intersection(camada[AREIA].buffer(LARGURA_CALCADAO)).buffer(-.6).buffer(.6)
    linhas, rodas = caminhos_do_mapa()
    trilhas = unary_union([l.buffer(MEIO_CAMINHO, cap_style="square") for l in linhas]).intersection(jardim)
    pisos_marcos, espaco_marcos = monumentos()
    pistas = ciclovias()
    ocupado = unary_union([ocupado, espaco_marcos])
    casas = [p for p in partes(ocupado.intersection(jardim)) if p.area > 45 and p.distance(vaos) > 1 and not p.intersects(espaco_marcos) and p.distance(CINE) > 40 and p.distance(SAPO) > 30]
    patios = []
    rede = unary_union([trilhas, calcadao, servico])
    for c in casas:
        a, b = nearest_points(c, rede.difference(c.buffer(1)))
        patios += [c.minimum_rotated_rectangle.buffer(2.4, join_style="mitre"), LineString([c.centroid, b]).buffer(1.8)]
    # Pátios que o satélite mostra claros e sem grama, e praças redondas pavimentadas.
    piso = np.unpackbits(np.load(RAIZ/"referencias/orla/piso.npy"), axis=1).astype(bool)
    quadras = [Polygon(np.c_[mundo([520+c, 521.05+c, 521.05+c, 520+c], [l-14, l-14, l-12.95, l-12.95])]) for l, c in zip(*np.nonzero(piso)) if 532 < 520+c < S1]
    claros = unary_union(quadras).buffer(1.5).buffer(-2.7).buffer(1.6).simplify(.6)
    claros = [p for p in partes(claros.intersection(jardim.buffer(-1.5)), 60) if p.area > 170 or p.distance(calcadao) > 6]
    indice = np.load(RAIZ/"referencias/orla/verde.npy")
    pracas = []
    for roda in rodas:
        s, v = faixa((roda.centroid.x, roda.centroid.y))[0]
        l, c = int((v+14)/2), int((s-520)/2)
        if 0 <= l < indice.shape[0] and 0 <= c < indice.shape[1] and indice[l, c] < 22 or roda.intersects(camada[AGUA].difference(vaos)):
            pracas.append(roda)
    print(len(claros), "pátios,", len(pracas), "praças pavimentadas", [int(faixa((r.centroid.x, r.centroid.y))[0][0]) for r in pracas])
    trilhas = unary_union([trilhas, servico.buffer(.05), *patios, *claros, *pracas, *pistas, pisos_marcos]).intersection(jardim)
    verde = jardim.difference(unary_union([calcadao, trilhas]))
    verde = verde.buffer(-1.4).buffer(1.4)  # quinas redondas nos encontros, como nas fotos
    verde = unary_union(partes(verde, 14)).simplify(.05)
    # O jardim do Cine Arte segue uma vista aérea da pessoa e fica como está.
    cine = CINE.buffer(62)
    xs = [mundo(s, v) for s, v in ((2693, 0), (2693, 95), (2800, 95), (2800, 0))]
    recorte_cine = cine.intersection(jardim).intersection(Polygon([(float(a), float(b)) for a, b in xs]))
    concreto = jardim.difference(unary_union([verde, calcadao])).difference(recorte_cine)
    calcadao, verde = calcadao.difference(recorte_cine), verde.difference(recorte_cine)
    area = jardim.difference(recorte_cine)
    prepare(area)

    trocar_chao(terreno, grama, ass_t, ass_g, area, verde, calcadao, concreto)

    # Árvores do satélite.
    copas = np.array(json.load(open(RAIZ/"referencias/orla/copas.json"))["copas"])
    arquivo = DADOS/"cidade.txt"
    linhas_cidade = arquivo.read_text(encoding="utf-8").splitlines()
    saida = DADOS/"jardim-orla.txt"
    antigas = {l[2:] for l in saida.read_text().splitlines() if l.startswith("# tree")} if saida.exists() else set()
    sv = faixa(copas[:, :2])
    amplo = unary_union([area, recorte_cine])
    troca = unary_union([area, amplo.buffer(34).intersection(camada[AREIA])]).difference(cine)
    prepare(troca)
    fixas, mantidas = [], []
    # O mapa marca como prédios três quiosques e duas coberturas abertas. Saem de cidade.txt e viram modelos baixos.
    cobertas = [l for l in (saida.read_text().splitlines() if saida.exists() else []) if l.startswith("coberta ")]
    for l in linhas_cidade:
        if l.startswith("house"):
            a = l.split()
            tipo = COBERTAS.get((a[3], a[4]))
            if tipo:
                nova = f"coberta {tipo} {a[2]} "+" ".join(a[3:3+2*int(a[2])])
                if nova not in cobertas:
                    cobertas.append(nova)
                continue
        if l.startswith("tree"):
            if l in antigas:
                continue
            a = l.split(None, 5)
            p = Point(float(a[3]), float(a[4]))
            if a[-1].startswith("fixa:"):
                fixas.append((p.x, p.y))
            elif troca.contains(p) and 4000 < p.y:
                continue
        mantidas.append(l)
    itens = [tuple(map(float, l.split()[1:3])) for l in (DADOS/"mapa-ajustes.txt").read_text(encoding="utf-8").splitlines()
             if l.split() and l.split()[0] in ("viatura", "tenda", "policial")]
    longe_de = fixas+itens
    piso_livre = ocupado.buffer(1.6)
    prepare(piso_livre)
    prepare(verde)
    areia = camada[AREIA].buffer(-1.5)
    prepare(areia)
    postas, novas = [], []
    limite_areia = amplo.buffer(34)
    prepare(limite_areia)
    coqueiros = [(x, y, 2., c, 0, q) for x, y, c, q in json.load(open(RAIZ/"referencias/orla/copas.json"))["coqueiros"]]
    borda = calcadao.buffer(2)
    prepare(borda)
    todas = sorted(copas.tolist(), key=lambda q: -q[2])+coqueiros
    for x, y, r, contraste, ndvi, repete in todas:
        s, v = faixa((x, y))[0]
        p = Point(x, y)
        if not S0-5 < s < S1+5 or p.distance(cine) == 0 or p.distance(BANDEIRAS) < 40 or p.distance(SAPO) < 17:
            continue
        na_areia = areia.contains(p) and limite_areia.contains(p)
        if na_areia:
            if ndvi or v < 25 or p.distance(calcadao) > 26:
                continue
            especie, h = "palmeira", 7+rng.uniform(-1.4, 1.6)
        elif ndvi and v > -4 and (amplo.contains(p) or v < 14):
            if contraste < .055 or ndvi < .2:
                continue
            if not verde.contains(p) or verde.boundary.distance(p) < .7:
                q = nearest_points(verde.buffer(-.9), p)[0]
                if q.distance(p) > (4.5 if v > 14 else 9):
                    continue
                p = q
            grande = r > 2.9
            if grande:
                especie, h = ("sete" if rng.random() < .94 else "figueira"), 3.6+1.25*r+rng.uniform(-.4, .5)
            else:
                especie, h = ("palmeira" if rng.random() < .72 else "sete"), 4.6+1.2*r+rng.uniform(-.7, 1.2)
        else:
            continue
        if piso_livre.contains(p) or vaos.distance(p) < 1.2:
            continue
        folga = 2.3 if na_areia else 2.4 if especie == "palmeira" else 3.4
        if any((p.x-a)**2+(p.y-b)**2 < folga**2 for a, b in postas) or any((p.x-a)**2+(p.y-b)**2 < 9 for a, b in longe_de):
            continue
        postas.append((p.x, p.y))
        novas.append((p.x, p.y, h, especie, na_areia, r))
        # Nas fotos, boa parte das palmeiras do jardim cresce em touceiras.
        if especie == "palmeira" and not na_areia and rng.random() < .45:
            for k in range(int(rng.integers(1, 4))):
                a = rng.uniform(0, 2*math.pi)
                q = Point(p.x+1.5*math.cos(a), p.y+1.5*math.sin(a))
                if verde.contains(q) and verde.boundary.distance(q) > .7 and not piso_livre.contains(q) \
                   and all((q.x-b)**2+(q.y-c)**2 > 1.1**2 for b, c in postas):
                    postas.append((q.x, q.y))
                    novas.append((q.x, q.y, h*rng.uniform(.6, .9), especie, False, r))
    nomes = especies()
    texto = [f"tree {h:.1f} 1 {x:.2f} {y:.2f} fixa:{nomes[e]}" for x, y, h, e, _, _ in novas]
    arquivo.write_text("\n".join(mantidas+texto)+"\n", encoding="utf-8")

    canteiros, usado = por_canteiros(rng, verde, ocupado, novas, rodas, lambda: np.c_[mundo(rng.uniform(S0, S1, 1500), rng.uniform(14, 60, 1500))], 930)
    bancos = por_bancos(rng, verde, concreto.difference(servico.buffer(3)), ocupado, usado, postas+longe_de)
    guias = por_guias(verde, calcadao.buffer(.35), recorte_cine.buffer(.3))
    with open(saida, "w", encoding="utf-8") as f:
        f.write("# Gerado por jardim_orla.py. guia cor n x y...; canteiro planta n x y...; banco x y frente\n")
        escrever(f, guias, canteiros, bancos)
        f.write("".join(c+"\n" for c in cobertas))
        f.write("".join(f"# {l}\n" for l in texto))
    conta = collections.Counter((e, a) for *_, e, a, _ in novas)
    print(f"jardim {area.area:.0f} m2, gramado {verde.area:.0f}, calçadão {calcadao.area:.0f}, caminhos {concreto.area:.0f}")
    print(f"{len(novas)} árvores {dict(conta)}, {len(canteiros)} canteiros, {len(bancos)} bancos, {sum(len(p) for _, p in guias)} pontos de guia")


if __name__ == "__main__":
    main()
