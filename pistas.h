// Pistas com relevo próprio, abaixo ou acima do chão da cidade. As cotas vêm de pistas_geradas.h.
namespace pistas {
struct Pista{P centro;double giro,x0,y0,passo;int nx,ny;const int16_t *z;vector<P> borda;};
// Piso de um marco: contorno convexo no mundo e cota acima do chão. O plano fica nivelado com o centro do marco, mesmo em rua inclinada.
struct Piso{double x0,y0,x1,y1,z;vector<P> borda;P centro{0,0};bool plano=false;};
}
#include "pistas_geradas.h"
#include "pisos_gerados.h"
namespace pistas {
P local(const Pista &t,P p){P d=p-t.centro,e=dir(t.giro);return {d.dot(e),e.x*d.y-e.y*d.x};}
P mundo(const Pista &t,P q){P e=dir(t.giro);return t.centro+P{e.x*q.x-e.y*q.y,e.y*q.x+e.x*q.y};}
// Distância para dentro de cada lado; a borda é convexa e anti-horária.
bool dentro(const vector<P> &borda,P q){
 for(size_t i=0;i<borda.size();i++){P a=borda[i],d=borda[(i+1)%borda.size()]-a,r=q-a;if(d.x*r.y-d.y*r.x<0)return false;}
 return true;
}
bool cota(P p,double &z){
 for(auto &t:lista){
  if(abs(p.x-t.centro.x)>60||abs(p.y-t.centro.y)>60)continue;
  P q=local(t,p);if(!dentro(t.borda,q))continue;
  double x=clamp((q.x-t.x0)/t.passo,0.,t.nx-1.001),y=clamp((q.y-t.y0)/t.passo,0.,t.ny-1.001);int i=int(x),j=int(y);x-=i;y-=j;
  const int16_t *c=t.z+j*t.nx+i;z=.01*((c[0]*(1-x)+c[1]*x)*(1-y)+(c[t.nx]*(1-x)+c[t.nx+1]*x)*y);return true;
 }
 return false;
}
bool piso(P p,double &z){
 for(auto &t:pisos)if(p.x>t.x0&&p.x<t.x1&&p.y>t.y0&&p.y<t.y1&&dentro(t.borda,p)){z=t.z+(t.plano?relevo::altura(t.centro)-relevo::altura(p):0);return true;}
 return false;
}
}
