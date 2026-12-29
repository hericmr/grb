"""Variante de uniforme do personagem CC0 de boné. Mantém a pele, os ossos e os clipes."""
from pathlib import Path
import io, json, struct
import numpy as np
from PIL import Image
from personagens import converter

base = Path(__file__).resolve().parent
pm = base / 'referencias/pm'
origem = base / 'referencias/personagens/models/crowd_spectator_man_red_shirt_cap.glb'
glb = origem.read_bytes()
fim = 20 + struct.unpack_from('<I', glb, 12)[0]
doc = json.loads(glb[20:fim])
blocos = [glb[fim+8+v['byteOffset']:fim+8+v['byteOffset']+v['byteLength']] for v in doc['bufferViews']]
xyz, normal, uv, juntas, pesos, faces = [
    np.frombuffer(blocos[i], tipo).reshape(-1, n)
    for i, (tipo, n) in enumerate([('<f4',3),('<f4',3),('<f4',2),('u1',4),('<f4',4),('<u2',3)])]
uv = uv * [256,512]
# As duas imagens inteiras compartilham um atlas. As costuras ficam nos UVs.
atlas = Image.new('RGB',(2048,1024))
atlas.paste(Image.open(pm/'prancha.png'),(0,0))
atlas.paste(Image.open(io.BytesIO(blocos[7])),(1536,0))
atlas.save(base/'dados/pm.png')
blocos[7] = (base/'dados/pm.png').read_bytes()

def material(f):
    u,v = uv[f].mean(axis=0)
    x,h,z = xyz[f].mean(axis=0)
    if u<128 and 232<v<256:
        if u>32:return 'aba'
        return 'bone' if z>0 else 'bone_costas'
    if u<128 and 88<v<176:return 'peito' if z>0 else 'costas'
    if 128<u<168 and v<114:
        if v>56:return 'pele'
        return 'brasao' if x<0 else 'bandeira'
    if 168<u<208 and v<151:return 'calca'
    if 168<u<208 and v<208:return 'bota'
    if u>208 and 96<v<112:return 'pele'
    return 'original'

def mapear(i,m):
    x,h,z = xyz[i]
    u,v = uv[i]
    if m=='original':return 1536+u,v
    if m=='pele':return 1536+147+z*90,131+z*40
    if m=='aba':return 294+x*200,52+(z-.11)*35
    if m=='bone':return 300-x*335,57-(h-1.73)*350
    if m=='bone_costas':return 1232+x*310,69-(h-1.73)*400
    if m in ('peito','costas'):
        altura=np.interp(h,[.84,1.04,1.32,1.43,1.56],[497,401,254,195,147])
        return (300-x*428 if m=='peito' else 1232+x*425),altura
    if m=='brasao':return 748+z*440,198+v*1.57
    if m=='bandeira':return 182-v*.95+z*230,186+v*1.97+z*135
    if m=='calca':return 300-np.sign(x)*(52+(v/151)*45+(abs(x)-.1)*295),505+v*2.43
    if m=='bota':return 197+(abs(x)-.1)*315,888+(v-151)*1.92

# Duplica apenas os vértices das costuras, preservando a geometria e os pesos.
chaves={}
indices=[]
for f in faces:
    m=material(f)
    for i in f:
        indices.append(chaves.setdefault((i,m),len(chaves)))
originais=[i for i,m in chaves]
novos_uv=np.array([mapear(i,m) for i,m in chaves])/[2048,1024]
for i,a in enumerate((xyz[originais],normal[originais],novos_uv.astype('<f4'),juntas[originais],
                      pesos[originais],np.array(indices,'<u2'))):
    blocos[i]=a.tobytes()
    doc['accessors'][i]['count']=len(a)
buf=bytearray()
for vista,bloco in zip(doc['bufferViews'],blocos):
    vista.update(byteOffset=len(buf),byteLength=len(bloco))
    buf.extend(bloco)
    buf.extend(bytes(-len(buf)%4))
doc['buffers'][0]['byteLength']=len(buf)
doc['images'][0]['name']='Uniforme PM'
meta=json.dumps(doc,separators=(',',':')).encode()
meta+=b' '*(-len(meta)%4)
destino=pm/'Policial.glb'
destino.write_bytes(struct.pack('<4sIIII',b'glTF',2,len(meta)+len(buf)+28,len(meta),0x4e4f534a)
                    +meta+struct.pack('<II',len(buf),0x004e4942)+buf)
with (base/'dados/pm.bin').open('wb') as saida:
    saida.write(struct.pack('<I',1))
    for distante in (False,True):
        converter(destino,0,None,saida,distante)
