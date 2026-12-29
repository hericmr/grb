// Índices compartilhados pela câmera, pelo personagem e pelas salas.
namespace armas {
struct Perfil {const char *nome;int capacidade,dano;double intervalo,alcance,apoio,altura,espalhamento,recuo,recuoLateral;};
constexpr Perfil modelos[]={
 {"Desarmado",0,0,0,0,0,0,0,0,0},
 {"Pistola",12,34,.32,56,.03,.085,.010,.018,.006},
 {"P90",30,17,.096,43,.145,.065,.018,.010,.010},
 {"Revólver",6,48,.48,52,.03,.082,.012,.026,.008},
 {"Escopeta",6,74,.81,23,.26,.062,.055,.032,.018},
 {"Rifle",10,42,.36,72,.28,.067,.008,.020,.008},
 {"Rifle de precisão",5,85,1.12,98,.28,.066,.004,.028,.005}
};
constexpr int total=int(size(modelos))-1;
double desenhar(int id){
 static tatica::Malha<total> malhas("armas",false);
 auto &m=malhas.partes[id-1];
 glCallList(m.lista);
 return m.x; // distância do punho até a saída do cano
}
}
