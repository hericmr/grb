// Coordenadas de marcacoes.txt. +X é a direita de quem olha a fachada, +Y é a frente.
namespace cine {
const P centro{1021.38,4418.30};
const double giro=198.7*PI/180;
// O prédio é comprido: segue 3,9 m para o lado da praia além do bloco da fachada.
constexpr double fundo=3.9;
const P eixo=dir(giro),frente=eixo.right();
P local(double x,double y){return centro+eixo*x+frente*y;}
bool colisao(P p,double r){
 P d=p-centro;
 if(abs(d.x)>12+r||abs(d.y)>12+r)return false;
 double x=d.dot(eixo),y=d.dot(frente);
 auto ret=[&](double a,double b,double l,double w){
  return hypot(max(0.,abs(x-a)-l/2),max(0.,abs(y-b)-w/2))<=r;
 };
 return ret(0,-fundo/2,9.8,9.4+fundo)||ret(5.34,-1.94,1.15,3.5)||ret(2.91,5.31,3.08,.86)
     ||ret(-3.32,5.99,2.25,.07)||ret(-2.35,-5.03-fundo,2.21,.78)
     ||ret(-5.51,-1.305,.08,5.71)||ret(1.01,5.425,.075,1.11);
}
constexpr int cal=0xfff8e8,vermelho=0xc13330,aco=0x767774,ferro=0x3e4242;
GLuint placa,posto,salva,pedra,reboco,cartaz,meiaNoite;
void painel(GLuint id,P a,P b,double z,double h,double luz=1){
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);
 glBegin(GL_QUADS);
 glTexCoord2d(0,1);v(a,z);glTexCoord2d(1,1);v(b,z);
 glTexCoord2d(1,0);v(b,h);glTexCoord2d(0,0);v(a,h);
 glEnd();glDisable(GL_TEXTURE_2D);
}
void tubo(P a,double h,P b,double z,double r=.023,int cor=vermelho){
 ramo(a,h,b,z,r,r,cor,8);
}
void grade(P a,P b,double z,double h,int vaos,double altura=.96){
 for(int k=0;k<=vaos;k++){
  double t=double(k)/vaos;P p=a+(b-a)*t;
  tubo(p,z+(h-z)*t,p,z+(h-z)*t+altura,.032);
 }
 for(double k:{.27,.61,1.})tubo(a,z+k*altura,b,h+k*altura,k==1?.035:.019);
}
void veneziana(double x,double y,double z,double w,double h){
 box(x,y,z,w+.09,.095,h+.08,0xbab6a8);
 box(x,y+.06,z+.035,w,.044,h,0x282d2b);
 for(double a=.09;a<h;a+=.108)box(x,y+.1,z+a,w,.085,.032,0x9f9d8d);
}
void ar(double x,double y,double z){
 box(x,y,z,1.25,.53,.93,0xbab4a7);
 box(x,y+.28,z+.04,1.18,.055,.86,0xe5decb);
 glPushMatrix();glTranslated(x-.12,y+.32,z+.466);glRotated(-90,1,0,0);
 cylinder({},0,.016,.377,.377,ferro,24);
 cylinder({},.017,.032,.086,.086,0x88857a,16);glPopMatrix();
 for(int j=-5;j<=5;j++)box(x+j*.106,y+.38,z+.02,.012,.02,.905,aco);
 for(int j=0;j<9;j++)box(x,y+.39,z+.056+j*.1,1.21,.02,.012,aco);
 for(int s:{-1,1})box(x+s*.625,y+.3,z-.02,.045,.16,1,vermelho);
 for(double t:{-.02,.94})box(x,y+.345,z+t,1.29,.1,.044,vermelho);
}
void torre(bool perto){
 // Terraço, torre de salvamento e passarela de acesso.
 box(0,-fundo/2,3.61,10.12,9.68+fundo,.23,vermelho);
 box(0,-fundo/2,3.84,9.89,9.48+fundo,.052,0xe8ddc9);
 // A torre fica na ponta voltada para a praia.
 glPushMatrix();glTranslated(0,-fundo,0);
 box(0,0,3.892,1.26,1.44,3.68,cal);
 box(0,0,7.572,1.42,1.56,.12,vermelho);
 for(int s:{-1,1}){
  glPushMatrix();glRotated(s<0?180:0,0,0,1);
  painel(salva,{-.55,.726},{.55,.726},6.09,7.45);
  painel(posto,{-.73,.758},{.73,.758},7.692,7.99);
  box(0,.707,7.69,1.48,.085,.302,cal);
  glPopMatrix();
 }
 if(!perto){glPopMatrix();return;}
 grade({-4.81,4.61+fundo},{4.81,4.61+fundo},3.89,3.89,6,1.03);
 grade({-4.81,-4.61},{4.81,-4.61},3.89,3.89,6,1.03);
 for(int s:{-1,1}){
  grade({s*4.81,-4.61},{s*4.81,4.61+fundo},3.89,3.89,8,1.03);
  box(s*1.04,0,6.82,.83,.18,.13,vermelho);
  box(s*.648,0,5.18,.05,.85,1.59,0x615b52);
  box(s*.682,0,5.2,.028,.74,1.51,0xa39b8b);
  tubo({s*4.69,4.45},3.9,{s*4.69,4.45},5.96,.019,aco);
  tubo({s*4.69,4.45},5.74,{s*4.28,4.45},5.74,.014,aco);
 }
 box(0,0,5.08,2.86,1.64,.13,vermelho);
 box(0,0,6.83,2.89,1.59,.103,vermelho);
 grade({-1.38,.78},{1.38,.78},5.2,5.2,3,.76);
 for(int s:{-1,1}){
  grade({s*1.37,-.79},{s*1.37,.78},5.2,5.2,2,.76);
  for(int j=0;j<8;j++)box(s*1.02,-2.88+.274*j,3.945+j*.166,.79,.29,.093,vermelho);
  grade({s*1.37,-2.88},{s*1.37,-.8},3.99,5.19,3,.78);
 }
 tubo({0,0},7.69,{0,0},9.52,.027,aco);
 tubo({0,0},8.83,{.27,0},8.83,.018,aco);
 cylinder({.23,0},8.76,8.96,.067,.067,cal);
 glPopMatrix();
}
void entrada(bool perto){
 // Porta dupla recuada com bandeira superior e faixa verde.
 box(-.32,4.718,.17,2.61,.08,2.99,ferro);
 for(int s:{-1,1}){
  double x=-.32+s*.576;
  box(x,4.78,.28,1.136,.028,2.48,0x263334);
  box(x,4.802,1.33,1.15,.026,.128,0x246945);
  box(x,4.801,.29,1.15,.028,.095,0x474944);
  box(-.32+s*.102,4.86,1.14,.032,.062,.44,0xd8cfb5);
 }
 for(double x:{-1.55,.91})box(x,4.88,.15,.113,.41,2.97,cal);
 box(-.32,5.19,3.05,3.03,1.2,.153,vermelho);
 box(-.32,5.68,3.2,2.92,.184,1.01,cal);
 painel(placa,{-1.77,5.779},{1.13,5.779},3.21,4.207);
 box(-.32,5.38,.112,2.78,1.24,.17,0xcebfa7);
 box(-.32,5.99,.11,2.78,.072,.172,0xf3b635);
 // Cartazes colados à mesma altura, preservando a proporção de cada original.
 painel(cartaz,{-4.70,4.715},{-3.66,4.715},1.32,2.88);
 painel(meiaNoite,{-3.51,4.715},{-3.51+1.56*322/500,4.715},1.32,2.88);
 if(!perto)return;
 for(int i=0;i<3;i++){
  double x=-2.06,z=2.36-i*.42;
  box(x,4.74,z,.49,.095,.32,i==2?ferro:0x877661);
  for(int j=0;j<3;j++)box(x,4.792,z+.08+j*.056,.31,.012,.009,0xdfd5ba);
 }
 for(int s:{-1,1})grade({-4.44,5.405+s*.58},{-1.71,5.405+s*.58},.12,.28,3,.8);
 glPushMatrix();glTranslated(-3.075,5.402,.12);glRotated(-3.35,0,1,0);
 box(0,0,-.134,2.74,1.18,.134,0xe5dac5);glPopMatrix();
 grade({1.01,4.87},{1.01,5.98},.28,.28,1,.79);
 for(int i=0;i<6;i++){
  double x=1.55+i*.523;
  P a{x,4.975},b{x,5.67};
  tubo(a,.12,a,.836,.031,aco);tubo(b,.12,b,.836,.031,aco);
  tubo(a,.836,b,.836,.031,aco);
  for(P p:{a,b})cylinder(p,.12,.159,.081,.081,ferro,10);
 }
}
void modelo(bool perto){
 box(0,-fundo/2,.05,9.8,9.4+fundo,3.56,cal);
 painel(reboco,{-4.9,4.706},{4.9,4.706},.11,3.61);
 painel(reboco,{4.9,-4.706-fundo},{-4.9,-4.706-fundo},.11,3.61,.88);
 for(int s:{-1,1}){
  painel(reboco,{s*4.906,s*4.7},{s*4.906,-s*4.7},.11,3.61,s>0?.9:.96);
  painel(reboco,{s*4.906,s>0?-4.7:-4.7-fundo},{s*4.906,s>0?-4.7-fundo:-4.7},.11,3.61,s>0?.9:.96);
 }
 painel(pedra,{1.28,4.724},{4.57,4.724},.11,3.61);
 painel(pedra,{4.915,4.42},{4.915,.12},.11,3.61,.89);
 box(5.38,-1.94,.1,1.08,3.5,2.03,cal);
 box(5.38,-1.94,2.13,1.17,3.6,.093,0xf3ebdd);
 painel(salva,{5.93,-1.54},{5.93,-2.34},.92,1.77);
 entrada(perto);torre(perto);
 if(!perto)return;
 // Fachada de serviço.
 glPushMatrix();glTranslated(0,-fundo,0);glRotated(180,0,0,1);
 for(int s:{-1,1})veneziana(-.85+s*1.68,4.751,2.04,.7,.57);
 box(-.85,4.76,2.04,1.54,.116,.66,0xaba499);
 box(-.85,4.826,2.1,1.412,.03,.53,0x3a3a32);
 box(-.85,4.85,2.1,.052,.026,.54,0xd9cdb5);
 box(.48,4.92,.12,4.59,.45,.54,0xbcb4a7);
 box(2.42,5.01,.12,2.1,.62,1.27,cal);
 for(int s:{-1,1})veneziana(2.42+.48*s,5.32,.16,.87,1.06);
 box(2.42,5.03,1.37,2.32,.85,.089,0xcac0ab);
 for(int i=0;i<2;i++)box(-4+.57*i,4.84,1.7,.46,.235,.56+.21*i,0xa9a397);
 glPopMatrix();
 for(int s:{-1,1}){
  glPushMatrix();glRotated(s>0?-90:90,0,0,1);
  if(s<0){
   ar(1.55,5.12,2.33);
   veneziana(-.12,4.95,1.92,1.08,.54);veneziana(3.17,4.95,1.92,1.08,.54);
   box(-3.42,4.945,.115,1.16,.063,2.33,0x594f42);
   box(-3.42,4.99,.115,1.023,.036,2.26,0x938e81);
   grade({-4.16,5.51},{1.55,5.51},.38,.12,4,.82);
  }else veneziana(.72,4.954,1.88,.72,.56);
  glPopMatrix();
 }
}
void desenhar(P olho){
 double dist=(olho-centro).len();if(dist>285)return;
 static GLuint listas=0;
 if(!listas){
  cartaz=material("cine-cartaz");meiaNoite=material("cine-meia-noite");
  placa=material("cine-arte");posto=material("cine-posto");salva=material("cine-salva");
  pedra=material("cine-pedra");reboco=material("cine-reboco");
  listas=glGenLists(2);
  for(int k=0;k<2;k++){
   glNewList(listas+k,GL_COMPILE);
   box(0,0,.012,12.4,13.65,.079,0xaea697);
   for(int i=0;i<10;i++)for(int j=0;j<11;j++)
    box((i-4.5)*1.24,(j-5)*1.24,.091,1.227,1.227,.023,(i+3*j)%5?0xdad0bc:0xd2c8b6);
   // Canteiros nas extremidades. O acesso até a ciclovia está em jardim_cine.h.
   for(int s:{-1,1}){
    box(s*6.13,5.76,.08,1.61,1.87,.13,0xc5bda8);
    box(s*6.13,5.76,.21,1.48,1.74,.032,0x748345);
   }
   modelo(k==0);glEndList();
  }
 }
 glPushMatrix();glTranslated(centro.x,centro.y,0);glRotated(giro*180/PI,0,0,1);
 glCallList(listas+(dist>76));
 if(dist<60){
  // Penumbra entre as paredes e o piso e sob a marquise.
  glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
  glBegin(GL_QUADS);
  for(int s:{-1,1}){
   glColor4d(.14,.09,.05,.36);
   v({-4.91,s*4.7},.118);v({4.91,s*4.7},.118);
   glColor4d(.14,.09,.05,0);
   v({5.38,s*5.18},.118);v({-5.38,s*5.18},.118);
   glColor4d(.14,.09,.05,.36);
   v({s*4.9,-4.7},.118);v({s*4.9,4.7},.118);
   glColor4d(.14,.09,.05,0);
   v({s*5.38,5.18},.118);v({s*5.38,-5.18},.118);
  }
  glColor4d(.08,.05,.02,.34);v({-1.84,4.73},3.04);v({1.18,4.73},3.04);
  glColor4d(.08,.05,.02,0);v({.93,4.73},2.36);v({-2.09,4.73},2.36);
  glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
 }
 glPopMatrix();
 for(int i=0;i<3;i++){
  P p=local(i==0?-6.05:i==1?-6.47:6.43,i==0?6.05:i==1?5.27:5.85);
  double escala=i==0?.363:.254;
  glPushMatrix();glTranslated(p.x,p.y,.1);glRotated(i*76,0,0,1);
  glScaled(escala,escala,escala);glCallList(flora::palma[dist<55?0:1]);glPopMatrix();
 }
}
}
