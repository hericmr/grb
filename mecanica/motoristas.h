#pragma once
// Quem está ao volante. Todos os números de comportamento do trânsito ficam nesta tabela.
namespace motoristas {
enum Perfil {Cauteloso,Normal,Apressado,Agressivo,totalPerfis};
struct Jeito{
 const char *nome;
 double ritmo;     // parte da velocidade da via
 double folga;     // metros até o centro do carro da frente, parado na fila
 double segundos;  // distância de segurança, em segundos de viagem
 double acelera;   // m/s²
 double demora;    // segundos até sair depois que o caminho abre
 double paciencia; // segundos parado antes de buzinar
 double espera;    // quanto espera um pedestre decidir atravessar
};
constexpr Jeito jeitos[totalPerfis]={
 {"cauteloso",.80,6.2,1.5,1.7,.95,8.,6.},
 {"normal",.93,5.7,1.1,2.3,.60,5.,4.},
 {"apressado",1.06,5.3,.8,3.0,.35,2.6,2.2},
 {"agressivo",1.14,5.1,.55,3.5,.20,1.5,0.},
};
constexpr double FREIO_SUAVE=3.2,FREIO_FORTE=9.;
const Jeito &jeito(int perfil){return jeitos[clamp(perfil,0,totalPerfis-1)];}
// Por que o carro está segurando. Só alguns motivos justificam a buzina.
enum Motivo {Livre,Sinal,Travessia,Pessoa,Jogador,Fila,Cruzamento,Obstaculo};
}
// Implementados depois, onde a polícia e o som já existem.
struct Sirene{P p,f;};
void juntarSirenes(vector<Sirene>&);
namespace buzina {void motorista(int id,P p,P f,int cor,int motivo,int perfil);void moto(P p,P f);}
