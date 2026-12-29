"""Gera o grafo local de trânsito. Dados © colaboradores do OpenStreetMap, ODbL 1.0."""
import gzip
import json
import math
import struct
from pathlib import Path

dados = Path(__file__).resolve().parent / 'dados'
with gzip.open(dados/'osm/camadas.json.gz') as f:
    vias = json.load(f)['elements']

# Velocidades de jogo em m/s. Nós compartilhados preservam os cruzamentos.
ritmo = dict(primary=14, secondary=12, tertiary=10, residential=8,
             unclassified=8, living_street=5, primary_link=8,
             secondary_link=8, tertiary_link=7)
ids, pontos, arcos, faixas = {}, [], [], []


def ponto(p):
    return ((p['lon']+46.340332)*8960*.545/.048065,
            (-23.931034-p['lat'])*11520*.545/.056473)


def no(chave, p):
    if chave not in ids:
        ids[chave] = len(pontos)
        pontos.append(p)
    return ids[chave]


for via in vias:
    t = via['tags']
    tipo = t.get('highway')
    if tipo not in ritmo or t.get('access') in ('private', 'no') or t.get('motor_vehicle') == 'no':
        continue
    sentido = t.get('oneway', 'yes' if t.get('junction') == 'roundabout' else 'no')
    dupla = sentido not in ('yes', '1', 'true', '-1')
    trilha = list(zip(via['nodes'], map(ponto, via['geometry'])))
    if sentido == '-1':
        trilha.reverse()
    for (ka, a), (kb, b) in zip(trilha, trilha[1:]):
        if any(not (-20480 < x < 5120 and -3584 < y < 13312) for x, y in (a, b)):
            continue
        i, j = no(ka, a), no(kb, b)
        if i == j or math.dist(a, b) < .05:
            continue
        # Na orla a faixa da direita também recebe ônibus.
        faixa = 140 if dupla else -215 if t.get('lanes') in ('3', '4') else 0
        arcos.append((i, j, ritmo[tipo], faixa))
        if dupla:
            arcos.append((j, i, ritmo[tipo], faixa))

for via in vias:
    t = via['tags']
    if t.get('footway') != 'crossing' or t.get('crossing') == 'bridge':
        continue
    a, b = ponto(via['geometry'][0]), ponto(via['geometry'][-1])
    if 5 < math.dist(a, b) < 26 and any(n in ids for n in via['nodes']):
        faixas.append((*a, *b, int(t.get('crossing') == 'traffic_signals')))

with (dados/'fluxo.bin').open('wb') as f:
    f.write(struct.pack('<III', len(pontos), len(arcos), len(faixas)))
    for p in pontos:
        f.write(struct.pack('<ff', *p))
    for arco in arcos:
        f.write(struct.pack('<IIhh', *arco))
    for faixa in faixas:
        f.write(struct.pack('<ffffI', *faixa))
print(len(pontos), 'nós,', len(arcos), 'trechos orientados,', len(faixas), 'travessias')
