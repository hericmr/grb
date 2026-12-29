// Ilha Porchat, digitalizada por drone por Emilio Cid (CC BY 4.0) e reduzida por
// gerar_porchat.py. As ruas continuam sendo as do jogo e seguem o relevo do modelo.
namespace porchat {
struct Vertice {uint16_t x,y,z,u,v,luz;};
struct Bloco {P centro;double raio=0;int nivel=0,foto=0;vector<Vertice> pontos;vector<uint16_t> faces;GLuint lista=0;};
constexpr uint8_t Coberto=1,Bloqueado=2;
int x0=0,y0=0,lx=0,ly=0;
vector<uint16_t> cotas;
vector<uint8_t> marcas;
vector<Bloco> blocos;
// Um pacote web antigo, sem dados/porchat.bin, abre com a ilha anterior.
bool carregar(){
 ifstream arq("dados/porchat.bin",ios::binary);if(!arq)return false;
 auto ler=[&](auto *p,size_t n){if(!arq.read(reinterpret_cast<char*>(p),n*sizeof(*p)))throw runtime_error("Ilha Porchat incompleta");};
 char marca[4];int caixa[4];uint32_t total;ler(marca,4);ler(caixa,4);ler(&total,1);
 if(string(marca,4)!="PCH1"||caixa[2]<2||caixa[2]>2048||caixa[3]<2||caixa[3]>2048||total>1000)throw runtime_error("Ilha Porchat inválida");
 vector<uint16_t> grade((caixa[2]/2+1)*(caixa[3]/2+1));ler(grade.data(),grade.size());
 vector<uint8_t> uso(caixa[2]*caixa[3]);ler(uso.data(),uso.size());
 blocos.resize(total);
 for(auto &b:blocos){
  uint8_t c[4];uint32_t n[2];ler(c,4);ler(n,2);
  if(c[3]>2||n[0]>65535||n[1]>600000||n[1]%3)throw runtime_error("Malha da Ilha Porchat inválida");
  b.nivel=c[2];b.foto=c[3];b.pontos.resize(n[0]);b.faces.resize(n[1]);ler(b.pontos.data(),n[0]);ler(b.faces.data(),n[1]);
  for(auto k:b.faces)if(k>=n[0])throw runtime_error("Malha da Ilha Porchat inválida");
  constexpr double lado=160;b.centro={caixa[0]+(c[0]+.5)*lado,caixa[1]+(c[1]+.5)*lado};b.raio=lado*.75;
 }
 x0=caixa[0];y0=caixa[1];lx=caixa[2];ly=caixa[3];cotas=std::move(grade);marcas=std::move(uso);
 return true;
}
bool dentro(P p){return p.x>=x0&&p.y>=y0&&p.x<x0+lx&&p.y<y0+ly;}
uint8_t marca(P p){return dentro(p)?marcas[int(p.y-y0)*lx+int(p.x-x0)]:0;}
bool cobre(P p){return marca(p)&Coberto;}
// Cota do chão, ou falso fora da área da ilha.
bool altura(P p,double &z){
 if(!dentro(p))return false;
 double x=(p.x-x0)*.5,y=(p.y-y0)*.5;int i=int(x),j=int(y),n=lx/2+1;x-=i;y-=j;
 auto c=&cotas[j*n+i];
 z=.01*((c[0]*(1-x)+c[1]*x)*(1-y)+(c[n]*(1-x)+c[n+1]*x)*y);
 return true;
}
bool colisao(P p,double r){
 if(p.x<x0-r||p.y<y0-r||p.x>x0+lx+r||p.y>y0+ly+r)return false;
 if(marca(p)&Bloqueado)return true;
 for(int i=0;i<8;i++)if(marca(p+dir(i*PI/4)*r)&Bloqueado)return true;
 return false;
}
// As casas e árvores genéricas dão lugar às do modelo.
bool volume(const vector<P> &pts){
 P meio;for(P p:pts)meio=meio+p*(1./pts.size());
 if(marca(meio))return true;
 for(P p:pts)if(marca(p))return true;
 return false;
}
bool toca(P a,P b,P c){
 return lx&&max({a.x,b.x,c.x})>x0&&min({a.x,b.x,c.x})<x0+lx&&max({a.y,b.y,c.y})>y0&&min({a.y,b.y,c.y})<y0+ly;
}
// Divide um triângulo do mapa até ele acompanhar o chão. Descarta o que a malha cobre.
template<class F> void fatiar(P a,P b,P c,bool rua,F &&emitir,int fundo=0){
 double ab=(b-a).len(),bc=(c-b).len(),ca=(a-c).len(),maior=max({ab,bc,ca});
 if(maior>3&&fundo<24&&toca(a,b,c)){
  if(ab==maior){P m=(a+b)*.5;fatiar(a,m,c,rua,emitir,fundo+1);fatiar(m,b,c,rua,emitir,fundo+1);}
  else if(bc==maior){P m=(b+c)*.5;fatiar(a,b,m,rua,emitir,fundo+1);fatiar(a,m,c,rua,emitir,fundo+1);}
  else{P m=(c+a)*.5;fatiar(a,b,m,rua,emitir,fundo+1);fatiar(m,b,c,rua,emitir,fundo+1);}
  return;
 }
 if(rua||!cobre((a+b+c)*(1./3)))emitir(a,b,c);
}
// Encurta as guias, para o meio-fio subir junto com a rua.
template<class A> vector<A> dividir(const vector<A> &bordas,double ox,double oy){
 vector<A> saida;saida.reserve(bordas.size());
 for(auto &e:bordas){
  P a{ox+e.ax/128.,oy+e.ay/128.},b{ox+e.bx/128.,oy+e.by/128.};
  int n=toca(a,b,b)?max(1,int(ceil((b-a).len()/3))):1;
  for(int k=0;k<n;k++){
   A s=e;auto meio=[&](int u,int v,int t){return uint16_t(u+(v-u)*t/n);};
   s.ax=meio(e.ax,e.bx,k);s.ay=meio(e.ay,e.by,k);s.bx=meio(e.ax,e.bx,k+1);s.by=meio(e.ay,e.by,k+1);
   saida.push_back(s);
  }
 }
 return saida;
}
// O modelo foi encaixado com o mar em -0,25 m. A beira se estica até o nível atual da água.
double cota(const Vertice &q){
 constexpr double seco=.3,original=-.25;double z=q.z/80.-10;
 return z<seco?seco-(seco-z)*(seco-terreno::cotaMar)/(seco-original):z;
}
// Fecha a beira da malha até abaixo da água. As emendas entre blocos ficam escondidas.
void saia(const Bloco &b){
 map<pair<uint16_t,uint16_t>,int> usos;
 for(size_t i=0;i<b.faces.size();i++){
  auto p=b.faces[i],q=b.faces[i%3==2?i-2:i+1];usos[minmax({p,q})]++;
 }
 double fundo=terreno::cotaMar-1;
 glBegin(GL_QUADS);
 for(auto &[aresta,n]:usos){
  auto &p=b.pontos[aresta.first],&q=b.pontos[aresta.second];
  if(n>1||max(cota(p),cota(q))>1||max(cota(p),cota(q))<fundo)continue;
  auto ponto=[&](const Vertice &s,bool baixo){
   double luz=s.luz/255.*(baixo?.6:.85);glColor3d(luz,luz,luz);glTexCoord2d(s.u/65535.,s.v/65535.);
   v({x0+s.x/80.,y0+s.y/80.},baixo?min(fundo,cota(s)):cota(s));
  };
  ponto(p,false);ponto(q,false);ponto(q,true);ponto(p,true);
 }
 glEnd();
}
void malha(Bloco &b){
 static GLuint fotos[3]={material("porchat-a"),material("porchat-b"),material("porchat-c")};
 if(!b.lista){
  b.lista=glGenLists(1);glNewList(b.lista,GL_COMPILE);
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,fotos[b.foto]);glBegin(GL_TRIANGLES);
  for(auto k:b.faces){
   auto &q=b.pontos[k];double luz=q.luz/255.;
   glColor3d(luz,luz,luz);glTexCoord2d(q.u/65535.,q.v/65535.);v({x0+q.x/80.,y0+q.y/80.},cota(q));
  }
  glEnd();saia(b);glDisable(GL_TEXTURE_2D);glEndList();
  vector<Vertice>().swap(b.pontos);vector<uint16_t>().swap(b.faces);
 }
 glCallList(b.lista);
}
// A cena comum vai até 600 m. O segundo plano desenha o resto, com o mesmo nível de detalhe.
void desenhar(P olho,bool fundo){
 if(blocos.empty()||usarPng)return;
 if((olho-P{x0+lx*.5,y0+ly*.5}).len()>6500)return;
 if(!fundo){
  glDisable(GL_FOG);
  // Sob a malha não há mapa. Este fundo evita ver o céu entre as pedras da costa.
  color(0x3d7f84);glBegin(GL_QUADS);
  for(P q:{P{0,0},P{1,0},P{1,1},P{0,1}})v({x0+q.x*lx,y0+q.y*ly},terreno::cotaMar-.95);
  glEnd();
 }
 for(auto &b:blocos){
  double d=(olho-b.centro).len();
  if(b.nivel!=(d>330)||(fundo?d+b.raio<560:d-b.raio>600))continue;
  P q=b.centro-olho;if(q.dot(campo.frente)<-b.raio)continue;
  malha(b);
 }
 if(!fundo)glEnable(GL_FOG);
}
}
