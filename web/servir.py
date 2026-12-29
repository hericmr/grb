"""Serve o jogo web compilado neste computador: python3 web/servir.py [--porta 8080] [--zip dist/GRB-web.zip]

Só biblioteca padrão. Rode `make webgl` antes; `make servir` faz os dois.
"""
import argparse, http.server, mimetypes, threading, zipfile
from pathlib import Path

mimetypes.add_type('application/wasm', '.wasm')

def leitor(pacote=None):
    """Devolve uma função que lê um arquivo do site, da pasta de trabalho ou de um ZIP de `make pages`."""
    if pacote:
        z = zipfile.ZipFile(pacote); nomes = set(z.namelist()); trava = threading.Lock()
        def ler(nome):
            if nome not in nomes: return None
            with trava: return z.read(nome)
        return ler
    from arquivos import ARQUIVOS
    def ler(nome):
        p = ARQUIVOS.get('/'+nome)
        return p.read_bytes() if p and p.exists() else None
    return ler

def servidor(porta=0, pacote=None):
    ler = leitor(pacote)
    class Site(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        def do_GET(self):
            nome = self.path.partition('?')[0].partition('#')[0].lstrip('/') or 'index.html'
            dados = ler(nome)
            self.send_response(404 if dados is None else 200)
            corpo = b'' if dados is None else dados
            self.send_header('Content-Type', mimetypes.guess_type(nome)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(len(corpo)))
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers(); self.wfile.write(corpo)
        def log_message(self, *a): pass
    return http.server.ThreadingHTTPServer(('127.0.0.1', porta), Site)

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--porta', type=int, default=8080)
    a.add_argument('--zip')
    a = a.parse_args()
    s = servidor(a.porta, a.zip)
    print(f'GRB em http://127.0.0.1:{s.server_port}/  (Ctrl+C encerra)', flush=True)
    try: s.serve_forever()
    except KeyboardInterrupt: pass
