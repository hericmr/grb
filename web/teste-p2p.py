"""Dois navegadores WebRTC reais e um relay Nostr mínimo, só em loopback."""
import json, threading, mimetypes, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from websockets.sync.server import serve
from playwright.sync_api import sync_playwright
from arquivos import ARQUIVOS

class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        arquivo = ARQUIVOS.get(self.path.partition('?')[0] if self.path != '/' else '/index.html')
        if not arquivo:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type', mimetypes.guess_type(arquivo)[0])
        self.end_headers()
        self.wfile.write(arquivo.read_bytes())
    def log_message(self,*args):
        pass

assinaturas = {}
def relay(ws):
    try:
        for raw in ws:
            tipo, chave, *dados = json.loads(raw)
            if tipo == 'REQ':
                assinaturas[ws,chave] = dados
                ws.send(json.dumps(['EOSE',chave]))
            elif tipo == 'CLOSE':
                assinaturas.pop((ws,chave),None)
            elif tipo == 'EVENT':
                ws.send(json.dumps(['OK',chave['id'],True,'']))
                for (dest,sub),filtros in list(assinaturas.items()):
                    if any(chave['kind'] in f.get('kinds',[]) for f in filtros):
                        dest.send(json.dumps(['EVENT',sub,chave]))
    finally:
        for k in list(assinaturas):
            if k[0] == ws:
                assinaturas.pop(k,None)

with ThreadingHTTPServer(('127.0.0.1',0),Site) as site, serve(relay,'127.0.0.1',0) as sinal, sync_playwright() as p:
    for srv in (site,sinal):
        threading.Thread(target=srv.serve_forever,daemon=True).start()
    base = 'http://127.0.0.1:%d/' % site.server_port
    url = 'ws://127.0.0.1:%d' % sinal.socket.getsockname()[1]
    browser = p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--disable-background-timer-throttling'])
    erros=[]
    def abrir(link):
        page=browser.new_page(viewport={'width':800,'height':560})
        page.on('pageerror',lambda e: (erros.append(str(e)),print('erro',e,e.stack)))
        page.on('console',lambda m: print(m.type,m.text[:240]) if m.type=='error' else None)
        if '--publico' not in sys.argv:
            page.add_init_script("window.SANTOS_RELAYS={urls:['%s']}" % url)
        # Mede o sinal após o ganho de proximidade, antes dos alto-falantes.
        page.add_init_script("""window.saidas=[]
        const conectar=AudioNode.prototype.connect
        AudioNode.prototype.connect=function(dest,...args){
          if(this instanceof AnalyserNode&&dest instanceof GainNode)dest.voz=true
          if(this instanceof GainNode&&this.voz&&dest===this.context.destination){
            const medidor=this.context.createAnalyser()
            conectar.call(this,medidor)
            saidas.push(medidor)
          }
          return conectar.call(this,dest,...args)
        }
        window.audivel=()=>{const v=new Float32Array(2048)
          return saidas.some(m=>{m.getFloatTimeDomainData(v)
            return v.some(x=>Math.abs(x)>.005)})}""")
        page.goto(link)
        if page.is_visible("#changelog"): page.click("#changelog .close")
        return page
    a=abrir(base)
    a.click('#multi')
    a.fill('#nome','Lua')
    a.click('#criar')
    try:
        a.wait_for_selector('#convite',timeout=12000)
        codigo=a.input_value('#pin')
        print('Anfitrião iniciado')
        a.context.grant_permissions(['clipboard-read','clipboard-write'])
        a.click('#convite')
        link=a.evaluate('navigator.clipboard.readText()')
        assert link==base+'#sala='+codigo
        if '--publico' not in sys.argv:
            a.click('#voz')
            a.wait_for_function("stream!==null")
        b=abrir(link)
        assert b.input_value('#pin')==codigo
        b.fill('#nome','Sol')
        b.click('#iniciar')
        for page in (a,b):
            page.wait_for_function("document.querySelector('#online').textContent==='2/8' && rodando",timeout=25000)
        print('Dois jogadores conectados')
        if '--publico' in sys.argv:
            assert not erros
            sys.exit(0)
        b.wait_for_function("el('nomes').textContent.includes('Lua ★ ● falando')",timeout=12000)
        b.click('#voz')
        a.wait_for_function("el('nomes').textContent.includes('Sol ● falando')",timeout=12000)
        for page in (a,b):
            page.wait_for_function('audivel()',timeout=12000)
        a.click('#ouvir')
        a.wait_for_function('!audivel()')
        a.click('#ouvir')
        a.wait_for_function('audivel()')
        b.keyboard.down('s')
        try:
            a.wait_for_function("el('nomes').textContent.includes('Sol · longe')",timeout=9000)
        finally:
            b.keyboard.up('s')
        a.wait_for_function('!audivel()')
        a.click('#voz')
        b.wait_for_function("!el('nomes').textContent.includes('Lua ★ · mic') && !el('nomes').textContent.includes('Lua ★ ●')")
        print('Áudio recebido nos dois sentidos')
        a.keyboard.press('Enter')
        a.wait_for_function("!arma && el('mobile-enter').textContent==='Entrar'")
        a.keyboard.press('1')
        a.wait_for_function('arma')
        a.wait_for_function('''() => [[8,0],[-8,0],[0,8],[0,-8],[0,0]].every(([x,y]) =>
            ctx.getImageData(640+x,360+y,1,1).data.every(c=>c>200))''')
        print('Mira em cruz na sala OK')
        b.click('#sair')
        a.wait_for_function("el('online').textContent==='1/8'")
        b.fill('#pin',codigo)
        b.click('#iniciar')
        b.wait_for_function("rodando && el('online').textContent==='2/8'")
        a.click('#sair')
        b.wait_for_function("!rodando && el('erro').textContent.includes('anfitrião')")
        b.click('#solo')
        b.wait_for_function("rodando && el('online').textContent==='Solo'")
        assert not erros, erros
        print('Reconexão, saída do anfitrião e retorno ao solo OK')
    finally:
        for page in browser.contexts:
            print(page.pages[0].locator('body').inner_text()[:350])
        browser.close()
