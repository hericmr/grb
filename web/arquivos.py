"""Lista explícita para o servidor e para a distribuição estática."""
from pathlib import Path
import gzip
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED

BASE = Path(__file__).resolve().parent
NOMES = ('index.html','editor.html','editor.css','editor.js','monumentos.js','config.js','painel.js','jogo.js','p2p.js','trystero.js','TRYSTERO.txt','mic.js','estilo.css','orla.jpg',
         'motor.js','motor.wasm','EMSCRIPTEN.txt')

PARTES = 3  # O mesmo número de PARTES em jogo.js.

def comprimir():
    """Mantém motor.data.gz em dia. O navegador abre esse arquivo ao carregar a cidade."""
    origem, destino = BASE/'motor.data', BASE/'motor.data.gz'
    if not origem.exists():
        return
    if not destino.exists() or destino.stat().st_mtime < origem.stat().st_mtime:
        destino.write_bytes(gzip.compress(origem.read_bytes(),9,mtime=0))
    # Vai em partes iguais, para nenhum arquivo passar do limite de envio. jogo.js junta tudo.
    dados = destino.read_bytes()
    tamanho = -(-len(dados)//PARTES)
    for i in range(PARTES):
        parte = BASE/f'motor.data.gz.{i+1}'
        pedaco = dados[i*tamanho:(i+1)*tamanho]
        if not parte.exists() or parte.read_bytes() != pedaco:
            parte.write_bytes(pedaco)
        ARQUIVOS['/'+parte.name] = parte

ARQUIVOS = {'/'+nome: BASE / nome for nome in NOMES}
ARQUIVOS.update({'/dados/'+p.name:p for p in (BASE.parent/'dados').glob('*.png') if not re.fullmatch(r'[0-9]+_[0-9]+[.]png',p.name)})

ARQUIVOS.update({'/dados/'+p.name:p for p in (BASE.parent/'dados').glob('mac-*.wav')})

ARQUIVOS.update({'/dados/partes/'+p.name:p for p in (BASE.parent/'dados/partes').glob('*')
                  if re.fullmatch(r'(?:indice[.]js|m[0-9]+_[0-9]+[.]png|-?[0-9]+_-?[0-9]+[.]bin)',p.name)})

# O editor de mapa mostra os mesmos dados que o jogo usa.
ARQUIVOS.update({'/dados/'+nome:BASE.parent/'dados'/nome for nome in ('inicio.bin','grama.bin','cidade.txt','mapa-ajustes.txt','monumentos.json')})
ARQUIVOS['/osm/edificacoes.bin'] = BASE.parent/'dados'/'edificacoes.bin'

ARQUIVOS['/Jolt-LICENSE.txt'] = BASE.parent/'deps/JoltPhysics/LICENSE'
ARQUIVOS['/ozz-LICENSE.txt'] = BASE.parent/'deps/ozz/LICENSE.md'
ARQUIVOS['/personagens-LICENSE.txt'] = BASE.parent/'referencias/personagens/LICENSE'

comprimir()

EDITOR = {'/editor.html','/editor.css','/editor.js','/monumentos.js','/dados/monumentos.json'}
SEM_EDITOR = {'/index.html':rb'[ ]*<button id="editor">.*?</button>\n','/jogo.js':rb"el\('editor'\)\.onclick=[^\n]*\n"}

if __name__ == '__main__':
    com_editor = '--com-editor' in sys.argv  # O site público sai sem o editor de mapa.
    zip_path = BASE.parent/'dist'/'GRB-web.zip'
    zip_path.parent.mkdir(exist_ok=True)
    with ZipFile(zip_path,'w',ZIP_DEFLATED,compresslevel=4) as z:
        z.writestr('.nojekyll',b'')
        for nome in ('LEIA-ME.txt','camadas.json.gz','praias.json.gz','mar.geojson'):
            z.write(BASE.parent/'dados'/'osm'/nome,'osm/'+nome)
        z.write(BASE.parent/'dados'/'terreno.bin','osm/terreno.bin')
        for url,origem in sorted(ARQUIVOS.items()):
            if not com_editor and url in EDITOR:
                continue
            dados = origem.read_bytes()
            if not com_editor and url in SEM_EDITOR:
                # Tirar só o botão travaria a página: sai também a linha que liga a ação dele.
                dados, n = re.subn(SEM_EDITOR[url], b'', dados)
                assert n == 1, url
            z.writestr(url[1:],dados)
    with ZipFile(zip_path) as z:
        assert z.testzip() is None
        print(zip_path.name,len(z.namelist()),'arquivos')
