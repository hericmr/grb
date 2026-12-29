"""Cidade viva no navegador, depois de make webgl: python3 web/teste-cidade-viva.py jogar|toque."""
import os, sys, threading, http.server, zipfile, random, importlib.util, statistics as st
from pathlib import Path
from playwright.sync_api import sync_playwright
from servir import servidor
AQUI=Path(__file__).resolve().parents[1];FOTOS=AQUI/'.build/fotos'
def site():
    s=servidor();threading.Thread(target=s.serve_forever,daemon=True).start();return f'http://127.0.0.1:{s.server_port}/'
INICIO="""window.eixos=[0,0,0,0];window.l3=false;window.padOn=false
navigator.getGamepads=()=>{if(!padOn)return[];const b=Array.from({length:17},()=>({pressed:false,value:0}));b[10]={pressed:l3,value:+l3}
return[{connected:true,mapping:'standard',index:0,id:'teste',axes:eixos,buttons:b,timestamp:performance.now()}]}
window.dev=t=>jogo.cwrap('comandoDev','string',['string'])(t)
// Página em espera: guarda o quadro pedido em vez de desenhar, para as duas versões não disputarem a placa.
window.ativo=true;window.guardados=[];const raf=window.requestAnimationFrame.bind(window)
window.requestAnimationFrame=f=>ativo?raf(t=>ativo?f(t):guardados.push(f)):(guardados.push(f),0)
window.ligar=v=>{ativo=v;if(v){const g=guardados;guardados=[];g.forEach(f=>requestAnimationFrame(f))}}
window.ler=()=>Object.fromEntries(jogo.cwrap('lerDiagnostico','string',[])().split('\\n').map(l=>l.split(' ')).map(([a,b])=>[a,+b]))"""
modo=sys.argv[1]
with sync_playwright() as pw:
    args=['--use-angle=gl','--ignore-gpu-blocklist','--enable-gpu','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-features=WebAssemblyTrapHandler']
    nav=pw.chromium.launch(args=args);erros=[]
    def abrir(base,**op):
        p=nav.new_page(viewport=dict(width=1280,height=720),**op);p.on('pageerror',lambda e:erros.append(str(e)));p.add_init_script(INICIO)
        p.goto(base+'?resolucaoFixa&desempenho');p.locator('#novo').click();p.wait_for_function('rodando&&telefone',timeout=60000)
        if p.locator('#changelog').is_visible():p.locator('#changelog .close').click()
        p.keyboard.press('Tab');p.wait_for_function('!telefone');return p
    def carro(p):
        p.keyboard.press('Enter');p.wait_for_timeout(1500);p.keyboard.press('k');p.wait_for_function("modoAtual==='carro'",timeout=15000)
    # Espia o que o motor manda tocar.
    ESPIA="""window.picos=[0,0,0,0];const f0=jogo._buzinas;jogo._buzinas=(...a)=>{const p=f0(...a),v=new Float32Array(jogo.HEAPU8.buffer,p,4);v.forEach((x,i)=>picos[i]=Math.max(picos[i],x));return p}"""
    if modo in('jogar','toque'):
        p=abrir(site(),**(dict(has_touch=True,is_mobile=True) if modo=='toque' else {}));p.evaluate(ESPIA)
        print(p.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):''})()"))
        zera=lambda:p.evaluate('picos.fill(0)');le=lambda:[round(x,2) for x in p.evaluate('picos')]
        if modo=='jogar':
            p.wait_for_timeout(3000);p.screenshot(path=str(FOTOS/'dia.png'))
            zera();p.keyboard.down('g');p.wait_for_timeout(400);p.keyboard.up('g');p.wait_for_timeout(200);sino=le();print('bicicleta',sino);assert sino[2]>0 and sino[0]==0
            carro(p);zera();p.keyboard.down('g');p.wait_for_timeout(500);b=le();p.keyboard.up('g');p.wait_for_timeout(400);zera();p.wait_for_timeout(300);solto=le();print('carro G',b,'solto',solto);assert b[0]>0 and solto[0]==0
            zera();p.evaluate('padOn=true;l3=true');p.wait_for_timeout(500);b=le();p.evaluate('l3=false');p.wait_for_timeout(300);p.evaluate('padOn=false');print('controle L3',b);assert b[0]>0
            print(p.evaluate("dev('chuva 1')"));p.wait_for_timeout(9000);p.screenshot(path=str(FOTOS/'chuva.png'));p.evaluate("dev('chuva 0')")
            for t in range(3):p.wait_for_timeout(3500);p.screenshot(path=str(FOTOS/f'rua{t}.png'))
            print(p.evaluate("[dev('populacao 0'),dev('populacao 1')]"))
        else:
            carro(p);p.wait_for_timeout(700);b=p.locator('#buzinar');assert b.is_visible();c=b.bounding_box();print('botão',c)
            outros=p.evaluate("""()=>{const r=el('buzinar').getBoundingClientRect();return[...document.querySelectorAll('button')].filter(b=>b.id!=='buzinar'&&b.checkVisibility({visibilityProperty:true,opacityProperty:true})).filter(b=>{const q=b.getBoundingClientRect();return q.width&&Math.hypot(q.x+q.width/2-r.x-r.width/2,q.y+q.height/2-r.y-r.height/2)<(q.width+r.width)/2-1}).map(b=>b.id||b.textContent)}""")
            print('sobrepostos',outros)
            cdp=p.context.new_cdp_session(p);x,y=c['x']+c['width']/2,c['y']+c['height']/2;zera()
            cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=x,y=y)]));p.wait_for_timeout(500);v=le()
            cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]));p.wait_for_timeout(400);zera();p.wait_for_timeout(300);print('toque',v,'solto',le());assert v[0]>0 and le()[0]==0
            p.screenshot(path=str(FOTOS/'toque.png'));assert not outros
    assert not erros,erros;print(modo,'OK');nav.close()
