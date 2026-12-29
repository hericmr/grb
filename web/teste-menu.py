"""Confere a capa, a navegação e a inicialização sob demanda."""
import threading
from arquivos import ARQUIVOS
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

class Site(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=Path(__file__).resolve().parent,**kwargs)
    def translate_path(self,path):
        return str(ARQUIVOS.get(path.partition('?')[0] if path!='/' else '/index.html',''))
    def log_message(self,*args):
        pass

with ThreadingHTTPServer(('127.0.0.1',0),Site) as site, sync_playwright() as pw:
    threading.Thread(target=site.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
    erros=[]
    page.on('pageerror',lambda e:erros.append(str(e)))
    page.on('console',lambda m:print(m.text[:160]) if m.type in ('warning','error') else None)
    urls=[]
    page.on('request',lambda req:urls.append(req.url))
    page.goto(f'http://127.0.0.1:{site.server_port}/')
    for w,h in [(390,844),(768,1024),(844,390),(1280,720)]:
        page.set_viewport_size({'width':w,'height':h})
        page.screenshot(path=f'/tmp/grb-web-{w}.png')
    assert not any('motor.wasm' in url for url in urls)
    page.keyboard.press('ArrowDown')
    page.keyboard.press('Enter')
    page.wait_for_selector('#entrar',timeout=3000)
    page.keyboard.press('Escape')
    page.locator('[data-pagina=controles]').tap()
    page.wait_for_selector('#controles',timeout=3000)
    page.keyboard.press('Escape')
    page.locator('[data-pagina=ajustes]').tap()
    page.locator('#mira').press('ArrowRight')
    assert page.inner_text('#percentual')=='55%'
    page.locator('#fechar').click()
    page.locator('[data-pagina=creditos]').click()
    page.locator('#fechar').click()
    page.locator('#novo').tap()
    page.wait_for_selector('#jogo')
    page.wait_for_function('rodando && telefone')
    assert not erros,erros
    print('Menu, toque, teclado, ajustes, multiplayer e novo jogo OK')
    browser.close()
