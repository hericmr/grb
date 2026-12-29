// Rua Imperatriz Leopoldina, 7. Dados de implantação em estuario_dados.h.
#include "estuario_dados.h"
namespace estuario {
bool eh(const Shape &s){return s.name=="estuario0"||s.name=="estuario1";}
// Contorno simplificado del mapa, que cede el sitio al modelo en cualquiera de las dos bases.
bool ocupa(const Shape &s){
 if(eh(s)||s.pts.empty()||abs(s.pts[0].x-3335)>60||abs(s.pts[0].y-6302)>60)return false;
 return (s.inside({3326,6312})&&s.inside({3345,6306}))||(s.inside({3333,6285})&&s.inside({3344,6296}));
}
void instalar(){
 for(const Shape *s:{&bloco0,&bloco1}){
  P centro;for(P p:s->pts)centro=centro+p;
  centro=centro*(1./s->pts.size());
  city[{int(centro.x/64),int(centro.y/64)}].houses.push_back(*s);
 }
}
void desenhar(const Shape &s){
 bool alto=s.name=="estuario0";
 int pisos=alto?pisos0:pisos1;
 double h=s.h,dz=h/pisos;
 glPushMatrix();glTranslated(0,0,relevo::altura({3335,6302}));
 color(alto?0x827871:0x988980);telhadoPoligono(s.pts,h);
 // Painéis da fachada. A largura das janelas é uma aproximação.
 for(size_t i=0;i<s.pts.size();i++){
  P a=s.pts[i],b=s.pts[(i+1)%s.pts.size()];
  double l=(b-a).len();P u=(b-a)*(1/l),n=u.right();
  if(s.inside((a+b)*.5+n*.04))n=n*(-1);
  bool comum=(alto?(i==3||i==10):(i==0||i==3));
  double inicio=comum?bloco1.h+.01:-.65;
  double luz=.86-.10*n.x+.10*n.y;
  auto faixa=[&](double x,double y,double z,double t,double av,int cor){
   color(cor,luz);quad(a+u*x+n*av,a+u*y+n*av,z,t);
  };
  if(!comum||alto){
   faixa(0,l,inicio,h,0,parede);
   if(!comum)faixa(0,l,-.6,dz,.05,0x675b51);
   int eixos=max(1,int(round(l/3.05)));
   for(int j=0;j<pisos;j++){
    double z=j*dz;if(z<inicio-.001)continue;
    faixa(0,l,z+dz-.16,z+dz,.06,friso);
    if(l<2)continue;
    for(int k=0;k<eixos;k++){
     double x=(k+.5)*l/eixos,r=min(.92,l/eixos*.34);
     bool porta=!j&&alto&&i==16&&k==eixos/2;
     double pe=porta?.02:z+.80,cima=z+2.22;
     faixa(x-r-.10,x+r+.10,pe-.09,cima+.09,.09,0x564940);
     faixa(x-r,x+r,pe,cima,.15,(j*7+k*5+i)%4?0x465864:0x88979b);
     faixa(x-.035,x+.035,pe,cima,.21,0xd2cbbf);
     faixa(x-r,x+r,pe,pe+.07,.23,0xe0dcd0);
     if(!j)for(int m=-3;m<=3;m++)faixa(x+m*r/4-.02,x+m*r/4+.02,pe,cima,.26,0xeae8df);
     if(j&&(i+j*3+k*7)%5==1&&!comum){
      P p=a+u*(x+.26)+n*.15;
      box(p.x,p.y,z+.27,.58,.48,.4,0xe3dfd6);
      faixa(x+.06,x+.45,z+.35,z+.58,.41,0x827f76);
     }
    }
   }
  }
  if(!comum||alto){
   faixa(0,l,h,h+.38,0,0xe5dacc);
   faixa(0,l,h,h+.38,-.15,0xbdafa2);
   color(0xeee4d4);glBegin(GL_QUADS);for(P p:{a,b,b-n*.15,a-n*.15})v(p,h+.38);glEnd();
  }
 }
 if(alto){
  box(tanque.x,tanque.y,h,3.54,3.54,.4,0x615f5a);
  box(tanque.x,tanque.y,h+.4,3.2,3.2,1,0x86a4ad);
  box(tanque.x,tanque.y,h+1.4,3.34,3.34,.12,0xdce0db);
  box(tanque.x+.6,tanque.y,h+1.52,.7,.7,.09,0x53666c);
  // Marquise e número junto à entrada na face voltada à rua.
  glPushMatrix();glTranslated(3330,6316.88,0);glRotated(-3.17,0,0,1);
  box(0,.64,2.5,5.6,1.6,.21,0xe8dfce);
  box(0,1.45,2.35,5.6,.1,.36,0x604e42);
  box(0,1.52,2.61,.19,.03,.04,0xfff4d5);
  for(int k=0;k<5;k++)box(.075-k*.024,1.52,2.57-k*.042,.05,.03,.05,0xfff4d5);
  glPopMatrix();
 }
 glPopMatrix();
}
}
