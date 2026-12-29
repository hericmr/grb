// Monumentos da orla e da Zona Noroeste. Coordenadas locais em metros.
namespace monumentos {
void imigracao(bool perto){
 // Fita de aço em curvas cúbicas. O perfil é desenhado no plano XZ.
 struct Curva{P inicio,a,b,fim;};
 const Curva fita[]={
  {{-8,.97},{-3,1.18},{4,-1.2},{4.45,2.18}},
  {{4.45,2.18},{4.8,4.86},{-3.5,3.35},{-3.5,5.56}},
  {{-3.5,5.56},{-3.5,8.28},{6.55,4.65},{6.55,7.7}},
  {{6.55,7.7},{6.55,11.28},{-8.93,6.57},{-8.93,9.8}},
  {{-8.93,9.8},{-8.93,12.33},{2.95,12.4},{10.55,14.82}}
 };
 cilindroCor({},0,.09,10.4,10.4,64,0xbeb7a7);
 anelM({},.09,.12,8.32,10.42,64,0xd5cdbc);
 for(int s:{-1,1})blocoM(1.9,s*.86,.09,3.4,.64,.33,0x786b62);
 struct Corte{P a,b;double y;};
 int n=perto?36:14;
 for(int j=0;j<5;j++){
  const auto &c=fita[j];
  auto perfil=[&](double t){
   double u=1-t;
   P p=c.inicio*(u*u*u)+c.a*(3*t*u*u)+c.b*(3*t*t*u)+c.fim*(t*t*t);
   P d=(c.a-c.inicio)*(u*u)+(c.b-c.a)*(2*t*u)+(c.fim-c.b)*(t*t);
   P normal=d.right()*(1./d.len());
   double amp=.5+.5*sin(PI*t);
   double ondula=pow(sin(t*PI*2),4);
   double esp=.16+.17*amp;
   if(j==4)esp*=1-.76*t;
   double crista=(j==0||j==4?.89:.44)*ondula;
   return Corte{p+normal*(esp+crista),p-normal*(esp+.32*ondula),1.12+.38*amp};
  };
  auto vert=[](P p,double y){v({p.x,y},p.y+.18);};
  glBegin(GL_QUADS);
  for(int i=0;i<n;i++){
   Corte a=perfil(double(i)/n),b=perfil(double(i+1)/n);
   P normal=(a.a-a.b)*(1./(a.a-a.b).len());
   color(0xe03621,.81+.22*normal.y-.12*normal.x);
   vert(a.a,-a.y);vert(a.a,a.y);vert(b.a,b.y);vert(b.a,-b.y);
   color(0xc82519,.79-.22*normal.y+.12*normal.x);
   vert(a.b,-a.y);vert(b.b,-b.y);vert(b.b,b.y);vert(a.b,a.y);
   for(int s:{-1,1}){
    color(0xd9291b,s>0?1:.79);
    vert(a.a,s*a.y);vert(b.a,s*b.y);vert(b.b,s*b.y);vert(a.b,s*a.y);
   }
   if(i==0||i==n-1){
    auto q=i==0?a:b;
    color(0x9f2019);vert(q.a,-q.y);vert(q.b,-q.y);vert(q.b,q.y);vert(q.a,q.y);
   }
  }
  glEnd();
 }
}
constexpr double raio=2.85;
void maes(bool perto){
 // Silhuetas em chapa, mãos unidas em arco ao redor da entrada.
 cilindroCor({},0,.09,4.18,4.18,56,0x548454);
 cilindroCor({},.09,.11,4,4,56,0x754d3d);
 cilindroCor({},.11,.15,3.62,3.62,56,0xd9cdb8);
 for(int s:{-1,1}){
  blocoM(s*5.32,.2,.38,.58,2,.12,0x4c8863);
  for(int k:{-1,1})blocoM(s*5.32,.2+k*.74,0,.41,.15,.39,0x958171);
 }
 // Rampa suave, alinhada à abertura.
 color(0xe3d9c5);glBegin(GL_QUADS);
 v({-1,2},.16);v({1,2},.16);v({1,6},.025);v({-1,6},.025);glEnd();
 constexpr int chapa=0x48362e;
 for(int i=0;i<11;i++){
  glPushMatrix();glRotated((i-5)*30,0,0,1);glTranslated(0,-raio,.15);
  double h=(i%3==1)?1.61:1.96;
  auto recorte=[](double x0,double z0,double x1,double z1,double r,double w){
   P d=P{x1-x0,z1-z0};P n=d.right()*(1./d.len());
   P a{x0,z0},b{x1,z1},q[]={a-n*r,a+n*r,b+n*w,b-n*w};
   glBegin(GL_QUADS);
   for(int s:{-1,1}){
    color(chapa,s<0?.8:1.04);for(P t:q)v({t.x,s*.036},t.y);
   }
   color(0x79533d);
   for(int j=0;j<4;j++){
    P u=q[j],t=q[(j+1)%4];
    v({u.x,-.036},u.y);v({u.x,.036},u.y);v({t.x,.036},t.y);v({t.x,-.036},t.y);
   }
   glEnd();
  };
  recorte(0,.44*h,0,.83*h,.18,.205);
  if(i%2)recorte(0,.36*h,0,.76*h,.34,.15);
  oval(0,0,h*.916,.146,.043,.198,chapa);
  for(int s:{-1,1}){
   recorte(.134*s,0,.095*s,.52*h,.074,.097);
   recorte(.134*s,.792*h,.744*s,2.26,.093,.058);
   if(perto)for(int j=-2;j<=2;j++)recorte(.744*s,2.24,(.79+j*.032)*s,2.4-.018*abs(j),.016,.009);
  }
  glPopMatrix();
 }
 for(int i=0;i<6;i++){
  double a=(-135+60*i)*PI/180;
  P c{sin(a)*raio,-cos(a)*raio};
  // As pontas das mãos ficam no raio externo das chapas.
  P mao=c*(1./cos(PI/12));
  ramo(mao,2.38,c,2.53,.052,.042,0x405435);
  ramo(c,2.5,c,2.59,.048,.031,0x405435);
  for(int k=0;k<(perto?12:3);k++){
   P p=c+dir(2.4*k)*(.052*sqrt(k));
   oval(p.x,p.y,2.67-.014*k,.098,.09,.098,k%2?0xbe2632:0x911b2e);
  }
 }
}
void memorial(bool perto){
 // Plataforma, parapeito curvo e corrimão aberto para a baía (-Y).
 constexpr int branco=0xf7f6ed;
 blocoM(0,0,-.45,11.8,17,.55,0xd1cec4);
 cilindroCor({0,-8.5},-.45,.1,5.9,5.9,52,0xd1cec4);
 for(int s:{-1,1}){
  blocoM(5.82*s,0,.1,.16,17,.72,branco);
  ramo({5.82*s,-8.5},1.18,{5.82*s,8.5},1.18,.057,.057,branco);
  for(int i=0;i<=8;i++)ramo({5.82*s,-8.5+i*2.125},.8,{5.82*s,-8.5+i*2.125},1.18,.042,.042,branco);
 }
 for(int i=0;i<36;i++){
  P a=P{0,-8.5}+dir(PI+i*PI/36)*5.82,b=P{0,-8.5}+dir(PI+(i+1)*PI/36)*5.82;
  color(branco,.88);quad(a,b,.1,.74);
  ramo(a,1.18,b,1.18,.058,.058,branco);
  if(i%3==0)ramo(a,.73,a,1.18,.043,.043,branco);
 }
 // Guarda-corpo do acesso e canteiros junto à cobertura.
 for(int s:{-1,1}){
  blocoM(4.44*s,8.64,.1,2.9,.26,.95,branco);
  blocoM(3.04*s,9.97,.04,.19,2.9,.84,branco);
  ramo({3.04*s,8.55},1.16,{3.04*s,11.4},1.16,.045,.045,branco);
  for(int i=0;i<4;i++)ramo({3.04*s,8.55+i*.95},.87,{3.04*s,8.55+i*.95},1.16,.04,.04,branco);
  for(int i=0;i<16;i++){
   double y=-8+i*1.05;
   oval(s*6.67,y,.25,.79,.76,.5+.1*sin(i),i%2?0x617f42:0x476734);
  }
 }
 // Casca branca, com duas abas curvas que se encontram em uma aresta.
 int n=perto?34:14;
 for(int s:{-1,1}){
  auto ponto=[&](double u,double t,double camada){
   double y=8.5-17*t;
   double x=5.38*(1-u*u)-camada*(1-u);
   double h=5.1+2.5*t+.58*cos(t*PI*2);
   double z=h*(1.28*u-.28*u*u)-camada*u;
   return esculturas::Secao{z,s*x,y-2.25*t*u,0,0};
  };
  auto emitir=[](esculturas::Secao p){v({p.x,p.y},p.z);};
  glBegin(GL_QUADS);
  for(int i=0;i<n;i++)for(int j=0;j<n;j++){
   double u=double(i)/n,vv=double(i+1)/n,t=double(j)/n,w=double(j+1)/n;
   for(double camada:{0.,.22}){
    color(branco,(camada?.68:.86)+.12*u+.038*s);
    emitir(ponto(u,t,camada));emitir(ponto(vv,t,camada));emitir(ponto(vv,w,camada));emitir(ponto(u,w,camada));
   }
   if(j==0||j==n-1){
    double f=j==0?0:1;color(branco);
    emitir(ponto(u,f,0));emitir(ponto(vv,f,0));emitir(ponto(vv,f,.22));emitir(ponto(u,f,.22));
   }
  }
  glEnd();
 }
}
}
