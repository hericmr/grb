// VLT solo. Não adiciona veículos à frota sincronizada de ônibus.
// Horários em segundos de jogo, independentes da frequência de quadros.
namespace vlt {
constexpr int passageiro=100000;
bool viajando(){return aBordo==passageiro;}
struct Estacao{string nome;P centro;int lado=1;};
vector<Estacao> estacoes;
Leg vias[5];
void adicionar(Leg &l,P p){
 if(!l.path.empty()&&(p-l.path.back()).len()<.01)return;
 l.distances.push_back(l.path.empty()?0:l.length()+(p-l.path.back()).len());
 l.path.push_back(p);
}
void via(int i,initializer_list<P> pontos){
 for(P p:pontos)adicionar(vias[i],p);
}
double projetar(const Leg &l,P p,double inicio=0){
 double melhor=1e12,s=inicio;
 for(size_t i=1;i<l.path.size();i++){
  P a=l.path[i-1],q=closest(p,a,l.path[i]);
  double d=(p-q).len(),x=l.distances[i-1]+(q-a).len();
  if(x>=inicio&&d<melhor){melhor=d;s=x;}
 }
 return s;
}
P amostra(const Leg &l,double s){
 if(s<0)return l.sample(0)+(l.sample(1)-l.sample(0))*s;
 double n=l.length();
 if(s>n)return l.sample(n)+(l.sample(n)-l.sample(n-1))*(s-n);
 return l.sample(s);
}
struct Parada{int id;double s,t;};
struct Rota{
 Leg via;
 vector<Parada> paradas;
 void parar(int id){
  double s=projetar(via,estacoes[id].centro,paradas.empty()?0:paradas.back().s+40);
  double t=paradas.empty()?0:paradas.back().t+14+(s-paradas.back().s)/15;
  paradas.push_back({id,s,t});
 }
 // Ajusta só a duração das viagens entre estações, mantendo 9s de embarque.
 void ajustar(int a,int b,double duracao){
  double base=paradas[a].t,fator=duracao/(paradas[b].t-base);
  for(int i=a+1;i<=b;i++)paradas[i].t=base+(paradas[i].t-base)*fator;
 }
} linhas[2],linhasPortoVolta;
struct Trem{
 int linha,indice=0;double fase,s=0;bool aberto=false;
 P p,f;
 bool volta=false;
 bool contem(P q,double r)const{P d=q-p;return abs(d.dot(f))<17.4+r&&abs(d.dot(f.right()))<1.36+r;}
 Rota &rota(){return volta?linhasPortoVolta:linhas[linha];}
 int atual(){return rota().paradas[indice].id;}
 int proxima(){return rota().paradas[indice+1].id;}
 void mover(double tempo){
  double relogio=fmod(tempo+fase,linha?2400.:1920.);
  volta=!linha&&relogio>=960;
  auto &r=rota();auto &lista=r.paradas;
  double t=relogio-(volta?960:0);
  indice=0;
  while(indice+2<int(lista.size())&&lista[indice+1].t<=t)indice++;
  auto a=lista[indice],b=lista[indice+1];
  double u=t-a.t-9,d=b.t-a.t-9,k=min(5.,d*.4);
  aberto=u<0;u=max(0.,u);
  double x=u<k?u*u/(2*k):u>d-k?d-k-(d-u)*(d-u)/(2*k):u-k/2;
  s=a.s+(b.s-a.s)*x/(d-k);
  p=amostra(r.via,s);f=dir((amostra(r.via,s+2)-amostra(r.via,s-2)).angle());
 }
};
vector<Trem> trens;vector<Trem*> parados;
int escolhido=0;
void iniciar(){
 if(!trens.empty())return;
 #include "vlt_vias.h"
 // Unir as duas vias nos terminais para a inversão de marcha.
 for(int i:{0,3,1,2}){
  int id=(i==0||i==3)?0:14;
  auto &v=vias[i];P c=estacoes[id].centro;
  P delta=c-v.sample(projetar(v,c));
  Leg nova;
  for(P p:v.path)adicionar(nova,p+delta*clamp((130-(p-c).len())/90.,0.,1.));
  v=move(nova);
 }
 // Destas, a direita da via encosta em prédio.
 for(int i:{16,21})estacoes[i].lado=-1;
 for(int i=0;i<2;i++){
  auto &r=linhas[i];
  // A ida ao Porto termina com troca de cabine. A volta começa no mesmo ponto.
  for(P q:vias[0].path)adicionar(r.via,q);
  for(int j=0;j<=13;j++)r.parar(j);
  r.ajustar(0,13,840);
  for(P q:vias[i?4:1].path)adicionar(r.via,q);
  if(i){
   for(int j=15;j<=26;j++)r.parar(j);
   r.parar(13);r.ajustar(13,26,720);
  }else{
   r.parar(14);
   Rota volta;
   for(int j:{2,3})for(P q:vias[j].path)adicionar(volta.via,q);
   volta.parar(14);volta.parar(13);volta.ajustar(0,1,120);
   r.ajustar(13,14,120);
   for(int j=12;j>=0;j--)volta.parar(j);
   volta.ajustar(1,14,840);
   linhasPortoVolta=move(volta);
  }
  if(i){
   for(P q:vias[3].path)adicionar(r.via,q);
   for(int j=12;j>=0;j--)r.parar(j);
   r.ajustar(26,39,840);
  }
  for(int j=0;j<(i?20:16);j++)trens.push_back({i,0,double(j*120+i*60)});
 }
}
void atualizar(){
 iniciar();
 for(auto &t:trens)t.mover(elapsed);
 parados.clear();
 if(!online())for(auto &t:trens)if(t.aberto&&!t.contem(pos,0))parados.push_back(&t);
}
// Trem parado é sólido. Se ele chegou por cima de alguém, essa pessoa continua podendo sair.
bool colisao(P p,double r){
 for(auto t:parados)if(t->contem(p,r))return true;
 return false;
}
bool livre(P q){
 if(blocked(q,.38)||leito(q))return false;
 for(auto &b:fleet)if(overlaps(q,b,.5))return false;
 for(auto &c:traffic)if((q-c.p).len()<3)return false;
 for(auto &t:trens){
  P d=q-t.p;
  if(abs(d.dot(t.f))<18&&abs(d.dot(t.f.right()))<1.9)return false;
 }
 return true;
}
bool sair(Trem &t){
 for(double d:{2.8,3.6,4.8,6.,8.,10.,14.})for(double x:{0.,5.,-5.,10.,-10.})for(int lado:{1,-1}){
  P q=t.p+t.f.right()*(d*lado)+t.f*x;
  if(!livre(q))continue;
  limparMovimento();pos=q;speed=0;angle=camAngle=(t.p-q).angle();
  tell("VLT • "+estacoes[t.atual()].nome);return true;
 }
 return false;
}
int perto(){
 if(online()||driving||pedalando||aBordo>=0||carona>=0||observing||interior||porta.tempo||pe.z||pe.vz)return -1;
 int id=-1;double melhor=7;
 for(int i=0;i<int(trens.size());i++){
  auto &t=trens[i];if(!t.aberto)continue;
  P q=closest(pos,t.p-t.f*15,t.p+t.f*15);
  if((q-pos).len()<melhor){melhor=(q-pos).len();id=i;}
 }
 return id;
}
string destino(Trem &t){
 return (t.volta||(t.linha&&t.indice>=20))?"Barreiros":t.linha?"Valongo":"Porto";
}
string dica(){
 if(viajando()){
  auto &t=trens[escolhido];
  return "VLT • "+estacoes[t.aberto?t.atual():t.proxima()].nome+
   (t.aberto?" • Enter para sair":pediuParada?" • Parada solicitada":" • Enter para pedir parada");
 }
 int i=perto();if(i>=0)return "Enter • VLT para "+destino(trens[i]);
 if(!online()&&!driving&&!pedalando&&aBordo<0&&!interior)
  for(auto &e:estacoes)if((pos-e.centro).len()<14)return "Estação "+e.nome+" • Aguarde o VLT";
 return "";
}
bool usar(){
 if(viajando()){
  auto &t=trens[escolhido];
  if(!t.aberto||!sair(t)){pediuParada=true;tell("VLT • Parada solicitada");}
  return true;
 }
 int i=perto();if(i<0)return false;
 auto &t=trens[i];limparMovimento();escolhido=i;aBordo=passageiro;
 weapon=0;trigger=false;reloadTime=0;speed=0;pos=t.p;angle=camAngle=t.f.angle();
 tell("VLT • Destino "+destino(t));return true;
}
void viajar(){
 auto &t=trens[escolhido];pos=t.p;angle=t.f.angle();
 if(pediuParada&&t.aberto)sair(t);
}
// Atalho local para experimentar a linha sem alterar o relógio.
void visitar(){
 if(online()||interior||carona>=0||aBordo>=0||porta.tempo||!myHP)return;
 atualizar();
 for(auto &t:trens)if(t.aberto){
  for(double d:{3.,-3.,5.,-5.}){
   P q=t.p+t.f.right()*d;
   if(!livre(q))continue;
   if(driving){park=pos;parkAngle=angle;}
   limparMovimento();zerarVeiculo();driving=observing=false;
   pos=q;speed=walk=0;angle=camAngle=(t.p-q).angle();
   tell("Enter • VLT para "+destino(t));return;
  }
 }
 tell("VLT em movimento • tente novamente em instantes");
}
void camera(P &eye,P &aim,double &z,double &alvo,P frente){
 auto &t=trens[escolhido];
 eye=t.p-frente*27+frente.right()*6;aim=t.p+t.f*4;
 if(blocked(eye,.25))eye=t.p-frente*21;
 z=relevo::altura(t.p)+9;alvo=z-7;
}
void modulo(bool ponta,bool aberto,int lado){
 box(0,0,.32,6.64,2.54,2.75,0xf5f6f0);
 box(0,0,.24,6.66,2.56,.28,0x184ba8);
 box(0,0,1.25,6.68,2.59,1.48,0x162435);
 box(0,0,3.07,5.2,2,.32,0x838d96);
 for(int k:{-1,1}){
  box(0,k*1.31,.48,1.7,.06,2.31,0x182432);
  for(int j:{-1,1}){
   double x=j*(aberto?1.23:.42);
   box(x,k*1.36,.48,.81,.05,2.3,0xd83442);
   box(x,k*1.4,1.03,.69,.034,1.55,0x283a47);
  }
  box(0,k*.85,.08,3.8,.34,.36,0x353b44);
  if(ponta){
   box(lado*3.35,k*.81,.88,.09,.44,.19,lado==1?0xfff4bf:0xf63535);
   box(lado*2.3,k*1.3,.78,2,.04,.52,0x154bb5);
  }
 }
}
int viaDaEstacao(const Estacao &e){for(int i=0;i<15;i++)if(estacoes[i].nome==e.nome)return i==14;return 4;}
P rumo(const Estacao &e){auto &l=vias[viaDaEstacao(e)];double s=projetar(l,e.centro);return dir((amostra(l,s+5)-amostra(l,s-5)).angle());}
// No Centro a plataforma fica ao lado da via, do lado que não tem prédio.
P plataforma(const Estacao &e){auto &l=vias[4];return viaDaEstacao(e)==4?amostra(l,projetar(l,e.centro))+rumo(e).right()*(3.4*e.lado):e.centro;}
double piso(P q){return relevo::altura(q)+terreno::alturaSolo(q)+.095;}
void desenhar(P eye){
 iniciar();
 for(int j=0;j<5;j++){
  auto &l=vias[j];
  for(size_t i=1;i<l.path.size();i++){
   P a=l.path[i-1],b=l.path[i];
   if(j==4&&(i==1||i+1==l.path.size()))continue;
   if((closest(eye,a,b)-eye).len()>190)continue;
   P r=dir((b-a).angle()).right();
   int n=1+int((b-a).len()/6);
   color(0x616974);glBegin(GL_QUADS);
   for(int k=0;k<n;k++){
    P u=a+(b-a)*(double(k)/n),w=a+(b-a)*(double(k+1)/n);
    double z=piso(u),h=piso(w);
    for(double d:{-.72,.72}){
     v(u+r*(d-.08),z);v(w+r*(d-.08),h);v(w+r*(d+.08),h);v(u+r*(d+.08),z);
    }
   }
   glEnd();
  }
 }
 for(int i=0;i<int(estacoes.size());i++){
  P c=estacoes[i].centro;if((c-eye).len()>215)continue;
  P f=rumo(estacoes[i]);c=plataforma(estacoes[i]);
  glPushMatrix();glTranslated(c.x,c.y,piso(c));glRotated(f.angle()*180/PI,0,0,1);
  box(0,0,0,36,2.6,.19,0xbeb9ac);
  for(int x=-15;x<=15;x+=6)box(x,0,0,.18,.18,4.3,0x677579);
  box(0,0,4.3,34,4,.22,0x087f77);box(0,0,4.52,34,4,.09,0xf6f6f3);
  glPopMatrix();
 }
 if(online())return;
 for(auto &t:trens){
  if((t.p-eye).len()>270)continue;
  auto &l=t.rota().via;
  for(int i=-2;i<=2;i++){
   double s=t.s+i*6.94;P q=amostra(l,s),a=amostra(l,s-3.47),b=amostra(l,s+3.47);
   glPushMatrix();glTranslated(q.x,q.y,piso(q));glRotated((b-a).angle()*180/PI,0,0,1);
   modulo(abs(i)==2,t.aberto,i>0?1:-1);glPopMatrix();
   if(i<2)box(b.x,b.y,piso(b)+.4,2.2,2.2,2.54,0x484b52);
  }
 }
}
}

namespace vlt {
// Filtra apenas volumes genéricos que invadem o gabarito, na carga do setor.
bool ocupaVia(const Shape &s){
 static map<pair<int,int>,vector<P>> faixa;
 if(faixa.empty()){
  iniciar();
  for(auto &l:vias)for(double x=0;x<l.length();x+=1){
   P c=l.sample(x),r=dir((l.sample(x+1)-c).angle()).right();
   for(double d:{-1.65,-.8,0.,.8,1.65}){
    P q=c+r*d;faixa[{int(floor(q.x/32)),int(floor(q.y/32))}].push_back(q);
   }
  }
 }
 if(s.pts.size()<3)return false;
 double x=1e9,y=x,u=-x,w=-x;
 for(P p:s.pts){x=min(x,p.x);y=min(y,p.y);u=max(u,p.x);w=max(w,p.y);}
 if(x>2800||u<-7100||y>4400||w<0)return false;
 for(int i=floor(x/32);i<=floor(u/32);i++)for(int j=floor(y/32);j<=floor(w/32);j++){
  auto it=faixa.find({i,j});if(it==faixa.end())continue;
  for(P p:it->second)if(p.x>=x&&p.x<=u&&p.y>=y&&p.y<=w&&s.inside(p))return true;
 }
 return false;
}
// Árvores e postes do cadastro que ficariam dentro do gabarito do trem ou da plataforma.
void liberarVia(){
 iniciar();
 vector<P> livres;map<pair<int,int>,vector<P>> perto;
 for(auto &l:vias)for(double x=0;x<l.length();x+=1)livres.push_back(l.sample(x));
 for(auto &e:estacoes){P c=plataforma(e),f=rumo(e);for(double x=-18;x<=18;x+=1)livres.push_back(c+f*x);}
 for(P p:livres)perto[{int(floor(p.x/8)),int(floor(p.y/8))}].push_back(p);
 auto naVia=[&](const Shape &s){
  P p=s.pts[0];int i=int(floor(p.x/8)),j=int(floor(p.y/8));
  for(int a=i-1;a<=i+1;a++)for(int b=j-1;b<=j+1;b++){
   auto it=perto.find({a,b});if(it==perto.end())continue;
   for(P q:it->second)if((p-q).len()<2.)return true;
  }
  return false;
 };
 for(auto &c:city)for(auto lista:{&c.second.trees,&c.second.lamps})
  lista->erase(remove_if(lista->begin(),lista->end(),naVia),lista->end());
}
}
