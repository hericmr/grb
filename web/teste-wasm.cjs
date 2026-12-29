// Exercita o binário real em Node, substituindo apenas as chamadas do dispositivo gráfico.
const fs=require('node:fs'),assert=require('node:assert/strict')
let desenhos=0
const gl=new Proxy({
 getSupportedExtensions:()=>[],getExtension:()=>null,
 getParameter:k=>k===2978?[0,0,960,540]:0,
 getProgramParameter:(_,k)=>k===35714?1:0,getShaderParameter:()=>1,getError:()=>0,
 drawArrays(){desenhos++}
},{get:(o,k)=>k in o?o[k]:k.startsWith('create')?()=>({}):()=>{}})
const canvas={getContext:()=>gl,width:960,height:540}
gl.canvas=canvas
global.window=global
global.location={href:'http://localhost/',pathname:'/'}
global.document={currentScript:{src:'http://localhost/motor.js'},querySelector:()=>canvas,createElement:()=>({getContext:()=>({fillRect(){},fillText(){},beginPath(){},moveTo(){},quadraticCurveTo(){},stroke(){}})})}
global.WebGLRenderingContext=class{};global.WebGL2RenderingContext=Object
global.Image=class{}
async function testar(){
 const motor=require('./motor.js')
 const ler=nome=>new Uint8Array(fs.readFileSync(__dirname+'/motor.'+nome)).buffer
 const modulo=new WebAssembly.Module(ler('wasm'))
 const instantiateWasm=(imports,pronto)=>pronto(new WebAssembly.Instance(modulo,imports),modulo)
 const m=await motor({canvas,instantiateWasm,getPreloadedPackage:()=>ler('data')})
 assert.equal(m._iniciar(),1)
 m._sessao()
 const receber=m.cwrap('receber','number',['string'])
 const quadro=()=>m.UTF8ToString(m._quadro(.06,960,540))
 const tocar=c=>{m._tecla(c.charCodeAt(0),1);m._tecla(c.charCodeAt(0),0)}
 const estadoWeb=()=>quadro().split('\n')[0].split(' ')
 for(let i=0;i<4;i++)quadro()
 const origem=estadoWeb()
 // Partida salva: o texto exportado volta ao mesmo ponto. Texto inválido é recusado.
 const salvo=m.UTF8ToString(m._salvar()),restaurar=m.cwrap('restaurar','number',['string'])
 assert.equal(salvo,'')
 assert.equal(restaurar('GRB 2 lixo'),0)
 // Atalhos de desenvolvedor (Z, 3, P, K, G, I, O, Y, T) desativados no jogo.
 for(const devKey of ['z','3','p','k','g','i','o','y','t'])tocar(devKey)
 const aposDev=estadoWeb()
 assert.deepEqual(aposDev.slice(0,2),origem.slice(0,2))
 assert.equal(aposDev[56],'-1')
 assert.equal(aposDev[46],'0')
 assert.deepEqual(origem.slice(23,26),['1','1','1'])
 assert.ok(Math.abs(Number(origem[30])-731)<3)
 m._apontar(1100,588)
 assert.deepEqual(estadoWeb().slice(25,28).filter((_,i)=>i!==1),['0','1'])
 m._tecla(119,1);m._mirar(50,-10)
 for(let i=0;i<6;i++)quadro()
 m._tecla(119,0)
 const pedal=estadoWeb()
 assert.ok(+pedal[3]>0&&pedal[2]!==origem[2])
 m._tecla(32,1);for(let i=0;i<6;i++)quadro();m._tecla(32,0)
 tocar('\r');assert.equal(estadoWeb()[23],'0')
 // Selecionar e alternar armas (automaticamente em primeira pessoa) e disparar.
 for(const id of [1,2,3,4,5,6,0]){tocar('7');assert.equal(+estadoWeb()[13],id)}
 tocar('1');assert.equal(estadoWeb()[8],'12')
 m._tecla(7,1);quadro();m._tecla(7,0)
 assert.equal(estadoWeb()[14],'11')
 tocar('r');assert.ok(+estadoWeb()[18]>0)
 const alerta=estadoWeb()
 assert.ok(+alerta[57]===0&&alerta.length>=65)
 tocar('0');assert.equal(estadoWeb()[13],'0')
 // Mapa sem teleporte por clique.
 const antesMapa=estadoWeb()
 tocar('m');assert.equal(estadoWeb()[10],'1')
 assert.match(m.UTF8ToString(m._itinerario()),/\d+ \|/)
 m._apontar(1096,291);assert.equal(estadoWeb()[10],'1')
 assert.deepEqual(estadoWeb().slice(0,2),antesMapa.slice(0,2))
 m._tecla(27,1);m._tecla(27,0);assert.equal(estadoWeb()[10],'0')
 m._sessao()
 assert.equal(receber('WELCOME 0\nSPAWN 1 757 4110 -1.46 1 757 4110 -1.46 0 0\nPLAYER 1 Lua 100 0 0 757 4102 -1.46 1 757 4102 -1.46 0 0\n'),1)
 assert.match(m.UTF8ToString(m._enviar()),/^POSE 1/)
 m._tecla(119,1)
 let estado
 for(let j=0;j<6;j++)estado=quadro()
 assert.ok(Number(estado.split(' ')[3])>1)
 assert.ok(desenhos>100)
 const sala=await motor({canvas,instantiateWasm,getPreloadedPackage:()=>ler('data')})
 sala._abrirSala()
 const adicionar=sala.cwrap('adicionar','number',['string','number'])
 const comando=sala.cwrap('comando','number',['number','string'])
 const lerSala=id=>sala.UTF8ToString(sala._mensagens(id))
 assert.equal(adicionar('Lua',2),0)
 assert.equal(adicionar('Lua',2),-1)
 assert.equal(adicionar('Sol',5),1)
 sala._simular()
 const inicio=lerSala(0)
 assert.match(inicio,/WELCOME 0\nSPAWN 1/)
 assert.match(inicio,/\nBUS /)
 assert.match(inicio,/\nWALK /)
 const contarPedestres=msg=>(msg.match(/^WALK(.*)$/m)[1].trim().split(/\s+/).filter(Boolean).length)/8
 assert.ok(contarPedestres(inicio)<=12)
 m._sessao()
 assert.equal(receber(inicio),1)
 assert.match(lerSala(1),/PLAYER 0 Lua/)
 assert.equal(comando(1,'POSE 1 757 4102 -1.46 0 757 4102 -1.46 0 1\nFIRE 1 10\n'),1)
 sala._simular()
 const estadoSala=lerSala(0)
 assert.match(estadoSala,/SHOT 1 /)
 assert.match(estadoSala,/PLAYER 1 Sol 100 0 5 757.0000 4102.0000/)
 assert.equal(receber(estadoSala),1)
 // Posiciona o ombro a dois metros de um pedestre e acompanha a fuga.
 const buscar=(msg,look)=>msg.match(/^WALK (.*)$/m)[1].trim().split(/\s+/).map(Number)
   .reduce((ws,v,i)=>{if(i%8===0)ws.push([]);ws.at(-1).push(v);return ws},[])
   .find(w=>look===undefined||w[4]===look)
 let alvo=buscar(inicio)
 for(const cabeca of [false,true]){
  const [x,y,,,look]=alvo
  const altura=(cabeca?1.66:1.1)*(.90+(look%12)*.014)
  const inc=((altura-1.57)*16.18/4.18+.29)/14
  assert.equal(comando(0,`POSE 1 ${x-2} ${y-.48*12/16.18} 0 0 757 4102 0 0 1\nFIRE 1 6 ${inc} 0\n`),1)
  const tiro=lerSala(0)
  assert.match(tiro,/HIT/)
  assert.match(tiro,cabeca?/SHOT 0 .* [23] \d+ [\d.]+ [\d.]+\n/:/SHOT 0 .* 1 \d+ [\d.]+ [\d.]+\n/)
  assert.equal(receber(tiro),1)
  let frame
  for(let j=0;j<7;j++){
   sala._simular()
   const msg=lerSala(0)
   if(/^WALK /m.test(msg))frame=msg
  }
  alvo=buscar(frame,look)
  assert.equal(alvo[7]>0,cabeca)
  assert.equal(receber(frame),1)
 }
 // O mapa inteiro vale nas salas. Fora do terreno a posição continua recusada.
 assert.equal(comando(1,'POSE 1 -500 4320 0 1 -500 4320 0 10 0\n'),1)
 assert.equal(comando(1,'POSE 1 -30000 4320 0 1 -30000 4320 0 10 0\n'),0)
 sala._remover(1)
 assert.match(lerSala(0),/LEFT Sol 1/)
 assert.equal(adicionar('Mar',3),1)
 for(let i=2;i<8;i++)assert.equal(adicionar('Teste'+i,0),i)
 assert.equal(adicionar('Extra',0),-1)
 for(let i=0;i<60;i++){
  sala._simular()
  for(let id=0;id<8;id++){
   const msg=lerSala(id)
   if(/^WALK/m.test(msg))assert.ok(contarPedestres(msg)<=48)
  }
 }
 console.log('WebAssembly OK. Chamadas de desenho:',desenhos)
}
testar().catch(e=>{console.error(e);process.exitCode=1})
