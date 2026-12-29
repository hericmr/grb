// Relógio único do jogo. Não volta no tempo e não depende da taxa de quadros.
#include <algorithm>
#include <chrono>
#include <vector>
#include <thread>
using namespace std;
namespace desempenho {
constexpr int FPS_ALVO=60,FPS_ECONOMICO=30;
constexpr double DELTA_MAXIMO=.060; // Depois de um engasgo, recupera no máximo isto.
constexpr double PASSO_FISICA=.010; // Os 100 passos por segundo que a condução já usava.
struct Relogio{
 using Base=chrono::steady_clock;
 Base::time_point anterior=Base::now(),inicio=anterior;
 static double segundos(Base::duration d){return chrono::duration<double>(d).count();}
 // Tempo de jogo deste quadro, em segundos.
 double quadro(double maximo=DELTA_MAXIMO){
  auto agora=Base::now();double dt=segundos(agora-anterior);
  anterior=inicio=agora;return clamp(dt,0.,maximo);
 }
 // Depois de uma pausa longa, o tempo parado não entra no jogo.
 void zerar(){anterior=inicio=Base::now();}
 double gasto()const{return segundos(Base::now()-inicio);}
 // Dorme só o que falta para completar o intervalo, com precisão abaixo de 1 ms.
 void completar(double intervalo)const{
  double falta=intervalo-gasto();
  if(falta>0)this_thread::sleep_for(chrono::duration<double>(falta));
 }
};
}
