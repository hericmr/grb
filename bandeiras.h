// Eixos locais paralelos à praça. Y positivo aponta para a praia.
namespace bandeiras {
constexpr P centro{725.55,4315.41},bonde{-22.4,-4.6};
constexpr double rumo=.307,rumoBonde=.81;
const P eixo=dir(rumo),trilho=dir(rumoBonde);
P local(P p){P d=p-centro;return {d.dot(eixo),d.dot(eixo.right())};}
P mundo(P p){return centro+eixo*p.x+eixo.right()*p.y;}
// O passeio branco e os 27 mastros seguem o mesmo arco na face voltada à praia.
constexpr P centroArco{0,0};
constexpr double raioArco=22.6,meioArco=.88;
P arco(double i,double deslocamento=0){
 return centroArco+dir(PI/2+(13-i)*meioArco/13)*(raioArco+deslocamento);
}
const array<P,27> mastros=[](){
 array<P,27> pontos;
 for(int i=0;i<27;i++)pontos[i]=arco(i);
 return pontos;
}();
P mastro(int i){return mastros[i];}
bool passeioArco(P q){
 P d=q-centroArco;
 return d.y>12 && abs(d.x)<d.y*1.30 && abs(d.len()-raioArco)<1.35;
}
void baseBandeiras(){
 for(int lado:{-1,1}){
  color(0xede0c6);glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=108;i++){
   P p=arco(i*.25-.5,lado*1.35);v(p,-.18);v(p,.105);
  }
  glEnd();glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=108;i++)for(double r:{1.35,1.19})v(arco(i*.25-.5,lado*r),.105);
  glEnd();
 }
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,lajotaTex);
 color(0xfffaf1);glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=108;i++)for(double r:{-1.19,1.19}){
  P p=arco(i*.25-.5,r);glTexCoord2d(p.x/5,p.y/5);v(p,.098);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
// Coqueiral na areia, com clareiras e fileiras desencontradas como na vista aérea.
struct Coqueiro {P p;double altura,giro,inclinacao;};
const vector<Coqueiro> coqueiros=[](){
 vector<Coqueiro> plantas;
 mt19937 rng(72555);
 auto sorte=[&](){return double(rng()%10000)/10000;};
 for(int fila=0;fila<3;fila++)for(int j=0;j<15;j++){
  if((fila==0&&(j==4||j==12))||(fila==2&&(j==0||j==13||j==14)))continue;
  double x=-51+j*6.05+fila*2.35+2.6*(sorte()-.5);
  double y=34.5+fila*5.8+3.4*(sorte()-.5)+1.4*sin(j*.8);
  plantas.push_back({mundo({x,y}),5.9+4.5*sorte(),360*sorte(),3+9*sorte()});
 }
 return plantas;
}();
bool tronco(P p,double r){
 if(abs(p.x-centro.x)>75+r||abs(p.y-centro.y)>65+r)return false;
 P q=local(p);
 if(q.y<29-r||q.y>51+r||q.x<-54-r||q.x>39+r)return false;
 for(auto &c:coqueiros)if((c.p-p).len()<.26+r)return true;
 return false;
}
void coqueiral(P olho){
 if((olho-centro).len()>235)return;
 for(auto &c:coqueiros){
  double d=(olho-c.p).len();
  if(d>180||!campo.visivel(c.p,9,5))continue;
  double z=relevo::altura(c.p)+terreno::alturaSolo(c.p);
  glPushMatrix();glTranslated(c.p.x,c.p.y,z-.13);glRotated(c.giro,0,0,1);
  glRotated(c.inclinacao,0,1,0);
  double largura=.68+c.altura*.024;
  glScaled(largura,largura,c.altura/11.);
  glCallList(flora::palma[d<41?0:d<112?1:2]);
  if(d<28)for(int j=0;j<6;j++){
   P coco=P{.29,.19}+dir(j*PI/3)*.34;
   cylinder(coco,10.57,10.92,.13,.18,j%2?0x687530:0x918234,7);
  }
  glPopMatrix();
 }
}
bool piso(P p){
 P q=local(p);
 return (abs(q.x)<=17.6&&q.y>=-10.4&&q.y<=raioArco&&(q.y<12||q.len()<raioArco))||passeioArco(q);
}
bool semArvore(P p){
 P q=local(p);
 return piso(p)||(q-bonde).len()<6.4||(q.y>7&&abs((q-centroArco).len()-raioArco)<4.4);
}
bool colisao(P p,double r){
 if(tronco(p,r))return true;
 if(abs(p.x-centro.x)>34+r||abs(p.y-centro.y)>34+r)return false;
 P q=local(p),d=q-bonde;
 if(abs(d.dot(trilho))<5.18+r&&abs(d.dot(trilho.right()))<1.26+r)return true;
 if(hypot(max(0.,abs(q.x)-4.3),max(0.,abs(q.y)-4.3))<4.05+r)return true;
 if(q.y>10-r&&abs((q-centroArco).len()-raioArco)<.2+r)
  for(P m:mastros)if((q-m).len()<.17+r)return true;
 return false;
}
void chao(){
 // Miolo rosado e borda clara da praça.
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,mosaic);
 auto pedra=[](P a,double z){glTexCoord2d(a.x/3.8,a.y/3.8);v(a,z);};
 auto placa=[&](P p,double l,double h,int c,double z){
  color(c);glBegin(GL_QUADS);
  for(P a:{P{-l,-h},P{l,-h},P{l,h},P{-l,h}})pedra(p+a,z);
  glEnd();
 };
 color(0xffe4df);glBegin(GL_QUAD_STRIP);
 for(int i=-44;i<=44;i++){
  double x=i*.4;
  pedra({x,-10.4},.05);pedra({x,sqrt(raioArco*raioArco-x*x)},.05);
 }
 glEnd();
 placa({0,4.05},14.05,10.35,0xffeee4,.054);
 placa({0,4.05},13.89,10.19,0xffe0d9,.058);
 // Ligação entre o passeio e os estribos do bonde.
 placa({-20.1,-4.3},2.5,3.8,0xfce3d6,.05);
 // O desenho continua nas entradas laterais com a projeção mundial da orla.
 glBindTexture(GL_TEXTURE_2D,calcada::textura);color(0xffffff);
 auto passeio=[](P p){calcada::coordenadas(mundo(p));v(p,.066);};
 glBegin(GL_QUADS);
 for(int i=-44;i<44;i++){
  double x=i*.4,y=(i+1)*.4;
  double inicio=i< -35||i>=35?-10.4:14.4;
  auto fim=[](double u){return sqrt(raioArco*raioArco-u*u);};
  passeio({x,inicio});passeio({y,inicio});passeio({y,fim(y)});passeio({x,fim(x)});
 }
 glEnd();
 glDisable(GL_TEXTURE_2D);
}
constexpr int pedra=0xfff2d6;
void fonte(){
 vector<P> jardim,bacia;
 // Cada quadrante repete os ressaltos do levantamento da lâmina de água.
 for(int i=0;i<4;i++){
  P f=dir(i*PI/2),l=f.right();
  for(int j=0;j<=12;j++){
   double a=j*PI/24;
   jardim.push_back(f*(4.3+4.05*cos(a))+l*(4.3+4.05*sin(a)));
  }
  for(P p:{P{7.62,3.74},P{6.34,3.74},P{6.34,4.88},P{6.02,5.78},P{5.56,6.18},P{4.78,6.34},P{3.74,6.34},P{3.74,7.62}})
   bacia.push_back(f*p.x+l*p.y);
 }
 auto patamar=[](const vector<P>&b,double escala,double z,double h,int c){
  for(size_t i=0;i<b.size();i++){
   P a=b[i]*escala,d=b[(i+1)%b.size()]*escala;
   color(c,.78+.12*dir((d-a).angle()).x);quad(a,d,z,h);
  }
  color(c);glBegin(GL_TRIANGLE_FAN);v({},h);
  for(P p:b)v(p*escala,h);
  v(b.front()*escala,h);glEnd();
 };
 patamar(jardim,1,0,.22,pedra);
 patamar(jardim,.974,.22,.23,0x748043);
 patamar(bacia,1.045,.23,.34,0xd3c7aa);
 patamar(bacia,1,.34,.55,pedra);
 patamar(bacia,.957,.55,.56,0xb1ddd1);
 for(int i=0;i<4;i++){
  P f=dir(i*PI/2);
  for(int j=0;j<=9;j++){
   P p=(f+f.right())*4.3+dir(i*PI/2+.17+j*.137)*3.25;
   cylinder(p,.23,.65+.05*sin(j*5),.61,.48,j%2?0x859547:0x768437,9);
  }
 }
 cylinder({},.56,.82,1.68,1.68,pedra,8);
 cylinder({},.82,1.08,1.46,1.17,0xd5cbb1,8);
 cylinder({},1.08,2.72,.82,.58,pedra,12);
 cylinder({},2.72,3.21,.62,1.44,0xe7dbc1,16);
 cylinder({},3.21,3.34,1.52,1.52,pedra,16);
 cylinder({},3.34,3.35,1.38,1.38,0x81bfb8,16);
}
void carroEletrico(){
 glPushMatrix();glTranslated(bonde.x,bonde.y,0);glRotated(rumoBonde*180/PI,0,0,1);
 constexpr int verde=0x135044,ouro=0xe7bd70,vidro=0x314f51,madeira=0x985a32;
 box(0,0,0,11.7,3.42,.07,0xa99986);
 for(int i=-9;i<=9;i++)box(i*.59,0,.07,.19,2.1,.07,0x604739);
 for(int s:{-1,1}){
  box(0,s*.72,.14,11.45,.08,.08,0x8c9390);
  for(double x:{-2.95,-1.95,1.95,2.95}){
   ramo({x,s*.59},.55,{x,s*.85},.55,.355,.355,0x262824,16);
   ramo({x,s*.85},.55,{x,s*.9},.55,.14,.14,0x777265,12);
  }
 }
 box(0,0,.55,9.75,1.7,.38,0x252d26);
 box(0,0,.9,10,2.42,.14,madeira);
 box(0,0,1.04,7.15,2.4,.98,verde);
 box(0,0,2.02,7.15,2.22,1.2,vidro);
 for(int s:{-1,1}){
  for(double z:{1.14,1.92})box(0,1.212*s,z,7.14,.04,.044,ouro);
  box(0,1.19*s,2,7.24,.15,.1,madeira);
  for(int i=-4;i<=4;i++)box(i*.88,s*1.16,2.1,.088,.115,1.13,madeira);
  for(int i=-3;i<=3;i++)box(i*.88,s*1.215,1.23,.03,.03,.6,0x296654);
  box(0,s*1.18,3.06,7.16,.09,.15,madeira);
  for(int t:{-1,1}){
   for(int j=0;j<3;j++)box(s*4.15,t*(1.41-.14*j),.41+j*.18,1.05,.27,.085,madeira);
   cylinder({s*4.72,t*1.1},1.04,3.28,.047,.047,ouro,8);
   cylinder({s*3.58,t*1.1},1.04,3.28,.045,.045,ouro,8);
  }
  box(4.94*s,0,1,.18,2.32,1.03,verde);
  box(5.04*s,0,1.9,.06,2.32,.065,ouro);
  box(4.94*s,0,2.03,.12,2.27,1.18,vidro);
  for(int j=-1;j<=1;j++)box(5.02*s,j*.76,2.06,.055,.68,1,0x537271);
  for(int j:{-3,-1,1,3})box(s*5.04,j*.38,2,.08,.065,1.22,verde);
  box(5.05*s,0,.8,.19,2.32,.22,0x252924);
  ramo({s*5.03,0},1.54,{s*5.17,0},1.54,.21,.2,ouro,16);
  glPushMatrix();glTranslated(s*5.17,0,1.54);glRotated(90*s,0,1,0);
  cylinder({},0,.02,.15,.15,0xfff1bf,16);glPopMatrix();
 }
 box(0,0,3.18,10.48,2.62,.16,verde);
 for(int j=-6;j<=6;j++)box(0,j*.198,3.34,10.35,.202,.24-.0058*j*j,0x28665a);
 box(0,0,3.58,7.45,1.52,.22,0x193d35);
 box(0,0,3.8,7.7,1.68,.11,0x2c675b);
 for(int j=-6;j<=6;j++)box(j*.55,0,3.91,.036,1.62,.028,0x23564a);
 glPopMatrix();
}
}
