"""Aligera los coches de la flota para el juego: blender -b --factory-startup -P reduzir_frota.py

Lee ../modelos-origem (copias de los modelos convertidos), quita lo que no se ve desde
fuera y graba dados/frota-*.bin con dos versiones: cerca (parte 0) y lejos (parte 1).
Las texturas bajan a 512 px con paleta. Créditos y licencias en FROTA.md.
"""
import struct, sys
from pathlib import Path
import bpy
import numpy as np
AQUI = Path(__file__).resolve().parent
ORIGEM, DADOS = AQUI.parent/'modelos-origem', AQUI/'dados'
CERCA, LEJOS = 4000, 850
VERT = np.dtype([('p','<f4',3),('uv','<f4',2),('cor','u1',4)])
NOMES = ('uno','civic','saveiro','corolla','hilux','bus','bmw','porsche','palio','camaro','s10','opala')

def ler(nome):
    b = (ORIGEM/f'{nome}.bin').read_bytes()
    *c, a, t = struct.unpack_from('<3f2I', b)
    v = np.frombuffer(b, VERT, a+t, 20).copy(); v['p'] += c
    return v.reshape(-1,3), t > 0

def visiveis(tri, lado=460):
    """Triángulos que asoman en alguna vista exterior, por muestreo de puntos."""
    p = tri['p'].astype(float); centro = (p.min((0,1))+p.max((0,1)))/2; vista = np.zeros(len(p),bool)
    area = np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
    donos = np.repeat(np.arange(len(p)), np.maximum(3,np.ceil(area*3.5*(lado/5.4)**2)).astype(int))
    a, b = np.random.default_rng(4).random((2,len(donos))); f = a+b > 1; a[f], b[f] = 1-a[f], 1-b[f]
    q = p[donos,0]+a[:,None]*(p[donos,1]-p[donos,0])+b[:,None]*(p[donos,2]-p[donos,0])-centro
    for elev in (3,20,45,85):
        for giro in range(0,360,20 if elev < 60 else 120):
            e, g = np.radians([elev,giro])
            olho = np.array([np.cos(e)*np.cos(g),np.cos(e)*np.sin(g),np.sin(e)]); u = np.array([-np.sin(g),np.cos(g),0])
            cel = (((q@u)/5.4+.5)*lado).astype(int)*lado+(((q@np.cross(olho,u))/5.4+.5)*lado).astype(int)
            fundo = q@olho; topo = np.full(lado*lado,-np.inf); np.maximum.at(topo,cel,fundo)
            vista[donos[fundo > topo[cel]-.015]] = True
    return vista

def reduzir(tri, alvo):
    if len(tri) <= alvo: return tri
    m = bpy.data.meshes.new('m'); n = len(tri)
    pts, idx = np.unique(np.rint(tri['p'].reshape(-1,3)*1000).astype(int), axis=0, return_inverse=True)
    f = idx.reshape(-1,3); ok = (f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); f, tri = f[ok], tri[ok]
    m.from_pydata((pts/1000).tolist(), [], f.tolist())
    uv = m.uv_layers.new(name='uv'); cor = m.color_attributes.new('cor','FLOAT_COLOR','CORNER')
    assert len(m.polygons) == len(tri)
    uv.data.foreach_set('uv', tri['uv'].ravel()); cor.data.foreach_set('color', (tri['cor']/255.).astype('f4').ravel())
    o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new('d','DECIMATE'); d.ratio = alvo/len(tri); d.use_collapse_triangulate = True
    r = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r.calc_loop_triangles()
    ls = np.array([t.loops[:] for t in r.loop_triangles]).ravel()
    vi = np.empty(len(r.loops),int); r.loops.foreach_get('vertex_index',vi)
    co = np.empty(len(r.vertices)*3,'f4'); r.vertices.foreach_get('co',co)
    u = np.empty(len(r.loops)*2,'f4'); r.uv_layers['uv'].data.foreach_get('uv',u)
    c = np.empty(len(r.loops)*4,'f4'); r.color_attributes['cor'].data.foreach_get('color',c)
    s = np.zeros(len(ls),VERT); s['p'] = co.reshape(-1,3)[vi[ls]]; s['uv'] = u.reshape(-1,2)[ls]
    s['cor'] = np.clip(np.rint(c.reshape(-1,4)[ls]*255),0,255); s['cor'][:,3] = 255
    bpy.data.objects.remove(o); return s.reshape(-1,3)

def agrupar(tri, alvo):
    """Une vértices en una rejilla cada vez más gruesa. Sirve con piezas sueltas, que Blender no reduce."""
    p = tri['p'].reshape(-1,3).astype(float)
    for lado in np.arange(.03,.30,.01):
        _, g = np.unique(np.floor(p/lado).astype(int), axis=0, return_inverse=True); g = g.ravel()
        medio = np.stack([np.bincount(g,p[:,k])/np.bincount(g) for k in range(3)],1)
        f = g.reshape(-1,3); ok = (f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
        _, uno = np.unique(np.sort(f,1), axis=0, return_index=True); uno = uno[ok[uno]]
        if len(uno) <= alvo*1.15: break
    r = tri[np.sort(uno)].copy(); r['p'] = medio[f[np.sort(uno)]]; print('REJILLA',round(lado,2)); return r

for nome in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else NOMES):
    tri, tex = ler(nome)
    if nome == 'bmw':  # Las lunas venían casi blancas.
        luna = (tri['p'][:,:,2].min(1) > .9) & (tri['cor'][:,:,:3].min((1,2)) > 190); tri['cor'][luna] = (40,50,60,255)
    # La Saveiro ya trae la chapa partida: entera, para no abrir más huecos.
    ve = tri if nome == 'saveiro' else tri[visiveis(tri)]
    cerca = reduzir(ve, 6100 if nome == 'saveiro' else CERCA); lejos = reduzir(cerca, LEJOS)
    if len(lejos) > LEJOS*1.15: lejos = agrupar(cerca, 1500)
    with open(DADOS/f'frota-{nome}.bin','wb') as s:
        for v in (cerca, lejos):
            v = v.reshape(-1); assert np.isfinite(v['p']).all() and len(v) <= 30000
            s.write(struct.pack('<3f2I',0,0,0,0 if tex else len(v),len(v) if tex else 0)); s.write(v.tobytes())
    print('FROTA',nome,'origen',len(tri),'visible',len(ve),'cerca',len(cerca),'lejos',len(lejos),flush=True)
