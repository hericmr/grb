enum TipoMontaria{MontariaBike=0,MontariaEletrica=1,MontariaMoto=2};
struct EstiloMontaria{
 TipoMontaria tipo=MontariaBike;
 int cor=0xe04826;
 int capacete=0;
 bool bau=false;
 bool freio=false;
 bool roubada=false;
};
struct MontariaParada{
 Ciclista estado;
 EstiloMontaria estilo;
};
Ciclista bicicleta{};
EstiloMontaria estiloMontaria{};
vector<MontariaParada> montariasParadas;
struct Tomada {
 bool ativa=false;
 double tempo=0,rumo=0,camera=0;
 P inicio;
 optional<Walker> piloto;
 double trecho(double a,double b)const{
  double t=clamp((tempo-a)/(b-a),0.,1.);
  return t*t*(3-2*t);
 }
} tomada;
void limparMontarias(){tomada={};estiloMontaria={};montariasParadas.clear();}
P destinoPedido;
bool colideCliente(P q){
 return pedidoAtivo&&comPedido&&(q-destinoPedido).len()<.64&&(q-destinoPedido).len()<(pos-destinoPedido).len();
}
bool temBicicleta=false;
constexpr int corMotoPropria=0x1f9d6b;
const EstiloMontaria motoPropria{MontariaEletrica,corMotoPropria,0,false,false,false};
void iniciarEntregador(){
 reset();weapon=0;trigger=false;
 estiloMontaria={};montariasParadas.clear();
 double melhor=1e9;
 for(auto &via:vias)for(size_t i=1;i<via.pontos.size();i++){
  P a=via.pontos[i-1],b=via.pontos[i];
  P f=dir((b-a).angle());
  if(f.dot(dir(parkAngle))<0)f=f*(-1);
  P q=closest(park,a,b)+f.right()*.46;
  double d=(q-park).len();
  if(d>=melhor||d<4||blocked(q,.42)||blocked(q+f*2,.42)||!livreDeCarros(q))continue;
  melhor=d;bicicleta={0,0,0,0,0,q,f};
 }
 if(melhor==1e9)return;
 if(carteira::moto)estiloMontaria=motoPropria;
 temBicicleta=pedalando=true;driving=false;
 pos=bicicleta.p;angle=camAngle=bicicleta.f.angle();
}
bool pertoDaBike(){
 return !online()&&temBicicleta&&!driving&&!pedalando&&aBordo<0&&(pos-bicicleta.p).len()<1.9;
}
struct AlvoMontaria{
 int origem=0; // 1=própria, 2=parada, 3=ciclista, 4=moto elétrica, 5=moto rua
 int idx=-1;
 double dist=1e9;
 TipoMontaria tipo=MontariaBike;
};
double distanciaCarroPerto(){
 double d=1e9;
 if((pos-park).len()<4.)d=min(d,(pos-park).len());
 int v=vagaPerto();
 if(v>=0)d=min(d,(pos-vagas[v].p).len());
 int c=carroOcupado();
 if(c>=0)d=min(d,(pos-traffic[c].p).len());
 return d;
}
AlvoMontaria buscarMontariaPerto(){
 AlvoMontaria melhor;
 if(tomada.ativa||online()||driving||pedalando||aBordo>=0||porta.tempo||observing||pe.z||pe.vz)return melhor;
 auto testar=[&](int origem,int idx,P q,double limite,TipoMontaria tipo){
  double d=(pos-q).len();
  if(d<limite&&d<melhor.dist)melhor={origem,idx,d,tipo};
 };
 if(temBicicleta)testar(1,-1,bicicleta.p,1.9,estiloMontaria.tipo);
 for(size_t i=0;i<montariasParadas.size();i++)
  testar(2,int(i),montariasParadas[i].estado.p,2.1,montariasParadas[i].estilo.tipo);
 for(size_t i=0;i<ciclistas.size();i++)
  testar(3,int(i),ciclistas[i].p,2.6,MontariaBike);
 for(size_t i=0;i<motosEletricas.size();i++)
  testar(4,int(i),motosEletricas[i].p,2.8,MontariaEletrica);
 for(size_t i=0;i<motosRua.size();i++){
  const auto &m=motosRua[i];
  if(m.queda>0||abs(m.v)<=9.0)testar(5,int(i),m.p,2.9,MontariaMoto);
 }
 if(melhor.origem&&distanciaCarroPerto()<melhor.dist)return {};
 return melhor;
}
int acaoMontariaPerto(){
 auto a=buscarMontariaPerto();
 if(!a.origem)return 0;
 if(a.origem<=2)return a.tipo==MontariaBike?1:a.tipo==MontariaEletrica?2:3;
 return a.origem==3?4:a.origem==4?5:6;
}
string dicaMontariaPerto(){
 switch(acaoMontariaPerto()){
  case 1:return "Enter · Pedalar";
  case 2:return "Enter · Subir na moto elétrica";
  case 3:return "Enter · Subir na moto";
  case 4:return "Enter · Roubar bike";
  case 5:return "Enter · Roubar moto elétrica";
  case 6:return "Enter · Roubar moto";
  default:return "";
 }
}
void alternarBike(){
 if(porta.tempo||pe.z||pe.vz||observing)return;
 if(pedalando){
  if(abs(speed)>1.5){tell("Freie antes de descer");return;}
  for(double lado:{1.,-1.}){
   P q=pos+dir(angle).right()*lado;
   if(colideCliente(q)||blocked(q,.35)||!livreDeCarros(q))continue;
   bool livre=true;
   for(auto &b:fleet)if(overlaps(q,b,.35))livre=false;
   if(!livre)continue;
   bicicleta.guidao=bicicleta.inclinacao=bicicleta.cadencia=0;
   estiloMontaria.freio=false;
   pos=q;pedalando=false;speed=0;pe={};return;
  }
  tell("Sem espaço para descer");
 }else if(pertoDaBike()){
  pos=bicicleta.p;angle=camAngle=bicicleta.f.angle();
  weapon=0;trigger=false;pe={};speed=0;pedalando=true;
 }
}
bool montarOuRoubar(){
 if(tomada.ativa)return true;
 auto alvo=buscarMontariaPerto();
 if(!alvo.origem)return false;
 if(alvo.origem==1){alternarBike();return true;}
 auto estacionarAtual=[&](){
  if(!temBicicleta)return;
  Ciclista salva=bicicleta;
  salva.guidao=salva.inclinacao=salva.cadencia=0;
  EstiloMontaria est=estiloMontaria;
  est.freio=false;
  if(montariasParadas.size()>=24)montariasParadas.erase(montariasParadas.begin());
  montariasParadas.push_back({salva,est});
 };
 auto expulsarPiloto=[&](P origemP,P f,bool jaCaido,P corpoCaido,double quedaRestante,bool semCab,bool fatal,int look){
  if(jaCaido){
   Walker w{};
   w.p=corpoCaido;w.f=f;w.look=look;w.fallen=quedaRestante;w.semCabeca=semCab;w.vida=fatal?0:100;w.range=12;w.pace=1.5;
   adicionarOcupante(w);
   return;
  }
  P r=f.right();
  double lado=(pos-origemP).dot(r)>0?-1.:1.;
  P fuga=origemP;
  for(P cand:{origemP+r*(lado*1.15),origemP-r*(lado*1.15),origemP-f*1.15}){
   if(!blocked(cand,.32)&&livreDeCarros(cand)){fuga=cand;break;}
  }
  P fugaF=(fuga-origemP).len()>.2?dir((fuga-origemP).angle()):r*lado;
  Walker w{};
  w.p=fuga;w.f=fugaF;w.range=14;w.pace=1.5;w.panic=4.5;w.look=look;
  tomada.piloto=w;
 };
 auto montar=[&](){
  if(alvo.origem>=3){
   temBicicleta=tomada.ativa=true;
   tomada.inicio=pos;tomada.rumo=angle;tomada.camera=camAngle;
   weapon=0;trigger=false;pe={};speed=0;
   return;
  }
  temBicicleta=pedalando=true;
  pos=bicicleta.p;angle=camAngle=bicicleta.f.angle();
  weapon=0;trigger=false;pe={};speed=0;
 };
 if(alvo.origem==2){
  auto escolhida=montariasParadas[alvo.idx];
  if(temBicicleta){
   Ciclista salva=bicicleta;
   salva.guidao=salva.inclinacao=salva.cadencia=0;
   EstiloMontaria est=estiloMontaria;
   est.freio=false;
   montariasParadas[alvo.idx]={salva,est};
  }else{
   montariasParadas.erase(montariasParadas.begin()+alvo.idx);
  }
  bicicleta=escolhida.estado;
  estiloMontaria=escolhida.estilo;
  estiloMontaria.freio=false;
  montar();
  return true;
 }
 if(alvo.origem==3){
  Ciclista c=ciclistas[alvo.idx];
  ciclistas.erase(ciclistas.begin()+alvo.idx);
  estacionarAtual();
  if(!c.policial)expulsarPiloto(c.p,c.f,c.queda>0,c.corpo,c.queda,c.semCabeca,c.fatal,1+int(c.via%9));
  bicicleta={0,0,0,c.fase,0,c.p,c.f};bicicleta.policial=c.policial;
  estiloMontaria={MontariaBike,0xe04826,0,false,false,true};
  montar();
  if(c.policial&&!c.queda){
   P r=c.f.right();double lado=(pos-c.p).dot(r)>0?-1:1;
   policia::tomarBike(c.p+r*(lado*1.15),(pos-c.p).angle(),int(c.via));tell("Bicicleta da PM roubada");
  }else{policia::delito(policia::FurtoLeve);tell("Bicicleta roubada");}
  return true;
 }
 if(alvo.origem==4){
  MotoEletrica e=motosEletricas[alvo.idx];
  motosEletricas.erase(motosEletricas.begin()+alvo.idx);
  estacionarAtual();
  expulsarPiloto(e.p,e.f,e.queda>0,e.corpo,e.queda,e.semCabeca,e.fatal,e.look);
  bicicleta={0,0,0,e.fase,0,e.p,e.f};
  estiloMontaria={MontariaEletrica,e.cor,e.capacete,false,false,true};
  montar();
  policia::delito(policia::FurtoLeve);tell("Moto elétrica roubada");
  return true;
 }
 if(alvo.origem==5){
  MotoRua m=motosRua[alvo.idx];
  motosRua.erase(motosRua.begin()+alvo.idx);
  estacionarAtual();
  expulsarPiloto(m.p,m.f,m.queda>0,m.corpo,m.queda,m.semCabeca,m.fatal,m.look);
  bicicleta={0,0,0,m.fase,0,m.p,m.f};
  estiloMontaria={MontariaMoto,m.cor,m.capacete,m.bau,false,true};
  montar();
  policia::delito(policia::RouboVeiculo);tell("Moto roubada");
  return true;
 }
 return false;
}
void animarTomada(double dt){
 auto &t=tomada;
 t.tempo+=dt;
 double chegar=t.trecho(0,.32),subir=t.trecho(.43,1.02);
 P f=bicicleta.f,r=f.right(),centro=bicicleta.p;
 double lado=(t.inicio-centro).dot(r)>0?1:-1;
 P junto=centro+r*(lado*.62);
 P a=t.inicio+(junto-t.inicio)*chegar;
 pos=a+(centro-a)*subir;
 double olhar=f.angle()-lado*1.25*chegar*(1-subir);
 angle=t.rumo+remainder(olhar-t.rumo,2*PI)*chegar;
 camAngle=t.camera+remainder(f.angle()-t.camera,2*PI)*t.trecho(0,1.02);
 double empurrar=t.trecho(.1,.34)*(1-t.trecho(.42,.72));
 double perna=sin(PI*subir);
 pe.pose=misturar(chegar*4,sin(PI*chegar),0,0,0);
 for(int i:{0,1}){
  pe.pose.braco[i]-=68*empurrar+36*subir;
  pe.pose.cotovelo[i]-=24*empurrar+37*subir;
  double levantar=(i==(lado>0?0:1)?1.:.2)*perna;
  pe.pose.coxa[i]-=86*levantar+52*subir;
  pe.pose.joelho[i]+=91*levantar+58*subir;
 }
 pe.z=.13*perna+.055*subir;
 if(t.piloto&&t.tempo>=.72){adicionarOcupante(*t.piloto);t.piloto.reset();}
 if(t.tempo>=1.02){
  t={};pe={};pedalando=true;pos=centro;angle=camAngle=f.angle();
 }
}
void desenharPilotoSaindo(){
 auto &t=tomada;
 if(!t.piloto)return;
 auto &w=*t.piloto;
 double sair=t.trecho(.26,.72),salto=sin(PI*sair);
 P p=bicicleta.p+(w.p-bicicleta.p)*sair;
 double a=bicicleta.f.angle();
 Postura pose;
 for(int i:{0,1}){
  pose.braco[i]=-36*(1-sair)-65*salto;pose.cotovelo[i]=-36*(1-sair);
  pose.coxa[i]=-55*(1-sair)+(i?25:-25)*salto;
  pose.joelho[i]=58*(1-sair)+30*salto;
 }
 person(p,a+remainder(w.f.angle()-a,2*PI)*sair,0,w.look,0,false,&pose,.06*(1-sair)+.12*salto,false,-1,false,estiloMontaria.capacete);
}
void impactoMontaria(P p,double a,double v){
 if(online()||estiloMontaria.tipo==MontariaBike||v<5.5)return;
 P f=dir(a),r=f.right();
 Acerto golpe=gravidadeImpacto(v);
 auto acerta=[&](P q){
  P d=q-p;
  return abs(d.dot(f))<1.15&&abs(d.dot(r))<.65;
 };
 for(auto &w:people){
  if(w.boarded||w.fallen>0||!acerta(w.p))continue;
  policia::delito(abs(v)>=14?policia::HomicidioCivil:policia::Atropelamento);atropelar(w,p,a,v);
  if(golpe)sangue(w.p,w.f*(-1),.95,w.look,golpe);
 }
 for(auto &c:ciclistas)if(c.queda<=0&&acerta(c.p)){
  delitoCiclista(c,v);c.queda=clamp(abs(v)*.32,1.5,9.);
  c.fatal=abs(v)>=14;c.semCabeca=golpe==Decapitado;c.corpo=c.p;c.impulso=lancar(c.p,p,a,v);
  c.f=dir(c.impulso.velocidade.angle()+PI);
  if(golpe)sangue(c.p,c.f*(-1),1.15,lookCiclista(c),golpe,false,capaceteCiclista(c));
 }
 for(auto &m:motosRua)if(m.queda<=0&&acerta(m.p)){
  policia::delito(abs(v)>=14?policia::HomicidioCivil:policia::Atropelamento);m.queda=clamp(abs(v)*.32,1.5,9.);
  m.fatal=abs(v)>=14;m.semCabeca=golpe==Decapitado;m.corpo=m.p;m.impulso=lancar(m.p,p,a,v);
  m.f=dir(m.impulso.velocidade.angle()+PI);
  if(golpe)sangue(m.p,m.f*(-1),1.15,m.look,golpe,false,m.capacete);
 }
 for(auto &e:motosEletricas)if(e.queda<=0&&acerta(e.p)){
  policia::delito(abs(v)>=14?policia::HomicidioCivil:policia::Atropelamento);e.queda=clamp(abs(v)*.32,1.5,9.);
  e.fatal=abs(v)>=14;e.semCabeca=golpe==Decapitado;e.corpo=e.p;e.impulso=lancar(e.p,p,a,v);
  e.f=dir(e.impulso.velocidade.angle()+PI);
  if(golpe)sangue(e.p,e.f*(-1),1.15,e.look,golpe,false,e.capacete);
 }
 policia::atropelarAgentes(p,a,v,false);
}
// Distância entre os eixos do modelo. Limita a aceleração lateral a 5,8 m/s².
constexpr double entreEixos=1.12;
double limiteGuidao(double v,double eixos=entreEixos,double maxLat=5.8){
 return min(80*PI/180,atan2(maxLat*eixos,v*v));
}
void pedalar(double dt,double gas,double steer,bool freio,bool sprint){
 auto &b=bicicleta;
 bool travar=freio||gas*speed<0,impulso=gas>0&&!travar;
 double alvo=0,acel=3.2,freioTaxa=8.,resistencia=.48+.016*speed*speed;
 double eixos=entreEixos,maxLat=5.8,limiteInc=.65;
 if(estiloMontaria.tipo==MontariaBike){
  alvo=impulso?(sprint?10.:6.5):0;
  acel=sprint?3.8:3.2;
 }else if(estiloMontaria.tipo==MontariaEletrica){
  alvo=impulso?(sprint?16.0:12.5):0;
  acel=sprint?7.2:5.8;
  freioTaxa=12.0;
  resistencia=.32+.009*speed*speed;
  eixos=1.18;maxLat=7.2;limiteInc=.5;
 }else{
  alvo=impulso?(sprint?33.5:24.0):0;
  acel=sprint?11.5:8.5;
  freioTaxa=15.0;
  resistencia=.28+.0045*speed*speed;
  eixos=1.34;maxLat=8.8;limiteInc=.52;
 }
 if(impulso)alvo*=gas;
 // Freia até parar antes de inverter o sentido. Espaço nunca engata a ré.
 if(gas<0&&!travar)alvo=estiloMontaria.tipo==MontariaBike?-1.8:-3.;
 double taxa=travar?freioTaxa:!gas?resistencia:gas<0?2.4:acel;
 speed+=clamp(alvo-speed,-dt*taxa,dt*taxa);
 estiloMontaria.freio=travar||abs(speed)<.5;

 // O mouse aponta a câmera. O veículo acompanha esse rumo gradualmente.
 double erro=remainder(camAngle-angle,2*PI);
 double limite=limiteGuidao(speed,eixos,maxLat);
 double desejado=clamp(atan(erro*5*eixos/(speed<0?min(-1.,speed):max(1.,speed)))+steer*limite,-limite,limite);
 b.guidao=clamp(b.guidao+(desejado-b.guidao)*(1-exp(-12*dt)),-limite,limite);
 double giro=speed*tan(b.guidao)/eixos;
 double passo=giro*dt;
 // A roda traseira segue a tangente. O centro avança também ao girar.
 P f=dir(angle+passo);
 P q=pos+dir(angle+passo*.5)*(speed*dt)+(f-dir(angle))*.43;
 bool livre=true;
 for(P p:{q,q+f*(speed<0?-.58:.69)}){
  if(colideCliente(p)||blocked(p,.36)||!livreDeCarros(p))livre=false;
  for(auto &bus:fleet)if(overlaps(p,bus,.38))livre=false;
 }
 if(livre){
  pos=q;angle=remainder(angle+passo,2*PI);
  if(steer)camAngle=remainder(camAngle+passo,2*PI);
  b.fase+=speed*dt;
  impactoMontaria(pos,angle,speed);
 }else speed=0;
 if(estiloMontaria.tipo==MontariaBike){
  double cadencia=impulso?min(speed*1.35,sprint?11.:8.5):min(0.,speed*1.35);
  b.cadencia+=(cadencia-b.cadencia)*(1-exp(-10*dt));
  b.pedal=remainder(b.pedal+b.cadencia*dt,2*PI);
  double curva=atan(speed*giro/9.81);
  double balanco=sin(b.pedal)*min(1.,abs(b.cadencia)/7)*(sprint?.045:.012);
  b.inclinacao+=(curva+balanco-b.inclinacao)*(1-exp(-7*dt));
 }else{
  b.cadencia=0;
  double curva=clamp(atan(speed*giro/9.81),-limiteInc,limiteInc);
  b.inclinacao+=(curva-b.inclinacao)*(1-exp(-8*dt));
 }
 b.p=pos;b.f=dir(angle);
}
void desenharMontaria(const Ciclista &c,const EstiloMontaria &est,bool jogador,bool montado){
 if(est.tipo==MontariaBike){desenharBike(c,jogador,montado);return;}
 if(est.tipo==MontariaEletrica){
  MotoEletrica e;
  e.p=c.p;e.f=c.f;e.fase=c.fase;e.inclinacao=c.inclinacao;
  e.cor=est.cor;e.capacete=est.capacete;e.freio=est.freio;e.queda=0;
  desenharMotoEletrica(e,jogador,montado,c.guidao);
  return;
 }
 MotoRua m;
 m.p=c.p;m.f=c.f;m.fase=c.fase;m.inclinacao=c.inclinacao;
 m.cor=est.cor;m.capacete=est.capacete;m.bau=est.bau;m.freio=est.freio;m.queda=0;
 desenharMotoCombustao(m,jogador,montado,c.guidao);
}
void desenharMontariasJogador(){
 for(const auto &mp:montariasParadas)desenharMontaria(mp.estado,mp.estilo,false,false);
 desenharPilotoSaindo();
 if(temBicicleta)desenharMontaria(bicicleta,estiloMontaria,true,pedalando);
}
// Escolhe um ponto acessível da calçada na vizinhança do entregador.
bool emServico(){return !online()&&temBicicleta&&!driving&&aBordo<0;}
bool emCena();
optional<P> oferta,clienteOferta,clientePedido;
optional<P> buscarDestino(double distancia){
 P alvo=pos+dir(angle)*distancia;
 double melhor=1e9;P destino;
 for(auto &celula:walks)for(auto &trecho:celula.second){
  P q=closest(alvo,trecho.a,trecho.b);
  double d=(q-alvo).len();
  if(d>=melhor||(q-pos).len()<30||blocked(q,.6)||!livreDeCarros(q))continue;
  melhor=d;destino=q;
 }
 if(melhor==1e9)return nullopt;
 return destino;
}
// Sorteia um endereço entre as distâncias dadas, sem privilegiar uma direção.
optional<P> sortearDestino(P origem,double minimo,double maximo){
 static mt19937 enderecos(random_device{}());
 auto acaso=[&](double a,double b){return uniform_real_distribution<double>(a,b)(enderecos);};
 for(int tentativa=0;tentativa<24;tentativa++){
  P alvo=origem+dir(acaso(-PI,PI))*acaso(minimo,maximo);
  int x=int(alvo.x/64),y=int(alvo.y/64);
  double melhor=80;optional<P> destino;
  for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
   auto celula=walks.find({i,j});if(celula==walks.end())continue;
   for(auto &trecho:celula->second){
    P q=closest(alvo,trecho.a,trecho.b);double d=(q-alvo).len(),longe=(q-origem).len();
    if(d>=melhor||longe<minimo||longe>maximo||(q-pos).len()<30||blocked(q,.6)||!livreDeCarros(q))continue;
    melhor=d;destino=q;
   }
  }
  if(destino)return destino;
 }
 return nullopt;
}
bool noMac(){
 return entregas<=1&&emServico()&&pedidoAtivo&&!comPedido&&(pos-pontoMac).len()<2.2;
}
optional<P> proximaRetirada(){
 return entregas==0||entregas==1?optional<P>(pontoMac):sortearDestino(pos,80,260);
}
// As duas primeiras entregas são mais curtas. As demais vão de 300 a 900 metros.
void prepararOferta(){
 oferta.reset();clienteOferta.reset();
 if(operacao::contaSuspensa()||elapsed<carteira::proximaOferta)return;
 oferta=proximaRetirada();
 if(oferta)clienteOferta=sortearDestino(*oferta,300,entregas<=1?500:900);
 if(!clienteOferta){oferta.reset();return;}
 double d=(*clienteOferta-*oferta).len();
 auto &p=carteira::oferecido;p={};p.valor=carteira::valorCorrida(d);p.cobrado=carteira::cobradoDoCliente(d);
 // Entregas agrupadas: mesma retirada, dois clientes, bem menos que o dobro.
 if(entregas>=3&&rnd(0,1)<.35)if(auto outro=sortearDestino(*clienteOferta,150,450)){
  double e=(*outro-*clienteOferta).len();
  p.paradas=2;p.segundo=*outro;p.valor=carteira::valorDupla(d);p.cobrado+=carteira::cobradoDoCliente(e);
 }
}
bool comprarMoto(){
 if(online()||carteira::moto)return false;
 if(!emServico()||emCena()){tell("Volte para a rua para comprar");return false;}
 if(carteira::saldo<carteira::precoMoto){tell("Faltam "+carteira::reais(carteira::precoMoto-carteira::saldo)+" para a moto");return false;}
 carteira::debitar(carteira::precoMoto);carteira::moto=true;estiloMontaria=motoPropria;
 carteira::anunciar("MOTO ELÉTRICA SUA","Ela volta com você depois de prisão ou hospital");
 return true;
}
void animarRetirada(double dt){
 auto &r=retiradaMac;r.tempo=max(0.,r.tempo-dt);
 if(r.cena==1&&r.tempo>2.45){
  for(int i:{0,1}){pe.pose.braco[i]=-8;pe.pose.cotovelo[i]=-12;}
 }else{
  double bracos=r.trecho(.35,.9)*(1-r.trecho(1.42,2.36));
  for(int i:{0,1}){
   pe.pose.braco[i]=-67*bracos;pe.pose.cotovelo[i]=-30*bracos;
  }
 }
 if(!r.ativa()){
  destinoPedido=r.cliente;comPedido=true;pe={};
  carteira::iniciarPrazo((destinoPedido-pontoMac).len());operacao::aoRetirar(r.cena==1);
  tell(r.cena?"Convite aceito • Encomenda na mochila":"MacLixo • Pacote na mochila");
 }
}
bool emCena(){return pe.margem.tempo||tomada.ativa||retiradaMac.ativa()||tempoEntrega>0;}
void animarEntrega(double dt){
 tempoEntrega=max(0.,tempoEntrega-dt);
 double gesto=clamp((1.8-tempoEntrega)*1.8,0.,1.)*clamp(tempoEntrega*2,0.,1.);
 for(int i:{0,1}){
  pe.pose.braco[i]=-61*gesto;pe.pose.cotovelo[i]=-33*gesto;
 }
 if(!tempoEntrega&&carteira::pedido.paradas>1){
  auto &p=carteira::pedido;p.atrasou=carteira::restante()<0;p.paradas=1;entregas++;
  destinoPedido=p.segundo;pe={};carteira::iniciarPrazo((destinoPedido-pos).len());
  tell("Primeira entregue • Falta o segundo cliente");return;
 }
 if(!tempoEntrega){
  pedidoAtivo=comPedido=false;pe={};entregas++;clientePedido.reset();
  carteira::receber();
 }
}
void desenharCliente(){
 if(!emServico()||!pedidoAtivo||!comPedido||(destinoPedido-pos).len()>100)return;
 P frente=dir((pos-destinoPedido).angle());
 Postura pose;
 if(tempoEntrega){
  double receber=clamp((1.45-tempoEntrega)*2,0.,1.);
  for(int i:{0,1}){
   pose.braco[i]=-54*receber;pose.cotovelo[i]=-45*receber;
  }
  double t=clamp((1.8-tempoEntrega)/1.45,0.,1.);
  t=t*t*(3-2*t);
  P q=pos-frente*(.22+.59*t);
  glPushMatrix();glTranslated(q.x,q.y,basePessoa(q,false,-1)+.84+.20*sin(PI*t)+.10*t);
  glRotated(angle*180/PI,0,0,1);
  box(0,0,0,.23,.36,.35,0xe7b469);
  box(0,0,.35,.21,.37,.05,0xb87840);
  box(0,0,.17,.24,.365,.07,0xc52124);
  glPopMatrix();
 }else if((pos-destinoPedido).len()>2){
  pose.braco[1]=-118;pose.cotovelo[1]=-35+21*sin(6*elapsed);
 }
 person(destinoPedido,frente.angle(),0,1+entregas%9,0,false,&pose);
}
void atenderPedido(){
 if(emCena())return;
 if(!emServico()||porta.tempo||observing)return;
 if(operacao::conversar())return;
 if(pedidoAtivo){
  if((pos-destinoPedido).len()>4){tell("Chegue mais perto do marcador");return;}
  if(abs(speed)>1.5){tell("Pare no marcador");return;}
  if(comPedido){
   if(pedalando){tell("Desça da bicicleta com Enter");return;}
   if((pos-destinoPedido).len()>2||pe.z||pe.vz){tell("Aproxime-se do cliente a pé");return;}
   P f=dir((destinoPedido-pos).angle()),q=destinoPedido-f*1.2;
   if(blocked(q,.36)||blocked(destinoPedido-f*.58,.25)||!livreDeCarros(q)){
    tell("Aproxime-se pelo outro lado");return;
   }
   pos=q;angle=camAngle=f.angle();speed=0;pe={};weapon=0;trigger=false;until=0;
   tempoEntrega=1.8;
   return;
  }
 }
 if(pedidoAtivo&&entregas<=1){
  if(pedalando){tell("Desça da bicicleta com Enter");return;}
  if(!noMac()||pe.z||pe.vz){tell("Aproxime-se do balcão");return;}
  if(!livreDeCarros(pontoMac)){tell("Balcão bloqueado");return;}
  auto cliente=clientePedido?clientePedido:sortearDestino(pontoMac,300,500);
  if(!cliente){tell("Sem endereço disponível");return;}
  if(temBicicleta&&(bicicleta.p-pontoMac).len()<1.1){
   P lado=pontoMac+frenteMac.right()*1.75+frenteMac*.5;
   if(!blocked(lado,.4)&&livreDeCarros(lado)){
    bicicleta.p=lado;bicicleta.f=frenteMac.right();
   }
  }
  retiradaMac={RetiradaMac::duracao[entregas],*cliente,entregas==1};
  pos=pontoMac;camAngle=angle=frenteMac.angle()-PI;
  pe={};speed=0;weapon=0;trigger=false;until=0;
  return;
 }
 if(!pedidoAtivo){
  if(elapsed<carteira::proximaOferta){tell("O app ainda procura um pedido para você");return;}
  if(!oferta||!clienteOferta)prepararOferta();
  if(oferta){
   clientePedido=clienteOferta;
   carteira::pedido=carteira::oferecido;
  }
 }else{
  // Nem sempre o estabelecimento separou a compra. A espera não é paga.
  auto &p=carteira::pedido;
  if(!p.pronto)p.pronto=elapsed+(rnd(0,1)<.4?rnd(12,30):0);
  if(elapsed<p.pronto){tell("O pedido ainda não ficou pronto");return;}
  if(!clientePedido)clientePedido=sortearDestino(pos,300,900);
 }
 auto destino=pedidoAtivo?clientePedido:oferta;
 if(!destino){tell("Nenhum destino disponível");return;}
 oferta.reset();clienteOferta.reset();
 destinoPedido=*destino;comPedido=pedidoAtivo;pedidoAtivo=true;
 if(comPedido){carteira::iniciarPrazo((destinoPedido-pos).len());operacao::aoRetirar(false);}
 tell(comPedido?"Pedido retirado • Vá ao cliente":entregas<=1?"MacLixo • Othon Feliciano × Anna Costa":"Pedido aceito • Vá à retirada");
}
