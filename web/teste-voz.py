"""A fala da atendente toca no navegador? Mede o som que sai do jogo."""
import sys, threading, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[2]));import jogar
with http.server.ThreadingHTTPServer(('127.0.0.1',0),jogar.Site) as s, sync_playwright() as pw:
    threading.Thread(target=s.serve_forever,daemon=True).start()
    n=pw.chromium.launch(args=['--use-angle=gl','--ignore-gpu-blocklist','--enable-gpu','--autoplay-policy=no-user-gesture-required']);p=n.new_page();e=[];p.on('pageerror',lambda x:e.append(str(x)))
    p.goto(f'http://127.0.0.1:{s.server_port}/');p.locator('#novo').click();p.wait_for_function('rodando&&telefone',timeout=60000)
    p.mouse.click(400,300);p.wait_for_timeout(500);print('audio',p.evaluate('typeof audio+" "+(audio&&audio.state)'));p.evaluate('void carregarFalas(0)');p.wait_for_function('vozesMac.filter(Boolean).length==5',timeout=20000)
    r=p.evaluate("""async()=>{cancelAnimationFrame(animacao);await audio.resume();sincronizarFala(0,0);const a=audio.createAnalyser();a.fftSize=2048;vozMac.connect(a);const v=new Float32Array(2048);let m=0;
      for(let k=0;k<40;k++){await new Promise(f=>setTimeout(f,50));a.getFloatTimeDomainData(v);m=Math.max(m,...v.map(Math.abs))}return{dura:vozMac.buffer.duration,pico:m,estado:audio.state,legenda:falas[0][0]}}""")
    print(r);assert abs(r['dura']-4.5476)<.01 and r['pico']>.2 and 'Nathan' in r['legenda'] and not e,e;print('voz OK');n.close()
