// Camadas mono repetíveis, compartilhadas pelo SDL e pelo Web Audio.
namespace ambiente {
enum Canal {Mar,Trafego,Aves,Porto,Chuva,Recinto,Total};
constexpr int taxa=16000,n=taxa*12;
array<array<float,n>,Total> sons{};
void preparar(){
 static bool pronto=false;if(pronto)return;pronto=true;
 unsigned rng=719;
 double grave=0,medio=0,agudo=0;
 for(int i=0;i<n;i++){
  double t=double(i)/taxa;
  rng=rng*1664525u+1013904223u;
  double r=rng/2147483648.-1;
  grave+=.026*(r-grave);medio+=.18*(r-medio);agudo+=.51*(r-agudo);
  double onda=.55+.35*sin(PI*t/3)+.1*sin(PI*t/2);
  sons[Mar][i]=(.26*medio+.23*grave+.033*r)*onda;
  double u=t-5.5,passagem=exp(-.39*u*u);
  sons[Trafego][i]=.21*grave+passagem*(.097*medio+.033*sin(2*PI*(112*u-4*u*u)));
  double b=fmod(t,4.);
  for(double inicio:{.53,.77,1.18}){
   double x=b-inicio;
   if(x>0&&x<.15)sons[Aves][i]+=.033*sin(PI*x/.15)*sin(2*PI*(1880*x+2300*x*x));
  }
  sons[Porto][i]=.22*grave+.039*exp(-2.4*u*u)*(sin(2*PI*174*t)+.67*sin(2*PI*207*t));
  sons[Chuva][i]=.068*agudo+.056*medio+.024*r;
  sons[Recinto][i]=.069*grave+.011*sin(2*PI*60*t)+.009*sin(2*PI*123*t);
  for(auto &canal:sons)canal[i]*=min(1.,min(i,n-1-i)/400.);
 }
}
array<float,Total> mix(){
 array<float,Total> g{};
 if(muted||paused||showMap||!myHP)return g;
 if(interior){g[Recinto]=interior==1?.75:.4;return g;}
 auto clima=cidade::tempo(elapsed);
 unsigned codigo=0;for(unsigned char c:area)codigo=codigo*31+c;
 bool porto=area.find("Porto")!=string::npos||area=="Ponta da Praia"||area=="Estuário"||area=="Valongo";
 bool centro=area=="Centro"||area=="Gonzaga"||area=="Vila Mathias";
 double costa=clamp(1.-terreno::distanciaMar(pos)/155.,0.,1.);
 g[Mar]=.83*costa;
 g[Trafego]=(centro?.86:.25+.025*(codigo%13))*(1-.7*costa)*(1-.65*clima.noite);
 g[Aves]=(area.find("Morro")==0?.95:.23+.036*(codigo%14))*(1-clima.noite)*(1-clima.chuva);
 g[Porto]=porto?.87:0;
 g[Chuva]=clima.chuva;
 return g;
}
#ifndef SANTOS_WEB
array<atomic<float>,Total> alvo{};
void atualizar(bool silencio){
 auto g=mix();for(int k=0;k<Total;k++)alvo[k]=silencio?0.f:g[k];
}
void misturar(float *saida,int tamanho){
 static int fase=0;static float ganho[Total]{};
 for(int i=0;i<tamanho;i++){
  for(int k=0;k<Total;k++){
   ganho[k]+=.00032f*(alvo[k].load(memory_order_relaxed)-ganho[k]);
   saida[i]+=sons[k][fase/3]*ganho[k];
  }
  fase=(fase+1)%(n*3);
 }
}
#endif
}
