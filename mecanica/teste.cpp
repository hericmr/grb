#include "fisica.h"
#include "tipos_veiculo.h"
#include <cassert>
#include <cmath>
#include <iostream>
int main(){
 auto andar=[](int n,int pedal,int direcao=0,bool mao=false){
  fisica::Estado e;
  while(n--){
   e=fisica::passo(.01,pedal,direcao,mao);
   assert(std::isfinite(e.vel+e.x+e.y+e.altura+e.rolagem));
  }
  return e;
 };
 const int todos[]={0,1,2,gol::tipo,celta::tipo,0x1d86ae,0xf7f1e0,0xf1ae26,0x41526b,0x8f4541,0x235954,0x313945,guarda::tipo,
  frota::base+0,frota::base+1,frota::base+2,frota::base+3,frota::base+4,frota::base+5,frota::base+6,frota::base+7,frota::base+8};
 fisica::iniciar(0,0,0);
 auto a=andar(300,1);
 assert(a.vel>12&&a.x>20&&std::abs(a.y)<1);
 assert(a.rodas[0].altura!=a.rodas[2].altura);
 auto curva=andar(30,1,1);
 assert(curva.rumo>.02&&curva.rodas[0].esterco>0&&curva.rodas[2].esterco==0);
 auto freio=andar(80,0,0,true);
 assert(freio.vel<a.vel);
 fisica::iniciar(0,0,0);
 assert(andar(180,-1).vel<-2);
 fisica::iniciar(0,0,0,1);
 auto esportivo=andar(200,1);
 fisica::iniciar(0,0,0,2);
 assert(andar(200,1).vel<esportivo.vel);
 // Em piso plano, medir cada modelo após 35 s de aceleração e em curva a 108 km/h.
 struct Caso{int tipo,kmh;double graus;}; // tope de esterzo propio de cada vehículo
 for(auto caso:{Caso{0,195,37.8},Caso{1,225,40.1},Caso{2,165,33.2},Caso{gol::tipo,218,41.3},Caso{celta::tipo,178,43},Caso{0x1d86ae,172,44.1},
                Caso{0xf7f1e0,180,37.2},Caso{0xf1ae26,208,40.1},Caso{0x41526b,186,36.1},Caso{0x8f4541,164,34.4},
                Caso{0x235954,175,34.4},Caso{0x313945,196,35.5},Caso{guarda::tipo,195,37.2},
                Caso{frota::base+frota::Uno,168,43.54},Caso{frota::base+frota::Civic,206,39.53},Caso{frota::base+frota::Corolla,196,37.24},Caso{frota::base+frota::Hilux,176,32.66},Caso{frota::base+frota::Kombi,132,35.52},Caso{frota::base+frota::BMW,214,40.68},Caso{frota::base+frota::Porsche,238,38.96},Caso{frota::base+frota::Palio,174,42.40},Caso{frota::base+frota::Camaro,232,36.10}}){
  fisica::iniciar(0,0,0,caso.tipo);
  assert(std::abs(andar(40,0,1).rodas[0].esterco*57.29578-caso.graus)<.1);
  fisica::iniciar(0,0,0,caso.tipo);
  auto fim=andar(3500,1);
  assert(std::abs(fim.vel*3.6-caso.kmh)<1);
  for(int i=0;i<300;i++){
   fim=andar(1,1,i<150?1:-1);
   assert(std::abs(fim.rolagem)<.2);
  }
  fisica::iniciar(0,0,0,caso.tipo);
  auto e=andar(1,1);
  for(int i=0;i<1800&&e.vel<30;i++)e=andar(1,1);
  assert(e.vel>=30);
  for(int i=0;i<200;i++){
   auto ant=e;
   e=andar(1,e.vel<30,1);
   double lateral=((e.y-ant.y)*std::cos(e.rumo)-(e.x-ant.x)*std::sin(e.rumo))/.01;
   assert(std::abs(lateral)<1.2&&std::abs(e.rolagem)<.2);
  }
  if(caso.tipo==1||caso.tipo==0x1d86ae)assert(e.rumo>.90);
  assert(std::abs(andar(20,0).rodas[0].esterco)<.001);
 }
 fisica::iniciar(0,0,0,gol::tipo);
 auto golAceleracao=andar(300,1).vel;
 fisica::iniciar(0,0,0,0x1d86ae);
 assert(golAceleracao>andar(300,1).vel);
 auto distanciaFreio=[](int tipo){
  fisica::iniciar(0,0,0,tipo);
  fisica::Estado e;int passos=0;
  while(e.vel<30&&passos++<2000)e=fisica::passo(.01,1,0,false);
  double inicio=e.x;passos=0;
  while(e.vel>.5&&passos++<1000)e=fisica::passo(.01,-1,0,false);
  assert(passos<1000);
  return std::pair<double,int>{e.x-inicio,passos};
 };
 auto freioGol=distanciaFreio(gol::tipo),freioCompacto=distanciaFreio(0x1d86ae);
 assert(freioGol.first<freioCompacto.first&&freioGol.second<freioCompacto.second);
 // Freio de mão com volante solta a traseira. Com gás e volante ela continua
 // solta sem rodar. Sem volante, o carro se alinha.
 for(int tipo:todos)for(int lado:{-1,1})for(double inicio:{17.,27.}){
  fisica::iniciar(0,0,0,tipo);auto e=andar(1,1);
  for(int i=0;i<3000&&e.vel<inicio;i++)e=andar(1,1);
  andar(50,0,lado,true);double pico=0;
  for(int i=0;i<150;i++){e=andar(1,1,lado);pico=std::max(pico,std::abs(e.deriva));}
  assert(e.deriva*lado>.35&&pico<1.05&&e.vel>4);
  e=andar(200,1);assert(std::abs(e.deriva)<.05&&e.solto==0);
 }
 // De 100 km/h, todos param em menos de 32 m.
 for(int tipo:todos){
  fisica::iniciar(0,0,0,tipo);auto e=andar(1,1);
  while(e.vel<100/3.6)e=andar(1,1);
  double x=e.x;while(e.vel>.5)e=andar(1,-1);
  assert(e.x-x<32&&std::abs(e.y)<1);
 }
 // Todos: contravolante o soltar recupera el derrape, y ninguno trompea solo con gas.
 for(int tipo:todos)for(double inicio:{12.,20.,30.}){
  fisica::iniciar(0,0,0,tipo);auto e=andar(1,1);
  for(int i=0;i<3000&&e.vel<inicio;i++)e=andar(1,1);
  double pico=0;for(int i=0;i<300;i++){e=andar(1,1,1);pico=std::max(pico,std::abs(e.deriva));}
  assert(pico<.75&&std::abs(e.rolagem)<.2);
  andar(40,0,1,true);e=andar(60,1,-1);e=andar(150,0);assert(std::abs(e.deriva)<.06);
 }
 // Los ajustes de la consola siguen mandando sobre el perfil.
 fisica::Ajustes op;op.esterco=44;op.resposta=5.5f;op.retorno=9;op.reducao=.85f;op.frente=.4f;op.troca=.1f;
 fisica::iniciar(0,0,0,gol::tipo,op);assert(std::abs(andar(60,0,1).rodas[0].esterco*57.29578-44)<.1);
 fisica::iniciar(0,0,0);
 fisica::Obstaculo obst{15,0,0,0,4.5,1.9};fisica::vizinhos(&obst,1);
 assert(andar(300,1).x<11);
 fisica::iniciar(0,0,0);andar(80,0);fisica::bater(0,0,0,7);
 assert(std::abs(andar(60,0).rolagem)>1);
 fisica::iniciar(0,0,0);
 fisica::bater(-22000,0,0,0);
 assert(andar(100,0).altura>-.1);
 std::cout<<"Jolt OK: direção, suspensão, freio, ré, perfis, colisão, capotamento e terreno ampliado\n";
}
