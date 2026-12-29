struct Embarque{
 double tempo=0,lado=0;
 P calcada,carro;
 bool entrar=false;
 double abertura()const{return tempo?lado*sin(PI*tempo/.84):0;}
} porta;
void limparMovimento(){pedalando=false;aBordo=-1;pediuParada=false;pe={};porta={};}
bool atravessarMargem(){
 auto c=nearestCanal(pos);
 if(!c||c->distance(pos)>5.3)return false;
 bool entrar=!leito(pos);
 double x=(pos-c->a).dot(c->f),y=(pos-c->a).dot(c->r);
 if(x<1||x>c->length-1||abs(y)<.35){
  if(!entrar)tell("Aproxime-se do meio de uma lateral");
  return !entrar;
 }
 P eixo=c->a+c->f*x,lado=c->r*(y>0?1:-1);
 P terra=entrar?pos:eixo+lado*4.55,agua=entrar?eixo+lado*1.02:pos;
 if(!leito(agua)||(!entrar&&(blocked(terra,.35)||!livreDeCarros(terra)))){
  tell("Margem bloqueada • Tente mais adiante");return true;
 }
 pe={};speed=0;weapon=0;trigger=false;
 pe.margem={1.,terra,agua,entrar};
 angle=(entrar?agua-terra:terra-agua).angle();
 return true;
}
void animarMargem(double dt){
 auto &m=pe.margem;
 m.tempo=max(0.,m.tempo-dt);
 double t=m.entrando?1.-m.tempo:m.tempo;
 double u=t*t*(3.-2.*t);
 pos=m.terra+(m.agua-m.terra)*u;
 double queda=clamp((t-.52)/.48,0.,1.);
 double fundo=natacao::profundidade(m.agua);
 pe.agua=fundo*queda;
 double topo=terreno::alturaSolo(m.terra);
 double altura=topo+1.65*sin(PI*t)+(natacao::superficie(m.agua)-1.34*fundo-topo)*queda*queda;
 pe.z=altura-basePessoa(pos,false,-1);
 pe.pose=misturar(0,0,0,0,sin(PI*t));
 if(!m.tempo){
  pe.z=0;pe.pose={};natacao::animar(pe.pose,pe.agua,0,0);
  pe.piso=terreno::alturaSolo(pos);
 }
}
void saltar(){
 if(!pedalando&&aBordo<0&&!driving&&!observing&&!porta.tempo&&!pe.z&&!pe.vz&&!pe.margem.tempo&&atravessarMargem())return;
 if(!pe.agua&&!pedalando&&aBordo<0&&!driving&&!observing&&(!armed()||emPrimeira())&&!porta.tempo&&!pe.z&&!pe.vz&&pe.agachar<.2)pe.vz=5.1;
}
// Percentual da sensibilidade original, compartilhado pelos dois eixos.
int sensibilidade=50;
void definirSensibilidade(int valor){sensibilidade=clamp(valor,5,150);}
void olhar(double dx,double dy){
 if(carona>=0||aBordo>=0||driving||observing||paused||showMap||porta.tempo)return;
 double escala=.004*sensibilidade/100.;
 camAngle=remainder(camAngle+dx*escala,2*PI);
 pe.inclinacao=clamp(pe.inclinacao-dy*escala,emPrimeira()?-1.35:-.46,emPrimeira()?1.35:.62);
 // Desarmado, a câmera gira em volta do personagem.
 if(!pedalando&&armed())angle=camAngle;
}
void acionarPorta(){
 if(porta.tempo||pe.z||pe.vz)return;
 if(driving&&abs(speed)>1.5){tell("Pare o carro para sair");return;}
 int alvo=carroOcupado();
 if(alvo>=0){
  auto t=traffic[alvo];P r=dir(t.a).right();
  double lado=(pos-t.p).dot(r)>0?1:-1;
  P saida=t.p+r*(lado*1.86),fuga=t.p-r*(lado*1.86);
  for(P q:{saida,fuga}){
   bool ocupado=blocked(q,.36)||pertoDaLataria(q,park,parkAngle,.35);
   for(auto &b:fleet)ocupado|=overlaps(q,b,.36);
   for(auto &v:vagas)ocupado|=pertoDaLataria(q,v.p,v.a,.35);
   for(auto &v:traffic)if(v.id!=t.id)ocupado|=pertoDaLataria(q,v.p,v.a,.35);
   if(ocupado){tell("Porta bloqueada");return;}
  }
  estacionarCarro({park,parkAngle,modelo});
  park=t.p;parkAngle=t.a;modelo=t.paint;
  if(t.id>=0)condutores[t.id].removido=true;
  traffic.erase(traffic.begin()+alvo);
  bool viatura=oficial(t.paint);
  if(!viatura)adicionarOcupante({fuga,r*(-lado),12,0,1.5,0,4,0,1+t.id});
  policia::delito(viatura?policia::RouboViatura:policia::RouboVeiculo);
  if(viatura)policia::tomarViatura(t.id,fuga,t.a,t.paint==guarda::tipo);
  tell(viatura?"Viatura tomada":"Motorista fugiu");
 }else if(!driving&&vagaPerto()>=0){
  int i=vagaPerto();
  if(online()){tell("Troca disponível no solo");return;}
  trocarCarro(i);
 }
 if(!driving&&(pos-park).len()>=4){tell("Aproxime-se do carro");return;}
 if(driving){park=pos;parkAngle=angle;}
 P direita=dir(parkAngle).right();
 double lado=(pos-park).dot(direita)>0?1:-1;
 for(double s:{lado,-lado}){
  P q=park+direita*(s*1.86);
  if(blocked(q,.35))continue;
  bool livre=true;
  for(auto &b:fleet)if(overlaps(q,b,.36))livre=false;
  if(!livre)continue;
  porta={.84,s,q,park,!driving};
  observing=false;weapon=0;speed=0;pe={};
  if(ativo)fisica::parar();
  return;
 }
 tell("Porta bloqueada");
}
void animarPorta(double dt){
 porta.tempo=max(0.,porta.tempo-dt);
 double t=1-porta.tempo/.84;
 if(t>=.48&&!porta.entrar&&driving){
  tatica::modo=0;driving=false;pos=porta.calcada;angle=parkAngle;zerarVeiculo();
 }else if(t>=.52&&porta.entrar&&!driving){
  pos=park;angle=parkAngle;driving=true;zerarVeiculo();
 }
 if(!porta.tempo)porta={};
}
P posicaoVisual(){
 if(!porta.tempo)return pos;
 double t=porta.tempo/.84;
 if(!porta.entrar)t=1-t;
 double f=clamp((t-.48)/.42,0.,1.);
 return porta.carro+(porta.calcada-porta.carro)*(.39+.61*f);
}
P caminhar(double dt,double gas,double steer,bool correr){
 P f=dir(camAngle),mov=f*gas+f.right()*steer;
 mov=mov*(1/max(1.,mov.len()));
 pe.vz-=13.4*dt;pe.z+=pe.vz*dt;
 if(pe.z<=0)pe.z=pe.vz=0;
 auto aproximar=[&](double &a,double alvo){a+=clamp(alvo-a,-dt*6,dt*6);};
 double fundo=natacao::profundidade(pos);
 double limite=leito(pos)?dt*1.2:dt*.45;
 pe.agua+=clamp((pe.z?0.:fundo)-pe.agua,-limite,limite);
 if(pe.agua>0){
  if(weapon)chooseGun(0);
  pe.bracada+=dt*(1.5+speed*1.65);
 }
 aproximar(pe.agachar,pe.baixo&&!pe.z&&!pe.agua?1.:0.);
 double vmax=pe.agachar>.2?1.65:correr?7.:3.3;
 vmax+=((correr?2.45:1.52)-vmax)*pe.agua;
 pe.piso+=(terreno::alturaSolo(pos)-pe.piso)*min(1.,dt*16);
 pe.velocidade=pe.velocidade+(mov*vmax-pe.velocidade)*min(1.,dt*(pe.z?4:16));
 speed=pe.velocidade.len();if(speed<.02)speed=0;
 // Armado, encara a mira. Desarmado, vira aos poucos para onde anda.
 if(armed())angle=camAngle;
 else if(pe.firme>0){pe.firme=max(0.,pe.firme-dt);angle=suave::virar(angle,pe.rumoGolpe,25,dt);}
 else if(natacao::bracadas(pe.agua)>.45&&speed>.1)angle=pe.velocidade.angle();
 else if(mov.len()>.1&&speed>.2)angle=suave::virar(angle,pe.velocidade.angle(),suave::ajuste::giroPessoa,dt);
 double passada=floor(walk/PI);
 walk+=speed*dt*(correr?1.78:2.6);
 if(floor(walk/PI)!=passada&&!pe.z&&!pe.agua)efeitos::pisar(speed/7);
 aproximar(pe.ritmo,min(1.,speed/2.5));aproximar(pe.corrida,clamp((speed-3.3)/3.7,0.,1.));
 pe.pose=misturar(walk,pe.ritmo,pe.corrida,pe.agachar,min(1.,pe.z*4));
 natacao::animar(pe.pose,pe.agua,pe.ritmo,pe.bracada);
 return pe.velocidade*dt;
}
