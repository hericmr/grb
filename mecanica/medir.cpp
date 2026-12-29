// Mediciones de conducción en piso plano, sin ventana. Se ejecuta con medir.sh.
#include "fisica.h"
#include "tipos_veiculo.h"
#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>
using namespace fisica;
int main(){
 std::vector<std::pair<const char*,int>> carros={{"Turismo",0},{"Esportivo",1},{"Utilitario",2},{"Gol",gol::tipo},{"Celta",celta::tipo},
  {"Compacto",0x1d86ae},{"Seda",0xf7f1e0},{"Cupe",0xf1ae26},{"Executivo",0x41526b},{"Classico",0x8f4541},{"Perua",0x235954},{"Viatura",0x313945},{"Guarda",0x474d53}};
 for(int i=0;i<frota::total;i++)carros.push_back({frota::fichas[i].nome,frota::base+i});
 auto ate=[](double alvo){Estado e;int n=0;do e=passo(.01,1,0,false);while(e.vel<alvo&&++n<6000);return std::pair<Estado,double>{e,n*.01};};
 printf("%-10s %5s %5s %6s | %4s %4s %4s %4s | %5s %5s %5s | %5s | %5s %5s %5s | %5s %5s %5s | %5s %5s %5s\n","carro","0-100","vmax","freio","e5","e30","e60","e100","r30","r60","r100","toque","hb.t","hb.v","deriv","volta","rolag","freiaA","arraA","sobra","");
 for(auto [nome,tipo]:carros){
  iniciar(0,0,0,tipo);auto [a,t100]=ate(100/3.6);
  double x=a.x,arfF=0;Estado e=a;int n=0;while(e.vel>.5&&n++<2000){e=passo(.01,-1,0,false);arfF=std::max(arfF,std::abs(e.arfagem));}
  double freio=e.x-x;
  iniciar(0,0,0,tipo);double arfA=0;for(int i=0;i<150;i++){e=passo(.01,1,0,false);arfA=std::max(arfA,std::abs(e.arfagem));}
  for(int i=0;i<3500;i++)e=passo(.01,1,0,false);double vmax=e.vel*3.6;
  double est[4],raio[4],rolag=0;double vs[4]={5,30,60,100};
  for(int k=0;k<4;k++){
   iniciar(0,0,0,tipo);ate(vs[k]/3.6);
   for(int i=0;i<150;i++){e=passo(.01,e.vel<vs[k]/3.6?.6:0,1,false);rolag=std::max(rolag,std::abs(e.rolagem));}
   est[k]=e.rodas[0].esterco*57.2958;double r0=e.rumo,s=0;
   for(int i=0;i<50;i++){auto f=passo(.01,e.vel<vs[k]/3.6?.6:0,1,false);s+=std::hypot(f.x-e.x,f.y-e.y);e=f;}
   raio[k]=s/std::abs(std::remainder(e.rumo-r0,6.283185307));
  }
  // Toque corto de 0,1 s a 80 km/h: cambio final de rumbo en grados.
  iniciar(0,0,0,tipo);e=ate(80/3.6).first;double r0=e.rumo;
  for(int i=0;i<10;i++)passo(.01,.3,1,false);for(int i=0;i<100;i++)e=passo(.01,.3,0,false);double toque=(e.rumo-r0)*57.2958;
  // Curva de 90 grados a 60 km/h: freno de mano hasta girar 60 y después gas.
  iniciar(0,0,0,tipo);e=ate(60/3.6).first;r0=e.rumo;double t=0,pico=0,giro=0;double ant=e.rumo;
  while(giro<1.5708&&t<6){bool m=giro<1.05;e=passo(.01,m?0:1,giro<1.48?1:0,m);giro+=std::remainder(e.rumo-ant,6.283185307);ant=e.rumo;t+=.01;pico=std::max(pico,std::abs(e.deriva));}
  double hbv=std::hypot(e.vel,std::tan(e.deriva)*e.vel)*3.6;
  double volta=0;while((std::abs(e.deriva)>.05||volta<.1)&&volta<5){e=passo(.01,1,0,false);volta+=.01;giro+=std::remainder(e.rumo-ant,6.283185307);ant=e.rumo;}
  printf("%-10s %5.2f %5.0f %6.2f | %4.1f %4.1f %4.1f %4.1f | %5.1f %5.1f %5.1f | %5.1f | %5.2f %5.1f %5.1f | %5.2f %5.1f %6.2f %5.2f %5.0f\n",nome,t100,vmax,freio,est[0],est[1],est[2],est[3],raio[1],raio[2],raio[3],toque,t,hbv,pico*57.3,volta,rolag*57.3,arfF*57.3,arfA*57.3,giro*57.3);
 }
}
