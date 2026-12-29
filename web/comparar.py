"""Compara a velocidade de duas versões: python3 web/comparar.py antes.zip depois.zip [voltas]

Os ZIPs são os de `make pages` (dist/GRB-web.zip). As duas versões ficam abertas no mesmo
navegador e se alternam em janelas de 2 s, para o aquecimento e a frequência da placa de vídeo
afetarem as duas por igual. Feche outros programas pesados antes. Precisa de Playwright e Chromium.
Diferença positiva em "med" e "p95" = a segunda versão está mais lenta.
"""
import random, re, statistics as st, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from servir import servidor

INICIO = re.search(r'INICIO="""(.*?)"""', (Path(__file__).parent/'teste-cidade-viva.py').read_text(), re.S)[1].replace('\\\\', '\\')
MEDIR = """(()=>{const q=quadros.slice().sort((a,b)=>a-b),s=q.reduce((a,b)=>a+b,0);
return{fps:1000*q.length/s,med:q[q.length>>1],p95:q[Math.floor(q.length*.95)]}})()"""

def main():
    zips = dict(antes=sys.argv[1], depois=sys.argv[2]); voltas = int(sys.argv[3]) if len(sys.argv) > 3 else 15
    with sync_playwright() as pw:
        nav = pw.chromium.launch(args=['--use-angle=gl', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-background-timer-throttling',
            '--disable-renderer-backgrounding', '--disable-frame-rate-limit', '--disable-gpu-vsync'])
        ps = {}; erros = []
        def so(nome):
            for m, q in ps.items(): q.evaluate(f'ligar({str(m == nome).lower()})')
        for nome, z in zips.items():
            s = servidor(0, z); threading.Thread(target=s.serve_forever, daemon=True).start()
            p = nav.new_page(viewport=dict(width=1280, height=720)); p.on('pageerror', lambda e: erros.append(str(e))); p.add_init_script(INICIO)
            p.goto(f'http://127.0.0.1:{s.server_port}/?resolucaoFixa&desempenho'); p.locator('#novo').click()
            p.wait_for_function('rodando&&telefone', timeout=120000)
            if p.locator('#changelog').is_visible(): p.locator('#changelog .close').click()
            p.keyboard.press('Tab'); p.wait_for_function('!telefone')
            p.evaluate('window.quadros=[];(()=>{let a=0;const f=t=>{if(a)quadros.push(t-a);a=t;requestAnimationFrame(f)};requestAnimationFrame(f)})()')
            ps[nome] = p; p.evaluate('ligar(false)')
        print('Placa:', ps['antes'].evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'?'})()"))
        dados = {n: [] for n in ps}
        for k in range(-1, voltas):  # a volta -1 só aquece
            for n in random.sample(list(ps), 2):
                so(n); p = ps[n]; p.keyboard.down('w'); p.wait_for_timeout(400)
                p.evaluate('quadros.length=0'); p.wait_for_timeout(2000); r = p.evaluate(MEDIR); p.keyboard.up('w')
                if k >= 0: dados[n].append(r)
        for n in ps: print(n, {c: round(st.median(r[c] for r in dados[n]), 2) for c in ('fps', 'med', 'p95')})
        for c in ('fps', 'med', 'p95'):
            d = [b[c]-a[c] for a, b in zip(dados['antes'], dados['depois'])]
            print(f'depois - antes, {c}: mediana {st.median(d):+.2f}, de {min(d):+.2f} a {max(d):+.2f}')
        nav.close()
        assert not erros, erros

if __name__ == '__main__': main()
