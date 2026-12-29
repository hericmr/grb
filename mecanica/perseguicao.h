// Direção das viaturas: caminho pelas ruas, desvio, abalroamento e bloqueio.
// Incluído dentro de namespace policia. Os números podem ser mexidos à vontade.
namespace direcao {
constexpr double arrancada=7.5,freada=12;      // m/s²
constexpr double folgaBatida=3.6;              // metros entre os centros ao encostar na traseira
constexpr double velocidadeBloqueio=11;        // m/s do jogador para valer um bloqueio
constexpr double raioBloqueio=190;             // metros em que o bloqueio continua montado
double topo(int nivel){return 25.+2.1*nivel;} // m/s, de 98 a 135 km/h
}
// Rua livre em linha reta para uma viatura.
bool corredor(P a,P b){
 P d=b-a;double l=d.len();
 if(l>70)return false;
 int n=int(l/2)+1;
 for(int i=1;i<n;i++)if(blocked(a+d*(double(i)/n),1.02))return false;
 return true;
}
// Ponto a perseguir agora. "sobra" recebe a velocidade permitida pelas curvas.
P guiar(Unidade &u,P alvo,double dt,double &limite){
 limite=99;
 u.refazer-=dt;
 bool mudou=(alvo-u.fimRota).len()>18;
 if(u.refazer<=0||(mudou&&u.refazer<.5)){
  u.refazer=.8+rnd(0,.25);u.fimRota=alvo;
  u.rota.clear();u.trecho=1;
  if(!corredor(u.p,alvo)){
   u.rota=rota::calcular(u.p,alvo,true,&u.a);
   if(u.rota.size()<2){u.rota.clear();u.refazer=3;}
  }
 }
 if(u.rota.empty())return alvo;
 auto &r=u.rota;
 // Avança para o trecho mais próximo, sem voltar.
 double melhor=1e9;size_t onde=u.trecho;
 for(size_t i=u.trecho;i<r.size()&&i<u.trecho+3;i++){
  double d=(closest(u.p,r[i-1],r[i])-u.p).len();
  if(d<melhor-.01){melhor=d;onde=i;}
 }
 u.trecho=onde;
 P q=closest(u.p,r[onde-1],r[onde]);
 double falta=4.5+.42*abs(u.v),andado=0;
 P mira=r.back();bool achou=false;
 for(size_t i=onde;i<r.size();i++){
  P d=r[i]-q;double l=d.len();
  if(!achou&&andado+l>=falta){mira=q+d*((falta-andado)/max(l,.01));achou=true;}
  andado+=l;
  if(i+1<r.size()&&l>.3){
   double giro=abs(remainder((r[i+1]-r[i]).angle()-d.angle(),2*PI));
   if(giro>.3)limite=min(limite,sqrt(pow(clamp(15.5-7.*giro,5.5,14.),2)+2*7.*max(0.,andado-4)));
  }
  if(andado>95)break;
  q=r[i];
 }
 return mira;
}
bool frenteLivre(const Unidade &u,double rumo){
 P f=dir(rumo);
 for(double d:{2.25,3.2+.28*u.v}){
  P q=u.p+f*d;
  if(obstaculo(q,&u)||blocked(q,1.))return false;
 }
 return true;
}
void desembarcar(Unidade &u,P lado){
 u.v=0;u.aPe=true;u.movimento={};u.agente=lado;u.rumoAgente=(pos-lado).angle();
}
bool tentarDesembarque(Unidade &u){
 for(int lado:{1,-1}){
  P q=u.p+dir(u.a).right()*(lado*1.8);
  if(passagem(q,u)){desembarcar(u,q);return true;}
 }
 return false;
}
// Um tranco afasta a viatura e deixa o motorista sem ação por um instante.
void empurrarViatura(Unidade &u,P velocidade,double giro){
 u.empurrao=velocidade;u.giroBatida=giro;u.tonto=.9;u.v=0;
}
bool deslocada(Unidade &u,double dt){
 u.tonto=max(0.,u.tonto-dt);
 if(u.empurrao.len()<.15){u.empurrao={};return u.tonto>0;}
 P q=u.p+u.empurrao*dt;double a=u.a+u.giroBatida*dt;P f=dir(a);
 if(blocked(q,1.)||blocked(q+f*1.44,.9)||blocked(q-f*1.44,.9))u.empurrao={};
 else{u.p=q;u.a=a;}
 double k=exp(-dt*2.8);u.empurrao=u.empurrao*k;u.giroBatida*=k;
 return true;
}
void dirigirViatura(Unidade &u,P alvo,double dt,int indice,bool varrer){
 auto &c=caso;
 if(deslocada(u,dt))return;
 P d=alvo-u.p;double dist=d.len();
 bool naRua=driving||pedalando||aBordo>=0;
 bool cobertura=atirador(indice)&&u.vendo&&!naRua;
 // A pé, ou com o jogador parado no carro, os agentes descem para prender.
 if(u.vendo&&u.v<4&&!naRua&&dist<(cobertura?distanciaTiro()*.9:10)&&tentarDesembarque(u))return;
 if(u.vendo&&u.v<2.5&&(driving||pedalando)&&indice%2==0&&abs(speed)<1.2&&dist<9&&tentarDesembarque(u))return;
 u.recuar=max(0.,u.recuar-dt);u.descanso=max(0.,u.descanso-dt);
 bool emMovimento=c.vista&&(c.veiculo>=0||c.montado);
 double rapidez=c.velocidade.len(),fuga=0;
 if(emMovimento){
  fuga=max(0.,c.velocidade.dot(dir(d.angle())));
  // As equipes pares seguem a traseira. As demais antecipam e emparelham.
  double tempo=indice%2?min(1.8,dist/26.):.15;
  P adiante=c.velocidade*tempo;
  if(adiante.len()>dist*.7)adiante=adiante*(dist*.7/adiante.len());
  alvo=alvo+adiante;
  if(indice&&dist<20&&rapidez>4){
   P lado=dir(c.velocidade.angle()).right()*((indice%2?1:-1)*2.5);
   if(!blocked(alvo+lado,1.))alvo=alvo+lado;
  }
 }
 double curvaMax;P mira=guiar(u,alvo,dt,curvaMax);
 bool porRota=!u.rota.empty();
 // Com duas estrelas ou mais, a viatura de trás bate de propósito e recua.
 bool abalroar=emMovimento&&driving&&c.nivel>=2&&indice%2==0&&rapidez>7&&dist<17&&u.recuar<=0;
 double margem=varrer?2.5:emMovimento||naRua?(abalroar?direcao::folgaBatida:4.9):3.7;
 if(u.recuar>0)margem=8;
 if(cobertura)margem=distanciaTiro()*.68;
 double topo=direcao::topo(c.nivel);
 if(dist>40)topo*=1.13; // Quem ficou para trás corre mais.
 double alvoV=min(topo,fuga+(abalroar?4.5:0)+sqrt(max(0.,(dist-margem)*17)));
 if(porRota)alvoV=min(alvoV,curvaMax);
 if(varrer)alvoV=min(alvoV,porRota?13.:8.);
 double curva=remainder((mira-u.p).angle()-u.a,2*PI);
 if(abs(curva)>.5)alvoV=min(alvoV,max(6.,19-15*(abs(curva)-.2)));
 u.v+=clamp(alvoV-u.v,-dt*direcao::freada,dt*(direcao::arrancada+.4*c.nivel));
 double giro=dt*clamp(17./max(1.,u.v),.55,2.1);
 // Ré curta para sair de uma parede ou de uma fila.
 if(u.re>0){
  u.re-=dt;P q=u.p-dir(u.a)*(4.5*dt);
  if(!obstaculo(q-dir(u.a)*1.5,&u)&&!blocked(q-dir(u.a)*1.45,.95)){
   u.p=q;u.a+=clamp(curva,-dt*.9,dt*.9);u.giro=fmod(u.giro-4.5*dt*142,360.);
  }else u.re=0;
  u.v=0;return;
 }
 // Procura uma brecha quando há algo à frente.
 u.olharFrente-=dt;
 if(u.olharFrente<=0){
  u.olharFrente=.06;u.brecha=0;
  double base=u.a+clamp(curva,-.35,.35);
  if(u.v>1&&!frenteLivre(u,base))for(double g:{.22,-.22,.45,-.45,.8,-.8})
   if(frenteLivre(u,base+g)){u.brecha=g;break;}
 }
 curva+=u.brecha;
 double passo=min(u.v*dt,porRota?1e9:max(0.,(alvo-u.p).len()-margem+(emMovimento?fuga*dt:0)));
 double a=u.a+clamp(curva,-giro,giro);
 P f=dir(a),q=u.p+f*passo;
 bool jogadorNaFrente=driving&&pertoDaLataria(q+f*(abalroar?1.5:2.25),pos,angle,.3);
 bool fechado=obstaculo(q+f*1.45,&u)||blocked(q+f*1.44,.98)||blocked(q,1.);
 if(jogadorNaFrente){
  if(abalroar&&u.v-fuga>1){u.recuar=2.4;efeitos::bater(5+u.v-fuga);}
  u.v=min(u.v,max(0.,fuga-1.5));passo=min(passo,u.v*dt);q=u.p+f*passo;
 }
 if(fechado){
  u.v=0;u.parada+=dt;
  double lado=sin(curva)>=0?1:-1;
  for(double sinal:{lado,-lado}){
   double novo=u.a+sinal*giro;P g=dir(novo);
   if(!obstaculo(u.p+g*2.25,&u)&&!blocked(u.p+g*2.25,1.)){u.a=novo;break;}
  }
  if(u.parada>.7&&u.descanso<=0&&dist>8){u.re=.9;u.descanso=2.6;}
 }else{
  u.a=a;u.p=q;u.giro=fmod(u.giro+passo*142,360.);
  u.parada=passo<dt*.2?u.parada+dt:max(0.,u.parada-dt*3);
 }
 if(u.parada>2&&dist>10&&dist<48&&!naRua&&u.vendo&&tentarDesembarque(u))return;
 // Quem ficou preso longe da vista cede o lugar a outra equipe.
 bool oculta=campo.frente.len()<.9||!campo.visivel(u.p,3.6);
 u.perdida=dist>70&&!u.vendo?u.perdida+dt:0;
 if(oculta&&((u.parada>4&&dist>30)||u.perdida>7))u.ativa=false;
}
// Duas viaturas atravessadas na rua em que o jogador vem, fora do alcance da vista.
bool montarBloqueio(){
 using namespace viario;
 auto &c=caso;
 int vaga[2],n=0;
 for(int i=primeiroBloqueio;i<primeiraGuarda;i++)if(!c.equipe[i].ativa)vaga[n++]=i;
 if(!n)return false;
 P sentido=dir(c.velocidade.angle());
 int via=-1;double melhor=11;
 int x=int(floor(pos.x/128)),y=int(floor(pos.y/128));
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto it=viario::setores.find({i,j});if(it==viario::setores.end())continue;
  for(int id:it->second){
   if(rumo(id).dot(sentido)<.8)continue;
   auto &r=ruas[id];double d=(closest(pos,nos[r.de].p,nos[r.ate].p)-pos).len();
   if(d<melhor){melhor=d;via=id;}
  }
 }
 if(via<0)return false;
 double falta=clamp(70+c.velocidade.len()*1.7,92.,140.);
 P q=closest(pos,nos[ruas[via].de].p,nos[ruas[via].ate].p);
 for(int voltas=0;voltas<60;voltas++){
  P fim=nos[ruas[via].ate].p,f=rumo(via);double l=(fim-q).len();
  if(l>=falta){
   P p=q+f*falta,r=f.right();
   if((p-pos).len()<80||(campo.dentro(p,campo.carro)&&campo.visivel(p,5)))return false;
   int feitas=0;
   for(int k=0;k<n;k++){
    double lado=n==1?0:k?-2.55:2.55;
    P centro=p+r*lado;double a=f.angle()+PI/2+(k?-.22:.22);P g=dir(a);
    if(blocked(centro,1.)||blocked(centro+g*1.5,.9)||blocked(centro-g*1.5,.9)||obstaculo(centro,nullptr))continue;
    P posto=centro+f*2.1+r*(lado>0?.9:-.9);
    if(blocked(posto,.35))posto=centro+f*2.1;
    if(blocked(posto,.35))continue;
    auto &u=c.equipe[vaga[k]];u={};
    u.ativa=u.aPe=u.bloqueio=true;u.p=centro;u.a=a;u.agente=posto;u.rumoAgente=f.angle()+PI;u.sentidoBloqueio=f;
    feitas++;
   }
   if(feitas)tell("PM montou um bloqueio à frente");
   return feitas>0;
  }
  falta-=l;q=fim;
  int proxima=-1;double reto=.55;
  for(int j:nos[ruas[via].ate].saidas){
   if(ruas[j].ate==ruas[via].de)continue;
   double g=f.dot(rumo(j));if(g>reto){reto=g;proxima=j;}
  }
  if(proxima<0)return false;
  via=proxima;
 }
 return false;
}
// Depois que o jogador passa, a equipe do bloqueio entra na viatura e persegue.
void vigiarBloqueio(Unidade &u,double dt){
 u.tempoBloqueio+=dt;
 P d=pos-u.p;
 bool passou=d.dot(u.sentidoBloqueio)>6;
 bool parou=!driving||abs(speed)<3;
 if(passou||(parou&&d.len()<30)||u.tempoBloqueio>22||(!caso.vista&&caso.semContato>6))u.bloqueio=false;
}
// O agente salta de lado quando um carro vem em cima dele. Nem sempre dá tempo.
bool esquivarDoCarro(Unidade &u,double dt){
 if(u.salto>0){
  u.salto=max(0.,u.salto-dt);
  P q=u.agente+u.fugaSalto*(dt*5.6);
  if(passagem(q,u)){u.agente=q;u.passo+=dt*13;u.movimento=u.fugaSalto*5.6;u.ritmo=1;u.rumoAgente=u.fugaSalto.angle();}
  else u.salto=0;
  return true;
 }
 if((!driving&&!(pedalando&&estiloMontaria.tipo!=MontariaBike))||abs(speed)<7){u.decidiu=false;return false;}
 P f=dir(angle)*(speed<0?-1:1),d=u.agente-pos;
 double frente=d.dot(f),lado=d.dot(f.right()),tempo=(frente-2.2)/abs(speed);
 if(frente<0||tempo>.95||abs(lado)>1.7){if(frente<0||frente>40)u.decidiu=false;return false;}
 if(u.decidiu)return false;
 u.decidiu=true;
 if(rnd(0,1)>.62)return false;
 u.fugaSalto=f.right()*(lado<0?-1:1);u.salto=.55;u.ataque=0;
 return true;
}
// Da janela, só com quatro estrelas ou mais. Erra bastante.
void atirarDaViatura(Unidade &u,int indice){
 if(caso.nivel<4||!u.vendo||u.tonto>0||u.re>0||aBordo>=0||porta.tempo){u.ataque=0;return;}
 P d=pos-u.p;double dist=d.len();
 if(u.espera>0||dist<6||dist>24||d.dot(dir(u.a))<.55*dist)return;
 P boca=u.p+dir(d.angle())*3;
 if(!linhaTiro(boca,pos)){u.espera=.3;return;}
 u.espera=1.5+.3*indice;u.clarao=.12;u.fimTiro=pos;
 if(!muted)shotSound=1;
 double chance=clamp(.62-.012*dist-.006*abs(speed),.12,.5);
 if(rnd(0,1)>chance){u.fimTiro=pos+dir(d.angle()).right()*rnd(-1.8,1.8);return;}
 myHP=max(0,myHP-(2+caso.nivel));caso.dano=.35;
}
