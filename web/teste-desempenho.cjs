// Simula o relógio do navegador para validar os limites sem depender da GPU.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const vm=require('node:vm')
const arquivo=fs.readFileSync(__dirname+'/jogo.js','utf8')
const trecho=arquivo.slice(arquivo.indexOf('const medirDesempenho='),arquivo.indexOf('function aviso('))
function executar(search){
 const mensagens=[]
 let economias=0
 const c=vm.createContext({location:{search},URLSearchParams,document:{hidden:false},pausado:false,emMapa:false,
  canvas:{width:1280,height:720},jogo:{_economizar:()=>economias++,_triangulosQuadro:()=>30000,HEAPU8:{byteLength:1048576}},
  console:{info:(...args)=>mensagens.push(args)}})
 vm.runInContext(trecho,c)
 let tempo=1
 c.medirQuadro(tempo,0)
 function avancar(n,dt){
  for(let i=0;i<n;i++)c.medirQuadro(tempo+=dt,dt)
  return +vm.runInContext('escala3D',c).toFixed(2)
 }
 assert.equal(avancar(20,50),1)
 const fixa=search.includes('resolucaoFixa')
 assert.equal(avancar(20,50),fixa?1:.75)
 assert.equal(avancar(40,50),fixa?1:.5)
 assert.equal(economias,0)
 assert.equal(avancar(200,50),fixa?1:.5)
 assert.equal(economias,fixa?0:1)
 assert.equal(avancar(1,3000),fixa?1:.5)
 assert.equal(avancar(2200,16),1)
 c.pausado=true
 assert.equal(avancar(100,50),1)
 assert.equal(mensagens.length>0,search.includes('desempenho'))
}
// Pouco abaixo de 60: alivia até 80% e volta. Se não adianta, como numa tela de 50 Hz, devolve a nitidez.
{
 const c=vm.createContext({location:{search:''},URLSearchParams,document:{hidden:false},pausado:false,emMapa:false,canvas:{},jogo:{_economizar(){}},console})
 vm.runInContext(trecho,c);let tempo=1;c.medirQuadro(tempo,0)
 const andar=(s,dt)=>{for(let i=0;i<s*1000/dt;i++)c.medirQuadro(tempo+=dt,dt);return +vm.runInContext('escala3D',c).toFixed(2)}
 assert.equal(andar(3.2,21),.9)
 assert.equal(andar(3.2,21),.8)
 assert.equal(andar(30,16),1)
 andar(70,16);assert.equal(andar(15,20),1);assert.equal(andar(30,20),1)
}
executar('')
executar('?desempenho')
executar('?resolucaoFixa&desempenho')
console.log('Ajuste de resolução e medição OK')
// No perfil de 30 quadros, 30 por segundo é o ritmo certo e a resolução não cai. Desligado, nada muda.
for(const [ajuste,dt,espera] of [['perfil=0',33.3,1],['perfil=0',60,.5],['automatico=false',50,1]]){
 const c=vm.createContext({location:{search:''},URLSearchParams,document:{hidden:false},pausado:false,emMapa:false,canvas:{},jogo:{_economizar(){}},console})
 vm.runInContext(trecho,c);vm.runInContext(ajuste,c);let tempo=1;c.medirQuadro(tempo,0)
 for(let i=0;i<20000/dt;i++)c.medirQuadro(tempo+=dt,dt)
 assert.equal(+vm.runInContext('escala3D',c).toFixed(2),espera,ajuste+' '+dt)
}
{
 const r=require('./painel.js').resumo([...Array(198).fill(10),50,50])
 assert.equal(r.baixo,20);assert.equal(r.p95,10);assert.equal(r.p99,10);assert.equal(r.media,10.4)
}
console.log('Perfis e painel OK')
