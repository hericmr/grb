// Fuga de carro roteirizada pelas ruas: mede o quanto a polícia acompanha.
struct FugaMedida{double visto=0,perto=0,media=0;int bloqueios=0,presas=0;};
FugaMedida medirFuga(int nivel,double vmax,P destino){
 using namespace policia;
 sessao();celular.fechar();reset();zerarVeiculo();driving=true;pedalando=false;
 auto caminho=rota::calcular(pos,destino,false,nullptr);assert(caminho.size()>4);
 pos=caminho[0];size_t k=1;double v=0,total=0,visto=0,perto=0,soma=0;FugaMedida r;
 angle=(caminho[1]-caminho[0]).angle();park=pos;
 definirEstrelas(nivel);
 int antesBloqueio=0;
 for(int i=0;i<9000&&k<caminho.size();i++){
  // Freia antes das esquinas, como um motorista apressado.
  double s=(caminho[k]-pos).len(),alvo=vmax;
  if(k+1<caminho.size()){
   double giro=abs(remainder((caminho[k+1]-caminho[k]).angle()-(caminho[k]-pos).angle(),2*PI));
   if(giro>.25)alvo=min(alvo,sqrt(pow(max(7.,16-7*giro),2)+2*8*s));
  }
  v+=clamp(alvo-v,-.09,.06);double anda=v*.01;
  while(k<caminho.size()&&anda>0){
   P d=caminho[k]-pos;double l=d.len();
   if(l<=anda){pos=caminho[k++];anda-=l;}else{pos=pos+d*(anda/l);angle=d.angle();anda=0;}
  }
  speed=v;elapsed+=.01;myHP=100;caso.retido=0;
  vector<P> alvos={pos};
  for(auto &u:caso.equipe)if(u.comViatura())alvos.push_back(u.p);
  moverTransito(.01,alvos,true);atualizar(.01);
  if(!caso.nivel){caso.nivel=nivel;caso.calor=limiarEstrela[nivel-1];caso.registrar();r.presas++;}
  double d=1e9;for(auto &u:caso.equipe)if(u.ativa&&u.vida)d=min(d,(u.origem()-pos).len());
  total++;visto+=caso.vista;perto+=d<35;soma+=min(d,150.);
#ifndef SEM_BLOQUEIO
  int b=0;for(auto &u:caso.equipe)b+=u.ativa&&u.bloqueio;
  r.bloqueios+=b&&!antesBloqueio;antesBloqueio=b;
#endif
 }
 (void)antesBloqueio;
 r.visto=visto/total;r.perto=perto/total;r.media=soma/total;return r;
}
void testarPerseguicao(){
 for(int nivel:{1,3,5})for(double v:{16.,26.,36.}){
  auto a=medirFuga(nivel,v,{2600,3300}),b=medirFuga(nivel,v,{700,2900});
  cerr<<nivel<<" estrelas, até "<<v*3.6<<" km/h: visto "<<int(50*(a.visto+b.visto))<<"% do tempo, a menos de 35 m "<<int(50*(a.perto+b.perto))
   <<"%, distância média "<<int((a.media+b.media)/2)<<" m, bloqueios "<<a.bloqueios+b.bloqueios<<", despistou "<<a.presas+b.presas<<endl;
 }
}
void fotoPM(const string &nome,bool olhos=false){
 int armaAntes=weapon;if(olhos)weapon=1;world(960,540,0);weapon=armaAntes;gpu::enviar();glFinish();
 vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
 png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
 assert(png_image_write_to_file(&im,("/tmp/perseguicao-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
 assert(glGetError()==GL_NO_ERROR);
}
// Bloqueio, abalroamento, bicicletas da PM e decapitação. Grava /tmp/perseguicao-*.png.
void testarRondaEGore(){
 using namespace policia;
 auto limparRua=[]{traffic.clear();people.clear();vagas.clear();fleet.clear();condutores.fill({});motosRua.clear();motosEletricas.clear();};
 auto frotaAntes=fleet;int transitoAntes=ajustes::transito;ajustes::transito=0;
 // Bloqueio: longe da vista, atravessado na rua e com agentes atrás dele.
 sessao();celular.fechar();reset();limparRua();driving=true;pedalando=false;speed=24;
 definirEstrelas(4);caso.vista=true;caso.registrar();
 assert(montarBloqueio());
 int carros=0;P meio;
 for(int i=primeiroBloqueio;i<8;i++)if(caso.equipe[i].ativa){
  auto &u=caso.equipe[i];carros++;meio=u.p;
  assert(u.bloqueio&&u.aPe&&u.comViatura()&&(u.p-pos).len()>80&&!blocked(u.agente,.3));
  assert(abs(cos(u.a-angle))<.5);
 }
 cerr<<"Bloqueio com "<<carros<<" viaturas a "<<(meio-pos).len()<<" m"<<endl;
 P volta=pos;double rumoVolta=angle;
 traffic.clear();for(int i=6;i<8;i++){auto &u=caso.equipe[i];if(u.ativa)traffic.push_back({u.p,u.a,tatica::tipo,0,-1-i});}
 double a;P perto=meio-dir(angle)*19;pos=perto;speed=0;for(int i=0;i<30;i++)world(960,540,0);
 elapsed+=.1;fotoPM("bloqueio");(void)a;
 // Bater no bloqueio desloca a viatura.
 int ib=caso.equipe[6].ativa?6:7;auto &barreira=caso.equipe[ib];P antes=barreira.p;
 colidirViatura(barreira.p-dir(angle)*3.4,dir(angle));
 for(int i=0;i<100;i++)deslocada(barreira,.01);
 cerr<<"Viatura empurrada "<<(barreira.p-antes).len()<<" m"<<endl;assert((barreira.p-antes).len()>1);
 // Depois que o jogador passa, a equipe sai do bloqueio.
 driving=true;speed=20;pos=barreira.p+dir(angle)*14;caso.vista=true;barreira.tempoBloqueio=2;vigiarBloqueio(barreira,.01);assert(!barreira.bloqueio);
 // Esquiva: em várias tentativas, alguns saltam e outros não.
 int saltos=0;
 for(int i=0;i<60;i++){Unidade u;u.ativa=u.aPe=true;pos=volta;angle=rumoVolta;speed=18;u.p=u.agente=pos+dir(angle)*14;saltos+=esquivarDoCarro(u,.01);}
 cerr<<"Esquivas "<<saltos<<" de 60"<<endl;assert(saltos>20&&saltos<55);
 limpar();speed=0;
 // Rondas de bicicleta.
 sessao();celular.fechar();reset();limparRua();
 int duplas=0;for(auto &c:ciclistas)duplas+=c.policial;
 cerr<<duplas<<" PMs de bicicleta em "<<vias.size()<<" ciclovias, "<<ciclistas.size()<<" ciclistas"<<endl;
 assert(duplas>=60&&duplas==int(rondasPM.size())&&!ciclistas.front().policial);
 size_t alvo=0;double d=1e9;
 for(size_t i=0;i<ciclistas.size();i++)if(ciclistas[i].policial&&(ciclistas[i].p-pos).len()<d){d=(ciclistas[i].p-pos).len();alvo=i;}
 cerr<<"PM de bicicleta mais próximo a "<<d<<" m do início"<<endl;
 auto ronda=ciclistas[alvo];
 driving=pedalando=false;park=ronda.p+P{60,60};angle=camAngle=ronda.f.angle()+.45;pos=ronda.p+ronda.f*2.6+ronda.f.right()*2.3;angle=camAngle=(ronda.p-ronda.f*.8-pos).angle();pe.inclinacao=0;
 pe={};pe.piso=terreno::alturaSolo(pos);pe.inclinacao=-.18;elapsed=30;
 for(int i=0;i<30;i++)world(960,540,0);
 fotoPM("ronda",true);
 // Com estrelas, quem está perto larga a ronda, chega, desce e prende.
 size_t totalPM=ciclistas.size();pos=ronda.p+ronda.f*24;
 for(int i=0;i<40&&blocked(pos,.5);i++)pos=pos+dir(angle)*.5;
 definirEstrelas(1);caso.despacho=99;bool pedalou=false,desceu=false;double maior=0;
 for(int i=0;i<1600&&caso.nivel;i++){
  P q=caso.equipe[4].p;bool antesBike=caso.equipe[4].bike;
  traffic.clear();elapsed+=.01;caso.despacho=99;atualizar(.01);
  if(antesBike&&caso.equipe[4].bike)maior=max(maior,(caso.equipe[4].p-q).len()/.01);
  pedalou|=caso.equipe[4].bike;desceu|=caso.equipe[4].aPe;
  if(i==170){camAngle=angle=(caso.equipe[4].p-pos).angle();fotoPM("bike-perseguindo",true);}
 }
 cerr<<"Bicicleta da PM: "<<maior<<" m/s, "<<notice<<endl;
 assert(pedalou&&desceu&&!caso.nivel&&maior<velocidadeBike+.5);
 assert(ciclistas.size()==totalPM); // A dupla volta para a ciclovia.
 // Roubar a bicicleta derruba o PM, que segue a pé.
 for(size_t i=0;i<ciclistas.size();i++)if(ciclistas[i].policial){alvo=i;break;}
 ronda=ciclistas[alvo];driving=pedalando=false;pe={};weapon=0;speed=0;people.clear();traffic.clear();vagas.clear();fleet.clear();
 park=ronda.p+P{60,60};pos=ronda.p+ronda.f.right()*.6;montariasParadas.clear();temBicicleta=false;
 if(buscarMontariaPerto().origem==3){
  assert(montarOuRoubar());assert(caso.nivel>=1&&bicicleta.policial);
  int aPe=0;for(int i=4;i<6;i++)aPe+=caso.equipe[i].exposto();
  assert(aPe==1&&!tomada.piloto);
  // O PM derrubado mantém o capacete, de pé e quando perde a cabeça.
  int ip=caso.equipe[4].exposto()?4:5;auto &u=caso.equipe[ip];assert(u.capacete==capacetePM);
  weapon=6;impactos.clear();ferirAgente(ip,Cabeca);assert(impactos.back().golpe==Decapitado&&impactos.back().capacete==capacetePM);
  weapon=0;impactos.clear();
 }else assert(false);
 // Reposição longe do jogador.
 limparMontarias();limpar();pos=pos+P{900,-900};elapsed+=100;size_t faltando=ciclistas.size();proximaRonda=0;reporRonda();
 assert(ciclistas.size()==faltando+1);
 // Decapitação em civil e em PM: corpo de pé, queda, jorro e cabeça solta.
 for(int caso_=0;caso_<3;caso_++){
  sessao();celular.fechar();reset();limparRua();impactos.clear();driving=pedalando=false;temBicicleta=false;
  P base=volta+dir(rumoVolta).right()*2;pos=base;park=base-dir(rumoVolta)*40;angle=camAngle=rumoVolta;pe={};pe.piso=terreno::alturaSolo(pos);
  P vitima=pos+dir(angle)*3.6+dir(angle).right()*.2;elapsed=40;pe.inclinacao=-.3;
  if(caso_){
   definirEstrelas(3);limpar();caso.nivel=3;auto &u=caso.equipe[1];u.ativa=u.aPe=u.vendo=true;u.p=vitima+P{30,0};u.agente=vitima;u.rumoAgente=angle+PI;u.ritmo=0;
   if(caso_==2){u.capacete=capacetePM;for(int i=0;i<30;i++)world(960,540,0);fotoPM("capacete",true);}
   weapon=6;ferirAgente(1,Cabeca);assert(!u.vida&&u.semCabeca&&impactos.back().golpe==Decapitado&&impactos.back().look==lookPM);
  }else{
   Walker w{};w.p=vitima;w.f=dir(angle+PI);w.look=5;people={w};
   assert(ferir(people[0],Cabeca,6)==Decapitado);sangue(vitima,dir(angle),1.6,5,Decapitado,true);
  }
  weapon=0;double t0=elapsed;string nome=caso_==2?"capacete":caso_?"pm":"civil";
  for(int i=0;i<30;i++)world(960,540,0);
  int n=0;for(double t:{.25,.7,1.1,2.6}){elapsed=t0+t;fotoPM("cabeca-"+nome+"-"+to_string(n++),true);}
 }
 // O último soco ou chute arranca às vezes. Nunca fica vivo sem cabeça.
 int arrancou=0;
 for(int i=0;i<200;i++){
  Walker w{};w.p=pos+dir(angle)*.9;w.f=dir(angle);w.look=3;w.vida=10;people={w};
  luta::chute=true;luta::contato();assert(!people[0].vida);arrancou+=people[0].semCabeca;limpar();
 }
 cerr<<"Chutes finais que arrancam a cabeça: "<<arrancou<<" de 200"<<endl;assert(arrancou>60&&arrancou<140);
 // Na sala, jogador atingido na cabeça gera a mesma mensagem para todos.
 people.clear();impactos.clear();ajustes::transito=transitoAntes;fleet=frotaAntes;
 clients={};int um=0,dois=1;string aviso;
 for(int i=0;i<2;i++){auto &c=clients[i];c.id=i;c.name=i?"alvo":"atirador";c.hp=100;c.wheel=false;c.gun=6;}
 bool decapitou=false;
 for(int i=0;i<3&&!decapitou;i++){
  auto &c=clients[um],&o=clients[dois];
  c.p=volta;c.a=rumoVolta;c.carPos=o.carPos=volta+P{90,90};o.hp=20;o.shield=0;elapsed+=5;c.ready=0;c.wire.output.clear();
  double melhorInc=0,erro=9;o.p=c.p+dir(c.a)*14;
  for(double inc=-.3;inc<.3;inc+=.002){Mira m(c.p,c.a,inc,0,false);double e=abs(m.altura(14)-1.66*escalaPessoa(7));if(e<erro){erro=e;melhorInc=inc;}}
  serverFire(c,60,melhorInc,0,false);aviso=c.wire.output;
  decapitou=!o.hp&&aviso.find(" 3 7 ")!=string::npos;
 }
 cerr<<"Sala: "<<aviso;assert(decapitou);
 impactos.clear();myID=3;pos=volta;istringstream linhas(aviso);string l;
 while(getline(linhas,l))if(l.rfind("SHOT",0)==0)assert(response(l));
 assert(impactos.size()==1&&impactos[0].golpe==Decapitado&&impactos[0].emPe&&impactos[0].look==7);
 myID=-1;clients={};
 cerr<<"Bloqueio, ronda de bicicleta e decapitação OK"<<endl;
}
