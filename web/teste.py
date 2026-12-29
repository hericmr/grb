"""Teste de integração com dois clientes independentes e voz sintética."""
import asyncio,json,math,struct,re,sys,urllib.request,os,time,signal
from pathlib import Path
from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed
ROOT=Path(__file__).resolve().parent

async def receber(ws,cond):
    async with asyncio.timeout(20):
        while True:
            msg=await ws.recv()
            if cond(msg):
                return msg

def evento(m):
    return isinstance(m,str) and m.startswith('{')

async def teste():
    proc=await asyncio.create_subprocess_exec(sys.executable,'sala.py','--porta','18787','--interna','28741','--origem','https://teste.github.io',cwd=ROOT,
        stdout=asyncio.subprocess.PIPE)
    try:
        line=(await asyncio.wait_for(proc.stdout.readline(),10)).decode()
        url,pin=line.split()[0],line.split()[-1]
        for path in ('','jogo.js','mic.js','estilo.css','orla.jpg','motor.js','motor.data','motor.wasm','dados/mapa.png'):
            with urllib.request.urlopen(url+path,timeout=3) as resp:
                if path=='motor.wasm':assert resp.headers.get_content_type()=='application/wasm'
                assert resp.status==200 and len(resp.read())>250
        def abrir():
            return connect(url.replace('http:','ws:')+'jogar',origin='https://teste.github.io',compression=None,max_queue=2)
        async with abrir() as invalido:
            await invalido.send('000000 Teste')
            try:await invalido.recv()
            except ConnectionClosed:assert invalido.close_code==4001
            else:raise AssertionError
        async with abrir() as a, abrir() as b:
            await a.send(pin+' Lua')
            await b.send(pin+' Sol')
            def dupla(m):
                return isinstance(m,str) and ' Lua ' in m and ' Sol ' in m and 'PLAYER ' in m
            await asyncio.gather(receber(a,dupla),receber(b,dupla))
            print('Dois jogadores no mesmo mundo')
            await a.send('POSE 1 757 4110 -1.46 1 757 4110 -1.46 7 0\n')
            await receber(b,lambda m:dupla(m) and '757.0000 4110.0000' in m)
            await a.send(json.dumps({'para':'Sol','rtc':{'ice':{'candidate':'teste'}}}))
            await receber(b,lambda m:evento(m) and json.loads(m).get('de')=='Lua')
            await a.send('mic 1')
            await receber(b,lambda m: evento(m) and 'Lua' in json.loads(m)['voz'])
            pcm=struct.pack('<320h',*(int(1500*math.sin(i*.15)) for i in range(320)))
            await a.send(pcm)
            await receber(b,lambda m:m==b'\3Lua'+pcm)
            await a.send('mic 0')
            await a.send(pcm)
            await receber(b,lambda m: evento(m) and not json.loads(m)['voz'])
            for i in range(3):
                m=await b.recv()
                assert m!=b'\3Lua'+pcm
            await b.send('mic 1')
            await b.send(pcm)
            await receber(a,lambda m:m==b'\3Sol'+pcm)
            print('Comandos, voz bidirecional e mute verificados')
            await b.close()
            await receber(a,lambda m:evento(m) and json.loads(m)['sala']==['Lua'])
            await receber(a,lambda m:isinstance(m,str) and 'PLAYER ' in m and ' Sol ' not in m)
            print('Saída verificada')
    finally:
        if proc.returncode is None:
            proc.send_signal(signal.SIGINT)
        await asyncio.wait_for(proc.wait(),10)
asyncio.run(teste())
