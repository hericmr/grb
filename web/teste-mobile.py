"""Exercita os controles reais com dois dedos, rotação e mudança de região."""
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
    page.locator('#novo').tap()
    page.wait_for_function('typeof telefone!=="undefined" && telefone')
    if page.locator('#changelog').is_visible():page.locator('#changelog .close').tap()
    page.locator('#voltar').tap()
    page.wait_for_selector('#acelerar')
    assert not any(u.endswith(('/mapa.png','/regiao.png')) for u in urls)
    def tela(nome):
        page.screenshot(path='/tmp/santos10-'+nome+'.jpg')
        assert page.locator('#jogo').bounding_box()['width']==page.viewport_size['width']
        assert page.evaluate('Math.abs(canvas.width/canvas.height-canvas.clientWidth/canvas.clientHeight)<.01')
        assert page.evaluate("""Array.from(document.querySelectorAll('#toque button,#joystick')).every(b=>{
         const r=b.getBoundingClientRect()
         return !r.width||document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===b
        })""")
        # Nenhum controle visível pode sair da tela nem encostar em outro.
        ruins=page.evaluate("""(()=>{
         const v=vista.getBoundingClientRect(),ruins=[]
         const c=[...document.querySelectorAll('#toque button,#base,#volante')].filter(b=>b.getBoundingClientRect().width)
          .map(b=>({n:b.id||b.dataset.key,r:b.getBoundingClientRect(),redondo:getComputedStyle(b).borderRadius==='50%'}))
         c.forEach((a,i)=>{
          if(a.r.left<v.left||a.r.right>v.right||a.r.top<v.top||a.r.bottom>v.bottom)ruins.push(a.n+' fora')
          for(const b of c.slice(i+1)){
           const dx=(a.r.left+a.r.right-b.r.left-b.r.right)/2,dy=(a.r.top+a.r.bottom-b.r.top-b.r.bottom)/2
           const junto=a.redondo&&b.redondo?Math.hypot(dx,dy)<(a.r.width+b.r.width)/2:
            Math.abs(dx)<(a.r.width+b.r.width)/2&&Math.abs(dy)<(a.r.height+b.r.height)/2
           if(junto)ruins.push(a.n+' x '+b.n)
          }
         })
         return ruins
        })()""")
        assert not ruins,(nome,ruins)
    cdp=page.context.new_cdp_session(page)
    def dedos(tipo,*pontos):
        cdp.send('Input.dispatchTouchEvent',dict(type=tipo,touchPoints=[dict(id=i,x=x,y=y) for i,x,y in pontos]))
    # O navegador entrega o movimento do dedo junto do próximo quadro.
    def espera(condicao):
        page.wait_for_function(condicao,timeout=15000)
    def centro(seletor):
        b=page.locator(seletor).bounding_box()
        return b['x']+b['width']/2,b['y']+b['height']/2
    def tamanhos(modo):
        for w,h in [(390,844),(320,568),(740,320),(1180,820),(844,390)]:
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(600)
            tela(modo+'-'+str(w))
    tela('bike')
    # Acelera com um dedo e vira aos poucos com o outro.
    (x,y),(x2,y2)=centro('#acelerar'),centro('#volante')
    largura=page.locator('#volante').bounding_box()['width']
    dedos('touchStart',(0,x,y));dedos('touchStart',(0,x,y),(1,x2-largura*.16,y2))
    espera("pressionadas.has('w')&&analogicoToque[0]<-.2&&analogicoToque[0]>-.8")
    dedos('touchMove',(0,x,y),(1,x2+largura*.4,y2))
    espera("pressionadas.has('w')&&analogicoToque[0]>.99")
    page.screenshot(path='/tmp/santos10-virando.jpg')
    dedos('touchCancel')
    page.wait_for_function('!pressionadas.size&&!analogicoToque[0]')
    tamanhos('bike')
    page.locator('#mobile-run').tap()
    espera("pressionadas.has('Shift')")
    page.locator('#mobile-run').tap()
    espera("!pressionadas.has('Shift')")
    assert page.locator('#abrirDev').count()==0
    assert page.locator('[data-key=k]').count()==0
    assert page.locator('#viatura').is_hidden()
    page.locator('#mobile-enter').tap()
    page.wait_for_selector('#joystick')
    tela('pe')
    # O direcional nasce sob o dedo, corre além da borda e trava no ícone.
    raio=page.locator('#base').bounding_box()['width']/2
    dedos('touchStart',(0,200,300))
    espera('analogicoToque.every(v=>v===0)')
    dedos('touchMove',(0,200,300-raio*.5))
    espera("analogicoToque[1]<-.4&&analogicoToque[1]>-1&&!pressionadas.has('Shift')")
    dedos('touchMove',(0,200,300-raio*1.6))
    espera("analogicoToque[1]<-.99&&pressionadas.has('Shift')")
    page.screenshot(path='/tmp/santos10-correndo.jpg')
    antes=page.evaluate('[posicaoJogador.x,posicaoJogador.y]')
    dedos('touchEnd')
    espera("analogicoToque[1]<-.99&&pressionadas.has('Shift')")
    page.wait_for_function('([x,y])=>Math.hypot(posicaoJogador.x-x,posicaoJogador.y-y)>1',arg=antes)
    dedos('touchStart',(0,200,300));dedos('touchEnd')
    espera("analogicoToque.every(v=>v===0)&&!pressionadas.has('Shift')")
    # Interrompido pelo sistema, não trava.
    dedos('touchStart',(0,200,300));dedos('touchMove',(0,200,300-raio*1.6));dedos('touchCancel')
    espera("analogicoToque.every(v=>v===0)&&!pressionadas.has('Shift')")
    page.locator('#agachar').tap()
    espera("pressionadas.has('z')")
    page.locator('#agachar').tap()
    espera("!pressionadas.has('z')")
    page.locator('#equipar').tap()
    page.wait_for_selector('#recarregar')
    page.wait_for_function('arma')
    tela('arma-fps')
    tamanhos('arma')
    # Arrastar o botão de atirar mira. Soltar um dos dois mantém o outro atirando.
    page.evaluate("window.miras=0;const m=jogo._mirar;jogo._mirar=(x,y)=>{miras+=x;m(x,y)}")
    (x,y),(x2,y2)=centro('#atacar'),centro('#atirar-esquerda')
    dedos('touchStart',(0,x,y));dedos('touchMove',(0,x-20,y))
    espera("miras<0&&pressionadas.has('Atirar')")
    dedos('touchStart',(0,x-20,y),(1,x2,y2));dedos('touchEnd',(1,x2,y2))
    espera("pressionadas.has('Atirar')")
    dedos('touchEnd')
    espera("!pressionadas.has('Atirar')")
    for _ in range(6):
        page.locator('#equipar').tap()
    page.wait_for_function('!arma')
    page.locator('[data-key=m]').tap()
    page.wait_for_function('regiao.naturalWidth>0')
    page.locator('#voltar').tap()
    page.wait_for_function('!emMapa')
    tamanhos('pe')
    assert not erros,erros
    print('Mobile OK',len(urls),'requisições')
    browser.close()
