// Superfícies com seções arredondadas para a carroceria e os volumes do personagem.
struct Ring{double x,l,w,z;int c;double light;};
void surface(initializer_list<Ring> rings,double exponent,int steps=40){
 auto point=[&](Ring r,double a){
  auto curve=[&](double t){return copysign(pow(abs(t),exponent),t);};
  color(r.c,r.light*(.92+.08*cos(a*2)-.12*sin(a)));
  glVertex3d(r.x+r.l*curve(cos(a)),r.w*curve(sin(a)),r.z);
 };
 for(auto it=rings.begin()+1;it!=rings.end();it++){
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=steps;i++){point(*(it-1),i*PI*2/steps);point(*it,i*PI*2/steps);}glEnd();
 }
 glBegin(GL_POLYGON);for(int i=0;i<steps;i++)point(*prev(rings.end()),i*PI*2/steps);glEnd();
}
#include "mecanica/viatura.h"
#include "mecanica/armas.h"
#include "mecanica/tipos_veiculo.h"
namespace gol {
// Duas versões da mesma malha, geradas por reduzir_gol.py.
void desenhar(double distancia){
 static tatica::Malha<2> modelo3d("volkswagen-gol");
 glCallList(modelo3d.partes[distancia>26].lista);
}
}
namespace celta {
void desenhar(){
static tatica::Malha<1> modelo3d("celta");
auto &p=modelo3d.partes[0];
glPushMatrix();glTranslated(p.x,p.y,p.z);glCallList(p.lista);glPopMatrix();
}
}
namespace frota {
// Cada modelo se lee en su primer uso: parte 0 de cerca y parte 1 de lejos.
void desenhar(int i,double distancia){
 static unique_ptr<tatica::Malha<2>> malhas[total];
 auto &m=malhas[i];if(!m)m=make_unique<tatica::Malha<2>>(string("frota-")+fichas[i].arquivo,fichas[i].textura);
 glCallList(m->partes[distancia>26].lista);
}
}
namespace caminhao {
// Cabine avançada, baú e faixa. Uma lista pronta por cor.
void bloco(double x,double y,double z,double l,double w,double h,int c){box(x,y,z-h/2,l,w,h,c);} // z no centro
void desenhar(int i,bool freio){
 static GLuint listas[total]{};
 if(!listas[i]){
  static constexpr int cabines[]={0xf2f1ec,0x2f5f9a,0xb8372e,0xe0b030},baus[]={0xe9e8e2,0xf4f3ee,0xd9dcdd,0xf0eee6},faixas[]={0x2f8f5a,0xe08a2a,0x35404a,0x2a6fa8};
  int c=cabines[i],b=baus[i],f=faixas[i];
  listas[i]=glGenLists(1);glNewList(listas[i],GL_COMPILE);
  bloco(-.02,0,.50,4.3,.80,.20,0x23262a);                       // longarinas
  bloco(-.72,0,1.72,3.06,1.90,2.00,b);bloco(-.72,0,2.73,3.10,1.94,.05,0xb9bdbe);bloco(-.72,0,.70,3.10,1.94,.06,0x5a5f63);
  for(int s:{-1,1}){bloco(-.72,s*.955,1.45,3.0,.012,.34,f);bloco(-.72,s*.955,1.72,3.0,.012,.06,f);}
  bloco(-2.262,0,1.70,.012,.03,1.9,0x8d9294);for(int s:{-1,1})bloco(-2.264,s*.30,1.45,.02,.04,.5,0x6c7174); // portas do baú
  bloco(1.55,0,.92,1.26,1.76,.84,c);bloco(1.50,0,1.62,1.12,1.68,.60,c);bloco(1.46,0,1.95,1.02,1.62,.08,c); // cabine
  bloco(2.068,0,1.62,.02,1.46,.50,0x26343f);for(int s:{-1,1})bloco(1.56,s*.846,1.62,.66,.014,.46,0x26343f);
  bloco(2.19,0,.98,.02,1.0,.16,0x2a2d31);bloco(2.20,0,.56,.10,1.78,.22,0x3a3d41);
  for(int s:{-1,1}){bloco(2.186,s*.70,.84,.03,.28,.18,0xfff8df);bloco(1.98,s*.98,1.55,.06,.16,.34,0x1f2225);bloco(1.38,s*.9,.62,.98,.10,.34,c);}
  // Quem dirige, com o braço no volante.
  bloco(1.572,-.36,1.60,1.02,.20,.24,0xa06a48);bloco(1.572,-.36,1.42,1.02,.40,.14,0x3c5f86);
  glEndList();
 }
 glCallList(listas[i]);
 for(int s:{-1,1})bloco(-2.28,s*.80,.62,.03,.20,.14,freio?0xffb793:0xc01c28);
}
}
// Ocupantes do trânsito vistos pelo vidro. Zero deixa o carro como sempre.
int ocupantes=0;
void silhuetas(int n){
 // Um busto escuro rente ao vidro. O carro comum tem vidros opacos, sem banco nem interior.
 static constexpr int peles[]={0x8a5c42,0x5f3d2c,0xa87a5c,0x744c36},roupas[]={0x7a4640,0x3f5f7a,0x5c6a4a,0x8a7a52,0x5a4a6a};
 auto busto=[&](auto ponto,int k){
  color(roupas[(n/7+k)%5],.8);glBegin(GL_POLYGON);for(auto [y,z]:{pair{-.17,.0},pair{.17,.0},pair{.15,.10},pair{.06,.15},pair{-.06,.15},pair{-.15,.10}})ponto(y,z);glEnd();
  color(peles[(n/3+k)%4],.85);glBegin(GL_POLYGON);for(int i=0;i<8;i++)ponto(.075*cos(i*PI/4),.225+.095*sin(i*PI/4));glEnd();
 };
 int gente=1+(n%5<2)+(n%7==0)*2;
 for(int k=0;k<gente;k++){
  double y=k%2?-.33:.33,x=k<2?.12:-.72;
  // Vidro de trás e para-brisa são inclinados; os laterais, quase em pé.
  busto([&](double a,double z){glVertex3d(-1.90+(z)*1.72,y+a,1.0+z);},k);
  if(k<2)busto([&](double a,double z){glVertex3d(1.48-z*1.50,y+a,1.0+z);},k);
  double s=k%2?-1:1;busto([&](double a,double z){glVertex3d(x+a,s*(.893-z*.30),.99+z);},k);
 }
}
void car(P p,double a,int c,double spin,bool brake=false,const fisica::Estado* corpo=nullptr,double porta=0,int seta=0,double luz=-1){
 if(!campo.dentro(p,campo.carro)||!campo.visivel(p,3.6))return;
 glPushMatrix();relevo::apoiar(p,a);
 if(corpo){
  glTranslated(0,0,.71+corpo->altura);
  glRotated(corpo->arfagem*180/PI,0,1,0);glRotated(corpo->rolagem*180/PI,1,0,0);
  glTranslated(0,0,-.71);
 }
 if(c==tatica::tipo){tatica::desenhar(spin,brake,corpo,porta,seta,luz);glPopMatrix();return;}
 bool daGuarda=c==guarda::tipo;if(daGuarda)c=0xf1f3f4;
 bool celtaModel=c==celta::tipo;
 double track=celtaModel?.80:.84,radius=celtaModel?.33:.36,halfWidth=celtaModel?.1065:.16;

 if(caminhao::eh(c)){track=.80;halfWidth=.13;}
 if(frota::eh(c)){track=frota::fichas[c-frota::base].bitola;halfWidth=.12;}
 for(int i=0;i<4;i++){
  double x=i<2?1.38:-1.38,y=i%2?track:-track;
  if(corpo){
   auto &w=corpo->rodas[i];
   wheel(x,y,w.giro*180/PI,w.altura,w.esterco*180/PI,radius,halfWidth);
  }else wheel(x,y,spin,0,0,radius,halfWidth);
 }
 if(c==gol::tipo){gol::desenhar((p-campo.olho).len());glPopMatrix();return;}
 if(frota::eh(c)){frota::desenhar(c-frota::base,(p-campo.olho).len());glPopMatrix();return;}
 if(c==celta::tipo){celta::desenhar();glPopMatrix();return;}
 if(caminhao::eh(c)){caminhao::desenhar(c-caminhao::base,brake);glPopMatrix();return;}
 surface({{0,2.12,.93,.18,0x131822,.7},{0,2.25,.96,.28,0x222831,.97},
 {0,2.28,.965,.34,c,.52},{0,2.29,.967,.47,c,.85},{0,2.25,.973,.58,c,.65},
 {0,2.25,.98,.78,c,.84},{0,2.21,.96,.85,c,1.17},
 {-.02,2.08,.91,.91,c,1.36},{-.05,1.9,.87,.93,c,1.03}},.29);
 surface({{-.21,1.68,.885,.92,0x121922,.66},{-.21,1.65,.88,.98,0x161e28,1},
 {-.19,1.45,.845,1.11,0x213348,1},{-.16,1.08,.776,1.33,0x435668,1},
 {-.145,.94,.74,1.405,0x7893a6,1},{-.14,.90,.731,1.42,0x151c26,1},
 {-.14,.87,.72,1.45,c,.97},{-.14,.69,.66,1.495,c,1.27},{-.14,.41,.46,1.51,c,1.53}},.47);
 for(int s:{-1,1}){
  auto post=[&](double x,double X,double width,int shade){
   color(shade,.83);glBegin(GL_QUAD_STRIP);
   for(auto [t,w]:vector<pair<double,double>>{{0,.89},{.34,.85},{.82,.786},{1,.743}}){
    double mid=x*(1-t)+X*t;
    v({mid-width,s*w},.922+t*.504);v({mid+width,s*w},.922+t*.504);
   }glEnd();
  };
  post(-.31,-.27,.054,0x161922);
  post(-1.21,-.76,.085,c);post(.94,.47,.043,c);
  box(.87,s*.95,1,.2,.25,.082,0x151e27);box(.87,s*.96,1.08,.19,.23,.036,c);
  box(-.61,s*.98,.75,.23,.02,.036,0x26272d);
  box(2.216,s*.54,.67,.06,.46,.088,0xfff8df);
  box(-2.216,s*.65,.295,.18,.24,.12,0x909594);
  box(-2.23,s*.65,.308,.18,.19,.09,0x161820);
 }
 if(ocupantes)silhuetas(ocupantes);
 if(daGuarda){
  // Faixa azul nas laterais e no capô, e giroflex no teto.
  for(int s:{-1,1})box(-.05,s*.972,.6,3.5,.03,.17,0x1f57b0);
  box(1.72,0,.925,.5,1.1,.02,0x1f57b0);
  box(-.14,0,1.5,.26,1.02,.05,0x20262e);
  bool aceso=fmod(luz>=0?luz:elapsed,luz>=0?.5:1.6)<(luz>=0?.25:.8);
  for(int s:{-1,1})box(-.14,s*.27,1.545,.22,.46,.09,(s>0)==aceso?0x4aa5ff:0x17417f);
 }
 if(abs(porta)>.001){
  double lado=porta>0?1:-1;
  glPushMatrix();glTranslated(.86,lado*.963,0);glRotated(-porta*66,0,0,1);
  box(-.625,0,.32,1.25,.087,.58,c);
  box(-.62,-lado*.053,.4,1.16,.03,.43,0x282d32);
  box(-1.22,0,.9,.06,.08,.47,0x19222c);
  box(-.62,0,1.34,1.22,.08,.04,c);
  box(-.57,0,.94,1.12,.025,.4,0x455d6c);
  box(-1.01,lado*.048,.76,.18,.04,.04,0x303338);glPopMatrix();
 }
 for(int i=-24;i<24;i++){
  auto point=[](int j){double t=j/24.;return P{-2.27+.18*pow(t,6),t*.866};};
  P b=point(i),d=point(i+1);double y=abs(i+.5)/24;
  color(0x1a1821);quad(b,d,.585,.788);
  b.x-=.012;d.x-=.012;
  color(brake?0xffb793:0xff2032);quad(b,d,.718,.755);
  if(y>.46)quad(b,d,.624,.65);
  if(y>.91||abs(y-.48)<.022)quad(b,d,.65,.72);
  color(0x211e24);b.x+=.045;d.x+=.045;quad(b,d,.86,.895);
 }
 if(seta){
  box(2.236,seta*.72,.635,.065,.16,.09,0xffa10d);
  box(-2.248,seta*.72,.677,.075,.205,.105,0xffa10d);
 }
 box(-2.291,0,.395,.026,.506,.179,0xfff7e6);box(-2.31,0,.54,.015,.502,.04,0x2768ae);
 for(int i=0;i<7;i++)box(-2.31,-.18+i*.06,.427,.02,.03,.076,0x293443);
 box(-2.3,0,.65,.03,.13,.045,0xeeeeee);
 glPopMatrix();
}
// Ondas em duas camadas, com raiz sob o boné e pontas sobre os ombros.
void cabelo(){
 static GLuint malha=0;
 if(malha){glCallList(malha);return;}
 malha=glGenLists(1);glNewList(malha,GL_COMPILE_AND_EXECUTE);
 const int tons[]={0x1c1719,0x302323,0x18171c,0x352824,0x261e1e};
 for(int camada=0;camada<2;camada++){
  int n=camada?32:17;
  for(int j=0;j<n;j++){
   double a=(j+.5*camada)*3.48/(n-1)-1.74;
   double fase=j*.73+camada;
   double comprimento=(camada?.38:.406)+.029*sin(j*2.31)+.016*cos(5*a);
   int tom=tons[(j+camada*3)%5];
   auto ponto=[&](int i,int k){
    double u=i/16.,v=k*PI/5;
    double onda=sin(u*9+fase*.43);
    double abertura=sin(u*PI*.85);
    double r=.122+abertura*(camada?.089:.054)+u*.015+.008*onda;
    double t=a+.105*sin(9*u+fase*.31)*u+.026*sin(16*u+fase);
    double largura=(camada?.022:.049)*(.65+.5*abertura)*(1-pow(u,5))+.0015;
    double x=-(r+largura*cos(v))*cos(t)-.038*u;
    double y=(r+largura*cos(v))*sin(t);
    x+=largura*sin(v)*sin(t);y+=largura*sin(v)*cos(t);
    double brilho=.77+.23*cos(v)+.10*cos(14*u+fase)+.2*pow(max(0.,cos(v+.55)),8);
    color(tom,brilho);
    glVertex3d(x,y,1.747-u*comprimento);
   };
   for(int i=0;i<16;i++){
    glBegin(GL_QUAD_STRIP);
    for(int k=0;k<=10;k++){ponto(i,k);ponto(i+1,k);}
    glEnd();
   }
  }
 }
 glEndList();
}
// Caixa de entrega, com ou sem a marca do app. A base fica em Z = 0,777.
void caixaEntrega(int cor=0xec0929,bool comMarca=true){
 box(-.34,0,.78,.42,.58,.57,cor);
 box(-.34,0,1.32,.45,.61,.09,comMarca?0xff1935:cor);
 box(-.34,0,.777,.43,.59,.036,0x2a2024);
 box(-.34,0,.85,.431,.591,.025,0xf4dede);
 if(!comMarca)return;
#ifdef SANTOS_WEB
 static GLuint marca=texturaWeb("mochila",false);
#else
 static GLuint marca=0;
 if(!marca){
  auto tela=cairo_image_surface_create(CAIRO_FORMAT_RGB24,256,128);
  auto cr=cairo_create(tela);
  cairo_set_source_rgb(cr,.925,.035,.16);cairo_paint(cr);
  cairo_select_font_face(cr,"DejaVu Sans",CAIRO_FONT_SLANT_ITALIC,CAIRO_FONT_WEIGHT_BOLD);
  cairo_set_font_size(cr,75);cairo_set_source_rgb(cr,1,1,1);
  cairo_text_extents_t texto; cairo_text_extents(cr,"iFoda",&texto);
  cairo_move_to(cr,(256-texto.width)/2-texto.x_bearing,82);cairo_show_text(cr,"iFoda");
  cairo_set_line_width(cr,7);cairo_move_to(cr,60,93);cairo_curve_to(cr,82,120,128,119,149,92);cairo_stroke(cr);
  cairo_destroy(cr);marca=texture(tela);
 }
#endif
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,marca);color(0xffffff);
 glBegin(GL_QUADS);
 for(P q:vector<P>{{0,0},{1,0},{1,1},{0,1}}){
  glTexCoord2d(q.x,q.y);glVertex3d(-.553,(q.x-.5)*.55,1.255-.275*q.y);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
void mochilaCostas(int cor=0xec0929,bool comMarca=true){
 glPushMatrix();glTranslated(0,0,-.072);
 for(int s:{-1,1})box(0,.154*s,1.05,.325,.042,.39,0x373537);
 caixaEntrega(cor,comMarca);
 glPopMatrix();
}
void uniforme(bool mochila=true){
 cabelo();
 surface({{0,.176,.166,1.716,0xa10f23,1},{0,.174,.166,1.78,0xf01632,1},
   {0,.131,.126,1.841,0xf72137,1},{0,.033,.035,1.874,0xdf0a24,1}},.87);
 surface({{.17,.15,.156,1.717,0x9a0b1b,1},{.17,.15,.156,1.743,0xe90f2c,1}},.78);
 if(mochila)mochilaCostas();
}
void rostoAtendente(double fala){
 // Viseira, cabelo preso, brincos e crachá do uniforme.
 const int cabelo=0x291a1b;
 surface({{-.045,.085,.098,1.55,cabelo,.75},{-.035,.14,.14,1.71,cabelo,1},
          {-.025,.141,.144,1.78,cabelo,1.2},{-.02,.105,.118,1.85,cabelo,.87},
          {-.025,.035,.052,1.88,cabelo,1}},.88);
 surface({{-.177,.05,.06,1.69,cabelo,.8},{-.206,.101,.098,1.785,cabelo,1.15},
          {-.198,.084,.079,1.852,cabelo,1},{-.19,.045,.048,1.89,cabelo,.82}},1);
 surface({{0,.164,.15,1.725,0xbd121b,.8},{0,.166,.151,1.797,0xe2232d,1}},.84);
 surface({{.163,.135,.169,1.72,0xeda91c,.9},{.163,.135,.169,1.741,0xffce35,1}},.7);
 for(double lado:{-1.,1.}){
  box(.15,lado*.051,1.64,.014,.027,.022,0x2d1b1a);
  box(.148,lado*.052,1.679,.015,.05,.009,0x48231a);
  box(-.035,lado*.129,1.53,.026,.024,.048,0xffcc47);
  box(.108,lado*.117,1.235,.037,.036,.18,0x9b121e);
 }
 box(.145,0,1.564-.012*fala,.014,.063,.012+.024*fala,0x812d2c);
 box(.163,-.086,1.291,.012,.117,.056,0xffda58);
}
double escalaPessoa(int look){return look?.90+(look%12)*.014:1.;}
const int skins[]={0xb87349,0x82442e,0xe4a679,0x643721,0xc78d61};
void cabeca(int look,int skin,double atendente=-1,int capacete=0){
 surface({{.06,.08,.085,1.48,skin,.6},{.04,.128,.114,1.59,skin,.99},{.02,.14,.126,1.69,skin,1.1},{.01,.114,.11,1.77,skin,.8}},1);
 if(capacete){
  int cor=abs(capacete);
  bool integral=capacete>0;
  if(integral){
   // Capacete integral de rua com viseira escura e queixeira.
   surface({{-.01,.155,.152,1.50,cor,.74},{-.005,.186,.168,1.58,cor,.92},
            {-.01,.192,.174,1.69,cor,1.06},{-.015,.168,.154,1.81,cor,1.18},
            {-.02,.085,.082,1.875,cor,1.26},{-.02,.03,.03,1.885,cor,1.1}},.9);
   box(.162,0,1.62,.056,.23,.105,0x283848);
   box(.176,0,1.724,.03,.215,.018,0x11171f);
   box(.16,0,1.51,.07,.19,.105,cor);
   box(.193,0,1.535,.016,.09,.028,0x1f2630);
   for(int side:{-1,1})box(.07,side*.167,1.66,.055,.018,.045,0x181f28);
  }else{
   // Capacete aberto urbano para moto elétrica com viseira curta.
   surface({{-.035,.152,.152,1.56,cor,.76},{-.03,.178,.168,1.67,cor,.98},
            {-.025,.168,.158,1.78,cor,1.14},{-.02,.105,.102,1.86,cor,1.25},
            {-.02,.035,.035,1.875,cor,1.1}},.92);
   box(.132,0,1.665,.042,.225,.078,0x243648);
   box(.142,0,1.744,.04,.215,.016,0x11171f);
   for(int side:{-1,1})box(.02,side*.166,1.63,.09,.018,.12,0x222933);
   box(.146,0,1.58,.014,.05,.022,0x5e2c2a);
  }
  return;
 }
 if(atendente>=0)rostoAtendente(atendente);
 else{
 surface({{-.051,.08,.092,1.56,0x281f1d,.88},{-.02,.15,.131,1.69,0x211d20,1},{0,.166,.138,1.755,0x202632,1},{0,.121,.11,1.82,0x2b3441,1.1},{0,.04,.04,1.84,0x34404b,1}},.9);
 if(look&&look%3==0)box(.153,0,1.72,.176,.244,.024,0x1c2534);
 if(look%3==1)box(-.107,0,1.385,.142,.264,.333,0x3b271f);
 if(look%2==0)box(.159,0,1.65,.044,.247,.054,0x1b2433);
 else for(int side:{-1,1})box(.164,.056*side,1.63,.023,.028,.022,0x422c29);

 }
}
// A bicicleta e o balcão já transformaram as coordenadas locais para o mundo.
double basePessoa(P p,bool ciclista,double atendente){
 if(ciclista||atendente>=0)return 0;

 return relevo::altura(p)+terreno::alturaSolo(p);
}
#include "pessoas.h"
// Capacete branco de ciclismo dos PMs de bicicleta, por cima da cabeça do modelo.
constexpr int capacetePM=0xf4f5f2;
void capaceteBike(int cor){
 surface({{-.012,.146,.129,1.662,0x20262e,.9},{-.012,.158,.138,1.672,cor,.84},{-.016,.163,.142,1.7,cor,.98},
          {-.024,.15,.13,1.752,cor,1.03},{-.034,.112,.096,1.796,cor,1.08},{-.042,.05,.044,1.816,cor,1.1}},.94,20);
 // Entradas de ar que acompanham a curva do casco.
 for(int s:{-1,0,1}){
  glPushMatrix();glTranslated(.082,s*.05,1.765);glRotated(33,0,1,0);box(0,0,0,.085,.017,.014,0x20262e);glPopMatrix();
  glPushMatrix();glTranslated(-.125,s*.05,1.76);glRotated(-34,0,1,0);box(0,0,0,.08,.017,.014,0x20262e);glPopMatrix();
 }
 // Tiras que descem das têmporas até o queixo.
 for(int s:{-1,1})for(double x:{.045,-.04}){
  glPushMatrix();glTranslated(x,s*.117,1.668);glRotated(-s*10,1,0,0);glRotated(x>0?6:-24,0,1,0);
  box(0,0,-.13,.013,.008,.13,0x20262e);glPopMatrix();
 }
}
// 1 deixa o corpo deitado. Valores menores mostram a queda, a partir dos pés.
double tomboCorpo=1;
void person(P p,double a,double step,int look=0,int gun=0,bool down=false,const Postura* pose=nullptr,double altura=0,bool ciclista=false,double atendente=-1,bool semCabeca=false,int capacete=0,bool semMochila=false,bool pedestre=false,bool pm=false,double nado=0){
 glPushMatrix();glTranslated(p.x,p.y,basePessoa(p,ciclista,atendente));
 glRotated(a*180/PI,0,0,1);
 const int tops[]={0x128782,0xff9255,0xab3b63,0x4a86bb,0xe8dfba,0x632f65,0xf3c746,0x37815b,0xce432b,0x3b3962};
 const int trousers[]={0x2e3c52,0xc09a75,0x212735,0x446e91};
 int shirt=look?tops[look%10]:0x151619,skin=skins[look/3%5],jeans=trousers[look/5%4];
 if(pose)glTranslated(0,0,altura-pose->abaixar);
 if(nado>0){
  glTranslated(0,0,1.39);glRotated(55*nado,0,1,0);glTranslated(0,0,-1.39);
 }
 if(down){
  double z=pose?0:altura;
  glTranslated(0,0,.21*tomboCorpo+z);
  glRotated((-90+min(1.,z)*34)*tomboCorpo,0,1,0);
 }
 if(atendente>=0){shirt=0xd61a23;skin=0xbd7655;glScaled(1,.92,.976);}
 else if(look&&!ciclista){double k=escalaPessoa(look);glScaled(1,k,k);}
 if(gun){
  glPushMatrix();
  if(pm)glTranslated(-.058,.022,-.092);
  glTranslated(.634,.225,1.32+armas::modelos[gun].altura);
  armas::desenhar(gun);
  glPopMatrix();
 }
 if(atendente<0){
  pessoas::desenhar(look,step,pose,gun,ciclista,semCabeca||(capacete&&!pm),(pedestre||pm)&&!campo.dentro(p,20),pm,capacete!=0);
  if(!semCabeca&&capacete){if(pm)capaceteBike(capacete);else cabeca(look,skin,-1,capacete);}
  if(!look&&!semCabeca)uniforme(!semMochila);
  if(look>=pessoas::primeiroTraje&&!pm)trajes::vestir(look,semCabeca);
  if(semCabeca){cylinder({},1.44,1.515,.085,.072,0x8c0711,9);cylinder({},1.5,1.545,.026,.022,0xe6d6bf,6);}
  glPopMatrix();return;
 }
 surface({{0,.16,.196,.82,shirt,.58},{0,.148,.18,1.04,shirt,.73},{.01,.146,.23,1.37,shirt,1},{0,.11,.21,1.47,shirt,1.18},{0,.105,.089,1.51,skin,.8}},.8);
 if(semCabeca)cylinder({},1.47,1.53,.105,.093,0x8c0711,9);
 else cabeca(look,skin,atendente,capacete);

 for(int s:{-1,1}){
  int lado=s==1;
  glPushMatrix();glTranslated(0,s*.107,.898);glRotated(pose?pose->coxa[lado]:step*s,0,1,0);
  if(pose){
   surface({{0,.088,.082,-.47,jeans,.77},{0,.12,.105,-.29,jeans,.94},{0,.14,.116,.03,jeans,.82}},.81);
   glTranslated(0,0,-.43);glRotated(pose->joelho[lado],0,1,0);glTranslated(0,0,.43);
   surface({{0,.074,.076,-.785,jeans,.69},{0,.095,.084,-.58,jeans,.82},{0,.087,.082,-.39,jeans,.78}},.81);
  }else
  surface({{0,.074,.076,-.785,jeans,.69},{0,.095,.084,-.58,jeans,.82},{0,.087,.082,-.4,jeans,.78},{0,.115,.098,-.24,jeans,.95},{0,.14,.116,.03,jeans,.82}},.81);
  if(ciclista){
   glTranslated(0,0,-.79);glRotated(-pose->coxa[lado]-pose->joelho[lado],0,1,0);glTranslated(0,0,.79);
  }
  surface({{.056,.164,.092,-.892,0xf3eee0,1},{.056,.165,.093,-.846,0xf3eee0,1},{.055,.16,.091,-.824,0x293346,1},{0,.089,.08,-.746,0x333747,1}},.7);
  glPopMatrix();
  glPushMatrix();glTranslated(0,s*.227,1.393);glRotated(gun&&s==1?-80:pose?pose->braco[lado]:-step*s-6,0,1,0);
  if(pose&&!gun){
   surface({{0,.07,.065,-.35,skin,.8},{0,.082,.077,-.12,skin,.95}},.86);
   glPushMatrix();glTranslated(0,0,-.32);glRotated(pose->cotovelo[lado],0,1,0);
   surface({{0,.049,.04,-.34,skin,.7},{0,.059,.055,-.24,skin,.97},{0,.068,.064,.025,skin,.83}},.86);
   glPopMatrix();
  }else
  surface({{.115,.049,.04,-.64,skin,.7},{.105,.058,.053,-.57,skin,.97},{.08,.044,.048,-.5,skin,.83},{-.015,.07,.065,-.28,skin,.8},{0,.082,.077,-.12,skin,.95}},.86);
  surface({{0,.107,.084,-.21,shirt,.68},{0,.106,.084,-.19,shirt,1},{0,.101,.085,-.052,shirt,.91},{0,.079,.069,.035,shirt,1.09},{0,.04,.04,.068,shirt,1.15}},.9);
  glPopMatrix();
 }glPopMatrix();
}
