#pragma once
#include <array>
namespace fisica {
struct Roda {double altura=0,giro=0,esterco=0;};
struct Estado {
 double x=0,y=0,rumo=0,vel=0,altura=0,rolagem=0,arfagem=0,rpm=0;
 int marcha=0;
 double chiado=0,motor=.55; // cuánto chirrían los neumáticos y par por kilo
 double deriva=0,solto=0; // ângulo da derrapagem e quanto a traseira está solta
 std::array<Roda,4> rodas{};
};
struct Obstaculo {double x,y,rumo,vel,comprimento,largura;};
// Cero (o -1 en frente y centro) deja el valor propio de cada vehículo.
struct Ajustes {
 float velocidade=0,esterco=0,massa=0,torque=0,suspensao=0;
 float aceleracao=1,gravidade=9.81f,aderencia=1,derrapagem=1,tracao=1,freio=1,mao=1;
 float amortecimento=0,retorno=0,resposta=0,reducao=1,re=43.2f,frente=-1;
 float arrasto=.05f,rebote=.12f,centro=-1,troca=0;
};
void iniciar(double x,double y,double rumo,int tipo=0,const Ajustes &ajustes={});
void ajustar(int tipo,const Ajustes &ajustes);
void vizinhos(const Obstaculo* dados,int n);
// Pedal e volante vão de -1 a 1.
Estado passo(double dt,double pedal,double volante,bool mao);
void bater(double x,double y,double a,double impulso);
void parar();
}
