// A imagem pode terminar de carregar depois da saída da quadra.
#ifdef __EMSCRIPTEN__
EM_JS(void,imagemWeb,(unsigned id,const char* nome),{
 const gl=GLctx,tex=GL.textures[id],name=UTF8ToString(nome);
 function upload(image){
  if(GL.textures[id]!==tex)return;
  gl.bindTexture(gl.TEXTURE_2D,tex);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
  gl.generateMipmap(gl.TEXTURE_2D);
  // Tamanho na placa, com as reduções, para o limite de memória.
  const peso=Module['pesoTexturas']||(Module['pesoTexturas']=new Map());
  peso.set(id,Math.round(image.width*image.height*16/3));
  const aniso=gl.getExtension('EXT_texture_filter_anisotropic')||gl.getExtension('WEBKIT_EXT_texture_filter_anisotropic');
  if(aniso)gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
 }
 if(name==='mochila'||name==='maclixo'){
  const bag=name==='mochila',c=document.createElement('canvas');
  c.width=bag?256:768;c.height=bag?128:144;
  const g=c.getContext('2d');
  g.fillStyle=bag?'#ec0929':'#bd0e15';g.fillRect(0,0,c.width,c.height);
  if(bag){
   g.font='italic 900 80px sans-serif';g.fillStyle='white';g.fillText('iFoda',25,83);
   g.strokeStyle='white';g.lineWidth=7;g.beginPath();g.moveTo(62,93);g.quadraticCurveTo(104,133,152,93);g.stroke();
   upload(c);
  }else{
   const arcos=new Image();
   g.font='italic 900 128px sans-serif';g.fillStyle='#fc0';g.fillText('ac',234,117);
   g.fillStyle='white';g.fillText('Lixo',380,117);
   arcos.onload=()=>{g.drawImage(arcos,105,10,124,108);upload(c)};
   arcos.src='dados/maclixo-m.png';
  }
 }else if(name==='ondas'||name.startsWith('linha-')){
  const canvas=document.createElement('canvas');
  canvas.width=512;canvas.height=name==='ondas'?512:80;
  const c=canvas.getContext('2d');
  if(name==='ondas'){
   c.fillStyle='#817d72';c.fillRect(0,0,512,512);
   for(let j=0;j<40;j++)for(let i=-1;i<60;i++){
    let x=(i+.5*(j%2))/60,y=j/40;
    c.fillStyle=Math.cos(4*Math.PI*y+1.55*Math.sin(2*Math.PI*x))>.38?'#302e2b':'#e9e4d5';
    c.fillRect(x*512,y*512,8,12);
   }
  }else{
   c.fillStyle='#111818';c.fillRect(0,0,512,80);
   c.font='bold 58px sans-serif';c.fillStyle='#ffc241';c.fillText(name.slice(6)+'  SANTOS',14,60);
  }
  upload(canvas);
 }else{
  const endereco='dados/'+name+'.png'+(name==='pm'?'?v=22uniforme':name==='pessoas'?'?v=21':'');
  const pronta=image=>{
   if(typeof requestAnimationFrame!=='function'){upload(image);return}
   const fila=Module['filaTexturas']||(Module['filaTexturas']=[]);
   const tarefa=()=>{upload(image);if(image.close)image.close()};
   if(name==='bodhi'||name==='moradores')fila.unshift(tarefa);else fila.push(tarefa);
   if(fila.length===1)requestAnimationFrame(function enviar(){
    fila.shift()();
    if(fila.length)requestAnimationFrame(enviar);
   });
  };
  // Aberta fora do fio do jogo: assim uma textura nova não trava o quadro em que chega.
  const comum=()=>{
   const image=new Image();
   image.decoding='async';image.onload=()=>pronta(image);
   image.onerror=()=>console.warn('Textura ausente',name);
   image.src=endereco;
  };
  if(typeof createImageBitmap!=='function')comum();
  else fetch(endereco).then(r=>{if(!r.ok)throw Error(r.status);return r.blob()})
   .then(b=>createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'})).then(pronta,comum);
 }
});
EM_JS(double,bytesTexturas,(void),{let t=0;for(const n of (Module['pesoTexturas']||new Map()).values())t+=n;return t});
EM_JS(void,esquecerTextura,(unsigned id),{const p=Module['pesoTexturas'];if(p)p.delete(id)});
#else
double bytesTexturas(){return 0;}
void esquecerTextura(unsigned){}
#include <png.h>
void imagemWeb(unsigned,const char *nome){
 png_image im{};im.version=PNG_IMAGE_VERSION;
 if(!png_image_begin_read_from_file(&im,("dados/"+string(nome)+".png").c_str()))return;
 im.format=PNG_FORMAT_RGBA;vector<unsigned char> bytes(PNG_IMAGE_SIZE(im));
 if(png_image_finish_read(&im,nullptr,bytes.data(),0,nullptr)){
  glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,im.width,im.height,0,GL_RGBA,GL_UNSIGNED_BYTE,bytes.data());glGenerateMipmap(GL_TEXTURE_2D);
  glTexParameterf(GL_TEXTURE_2D,0x84FE,8);
 }
 png_image_free(&im);
}
#endif
void texturaVazia(){
 unsigned pixel=0xff928b82;
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,&pixel);
}
// As texturas dos lugares são muitas. Cada uma é pedida no primeiro uso e solta depois de um tempo parada.
namespace gpu{
struct Pedida{string nome;double uso=0;};
map<GLuint,Pedida> pedidas;
int naPlaca=0;
double agora(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
double instante=agora();
void usarTextura(GLuint id){
 auto &t=pedidas[id];t.uso=instante;
 if(sobDemanda[id]==2)return;
 sobDemanda[id]=2;naPlaca++;(glBindTexture)(GL_TEXTURE_2D,id);imagemWeb(id,t.nome.c_str());
}
void descansarTexturas(){
 double t=agora();if(t<instante+1)return;
 instante=t;
 // Só solta o que está parado há um tempo: quem vai e volta não recarrega tudo.
 constexpr double parada=30;constexpr int porVez=6;
 if(bytesTexturas()<=qualidade::limiteTexturas())return;
 vector<pair<double,GLuint>> paradas;
 for(auto &[id,p]:pedidas)if(sobDemanda[id]==2&&instante-p.uso>parada)paradas.push_back({p.uso,id});
 sort(paradas.begin(),paradas.end());
 for(int k=0;k<min(porVez,int(paradas.size()));k++){
  GLuint id=paradas[k].second;esquecerTextura(id);
  (glBindTexture)(GL_TEXTURE_2D,id);
  for(int nivel=11;nivel;nivel--)glTexImage2D(GL_TEXTURE_2D,nivel,GL_RGBA,0,0,0,GL_RGBA,GL_UNSIGNED_BYTE,nullptr);
  texturaVazia();sobDemanda[id]=1;naPlaca--;
 }
}
}
GLuint texturaWeb(string nome,bool repetir){
 GLuint id;glGenTextures(1,&id);(glBindTexture)(GL_TEXTURE_2D,id);
 texturaVazia();
 for(auto k:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,k,repetir?GL_REPEAT:GL_CLAMP_TO_EDGE);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
 if(nome.rfind("marco-",0)==0){
  if(gpu::sobDemanda.size()<=id)gpu::sobDemanda.resize(id+1);
  gpu::sobDemanda[id]=1;gpu::pedidas[id]={nome};return id;
 }
 imagemWeb(id,nome.c_str());return id;
}
