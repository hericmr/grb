// Simulação local das calçadas e ações a pé.
struct Walkway{P a,b;};
struct Impulso{
 P velocidade{};
 double z=0,vz=0;
 void avancar(P &p,double dt){
  if(!vz&&!z&&!velocidade.len())return;
  // Subpassos para não atravessar muretas entre quadros da sala.
  while(dt>0){
   double h=min(.01,dt);dt-=h;
   z+=vz*h-4.905*h*h;vz-=9.81*h;
   if(z<=0){z=0;vz=0;}
   double v=velocidade.len();
   if(!v)continue;
   P q=p+velocidade*h;
   if(blocked(q,.24))velocidade={};
   else{
    p=q;
    velocidade=velocidade*max(0.,1-(z?.8:8.5)*h/v);
   }
  }
 }
};
struct Walker{
 P p,f;double range,phase,pace,pause=0,panic=0,fallen=0;
 int look;bool waiting=false;double behind=0;bool boarded=false;
 P destinoRede{};double faseRede=0,restanteRede=0;
 int vida=100;bool semCabeca=false;Impulso impulso{};
 double decisao=0,social=0,desvio=0,susto=0;
 bool conversa=false,cruzando=false;
 P anterior{},destino{},esquiva{};
 int faixa=-1;double alertaCarro=0,recuo=0;P empurrao{};
 // O que faz na rua (populacao.h): gesto, o que carrega, passo normal e com quem anda.
 int gesto=0,carga=0;double passoCalmo=0;
 int id=0,lider=0;double ladoGrupo=0;
 bool ficar=false,sentado=false; // parado conversando, ou no banco
 double pressa=0,curioso=0,olhando=0,ouviu=0;P olha{}; // buzina, acidente e para onde virou
};
map<pair<int,int>,vector<Walkway>> walks;
vector<Walker> people;
vector<P> shelters; // Onde se espera em cada ponto de ônibus.
mt19937 randomStreet(12378);
double rnd(double a,double b){return uniform_real_distribution<double>(a,b)(randomStreet);}
double refreshPeople=0;
#include "mecanica/motoristas.h"
#include "mecanica/populacao.h"
int weapon=0;
constexpr auto capacity=[](){
 array<int,armas::total+1> c{};
 for(int i=1;i<=armas::total;i++)c[i]=armas::modelos[i].capacidade;
 return c;
}();
auto roundsLeft=capacity;
double cooldown=0,reloadTime=0,flash=0,hitFlash=0;
double recoilPitch=0,recoilYaw=0,armaKick=0,espalhamentoArma=0;
bool trigger=false;
atomic<int> shotSound{0};
P shotEnd,shotStart;double shotZ=0;
#include "combate.h"
#include "mecanica/pedestres.h"
void loadStreets(){
 calcadas::pontas.clear();walks.clear();shelters.clear();
 ifstream in("dados/passeios.txt");Walkway w;
 while(in>>w.a.x>>w.a.y>>w.b.x>>w.b.y){
  calcadas::registrar(w);
  P mid=(w.a+w.b)*.5;
  walks[{int(mid.x/64),int(mid.y/64)}].push_back(w);
 }
 for(auto [a,b]:ponte_pensil::passeios()){
  P mid=(a+b)*.5;calcadas::registrar({a,b});
  walks[{int(mid.x/64),int(mid.y/64)}].push_back({a,b});
 }
 abrigos::carregar();for(auto &b:abrigos::todos)shelters.push_back(b.espera());
}
extern vector<P> centers;
constexpr int pedestresPorArea=6, limiteSala=48;
constexpr int limiteLocal=32;
// Um motorista expulso precisa aparecer ao lado do jogador mesmo em ruas cheias.
void adicionarOcupante(const Walker &w){
 if(people.size()<limiteLocal){people.push_back(w);return;}
 auto distancia=[](const Walker &a){P d=a.p-pos;return d.dot(d);};
 auto longe=max_element(people.begin(),people.end(),[&](const Walker &a,const Walker &b){
  return distancia(a)<distancia(b);
 });
 *longe=w;
}
#include "mecanica/rotina.h"
void populate(){
 people.erase(remove_if(people.begin(),people.end(),[](auto &w){return w.boarded||(centers.empty()?(w.p-pos).len()>118:!nearPlayers(w.p,118));}),people.end());
 setores::atualizar(setores::Pessoas,people);
 const bool regional=centers.empty()&&populacao::ligada;
 // Na chegada a um lugar a rua já aparece com gente. Depois disso, ninguém surge à vista.
 static P ultima{1e9,1e9};
 const bool chegada=people.empty()||(pos-ultima).len()>60;ultima=pos;
 if(centers.empty()&&people.size()>=limiteLocal)return;
 int target=limiteLocal;
 if(!centers.empty()){
  int nearby=0;
  for(auto &w:people)if((w.p-pos).len()<100)nearby++;
  target=min(limiteSala,int(people.size())+max(0,pedestresPorArea-nearby));
  if(int(people.size())>=target)return;
 }
 vector<Walkway> local;
 for(int i=int(pos.x/64)-2;i<=int(pos.x/64)+2;i++)
 for(int j=int(pos.y/64)-2;j<=int(pos.y/64)+2;j++)
 for(auto &w:walks[{i,j}])if((pos-closest(pos,w.a,w.b)).len()<93)local.push_back(w);
 // Mais movimento nos eixos comerciais e menos nas ruas com poucos passeios.
 if(centers.empty())target=int(round(clamp(16+int(local.size())/3,18,limiteLocal-4)*qualidade::perfil().pedestres*(regional?populacao::pedestres(pos):1)));
 auto spawn=[&](P q,P f,double len,bool waiting,double behind){
  if((q-pos).len()<(waiting?.85:2.5)||(q-pos).len()>94||blocked(q,.35)||(!driving&&(q-park).len()<2))return;
  if(setores::algum(setores::Pessoas,people,q,2.1,[&](const Walker &p){return (p.p-q).len()<2.1;}))return;
  if(tocaOnibus(q,.35))return;
  if(regional&&!livreDeCarros(q))return;
  if(regional&&!chegada&&(q-pos).len()<78&&campo.visivel(q,1.5))return;
  people.push_back({q,f,len,rnd(0,6),rnd(1,1.72),waiting?rnd(5,12):0,0,0,int(rnd(1,100)),waiting,behind});
  if(regional)rotina::vestir(people.back());
 };
 if(centers.empty())for(int id:viario::proximas){
  if(int(people.size())>=target)break;
  auto &s=viario::faixas[id];
  if((s.meio()-pos).len()>85||rnd(0,1)>.28)continue;
  if(any_of(people.begin(),people.end(),[&](const Walker &w){return w.faixa==id;}))continue;
  P a=s.a,b=s.b;if(randomStreet()%2)swap(a,b);
  bool livre=true;
  for(int k=1;k<=6;k++)if(blocked(a+(b-a)*(k/6.),.3)){livre=false;break;}
  if(!livre)continue;
  size_t n=people.size();spawn(a,dir((b-a).angle()),(b-a).len(),false,0);
  if(n<people.size()){auto &w=people.back();if(regional)rotina::largar(w);w.faixa=id;w.destino=b;w.pause=.2;}
 }
 for(P q:shelters){
  if(int(people.size())>=target+(centers.empty()?4:0))break;
  if((q-pos).dot(q-pos)>=75*75)continue;
  spawn(q,dir(rnd(0,6)),1,true,0);
 }
 for(int tries=0;tries<155&&int(people.size())<target&&!local.empty();tries++){
  auto w=local[randomStreet()%local.size()];if(randomStreet()%2)swap(w.a,w.b);
  P q=w.a+(w.b-w.a)*rnd(.04,.96);
  size_t n=people.size();
  spawn(q,dir((w.b-w.a).angle()),(w.b-q).len(),false,(w.a-q).len());
  if(regional&&n<people.size())rotina::acompanhar(target);
 }
 if(regional){rotina::ocuparBancos(target,chegada);rotina::venderNaAreia(target,chegada);}
}
bool livreDeCarros(P);
bool saidaOnibus(const Bus &b,P &q,bool jogador){
 P f=dir(b.a);
 for(double x:{Bus::traseira,0.,Bus::dianteira})for(double lado:{2.4,3.3,4.1}){
  P candidato=b.p+f*x+f.right()*lado;
  if(blocked(candidato,.36)||(!jogador&&(pos-candidato).len()<.85))continue;
  bool ocupado=false;
  if(tocaOnibus(candidato,.36))ocupado=true;
  if(setores::algum(setores::Pessoas,people,candidato,.8,[&](const Walker &w){return !w.boarded&&(w.p-candidato).len()<.8;}))ocupado=true;
  if(!livreDeCarros(candidato))ocupado=true;
  if(!ocupado){q=candidato;return true;}
 }
 return false;
}
// Tempo até o para-choque alcançar a posição prevista do pedestre.
namespace calcadas {
int modoEsquiva=2;
struct Risco {
 double tempo=2;
 P lado,distancia;
 void considerar(const Walker &w,P carro,double a,double v,int modo){
  P d=w.p-carro;
  if(!modo||abs(v)<2||d.dot(d)>55*55)return;
  P f=dir(a)*(v<0?-1:1);
  double frente=d.dot(f);
  if(frente<=0)return;
  double olhar=-d.dot(w.f)/d.len();
  if(modo==1&&olhar<.5)return;
  double janela=olhar>=.5?1.15:olhar>=-.5?.8:.52;
  double passo=w.pause||w.waiting?0:w.cruzando?2.1:w.panic>0?4.9:w.pace;
  P relativo=f*abs(v)-w.f*passo;
  double aproxima=relativo.dot(f);
  if(aproxima<=0)return;
  double t=max(0.,(frente-2.5)/aproxima);
  if(t>=tempo||t>janela)return;
  double lateral=d.dot(f.right()),previsto=(d-relativo*t).dot(f.right());
  if(abs(previsto)>1.48)return;
  tempo=t;distancia=d;
  lado=f.right()*((abs(lateral)>.15?lateral:previsto)<0?-1:1);
 }
};
bool esquivar(Walker &w,double dt,const vector<Traffic> &jogadores){
 w.alertaCarro-=dt;
 if(w.susto<=0&&w.alertaCarro<=0){
  // De longe, 5 olhadas por segundo bastam. Perto, 10 ou mais.
  w.alertaCarro=nivel::espacar&&centers.empty()&&(w.p-pos).len()>nivel::LIMITES[0]?.2:.07+.01*(w.look%4);
  Risco risco;
  int modo=centers.empty()?modoEsquiva:2;
  for(auto &t:traffic){setores::verificacoes++;risco.considerar(w,t.p,t.a,t.v,modo);}
  for(auto &t:jogadores)risco.considerar(w,t.p,t.a,t.v,modo);
  if(centers.empty()&&(driving||pedalando))risco.considerar(w,pos,angle,speed,modo);
  if(risco.tempo<2){
   fugir(w,risco.distancia,1.8);
   w.esquiva=risco.lado;w.susto=.36;w.alertaCarro=.65;
  }
 }
 if(w.susto<=0)return false;
 double passo=min(dt,w.susto);
 auto livre=[&](P p){
  if(blocked(p,.27)||!livreDeCarros(p))return false;
  if(tocaOnibus(p,.3))return false;
  return true;
 };
 P delta=w.esquiva*(passo*4.6);
 if(!livre(w.p+delta)){
  if(w.susto<.36||!livre(w.p-delta)){w.susto=0;return false;}
  w.esquiva=w.esquiva*(-1);delta=delta*(-1);
 }
 w.p=w.p+delta;w.phase+=passo*12;w.susto-=passo;
 return true;
}
}
void updatePeople(double dt,const vector<Traffic> &jogadores={}){
 for(auto &b:fleet)if(b.wait>0&&!b.passageiros.empty()){
  for(auto it=b.passageiros.begin();it!=b.passageiros.end();){
   if(it->destino>b.paradas){++it;continue;}
   P q;
   if(centers.empty()?people.size()>=limiteLocal||(b.p-pos).len()>100:(!nearPlayers(b.p,100)||int(people.size())>=limiteSala)){
    it=b.passageiros.erase(it);
    continue;
   }
   if(!saidaOnibus(b,q,false))break;
   people.push_back({q,dir(b.a),12,0,1.42,0,0,0,it->look});
   it=b.passageiros.erase(it);
  }
 }
 if(elapsed>=refreshPeople){populate();refreshPeople=elapsed+.5;}
 // O temporizador controla a exibição do corpo. Só os sobreviventes levantam.
 people.erase(remove_if(people.begin(),people.end(),[dt](const Walker &w){
  return !w.vida&&w.fallen<=dt;
 }),people.end());
 setores::atualizar(setores::Pessoas,people);setores::atualizar(setores::Frota,fleet);
 const bool regional=centers.empty()&&populacao::ligada;
 if(regional)rotina::observar();
 for(auto &w:people){
  if(w.fallen>0){
   if(regional)rotina::largar(w);
   calcadas::sairConversa(w);w.faixa=-1;w.cruzando=false;
   w.impulso.avancar(w.p,dt);w.fallen=max(0.,w.fallen-dt);
   continue;
  }
  if(w.boarded)continue;
  if(w.recuo>0){
   P q=w.p+w.empurrao*(min(w.recuo,dt)*w.recuo*7);
   if(!blocked(q,.27)&&livreDeCarros(q))w.p=q;
   w.recuo=max(0.,w.recuo-dt);continue;
  }
  if(calcadas::esquivar(w,dt,jogadores))continue;
  w.pressa=max(0.,w.pressa-dt);w.olhando=max(0.,w.olhando-dt);w.ouviu=max(0.,w.ouviu-dt);w.curioso=max(0.,w.curioso-dt);
  if(calcadas::atravessar(w,dt))continue;
  w.social=max(0.,w.social-dt);
  w.decisao-=dt;
  if(w.decisao<=0){
   w.decisao=.16+.012*(w.look%7);
   if(regional)rotina::decidir(w);
   if(!w.ficar)calcadas::interagir(w);
  }
  if(w.ficar&&w.panic<=0){w.phase+=dt;continue;}
  if(regional&&w.lider&&rotina::seguir(w,dt))continue;
  if(w.waiting){
   for(auto &b:fleet)if(b.wait>0){
    P target=b.entrada();
    double gap=(target-w.p).len();
    if(gap>4.4)continue;
    if(gap<.15){
     b.passageiros.push_back({w.look,b.paradas+1+w.look%3});
     w.boarded=true;
    }
    else{w.f=(target-w.p)*(1/gap);w.p=w.p+w.f*(dt*1.8);w.phase+=dt*5;}
    break;
   }
   continue;
  }
  if(regional&&rotina::descolar(w,dt))continue;
  if(w.pause>0){w.pause=max(0.,w.pause-dt);if(!w.pause)calcadas::sairConversa(w);continue;}
  if(w.panic>0)w.panic-=dt;
  double step=dt*(w.panic>0?4.9:w.pace*(w.pressa>0?1.6:1));P q=w.p+w.f*step;
  if(w.desvio>0){
   w.desvio-=dt;
   P lado=q+w.f.right()*(dt*.95);
   if(!blocked(lado,.25)&&livreDeCarros(lado))q=lado;else w.desvio=0;
  }
  if(w.range<step&&calcadas::continuar(w))continue;
  if(w.range<step||(q-pos).len()<.85||(!driving&&(q-park).len()<1.67)){
   w.f=w.f*(-1);swap(w.behind,w.range);w.pause=w.panic>0?0:rnd(.3,2.5);continue;
  }
  if(int(w.phase*3)!=int((w.phase+step*3)*3)){
   bool wall=blocked(q+w.f*.25,.24)||!livreDeCarros(q);
   if(!wall)wall=tocaOnibus(q,.44);
   if(wall){w.f=w.f*(-1);swap(w.behind,w.range);w.pause=.6;continue;}
  }
  w.p=q;w.phase+=step*3;w.range-=step;w.behind+=step;
 }
 // Separa os corpos também nas travessias, conversas e filas.
 auto mover=[](Walker &w,P delta){
  P q=w.p+delta;
  if(blocked(q,.26)||!livreDeCarros(q))return false;
  if(tocaOnibus(q,.28))return false;
  w.p=q;return true;
 };
 for(auto &w:people){
  if(w.boarded||w.fallen||w.sentado)continue;
  if(centers.empty()&&!driving&&!pedalando&&aBordo<0){
   P d=w.p-pos;double l=d.len();
   if(l<.63)mover(w,dir(d.angle())*(.63-l));
  }
  int eu=int(&w-people.data());
  for(int i:setores::emOrdem(setores::Pessoas,people,w.p,.6)){
   if(i>=eu)break;
   auto &v=people[i];
   if(v.boarded||v.fallen||v.sentado)continue;
   P d=w.p-v.p;if(d.dot(d)>=.36)continue;
   P meio=dir(d.angle())*((.60-d.len())*.5);
   bool a=mover(w,meio),b=mover(v,meio*(-1));
   if(!a&&b)mover(v,meio*(-1));
   if(a&&!b)mover(w,meio);
  }
 }
}
void chooseGun(int n){
 if(pe.agua&&n)return;
 if(n<0||n>armas::total)return;
 if(carona>=0||pedalando||aBordo>=0||driving||observing){tell("Saia a pé para usar armas");return;}
 weapon=n;reloadTime=flash=0;trigger=false;
 recoilPitch=recoilYaw=armaKick=espalhamentoArma=0;
 if(!weapon)pe.inclinacao=clamp(pe.inclinacao,-.46,.62);
 // A mira começa para onde a câmera aponta.
 angle=camAngle;
}
bool armed(){return weapon&&!driving&&!observing;}
void reloadGun(){
 if(armed()&&roundsLeft[weapon]<capacity[weapon]&&reloadTime<=0)reloadTime=1.18;
}
bool atingirMoto(const Mira &m,double &reach,P &ponto,int &look,Acerto &golpe,int &capacete);
namespace policia {
 int alvoPolicial(const Mira&,double&,Acerto&);
 void ferirAgente(int,Acerto);
}
void alertarCondutores(P origem);
namespace moradores{void naMira(P,P,double);void espantar(P,double);bool desenharNaRua(const Walker&,bool);}
void shoot(){
 if(!armed()||cooldown>0||reloadTime>0)return;
 if(!roundsLeft[weapon]){reloadGun();return;}
 roundsLeft[weapon]--;cooldown=armas::modelos[weapon].intervalo;flash=.074;
 const auto &modelo=armas::modelos[weapon];
 double movimento=clamp(speed/7.,0.,1.);
 double agachar=pe.agachar>.2?.5:1.;
 double variacao=(modelo.espalhamento*(.35+movimento*1.15)/agachar)
                 +(espalhamentoArma*.018);
 espalhamentoArma=min(.12,espalhamentoArma+(.08+movimento*.16));
 recoilPitch=min(.12,recoilPitch+modelo.recuo*(1.+movimento*.35));
 recoilYaw=min(.08,recoilYaw+(rnd(-1,1)*modelo.recuoLateral));
 armaKick=min(.18,armaKick+.075);
 if(!muted)shotSound=1;
 auto m=miraAtual();P f=m.f;double reach=armas::modelos[weapon].alcance;
 m.f=dir(m.f.angle()+rnd(-variacao,variacao));
 f=m.f;
 shotStart=pos+f*.84+f.right()*.22;
 for(double t=.65;t<reach;t+=.34){
  P q=m.ponto(t);bool obstructed=blocked(q,.06)&&!canalCollision(q,.1);
  if((q-park).len()<1.5)obstructed=true;
  if(tocaOnibus(q,0))obstructed=true;
  for(auto &v:traffic)if((v.p-q).len()<1.6)obstructed=true;
  if(obstructed){reach=t;break;}
 }
 if(online()){
  sendShot(reach);shotEnd=m.ponto(reach);shotZ=m.altura(reach);return;
 }
 Walker *victim=nullptr;Acerto golpe=Errou;
 alertarCondutores(pos);moradores::naMira(pos,f,reach);moradores::espantar(pos,40);
 for(auto &w:people){
  if(w.fallen>0||w.boarded)continue;
  P d=w.p-pos;double t=d.dot(f);
  if(t>.5&&t<reach)if(auto acerto=localizar(w,m,t)){victim=&w;reach=t;golpe=acerto;}
  if(d.len()<32)calcadas::fugir(w,d,4.6);
 }
 Acerto acertoPM=Errou;
 int pm=policia::alvoPolicial(m,reach,acertoPM);
 P pontoMoto;int lookMoto=1;Acerto golpeMoto=Errou;int capaceteMoto=0;
 if(atingirMoto(m,reach,pontoMoto,lookMoto,golpeMoto,capaceteMoto)){
  policia::delito(lookMoto==lookPM?policia::AbaterPolicial:policia::HomicidioCivil);sangue(pontoMoto,f,m.altura(reach),lookMoto,golpeMoto,false,capaceteMoto);hitFlash=.2;
 }else if(pm>=0)policia::ferirAgente(pm,acertoPM);
 else if(victim){
  bool integro=victim->vida==100;
  Acerto res=ferir(*victim,golpe,weapon);
  if(!victim->vida)policia::delito(integro?policia::HomicidioCivil:policia::FinalizarCivil);
  else if(integro)policia::delito(policia::FerirCivil);
  else policia::ouvirDisparo();
  sangue(victim->p,f,m.altura(reach),victim->look,res,true);hitFlash=.2;
 }else policia::delito(policia::Disparo);
 shotEnd=m.ponto(reach);shotZ=m.altura(reach);
}
void updateStreet(double dt){
 if(!online()){moveBuses(dt);updatePeople(dt);}
 cooldown=max(0.,cooldown-dt);flash=max(0.,flash-dt);hitFlash=max(0.,hitFlash-dt);
 recoilPitch=max(0.,recoilPitch-dt*.85);
 recoilYaw*=max(0.,1-dt*8);
 armaKick=max(0.,armaKick-dt*1.8);
 espalhamentoArma=max(0.,espalhamentoArma-dt*(pe.baixo?.8:.42));
 if(!armed()){reloadTime=0;return;}
 if(reloadTime>0){
  reloadTime-=dt;if(reloadTime<=0)roundsLeft[weapon]=capacity[weapon];
 }
 if(trigger)shoot();
 if(!roundsLeft[weapon])reloadGun();
}
void drawStreet(P eye){
 for(auto &b:fleet)if(campo.dentro(b.p,campo.onibus)&&campo.visivel(b.p,7.5))busModel(b);
 for(auto &w:people){
  P d=w.p-eye;
  if(w.boarded||d.dot(d)>95*95||!campo.visivel(w.p,2.4+w.impulso.z))continue;
  if(!w.fallen&&w.susto<=0&&moradores::desenharNaRua(w,d.dot(d)<22*22))continue;
  Postura gesto;
  if(w.conversa){
   int lado=w.look%2;
   gesto.braco[lado]=-14+sin(elapsed*4+w.look)*9;
   gesto.cotovelo[lado]=-55+sin(elapsed*5+w.look)*24;
  }
  double salto=0;
  if(w.susto>0&&!w.fallen){
   double t=1-w.susto/.36;
   salto=.17*4*t*(1-t);
   gesto.braco[0]=-65;gesto.braco[1]=-38;
   gesto.cotovelo[0]=-42;gesto.cotovelo[1]=-70;
   gesto.coxa[0]=-36;gesto.joelho[0]=56;gesto.joelho[1]=29;
  }
  if(w.fallen>0&&w.semCabeca&&corpoDecapitado(w.p,w.f.angle(),w.look))continue;
  person(w.p,w.susto>0?w.esquiva.angle():w.olhando>0?w.olha.angle():w.f.angle(),w.pause>0?0:sin(w.phase)*(w.panic>0?45:24),w.look,0,w.fallen>0,(w.conversa||salto)?&gesto:nullptr,w.impulso.z+salto,false,-1,w.semCabeca,0,false,true);
 }
 desenharImpactos(eye,campo.frente);
 if(flash>0&&armed()&&!emPrimeira()){
  glLineWidth(2);color(0xffda7a);glBegin(GL_LINES);v(shotStart,1.38);v(shotEnd,shotZ);glEnd();glLineWidth(1);
  cylinder(shotStart,1.31,1.5,.12,.02,0xffbf42,7);
  for(int i=0;i<6;i++){
   P q=shotEnd+dir(i*2.4)*.13;box(q.x,q.y,shotZ-.13+.06*i,.05,.05,.055,0xffce6b);
  }
 }
}
