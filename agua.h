#include "muretas.h"
GLuint granite,sediment,pedraTalude,concretoTalude;
void canalMask(P pos){
 // Recorta apenas o chão. As travessias continuam na cota zero.
 glEnable(GL_STENCIL_TEST);glStencilMask(1);glClear(GL_STENCIL_BUFFER_BIT);
 glStencilFunc(GL_ALWAYS,1,255);glStencilOp(GL_KEEP,GL_KEEP,GL_REPLACE);
 glDepthMask(GL_FALSE);glColorMask(0,0,0,0);
 glBegin(GL_QUADS);
 for(auto &c:canals)if(c.distance(pos)<315){
  P r=c.r*bank;
  // Nas emendas os recortes se sobrepõem, para não sobrar um fio de chão sobre a água.
  P ini=c.a-c.f*(c.first?0:.06),fim=c.b+c.f*(c.last?0:.06);
  if(!c.foz()){v(ini-r,0);v(ini+r,0);v(fim+r,0);v(fim-r,0);continue;}
  // Na praia o recorte acompanha a descida da areia até a foz.
  static map<const Canal*,array<double,33>> perfis;
  // Enquanto a areia não carregou, a cota da foz vem zerada e o recorte cobriria o mar. Refaz até ela chegar.
  auto [it,novo]=perfis.try_emplace(&c);
  if(novo||it->second[32]>-1)for(int i=0;i<=32;i++){
   P p=c.a+(c.b-c.a)*(i/32.);
   it->second[i]=min(0.,max(terreno::alturaSolo(p),terreno::cotaMar))+.02;
  }
  for(int i=0;i<32;i++){
   P p=ini+(c.b-ini)*(i/32.),q=ini+(c.b-ini)*((i+1)/32.);double z=it->second[i],w=it->second[i+1];
   v(p-r,z);v(p+r,z);v(q+r,w);v(q-r,w);
  }
 }
 glEnd();glColorMask(1,1,1,1);glDepthMask(GL_TRUE);
 glStencilMask(4);glStencilFunc(GL_EQUAL,4,1);glStencilOp(GL_KEEP,GL_KEEP,GL_REPLACE);
}
// O mapa das copas marca o centro delas, que em Santos fica sobre a água. O tronco nasce na calçada ao lado.
void arborizarMargens(){
 const double tronco=bank+larguraMargem+.62;
 vector<Shape> mudas;
 for(auto &item:city){
  auto &lista=item.second.trees;
  for(size_t i=0;i<lista.size();i++){
   P p=lista[i].pts[0];const Canal *c=nullptr;
   for(auto &k:canals)if(k.distance(p)<bank+larguraMargem+.35&&(!c||k.distance(p)<c->distance(p)))c=&k;
   if(!c||c->jardim()||c->areia()||arvoresFixas.count({p.x,p.y}))continue;
   double x=(p-c->a).dot(c->f),y=(p-c->a).dot(c->r);
   // As pontas ficam livres para as pontes e o meio do vão para a vista do canal.
   if(x<3||x>c->length-3||abs(x-c->length*.5)<3)continue;
   double lado=abs(y)>.4?(y>0?1:-1):int(p.x*10)%2?1:-1;
   for(double s:{lado,-lado}){
    P q=c->a+c->f*x+c->r*(s*tronco);bool livre=!canalCollision(q,.35);
    for(auto &r:roads)for(size_t j=1;livre&&j<r.pts.size();j++)
     if((closest(q,r.pts[j-1],r.pts[j])-q).len()<r.h*.5+.45)livre=false;
    for(auto &r:ciclovias)for(size_t j=1;livre&&j<r.pts.size();j++)
     if((closest(q,r.pts[j-1],r.pts[j])-q).len()<r.h*.5+.45)livre=false;
    for(auto &m:mudas)if((m.pts[0]-q).len()<5)livre=false;
    if(!livre)continue;
    Shape m=lista[i];m.pts[0]=q;mudas.push_back(m);
    lista.erase(lista.begin()+i--);break;
   }
  }
 }
 for(auto &m:mudas)city[{int(m.pts[0].x/64),int(m.pts[0].y/64)}].trees.push_back(m);
}
// Paredes, borda e corrimão em coordenadas locais. Não mudam, então cada vão é compilado uma vez.
void talude(const Canal &c){
 struct Ponto{double y,z,v;};
 double L=c.length,quebra=.50,agua=.76;
 bool ferro=corrimao(c),praia=c.jardim()||c.areia();
 // Meia seção, da borda ao fundo. A posição na textura acompanha a quebra e a linha da água.
 vector<Ponto> perfil=ferro?vector<Ponto>{{3.44,-.50,.04},{2.42,-1.20,quebra},{meiaAgua,level,agua},{1.30,bed,1}}:
  praia?vector<Ponto>{{3.40,-.62,.04},{2.44,-1.26,quebra},{meiaAgua,level,agua},{1.30,bed,1}}:
  vector<Ponto>{{3.46,-.10,0},{2.32,-1.13,quebra},{meiaAgua,level,agua},{1.30,bed,1}};
 double inicio=c.first?-1.7:0,fim=L+(c.last&&!c.foz()?1.7:0);
 // Nas emendas as paredes se sobrepõem um pouco, para não abrir uma fresta na mudança de direção.
 double de=c.first?0:-.07,ate=c.last?L:L+.07;
 glEnable(GL_TEXTURE_2D);
 // Faixa vertical no alto: pedra aparente junto à praia, concreto nos canais 4 e 5.
 glBindTexture(GL_TEXTURE_2D,praia?granite:concretoTalude);glBegin(GL_QUADS);
 if(ferro||praia)for(int s:{-1,1}){
  color(praia?0xd8cfba:0xc9c6ba,s>0?1:.80);
  double y=perfil[0].y,z=perfil[0].z,t=praia?.30:.20,k=praia?4.:12.;
  glTexCoord2d(0,0);glVertex3d(de,s*bank,.02);glTexCoord2d(L/k,0);glVertex3d(ate,s*bank,.02);
  glTexCoord2d(L/k,t);glVertex3d(ate,s*y,z);glTexCoord2d(0,t);glVertex3d(de,s*y,z);
 }
 glEnd();
 glBindTexture(GL_TEXTURE_2D,ferro||praia?concretoTalude:pedraTalude);glBegin(GL_QUADS);
 double giro=(c.id*37%12)/12.;
 for(int s:{-1,1})for(size_t i=1;i<perfil.size();i++){
  auto &p=perfil[i-1],&q=perfil[i];
  double luz=(s>0?1.12:.90)*(i==1?1:.93);
  auto trecho=[&](double x,double X,double l,double m){
   auto ponto=[&](double x,const Ponto &p,double l){color(0xffffff,l);glTexCoord2d(x/12+giro,p.v);glVertex3d(x,s*p.y,p.z);};
   ponto(x,p,l);ponto(X,p,m);ponto(X,q,m);ponto(x,q,l);
  };
  // O talude segue por baixo da ponte e some na sombra.
  if(inicio<0)trecho(inicio,0,.10,luz*.62);
  trecho(de,ate,luz,luz);
  if(fim>L)trecho(L,fim,luz*.62,.10);
 }
 glEnd();glBindTexture(GL_TEXTURE_2D,sediment);glBegin(GL_QUADS);
 color(0x7f8468);glTexCoord2d(0,0);v({min(inicio,de),-1.31},bed);glTexCoord2d(L/6,0);v({max(fim,ate),-1.31},bed);
 glTexCoord2d(L/6,.5);v({max(fim,ate),1.31},bed);glTexCoord2d(0,.5);v({min(inicio,de),1.31},bed);
 glEnd();glDisable(GL_TEXTURE_2D);
 for(int s:{-1,1}){
  // O rodapé enterrado cobre o desnível da areia e do asfalto.
  if(c.jardim()){box(L/2,s*(bank+.12),-.26,L,.36,.26,0xbdbcb5);continue;}
  double meio=s*(bank+larguraMargem/2);
  if(ferro){
   box(L/2,meio,-.26,L,larguraMargem,.42,0xa5a297);
   int tinta=c.num==4?0x2f5488:0x2f6a45,n=max(1,int(round((L-.4)/1.9)));
   for(double z:{.52,.80,1.06})box(L/2,meio,z,L-.3,.045,.045,tinta);
   for(int i=0;i<=n;i++){
    double x=.2+(L-.4)*i/n;
    box(x,meio,.16,.09,.09,.94,tinta);box(x,meio,1.10,.13,.13,.09,tinta);
   }
   continue;
  }
  // Na foz a mureta é de granito e desce até o fundo, porque a areia fica mais baixa que a rua.
  double pe=c.foz()?terreno::cotaMar-.6:-.26;
  box(L/2,meio,pe,L,larguraMargem,alturaMargem-pe,c.areia()?0xb3aea1:0xf6f4ec);
  if(c.areia())continue;
  // Face interna caiada, até o começo da pedra.
  color(0xe4e2d8,s>0?1:.82);quad({0,s*(bank-.012)},{L,s*(bank-.012)},-.11,.05);
 }
 // Viga da ponte e vão escuro nas duas pontas.
 for(int end:{0,1})if(end?(c.last&&!c.foz()):c.first){
  double x=end?L:0,fundo=end?fim:inicio,topo=(usarPng?0.:terreno::cotaRua)+.008;
  color(0x0b100e);quad({fundo,-bank},{fundo,bank},bed,-.42);
  color(0x9a988e);quad({x,-bank},{x,bank},-.50,-.42);
  color(0xdedcd2);quad({x,-bank},{x,bank},-.42,topo);
 }
 if(c.jardim()){
  // Comporta de ferro junto ao calçadão. Abre quando chove forte.
  double x=L-.42;
  for(int s:{-1,1})box(x,s*2.05,bed,.20,.18,2.05-bed,0x3b4441);
  box(x,0,1.87,.30,4.4,.24,0x3b4441);box(x,0,2.11,.46,.70,.38,0x2d6146);
  box(x,0,-1.02,.09,3.95,.95,0x4a514b);
  for(double z:{-.98,-.56,-.14})box(x,0,z,.17,3.95,.09,0x343b38);
  for(int s:{-1,1})box(x,s*.55,-.1,.06,.06,1.98,0x69706c);
 }
}
void walls(const Canal &c,P eye){
 static map<const Canal*,GLuint> prontos;
 GLuint &lista=prontos[&c];
 if(!lista){
  lista=glGenLists(1);
  if(!pedraTalude){pedraTalude=material("talude",true);concretoTalude=material("talude-concreto",true);}
  glNewList(lista,GL_COMPILE);talude(c);glEndList();
 }
 glCallList(lista);
 P d=eye-c.a;double L=c.length;
 if(c.jardim())for(int s:{-1,1})muretas::trecho(L,s*(bank+.12),d.dot(c.f),d.dot(c.r));
 for(int end:{0,1})if(end?(c.last&&!c.foz()):c.first){
  double x=end?L:0;
  glPushMatrix();glTranslated(x,0,0);glRotated(90,0,0,1);glTranslated(-3.57,0,0);
  muretas::trecho(7.14,0,d.dot(c.r)+3.57,x-d.dot(c.f));glPopMatrix();
 }
}
void tilapia(double x,double y,double z,double heading,double t,double size){
 glPushMatrix();glTranslated(x,y,z);glRotated(heading*180/PI,0,0,1);glScaled(size,size,size);
 // Corpo elíptico comprimido nas laterais e cauda articulada.
 auto bend=[&](double u){return .064*u*u*sin(8*t-4*u);};
 for(int j=0;j<12;j++){
  glBegin(GL_QUAD_STRIP);
  for(int k=0;k<=10;k++)for(int l:{j,j+1}){
   double u=l/12.,a=k*PI/5,rad=sqrt(max(0.,1-pow(2*u-1,2)))*(1.12-.4*u);
   double light=.98-.65*cos(a)+.12*sin(a);
   color(l%2&&l>3?0x192926:0x727960,light);
   glVertex3d(.32-.57*u,.099*rad*sin(a)+bend(u),.135*rad*cos(a));
  }glEnd();
 }
 color(0x152824);glBegin(GL_TRIANGLES);
 glVertex3d(-.17,bend(.86),0);glVertex3d(-.40,bend(1.34)+.068,.119);glVertex3d(-.40,bend(1.34)-.068,-.12);
 glVertex3d(.165,0,.093);glVertex3d(-.13,bend(.78),.169);glVertex3d(-.16,bend(.82),.04);
 for(int s:{-1,1}){
  glVertex3d(.105,s*.047,.03);glVertex3d(-.088,s*(.127+.027*sin(t*6)),.017);glVertex3d(0,s*.048,-.07);
 }glEnd();
 for(int s:{-1,1}){
  cylinder({.208,.047*s},.047,.069,.021,.019,0xd7b566,7);
  cylinder({.208,.047*s},.07,.074,.014,.014,0x0f1618,7);
 }
 glPopMatrix();
}
#ifdef SANTOS_WEB
#include "wasm/agua_gl.h"
#endif
void stream(const Canal &c,P eye,double clock){
 double L=c.length,at=clamp((eye-c.a).dot(c.f),0.,L);
 if(c.distance(eye)<30){
  int groups=1+2*int(L/16);
  for(int j=0;j<groups;j++){
   double center=L*(j+.5)/groups;if(abs(center-at)>21)continue;
   for(int k=0;k<6;k++){
    double phase=clock*.28+j*2.1+k*.64+c.id;
    double radius=min(2.15,L*.27)*(.65+.067*k);
    double x=center+radius*cos(phase),y=.78*sin(phase)+.40*sin(k*4+j);
    double a=atan2(.78*cos(phase),-radius*sin(phase));
    glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
    glColor4d(.025,.085,.07,.43);glBegin(GL_POLYGON);
    P f=dir(a);
    for(int m=0;m<14;m++){P b=dir(2*PI*m/14);v(P{x+.29,y+.18}+f*(b.x*.31)+f.right()*(b.y*.105),bed+.014);}
    glEnd();glDisable(GL_BLEND);
#ifdef SANTOS_WEB
    canal_gl::nadar(x,y,level-.28-.13*(1+sin(k+clock*.7)),a,clock+k,.68+.072*k);continue;
#endif
    tilapia(x,y,level-.28-.13*(1+sin(k+clock*.7)),a,clock+k,.68+.072*k);
   }
  }
 }
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 glDepthMask(GL_FALSE);
 P olho{(eye-c.a).dot(c.f),(eye-c.a).dot(c.r)};
#ifdef SANTOS_WEB
 canal_gl::superficie(c,olho,at,c.distance(eye)<34,clock);glDepthMask(GL_TRUE);glDisable(GL_BLEND);
#else
 // A superfície sobe até a cota do mar, sem um degrau vertical na saída.
 auto mistura=[&](double x){return c.pertoDoMar(x);};
 auto nivel=[&](double t){return level+(terreno::cotaMar-level)*t;};
 auto wave=[&](double x,double y){
  double a=sin(x*4+y*7+clock*2),b=sin(y*12-x*2-clock*1.6),d=sin(x*11+y*3+clock);
  double w=.46*a+.32*b+.22*d;
  double light=.84+.13*w-.32*pow(abs(y)/meiaAgua,4)+.08*sin(x*.7);
  double shine=pow(max(0.,.55+.42*w),7);
  double t=mistura(x);
  // Água rasa, escura e parada: de longe espelha o céu, de cima deixa ver o fundo.
  double longe=hypot(x-olho.x,y-olho.y),espelho=.62*pow(longe/hypot(longe,4.2),5);
  double brilho=shine*(.07+.93*t);
  auto tom=[&](double canal,double mar,double ceu){canal*=light;canal+=(ceu*(.94+.10*w)-canal)*espelho;return canal+(mar*light-canal)*t+brilho;};
  glColor4d(tom(.13,.14,.56),tom(.20,.52,.66),tom(.15,.60,.68),.56+.05*w+.35*max(t,espelho));
  glVertex3d(x,y*(1.+.9*t),nivel(t)+.018*w*(1.-t));

 };
 bool nearby=c.distance(eye)<34;
 for(double x=0;x<L;){
  double step=nearby&&abs(x-at)<22?.16:1.25;
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=18;i++){double y=(meiaAgua+.02)*(i/9.-1);wave(x,y);wave(min(x+step,L),y);}
  glEnd();x+=step;
 }
 glBegin(GL_QUADS);
 for(int i=int(max(0.,at-29)*21);i<min(at+29,L)*21;i++){
  double x=(i+.5)/21.,y=1.62*sin(i*i*.00341+i*2.8)+.08*sin(clock+i);
  double a=.5+.5*sin(i*43.33+clock*2+y);double l=.018+.15*a;
  glColor4d(.81,.90,.86,.008+.15*pow(a,5));
  double z=nivel(mistura(x))+.041;
  v({x,y},z);v({x+.012,y-.006},z);v({x+.018+.056*sin(i),y+l},z);v({x+.011+.056*sin(i),y+l},z);
 }glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
#endif
}
void renderCanals(P eye,double clock,const Canal *adiado){
 for(int pass:{0,1})for(auto &c:canals)if(c.distance(eye)<300){
  glPushMatrix();glTranslated(c.a.x,c.a.y,0);glRotated(c.f.angle()*180/PI,0,0,1);
  if(pass==0)walls(c,eye);else if(&c!=adiado)stream(c,eye,clock);glPopMatrix();
 }
}
