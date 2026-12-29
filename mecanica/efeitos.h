// Sons curtos de passos, batida e freada, e a tremida da câmera.
// O SDL mistura aqui. No navegador, jogo.js toca as mesmas amostras.
namespace efeitos {
enum Som {Passo,Batida,Freada,Buzina,Campainha,Total};
constexpr int taxa=16000,tamanho[Total]={taxa*12/100,taxa*7/10,taxa*2,taxa/2,taxa*6/10};
array<vector<float>,Total> sons;
double tremor=0,ultimaBatida=-9;
atomic<float> passo{0},batida{0},freada{0},campainha{0};
void preparar(){
 if(!sons[0].empty())return;
 unsigned rng=1571;double grave=0,medio=0,fase=0;
 for(int s=0;s<Total;s++){
  sons[s].resize(tamanho[s]);
  for(int i=0;i<tamanho[s];i++){
   double t=double(i)/taxa;
   rng=rng*1664525u+1013904223u;double r=rng/2147483648.-1;
   grave+=.07*(r-grave);medio+=.32*(r-medio);
   double v=0;
   if(s==Passo)v=(1.1*grave+.25*medio)*exp(-t*42);
   if(s==Batida)v=(1.5*grave+.75*medio)*exp(-t*9)+.45*sin(2*PI*(74*t-28*t*t))*exp(-t*11);
   if(s==Freada){
    // A frequência oscila um número inteiro de vezes para o laço emendar.
    fase+=2*PI*(760+45*sin(2*PI*3.5*t))/taxa;
    v=.17*sin(fase)+.09*sin(2*fase)+.2*(medio-grave);
    v*=min(1.,min(i,tamanho[s]-1-i)/160.);
   }
   // Duas notas com poucos harmônicos. Cabem inteiras em meio segundo, para o laço emendar.
   if(s==Buzina){
    for(double nota:{392.,494.})for(int h=1;h<6;h++)v+=.15*sin(2*PI*nota*h*t+h)/(h*(h%2?1.:1.7));
    sons[s][i]=v;continue;
   }
   if(s==Campainha)for(double x:{0.,.14}){double u=t-x;if(u>0)v+=(.2*sin(2*PI*2640*u)+.12*sin(2*PI*3960*u)+.07*sin(2*PI*5300*u))*exp(-u*13);}
   sons[s][i]=v*min(1.,i/16.);
  }
 }
}
void pisar(double forca){passo=float(clamp(forca,.05,1.));}
void bater(double impacto){
 if(impacto<2||elapsed-ultimaBatida<.3)return;
 ultimaBatida=elapsed;
 double f=clamp(impacto/20,.12,1.);
 batida=float(f);tremor=max(tremor,f);
}
// Afastamento da câmera, em metros, para os lados e para cima.
P tremida(double dt){
 if(elapsed<ultimaBatida)ultimaBatida=-9;
 tremor*=exp(-dt*6);if(tremor<.004)tremor=0;
 return {.09*tremor*sin(elapsed*71),.07*tremor*sin(elapsed*93+1)};
}
#ifndef SANTOS_WEB
atomic<bool> silencio{true};
// Três buzinas de motoristas ao mesmo tempo e a de quem joga. O jogo escreve o volume por último.
struct Voz{atomic<float> volume{0},tom{1},duracao{0};} vozes[3];
atomic<float> buzinaJogador{0},tomBuzina{1};
void misturarBuzinas(float *saida,int n){
 static double pos_[4]{};static float resta[3]{},forca[3]{},tom[3]{},ganho[4]{};
 for(int k=0;k<3;k++)if(resta[k]<=0&&ganho[k]<.001f)if(float v=vozes[k].volume.exchange(0)){forca[k]=v;tom[k]=vozes[k].tom;resta[k]=vozes[k].duracao;}
 for(int i=0;i<n;i++)for(int k=0;k<4;k++){
  bool toca=k<3?resta[k]>0:true;float alvo=silencio?0:k<3?(toca?forca[k]:0):buzinaJogador.load();
  if(k<3&&resta[k]>0)resta[k]-=1/48000.f;
  ganho[k]+=.004f*(alvo-ganho[k]);if(ganho[k]<.0005f)continue;
  pos_[k]=fmod(pos_[k]+taxa/48000.*(k<3?tom[k]:tomBuzina.load()),double(tamanho[Buzina]));
  saida[i]+=sons[Buzina][int(pos_[k])]*ganho[k];
 }
}
void misturar(float *saida,int n){
 static double posicao[Total]={1e9,1e9,0,1e9,1e9};static float volume[Total]{};
 misturarBuzinas(saida,n);
 if(float v=campainha.exchange(0)){posicao[Campainha]=0;volume[Campainha]=v;}
 if(float v=passo.exchange(0)){posicao[Passo]=0;volume[Passo]=v*.22f;}
 if(float v=batida.exchange(0)){posicao[Batida]=0;volume[Batida]=v*.75f;}
 bool mudo=silencio;float alvo=mudo?0:freada.load()*.3f;
 for(int i=0;i<n;i++){
  volume[Freada]+=.0009f*(alvo-volume[Freada]);
  for(int s=0;s<Total;s++){
   if(posicao[s]>=tamanho[s]){if(s!=Freada)continue;posicao[s]=0;}
   if(!mudo||s==Freada)saida[i]+=sons[s][int(posicao[s])]*volume[s];
   posicao[s]+=taxa/48000.;
  }
 }
}
#endif
}
