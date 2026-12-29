// Asfalto, cimento, ladrilhos e detalhes de rua gerados na carga, sem arquivos de imagem.
namespace pisos {
using fachadas::Imagem;
GLuint asfalto,cimento,ladrilho,pedra,detalhes;
// Valor estável por posição, igual em todas as partidas.
unsigned sorte(P p,unsigned sal=0){
 unsigned h=unsigned(int(floor(p.x)))*73856093u^unsigned(int(floor(p.y)))*19349663u^sal*83492791u;
 h^=h>>13;h*=1274126177u;return h^h>>16;
}
void trinca(Imagem &im,mt19937 &rng,int passos,double k){
 int L=im.largura;double x=rng()%L,y=rng()%L,rumo=(rng()%628)*.01;
 for(int i=0;i<passos;i++){
  int a=(int(x)%L+L)%L,b=(int(y)%L+L)%L;im.escurecer(a,b,a+1+(i%3==0),b+1,k);
  rumo+=.5*(double(rng()%2001)/1000-1);x+=cos(rumo);y+=sin(rumo);
 }
}
// Brita fina com pontos claros e escuros. O tom médio é o do granito usado antes.
GLuint montarAsfalto(){
 constexpr int L=512;Imagem im(L,L,0x81807e);mt19937 rng(646);
 for(int i=0;i<30000;i++){int x=rng()%L,y=rng()%L;im.escurecer(x,y,x+1+rng()%2,y+1,rng()%5<3?.80:1.26);}
 for(int i=0;i<5;i++)trinca(im,rng,60+rng()%90,.74);
 im.sujar(31,.075);return fachadas::enviar(im);
}
GLuint montarCimento(){
 constexpr int L=256;Imagem im(L,L,0xefece6);mt19937 rng(1812);
 for(int i=0;i<L;i+=L/2){im.escurecer(0,i,L,i+3,.70);im.escurecer(i,0,i+3,L,.70);im.escurecer(0,i+3,L,i+5,1.05);}
 for(int i=0;i<3;i++)trinca(im,rng,60+rng()%60,.76);
 im.sujar(5,.055);return fachadas::enviar(im);
}
// Ladrilho hidráulico de 20 cm com nove gomos.
GLuint montarLadrilho(){
 constexpr int L=256,T=64;Imagem im(L,L,0xf0ece2);
 for(int j=0;j<L/T;j++)for(int i=0;i<L/T;i++){
  int x=i*T,y=j*T;im.escurecer(x,y,x+T,y+T,.95+.025*((i*3+j*5)%4));
  for(int a=0;a<3;a++)for(int b=0;b<3;b++){
   int u=x+3+a*20,w=y+3+b*20;im.escurecer(u,w,u+18,w+2,.80);im.escurecer(u+16,w,u+18,w+18,.84);im.escurecer(u,w+16,u+16,w+18,1.06);
  }
  im.escurecer(x,y,x+T,y+2,.66);im.escurecer(x,y,x+2,y+T,.66);
 }
 im.sujar(17,.03);return fachadas::enviar(im);
}
// Placas irregulares de pedra, com junta escura.
GLuint montarPedra(){
 constexpr int L=256,G=5;Imagem im(L,L,0xe9e3d8);mt19937 rng(404);
 vector<P> c;for(int j=0;j<G;j++)for(int i=0;i<G;i++)c.push_back({(i+.15+.7*(rng()%100)/100.)*L/G,(j+.15+.7*(rng()%100)/100.)*L/G});
 for(int y=0;y<L;y++)for(int x=0;x<L;x++){
  double a=1e9,b=1e9;int qual=0;
  for(size_t k=0;k<c.size();k++){
   double dx=abs(x-c[k].x),dy=abs(y-c[k].y);dx=min(dx,L-dx);dy=min(dy,L-dy);double d=hypot(dx,dy);
   if(d<a){b=a;a=d;qual=int(k);}else b=min(b,d);
  }
  im.escurecer(x,y,x+1,y+1,b-a<3?.66:.90+.035*(qual*7%5));
 }
 im.sujar(23,.035);return fachadas::enviar(im);
}
// Oito desenhos recortados: tampa redonda, tampa quadrada, dois remendos, duas selagens, óleo e remendo claro.
GLuint montarDetalhes(){
 constexpr int T=128;Imagem im(T*4,T*2,0x3b3a3b);mt19937 rng(909);
 for(size_t i=3;i<im.px.size();i+=4)im.px[i]=0;
 auto por=[&](int n,int x,int y,int cor,double k=1){
  if(x<0||y<0||x>=T||y>=T)return;
  int X=n%4*T+x,Y=n/4*T+y;im.ponto(X,Y,cor,k);im.px[4*(Y*im.largura+X)+3]=255;
 };
 for(int y=0;y<T;y++)for(int x=0;x<T;x++){
  double dx=x-63.5,dy=y-63.5,d=hypot(dx,dy);double grao=.90+.2*(rng()%100)/100;
  if(d<61){
   bool aro=d>52,friso=(x/7+y/7)%2;por(0,x,y,aro?0x4a4745:0x5d5954,(aro?1:friso?1.10:.78)*grao);
   if(d>49&&d<52)por(0,x,y,0x201f20);
  }
  if(abs(dx)<60&&abs(dy)<44){
   bool aro=abs(dx)>53||abs(dy)>37;por(1,x,y,aro?0x8b8881:0x5a5753,(aro?1:(x+y)/6%2?1.08:.82)*grao);
   if(abs(dx)<1.5&&!aro)por(1,x,y,0x1f1e1f);
  }
  for(int n:{2,3,7}){
   double ondula=3*sin(x*.13+n)+2.4*sin(y*.17+n*2)+1.4*sin((x+y)*.31);
   double folga=min(60-abs(dx)-.35*ondula,60-abs(dy)+.35*ondula);
   if(folga<=0)continue;
   double g=.80+.4*(rng()%100)/100;
   if(folga<4)por(n,x,y,0x2b2a2c,g);else por(n,x,y,n==7?0x85827d:n==2?0x4b494b:0x575453,g);
  }
  if(d<48+8*sin(atan2(dy,dx)*3)&&int(rng()%100)<int(92*(1-d/62)))por(6,x,y,0x353337,.9+.2*(rng()%100)/100);
 }
 // Selagem de piche: um traço sinuoso com ramos.
 for(int n:{4,5})for(int ramo=0;ramo<2;ramo++){
  double x=ramo?30+rng()%70:64,y=ramo?20+rng()%60:0,rumo=ramo?(rng()%2?.6:2.4):PI/2;
  for(int i=0;i<(ramo?60:190)&&y<T;i++){
   for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++)if(a*a+b*b<6)por(n,int(x)+a,int(y)+b,0x2e2d30,1);
   rumo+=.24*(double(rng()%2001)/1000-1);if(!ramo)rumo+=(PI/2-rumo)*.10;x+=cos(rumo);y+=sin(rumo);
  }
 }
 return fachadas::enviar(im);
}
void iniciar(){asfalto=montarAsfalto();cimento=montarCimento();ladrilho=montarLadrilho();pedra=montarPedra();detalhes=montarDetalhes();}

// Calçadas mudam de acabamento por trecho, como nos lotes da cidade.
struct Passeio{GLuint textura;double escala;int cor;};
constexpr int tipos=4;
Passeio passeio(int tipo,GLuint lajota){
 switch(tipo){
  case 1:return {cimento,3.0,0xd8d4ca};
  case 2:return {ladrilho,.9,0xe2d8c5};
  case 3:return {pedra,2.6,0xdccfbb};
  default:return {lajota,2.4,0xdedacf};
 }
}
int tipoPasseio(P p){constexpr int lista[]={0,1,2,0,3,1,0,2};return lista[sorte({p.x/22,p.y/22},7)%8];}
}
