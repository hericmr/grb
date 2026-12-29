// O contato é avaliado uma vez, quando o membro alcança a extensão máxima.
namespace luta {
double tempo=0;
bool chute=false,acertou=false;
int mao=0;
float danoSoco=30,danoChute=48,alcance=1;
bool disponivel(){
 return !pe.agua&&!online()&&!weapon&&!driving&&!pedalando&&!observing&&aBordo<0&&carona<0
  &&!paused&&!showMap&&!emCena()&&!porta.tempo&&!pe.z&&myHP;
}
// Vira o personagem para a pessoa mais próxima à frente dele ou da câmera.
// Sem ninguém por perto, golpeia para onde o personagem olha.
void encarar(double duracao){
 double melhor=2.2;P alvo;
 auto ver=[&](P p){
  P d=p-pos;double l=d.len();
  if(l<melhor&&l>.01&&max(d.dot(dir(angle)),d.dot(dir(camAngle)))>l*.5){melhor=l;alvo=d;}
 };
 for(auto &w:people)if(!w.boarded&&!w.fallen)ver(w.p);
 for(auto &l:moradores::lugares)if((l.centro-pos).len()<l.raio+3)for(auto &m:l.gente)if(m.estado!=moradores::Morador::Fora)ver(m.p);
 for(auto &u:policia::caso.equipe)if(u.ativa&&u.aPe&&u.vida)ver(u.agente);
 if(!online())for(auto &d:guarda::duplas)if(d.ativa)for(auto &g:d.g)ver(g.agente);
 pe.firme=duracao;pe.rumoGolpe=melhor<2.2?alvo.angle():angle;
}
void iniciar(bool forte){
 if(tempo||!disponivel())return;
 encarar(forte?.76:.43);
 chute=forte;tempo=.001;acertou=false;mao=1-mao;
}
void contato(){
 P f=dir(angle);
 moradores::naLuta(pos,f);
 Walker *alvo=nullptr;
 double melhor=(chute?1.55:1.18)*alcance;
 for(auto &w:people){
  if(w.boarded||w.fallen)continue;
  P d=w.p-pos;double dist=d.len();
  if(dist>=melhor||d.dot(f)<dist*.68)continue;
  bool livre=true;
  for(int i=1;i<=6;i++){
   P p=pos+d*(i/6.);
   if(blocked(p,.1)||!livreDeCarros(p))livre=false;
   for(auto &b:fleet)if(overlaps(p,b,.1))livre=false;
  }
  if(livre){melhor=dist;alvo=&w;}
 }
 if(policia::golpearAgente(pos,f,melhor,chute,int(chute?danoChute:danoSoco)))return;
 if(!alvo)return;
 auto &w=*alvo;
 calcadas::sairConversa(w);calcadas::fugir(w,w.p-pos,3);
 w.vida=max(0,w.vida-int(chute?danoChute:danoSoco));
 w.recuo=chute?.42:.27;w.empurrao=dir((w.p-pos).angle());
 if(!w.vida){
  w.fallen=5;w.recuo=0;w.impulso={w.empurrao*2.4,0,1.1};
  // O último golpe pode levar a cabeça. O corpo fica em pé por um instante.
  if(arrancaNoGolpe(chute)){
   w.semCabeca=true;w.fallen=9;w.impulso={};w.f=dir((pos-w.p).angle());
   sangue(w.p,w.empurrao,1.6,w.look,Decapitado,true);
  }
 }
 moradores::espantar(pos,14);
 policia::delito(w.vida?policia::Agressao:policia::NocauteCivil);
}
void atualizar(double dt){
 if(!tempo)return;
 if(!disponivel()){tempo=0;return;}
 tempo+=dt;
 double pico=chute?.32:.17,fim=chute?.76:.43;
 if(!acertou&&tempo>=pico){contato();acertou=true;}
 if(tempo>=fim){tempo=0;return;}
 double t=tempo/pico,k=sin(PI*.5*min(t,(fim-tempo)/(fim-pico)));
 auto &p=pe.pose;
 for(int i:{0,1}){p.braco[i]=-30*k;p.cotovelo[i]=-82*k;}
 if(chute){
  p.coxa[1]=-98*k;p.joelho[1]=65*sin(PI*min(t,1.))+12*k;
  p.braco[0]=32*k;
 }else{
  p.braco[mao]=-88*k;p.cotovelo[mao]=-62*sin(PI*min(t,1.));
 }
}
}
