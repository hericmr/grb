"""Aves, papéis e chuva no navegador, com os ZIP entregues: python3 web/teste-natureza.py"""
import sys, threading, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import jogar
SAIDA=Path(__file__).resolve().parents[1]/'.build/tmp-natureza'
with http.server.ThreadingHTTPServer(('127.0.0.1',0),jogar.Site) as site, sync_playwright() as pw:
    threading.Thread(target=site.serve_forever,daemon=True).start()
    nav=pw.chromium.launch(args=['--use-angle=gl','--ignore-gpu-blocklist','--enable-gpu','--disable-background-timer-throttling'])
    p=nav.new_page(viewport=dict(width=960,height=540));erros=[];p.on('pageerror',lambda e:erros.append(str(e)))
    p.add_init_script("window.dev=t=>jogo.cwrap('comandoDev','string',['string'])(t);window.diag=()=>jogo.UTF8ToString(jogo._lerDiagnostico())")
    p.goto(f'http://127.0.0.1:{site.server_port}/?desempenho&resolucaoFixa')
    p.locator('[data-pagina=ajustes]').click()
    assert p.locator('#vidaCidade').is_checked() and p.locator('#chuvaCidade').is_checked()
    p.locator('#chuvaCidade').uncheck();assert p.evaluate("localStorage.getItem('grb-chuva')")=='0';p.locator('#chuvaCidade').check()
    p.locator('#fechar').click();p.locator('#novo').click();p.wait_for_function('rodando&&telefone',timeout=60000)
    if p.locator('#changelog').is_visible():p.locator('#changelog .close').click()
    p.keyboard.press('Tab');p.wait_for_function('!telefone')
    print(p.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):''})()"))
    for chuva in (0,1):
        print(p.evaluate(f"dev('chuva {chuva}')"));p.wait_for_timeout(4000)
        # Janelas curtas em ordem sorteada, na mesma página: o trânsito e o processador mudam igual para os dois.
        r=p.evaluate("""async()=>{const r=[[],[]];for(let k=0;k<100;k++){const par=k%2?1-window.ult:+(Math.random()<.5);window.ult=par
         jogo._efeitosCidade(par,par);await new Promise(f=>setTimeout(f,40));jogo._medirQuadros(1);await new Promise(f=>setTimeout(f,210))
         r[par].push(+diag().match(/desenho ([\\d.]+)/)[1])}return r}""")
        for on in (0,1):
            v=sorted(r[on]);print(' ','ligado   ' if on else 'desligado','desenho mediana',v[len(v)//2],'ms, metade central de',v[len(v)//4],'a',v[len(v)*3//4])
        dif=sorted(b-a for a,b in zip(*r));print('  diferença mediana entre pares',round(dif[len(dif)//2],3),'ms')
        p.evaluate('jogo._efeitosCidade(1,1)');p.wait_for_timeout(500);p.screenshot(path=str(SAIDA/f'web-{chuva}.png'))
    p=nav.new_page();p.on('pageerror',lambda e:erros.append(str(e))) # página nova: sem partida salva
    p.goto(f'http://127.0.0.1:{site.server_port}/?chuva');p.locator('#novo').click();p.wait_for_function('rodando&&telefone',timeout=60000)
    assert '1.00' in p.evaluate("jogo.cwrap('comandoDev','string',['string'])('chuva')");print('versão',p.locator('header').first.inner_text()[:40].replace('\n',' ') if p.locator('header').count() else '')
    assert not erros,erros;print('Natureza web OK')
