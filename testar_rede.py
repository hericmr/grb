"""Teste somente em localhost. Executa o servidor e dois clientes independentes."""
from pathlib import Path
import os,subprocess,time,tempfile,secrets,shutil,socket
os.chdir(Path(__file__).parent)
os.environ["SDL_VIDEODRIVER"]="offscreen"
pin=str(100000+secrets.randbelow(900000))
procs=[]
def start(*args):
 p=subprocess.Popen(['./santos',*args])
 procs.append(p)
 return p
try:
 with tempfile.TemporaryDirectory() as d:
  server=start('--servidor','127.0.0.1',pin)
  for _ in range(70):
   time.sleep(.08)
   assert server.poll() is None
   try: c=socket.create_connection(('127.0.0.1',27840),.3)
   except OSError:continue
   with c:
    c.settimeout(3)
    c.sendall(b'SANTOS1 000000 Visitante\n')
    assert c.recv(128)==b''
   break
  else:raise RuntimeError('Servidor sem resposta')
  clients=[]
  for name in ['Ana','Beto']:
   clients.append(start('--teste-rede',name,pin,d))
   time.sleep(.45)
  results=[p.wait(timeout=45) for p in clients]
  print('Clientes',results)
  assert results==[0,0]
  shutil.copyfile(Path(d)/'Sala.png','Sala.png')
finally:
 for p in procs:
  if p.poll() is None:p.terminate()
 for p in procs:p.wait()
