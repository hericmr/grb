"""Cria versões de um monumento como uma pessoa faria e compara no jogo."""
import threading
from arquivos import ARQUIVOS
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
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
    page.goto(base+'editor.html');page.wait_for_function('window.editorPronto',timeout=60000)
    ponto=lambda p:page.evaluate('p=>{const r=tela.getBoundingClientRect(),q=telaDe(p);return [q[0]+r.left,q[1]+r.top]}',p)
    def arrastar(a,b):
        page.mouse.move(*a);page.mouse.down();page.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,steps=4);page.mouse.move(*b,steps=4);page.mouse.up()
    versao=lambda n:page.evaluate("n=>versaoN('teatro-coliseu',n)",n)
    # Todos aparecem na lista e no mapa.
    page.click('[data-f=monumentos]');page.evaluate('()=>{vista.x=1500;vista.y=3200;vista.k=.12;redesenhar()}');page.wait_for_timeout(1200)
    assert page.locator('.lista button').count()==page.evaluate('monumentos.length+lugaresFixos.length')==34
    page.screenshot(path='/tmp/mo-1.png')
    page.fill('#opcoes input[type=search]','coliseu');assert page.locator('.lista button').count()==1
    page.click('.lista button');page.wait_for_timeout(1500)
    # O original não se move.
    c=page.evaluate("[doSlug('teatro-coliseu').x,doSlug('teatro-coliseu').y]");a=ponto(c);arrastar(a,[a[0]+40,a[1]+30])
    assert page.evaluate("itens.filter(i=>i.t==='versao').length")==0
    page.evaluate('()=>{vista.x=1622;vista.y=562;vista.k=4;redesenhar()}')
    page.click('text=Nova versão');assert page.evaluate('mon.n')==2 and not versao(2)['uso']
    a=ponto(c);arrastar(a,[a[0]+40,a[1]+20]);v=versao(2)
    assert abs(v['x']-c[0]-10)<.2 and abs(v['y']-c[1]-5)<.2,v
    h=page.evaluate("alcaMonumento(versaoN('teatro-coliseu',2))");o=ponto([v['x'],v['y']]);arrastar(ponto(h),[o[0]-150,o[1]]);assert abs(versao(2)['giro']-90)<2
    page.keyboard.press('Control+z');assert abs(versao(2)['giro']-95)<.01
    page.fill('#opcoes label:has-text("Nome") input','Com torre');page.press('#opcoes label:has-text("Nome") input','Enter')
    page.fill('#opcoes textarea','falta o letreiro');page.press('#opcoes textarea','Tab')
    page.select_option('#opcoes select[aria-label="Adicionar peça"]','cilindro')
    page.fill('#opcoes label:has-text("Altura") input','24');page.press('#opcoes label:has-text("Altura") input','Enter')
    page.select_option('#opcoes label:has-text("Material") select','pedra')
    q=versao(2)['pecas'][0];w=page.evaluate("(q=>paraMundo(versaoN('teatro-coliseu',2),q.x,q.y))(versaoN('teatro-coliseu',2).pecas[0])");s=ponto(w);arrastar(s,[s[0]-24,s[1]+8])
    r=versao(2)['pecas'][0];assert (r['h'],r['mat'])==(24,'pedra') and (r['x'],r['y'])!=(q['x'],q['y'])
    page.screenshot(path='/tmp/mo-2.png')
    page.click('text=Voltar para a versão');page.click('text=Nova versão a partir desta');assert len(versao(3)['pecas'])==1
    page.click('text=Usar no jogo');assert versao(3)['uso'] and not versao(2)['uso']
    page.click('.versoes button:has-text("Com torre")');page.click('text=Usar no jogo');assert versao(2)['uso'] and not versao(3)['uso']
    page.screenshot(path='/tmp/mo-3.png')
    # Vai e volta como texto. Arquivo errado não apaga nada.
    assert page.evaluate('(()=>{const a=exportar();itens=importar(a);return exportar()===a&&a.includes("obs falta o letreiro")})()')
    for ruim in ('peca bloco 0 0 0 1 1 1 0 ffffff liso','versao x 1 0 0 0 0 1 original a','versao x 2 1 0 0 0 1 original a\\nversao x 3 1 0 0 0 1 original b'):
        assert page.evaluate(f"(()=>{{try{{importar('{ruim}');return false}}catch{{return true}}}})()"),ruim
    open('/tmp/monumentos-teste.txt','w').write(page.evaluate('exportar()'))
    assert not erros,erros
    with cx.expect_page() as nova:page.click('text=Comparar no jogo')
    jogo=nova.value;jogo.on('pageerror',lambda e:erros.append(str(e)));jogo.on('console',lambda m:erros.append(m.text) if m.type in('error','warning') and 'Ajustes' in m.text else None)
    jogo.wait_for_selector('#versoesMonumento button',timeout=120000);jogo.wait_for_timeout(8000)
    assert jogo.locator('#versoesMonumento button').all_inner_texts()==['Original','2. Com torre','3. Versão 3']
    ativo=lambda:jogo.locator('#versoesMonumento [aria-pressed=true]').inner_text()
    assert ativo()=='2. Com torre';jogo.screenshot(path='/tmp/mo-jogo-2.png')
    jogo.click('#versoesMonumento button:has-text("Original")');jogo.wait_for_timeout(2500);jogo.screenshot(path='/tmp/mo-jogo-1.png')
    jogo.keyboard.press('.');assert ativo()=='2. Com torre'
    # A mudança no editor chega ao jogo aberto.
    page.click('text=Apagar esta versão');jogo.wait_for_timeout(1500);assert jogo.locator('#versoesMonumento button').count()==2 and ativo()=='Original'
    page.keyboard.press('Control+z')
    assert not erros,erros;jogo.close()
    page.set_viewport_size({'width':390,'height':780});page.wait_for_timeout(500);page.screenshot(path='/tmp/mo-cel.png')
    print('Monumentos OK');browser.close()
