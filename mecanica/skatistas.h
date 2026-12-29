// Skatistas e plateia da pista do quebra-mar. São decorativos e seguem o relevo.
namespace skatistas {
P trajeto(int i,double t){
 using namespace quebra_mar::pista;
 switch(i%4){
  case 0:return P{8.6*sin(t),4+14*sin(t*.5+.4)};
  case 1:return P{-6.6+4.6*sin(2*t),6+12*sin(t)};
  case 2:return P{4+7*cos(t),-6+3*sin(2*t)};
  default:return tanque+P{7.6*cos(t),5.6*sin(t)*cos(t*.37)};
 }
}
// De lado na prancha, joelhos dobrados e braços abertos para equilibrar. Quem desce mais rápido agacha mais.
void skatista(P p,double rumo,int i,double t,double vel){
 static const int trajes_[]={trajes::achar("skatista"),trajes::achar("skatista-2"),trajes::achar("skatista-3")};
 Postura pose;pessoas::Extra e;double dobra=22+20*vel+7*sin(t*3);
 for(int k:{0,1}){pose.coxa[k]=-dobra;pose.joelho[k]=dobra*1.9;e.perna[k]=17;pose.braco[k]=-14+8*sin(t*2+k*2);pose.cotovelo[k]=-26;e.abre[k]=52+14*sin(t*2+k*PI);}
 pose.abaixar=.85*(1-cos(dobra*PI/180));e.inclina=10+10*vel;e.vira=-62;e.torce=-20;
 auto antes=pessoas::extra;pessoas::extra=&e;person(p,rumo+PI/2,0,trajes_[i%3],0,false,&pose,.12);pessoas::extra=antes;
}
void desenhar(double relogio){
 namespace pista=quebra_mar::pista;
 if(!campo.dentro(pista::centro,110)||!campo.visivel(pista::centro,40))return;
 auto clima=cidade::tempo(elapsed);if(clima.chuva>.3)return;
 for(int i=0;i<5;i++){
  double t=relogio*(.34+.05*i)+i*2.1;
  P p=trajeto(i,t),q=trajeto(i,t+.04),d=q-p;if(d.len()<1e-6)d={1,0};
  double rumo=d.angle(),vel=min(1.,d.len()*8);
  double z=pista::altura(p),sobe=(pista::altura(p+dir(rumo)*.4)-pista::altura(p-dir(rumo)*.4))/.8;
  P m=pista::centro+p;
  glPushMatrix();glTranslated(m.x,m.y,z+quebra_mar::piso);glRotated(rumo*180/PI,0,0,1);glRotated(-atan(sobe)*180/PI,0,1,0);
  box(0,0,.09,.82,.21,.03,i%2?0x2c2a2b:0xc2683a);
  for(int s:{-1,1})for(int l:{-1,1})box(s*.26,l*.08,.01,.07,.05,.08,0xf0ead8);
  glPopMatrix();
  skatista(m,rumo,i,t,vel);
 }
 // Quem assiste fica no patamar do bowl e junto à grade.
 const P fora[]={{-13.4,-1},{12.4,-2},{12.8,14},{-3,-10.2}};
 for(int i=0;i<4;i++){P p=pista::centro+fora[i];person(p,(pista::centro+P{1,5}-p).angle(),0,11+i*3);}
}
// Praça Palmares: um no bowl, um na minirrampa, um pelo resto da pista. Quem espera na borda está em dados/moradores.txt.
P trajetoPalmares(int i,double t){
 switch(i){
  case 0:return P{-16.8+7.4*cos(t),23.2+2.6*sin(2*t)*.9+.8*sin(t)};
  case 1:return P{21.8+5.0*sin(t*1.5),13+1.5*sin(t*.41)};
  default:return P{5.6+6.5*cos(t*.8),21.8-3.6*sin(t*.8)};
 }
}
void desenharPalmares(double relogio){
 const auto &pista=pistas::lista[0];
 if(!campo.dentro(pista.centro,110)||!campo.visivel(pista.centro,45))return;
 if(cidade::tempo(elapsed).chuva>.3)return;
 auto alto=[](P p){double z=0;pistas::cota(p,z);return z;};
 for(int i=0;i<3;i++){
  double t=relogio*(.62+.07*i)+i*1.7;
  P p=pistas::mundo(pista,trajetoPalmares(i,t)),q=pistas::mundo(pista,trajetoPalmares(i,t+.04)),d=q-p;if(d.len()<1e-6)d={1,0};
  double rumo=d.angle(),vel=min(1.,d.len()*8),z=alto(p),sobe=(alto(p+dir(rumo)*.4)-alto(p-dir(rumo)*.4))/.8;
  glPushMatrix();glTranslated(p.x,p.y,z);glRotated(rumo*180/PI,0,0,1);glRotated(-atan(sobe)*180/PI,0,1,0);
  box(0,0,.09,.82,.21,.03,i%2?0x2f6b4c:0x2c2a2b);
  for(int s:{-1,1})for(int l:{-1,1})box(s*.26,l*.08,.01,.07,.05,.08,0xf0ead8);
  glPopMatrix();
  skatista(p,rumo,i,t,vel);
 }
}
}
