"""Procura quadros de vídeo do Santos3D-Coletor voltados para um prédio do mapa."""
import argparse
import csv
import json
from math import atan2,degrees,hypot
from pathlib import Path
import cv2
from gerar_estuario import fachada

def candidatos(csv_path,x,y):
    melhores={}
    with csv_path.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            try:
                px,py,az,inc,erro,ms=map(float,(row[k] for k in (
                    'x_camera','y_camera','rumo_graus','inclinacao_graus','precisao_m','tempo_ms')))
            except (KeyError,ValueError,TypeError):continue
            d=hypot(x-px,y-py)
            desvio=abs((degrees(atan2(x-px,py-y))-az+180)%360-180)
            if not (8<d<85 and 0<=erro<=15 and desvio<28 and -12<inc<65): continue
            k=(row['origem'],int(ms/1500))
            item=(desvio+erro+abs(d-35)*.32,ms,d,desvio)
            if k not in melhores or item<melhores[k]:melhores[k]=item
    return sorted((v[0],k[0],*v[1:]) for k,v in melhores.items())

def analisar(pasta,x,y):
    achados=[]
    for indice in pasta.rglob('referencias.csv'):
        for _,nome,ms,d,ang in candidatos(indice,x,y)[:8]:
            arquivo=(indice.parent/nome).resolve()
            if arquivo.parent!=indice.parent.resolve() or not arquivo.is_file(): continue
            v=cv2.VideoCapture(str(arquivo))
            try:
                v.set(cv2.CAP_PROP_POS_MSEC,ms)
                ok,im=v.read()
                if not ok:continue
                try:cores=fachada(im)
                except ValueError:cores=None
                achados.append(dict(video=str(arquivo),segundo=ms/1000,distancia_m=round(d,1),
                                    desvio_graus=round(ang,1),estimativa=cores))
            finally:v.release()
    return achados

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('coletas',type=Path,nargs='?',default=Path.home()/'Documentos/projetos/Santos3D-Coletor/coletas')
    ap.add_argument('--alvo',nargs=2,type=float,default=(3335,6302),metavar=('X','Y'))
    a=ap.parse_args()
    if not a.coletas.is_dir():ap.error('Pasta de coletas ausente')
    print(json.dumps(analisar(a.coletas,*a.alvo),ensure_ascii=False,indent=2))
