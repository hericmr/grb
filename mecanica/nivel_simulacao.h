// Quanto mais longe do jogador, menos vezes por segundo cada um decide o que fazer.
// O movimento continua em todos os passos: só a decisão é espaçada.
namespace nivel {
constexpr double LIMITES[]={40.,100.,200.,500.};
constexpr double HISTERESE=6.; // Metros a mais ou a menos para trocar de nível.
constexpr double INTERVALO[]={0.,1/30.,1/15.,1/5.,1/5.};
inline int escolher(int atual,double distancia){
 while(atual<4&&distancia>LIMITES[atual]+HISTERESE)atual++;
 while(atual>0&&distancia<LIMITES[atual-1]-HISTERESE)atual--;
 return atual;
}
// Decide se é hora de olhar de novo. O índice espalha o trabalho entre os quadros.
struct Ritmo{
 int nivel=0;double espera=0,livre=60;
 bool olhar(double distancia,double dt,size_t indice){
  int antes=nivel;nivel=escolher(nivel,distancia);
  if(!nivel)return true;
  espera-=dt;
  if(nivel<antes||espera<=0){
   espera=max(0.,espera)+INTERVALO[nivel];
   if(nivel!=antes)espera*=.4+.6*double(indice%7)/6;
   return true;
  }
  return false;
 }
};
bool espacar=true; // Desligado, todos decidem em todos os passos.
}
