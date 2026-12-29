// Implementa as primitivas do cenário em WebGL 2 / GLES 3, com buffers por quadra.
#include <GLES3/gl3.h>
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <optional>
#include <random>
#include <sstream>
#include <vector>
#include <cassert>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/html5.h>
#else
#include <EGL/egl.h>
#define EMSCRIPTEN_KEEPALIVE
#endif
using namespace std;
using GLdouble=double;
enum { GL_COMPILE=90,GL_COMPILE_AND_EXECUTE,GL_MODELVIEW,GL_PROJECTION,GL_MODELVIEW_MATRIX,
 GL_PROJECTION_MATRIX,GL_FOG,GL_ALPHA_TEST,GL_POLYGON,GL_QUAD_STRIP,GL_QUADS };
struct Mat{
 double m[16]={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};
 Mat operator*(const Mat &b)const{
  Mat r;
  for(int i=0;i<16;i++){
   r.m[i]=0;for(int k=0;k<4;k++)r.m[i]+=m[i%4+k*4]*b.m[i/4*4+k];
  }
  return r;
 }
};
Mat proje,cam,obj;
vector<Mat> pilha;
int modo;
void glMatrixMode(int m){modo=m;}
void glLoadIdentity(){if(modo==GL_PROJECTION)proje={};else cam=obj=Mat{};}
void glPushMatrix(){pilha.push_back(obj);}
void glPopMatrix(){obj=pilha.back();pilha.pop_back();}
void glTranslated(double x,double y,double z){Mat t;t.m[12]=x;t.m[13]=y;t.m[14]=z;obj=obj*t;}
void glScaled(double x,double y,double z){Mat t;t.m[0]=x;t.m[5]=y;t.m[10]=z;obj=obj*t;}
void glRotated(double a,double x,double y,double z){
 double c=cos(a*M_PI/180),s=sin(a*M_PI/180),d=1-c;
 obj=obj*Mat{{c+x*x*d,y*x*d+z*s,z*x*d-y*s,0,x*y*d-z*s,c+y*y*d,z*y*d+x*s,0,x*z*d+y*s,y*z*d-x*s,c+z*z*d,0,0,0,0,1}};
}
void gluPerspective(double a,double aspect,double n,double f){
 double k=1/tan(a*M_PI/360);proje={{k/aspect,0,0,0,0,k,0,0,0,0,(n+f)/(n-f),-1,0,0,2*n*f/(n-f),0}};
}
void gluLookAt(double x,double y,double z,double X,double Y,double Z,int,int,int){
 X-=x;Y-=y;Z-=z;double h=hypot(X,Y),l=hypot(h,Z),a=Y/h,b=-X/h;
 cam={{a,b*Z/l,-X/l,0,b,-a*Z/l,-Y/l,0,0,h/l,-Z/l,0,0,0,0,1}};
 glTranslated(-x,-y,-z);cam=cam*obj;obj={};
}
void glGetDoublev(int k,double* p){
 Mat m=k==GL_PROJECTION_MATRIX?proje:cam*obj;copy(m.m,m.m+16,p);
}
bool gluProject(double x,double y,double z,double* m,double* p,int* vp,double* X,double* Y,double* Z){
 Mat a,b;copy(m,m+16,a.m);copy(p,p+16,b.m);Mat r=b*a;
 auto val=[&](int i){return x*r.m[i]+y*r.m[i+4]+z*r.m[i+8]+r.m[i+12];};
 double w=val(3);if(w<=0)return false;
 *X=(val(0)/w+1)*vp[2]/2;*Y=(val(1)/w+1)*vp[3]/2;*Z=(val(2)/w+1)/2;return true;
}
namespace gpu{
struct Vert{float x,y,z,u,v;unsigned char rgba[4];};
struct Parte{GLuint tex;int inicio,n;bool linha,limpa=false;}; // limpa: desenhada sem bruma
bool semBruma=false; // Vale para as partes da lista que está sendo gravada.
struct Malha{GLuint buf=0;vector<Parte> partes;};
map<int,Malha> listas;
Malha dinamica;
int triangulos=0,chamadas=0,objetos=0;
double simplificar=0; // Na próxima lista, funde vértices mais próximos que isto nos triângulos miúdos.
bool agrupar=false; // Na próxima lista, junta tudo o que usa a mesma textura. Só para peças opacas.
vector<Vert> vertices,forma;
Vert atual{};
GLuint programa,branco,textura;
int agua,aguaTempo,aguaCanal,aguaFaixa; // canais: ver agua_gl.h
int corte,tomBruma,densidade,distante,matriz,nevoa,lista,primitiva;
bool texturizado=false,fog=false,executar;
GLuint shader(int tipo,const char* fonte){
 GLuint id=glCreateShader(tipo);glShaderSource(id,1,&fonte,nullptr);glCompileShader(id);
 GLint ok;glGetShaderiv(id,GL_COMPILE_STATUS,&ok);
 if(!ok){char log[1024];glGetShaderInfoLog(id,sizeof log,nullptr,log);cerr<<log;abort();}
 return id;
}
void iniciar(){
 programa=glCreateProgram();
 glAttachShader(programa,shader(GL_VERTEX_SHADER,R"(#version 300 es
 layout(location=0) in vec3 pos;
 layout(location=1) in vec2 uv;
 layout(location=2) in vec4 cor;
 uniform mat4 mvp;
 uniform int agua;
 uniform float tempo;
 uniform vec4 canal; // comprimento, trecho que sobe até o mar, olho
 uniform vec3 faixa; // origem da malha e limites
 out vec4 tinta;
 out vec2 coord;
 const float nivelAgua=-1.78,cotaMar=-1.78,meia=1.84;
 float mar(float x){return canal.y>0.0?clamp(1.0-(canal.x-x)/canal.y,0.0,1.0):0.0;}
 void superficie(){
  float x=clamp(faixa.x+pos.x,faixa.y,faixa.z),y=pos.y;
  float a=sin(x*4.0+y*7.0+tempo*2.0),b=sin(y*12.0-x*2.0-tempo*1.6),d=sin(x*11.0+y*3.0+tempo);
  float w=.46*a+.32*b+.22*d,k=abs(y)/meia;
  float light=.84+.13*w-.32*k*k*k*k+.08*sin(x*.7);
  float shine=pow(max(0.0,.55+.42*w),7.0),t=mar(x);
  float longe=distance(vec2(x,y),canal.zw),espelho=.62*pow(longe/length(vec2(longe,4.2)),5.0);
  vec3 c=vec3(.13,.20,.15)*light;
  c+=(vec3(.56,.66,.68)*(.94+.10*w)-c)*espelho;
  c+=(vec3(.14,.52,.60)*light-c)*t+shine*(.07+.93*t);
  tinta=clamp(vec4(c,.56+.05*w+.35*max(t,espelho)),0.0,1.0);
  gl_Position=mvp*vec4(x,y*(1.0+.9*t),mix(nivelAgua,cotaMar,t)+.018*w*(1.0-t),1.0);
 }
 void brilho(){
  float i=faixa.x+pos.x,x=(i+.5)/21.0,y=1.62*sin(i*i*.00341+i*2.8)+.08*sin(tempo+i);
  float a=.5+.5*sin(i*43.33+tempo*2.0+y),l=.018+.15*a,s=.056*sin(i);
  int k=int(pos.y+.5);
  vec2 p=vec2(x,y)+(k==0?vec2(0.0):k==1?vec2(.012,-.006):k==2?vec2(.018+s,l):vec2(.011+s,l));
  tinta=vec4(.81,.90,.86,.008+.15*a*a*a*a*a);
  gl_Position=mvp*vec4(p,mix(nivelAgua,cotaMar,mar(x))+.041,1.0);
 }
 void main(){
  coord=uv;
  if(agua==1){superficie();return;}
  if(agua==2){brilho();return;}
  vec3 p=pos;
  if(agua==3)p.y+=.064*uv.x*uv.x*sin(8.0*tempo-4.0*uv.x)+uv.y*sin(tempo*6.0);
  gl_Position=mvp*vec4(p,1.0);tinta=cor;
 }
 )"));
 glAttachShader(programa,shader(GL_FRAGMENT_SHADER,R"(#version 300 es
 precision highp float;
 uniform sampler2D foto;
 uniform bool nevoa;
 uniform float densidade;
 uniform float distante;
 uniform float corte;
 uniform vec3 tomBruma;
 in vec4 tinta;
 in vec2 coord;
 out vec4 frag;
 void main(){
  // Folhas entre a câmera e o personagem somem com uma transição pontilhada.
  if(corte>0.0){
   float perto=(1.0/gl_FragCoord.w-corte)/(corte*.3+.01);
   float ponto=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
   if(perto<ponto)discard;
  }
  vec4 c=texture(foto,coord)*tinta;
  if(c.a<0.32 && tinta.a>0.99)discard;
  float f=nevoa?clamp((1.0/gl_FragCoord.w-14.0)/mix(220.0,61.0,densidade),0.0,1.0):0.0;
  // Prédios distantes de horizonte.h continuam visíveis além do alcance da bruma comum.
  if(distante>0.0)f=clamp((1.0/gl_FragCoord.w+2860.0)/3600.0,0.0,1.0);
  frag=vec4(mix(c.rgb,tomBruma,f),c.a);
 }
 )"));
 glLinkProgram(programa);glUseProgram(programa);
 agua=glGetUniformLocation(programa,"agua");aguaTempo=glGetUniformLocation(programa,"tempo");
 aguaCanal=glGetUniformLocation(programa,"canal");aguaFaixa=glGetUniformLocation(programa,"faixa");
 tomBruma=glGetUniformLocation(programa,"tomBruma");
 densidade=glGetUniformLocation(programa,"densidade");
 distante=glGetUniformLocation(programa,"distante");
 corte=glGetUniformLocation(programa,"corte");
 matriz=glGetUniformLocation(programa,"mvp");nevoa=glGetUniformLocation(programa,"nevoa");
 glGenTextures(1,&branco);glBindTexture(GL_TEXTURE_2D,branco);unsigned int pixel=~0u;
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,&pixel);
 glGenBuffers(1,&dinamica.buf);
 for(int i=0;i<3;i++)glEnableVertexAttribArray(i);
}
// Texturas que só ocupam a placa enquanto são usadas (texturas.h).
vector<unsigned char> sobDemanda;
void usarTextura(GLuint);
void descansarTexturas();
void desenhar(Malha &m,const Mat &modelo){
 Mat total=proje*cam*modelo;float mat[16];copy(total.m,total.m+16,mat);
 glUniformMatrix4fv(matriz,1,GL_FALSE,mat);glUniform1i(nevoa,fog);bool limpa=false;
 glBindBuffer(GL_ARRAY_BUFFER,m.buf);
 glVertexAttribPointer(0,3,GL_FLOAT,0,sizeof(Vert),0);
 glVertexAttribPointer(1,2,GL_FLOAT,0,sizeof(Vert),(void*)12);
 glVertexAttribPointer(2,4,GL_UNSIGNED_BYTE,1,sizeof(Vert),(void*)20);
 for(auto &b:m.partes){
  if(b.tex<sobDemanda.size()&&sobDemanda[b.tex])usarTextura(b.tex);
  glBindTexture(GL_TEXTURE_2D,b.tex?b.tex:branco);
  chamadas++;if(!b.linha)triangulos+=b.n/3;
  if(b.limpa!=limpa){limpa=b.limpa;glUniform1i(nevoa,fog&&!limpa);}
  glDrawArrays(b.linha?GL_LINES:GL_TRIANGLES,b.inicio,b.n);
 }
}
void enviar(){
 if(lista||vertices.empty())return;
 glBindBuffer(GL_ARRAY_BUFFER,dinamica.buf);
 glBufferData(GL_ARRAY_BUFFER,vertices.size()*sizeof(Vert),vertices.data(),GL_STREAM_DRAW);
 desenhar(dinamica,Mat{});vertices.clear();dinamica.partes.clear();
}
void estado(int k,bool ligar){
 if(k==GL_TEXTURE_2D){texturizado=ligar;return;}
 if(k==GL_ALPHA_TEST)return;
 if(k==GL_FOG&&lista){semBruma=!ligar;return;} // Como no OpenGL, a lista guarda a troca.
 enviar();
 if(k==GL_FOG){fog=ligar;return;}
 if(ligar)glEnable(k);else glDisable(k);
}
void cortar(double metros){enviar();glUniform1f(corte,float(metros));}
// Triângulos miúdos passam a usar o primeiro vértice de cada cubo de `lado` metros. Os que viram linha ou ponto somem.
void fundir(vector<Parte> &partes,double lado){
 size_t casas=1024;while(casas<vertices.size())casas*=2;
 vector<int> tabela(casas,-1);vector<array<int,3>> cubos;vector<Vert> donos,juntos;juntos.reserve(vertices.size());
 double limite=pow(max(.35,lado*7),2);
 auto dono=[&](const Vert &p){
  array<int,3> q{int(floor(p.x/lado)),int(floor(p.y/lado)),int(floor(p.z/lado))};
  size_t h=(q[0]*73856093u^q[1]*19349663u^q[2]*83492791u)&(casas-1);
  while(tabela[h]>=0&&cubos[tabela[h]]!=q)h=(h+1)&(casas-1);
  if(tabela[h]<0){tabela[h]=int(donos.size());cubos.push_back(q);donos.push_back(p);}
  return tabela[h];
 };
 auto longe=[&](const Vert &a,const Vert &b){return pow(a.x-b.x,2)+pow(a.y-b.y,2)+pow(a.z-b.z,2)>limite;};
 for(auto &p:partes){
  int inicio=int(juntos.size());
  if(p.linha)juntos.insert(juntos.end(),vertices.begin()+p.inicio,vertices.begin()+p.inicio+p.n);
  else for(int i=p.inicio;i+2<p.inicio+p.n;i+=3){
   Vert t[3]={vertices[i],vertices[i+1],vertices[i+2]};
   if(!longe(t[0],t[1])&&!longe(t[1],t[2])&&!longe(t[0],t[2])){
    int d[3];for(int k=0;k<3;k++){d[k]=dono(t[k]);auto &q=donos[d[k]];t[k].x=q.x;t[k].y=q.y;t[k].z=q.z;}
    if(d[0]==d[1]||d[1]==d[2]||d[0]==d[2])continue;
   }
   juntos.insert(juntos.end(),t,t+3);
  }
  p.inicio=inicio;p.n=int(juntos.size())-inicio;
 }
 vertices.swap(juntos);
}
// Triângulos de uma malha com índices, já nas coordenadas do cenário. Equivale a glBegin/glEnd.
void indexados(const Vert *v,const uint16_t *indices,size_t n){
 int inicio=int(vertices.size());if(!n)return;
 vertices.resize(inicio+n);Vert *fim=vertices.data()+inicio;
 for(size_t i=0;i<n;i++)fim[i]=v[indices[i]];
 GLuint tex=texturizado?textura:0;bool limpa=lista&&semBruma;
 auto &partes=(lista?listas[lista]:dinamica).partes;
 if(partes.empty()||partes.back().tex!=tex||partes.back().linha||partes.back().limpa!=limpa)partes.push_back({tex,inicio,0,false,limpa});
 partes.back().n+=int(n);
}
void apagar(int id){
 auto it=listas.find(id);if(it==listas.end())return;
 glDeleteBuffers(1,&it->second.buf);listas.erase(it);
}
}
void glNewList(int id,int acao){
 using namespace gpu;
 enviar();lista=id;semBruma=false;executar=acao==GL_COMPILE_AND_EXECUTE;glPushMatrix();obj={};
}
void glCallList(int id){
 gpu::objetos++;gpu::enviar();gpu::desenhar(gpu::listas.at(id),obj);
}
void glEndList(){
 using namespace gpu;
 auto &m=listas[lista];
 if(agrupar&&m.partes.size()>1){
  vector<Parte> grupos;vector<Vert> juntos;juntos.reserve(vertices.size());
  for(auto &p:m.partes)if(none_of(grupos.begin(),grupos.end(),[&](auto &g){return g.tex==p.tex&&g.linha==p.linha&&g.limpa==p.limpa;})){
   Parte g{p.tex,int(juntos.size()),0,p.linha,p.limpa};
   for(auto &q:m.partes)if(q.tex==g.tex&&q.linha==g.linha&&q.limpa==g.limpa)juntos.insert(juntos.end(),vertices.begin()+q.inicio,vertices.begin()+q.inicio+q.n);
   g.n=int(juntos.size())-g.inicio;grupos.push_back(g);
  }
  m.partes=grupos;vertices.swap(juntos);
 }
 if(simplificar>0)fundir(m.partes,simplificar);
 simplificar=0;agrupar=false;glGenBuffers(1,&m.buf);glBindBuffer(GL_ARRAY_BUFFER,m.buf);
 glBufferData(GL_ARRAY_BUFFER,vertices.size()*sizeof(Vert),vertices.data(),GL_STATIC_DRAW);
 vertices.clear();glPopMatrix();int id=lista;lista=0;if(executar)glCallList(id);
}
int glGenLists(int n){static int id=1;id+=n;return id-n;}
void glColor4d(double r,double g,double b,double a){
 int i=0;for(double v:{r,g,b,a})gpu::atual.rgba[i++]=static_cast<unsigned char>(clamp(v,0.,1.)*255);
}
void glColor3d(double r,double g,double b){glColor4d(r,g,b,1);}
void glTexCoord2d(double u,double v){gpu::atual.u=u;gpu::atual.v=v;}
void glVertex3d(double x,double y,double z){
 using namespace gpu;
 auto t=[&](int j){return x*obj.m[j]+y*obj.m[j+4]+z*obj.m[j+8]+obj.m[j+12];};
 atual.x=t(0);atual.y=t(1);atual.z=t(2);forma.push_back(atual);
}
void glBegin(int tipo){gpu::primitiva=tipo;gpu::forma.clear();}
void glEnd(){
 using namespace gpu;
 int n=forma.size(),inicio=vertices.size();if(!n)return;
 auto tri=[&](int a,int b,int c){vertices.push_back(forma[a]);vertices.push_back(forma[b]);vertices.push_back(forma[c]);};
 switch(primitiva){
 case GL_QUADS:for(int i=0;i+3<n;i+=4){tri(i,i+1,i+2);tri(i,i+2,i+3);}break;
 case GL_QUAD_STRIP:case GL_TRIANGLE_STRIP:for(int i=2;i<n;i++)tri(i-2,i-1,i);break;
 case GL_POLYGON:case GL_TRIANGLE_FAN:for(int i=2;i<n;i++)tri(0,i-1,i);break;
 // Sem estes casos, um contorno vira triângulos soltos e desalinha o resto da quadra.
 case GL_LINE_LOOP:case GL_LINE_STRIP:
  for(int i=1;i<n;i++){vertices.push_back(forma[i-1]);vertices.push_back(forma[i]);}
  if(primitiva==GL_LINE_LOOP&&n>2){vertices.push_back(forma[n-1]);vertices.push_back(forma[0]);}
  break;
 default:vertices.insert(vertices.end(),forma.begin(),forma.end());
 }
 GLuint tex=texturizado?textura:0;bool linha=primitiva==GL_LINES||primitiva==GL_LINE_LOOP||primitiva==GL_LINE_STRIP,limpa=lista&&semBruma;
 auto &partes=(lista?listas[lista]:dinamica).partes;
 if(partes.empty()||partes.back().tex!=tex||partes.back().linha!=linha||partes.back().limpa!=limpa)partes.push_back({tex,inicio,0,linha,limpa});
 partes.back().n+=int(vertices.size())-inicio;
}
#define glEnable(k) gpu::estado(k,true)
#define glDisable(k) gpu::estado(k,false)
#define glBindTexture(k,id) (gpu::textura=(id))
#define glVertex2f(x,y) glVertex3d(x,y,0)
#define glColor4f glColor4d
#define glAlphaFunc(...)
#define glFogi(...)
#define glFogf(...)
#define glFogfv(...)
#define glLineWidth(...)
#define glDepthMask(...) (gpu::enviar(),glDepthMask(__VA_ARGS__))
#define glDepthFunc(...) (gpu::enviar(),glDepthFunc(__VA_ARGS__))
#define glColorMask(...) (gpu::enviar(),glColorMask(__VA_ARGS__))
