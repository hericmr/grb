// Teste isolado do processador sem ativar dispositivos de áudio.
const assert=require('node:assert/strict')
global.AudioWorkletProcessor=class {}
global.registerProcessor=(name,Processor)=>{global.Processor=Processor}
require('./mic.js')
for(const rate of [44100,48000]){
 global.sampleRate=rate
 const mic=new Processor()
 const pacotes=[]
 mic.port={postMessage:b=>pacotes.push(new Int16Array(b.slice(0)))}
 for(let i=0;i<rate;i+=128){
  const input=Float32Array.from({length:Math.min(rate-i,128)},(_,j)=>.5*Math.sin((i+j)*440*2*Math.PI/rate))
  mic.process([[input]])
 }
 assert.equal(pacotes.length,50)
 for(const p of pacotes){
  assert.equal(p.byteLength,640)
  assert.ok(Math.max(...p)>15500)
 }
}
console.log('Áudio de 44,1 e 48 kHz convertido em 50 pacotes de 20 ms por segundo.')
