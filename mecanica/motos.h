// Motociclistas convencionais nas vias e motos elétricas nas ciclovias.
extern Ciclista bicicleta;
extern bool temBicicleta;

struct AvenidaMoto{vector<P> pontos;vector<double> metros;};
struct MotoRua{
 bool naOrla=true;
 size_t via=0;
 nivel::Ritmo ritmo;
 double s=0,v=13,alvo=14,faixa=-1.05,fase=0,inclinacao=0,queda=0;
 int sentido=1;
 P p{},f{};
 int cor=0xc81d25,capacete=0x1c222b,look=1;
 bool bau=false,freio=false,semCabeca=false,fatal=false;
 Impulso impulso{};P corpo{};
};
struct MotoEletrica{
 size_t via=0;
 double s=0,vel=7.8,vAtual=7.8,fase=0,desvio=0,inclinacao=0,queda=0;
 P p{},f{};
 int cor=0x16a39a,capacete=-0x222933,look=1;
 bool freio=false,semCabeca=false,fatal=false;
 Impulso impulso{};P corpo{};
};

vector<AvenidaMoto> avenidasMoto;
vector<MotoRua> motosRua;
vector<MotoEletrica> motosEletricas;
void registrarMotos(){setores::atualizar(setores::Motos,motosRua);}

void moverMotos(double dt,const vector<P>& alvos,bool simular);

static void amostrarPolilinha(const vector<P> &pontos,const vector<double> &metros,double s,P &base,P &tang){
 double fim=metros.back();
 s=clamp(s,0.,fim);
 size_t i=lower_bound(metros.begin()+1,metros.end(),s)-metros.begin();
 double span=max(1e-5,metros[i]-metros[i-1]);
 tang=(pontos[i]-pontos[i-1])*(1/span);
 base=pontos[i-1]+tang*(s-metros[i-1]);
}

void iniciarMotos(){
 avenidasMoto.clear();motosRua.clear();motosEletricas.clear();
 const int coresMoto[]={0xc81d25,0x1b5eb8,0x22262d,0xbec5cc,0xe8a81c,0x24824d};
 const int coresCap[]={0x181c22,0xeef2f5,0xc81d25,0x204d8c,0xf2b724};
 const int coresEletrica[]={0xf0f4f7,0x16a39a,0x2e3540,0xd9383a,0x2d7dd2,0x32b67a,0xf0c239};
 const int coresCapE[]={0x222933,0xf2f4f7,0x16a39a,0xd94848,0xf2c14e};

 // Motociclistas circulando pela orla em corredor ou faixa direita.
 constexpr int totalOrla=24;
 double volta=dist.back();
 for(int i=0;i<totalOrla;i++){
  bool direita=i%2==1;
  MotoRua m;
  m.naOrla=true;
  m.via=0;
  m.s=fmod(815+i*volta/totalOrla,volta);
  m.faixa=direita?1.75:-1.05;
  m.alvo=direita?11.5+(i%3)*.9:13.5+(i%4)*.9;
  m.v=m.alvo;
  m.sentido=1;
  m.cor=coresMoto[i%6];
  m.capacete=coresCap[i%5];
  m.look=1+int((i*7)%19);
  m.bau=(i%3==0);
  motosRua.push_back(m);
 }

 // Motociclistas em grandes avenidas de Santos fora da orla.
 constexpr size_t limiteAvenida=75;
 for(const auto &rd:roads){
  if(motosRua.size()-totalOrla>=limiteAvenida)break;
  if(rd.h<9.0||rd.pts.size()<2)continue;
  AvenidaMoto av;
  for(P q:rd.pts){
   double d=av.pontos.empty()?0:(q-av.pontos.back()).len();
   if(!av.pontos.empty()&&d<.1)continue;
   av.pontos.push_back(q);
   av.metros.push_back(d+(av.metros.empty()?0:av.metros.back()));
  }
  if(av.metros.size()<2||av.metros.back()<180.0)continue;
  P meio,tang;
  amostrarPolilinha(av.pontos,av.metros,av.metros.back()*.5,meio,tang);
  if(meio.x<-200)continue;
  bool invalida=false;
  for(double t:{.18,.5,.82}){
   P q,tg;
   amostrarPolilinha(av.pontos,av.metros,av.metros.back()*t,q,tg);
   if(blocked(q,.5)||canalCollision(q,1.0)){invalida=true;break;}
  }
  if(invalida)continue;
  for(size_t k=1;k<route.size();k++){
   if((closest(meio,route[k-1],route[k])-meio).len()<14.){invalida=true;break;}
  }
  if(invalida)continue;
  size_t idVia=avenidasMoto.size();
  double comp=av.metros.back();
  int n=clamp(int(comp/320.0),1,3);
  for(int j=0;j<n&&motosRua.size()-totalOrla<limiteAvenida;j++){
   MotoRua m;
   m.naOrla=false;
   m.via=idVia;
   m.s=comp*(j+.5)/n;
   m.faixa=2.0;
   m.sentido=(j%2)?-1:1;
   m.alvo=10.5+(j%3)*1.1;
   m.v=m.alvo;
   m.cor=coresMoto[(idVia+j)%6];
   m.capacete=coresCap[(idVia*3+j)%5];
   m.look=1+int((idVia*5+j*7)%19);
   m.bau=((idVia+j)%4==0);
   motosRua.push_back(m);
  }
  avenidasMoto.push_back(move(av));
 }

 // Motos elétricas nas ciclovias (intercaladas com os ciclistas).
 for(size_t v=0;v<vias.size();v++){
  double fim=vias[v].metros.back();
  if(fim<55.0)continue;
  int n=max(1,int(fim/160.0));
  for(int j=0;j<n;j++){
   double spd=7.4+((v+j)%3)*.6;
   MotoEletrica e;
   e.via=v;
   e.s=fim*(j+.25)/n;
   e.vel=(j%2)?-spd:spd;
   e.vAtual=spd;
   e.cor=coresEletrica[(v*3+j)%7];
   e.capacete=-coresCapE[(v+j*2)%5];
   e.look=2+int((v*5+j*3)%19);
   motosEletricas.push_back(e);
  }
 }

 moverMotos(0,{},true);
}

double distanciaMotoNaFrente(P p,P f){
 double livre=60;
 setores::adiante(setores::Motos,motosRua,p,f,42,1.8,[&](const MotoRua &m){
  if(m.queda>0)return;
  P d=m.p-p;
  double x=d.dot(f);
  if(x>0&&x<42&&abs(d.dot(f.right()))<1.8)livre=min(livre,x-4.2);
 });
 return livre;
}

void moverMotos(double dt,const vector<P>& alvos,bool simular){
 if(simular){
  retirarMortos(motosRua,dt);
  retirarMortos(motosEletricas,dt);
  registrarMotos();setores::atualizar(setores::Eletricas,motosEletricas);
  setores::atualizar(setores::Ciclistas,ciclistas);
 }
 double volta=dist.back();
 for(size_t i=0;i<motosRua.size();i++){
  auto &m=motosRua[i];
  if(!simular){
   if(!m.naOrla||i%3!=0)continue;
   m.v=m.alvo;
   m.queda=0;m.freio=false;
   m.s=fmod(815+i*volta/24.+max(0.,tempoTransito)*m.v,volta);
   double a;P base=along(m.s,a);
   P f=dir(a);
   m.f=f;m.p=base+f.right()*m.faixa;
   m.fase+=dt*abs(m.v);
   continue;
  }
  if(m.queda>0){m.impulso.avancar(m.corpo,dt);m.queda=max(0.,m.queda-dt);continue;}
  P fAntes=m.f;
  double a=0;P base,tang;
  if(m.naOrla){
   base=along(m.s,a);
   tang=dir(a);
  }else{
   const auto &av=avenidasMoto[m.via];
   amostrarPolilinha(av.pontos,av.metros,m.s,base,tang);
  }
  P f=tang*double(m.sentido);
  P p=base+f.right()*m.faixa;

  if(dt>0&&((p-pos).len()<160||m.naOrla)){
   double livre=m.ritmo.livre;
   if(m.ritmo.olhar((p-pos).len(),dt,i)||!nivel::espacar){
   livre=min(55.,viario::limiteSinal(p,f,m.v));
   auto detectar=[&](P b,double folga,double largura){
    P d=b-p;double x=d.dot(f);
    if(x>0&&x<42&&abs(d.dot(f.right()))<largura)livre=min(livre,x-folga);
   };
   for(P alvo:alvos)detectar(alvo,4.2,1.8);
   setores::adiante(setores::Transito,traffic,p,f,42,1.8,[&](auto &t){detectar(t.p,4.4,1.8);});
   setores::adiante(setores::Frota,fleet,p,f,42,2.2,[&](auto &b){detectar(b.p,7.5,2.2);});
   setores::adiante(setores::Vagas,vagas,p,f,42,1.8,[&](auto &v){detectar(v.p,4.4,1.8);});
   setores::adiante(setores::Pessoas,people,p,f,42,1.1,[&](auto &w){if(!w.boarded&&w.fallen<=0)detectar(w.p,2.8,1.1);});
   setores::adiante(setores::Motos,motosRua,p,f,42,1.1,[&](auto &o){
    if(&o!=&m&&o.queda<=0&&o.f.dot(f)>.6)detectar(o.p,3.0,1.1);
   });
   m.ritmo.livre=livre;
   }
   m.ritmo.livre-=dt*m.v;
   double alvoVel=min(m.alvo,sqrt(max(0.,livre*10.)));
   m.v+=clamp(alvoVel-m.v,-dt*9.5,dt*4.5);
   m.freio=alvoVel<m.v-.5||m.v<1.5;
   // No corredor, avisa os carros que está passando.
   if(m.naOrla&&m.faixa<0&&m.v>8&&(p-pos).len()<45&&i%3==0&&
      setores::algum(setores::Transito,traffic,p+f*7,6,[&](auto &t){return t.v<6&&(t.p-p).dot(f)>3&&(t.p-p).len()<11;}))buzina::moto(p,f);
  }
  if(dt>0){
   if(m.naOrla){
    m.s=fmod(m.s+dt*m.v,volta);
    base=along(m.s,a);
    tang=dir(a);
   }else{
    const auto &av=avenidasMoto[m.via];
    double fim=av.metros.back();
    m.s+=dt*m.v*m.sentido;
    if(m.s>fim||m.s<0){
     m.s=m.s>fim?2*fim-m.s:-m.s;
     m.sentido=-m.sentido;
    }
    amostrarPolilinha(av.pontos,av.metros,m.s,base,tang);
   }
   f=tang*double(m.sentido);
   p=base+f.right()*m.faixa;
   m.fase+=dt*abs(m.v);
  }
  if(dt>0&&fAntes.len()>.5&&f.len()>.5){
   double dAng=remainder(f.angle()-fAntes.angle(),2*PI);
   double alvoInc=clamp(dAng/max(dt,.01)*m.v*.045,-.32,.32);
   m.inclinacao+=(alvoInc-m.inclinacao)*(1-exp(-8*dt));
  }
  m.f=f;m.p=p;
 }

 if(!simular)return;
 for(size_t i=0;i<motosEletricas.size();i++){
  auto &e=motosEletricas[i];
  if(e.queda>0){e.impulso.avancar(e.corpo,dt);e.queda=max(0.,e.queda-dt);continue;}
  const auto &via=vias[e.via];
  double fim=via.metros.back();
  P fAntes=e.f;
  double desvioAntes=e.desvio;
  P base,tang;
  amostrarPolilinha(via.pontos,via.metros,e.s,base,tang);
  P f=tang*(e.vel>0?1.:-1.);
  P pBase=base+f.right()*(.48+e.desvio);

  double alvoDesvio=0.,alvoVel=abs(e.vel);
  if(dt>0&&(pBase-pos).len()<140){
   bool bloqueado=false;
   auto checarFrente=[&](P q,P fq,double velQ){
    P d=q-pBase;double x=d.dot(f);
    if(x>1.0&&x<11.0&&fq.dot(f)>.7&&abs(d.dot(f.right()))<.75&&velQ<abs(e.vel)-.2)bloqueado=true;
   };
   setores::perto(setores::Ciclistas,ciclistas,pBase,11,[&](auto &c){if(c.queda<=0)checarFrente(c.p,c.f,abs(c.vel));});
   if(temBicicleta&&pedalando)checarFrente(bicicleta.p,bicicleta.f,abs(speed));
   setores::perto(setores::Eletricas,motosEletricas,pBase,11,[&](auto &o){if(&o!=&e&&o.queda<=0)checarFrente(o.p,o.f,o.vAtual);});
   if(bloqueado){
    bool esquerdaOcupada=false;
    auto checarContra=[&](P q,P fq){
     P d=q-base;double x=d.dot(f);
     double lat=d.dot(f.right());
     if(x>0&&x<14.0&&fq.dot(f)<-.5&&lat<.2&&lat>-12)esquerdaOcupada=true;
    };
    setores::perto(setores::Ciclistas,ciclistas,base,14,[&](auto &c){if(c.queda<=0)checarContra(c.p,c.f);});
    if(temBicicleta&&pedalando)checarContra(bicicleta.p,bicicleta.f);
    setores::perto(setores::Eletricas,motosEletricas,base,14,[&](auto &o){if(&o!=&e&&o.queda<=0)checarContra(o.p,o.f);});
    if(!esquerdaOcupada)alvoDesvio=-.72;
    else alvoVel=min(alvoVel,3.8);
   }
  }
  if(dt>0){
   e.desvio+=(alvoDesvio-e.desvio)*(1-exp(-4.5*dt));
   e.vAtual+=clamp(alvoVel-e.vAtual,-dt*6.5,dt*3.8);
   e.freio=alvoVel<e.vAtual-.4;
   e.s+=dt*(e.vel>0?e.vAtual:-e.vAtual);
   if(e.s>fim||e.s<0){
    e.s=e.s>fim?2*fim-e.s:-e.s;
    e.vel=-e.vel;
   }
   amostrarPolilinha(via.pontos,via.metros,e.s,base,tang);
   f=tang*(e.vel>0?1.:-1.);
   e.fase+=dt*e.vAtual;
  }
  e.f=f;
  e.p=base+f.right()*(.48+e.desvio);
  if(dt>0&&fAntes.len()>.5){
   double dAng=remainder(f.angle()-fAntes.angle(),2*PI);
   double vLat=(e.desvio-desvioAntes)/max(dt,.01);
   double alvoInc=clamp(dAng/max(dt,.01)*e.vAtual*.05+vLat*.14,-.28,.28);
   e.inclinacao+=(alvoInc-e.inclinacao)*(1-exp(-8*dt));
  }
 }
}

void impactoMotos(P carro,double a,double v){
 Acerto golpe=gravidadeImpacto(v);
 for(auto &m:motosRua)
  if(m.queda<=0&&pertoDaLataria(m.p,carro,a,.48)){
   policia::delito(abs(v)>=14?policia::HomicidioCivil:policia::Atropelamento);m.queda=clamp(abs(v)*.32,1.5,9.);
   m.fatal=abs(v)>=14;m.semCabeca=golpe==Decapitado;m.corpo=m.p;m.impulso=lancar(m.p,carro,a,v);
   m.f=dir(m.impulso.velocidade.angle()+PI);
   if(golpe)sangue(m.p,m.f*(-1),1.15,m.look,golpe,false,m.capacete);
  }
 for(auto &e:motosEletricas)
  if(e.queda<=0&&pertoDaLataria(e.p,carro,a,.48)){
   policia::delito(abs(v)>=14?policia::HomicidioCivil:policia::Atropelamento);e.queda=clamp(abs(v)*.32,1.5,9.);
   e.fatal=abs(v)>=14;e.semCabeca=golpe==Decapitado;e.corpo=e.p;e.impulso=lancar(e.p,carro,a,v);
   e.f=dir(e.impulso.velocidade.angle()+PI);
   if(golpe)sangue(e.p,e.f*(-1),1.15,e.look,golpe,false,e.capacete);
  }
}

bool atingirMoto(const Mira &m,double &reach,P &ponto,int &look,Acerto &golpe,int &capacete){
 int tipo=-1;size_t idx=0;Acerto melhor=Errou;double melhorT=reach;
 auto testar=[&](P rp,int t,size_t i){
  P d=rp-pos;double u=d.dot(m.f);
  if(u<=.5||u>=melhorT)return;
  double z=m.altura(u);
  double lado=abs((rp-m.ponto(u)).dot(m.f.right()));
  if(z>=1.45&&z<=1.85&&lado<=.18){melhorT=u;melhor=Cabeca;tipo=t;idx=i;}
  else if(z>=.35&&z<1.45&&lado<=.35){melhorT=u;melhor=Corpo;tipo=t;idx=i;}
 };
 for(size_t i=0;i<motosRua.size();i++)if(motosRua[i].queda<=0)testar(motosRua[i].p,0,i);
 for(size_t i=0;i<motosEletricas.size();i++)if(motosEletricas[i].queda<=0)testar(motosEletricas[i].p,1,i);
 for(size_t i=0;i<ciclistas.size();i++)if(ciclistas[i].queda<=0)testar(ciclistas[i].p,2,i);
 if(tipo<0)return false;
 reach=melhorT;
 bool decap=melhor==Cabeca&&arrancaNoTiro(weapon);
 golpe=decap?Decapitado:melhor;
 if(tipo==2){
  auto &r=ciclistas[idx];
  r.fatal=true;r.queda=9.;r.semCabeca=decap;r.corpo=r.p;
  r.impulso={m.f*(melhor==Cabeca?2.6:1.4),0,.4};
  ponto=r.p;look=lookCiclista(r);capacete=capaceteCiclista(r);
 }else if(tipo==0){
  auto &r=motosRua[idx];
  r.fatal=true;r.queda=9.;r.semCabeca=decap;r.corpo=r.p;
  r.impulso={m.f*(melhor==Cabeca?2.6:1.4),0,.4};
  ponto=r.p;look=r.look;capacete=r.capacete;
 }else{
  auto &r=motosEletricas[idx];
  r.fatal=true;r.queda=9.;r.semCabeca=decap;r.corpo=r.p;
  r.impulso={m.f*(melhor==Cabeca?2.6:1.4),0,.4};
  ponto=r.p;look=r.look;capacete=r.capacete;
 }
 return true;
}

static void desenharRodaMoto(double x,double raio,double largura,double giro,int corAro,bool discoEletrico,double esterco=0){
 glPushMatrix();
 glTranslated(x,0,raio);
 if(esterco!=0)glRotated(esterco*180/PI,0,0,1);
 glRotated(giro*180/PI,0,1,0);
 double rInt=raio*(discoEletrico?.58:.68);
 double meia=largura*.5;
 color(0x1b1e24);
 glBegin(GL_QUADS);
 for(int j=0;j<16;j++){
  P u=dir(j*PI/8),w=dir((j+1)*PI/8);
  for(double y:{-meia,meia}){
   glVertex3d(u.x*raio,y,u.y*raio);glVertex3d(w.x*raio,y,w.y*raio);
   glVertex3d(w.x*rInt,y,w.y*rInt);glVertex3d(u.x*rInt,y,u.y*rInt);
  }
  glVertex3d(u.x*raio,-meia,u.y*raio);glVertex3d(w.x*raio,-meia,w.y*raio);
  glVertex3d(w.x*raio,meia,w.y*raio);glVertex3d(u.x*raio,meia,u.y*raio);
 }
 glEnd();
 if(discoEletrico){
  // Cubo do motor elétrico fechado com anel ciano.
  for(double lado:{-1.,1.}){
   double y=lado*(meia*.82);
   color(0x2d3540);
   glBegin(GL_POLYGON);
   for(int j=0;j<16;j++){P u=dir(j*PI/8);glVertex3d(u.x*rInt,y,u.y*rInt);}
   glEnd();
   color(0x22e8c0);
   glBegin(GL_QUADS);
   double y2=lado*(meia*.86),rA=rInt*.84,rB=rInt*.66;
   for(int j=0;j<16;j++){
    P u=dir(j*PI/8),w=dir((j+1)*PI/8);
    glVertex3d(u.x*rA,y2,u.y*rA);glVertex3d(w.x*rA,y2,w.y*rA);
    glVertex3d(w.x*rB,y2,w.y*rB);glVertex3d(u.x*rB,y2,u.y*rB);
   }
   glEnd();
  }
 }else{
  color(corAro);
  glBegin(GL_LINES);
  for(int j=0;j<5;j++){
   P u=dir(j*2*PI/5)*rInt;
   for(double y:{-meia*.45,meia*.45}){glVertex3d(0,y,0);glVertex3d(u.x,y,u.y);}
  }
  glEnd();
  for(double lado:{-1.,1.}){
   double y=lado*(meia*.52);
   glBegin(GL_POLYGON);
   for(int j=0;j<12;j++){P u=dir(j*PI/6)*.075;glVertex3d(u.x,y,u.y);}
   glEnd();
  }
 }
 glPopMatrix();
}

static void tuboMoto(double x1,double y,double z1,double x2,double z2,double esp,int cor){
 glPushMatrix();
 glTranslated(x1,y,z1);
 glRotated(-atan2(z2-z1,x2-x1)*180/PI,0,1,0);
 double l=hypot(x2-x1,z2-z1);
 box(l*.5,0,-esp*.5,l,esp,esp,cor);
 glPopMatrix();
}

void desenharMotoCombustao(const MotoRua &m,bool jogador=false,bool montado=true,double guidao=0){
 if(!campo.dentro(m.p,campo.moto)||!campo.visivel(m.p,2.5))return;
 glPushMatrix();
 relevo::apoiar(m.p,m.f.angle());
 if(m.queda>0){
  glTranslated(0,0,.24);
  glRotated(90,1,0,0);
 }else if(montado){
  glRotated(-m.inclinacao*180/PI,1,0,0);
  Postura pose;
  pose.coxa[0]=pose.coxa[1]=-48;
  pose.joelho[0]=pose.joelho[1]=88;
  pose.braco[0]=-42-guidao*26;
  pose.braco[1]=-42+guidao*26;
  pose.cotovelo[0]=pose.cotovelo[1]=-26;
  glPushMatrix();
  glTranslated(-.12,0,0);
  person({},0,0,jogador?0:m.look,0,false,&pose,-.05,true,-1,false,jogador?0:m.capacete,jogador&&m.bau);
  glPopMatrix();
 }

 // Rodas aro maior com pneus robustos.
 desenharRodaMoto(.68,.31,.10,m.fase/.31,0xb6bfc8,false,guidao);
 desenharRodaMoto(-.66,.31,.12,m.fase/.31,0xb6bfc8,false);

 // Motor, cabeçote aletado e escapamento cromado à direita.
 box(.04,0,.29,.42,.26,.28,0x343a44);
 box(.10,0,.53,.22,.22,.11,0x58626e);
 box(.11,0,.43,.24,.23,.03,0x737d89);
 box(.11,0,.48,.24,.23,.03,0x737d89);
 tuboMoto(.18,.15,.30,-.16,.24,.055,0xbec6ce);
 box(-.43,.175,.28,.56,.095,.095,0xd2dae2);
 box(-.71,.175,.295,.04,.075,.075,0x22262e);

 // Balança traseira, molas e pedaleiras.
 for(double s:{-1.,1.}){
  tuboMoto(-.66,s*.11,.31,-.14,.33,.048,0x2e343d);
  tuboMoto(-.58,s*.12,.33,-.39,.66,.042,0xadb6be);
  box(-.03,s*.21,.20,.08,.11,.035,0x252a32);
  // Bengala telescópica dianteira.
  tuboMoto(.68,s*.105,.31,.42,.92,.048,0xc4ccd4);
 }

 // Quadro, tanque esculpido e banco escalonado.
 tuboMoto(.42,0,.88,-.18,.70,.058,0x222730);
 surface({{.18,.27,.165,.69,m.cor,.8},{.18,.31,.19,.79,m.cor,1.02},
          {.16,.26,.155,.90,m.cor,1.18},{.14,.14,.09,.95,m.cor,1.25}},.65,20);
 box(-.22,0,.67,.56,.26,.11,0x1d2128);
 box(-.38,0,.74,.26,.25,.08,0x232830);

 // Rabeta, paralama traseiro, placa e lanterna.
 box(-.58,0,.70,.34,.22,.09,m.cor);
 box(-.77,0,.53,.14,.16,.23,0x22262e);
 box(-.83,0,.49,.02,.15,.11,0xf4f1e6);
 box(-.75,0,.71,.045,.15,.065,m.freio?0xff9a7a:0xff2233);

 // Paralama dianteiro, farol redondo e guidão com espelhos.
 box(.66,0,.64,.30,.14,.05,m.cor);
 box(.53,0,.83,.11,.17,.17,0x262c36);
 box(.588,0,.84,.025,.135,.135,0xfff6d4);
 glPushMatrix();
 glTranslated(.39,0,.99);
 if(guidao!=0)glRotated(guidao*180/PI,0,0,1);
 box(0,0,-.03,.055,.66,.042,0x2c333d);
 for(double s:{-1.,1.}){
  box(0,s*.29,-.03,.048,.13,.048,0x171b22);
  tuboMoto(0,s*.23,.00,.02,.11,.02,0x2c333d);
  box(.02,s*.27,.11,.035,.09,.06,0x1e242c);
 }
 glPopMatrix();

 // Baú de entrega opcional (motoboy).
 if(m.bau){
  box(-.58,0,.79,.40,.42,.36,0x2b303a);
  box(-.58,0,1.11,.42,.44,.06,0xd9383a);
  box(-.785,0,.97,.015,.30,.05,0xffc83b);
 }
 glPopMatrix();
}

void desenharMotoEletrica(const MotoEletrica &e,bool jogador=false,bool montado=true,double guidao=0){
 if(!campo.dentro(e.p,campo.moto)||!campo.visivel(e.p,2.5))return;
 glPushMatrix();
 relevo::apoiar(e.p,e.f.angle());
 if(e.queda>0){
  glTranslated(0,0,.22);
  glRotated(90,1,0,0);
 }else if(montado){
  glRotated(-e.inclinacao*180/PI,1,0,0);
  Postura pose;
  pose.coxa[0]=pose.coxa[1]=-74;
  pose.joelho[0]=pose.joelho[1]=74;
  pose.braco[0]=-40-guidao*26;
  pose.braco[1]=-40+guidao*26;
  pose.cotovelo[0]=pose.cotovelo[1]=-32;
  glPushMatrix();
  glTranslated(-.14,0,0);
  person({},0,0,jogador?0:e.look,0,false,&pose,-.06,true,-1,false,jogador?0:e.capacete,false);
  glPopMatrix();
 }

 // Rodas menores e largas com motor elétrico no cubo traseiro.
 desenharRodaMoto(.60,.24,.14,e.fase/.24,0x22e8c0,true,guidao);
 desenharRodaMoto(-.56,.24,.14,e.fase/.24,0x22e8c0,true);

 // Assoalho plano da bateria com friso ciano lateral.
 box(.22,0,.20,.48,.36,.085,0x262d36);
 for(double s:{-1.,1.}){
  box(.22,s*.184,.225,.42,.016,.032,0x22e8c0);
  tuboMoto(.60,s*.095,.24,.51,.50,.036,0x303742);
 }

 // Escudo frontal aerodinâmico e farol LED frio.
 glPushMatrix();
 glTranslated(.47,0,.25);
 glRotated(-13,0,1,0);
 box(0,0,.00,.14,.38,.66,e.cor);
 box(.068,0,.49,.028,.22,.085,0xe8fcff);
 box(.072,0,.18,.02,.26,.028,0x22e8c0);
 glPopMatrix();

 // Carenagem traseira fechada (sem escapamento), banco largo e lanterna LED.
 surface({{-.28,.33,.20,.30,e.cor,.82},{-.28,.36,.22,.48,e.cor,1.02},
          {-.30,.34,.21,.64,e.cor,1.16},{-.28,.25,.18,.70,e.cor,1.22}},.55,20);
 box(-.22,0,.67,.44,.32,.10,0x1d232b);
 box(-.63,0,.53,.04,.24,.055,e.freio?0xff9a7a:0xff283c);
 box(-.65,0,.38,.08,.18,.15,0x262c36);

 // Paralama dianteiro e guidão com painel digital azul.
 box(.60,0,.49,.26,.16,.045,e.cor);
 glPushMatrix();
 glTranslated(.37,0,.99);
 if(guidao!=0)glRotated(guidao*180/PI,0,0,1);
 box(0,0,-.04,.055,.58,.045,0x2d3540);
 box(.025,0,-.01,.06,.16,.08,0x161b22);
 box(.058,0,.00,.01,.13,.055,0x38d9f5);
 for(double s:{-1.,1.}){
  box(0,s*.25,-.04,.045,.12,.045,0x151920);
  tuboMoto(0,s*.20,-.01,.01,.10,.018,0x2c333d);
  box(.01,s*.24,.10,.03,.085,.055,0x1d232b);
 }
 glPopMatrix();
 glPopMatrix();
}

void desenharMotos(){
 bool emRede=online();
 for(size_t i=0;i<motosRua.size();i++){
  const auto &m=motosRua[i];
  if(emRede&&(!m.naOrla||i%3!=0))continue;
  desenharMotoCombustao(m);
  if(m.queda>0&&campo.dentro(m.corpo,campo.moto)&&campo.visivel(m.corpo,2+m.impulso.z))
   person(m.corpo,m.f.angle(),0,m.look,0,true,nullptr,m.impulso.z,false,-1,m.semCabeca,m.capacete);
 }
 if(emRede)return;
 for(const auto &e:motosEletricas){
  desenharMotoEletrica(e);
  if(e.queda>0&&campo.dentro(e.corpo,campo.moto)&&campo.visivel(e.corpo,2+e.impulso.z))
   person(e.corpo,e.f.angle(),0,e.look,0,true,nullptr,e.impulso.z,false,-1,e.semCabeca,e.capacete);
 }
}
