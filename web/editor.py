"""Abre o editor de mapa neste computador: python3 web/editor.py

O botão Salvar grava em dados/mapa-ajustes.txt, que o jogo lê ao abrir.
"""
import argparse, threading, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from arquivos import ARQUIVOS, BASE

MAPA = BASE.parent/'dados'/'mapa-ajustes.txt'
LIMITE = 3_000_000

class Site(SimpleHTTPRequestHandler):
    def local(self):
        # Só páginas abertas daqui podem gravar.
        porta = self.server.server_port
        return self.headers.get('Host') in (f'127.0.0.1:{porta}', f'localhost:{porta}')
    def translate_path(self, path):
        nome = path.partition('?')[0].partition('#')[0]
        return str(ARQUIVOS.get('/editor.html' if nome == '/' else nome, ''))
    def do_GET(self):
        if self.path == '/salvar-mapa':
            self.send_response(204 if self.local() else 403); self.end_headers(); return
        super().do_GET()
    def do_POST(self):
        porta = self.server.server_port
        origem = self.headers.get('Origem-Editor') == '1' and self.headers.get('Origin') in (f'http://127.0.0.1:{porta}', f'http://localhost:{porta}')
        n = int(self.headers.get('Content-Length') or 0)
        if self.path != '/salvar-mapa' or not self.local() or not origem or not 0 < n <= LIMITE:
            self.send_error(403); return
        texto = self.rfile.read(n)
        if not texto.startswith(b'GRBMAPA 1\n'):
            self.send_error(400); return
        if MAPA.exists():
            MAPA.with_name('mapa-ajustes-anterior.txt').write_bytes(MAPA.read_bytes())
        novo = MAPA.with_suffix('.tmp'); novo.write_bytes(texto); novo.replace(MAPA)
        self.send_response(204); self.end_headers()
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def log_message(self, *args):
        pass

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--porta', type=int, default=8350)
    p.add_argument('--sem-navegador', action='store_true')
    args = p.parse_args()
    if not MAPA.exists():
        MAPA.write_text('GRBMAPA 1\n')
    try:
        site = ThreadingHTTPServer(('127.0.0.1', args.porta), Site)
    except OSError:
        raise SystemExit(f'A porta {args.porta} está ocupada. O editor já pode estar aberto. Tente --porta {args.porta+1}.')
    url = f'http://127.0.0.1:{site.server_port}/'
    print('Editor de mapa em', url, '\nDeixe esta janela aberta. Ctrl+C encerra.', flush=True)
    if not args.sem_navegador:
        threading.Timer(.4, webbrowser.open, [url]).start()
    try:
        site.serve_forever()
    except KeyboardInterrupt:
        pass
