#include <deque>
// Marcas e fumaça dos pneus traseiros do jogador, em derrapagem e freio de mão.
namespace pneus {
struct Marca{P a,b,lado;float za,zb,forca;double quando;};
struct Fumaca{P p,v;float z,raio;double quando;};
constexpr size_t maxMarcas=700,maxFumaca=70;
constexpr double duraMarca=24,duraFumaca=1.1;
deque<Marca> marcas;deque<Fumaca> fumaca;
P antes[2];bool encostado=false;
double proxima=0;
void limpar(){marcas.clear();fumaca.clear();encostado=false;}
// De 0 a 1. Usado também no som.
double raspando(bool mao){
 double v=abs(speed);if(v<4)return 0;
 double lado=clamp((abs(dinamica.deriva)-.12)/.35,0.,1.);
 return max(lado,mao?min(1.,v/14):0.);
}
void rodar(double forca){
 if(!marcas.empty()&&marcas.back().quando>elapsed+1)limpar();
 while(!marcas.empty()&&elapsed-marcas.front().quando>duraMarca)marcas.pop_front();
 while(!fumaca.empty()&&elapsed-fumaca.front().quando>duraFumaca)fumaca.pop_front();
 if(forca<.12){encostado=false;return;}
 P f=dir(angle),r=f.right();
 auto chao=[](P p){return float(relevo::altura(p)+terreno::alturaSolo(p));};
 for(int i=0;i<2;i++){
  P p=pos-f*1.38+r*(i?.8:-.8);
  if(!encostado){antes[i]=p;continue;}
  P d=p-antes[i];if(d.len()<.4)continue;
  if(d.len()<3){
   marcas.push_back({antes[i],p,dir(d.angle()).right()*.1,chao(antes[i]),chao(p),float(forca),elapsed});
   if(marcas.size()>maxMarcas)marcas.pop_front();
  }
  antes[i]=p;
 }
 encostado=true;
 if(forca>.3&&elapsed>=proxima){
  proxima=elapsed+.035;
  static int n=0;n++;
  P p=pos-f*1.45+r*(n%2?.8:-.8);
  fumaca.push_back({p,f*(speed*.12)+dir(n*2.4)*.5,chao(p)+.15f,float(.22+.12*forca),elapsed});
  if(fumaca.size()>maxFumaca)fumaca.pop_front();
 }
}
void desenhar(P olho){
 if(marcas.empty()&&fumaca.empty())return;
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glBegin(GL_QUADS);
 for(auto &m:marcas){
  if((m.a-olho).len()>90)continue;
  glColor4d(.05,.05,.06,.55*m.forca*clamp((duraMarca-(elapsed-m.quando))/6,0.,1.));
  v(m.a-m.lado,m.za+.035);v(m.a+m.lado,m.za+.035);v(m.b+m.lado,m.zb+.035);v(m.b-m.lado,m.zb+.035);
 }
 glEnd();
 // Cada nuvem é um leque voltado para a câmera, que cresce e some.
 for(auto &n:fumaca){
  double t=clamp((elapsed-n.quando)/duraFumaca,0.,1.),raio=n.raio+1.1*t;
  P c=n.p+n.v*(t*duraFumaca),lado=dir((c-olho).angle()).right();
  double z=n.z+.75*t;
  glBegin(GL_TRIANGLE_FAN);
  glColor4d(.86,.87,.88,.26*(1-t)*min(1.,t*8));v(c,z);
  glColor4d(.86,.87,.88,0);
  for(int i=0;i<=12;i++){double a=i*PI/6;v(c+lado*(raio*cos(a)),max(n.z-.1,z+raio*.8*sin(a)));}
  glEnd();
 }
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
}
