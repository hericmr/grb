import json, struct

def salvar(partes, centros, atlas, bin_path, glb_path, alpha_mask=False):
    destino=glb_path.parent
    destino.mkdir(parents=True,exist_ok=True)
    glb=dict(asset={'version':'2.0','generator':'Santos3D'},scene=0,scenes=[{'nodes':list(range(len(partes)))}],
             nodes=[],meshes=[],accessors=[],bufferViews=[],extensionsUsed=['KHR_materials_unlit'],
             materials=[],textures=[{'source':0}],images=[])
    dados=bytearray()
    def bloco(raw):
        while len(dados)%4:dados.append(0)
        glb['bufferViews'].append(dict(buffer=0,byteOffset=len(dados),byteLength=len(raw)))
        dados.extend(raw)
        return len(glb['bufferViews'])-1
    glb['images'].append(dict(bufferView=bloco(atlas),mimeType='image/png'))
    for textura in (False,True):
        mat=dict(doubleSided=True,extensions={'KHR_materials_unlit':{}},
                 pbrMetallicRoughness={'metallicFactor':0,'roughnessFactor':1})
        if textura:
            mat['pbrMetallicRoughness']['baseColorTexture']={'index':0}
            if alpha_mask:
                mat.update(alphaMode='MASK',alphaCutoff=.5)
        glb['materials'].append(mat)
    with bin_path.open('wb') as f:
        for nome,vertices in partes.items():
            cx,cy,cz=centros[nome]
            glb['nodes'].append(dict(name=nome,mesh=len(glb['meshes']),translation=[cx,cz,cy]))
            prim=[]
            separados=[[v for v in vertices if bool(v[3])==t] for t in (False,True)]
            f.write(struct.pack('<3fII',cx,cy,cz,*map(len,separados)))
            for mat,vs in enumerate(separados):
                if not vs:continue
                pontos=[]
                for x,y,z,u,v,r,g,b,a in vs:
                    f.write(struct.pack('<5f4B',x-cx,y-cy,z-cz,u,v,r,g,b,a))
                    pontos.append((x-cx,z-cz,y-cy,u,v,r/255,g/255,b/255,1))
                attrs={}
                for key,i,n in [('POSITION',0,3),('TEXCOORD_0',3,2),('COLOR_0',5,4)]:
                    raw=b''.join(struct.pack('<%df'%n,*p[i:i+n]) for p in pontos)
                    acc=dict(bufferView=bloco(raw),componentType=5126,count=len(vs),type='VEC'+str(n))
                    if i==0:
                        acc.update(min=[min(x) for x in list(zip(*pontos))[:3]],max=[max(x) for x in list(zip(*pontos))[:3]])
                    attrs[key]=len(glb['accessors']);glb['accessors'].append(acc)
                prim.append(dict(attributes=attrs,material=mat))
            glb['meshes'].append(dict(name=nome,primitives=prim))
            print(nome,len(vertices)//3)
    glb['buffers']=[dict(byteLength=len(dados))]
    meta=json.dumps(glb,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    with glb_path.open('wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,len(meta)+len(dados)+28,len(meta),0x4e4f534a))
        f.write(meta);f.write(struct.pack('<II',len(dados),0x004e4942));f.write(dados)
