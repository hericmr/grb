#include "pneus.h"
// Tono y volumen del motor: siguen las revoluciones, la marcha y el acelerador.
namespace somMotor {
double carga=0;
double nota(){return ativo?(27+dinamica.rpm*.0285)*(.72+.42*dinamica.motor):42;}
double volume(){return ativo?.55+.35*carga+.25*min(1.,abs(speed)/45):.55;}
}
fisica::Ajustes tuning;
// Posições dos dois últimos passos. O desenho fica entre elas.
suave::Quadro quadroCarro;
double saldoFisica=0;
void zerarVeiculo(){
 ativo=false;dinamica={};saldoFisica=0;braking=false;roll=0;
}
namespace cidade {template<class F> void obstaculos(F incluir);}
void conduzir(double dt,double gas,double steer,bool hand){
 if(!ativo||hypot(dinamica.x-pos.x,dinamica.y-pos.y)>.02||abs(remainder(angle-dinamica.rumo,2*PI))>.01){
  fisica::iniciar(pos.x,pos.y,angle,modelo,online()?fisica::Ajustes{}:tuning);
  ativo=true;dinamica={};dinamica.x=pos.x;dinamica.y=pos.y;dinamica.rumo=angle;
  saldoFisica=0;quadroCarro.pronto=false;quadroCarro.gravar(pos,angle);
 }
 braking=hand||gas*speed<-.25;
 somMotor::carga+=((hand||braking?0:abs(gas))-somMotor::carga)*(1-exp(-dt*9));
 // O pneu canta na derrapagem, no freio de mão e na freada forte.
 double raspa=pneus::raspando(hand);
 pneus::rodar(raspa);
 efeitos::freada=float(max(max(raspa,min(1.,1.15*dinamica.chiado)),braking&&abs(speed)>6?.4*abs(gas)*min(1.,abs(speed)/16):0.));
 diagnostico::Medir tempo(diagnostico::fisica);
 saldoFisica+=dt;
 while(saldoFisica>=.01-1e-9){
  saldoFisica-=.01;
  fisica::Obstaculo perto[12];int n=0;
  auto incluir=[&](P q,double a,double v,double l,double w){
   if(n<12&&(q-pos).len()<25)perto[n++]={q.x,q.y,a,v,l,w};
  };
  cidade::obstaculos(incluir);
  for(auto &[id,o]:others)incluir(o.wheel?o.shown:o.carPos,o.wheel?o.yaw:o.carAngle,o.wheel?o.v:0,4.5,1.92);
  for(int i:setores::emOrdem(setores::Frota,fleet,pos,25))incluir(fleet[i].p,fleet[i].a,fleet[i].velocity,11.24,2.66);
  for(int i:setores::emOrdem(setores::Transito,traffic,pos,25))incluir(traffic[i].p,traffic[i].a,traffic[i].v,4.5,1.92);
  for(int i:setores::emOrdem(setores::Vagas,vagas,pos,25))incluir(vagas[i].p,vagas[i].a,0,4.5,1.92);
  fisica::vizinhos(perto,n);
  double velAntes=speed;
  auto e=fisica::passo(.01,gas,steer,hand);
  P q{e.x,e.y},f=dir(e.rumo);
  if(blocked(q,1.02)||blocked(q+f*1.48,.87)||blocked(q-f*1.48,.87)){
   double impacto=abs(speed);
   fisica::bater(pos.x,pos.y,angle,impacto>24&&steer?copysign(7.,steer):0);
   speed*=-.16;
   efeitos::bater(impacto);quadroCarro.gravar(pos,angle);
   continue;
  }
  if(abs(velAntes-e.vel)>2.5)efeitos::bater(abs(velAntes-e.vel)*1.6);
  if(abs(velAntes)>6.5&&abs(velAntes-e.vel)>3.5)
   policia::colidirViatura(q,f*(velAntes>=0?1:-1));
  pos=q;angle=e.rumo;speed=e.vel;dinamica=e;roll=e.rodas[0].giro*180/PI;
  quadroCarro.gravar(pos,angle);
  impactoPessoas(pos,angle,speed);
 }
}
// Durante o desenho, põe o carro no instante exato do quadro. A física anda a
// cada 10 ms e, sem isso, o avanço varia de um quadro para o outro.
struct CarroNoQuadro{
 P p=pos;double a=angle;bool ativa=false;
 CarroNoQuadro(){
  auto &q=quadroCarro;
  if(!driving||!ativo||!q.pronto||(q.agora-pos).len()>1e-6||abs(suave::volta(q.anguloAgora-angle))>1e-6)return;
  ativa=true;double parte=saldoFisica/.01;
  pos=q.ponto(parte);angle=q.angulo(parte);
 }
 ~CarroNoQuadro(){if(ativa){pos=p;angle=a;}}
 CarroNoQuadro(const CarroNoQuadro&)=delete;
};
