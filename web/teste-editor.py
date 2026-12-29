"""Usa o editor como uma pessoa usaria e abre o resultado no jogo."""
import re, sys, threading
from arquivos import ARQUIVOS
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

class Site(SimpleHTTPRequestHandler):
    def translate_path(self,path):
        return str(ARQUIVOS.get(path.partition('?')[0] if path!='/' else '/index.html',''))
    def log_message(self,*args):
        pass

with ThreadingHTTPServer(('127.0.0.1',0),Site) as site, sync_playwright() as pw:
    threading.Thread(target=site.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{site.server_port}/'
    browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
    cx=browser.new_context(viewport={'width':1360,'height':800})
    page=cx.new_page();erros=[]
    page.on('pageerror',lambda e:erros.append(str(e)))
    page.on('console',lambda m:erros.append(m.text) if m.type=='error' and 'load resource' not in m.text else None)
    page.on('response',lambda r:erros.append(r.url) if r.status>=400 and not r.url.endswith(('salvar-mapa','favicon.ico')) else None)
    page.goto(base+'editor.html');page.wait_for_function('window.editorPronto',timeout=60000)
    page.evaluate('()=>{vista.x=752;vista.y=4318;vista.k=6;redesenhar()}');page.wait_for_timeout(700)
    page.screenshot(path='/tmp/ed-1.png')
    def toque(x,y):
        q=page.evaluate('p=>{const r=tela.getBoundingClientRect(),q=telaDe(p);return [q[0]+r.left,q[1]+r.top]}',[x,y]);page.mouse.click(*q)
    usar=lambda f:page.click(f'[data-f={f}]')
    n=lambda:page.evaluate('itens.length')
    # Troca a grama que o próprio mapa tem por concreto.
    grama=page.evaluate('''()=>{for(let r=2;r<60;r+=2)for(let a=0;a<6.3;a+=.3){const p=[752+r*Math.cos(a),4318+r*Math.sin(a)];if(chaoEm(p)?.nome==='Grama'&&!casaEm(p))return p}}''')
    usar('trocar');page.click('.pisos button:has-text("Concreto")');toque(*grama)
    assert page.evaluate('itens[0].t')=='malha' and page.evaluate('itens[0].pts.length')%3==0
    # Desenha uma área e fecha no primeiro ponto.
    usar('desenhar');page.click('.pisos button:has-text("Terra")')
    for p in ((700,4270),(712,4270),(712,4280),(700,4280),(700,4270)):toque(*p)
    assert n()==2
    usar('posto');toque(745,4296);assert n()==10
    usar('arvore');toque(730,4300)
    usar('nota');toque(720,4330);page.fill('#opcoes textarea','aqui falta o quiosque')
    casa=page.evaluate('''()=>{for(let r=20;r<140;r+=4)for(let a=0;a<6.3;a+=.2){const p=[752+r*Math.cos(a),4290+r*Math.sin(a)],s=casaEm(p);if(s&&s.h>8&&dentro(s.c,s.p))return s.c}}''')
    page.evaluate('()=>{vista.k=4;redesenhar()}');usar('predio');toque(*casa);page.fill('#opcoes input','0');page.press('#opcoes input','Enter')
    total=n();page.wait_for_timeout(300);page.screenshot(path='/tmp/ed-2.png')
    # Move e gira a viatura.
    usar('mover');toque(745,4296);assert page.evaluate('escolhido?.t')=='viatura'
    a=page.evaluate('()=>{const r=tela.getBoundingClientRect(),q=telaDe([escolhido.x,escolhido.y]),h=telaDe(alca(escolhido));return [q[0]+r.left,q[1]+r.top,h[0]+r.left,h[1]+r.top,escolhido.x,escolhido.a]}')
    page.mouse.move(a[0],a[1]);page.mouse.down();page.mouse.move(a[0]+20,a[1],steps=4);page.mouse.up()
    assert abs(page.evaluate('escolhido.x')-a[4]-5)<.3
    page.mouse.move(a[2]+20,a[3]);page.mouse.down();page.mouse.move(a[0]+20,a[1]+60,steps=4);page.mouse.up()
    assert abs(page.evaluate('escolhido.a')-1.5708)<.1
    page.keyboard.press('Control+z');page.keyboard.press('Control+z');assert abs(page.evaluate("itens.find(m=>m.t==='viatura').x")-a[4])<.01
    # O texto volta igual, e um arquivo com erro não apaga nada.
    assert page.evaluate('(()=>{const a=exportar();itens=importar(a);return exportar()===a})()')
    assert page.evaluate("(()=>{try{importar('piso lava 3 0 0 1 0 0 1');return false}catch{return true}})()") and n()==total
    page.fill('#onde','ana costa');page.press('#onde','Enter');page.wait_for_timeout(900);page.screenshot(path='/tmp/ed-3.png')
    page.evaluate('()=>{vista.k=.08;redesenhar()}');page.wait_for_timeout(900);page.screenshot(path='/tmp/ed-4.png')
    page.evaluate('()=>{vista.x=740;vista.y=4300;vista.k=6;redesenhar()}')
    Path('/tmp/mapa-teste.txt').write_text(page.evaluate('exportar()'))
    assert not erros,erros
    with cx.expect_page() as nova:page.click('#testar')
    jogo=nova.value;jogo.on('pageerror',lambda e:erros.append(str(e)))
    pedidos=[];jogo.on('response',lambda r:pedidos.append((r.status,r.url.split('/')[-1])))
    jogo.wait_for_function('typeof rodando!=="undefined"&&rodando',timeout=120000);jogo.wait_for_timeout(9000)
    jogo.screenshot(path='/tmp/ed-jogo.png')
    falhas=[p for p in pedidos if p[0]>=400 and p[1]!='favicon.ico'];assert not falhas,falhas
    print(len(pedidos),[p[1] for p in pedidos][-40:])
    assert not erros,erros
    jogo.close()
    page.set_viewport_size({'width':390,'height':780});usar('trocar');page.wait_for_timeout(500);page.screenshot(path='/tmp/ed-cel.png')
    print('Editor de mapa OK,',total,'itens');browser.close()
