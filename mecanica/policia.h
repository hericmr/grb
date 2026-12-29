#include "uniforme_pm.h"
namespace rota {vector<P> calcular(P a,P b,bool livre,const double *rumo);}
// Perseguição local. As viaturas entram na lista de colisões com IDs negativos.
namespace policia {
struct Unidade {
 bool ativa=false,vendo=false,aPe=false,semViatura=false,guarda=false; // guarda: farda azul
 P p,agente,destino;
 bool voltando=false;
 double procura=0,reconhecendo=0,ritmo=0;
 int setor=0,vida=100;
 double queda=0,espera=.45,ataque=0,clarao=0,golpe=0,imune=0;
 P fimTiro,movimento;
 double trocaLado=0,lado=0,desvio=1,desviar=0;
 bool comViatura()const{return ativa&&!semViatura;}
 P origem()const{return aPe?agente:p;}
 double rumo()const{return aPe?rumoAgente:a;}
 double a=0,v=0,giro=0,parada=0,passo=0,rumoAgente=0;
 // Direção da viatura, em perseguicao.h.
 vector<P> rota;size_t trecho=1;P fimRota,empurrao;
 double refazer=0,re=0,descanso=0,recuar=0,perdida=0,olharFrente=0,brecha=0,tonto=0,giroBatida=0;
 bool bloqueio=false;double tempoBloqueio=0;P sentidoBloqueio;
 // Salto para fora do caminho de um carro.
 bool decidiu=false;double salto=0;P fugaSalto;
 // PM de bicicleta, em ronda_bike.h.
 bool bike=false;int via=-1,capacete=0;double pedalada=0,inclinacao=0;
 bool semCabeca=false;Impulso impulso{};
 bool exposto()const{return ativa&&vida&&(aPe||bike);}
};
constexpr array<double,6> limiarEstrela={10,40,95,185,315,480};
int calcularNivel(double calor){
 int n=0;
 for(double m:limiarEstrela)if(calor>=m)n++;
 return n;
}
struct Ocorrencia {
 array<Unidade,12> equipe{}; // 0 a 3 com viatura, 4 e 5 de bicicleta, 6 e 7 no bloqueio, 8 a 11 da guarda
 double calor=0,calma=0,choque=0,desdeMorte=60;
 int nivel=0;
 double dano=0;
 P ultimo,velocidade;
 double rumo=0;
 int veiculo=-1;bool montado=false;
 double raio()const{return 22+6*nivel;}
 double alcance()const{return ajustes::visao+(nivel-1)*3;}
 double abertura()const{return (.30+.014*nivel)*PI;}
 void registrar(){
  ultimo=pos;semContato=0;rumo=angle;
  veiculo=driving?modelo:-1;montado=pedalando||aBordo>=0;
  velocidade=driving||pedalando?dir(angle)*speed:pe.velocidade;
  for(auto &u:equipe){u.procura=0;u.setor=0;u.reconhecendo=0;}
 }
 double semContato=0,despacho=0,retido=0,visao=0;
 bool vista=false,som=false;
 int prazo()const{return 10+3*nivel;}
 int limite()const{return min(4,1+nivel/2+(nivel==3));}
 bool escalado(int i)const{return i<limite()||i>=4;}
 double proximoBloqueio=0;
} caso;
bool emPerseguicao(){return caso.nivel>0;}
void limpar(){caso={};if(!online())myHP=100;}
bool livre(P a,P b){
 P d=b-a;
 int n=int(d.len()/2.5)+1;
 for(int i=1;i<n;i++)if(blocked(a+d*(double(i)/n),.12))return false;
 return true;
}
bool testemunhaPolicial(double raio){
 for(auto &u:caso.equipe)if(u.ativa&&u.vida){
  P o=u.origem();
  if((o-pos).len()<raio&&livre(o,pos))return true;
 }
 for(auto &t:traffic)if(t.id>=0&&oficial(t.paint)&&(t.p-pos).len()<raio&&livre(t.p,pos))return true;
 if(mapa::viaturaPerto(raio))return true;
 return false;
}
bool alertaAudivel(double raioPolicia,double raioCivil){
 if(caso.vista)return true;
 for(auto &u:caso.equipe)if(u.ativa&&u.vida&&(u.origem()-pos).len()<raioPolicia)return true;
 for(auto &t:traffic)if(t.id>=0&&oficial(t.paint)&&(t.p-pos).len()<raioPolicia)return true;
 if(mapa::viaturaPerto(raioPolicia))return true;
 for(auto &w:people)if(!w.fallen&&!w.boarded&&(w.p-pos).len()<raioCivil)return true;
 return false;
}
struct RegraDelito{double ganho;int minimo;double teto;bool furtivo;};
RegraDelito regra(Delito tipo){
 switch(tipo){
 case Disparo:return {10,1,14,false};
 case FurtoLeve:return {10,1,15,true};
 case RouboVeiculo:return {12,1,18,true};
 case RouboViatura:return {40,2,70,false};
 case Agressao:return {4,1,18,false};
 case NocauteCivil:return {8,1,65,false};
 case Atropelamento:return {8,1,72,false};
 case FerirCivil:return {6,1,75,false};
 case FinalizarCivil:return {8,1,145,false};
 case HomicidioCivil:return {14,1,145,false};
 case AgredirPolicial:return {12,1,65,false};
 case FerirPolicial:return {18,2,540,false};
 case FinalizarPolicial:return {27,3,540,false};
 case AbaterPolicial:return {45,3,540,false};
 }
 return {10,1,14,false};
}
void delito(Delito tipo){
 if(online())return;
 auto &c=caso;
 if(!c.nivel){
  switch(tipo){
   case HomicidioCivil:case FinalizarCivil:{
    bool segunda=c.desdeMorte<60-1e-8;
    c.desdeMorte=0;
    if(!segunda)return;
    tipo=HomicidioCivil; // Mesma pontuação para morte direta ou após ferimentos.
    break;
   }
   case RouboViatura:case AgredirPolicial:case FerirPolicial:
   case FinalizarPolicial:case AbaterPolicial:break;
   default:return;
  }
 }
 auto r=regra(tipo);
 int antes=c.nivel;
 if(c.calor<r.teto)c.calor=min(r.teto,c.calor+r.ganho);
 c.calor=max(c.calor,limiarEstrela[r.minimo-1]);
 c.nivel=max(c.nivel,calcularNivel(c.calor));
 c.calma=0;
 if(r.furtivo&&antes>0&&c.nivel==antes&&!c.vista&&!testemunhaPolicial(36))return;
 if(tipo==Disparo&&antes>0&&c.nivel==antes&&!alertaAudivel(95,36))return;
 c.registrar();c.visao=0;
}
void tomarViatura(int id,P fuga,double rumo,bool daGuarda){
 // Uma viatura despachada já tem um agente, inclusive se ele desembarcou.
 int i=id<0?-1-id:0;
 if(id>=0){
  while(i<caso.limite()&&caso.equipe[i].ativa)i++;
  if(i==caso.limite())return;
  caso.equipe[i]={};
 }
 auto &u=caso.equipe[i];
 if(!u.aPe){u.agente=fuga;u.rumoAgente=rumo;u.movimento={};}
 u.ativa=u.aPe=u.semViatura=true;if(id>=0)u.guarda=daGuarda;
 u.voltando=false;u.v=0;
}
void ouvirDisparo(){
 if(online()||!caso.nivel)return;
 caso.calma=0;
 if(alertaAudivel(95,36)){caso.registrar();caso.visao=0;}
}
void definirEstrelas(int nivel){
 if(online())return;
 nivel=clamp(nivel,0,6);
 if(!nivel){limpar();return;}
 caso.nivel=nivel;
 caso.calor=limiarEstrela[nivel-1];
 caso.calma=0;
 caso.registrar();caso.visao=0;
}
// O reconhecimento só acumula enquanto houver contato visual contínuo.
bool observar(Unidade &u,double dt){
 P origem=u.origem(),d=pos-origem;
 double dist=d.len();
 bool dentro=dist<caso.alcance()&&(dist<5||d.dot(dir(u.rumo()))>=dist*cos(caso.abertura()));
 if(!dentro||!livre(origem,pos)){u.reconhecendo=0;return false;}
 if(caso.semContato>.5&&driving&&caso.veiculo!=modelo&&dist>10){
  u.reconhecendo+=dt;
  return u.reconhecendo>=1.5;
 }
 return true;
}
// As equipes escolhem saídas diferentes ao redor do último ponto confirmado.
// Projeta a direção observada em faixas reais, sem consultar o jogador oculto.
P buscar(Unidade &u,int indice,double dt){
 auto &c=caso;
 u.procura-=dt;
 if(u.procura>0)return u.destino;
 u.procura=3.8;
 double raio=c.raio();
 double rumo=c.velocidade.len()>1?c.velocidade.angle():c.rumo;
 double a=rumo+indice*PI*.5+u.setor++*2.4;
 P alvo=c.ultimo+dir(a)*(raio*.8);
 double melhor=1e9;
 u.destino=c.ultimo;
 int x=int(floor(alvo.x/128)),y=int(floor(alvo.y/128));
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto it=viario::setores.find({i,j});
  if(it==viario::setores.end())continue;
  for(int id:it->second){
   auto &r=viario::ruas[id];P f=viario::rumo(id),l=f.right()*(r.faixa*.01);
   P q=closest(alvo,viario::nos[r.de].p+l,viario::nos[r.ate].p+l);
   if((q-c.ultimo).len()>raio||(q-u.origem()).len()<7)continue;
   double custo=(q-alvo).len()+max(0.,-(q-u.origem()).dot(dir(u.rumo())))*.45;
   for(auto &outra:c.equipe)if(&outra!=&u&&outra.procura>0&&(q-outra.destino).len()<10)custo+=20;
   if(custo>=melhor||blocked(q,1.05))continue;
   melhor=custo;u.destino=q;
  }
 }
 return u.destino;
}
bool obstaculo(P q,const Unidade *propria){
 if(!driving&&pertoDaLataria(q,park,parkAngle,1.04))return true;
 if(setores::algum(setores::Transito,traffic,q,4,[&](auto &t){return t.id>=0&&pertoDaLataria(q,t.p,t.a,1.08);}))return true;
 if(setores::algum(setores::Vagas,vagas,q,4,[&](auto &v){return pertoDaLataria(q,v.p,v.a,1.08);}))return true;
 if(tocaOnibus(q,1.12))return true;
 for(auto &u:caso.equipe)if(&u!=propria&&u.comViatura()&&pertoDaLataria(q,u.p,u.a,1.1))return true;
 return false;
}
bool despachar(Unidade &u,int indice){
 // Amostra somente os setores ao redor da última denúncia.
 P centro=caso.ultimo;
 int x=int(floor(centro.x/128)),y=int(floor(centro.y/128));
 double melhor=1e9;P ponto;double a=0;
 P frente=dir(caso.rumo);
 // Contra um alvo rápido, a equipe sai mais longe e de preferência adiante.
 bool rapido=caso.velocidade.len()>12;
 double maximo=rapido?98:76,ideal=rapido?78:57;
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto setor=viario::setores.find({i,j});
  if(setor==viario::setores.end())continue;
  for(int id:setor->second){
   auto &r=viario::ruas[id];P f=viario::rumo(id);
   P inicio=viario::nos[r.de].p+f.right()*(r.faixa*.01);
   double len=viario::comprimento(id);
   for(double s=4;s<len;s+=10){
    P q=inicio+f*s,d=centro-q;double dist=d.len();
    if(dist<42||dist>maximo||(q-pos).len()<35||d.dot(f)<.48*dist)continue;
    double custo=abs(dist-ideal)+dist-d.dot(f)+(indice%2||rapido?1:-1)*d.dot(frente)*.32;
    if(campo.frente.len()>.9&&campo.visivel(q,3.6))custo+=45;
    if(custo>=melhor||obstaculo(q,nullptr)||obstaculo(q+f*2,nullptr)||obstaculo(q-f*2,nullptr))continue;
    if(blocked(q,1.05)||blocked(q+f*2,.92)||blocked(q-f*2,.92))continue;
    melhor=custo;ponto=q;a=f.angle();
   }
  }
 }
 if(melhor==1e9)return false;
 u={};u.ativa=true;u.p=ponto;u.a=a;u.v=10;
 return true;
}
// O primeiro agente fecha a distância. A segunda equipe dá cobertura a
// partir de duas estrelas. Com quatro estrelas, todos podem usar pistola.
bool atirador(int indice){return caso.nivel>=4||(caso.nivel>=2&&indice%2);}
double distanciaTiro(){return 18+caso.nivel*3;}
bool linhaTiro(P a,P b){
 P d=b-a;
 int n=int(d.len()/.42)+1;
 for(int i=1;i<n;i++){
  P q=a+d*(double(i)/n);
  if(blocked(q,.06)&&!canalCollision(q,.1))return false;
  if(!driving&&pertoDaLataria(q,park,parkAngle,.02))return false;
  auto atinge=[&](auto &v){return pertoDaLataria(q,v.p,v.a,.02);};
  if(setores::algum(setores::Transito,traffic,q,2.6,atinge)||setores::algum(setores::Vagas,vagas,q,2.6,atinge))return false;
  for(auto &u:caso.equipe)if(u.comViatura()&&pertoDaLataria(q,u.p,u.a,.02))return false;
  if(tocaOnibus(q,0))return false;
 }
 return true;
}
// Em guarda.h. A dupla atingida ou que vê o crime entra na perseguição.
void provocarGuarda(const function<bool(P)> &atingida);
void chamarGuarda();
void devolverGuarda();
int lookAgente(const Unidade &u){return u.guarda?lookGuarda:lookPM;}
int alvoPolicial(const Mira &m,double &distancia,Acerto &golpe){
 int alvo=-1;
 provocarGuarda([&](P p){
  double t=(p-pos).dot(m.f);if(t<=.5||t>=distancia)return false;
  Walker corpo{};corpo.p=p;corpo.look=8;
  return localizar(corpo,m,t)&&linhaTiro(m.ponto(.5),m.ponto(t));
 });
 for(int i=0;i<int(caso.equipe.size());i++){
  auto &u=caso.equipe[i];
  if(!u.exposto())continue;
  double t=(u.origem()-pos).dot(m.f);
  if(t<=.5||t>=distancia)continue;
  Walker corpo{};corpo.p=u.origem();corpo.look=8;
  Acerto acerto=localizar(corpo,m,t);
  if(!acerto||!linhaTiro(m.ponto(.5),m.ponto(t)))continue;
  alvo=i;distancia=t;golpe=acerto;
 }
 return alvo;
}
void abater(Unidade &u){
 u.vendo=false;u.queda=7;caso.retido=0;
 if(!u.comViatura())return;
 // A vaga permanece após o fim da busca ou o despacho de outro agente.
 int id=-1-int(&u-caso.equipe.data());
 traffic.erase(remove_if(traffic.begin(),traffic.end(),[id](const Traffic &t){return t.id==id;}),traffic.end());
 estacionarCarro({u.p,u.a,tatica::tipo});
 u.semViatura=true;
}
bool passagem(P q,const Unidade &u);
P guiar(Unidade &u,P alvo,double dt,double &limite);
#include "ronda_bike.h"
void ferirAgente(int i,Acerto golpe){
 auto &u=caso.equipe[i];
 descerDaBike(u);
 bool integro=u.vida==100;
 u.vida=golpe==Cabeca?0:max(0,u.vida-armas::modelos[weapon].dano);
 u.ataque=0;u.espera=max(u.espera,.4);u.ritmo=0;
 u.semCabeca=golpe==Cabeca&&arrancaNoTiro(weapon);
 P tiro=dir((u.agente-pos).angle());
 sangue(u.agente,tiro,golpe==Cabeca?1.6:1.15,lookAgente(u),u.semCabeca?Decapitado:golpe,true,u.capacete);
 if(!u.vida){
  abater(u);
  tell("Agente fora de ação");
  delito(integro?AbaterPolicial:FinalizarPolicial);
 }else if(integro)delito(FerirPolicial);
 else ouvirDisparo();
 hitFlash=.2;
}
void atirarDaViatura(Unidade &u,int indice);
void combater(Unidade &u,int indice,double dt){
 u.espera=max(0.,u.espera-dt);
 u.clarao=max(0.,u.clarao-dt);
 if(u.comViatura()&&!u.aPe){atirarDaViatura(u,indice);return;}
 if(!u.aPe||!u.vendo||u.salto>0||u.voltando||aBordo>=0||porta.tempo||((driving||pedalando)&&!atirador(indice))){
  u.ataque=0;return;
 }
 P d=pos-u.agente;
 double dist=d.len();
 bool tiro=atirador(indice);
 if(dist>(tiro?distanciaTiro():1.86)||(!tiro&&pe.z>.58)){
  u.ataque=0;return;
 }
 if(u.espera>0)return;
 if(d.dot(dir(u.rumoAgente))<.86*dist||!linhaTiro(u.agente,pos)){u.ataque=0;return;}
 if(!u.ataque){
  u.ataque=tiro?1.05-.09*caso.nivel:.38;
  return;
 }
 u.ataque=max(0.,u.ataque-dt);
 if(u.ataque>0)return;
 u.espera=tiro?1.7-.16*caso.nivel:.68;
 if(tiro){
  u.clarao=.12;
  u.fimTiro=pos;
  // Correr de lado e manter distância tornam mais difícil acertar.
  double lateral=abs(caso.velocidade.dot(dir(u.rumoAgente).right()));
  double chance=clamp(.78+.035*caso.nivel-.012*dist-.055*lateral,.2,.96);
  if(!muted)shotSound=1;
  if(rnd(0,1)>chance){u.fimTiro=pos+dir(u.rumoAgente).right()*1.2;return;}
 }else u.golpe=.23;
 myHP=max(0,myHP-(tiro?6+caso.nivel:12));
 caso.dano=.35;
}
#include "patrulha_pe.h"
#include "perseguicao.h"
bool golpearAgente(P origem,P frente,double &melhor,bool forte,int dano){
 Unidade *alvo=nullptr;
 provocarGuarda([&](P p){P d=p-origem;double l=d.len();return l<melhor&&d.dot(frente)>=l*.68&&livre(origem,p);});
 for(auto &u:caso.equipe){
  if(!u.exposto())continue;
  P d=u.origem()-origem;double dist=d.len();
  if(dist>=melhor||d.dot(frente)<dist*.68)continue;
  bool ok=true;
  for(int i=1;i<=6;i++){
   P p=origem+d*(i/6.);
   if(blocked(p,.1)||!livreDeCarros(p))ok=false;
   if(tocaOnibus(p,.1))ok=false;
  }
  if(ok){melhor=dist;alvo=&u;}
 }
 if(!alvo)return false;
 auto &u=*alvo;
 descerDaBike(u);
 bool integro=u.vida==100;
 u.vida=max(0,u.vida-dano);
 u.ataque=0;u.espera=max(u.espera,.5);u.ritmo=0;
 P recuo=u.agente+dir((u.agente-origem).angle())*(forte?.36:.22);
 if(passagem(recuo,u))u.agente=recuo;
 if(!u.vida){
  P f=dir((u.agente-origem).angle());
  u.semCabeca=arrancaNoGolpe(forte);
  if(u.semCabeca)sangue(u.agente,f,1.6,lookAgente(u),Decapitado,true,u.capacete);
  else u.impulso={f*2.4,0,1.1};
  abater(u);
  tell("Agente fora de ação");
  delito(integro?AbaterPolicial:FinalizarPolicial);
 }else delito(AgredirPolicial);
 return true;
}
void atropelarAgentes(P veiculo,double a,double v,bool carro){
 if(online()||abs(v)<(carro?2.5:5.5))return;
 P f=dir(a),r=f.right();
 provocarGuarda([&](P p){
  P d=p-veiculo;return carro?pertoDaLataria(p,veiculo,a,.26):abs(d.dot(f))<1.15&&abs(d.dot(r))<.68;
 });
 for(auto &u:caso.equipe){
  if(!u.exposto()||u.imune>0)continue;
  P d=u.origem()-veiculo;
  bool bateu=carro?pertoDaLataria(u.origem(),veiculo,a,.26):(abs(d.dot(f))<1.15&&abs(d.dot(r))<.68);
  if(!bateu)continue;
  descerDaBike(u);
  bool integro=u.vida==100;
  u.imune=.9;u.ataque=0;u.espera=max(u.espera,.75);u.ritmo=0;
  int dano=abs(v)>=12?100:clamp(int(abs(v)*6.5),22,70);
  u.vida=max(0,u.vida-dano);
  P empurrao=u.agente+dir(d.len()>.05?d.angle():a)*.55;
  if(passagem(empurrao,u))u.agente=empurrao;
  u.semCabeca=!u.vida&&gravidadeImpacto(v)==Decapitado;
  if(!u.vida){
   u.impulso=lancar(u.agente,veiculo,a,v);
   u.rumoAgente=u.impulso.velocidade.angle()+PI;
  }
  if(abs(v)>=6)sangue(u.agente,f*(v>=0?1:-1),1.,lookAgente(u),u.vida?Corpo:max(Cabeca,gravidadeImpacto(v)),false,u.capacete);
  if(!u.vida){
   abater(u);
   tell("Agente fora de ação");
   delito(integro?AbaterPolicial:FinalizarPolicial);
  }else delito(integro?FerirPolicial:AgredirPolicial);
 }
}
void colidirViatura(P veiculo,P sentido){
 if(online())return;
 // A viatura atingida desliza com a batida, como no bloqueio.
 for(auto &u:caso.equipe)if(u.comViatura()){
  P d=u.p-veiculo;
  if(d.len()>5.3||d.dot(sentido)<d.len()*.25)continue;
  double lado=clamp(d.dot(sentido.right()),-1.5,1.5);
  empurrarViatura(u,sentido*7.5+sentido.right()*(lado*2),lado*1.3);
 }
 if(caso.choque>0)return;
 auto bateu=[&](P alvo){
  P d=alvo-veiculo;
  return d.len()<5.1&&d.dot(sentido)>d.len()*.25;
 };
 bool atingiu=false;
 for(auto &t:traffic)if(t.id>=0&&oficial(t.paint)&&bateu(t.p))atingiu=true;
 for(auto &u:caso.equipe)if(u.comViatura()&&bateu(u.p))atingiu=true;
 if(!atingiu)return;
 caso.choque=2.5;
 delito(AgredirPolicial);
}
void perseguir(Unidade &u,double dt,int indice){
 auto &c=caso;
 bool varrer=!c.vista&&c.semContato>1.5;
 if(u.bloqueio)vigiarBloqueio(u,dt);
 if(u.aPe){
  if(u.comViatura())deslocada(u,dt);
  if(!esquivarDoCarro(u,dt))andarAgente(u,c.ultimo,dt,indice,varrer);
  return;
 }
 P alvo=c.ultimo;
 if(varrer&&(indice||u.setor||(u.p-c.ultimo).len()<12||c.semContato>5))alvo=buscar(u,indice,dt);
 if(u.bike)pedalarPM(u,alvo,dt,varrer);
 else dirigirViatura(u,alvo,dt,indice,varrer);
}
void encerrar(bool presa){
 int vida=myHP;
 devolverBikes();devolverGuarda();limpar();
 if(presa){
  iniciarEntregador();carteira::debitar(carteira::multa);
  tell("Presa • -"+carteira::reais(carteira::multa)+" • De volta à orla");
  operacao::aoPerder("A polícia prendeu você");
 }else{
  // Os ferimentos continuam. Um lanche no MacLixo recupera a vida.
  myHP=vida;tell("Você despistou a polícia");operacao::aoDespistar();
 }
}
void atualizar(double dt){
 auto &c=caso;
 if(!c.nivel)c.desdeMorte=min(60.,c.desdeMorte+dt);
 if(!online())reporRonda();
 c.choque=max(0.,c.choque-dt);
 if(!c.nivel)return;
 if(online()){limpar();return;}
 bool simular=!emCena()||tomada.ativa;
 // Uma ronda próxima assume o chamado sem trocar de posição.
 if(!c.equipe[0].ativa&&c.semContato<2.5&&simular){
  for(auto it=traffic.begin();it!=traffic.end();++it){
   if(it->id<0||it->paint!=tatica::tipo||(it->p-c.ultimo).len()>78)continue;
   auto &u=c.equipe[0];u={};u.ativa=true;u.p=it->p;u.a=it->a;u.v=it->v;u.giro=it->giro;
   condutores[it->id].removido=true;traffic.erase(it);
   c.despacho=1.05;c.visao=0;break;
  }
 }
 // Integrar junto com o trânsito, inclusive entre verificações de visibilidade.
 if(simular&&dt>1e-8){
  double passo=dt;
  c.despacho-=passo;c.visao-=passo;c.dano=max(0.,c.dano-passo);
  c.calma+=passo;
  if(c.calma>4)c.calor=max(limiarEstrela[c.nivel-1],c.calor-1.2*passo);
  bool perto=false;c.vista=c.som=false;
  // Primeiro observar e compartilhar o contato. Depois mover todas as equipes.
  if(c.visao<=1e-8){chamarBikes();chamarGuarda();}
  for(int i=0;i<int(c.equipe.size());i++){
   if(!c.escalado(i))continue;
   auto &u=c.equipe[i];
   u.imune=max(0.,u.imune-passo);
   double longe=u.bloqueio?direcao::raioBloqueio:108;
   if(u.ativa&&(u.semViatura||(u.p-pos).len()>longe)&&(u.origem()-pos).len()>longe){
    devolverBike(u);
    u.ativa=false;
   }
   if(i<primeiraBike&&!u.ativa&&c.despacho<=0&&c.semContato<2.5){
    c.despacho=despachar(u,i)?1.05:.45;
   }
   if(!u.ativa)continue;
   if(!u.vida){
    u.queda-=passo;u.impulso.avancar(u.agente,passo);
    if(u.queda<=0)u.ativa=false;
    continue;
   }
   P origem=u.origem();
   double dist=(origem-pos).len();
   if(c.visao<=1e-8)u.vendo=observar(u,.1);
   if(dist>c.alcance())u.vendo=false;
   c.vista|=u.vendo;
   if(u.vendo&&(u.aPe?dist<2.3:u.bike?dist<2.6:dist<6.4&&(driving||pedalando))&&abs(speed)<1.8&&!porta.tempo&&livre(origem,pos))perto=true;
  }
  if(c.visao<=1e-8)c.visao=.1;
  if(c.vista)c.registrar();
  // Bloqueio na rua por onde o jogador vem, a partir de três estrelas.
  c.proximoBloqueio-=passo;
  if(c.nivel>=3&&c.vista&&driving&&speed>direcao::velocidadeBloqueio&&c.proximoBloqueio<=0)
   c.proximoBloqueio=montarBloqueio()?26-2*c.nivel:1.5;
  if(!c.vista)c.semContato+=passo;
  for(int i=0;i<int(c.equipe.size());i++){
   auto &u=c.equipe[i];if(!c.escalado(i)||!u.ativa||!u.vida)continue;
   u.golpe=max(0.,u.golpe-passo);
   perseguir(u,passo,i);
   combater(u,i,passo);
   if(!myHP){
    devolverBikes();devolverGuarda();iniciarEntregador();carteira::debitar(carteira::hospital);
    tell("Sem vida • Hospital -"+carteira::reais(carteira::hospital));
    operacao::aoPerder("Você foi parar no hospital");return;
   }
   c.som|=u.comViatura()&&!u.aPe&&c.semContato<1.5&&(u.p-pos).len()<62;
  }
  c.retido=perto?c.retido+passo:0;
  if(c.retido>=2){encerrar(true);return;}
  if(c.semContato>=c.prazo()){encerrar(false);return;}
 }
 for(int i=0;i<int(c.equipe.size());i++){
  auto &u=c.equipe[i];
  if(u.comViatura())traffic.push_back({u.p,u.a,tatica::tipo,u.v,-1-i,u.v<1,u.giro});
 }
}
void agentes(){
 for(int i=0;i<int(caso.equipe.size());i++){
  auto &u=caso.equipe[i];if(!u.ativa)continue;
  if(u.bike)desenharBikePM(u);
  else if(u.aPe&&campo.visivel(u.agente,2+u.impulso.z)&&!(u.semCabeca&&corpoDecapitado(u.agente,u.rumoAgente,lookAgente(u))))
   uniformePM::agente(u.agente,u.rumoAgente,u.passo,u.ritmo,atirador(i),!u.vida,u.ataque,u.golpe,u.semCabeca,u.impulso.z,u.capacete,u.guarda);
  if(u.vida&&u.clarao>0){
   P boca=!u.aPe?u.p+dir((u.fimTiro-u.p).angle())*1.5:u.agente+dir(u.rumoAgente)*.8+dir(u.rumoAgente).right()*.25;
   double z=relevo::altura(boca)+1.32;
   color(0xffda79);glBegin(GL_LINES);v(boca,z);v(u.fimTiro,relevo::altura(u.fimTiro)+1.15);glEnd();
   cylinder(boca,z-.07,z+.08,.09,.02,0xffad32,7);
  }
 }
}
}
