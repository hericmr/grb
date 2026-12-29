// Malhas CC0 de Kayque Rotondo, convertidas por personagens.py.
// A pose atual do Santos3D controla a pele, inclusive na bicicleta e na moto.
namespace pessoas {
struct Vetor {float x,y,z;};
struct Vertice {
 Vetor pos;
 float u,v;
 unsigned char junta[4];
 float peso[4];
};
static_assert(sizeof(Vertice)==40);
struct Modelo {
 Vetor centro[11];
 vector<Vertice> vertices;
 vector<uint16_t> indices;
 unsigned corpo;
};
struct Colecao {
 vector<Modelo> modelos;
 GLuint atlas;
 explicit Colecao(string nome){
  ifstream arq("dados/"+nome+".bin",ios::binary);
  auto ler=[&](auto *p,size_t n=1){
   if(!arq.read(reinterpret_cast<char*>(p),n*sizeof(*p)))throw runtime_error("Erro lendo "+nome+".bin");
  };
  unsigned total;ler(&total);
  if((nome=="pm"?total!=1:total<2)||total>16)throw runtime_error("Atlas de pessoas inválido");
  modelos.resize(total*2);
  for(auto &m:modelos){
   unsigned nv,ni;ler(&nv);ler(&ni);ler(&m.corpo);
   if(nv>65535||ni>100000||ni%3||m.corpo>ni||m.corpo%3)throw runtime_error("Malha inválida");
   ler(m.centro,11);
   m.vertices.resize(nv);m.indices.resize(ni);
   ler(m.vertices.data(),nv);ler(m.indices.data(),ni);
   for(auto i:m.indices)if(i>=nv)throw runtime_error("Índice inválido");
   for(auto &v:m.vertices)for(auto j:v.junta)if(j>=11)throw runtime_error("Junta inválida");
  }
  atlas=material(nome);
 }
};
Colecao &colecao(bool pm){
 static Colecao civis("pessoas");
 if(!pm)return civis;
 static Colecao uniforme("pm");return uniforme;
}
// Com capacete, a aba do boné da PM sai do desenho.
bool abaDoBone(const Modelo &m,size_t tri){
 for(int j=0;j<3;j++){auto &p=m.vertices[m.indices[tri+j]].pos;if(p.x>.135f&&p.z>1.65f)return true;}
 return false;
}
// A guarda municipal usa a malha da PM com o atlas azul de gerar_guarda.py.
bool fardaAzul=false;
struct Farda{
 bool antes=fardaAzul;
 Farda(bool azul){fardaAzul=azul;}
 ~Farda(){fardaAzul=antes;}
};
// A partir daqui, a aparência é um traje de trajes.h: a malha é de `malhaDoTraje` e a pintura, do atlas dos moradores.
constexpr int primeiroTraje=1000;
int malhaDoTraje(int look);int totalDeTrajes();
GLuint atlasDe(const Colecao &banco,bool pm,int look=0){
 if(!pm&&look>=primeiroTraje){static GLuint moradores=material("moradores");return moradores;}
 if(!pm||!fardaAzul)return banco.atlas;
 static GLuint azul=material("gm");return azul;
}
size_t malhaDe(int look,bool pm,size_t total){
 if(pm||!look)return 0;
 return look>=primeiroTraje?malhaDoTraje(look):1+(unsigned(look)-1)%(total-1);
}
// Leva a coordenada do atlas comum para a célula do traje.
struct Celula{
 double a=1,b=0,c=1,d=0;
 Celula(int look,bool pm,size_t malha){
  if(pm||look<primeiroTraje)return;
  int i=look-primeiroTraje,linhas=(totalDeTrajes()+7)/8;malha%=13;
  a=.5;b=(i%8-double(malha%4))/8;c=4./linhas;d=(i/8-double(malha/4))/linhas;
 }
 void usar(float u,float v)const{glTexCoord2d(u*a+b,v*c+d);}
};
// Movimentos que saem do plano da caminhada: braços que abrem e cruzam, cabeça, tronco e pernas. Em graus.
struct Extra{double abre[2]{},cruza[2]{},perna[2]{},vira=0,acena=0,inclina=0,torce=0;};
const Extra *extra=nullptr;
bool silhueta=false; // Sombras: basta a malha simples, porque a borda é desfocada.
// Só a cabeça do modelo, com boné e rosto, na altura original.
void desenharCabeca(int look,bool pm,bool semAba=false){
 auto &banco=colecao(pm);
 const size_t malha=malhaDe(look,pm,banco.modelos.size()/2);
 const Modelo &m=banco.modelos[malha];const Celula celula(look,pm,malha);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,atlasDe(banco,pm,look));color(0xffffff);
 glBegin(GL_TRIANGLES);
 for(size_t i=m.corpo;i<m.indices.size();i++){
  if(semAba&&i%3==0&&abaDoBone(m,i)){i+=2;continue;}
  auto &v=m.vertices[m.indices[i]];
  celula.usar(v.u,v.v);glVertex3d(v.pos.x,v.pos.y,v.pos.z);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
// Rotação no plano longitudinal, composta com a junta anterior.
struct Junta {
 float c=1,s=0,x=0,z=0;
 void girar(const Junta &pai,Vetor p,double graus){
  float a=graus*PI/180,ca=cos(a),sa=sin(a);
  c=pai.c*ca-pai.s*sa;s=pai.s*ca+pai.c*sa;
  x=pai.x+(pai.c-c)*p.x+(pai.s-s)*p.z;
  z=pai.z-(pai.s-s)*p.x+(pai.c-c)*p.z;
 }
};
// Junta a pose plana e os movimentos extras num ponto. `braco` e `perna` são os pesos de cada lado.
struct Esqueleto{
 const Vetor *centro;const Extra &e;
 // Quase todos os vértices de uma parte giram igual: guarda o último seno e cosseno de cada junta.
 static void girar(int junta,float &a,float &b,double ca,double cb,double graus,double peso){
  if(!graus||peso<=0)return;
  static struct{double t=1e9,c=1,s=0;} memo[10];auto &m=memo[junta];
  double t=graus*PI/180*peso;if(m.t!=t)m={t,cos(t),sin(t)};
  double c=m.c,s=m.s,x=a-ca,y=b-cb;a=float(ca+x*c-y*s);b=float(cb+x*s+y*c);
 }
 Vetor mover(Vetor r,const double braco[2],const double perna[2])const{
  for(int i:{0,1}){
   int l=i?1:-1;const Vetor &o=centro[4+i*5],&q=centro[1+i*5];
   girar(i,r.y,r.z,o.y,o.z,l*e.abre[i],braco[i]);girar(2+i,r.x,r.y,o.x,o.y,-l*e.cruza[i],braco[i]);
   girar(4+i,r.y,r.z,q.y,q.z,l*e.perna[i],perna[i]);
  }
  double cabeca=clamp((r.z-1.47)/.07,0.,1.)*(1-min(1.,braco[0]+braco[1]));
  girar(6,r.x,r.y,0,0,e.vira,cabeca);girar(7,r.z,r.x,1.5,0,e.acena,cabeca);
  double tronco=max(clamp((r.z-.90)/.16,0.,1.),min(1.,braco[0]+braco[1]))*(1-min(1.,perna[0]+perna[1]));
  girar(8,r.x,r.y,0,0,e.torce,tronco);girar(9,r.z,r.x,.93,0,e.inclina,tronco);
  return r;
 }
};
void desenhar(int look,double passo,const Postura *pose,int arma,bool montado,bool ocultarCabeca,bool distante,bool pm=false,bool semAba=false){
 auto &banco=colecao(pm);
 size_t total=banco.modelos.size()/2;
 size_t id=malhaDe(look,pm,total);
 const Modelo &m=banco.modelos[id+(distante||silhueta?total:0)];const Celula celula(look,pm,id);
 Junta juntas[11];
 for(int i=0;i<2;i++){
  int k=1+i*5;
  double perna=pose?pose->coxa[i]:passo*(i?1:-1);
  double joelho=pose?pose->joelho[i]:0;
  double braco=arma&&i?-80:pose?pose->braco[i]:-perna-6;
  juntas[k].girar(juntas[0],m.centro[k],perna);
  juntas[k+1].girar(juntas[k],m.centro[k+1],joelho);
  juntas[k+2].girar(juntas[k+1],m.centro[k+2],montado?-perna-joelho:0);
  juntas[k+3].girar(juntas[0],m.centro[k+3],braco);
  juntas[k+4].girar(juntas[k+3],m.centro[k+4],pose&&!arma?pose->cotovelo[i]:0);
 }
 static vector<Vetor> pontos;
 pontos.resize(m.vertices.size());
 for(size_t i=0;i<pontos.size();i++){
  auto &v=m.vertices[i];auto p=v.pos;
  Vetor r{0,p.y,0};
  for(int j=0;j<4&&v.peso[j]>0;j++){
   auto &a=juntas[v.junta[j]];
   r.x+=v.peso[j]*(a.x+a.c*p.x+a.s*p.z);
   r.z+=v.peso[j]*(a.z-a.s*p.x+a.c*p.z);
  }
  if(extra){
   double b[2]{},q[2]{};
   for(int j=0;j<4&&v.peso[j]>0;j++){int k=v.junta[j];if(k)((k-1)%5<3?q:b)[(k-1)/5]+=v.peso[j];}
   r=Esqueleto{m.centro,*extra}.mover(r,b,q);
  }
  pontos[i]=r;
 }
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,atlasDe(banco,pm,look));color(0xffffff);
 size_t n=ocultarCabeca?m.corpo:m.indices.size();
#ifdef SANTOS_WEB
 if(!(semAba&&pm)){
  // Cada vértice é levado ao cenário uma vez só, em vez de uma por triângulo.
  static vector<gpu::Vert> postos;postos.resize(pontos.size());const double *o=obj.m;
  for(size_t i=0;i<pontos.size();i++){
   auto &p=pontos[i];auto &v=m.vertices[i];auto &q=postos[i];
   q.x=float(p.x*o[0]+p.y*o[4]+p.z*o[8]+o[12]);q.y=float(p.x*o[1]+p.y*o[5]+p.z*o[9]+o[13]);q.z=float(p.x*o[2]+p.y*o[6]+p.z*o[10]+o[14]);
   q.u=float(v.u*celula.a+celula.b);q.v=float(v.v*celula.c+celula.d);fill(q.rgba,q.rgba+4,255);
  }
  gpu::indexados(postos.data(),m.indices.data(),n);
  glDisable(GL_TEXTURE_2D);return;
 }
#endif
 glBegin(GL_TRIANGLES);
 for(size_t i=0;i<n;i++){
  if(semAba&&pm&&i>=m.corpo&&i%3==0&&abaDoBone(m,i)){i+=2;continue;}
  auto k=m.indices[i];auto &v=m.vertices[k];auto p=pontos[k];
  celula.usar(v.u,v.v);glVertex3d(p.x,p.y,p.z);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}// Onde está a mão, para segurar objetos. Lado 0 é a direita; `alem` afasta da palma.
Vetor mao(const Postura &pose,const Extra &e,int i,double alem=0){
 const Vetor *c=colecao(false).modelos[0].centro;Junta raiz,ombro,cotovelo;int k=1+i*5;
 ombro.girar(raiz,c[k+3],pose.braco[i]);cotovelo.girar(ombro,c[k+4],pose.cotovelo[i]);
 double x=.02,z=c[k+4].z-.27-alem;
 Vetor r{float(cotovelo.x+cotovelo.c*x+cotovelo.s*z),c[k+4].y,float(cotovelo.z-cotovelo.s*x+cotovelo.c*z)};
 double b[2]{},q[2]{};b[i]=1;return Esqueleto{c,e}.mover(r,b,q);
}
}
#include "trajes.h"
namespace pessoas {
int malhaDoTraje(int look){auto t=trajes::de(look);return t?t->base:0;}
int totalDeTrajes(){return int(trajes::todos().size());}
}
