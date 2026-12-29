#!/usr/bin/env python3
"""Refaz o jardim do Aquário e completa as árvores do calçadão da Ponta da Praia. Rode depois de jardim_orla.py.

Os caminhos vêm do OpenStreetMap e as copas de referencias/orla/copas-ponta.json (copas_orla.py). Como no resto da orla,
a posição e a planta dos canteiros, os bancos e a espécie das árvores são estimados. Acrescenta a dados/jardim-orla.txt
um trecho depois da linha MARCA, que é trocado a cada vez.
"""
import json
import math

import numpy as np
from shapely import from_geojson, prepare, to_geojson
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

import jardim_orla as orla
from eixo_orla import RAIZ, faixa, mundo
from jardim_orla import DADOS, partes

MARCA = "# jardim do Aquário e Ponta da Praia (jardim_aquario.py)"
S0, S1, FIM = 5412, 5972, 7500
RAIO_IEMANJA = 4.8
VERDES = (0x85984e, 0x74904c)
CHORINHO, CAXIAS, IEMANJA = Point(3270.1, 6269.8), Point(3262.6, 6220), Point(3197.31, 6012.04)


def faixa_reta(s0, s1, v0, v1):
    s = np.arange(s0, s1+1, 2.)
    a, b = np.c_[mundo(s, np.full(len(s), float(v0)))], np.c_[mundo(s, np.full(len(s), float(v1)))]
    return unary_union([Polygon([a[k], a[k+1], b[k+1], b[k]]).buffer(.02) for k in range(len(s)-1)])


def pisos_do_aquario():
    d = json.loads((RAIZ/"marcos_3d/aquario-municipal.json").read_text(encoding="utf-8"))
    g, (cx, cy) = math.radians(d["giro_graus"]), d["centro"]
    return unary_union([Polygon([(cx+x*math.cos(g)-y*math.sin(g), cy+x*math.sin(g)+y*math.cos(g)) for x, y in p["borda"]]) for p in d["pisos"]])


def main():
    rng = np.random.default_rng(1945)  # ano em que o Aquário abriu
    ass_t, terreno = orla.ler(DADOS/"terreno.bin", True)
    ass_g, grama = orla.ler(DADOS/"grama.bin", False)
    camada = orla.camadas([q for q in terreno if 2700 < q[0]*256+256 and q[0]*256 < 4400 and 5600 < q[1]*256+256 and q[1]*256 < 7700])
    relva = orla.camadas([[i, j, 0, t] for i, j, _, t in grama if 2700 < i*256+256 and 5600 < j*256+256 and j*256 < 6700])[0]
    ocupado = unary_union([Polygon(p) for p in json.load(open(RAIZ/"referencias/orla/ocupado.json"))["ponta"]])
    aquario = pisos_do_aquario()
    pistas = unary_union(orla.ciclovias())
    linhas, rodas = orla.caminhos_do_mapa(S0, S1, -78, 30)
    trilhas = unary_union([l.buffer(orla.MEIO_CAMINHO, cap_style="square") for l in linhas])

    # O contorno sai uma vez do chão original e fica guardado, para rodar de novo sem mudar o resultado.
    contorno = RAIZ/"referencias/orla/jardim-aquario.json"
    if not contorno.exists():
        # O jardim é o quarteirão entre as duas avenidas; do lado da praia, só a ponta junto ao Posto 7.
        janela = unary_union([faixa_reta(S0, S1, -80, 2), faixa_reta(orla.S1+1, 5486, 2, 30)])
        gramas = unary_union([camada.get(c, Polygon()) for c in VERDES]+[relva]).intersection(janela)
        dentro = gramas.buffer(2.6).buffer(-2.6)
        jardim = dentro.difference(unary_union([camada[orla.RUA], camada[orla.CICLO], camada[orla.AREIA], camada[orla.AGUA], pistas, aquario.buffer(.3)]))
        jardim = unary_union(partes(jardim.buffer(-.4).buffer(.4), 60))
        contorno.write_text(to_geojson(jardim), encoding="utf-8")
    jardim = from_geojson(contorno.read_text(encoding="utf-8"))
    # A roda do Chorinho aparece clara no satélite: é piso, não gramado.
    praca = [r for r in rodas if r.distance(CHORINHO) < 1]
    caminho = unary_union([trilhas, *praca, IEMANJA.buffer(RAIO_IEMANJA)]).intersection(jardim)
    verde = jardim.difference(caminho).buffer(-1.4).buffer(1.4)
    verde = unary_union(partes(verde, 14)).simplify(.05)
    concreto = jardim.difference(verde)
    prepare(jardim)
    orla.trocar_chao(terreno, grama, ass_t, ass_g, jardim, verde, Polygon(), concreto)

    # Árvores: as do gramado são trocadas pelas copas do satélite; no calçadão entram só as que faltam.
    saida, arquivo = DADOS/"jardim-orla.txt", DADOS/"cidade.txt"
    antes, _, meu = saida.read_text(encoding="utf-8").partition(MARCA)
    antigas = {l[2:] for l in meu.splitlines() if l.startswith("# tree")}
    mantidas, longe = [], []
    for l in arquivo.read_text(encoding="utf-8").splitlines():
        if l.startswith("tree"):
            a = l.split(None, 5)
            p = Point(float(a[3]), float(a[4]))
            if l in antigas or not a[-1].startswith("fixa:") and jardim.contains(p):
                continue
            longe.append((p.x, p.y))
        mantidas.append(l)
    longe += [tuple(map(float, l.split()[1:3])) for l in (DADOS/"mapa-ajustes.txt").read_text(encoding="utf-8").splitlines()
              if l.split() and l.split()[0] in ("viatura", "tenda", "policial")]
    longe = [q for q in longe if q[0] > 2700 and q[1] > 5600]
    livre = ocupado.buffer(1.4)
    prepare(livre)
    prepare(verde)
    calcada = faixa_reta(5486, FIM, 4, 24).difference(unary_union([camada[c].buffer(.6) for c in (orla.RUA, orla.CICLO, orla.AREIA, orla.AGUA)]+[pistas.buffer(.4)]))
    passeio = calcada.difference(ocupado.buffer(.9))
    prepare(passeio)
    novas, postas = [], []
    copas = sorted(json.load(open(RAIZ/"referencias/orla/copas-ponta.json"))["copas"], key=lambda q: -q[2])
    miolo = verde.buffer(-.9)
    for x, y, r, contraste, ndvi in copas:
        p = Point(x, y)
        no_jardim = jardim.contains(p)
        # No calçadão estreito a cor, de 8 m por ponto, mistura copa e piso: vale mais o contraste.
        if (contraste < .055 or ndvi < .2 if no_jardim else contraste < .15 or ndvi < .1 or r < 2.5) or p.distance(IEMANJA) < RAIO_IEMANJA+1 or p.distance(CHORINHO) < 13 or p.distance(CAXIAS) < 5:
            continue
        if no_jardim:
            q = nearest_points(miolo, p)[0]
            if q.distance(p) > 4.5:
                continue
            p = q
        else:
            # O calçadão tem poucos metros livres entre a ciclovia e a mureta: a copa vai para o ponto livre mais perto.
            q = nearest_points(passeio, p)[0]
            if q.distance(p) > 3.5:
                continue
            p = q
        especie = ("sete" if rng.random() < .94 else "figueira") if r > 2.9 else "palmeira" if rng.random() < .72 else "sete"
        folga = 2.4 if especie == "palmeira" else 3.4
        if not no_jardim:
            folga = 6
        if no_jardim and livre.contains(p) or any(math.dist((p.x, p.y), q) < folga for q in postas) or any(math.dist((p.x, p.y), q) < max(3, folga) for q in longe):
            continue
        h = 3.6+1.25*r+rng.uniform(-.4, .5) if r > 2.9 else 4.6+1.2*r+rng.uniform(-.7, 1.2)
        postas.append((p.x, p.y))
        novas.append((p.x, p.y, h, especie, not no_jardim, r))
    nomes = orla.especies()
    texto = [f"tree {h:.1f} 1 {x:.2f} {y:.2f} fixa:{nomes[e]}" for x, y, h, e, _, _ in novas]
    arquivo.write_text("\n".join(mantidas+texto)+"\n", encoding="utf-8")

    def sorteio():
        return np.c_[mundo(rng.uniform(S0, S1, 500), rng.uniform(-70, 0, 500))]
    centros = [r for r in rodas if r.distance(CHORINHO) > 1 and r.distance(CAXIAS) > 1]
    # Em proporção ao gramado, a mesma quantidade de canteiros do resto da orla.
    canteiros, usado = orla.por_canteiros(rng, verde, unary_union([ocupado, CAXIAS.buffer(3)]), novas, centros, sorteio, round(verde.area*930/147800))
    bancos = orla.por_bancos(rng, verde, concreto, ocupado, usado, postas+longe)
    guias = orla.por_guias(verde, Polygon(), Polygon())
    with open(saida, "w", encoding="utf-8") as f:
        f.write(antes+MARCA+"\n")
        orla.escrever(f, guias, canteiros, bancos)
        f.write("".join(f"# {l}\n" for l in texto))
    print(f"jardim do Aquário: {jardim.area:.0f} m2, gramado {verde.area:.0f}; {sum(not q[4] for q in novas)} árvores no jardim, "
          f"{sum(q[4] for q in novas)} no calçadão, {len(canteiros)} canteiros, {len(bancos)} bancos")


if __name__ == "__main__":
    main()
