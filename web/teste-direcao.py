"""Conducción en el navegador con los ZIP entregados: python3 web/teste-direcao.py carro|toque|dupla|frota|medir."""
import json, sys, threading, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import jogar
PAD="""window.eixos=[0,0,0,0];window.gatilhos=[0,0];window.padOn=false
navigator.getGamepads=()=>{if(!padOn)return[];const b=Array.from({length:17},()=>({pressed:false,value:0}))
b[7]={pressed:gatilhos[1]>.4,value:gatilhos[1]};b[6]={pressed:gatilhos[0]>.4,value:gatilhos[0]}
return[{connected:true,mapping:'standard',index:0,id:'prueba',axes:eixos,buttons:b,timestamp:performance.now()}]}
window.dev=t=>jogo.cwrap('comandoDev','string',['string'])(t)
window.rodas=()=>+dev('telemetria').match(/rodas (-?\\d+)/)[1]
window.kmh=()=>+dev('telemetria').match(/^(-?\\d+)/)[1]"""
modo=sys.argv[1]
with http.server.ThreadingHTTPServer(('127.0.0.1',0),jogar.Site) as site, sync_playwright() as pw:
    threading.Thread(target=site.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{site.server_port}/'
    nav=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--disable-background-timer-throttling']+(['--use-angle=gl-egl','--ignore-gpu-blocklist','--enable-gpu'] if modo=='medir' else []))
    erros=[]
    def abrir(link,**op):
        p=nav.new_page(viewport=dict(width=640,height=360),**op)
        p.on('pageerror',lambda e:erros.append(str(e)));p.add_init_script(PAD);p.goto(link);return p
    def solo(p):
        p.locator('#novo').click();p.wait_for_function('rodando&&telefone',timeout=60000)
        if p.locator('#changelog').is_visible():p.locator('#changelog .close').click()
        p.keyboard.press('Tab');p.wait_for_function('!telefone')
        # La partida empieza en bicicleta: hay que bajar antes de tomar un coche.
        p.keyboard.press('Enter');p.wait_for_timeout(1500);p.keyboard.press('k');p.wait_for_function("modoAtual==='carro'",timeout=15000)
        p.evaluate("dev('transito 0')")
    if modo=='carro':
        p=abrir(base);solo(p)
        nomes=[]
        for _ in range(3):
            nomes.append(p.evaluate("dev('esterco')"));p.keyboard.press('k');p.wait_for_timeout(300)
        p.keyboard.down('d');p.wait_for_timeout(1500);cheio=p.evaluate('rodas()');p.keyboard.up('d');p.wait_for_timeout(1200);centro=p.evaluate('rodas()')
        p.keyboard.down('w');p.wait_for_function('kmh()>25',timeout=40000);som=p.evaluate("[...new Float32Array(jogo.HEAPU8.buffer,jogo._somCarro(),2)]");p.keyboard.up('w')
        p.keyboard.down('Space');p.wait_for_function('Math.abs(kmh())<2',timeout=40000);p.keyboard.up('Space')
        p.evaluate('padOn=true;eixos=[.59,0,0,0]');p.wait_for_timeout(2000);meio=p.evaluate('rodas()')
        p.evaluate('eixos=[1,0,0,0]');p.wait_for_timeout(2000);fim=p.evaluate('rodas()')
        p.evaluate('eixos=[0,0,0,0];gatilhos=[0,.7]');p.wait_for_function('kmh()>8',timeout=40000)
        p.evaluate('gatilhos=[1,0]');p.wait_for_function('kmh()<-3',timeout=40000)
        print('teclado: tope',cheio,'suelto',centro,'| mando: media palanca',meio,'palanca entera',fim,'| motor',som)
        assert cheio>25 and centro==0 and 0<meio<.55*fim and abs(fim-cheio)<=1 and som[0]>50
        p.evaluate('gatilhos=[0,0];padOn=false')
        # Los comandos del mensaje original siguen funcionando.
        r=p.evaluate("['esterco 44','resposta 5.5','retorno 9','reducao 0.85','aceleracao 1.12','derrapagem 1.08','frente 0.40','troca 0.10','padrao','esterco','frente'].map(dev)")
        print(r);assert 'perfil do carro' in r[-1] and 'perfil do carro' in r[-2] and '44' in r[0]
    if modo=='toque':
        p=abrir(base,has_touch=True,is_mobile=True);solo(p)
        cdp=p.context.new_cdp_session(p)
        def dedos(t,*d):cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(id=i,x=x,y=y) for i,x,y in d]))
        v=p.locator('#volante').bounding_box();a=p.locator('#acelerar').bounding_box()
        cx,cy=v['x']+v['width']/2,v['y']+v['height']/2;ax,ay=a['x']+a['width']/2,a['y']+a['height']/2
        dedos('touchStart',(0,cx+v['width']*.2,cy));p.wait_for_timeout(2000);meio,parte=p.evaluate('[rodas(),analogicoToque[0]]')
        dedos('touchMove',(0,cx+v['width']*.45,cy));p.wait_for_timeout(2000);fim=p.evaluate('rodas()')
        dedos('touchEnd');dedos('touchStart',(1,ax,ay));p.wait_for_function('kmh()>15',timeout=40000);dedos('touchEnd')
        print('táctil: recorrido',round(parte,2),'da',meio,'grados; completo',fim);assert 0<meio<parte*fim
    if modo=='dupla':
        from websockets.sync.server import serve
        subs={}
        def relay(ws):
            try:
                for raw in ws:
                    t,c,*d=json.loads(raw)
                    if t=='REQ':subs[ws,c]=d;ws.send(json.dumps(['EOSE',c]))
                    elif t=='CLOSE':subs.pop((ws,c),None)
                    elif t=='EVENT':
                        ws.send(json.dumps(['OK',c['id'],True,'']))
                        for (w,s),f in list(subs.items()):
                            if any(c['kind'] in x.get('kinds',[]) for x in f):w.send(json.dumps(['EVENT',s,c]))
            finally:
                for k in [k for k in subs if k[0]==ws]:subs.pop(k,None)
        with serve(relay,'127.0.0.1',0) as sinal:
            threading.Thread(target=sinal.serve_forever,daemon=True).start()
            PAD+="\nwindow.SANTOS_RELAYS={urls:['ws://127.0.0.1:%d']}"%sinal.socket.getsockname()[1]
            a=abrir(base);a.click('#multi');a.fill('#nome','Lua');a.click('#criar');a.wait_for_selector('#convite',timeout=40000)
            b=abrir(base+'#sala='+a.input_value('#pin'));b.fill('#nome','Sol');b.click('#iniciar')
            for p in (a,b):p.wait_for_function("el('online').textContent==='2/8'&&rodando",timeout=40000)
            onde='[posicaoJogador.x,posicaoJogador.y]'
            for p in (a,b):
                p.wait_for_timeout(1500);print('modo',p.evaluate('modoAtual'));ini=p.evaluate(onde)
                p.keyboard.down('w');p.wait_for_function('([x,y])=>Math.hypot(posicaoJogador.x-x,posicaoJogador.y-y)>12',arg=ini,timeout=40000)
                p.keyboard.down('d');p.wait_for_timeout(800);p.keyboard.up('d');p.keyboard.up('w')
            print(a.evaluate("dev('esterco 60')"),'|',a.inner_text('#nomes'),'|',b.inner_text('#nomes'))
            a.screenshot(path=str(Path(__file__).parent.parent/'.build/dupla.png'))
            assert a.evaluate("el('online').textContent")=='2/8'
    if modo=='frota':
        p=abrir(base);falhas=[];p.on('response',lambda r:falhas.append(r.url) if r.status>=400 else None);solo(p)
        nomes=[]
        for _ in range(18):
            nomes.append(p.evaluate('ultimoVeiculo'));p.keyboard.press('k');p.wait_for_timeout(450)
        print(nomes);assert len(set(nomes))==18 and {'Uno','Kombi','Hilux','Celta','Volkswagen Gol'}<=set(nomes) and not {'Opala','S10','Saveiro'}&set(nomes)
        print([p.evaluate(f"dev('frota {n}')") for n in (0,1)]);assert not falhas,falhas
        while p.evaluate('ultimoVeiculo')!='Kombi':p.keyboard.press('k');p.wait_for_timeout(450)
        p.wait_for_timeout(800)
    if modo=='medir':
        p=abrir(base);solo(p);p.set_viewport_size(dict(width=1280,height=720))
        print(p.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"))
        p.evaluate("window.ler=()=>Object.fromEntries(jogo.cwrap('lerDiagnostico','string',[])().split('\\n').map(l=>l.split(' ')).map(([a,b])=>[a,+b]));jogo._medirQuadros(1)")
        p.evaluate("""window.quadros=[];(()=>{let a=0;const f=t=>{if(a)quadros.push(t-a);a=t;requestAnimationFrame(f)};requestAnimationFrame(f)})()""")
        p.evaluate("dev('transito 16')")
        for cena,estrelas in (('trafico',0),('persecucion',3)):
            for n in (1,0,1,1,0):
                p.evaluate(f"dev('frota {n}');dev('estrelas {estrelas}')");p.wait_for_timeout(2000);p.evaluate('ler();quadros.length=0');p.wait_for_timeout(4500)
                r=p.evaluate("(()=>{const d=ler(),q=quadros.slice().sort((a,b)=>a-b);return{desenho:d.desenho,ia:d.ia,tri:d.triangulos,cham:d.chamadas,veic:d.veiculos,tex:d.texturas,med:q[q.length>>1],p95:q[Math.floor(q.length*.95)],max:q[q.length-1],n:q.length}})()")
                print(cena,'frota',n,{k:round(v,2) for k,v in r.items()},flush=True)
                if estrelas:p.evaluate("dev('estrelas 0')")
    p=nav.contexts[0].pages[0];p.screenshot(path=str(Path(__file__).parent.parent/f'.build/{modo}.png'))
    assert not erros,erros
    print(modo,'OK');nav.close()
