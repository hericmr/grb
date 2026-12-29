#include "teste_gonzaga.h"
#include "teste_fps.h"
#include "teste_pm.h"
#include "teste_dev.h"
#include "teste_policia.h"
#include "teste_perseguicao.h"
#include "teste_guarda.h"
#include "teste_viatura.h"
#include <set>
#include "teste_direcao.h"
#include "teste_frota.h"
#include "teste_estuario.h"
#include "teste_fluxo.h"
#include "teste_cidade_viva.h"
#include "teste_operacao.h"
#include "teste_visual.h"
#include "teste_ponte.h"
#include "desempenho.h"
#include "teste_porchat.h"
#include "teste_topografia.h"
#include "teste_jogabilidade.h"
#include "teste_aparencia.h"
#include "gerar_pontos.h"
#include "teste_pontos.h"
#include "teste_setores.h"
#include "teste_natureza.h"
// Executa o mesmo pipeline GLES 3 sem janela para inspecionar as cenas.
int main(int argc,char **argv){
 usarPng=argc==2&&string(argv[1])=="--terreno-png";
 EGLDisplay d=eglGetDisplay(EGL_DEFAULT_DISPLAY);
 assert(eglInitialize(d,nullptr,nullptr));
 EGLint attr[]={EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,EGL_RENDERABLE_TYPE,EGL_OPENGL_ES3_BIT,EGL_DEPTH_SIZE,24,EGL_STENCIL_SIZE,8,EGL_NONE};
 EGLint n;EGLConfig conf;assert(eglChooseConfig(d,attr,&conf,1,&n)&&n);
 EGLint res[]={EGL_WIDTH,960,EGL_HEIGHT,540,EGL_NONE};
 auto surf=eglCreatePbufferSurface(d,conf,res);
 EGLint opts[]={EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE};
 auto ctx=eglCreateContext(d,conf,EGL_NO_CONTEXT,opts);
 assert(eglMakeCurrent(d,surf,surf,ctx));assert(iniciar());
 if(argc==2&&string(argv[1])=="--setores"){testarSetores();return 0;}
 if(argc==2&&string(argv[1])=="--cidade"){
  sessao();celular.fechar();reset();
  for(int t:{0,430,490,530,700,1000}){
   elapsed=t;quadro(.01,960,540);assert(ceu::programa.id&&glGetError()==GL_NO_ERROR);
  }
  driving=false;
  for(int i=0;i<2;i++){
   pos=cidade::locais[i].porta;tecla(13,1);tecla(13,0);assert(interior==i+1);
   quadro(.01,960,540);assert(glGetError()==GL_NO_ERROR);
   tecla(13,1);tecla(13,0);assert(!interior);
  }
  cerr<<"Clima e interiores GLES OK"<<endl;return 0;
 }
 if(argc==2&&string(argv[1])=="--gonzaga"){testarGonzaga();return 0;}
 if(argc==2&&string(argv[1])=="--dev"){testarDev();return 0;}
 if(argc==2&&string(argv[1])=="--pm"){galeriaPM();return 0;}
 if(argc==2&&string(argv[1])=="--fps"){testarFPS();return 0;}
 if(argc==2&&string(argv[1])=="--policia"){testarPolicia();testarRondaEGore();return 0;}
 if(argc==2&&string(argv[1])=="--guarda"){testarGuarda();return 0;}
 if(argc==2&&string(argv[1])=="--perseguicao"){testarPerseguicao();return 0;}
 if(argc==2&&string(argv[1])=="--ronda"){testarRondaEGore();return 0;}
 if(argc==2&&string(argv[1])=="--estuario"){testarEstuario();return 0;}
 if(argc==2&&string(argv[1])=="--frota"){fotosFrota();return 0;}
 if(argc==2&&string(argv[1])=="--frota-trafico"){compararFrota(false);return 0;}
 if(argc==2&&string(argv[1])=="--frota-lotada"){lotarFrota();return 0;}
 if(argc==2&&string(argv[1])=="--frota-fuga"){compararFrota(true);return 0;}
 if(argc>=2&&string(argv[1])=="--natureza"){testarNatureza(argc>2);return 0;}
 if(argc==2&&string(argv[1])=="--direcao"){testarDirecao();return 0;}
 if(argc==2&&string(argv[1])=="--viatura"){galeriaViatura();return 0;}
 if(argc==2&&string(argv[1])=="--cidade-viva-fotos"){fotosCidadeViva();return 0;}
 if(argc==2&&string(argv[1])=="--cidade-viva"){testarCidadeViva();return 0;}
 if(argc==2&&string(argv[1])=="--fluxo"){testarFluxo();return 0;}
 if(argc==2&&string(argv[1])=="--operacao"){testarOperacao();return 0;}
 if(argc==2&&string(argv[1])=="--porchat"){testarPorchat();return 0;}
 if(argc==2&&string(argv[1])=="--topografia"){testarTopografia();return 0;}
 if(argc==2&&string(argv[1])=="--jogabilidade"){testarJogabilidade();return 0;}
 if(argc==2&&string(argv[1])=="--aparencia"){galeriaAparencia();return 0;}
 if(argc==2&&string(argv[1])=="--quebra-mar"){galeriaQuebraMar();return 0;}
 if(argc==2&&string(argv[1])=="--gerar-pontos"){sessao();reset();quadro(.02,960,540);gerarPontos();return 0;}
 if(argc==2&&string(argv[1])=="--pontos"){galeriaPontos();return 0;}
 if(argc==2&&string(argv[1])=="--ponte"){testarPonte();return 0;}
 if(argc==2&&string(argv[1])=="--morros"){galeriaMorros();return 0;}
 if(argc==2&&string(argv[1])=="--visual"){galeriaVisual();return 0;}
 // Conta o que chegou ao renderizador, incluindo rodas e sombras.
 {
  campo.definir(pos,1,pos+P{1,0},1,60,16./9);
  auto medirCarro=[](double metros){
   gpu::triangulos=0;
   car(pos+P{metros,0},0,0x224488,0);
   gpu::enviar();
   return gpu::triangulos;
  };
  int perto=medirCarro(79);
  assert(perto>0&&medirCarro(81)==0&&medirCarro(250)==0);
  assert(campo.dentro(pos+P{0,99},campo.onibus)&&!campo.dentro(pos+P{0,101},campo.onibus));
  assert(campo.dentro(pos+P{64,0},campo.moto)&&!campo.dentro(pos+P{66,0},campo.moto));
  cerr<<"Carro a 79 m: "<<perto<<" triângulos. A 81 m e 250 m: zero."<<endl;
  gpu::triangulos=0;
 }
 if(argc==2&&string(argv[1])=="--desempenho"){medirCiclovia();return 0;}
 if(argc==2&&string(argv[1])=="--pessoas"){
  for(int fila=0;fila<4;fila++){
   glViewport(0,0,960,540);glClearColor(.70,.83,.89,1);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
   glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(35,960./540,.12,50);
   glMatrixMode(GL_MODELVIEW);glLoadIdentity();gluLookAt(3.7,0,1.15,0,0,.94,0,0,1);
   glScaled(1,-1,1);glEnable(GL_DEPTH_TEST);
   for(int i=0;i<4;i++){
    int look=(fila*4+i)%13;
    auto pose=misturar(1.,fila==3,0,0,0);
    glPushMatrix();glTranslated(0,(1.5-i)*1.01,0);
    person({},fila==3?1.2:-.3,0,look,0,false,&pose,0,true);
    glPopMatrix();
   }
   gpu::enviar();
   vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
   png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
   png_image_write_to_file(&im,("/tmp/pessoas-"+to_string(fila)+".png").c_str(),0,px.data(),-960*4,nullptr);
   assert(glGetError()==GL_NO_ERROR);
  }
  return 0;
 }
 assert(receber("WELCOME 0\nSPAWN 1 757 4110 -1.46 1 757 4110 -1.46 0 0\n"));
 assert(string(enviar()).find("POSE 1")==0);
 {
  // Atalhos de desenvolvedor removidos não devem teleportar nem criar viatura.
  P posInicial=pos;int modInicial=modelo;
  for(int k:{'z','3','p','k','g','i','o','y','t'}){tecla(k,1);tecla(k,0);}
  assert((pos-posInicial).len()<1e-6&&modelo==modInicial&&!marcador.ativo);
 }
 auto inicio=chrono::steady_clock::now();
 pair<char,void(*)()> cenas[]={
  {'i',[](){visitarAna();}},{'g',[](){visitGonzaga();}},{'t',[](){visitCanal(0);}},
  {'p',[](){plaza();}},{'o',[](){visitarCine();}},{'r',[](){reset();}},{'j',[](){gardens();}}
 };
 for(auto &[k,ir]:cenas){
  ir();quadro(.02,960,540);
  if(!usarPng){
   assert(tiles.empty()&&terreno::setores.size()>640&&terreno::setores.count({-80,-14})==1);
   assert(!terreno::listas.empty()&&terreno::listas.size()<=25);
  }
  vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  png_image_write_to_file(&im,("/tmp/gl-"+string(1,k)+".png").c_str(),0,px.data(),-960*4,nullptr);
  assert(glGetError()==GL_NO_ERROR);
 }
 {
  reset();driving=false;pos={882,4418};angle=camAngle=1.08;pe.piso=terreno::alturaSolo(pos);
  elapsed=2.4;quadro(.02,960,540);
  vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  png_image_write_to_file(&im,"/tmp/gl-praia.png",0,px.data(),-960*4,nullptr);
  assert(glGetError()==GL_NO_ERROR);
 }
 auto medir=[&](const char *etapa){
  glFinish();auto agora=chrono::steady_clock::now();
  cerr<<(usarPng?"PNG":"OSM")<<" "<<etapa<<" "<<chrono::duration<double,milli>(agora-inicio).count()<<" ms"<<endl;
  inicio=agora;
 };
 medir("6 cenas com captura");
 reset();
 P antes=pos;tecla('w',1);for(int i=0;i<6;i++)quadro(.08,960,540);
 medir("6 quadros em movimento");
 assert((pos-antes).len()>.1);
 tecla('w',0);
 visitarMuseuPesca();assert((pos-museu_pesca::centro).len()<30);
 cerr<<"Renderizador "<<glGetString(GL_RENDERER)<<endl;
 for(int i=0;i<marcos::total();i++){
  visitarMarco(i);
  P visita,carro;double a,b;
  marcos::posicoesVisita(i,visita,a,carro,b);
  assert((pos-visita).len()<.01);
  quadro(.02,960,540);glFinish();
  auto t=chrono::steady_clock::now();
  constexpr int amostras=12;
  for(int j=0;j<amostras;j++)quadro(.02,960,540);
  glFinish();
  double segundos=chrono::duration<double>(chrono::steady_clock::now()-t).count();
  assert(glGetError()==GL_NO_ERROR&&triangulosQuadro()>0);
  cerr<<marcos::slug(i)<<" "<<amostras/segundos<<" FPS "<<triangulosQuadro()<<" triângulos"<<endl;
 }
 cerr<<"GLES OK"<<endl;
}
