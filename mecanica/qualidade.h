// Perfis gráficos. O perfil Alto é o jogo como sempre foi.
// Quantidade de gente e de carros só muda no jogo solo: na sala, todos veem a mesma cidade.
namespace qualidade {
enum Sombra{Simples,Media,Completa};
struct Perfil{
 const char *nome;int fps;
 double resolucao,veiculos,pedestres,detalhe,particulas;
 Sombra sombra;
 double memoria,carga; // MB de texturas e ms de carregamento por quadro.
};
constexpr Perfil perfis[]={
 {"Econômico",30,.70,.60,.50,.60,.40,Simples,128,1},
 {"Equilibrado",60,.85,.85,.80,.85,.75,Media,256,2},
 {"Alto",60,1,1,1,1,1,Completa,512,3},
};
int atual=2;
double memoriaMaxima=512; // Os celulares pedem um teto menor.
const Perfil &perfil(){return perfis[atual];}
double alcanceSombra(){return perfil().sombra==Completa?1.:perfil().sombra==Media?.85:.6;}
double limiteTexturas(){return min(perfil().memoria,memoriaMaxima)*1048576;}
}
// O que é preparado aos poucos: quadras, prédios distantes e monumentos.
namespace streaming {
double gasto=0;int feitos=0,prontos=0;
void novoQuadro(){gasto=0;feitos=0;}
// Sempre sai pelo menos um por quadro, para nada ficar esperando para sempre.
bool cabe(){return !feitos||gasto<qualidade::perfil().carga;}
struct Trabalho{
 chrono::steady_clock::time_point inicio=chrono::steady_clock::now();
 ~Trabalho(){gasto+=chrono::duration<double,milli>(chrono::steady_clock::now()-inicio).count();feitos++;prontos++;}
};
}
