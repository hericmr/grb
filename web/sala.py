"""Uma sala web por processo. WebGL local, sincronização TCP e sinalização de voz."""
import ipaddress, subprocess
import argparse, asyncio, contextlib, json, mimetypes, re, secrets, ssl, time
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed
from websockets.datastructures import Headers
from websockets.http11 import Response

from arquivos import BASE, ARQUIVOS
ARQUIVOS['/'] = BASE / 'index.html'
origens = set()

def pagina(ws, req):
    path = req.path.partition('?')[0]
    if path == '/jogar':
        if req.headers.get('Origin') not in origens and req.headers.get('Origin') != ('https://' if ws.transport.get_extra_info('ssl_object') else 'http://') + req.headers['Host']:
            return ws.respond(403, 'Origem inválida')
        return None
    if path not in ARQUIVOS:
        return ws.respond(404,'Página não encontrada')
    file = ARQUIVOS[path]
    data = file.read_bytes()
    headers = Headers({'Content-Type':mimetypes.guess_type(file)[0] or 'application/octet-stream', 'Content-Length':str(len(data)),
                       'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff',
                       'Content-Security-Policy':"default-src 'self'; connect-src 'self' wss:; script-src 'self' 'wasm-unsafe-eval'; img-src 'self' blob:; frame-ancestors 'none'; object-src 'none'"})
    return Response(200,'OK',headers,data)

async def encerrar(p):
    if p.returncode is None:
        with contextlib.suppress(ProcessLookupError):
            p.terminate()
    try:
        await asyncio.wait_for(p.communicate(), 2)
    except asyncio.TimeoutError:
        with contextlib.suppress(ProcessLookupError):
            p.kill()
        await p.wait()

class Sala:
    def __init__(self, pin, porta):
        self.porta = porta
        self.pin = pin
        self.jogadores = {}
        self.mics = set()
        self.tentativas = {}

    async def lista(self):
        msg = json.dumps({'sala':list(self.jogadores), 'voz':sorted(self.mics)})
        for ws in list(self.jogadores.values()):
            with contextlib.suppress(ConnectionClosed):
                await ws.send(msg)

    async def receber(self, ws, nome, writer):
        inicio = time.monotonic()
        qtd = 0
        async for msg in ws:
            agora = time.monotonic()
            if agora-inicio >= 1:
                inicio, qtd = agora, 0
            qtd += 1
            if qtd > 250:
                return
            if isinstance(msg, bytes):
                if nome not in self.mics or len(msg)!=640:
                    continue
                pacote = bytes([len(nome)]) + nome.encode() + msg
                for peer in list(self.jogadores.values()):
                    if peer!=ws and peer.transport.get_write_buffer_size()<65536:
                        with contextlib.suppress(ConnectionClosed):
                            await peer.send(pacote)
                continue
            if msg in ('mic 1','mic 0'):
                (self.mics.add if msg=='mic 1' else self.mics.discard)(nome)
                await self.lista()
                continue
            if msg.startswith('{'):
                try:
                    sinal=json.loads(msg)
                    destino=self.jogadores.get(sinal['para'])
                    rtc=sinal['rtc']
                except (ValueError,KeyError,TypeError):
                    return
                if destino and destino!=ws and isinstance(rtc,dict):
                    with contextlib.suppress(ConnectionClosed):
                        await destino.send(json.dumps({'de':nome,'rtc':rtc}))
                continue
            for linha in msg.splitlines():
                if not re.fullmatch(r'(POSE|FIRE|RIDE) [0-9.eE+ -]{1,190}',linha):
                    return
                writer.write(linha.encode()+b'\n')
            await writer.drain()

    async def estado(self,ws,reader):
        pendente=b''
        while bloco:=await reader.read(65536):
            linhas,sep,pendente=(pendente+bloco).rpartition(b'\n')
            if sep:
                await ws.send((linhas+sep).decode())

    async def entrar(self, ws):
        ip = ws.remote_address[0]
        agora = time.monotonic()
        erros = [t for t in self.tentativas.get(ip,[]) if agora-t<60]
        try:
            entrada = await asyncio.wait_for(ws.recv(),10)
        except (TimeoutError,ConnectionClosed):
            return
        if len(erros)>=10:
            return await ws.close(4003,'Aguarde um minuto para tentar novamente.')
        m = re.fullmatch(r'([0-9]{6}) ([A-Za-z0-9_-]{1,14})',entrada) if isinstance(entrada,str) else None
        if not m or not secrets.compare_digest(m[1],self.pin):
            self.tentativas[ip] = erros+[agora]
            return await ws.close(4001,'Confira o código e o apelido.')
        nome = m[2]
        if len(self.jogadores)>=8 or nome in self.jogadores:
            return await ws.close(4002,'Sala cheia ou apelido em uso.')
        self.jogadores[nome] = ws
        writer = None
        tarefas = []
        try:
            reader,writer=await asyncio.open_connection('127.0.0.1',self.porta)
            writer.write(f'SANTOS1 {self.pin} {nome}\n'.encode())
            await writer.drain()
            await self.lista()
            tarefas = [asyncio.create_task(t) for t in (self.receber(ws,nome,writer),self.estado(ws,reader))]
            await asyncio.wait(tarefas,return_when=asyncio.FIRST_COMPLETED)
        finally:
            for t in tarefas:
                t.cancel()
            await asyncio.gather(*tarefas,return_exceptions=True)
            if writer:
                writer.close()
            del self.jogadores[nome]
            self.mics.discard(nome)
            await self.lista()

def certificado_local(ip):
    """Certificado de servidor específico para o IP privado, sem instalar raízes."""
    host = ipaddress.IPv4Address(ip)
    if not host.is_private or host.is_unspecified or host.is_loopback or host.is_link_local:
        raise SystemExit('Informe o IPv4 privado da interface da rede local.')
    pasta = BASE.parent / '.santos-tls'
    pasta.mkdir(mode=0o700, exist_ok=True)
    cert = pasta / f'{host}.crt'
    chave = pasta / f'{host}.key'
    if not cert.exists() or not chave.exists() or subprocess.run(
            ['openssl','x509','-checkend','86400','-noout','-in',cert],capture_output=True).returncode:
        subprocess.run(['openssl','req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:prime256v1',
            '-nodes','-days','90','-keyout',chave,'-out',cert,'-subj',f'/CN={host}',
            '-addext',f'subjectAltName=IP:{host}','-addext','basicConstraints=critical,CA:FALSE',
            '-addext','extendedKeyUsage=serverAuth'],check=True)
        chave.chmod(0o600)
    print('Certificado local autoassinado:',cert,flush=True)
    subprocess.run(['openssl','x509','-noout','-fingerprint','-sha256','-in',cert],check=True)
    return cert,chave

async def main(args):
    tls = None
    if args.rede:
        args.ip = args.rede
        if not args.cert and not args.chave:
            args.cert,args.chave = certificado_local(args.ip)
    if args.cert and args.chave:
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(args.cert,args.chave)
    if args.ip!='127.0.0.1' and not tls:
        raise SystemExit('Use --cert e --chave para hospedar a sala em rede com HTTPS.')
    origens.update(args.origem)
    sala = Sala(str(secrets.randbelow(900000)+100000),args.interna)
    servidor = await asyncio.create_subprocess_exec('./santos','--sala-web',str(sala.porta),sala.pin,cwd=BASE.parent)
    try:
        for _ in range(100):
            await asyncio.sleep(.05)
            if servidor.returncode is not None:
                raise SystemExit('Não foi possível abrir a sala na porta interna.')
            try:
                _,writer=await asyncio.open_connection('127.0.0.1',sala.porta)
            except OSError:
                continue
            writer.close()
            break
        else:
            raise SystemExit('A sala não respondeu.')
        async with contextlib.AsyncExitStack() as stack:
            opts=dict(process_request=pagina,max_size=16384,compression=None,close_timeout=2)
            await stack.enter_async_context(serve(sala.entrar,args.ip,args.porta,ssl=tls,**opts))
            if args.rede:
                await stack.enter_async_context(serve(sala.entrar,'127.0.0.1',args.porta,**opts))
                print(f'Neste computador http://127.0.0.1:{args.porta}/',flush=True)
            print(f"{'https' if tls else 'http'}://{args.ip}:{args.porta}/   Código {sala.pin}",flush=True)
            await servidor.wait()
    finally:
        await encerrar(servidor)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ip',default='127.0.0.1')
    parser.add_argument('--porta',type=int,default=8787)
    parser.add_argument('--rede',metavar='IP_LOCAL')
    parser.add_argument('--origem',action='append',default=[])
    parser.add_argument('--interna',type=int,default=27841)
    parser.add_argument('--cert')
    parser.add_argument('--chave')
    try:
        asyncio.run(main(parser.parse_args()))
    except KeyboardInterrupt:
        pass
