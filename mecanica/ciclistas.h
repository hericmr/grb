// Distância acumulada na polilinha original da ciclovia, em metros.
struct Ciclovia{vector<P> pontos;vector<double> metros;};
struct Ciclista{
 size_t via;
 double s,vel,fase=0,queda=0;
 P p,f;
 double guidao=0,inclinacao=0,pedal=0,cadencia=0;
 bool roubada=false,semCabeca=false,fatal=false,policial=false;Impulso impulso{};P corpo{};
};
vector<Ciclovia> vias;
vector<Ciclista> ciclistas,rondasPM; // rondasPM guarda os postos originais
double proximaRonda=0;

template<class T> void retirarMortos(vector<T> &grupo,double dt){
 grupo.erase(remove_if(grupo.begin(),grupo.end(),[dt](const T &r){
  return r.fatal&&r.queda<=dt;
 }),grupo.end());
}
void posicionarCiclista(Ciclista &c){
 auto &via=vias[c.via];
 size_t i=clamp<size_t>(lower_bound(via.metros.begin()+1,via.metros.end(),c.s)-via.metros.begin(),1,via.metros.size()-1);
 P f=(via.pontos[i]-via.pontos[i-1])*(1/(via.metros[i]-via.metros[i-1]));
 c.f=f*(c.vel>0?1:-1);
 c.p=via.pontos[i-1]+f*(c.s-via.metros[i-1])+c.f.right()*.46;
}
void moverBicicletas(double dt){
 retirarMortos(ciclistas,dt);
 for(auto &c:ciclistas){
  if(c.queda>0){c.impulso.avancar(c.corpo,dt);c.queda=max(0.,c.queda-dt);continue;}
  auto &via=vias[c.via];
  double fim=via.metros.back();
  c.s+=dt*c.vel;c.fase+=dt*abs(c.vel);c.pedal=remainder(c.fase*1.35,2*PI);
  if(c.s>fim||c.s<0){
   c.s=c.s>fim?2*fim-c.s:-c.s;
   c.vel=-c.vel;
  }
  posicionarCiclista(c);
 }
}
void iniciarBicicletas(){
 vias.clear();ciclistas.clear();rondasPM.clear();proximaRonda=0;
 for(auto &linha:ciclovias){
  Ciclovia via;
  for(P p:linha.pts){
   double d=via.pontos.empty()?0:(p-via.pontos.back()).len();
   if(!via.pontos.empty()&&d<.1)continue;
   via.pontos.push_back(p);
   via.metros.push_back(d+(via.metros.empty()?0:via.metros.back()));
  }
  if(via.metros.empty()||via.metros.back()<35)continue;
  int n=1+int(via.metros.back()/85);
  for(int j=0;j<n;j++){
   Ciclista c{vias.size(),via.metros.back()*(j+.5)/n,j%2?-4.6:4.6,0,0,{},{}};
   // Dupla de PMs a cada 510 m nas ciclovias longas e uma em parte das demais.
   bool dupla=n>=6?j%6==3:n>1&&j==n/2&&vias.size()%2==0;
   if(dupla)for(int k=0;k<2;k++){
    Ciclista pm=c;pm.policial=true;pm.s=clamp(c.s-k*2.4*(c.vel>0?1:-1),0.,via.metros.back());
    rondasPM.push_back(pm);
   }else ciclistas.push_back(c);
  }
  vias.push_back(move(via));
 }
 for(auto &c:rondasPM)posicionarCiclista(c);
 ciclistas.insert(ciclistas.end(),rondasPM.begin(),rondasPM.end());
 moverBicicletas(0);
}
// A lateral desvia a vítima para fora da trajetória, inclusive em ré.
Impulso lancar(P p,P carro,double a,double v){
 P f=dir(a)*(v<0?-1:1);
 double lado=clamp((p-carro).dot(f.right()),-1.,1.);
 double k=min(abs(v),32.);
 return {f*(k*(.52-.21*abs(lado)))+f.right()*(k*.34*lado),0,max(0.,(k-4)*.17)};
}
Acerto gravidadeImpacto(double v){
 return abs(v)>=25?Decapitado:abs(v)>=14?Cabeca:abs(v)>=6?Corpo:Errou;
}
void atropelar(Walker &w,P carro,double a,double v){
 calcadas::sairConversa(w);w.faixa=-1;w.cruzando=false;w.susto=0;
 w.impulso=lancar(w.p,carro,a,v);
 w.f=dir(w.impulso.velocidade.angle()+PI);
 w.fallen=clamp(abs(v)*.32,1.5,9.);
 w.waiting=false;w.pause=0;w.panic=3;
 if(abs(v)>=14)w.vida=0;
 w.semCabeca=gravidadeImpacto(v)==Decapitado;
}
void impactoMotos(P carro,double a,double v);
int lookCiclista(const Ciclista &c){return c.policial?lookPM:1+int(c.via%9);}
int capaceteCiclista(const Ciclista &c){return c.policial?capacetePM:0;}
void delitoCiclista(const Ciclista &c,double v){
 bool morte=abs(v)>=14;
 policia::delito(c.policial?(morte?policia::AbaterPolicial:policia::AgredirPolicial):morte?policia::HomicidioCivil:policia::Atropelamento);
}
// Teste no referencial do carro a cada passo de 10 ms da física.
void impactoPessoas(P carro,double a,double v){
 if(online()||abs(v)<2.5)return;
 Acerto golpe=gravidadeImpacto(v);
 auto perto=setores::emOrdem(setores::Pessoas,people,carro,3);
 for(int i:perto){
  auto &w=people[i];
  if(w.boarded||w.fallen>0||!pertoDaLataria(w.p,carro,a,.22))continue;
  policia::delito(abs(v)>=14?policia::HomicidioCivil:policia::Atropelamento);atropelar(w,carro,a,v);
  if(golpe)sangue(w.p,w.f*(-1),.95,w.look,golpe);
 }
 for(auto &c:ciclistas)
  if(c.queda<=0&&pertoDaLataria(c.p,carro,a,.39)){
   delitoCiclista(c,v);c.queda=clamp(abs(v)*.32,1.5,9.);
   c.fatal=abs(v)>=14;c.semCabeca=golpe==Decapitado;c.corpo=c.p;c.impulso=lancar(c.p,carro,a,v);
   c.f=dir(c.impulso.velocidade.angle()+PI);
   if(golpe)sangue(c.p,c.f*(-1),1.15,lookCiclista(c),golpe,false,capaceteCiclista(c));
  }
 policia::atropelarAgentes(carro,a,v,true);
 impactoMotos(carro,a,v);
}
void desenharBike(const Ciclista &c,bool jogador,bool montado){
  bool pm=c.policial&&!jogador;
  int pintura=c.policial?0xeceee9:0xe04826;
  if(!campo.dentro(c.p,campo.moto)||!campo.visivel(c.p,2.5))return;
  double a=c.f.angle();
  glPushMatrix();relevo::apoiar(c.p,a);
  glRotated(-c.inclinacao*180/PI,1,0,0);
  Postura pose;
  // Resolve os dois segmentos da perna até o tornozelo acima do pedal.
  for(int i=0;i<2;i++){
   double t=c.pedal+i*PI;
   double x=.22+.155*cos(t),z=.37-.155*sin(t);
   double dx=x-.065,dz=.953-(z+.12);
   double dobra=acos(clamp((dx*dx+dz*dz-.43*.43-.36*.36)/(2*.43*.36),-1.,1.));
   pose.coxa[i]=-(atan2(dx,dz)+atan2(.36*sin(dobra),.43+.36*cos(dobra)))*180/PI;
   pose.joelho[i]=dobra*180/PI;
   pose.braco[i]=-32+(i?1:-1)*c.guidao*26;pose.cotovelo[i]=-39;
   glPushMatrix();glTranslated(.22,i?.11:-.11,.37);glRotated(t*180/PI,0,1,0);
   box(.077,0,-.012,.16,.023,.024,0x454854);glPopMatrix();
   box(x,i?.12:-.12,z-.012,.118,.093,.024,0x15181b);
  }
  if(montado&&!c.queda)
   person({},0,0,pm?8:jogador?0:1+int(c.via%9),0,false,&pose,.055,true,-1,false,pm?capacetePM:0,false,false,pm);
  glTranslated(0,0,.03);
  if(c.queda>0){glTranslated(0,0,.25);glRotated(90,1,0,0);}
  for(double x:{-.43,.69}){
   glPushMatrix();glTranslated(x,0,.34);
   if(x>0)glRotated(c.guidao*180/PI,0,0,1);
   glRotated(c.fase/.34*180/PI,0,1,0);
   color(0x252532);glBegin(GL_QUADS);
   for(int j=0;j<24;j++){
    P u=dir(j*PI/12),w=dir((j+1)*PI/12);
    for(double y:{-.032,.032})
     for(P p:{u*.34,w*.34,w*.295,u*.295})glVertex3d(p.x,y,p.y);
    for(double r:{.295,.34}){
     glVertex3d(u.x*r,-.032,u.y*r);glVertex3d(w.x*r,-.032,w.y*r);
     glVertex3d(w.x*r,.032,w.y*r);glVertex3d(u.x*r,.032,u.y*r);
    }
   }
   glEnd();color(0x879197);glBegin(GL_LINES);
   for(int j=0;j<10;j++){P p=dir(j*PI/5)*.3;glVertex3d(0,0,0);glVertex3d(p.x,0,p.y);}
   glEnd();glPopMatrix();
  }
  auto tubo=[pintura](double x,double z,double X,double Z){
   glPushMatrix();glTranslated(x,0,z);glRotated(-atan2(Z-z,X-x)*180/PI,0,1,0);
   double l=hypot(X-x,Z-z);box(l/2,0,-.024,l,.05,.048,pintura);glPopMatrix();
  };
  tubo(-.43,.34,0,.86);tubo(-.43,.34,.22,.34);tubo(.22,.34,0,.86);
  tubo(0,.8,.55,.8);tubo(.22,.34,.55,.8);tubo(.69,.34,.5,1.06);
  glPushMatrix();glTranslated(.5,0,1.04);glRotated(c.guidao*180/PI,0,0,1);
  box(0,0,0,.05,.54,.05,0x303947);glPopMatrix();
  box(0,0,.84,.23,.17,.06,0x303947);
  if(c.policial){
   // Bagageiro com bolsa, faixa azul no quadro e a luz da patrulha.
   box(-.47,0,.74,.44,.15,.035,0x303947);box(-.48,0,.775,.34,.25,.19,0x1b2027);
   for(int s:{-1,1})box(-.48,s*.128,.84,.2,.008,.055,0xe8ebe6);
   box(.27,0,.69,.3,.056,.06,0x1f57b8);
   bool azul=fmod(elapsed,.5)<.25,ligada=policia::emPerseguicao();
   box(.53,.09,1.09,.05,.07,.05,ligada&&azul?0x4aa0ff:0x173c7c);
   box(.53,-.09,1.09,.05,.07,.05,ligada&&!azul?0xff4a42:0x7c1c18);
  }
  glPopMatrix();
 }
void desenharBicicletas(){
 for(auto &c:ciclistas){
  desenharBike(c,false,true);
  if(c.queda&&campo.dentro(c.corpo,campo.moto)&&campo.visivel(c.corpo,2+c.impulso.z))
   person(c.corpo,c.f.angle(),0,c.policial?8:1+int(c.via%9),0,true,nullptr,c.impulso.z,false,-1,c.semCabeca,capaceteCiclista(c),false,false,c.policial);
 }
}
