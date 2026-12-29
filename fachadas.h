// Fachadas, lojas e letreiros gerados na carga. Nenhum arquivo de imagem é preciso.
// Cada textura cobre 2 x 2 janelas, para cortinas e aparelhos de ar não se repetirem em todas.
// Toda abertura contém o retângulo usado pelas janelas acesas de noturno.h.
namespace fachadas {
enum Estilo{Simples,Sacada,Faixa,Pilastra,Cobogo,Pastilha,Veneziana,Grade,total};
constexpr int N=256,M=128;
struct Imagem {
 int largura,altura;vector<unsigned char> px;
 Imagem(int l,int a,int cor):largura(l),altura(a),px(l*a*4,255){ret(0,0,l,a,cor);}
 void ponto(int x,int y,int cor,double k=1){
  if(x<0||y<0||x>=largura||y>=altura)return;
  auto *p=&px[4*(y*largura+x)];
  for(int c=0;c<3;c++)p[c]=(unsigned char)clamp(((cor>>(16-8*c))&255)*k,0.,255.);
 }
 void ret(int x0,int y0,int x1,int y1,int cor,double baixo=1,double alto=1){
  for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++)ponto(x,y,cor,baixo+(alto-baixo)*(y-y0)/max(1,y1-y0));
 }
 void escurecer(int x0,int y0,int x1,int y1,double k){
  for(int y=max(0,y0);y<min(altura,y1);y++)for(int x=max(0,x0);x<min(largura,x1);x++)
   for(int c=0;c<3;c++){auto &q=px[4*(y*largura+x)+c];q=(unsigned char)min(255.,q*k);}
 }
 // Envelhecimento leve, repetido sem emenda.
 void sujar(unsigned semente,double forca){
  mt19937 rng(semente);constexpr int G=16;double g[G*G];
  for(double &v:g)v=double(rng()%2001)/1000-1;
  for(int y=0;y<altura;y++)for(int x=0;x<largura;x++){
   double u=double(x)*G/largura,w=double(y)*G/altura;int i=int(u),j=int(w);u-=i;w-=j;
   auto em=[&](int a,int b){return g[(b%G)*G+a%G];};
   double m=(em(i,j)*(1-u)+em(i+1,j)*u)*(1-w)+(em(i,j+1)*(1-u)+em(i+1,j+1)*u)*w;
   double k=1+forca*(m+.35*(double(rng()%2001)/1000-1));auto *p=&px[4*(y*largura+x)];
   for(int c=0;c<3;c++)p[c]=(unsigned char)clamp(p[c]*k,0.,255.);
  }
 }
};
GLuint enviar(const Imagem &im){
 GLuint id;glGenTextures(1,&id);(glBindTexture)(GL_TEXTURE_2D,id);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 for(auto eixo:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,eixo,GL_REPEAT);
#ifndef SANTOS_WEB
 glTexParameteri(GL_TEXTURE_2D,GL_GENERATE_MIPMAP,GL_TRUE);
#endif
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,im.largura,im.altura,0,GL_RGBA,GL_UNSIGNED_BYTE,im.px.data());
#ifdef SANTOS_WEB
 glGenerateMipmap(GL_TEXTURE_2D);
#endif
 return id;
}
// Vidro com reflexo do céu, cortina e esquadria no meio.
void vidro(Imagem &im,int x0,int y0,int x1,int y1,int tipo,int esquadria){
 im.ret(x0,y0,x1,y1,0x5b7886,.55,1.12);
 if(tipo%3==1)im.ret(x0,y1-(y1-y0)*3/5,x1,y1,0xcdc4b4,.8,.95);
 if(tipo%3==2){im.ret(x0,y0,x0+(x1-x0)/3,y1,0xd8cfbf,.72,.9);im.ret(x1-(x1-x0)/5,y0,x1,y1,0xd8cfbf,.72,.9);}
 im.escurecer(x0,y1-4,x1,y1,.62);
 int m=(x0+x1)/2;im.ret(m-1,y0,m+2,y1,esquadria);
}
void moldura(Imagem &im,int x0,int y0,int x1,int y1,int e,int cor){
 im.ret(x0-e,y0-e,x1+e,y0,cor);im.ret(x0-e,y1,x1+e,y1+e,cor);
 im.ret(x0-e,y0,x0,y1,cor);im.ret(x1,y0,x1+e,y1,cor);
}
GLuint janela(int estilo,int margem){
 Imagem im(N,N,0xf4f2ee);
 for(int j=0;j<2;j++)for(int i=0;i<2;i++){
  int X=i*M,Y=j*M,k=i+2*j,a=X+margem,b=X+M-margem,c=Y+39,d=Y+102;
  auto peitoril=[&]{im.ret(a-6,c-7,b+6,c-2,0xfffdf6);im.escurecer(a-6,c-11,b+6,c-7,.80);};
  auto ar=[&]{im.ret(b-26,c-25,b+2,c-8,0xdedcd4);im.ret(b-23,c-22,b-9,c-11,0x8e8f8c);im.escurecer(b-26,c-28,b+2,c-25,.72);};
  // Laje entre os andares.
  if(estilo!=Pilastra){im.ret(X,Y,X+M,Y+3,0xffffff);im.escurecer(X,Y+M-4,X+M,Y+M,.90);}
  switch(estilo){
  case Sacada:{
   int s=max(3,margem-14),e=X+s,f=X+M-s;
   im.ret(e,Y+8,f,Y+110,0xb9b2a8,.70,.52);           // Fundo da sacada, na sombra.
   vidro(im,X+max(s+4,margem-4),Y+14,X+M-max(s+4,margem-4),Y+103,k,0xe8e6e0);
   im.ret(e-2,Y+4,f+2,Y+12,0xfffdf8);
   if(k%2)im.ret(e,Y+12,f,Y+42,0xd7e0de,.92,1.03);  // Guarda-corpo cheio ou gradeado.
   else for(int x=e;x<f;x+=6)im.ret(x,Y+12,x+2,Y+42,0xe9e6de);
   im.ret(e-2,Y+41,f+2,Y+45,0xfffdf8);
   break;}
  case Faixa:
   im.ret(X,Y+34,X+M,Y+38,0xfffdf6);vidro(im,X,c,X+M,Y+104,k,0x3d474b);
   im.ret(X,c,X+3,Y+104,0xdad6cc);im.ret(X+M*3/4,c,X+M*3/4+2,Y+104,0x3d474b);im.ret(X+M/4,c,X+M/4+2,Y+104,0x3d474b);
   im.escurecer(X,Y+22,X+M,Y+34,.93);
   break;
  case Pilastra:
   im.ret(X+12,Y,X+M-12,c-2,0xd9d0c4,1,.95);vidro(im,X+min(margem,24),c,X+M-min(margem,24),d+4,k,0xf4f2ec);
   im.ret(X,Y,X+9,Y+M,0xffffff);im.ret(X+M-9,Y,X+M,Y+M,0xffffff);
   im.escurecer(X+9,Y,X+13,Y+M,.80);im.escurecer(X+12,d+4,X+M-12,Y+M,.94);
   if(k==2)ar();
   break;
  case Cobogo:
   vidro(im,a,c,b,d,k,0xf4f2ec);peitoril();
   for(int y=Y+20;y<Y+112;y+=8)for(int lado:{0,1}){
    int x0=lado?b+6:X+4,x1=lado?X+M-4:a-6;
    for(int x=x0;x+6<=x1;x+=8)im.ret(x+1,y+1,x+6,y+6,0x8b8378);
   }
   break;
  case Pastilha:
   for(int y=Y+4;y<Y+M;y+=8)im.escurecer(X,y,X+M,y+1,.90);
   for(int x=X;x<X+M;x+=8)im.escurecer(x,Y,x+1,Y+M,.90);
   im.ret(a-3,c-3,b+3,d+3,0xffffff);vidro(im,a,c,b,d,k,0x42494b);peitoril();if(k==1)ar();
   break;
  case Veneziana:{
   int l=(b-a)*2/5;moldura(im,a,c,b,d,4,0xffffff);vidro(im,a,c,b,d,k,0xf6f3ea);peitoril();
   for(int lado:{0,1}){
    int x0=lado?b+4:a-4-l,x1=x0+l;im.ret(x0,c,x1,d,0xa9927a);
    for(int y=c+3;y<d-2;y+=5)im.escurecer(x0+2,y,x1-2,y+2,.74);
   }
   break;}
  case Grade:
   moldura(im,a,c,b,d,3,0xfffdf6);vidro(im,a,c,b,d,k,0xf6f3ea);
   for(int x=a+4;x<b;x+=7)im.ret(x,c,x+2,d,0xe9e6df);
   im.ret(a,c+20,b,c+22,0xe9e6df);im.ret(a,d-20,b,d-18,0xe9e6df);peitoril();
   break;
  default:
   moldura(im,a,c,b,d,4,0xfffcf4);vidro(im,a,c,b,d,k,0xf2efe6);peitoril();if(k==1)ar();
  }
 }
 im.sujar(90+estilo,.022);
 return enviar(im);
}

// Quatro lojas de 3 m de altura: vitrine com porta, porta de aço, vitrine com produtos e prateleiras.
GLuint loja,letreiros;
GLuint montarLoja(){
 Imagem im(512,128,0xe3d9c8);
 for(int i=0;i<4;i++){
  int X=i*128;im.ret(X,0,X+128,10,0x8f8a82);
  im.ret(X+9,10,X+119,110,0x2f3b40);
  if(i==1){
   im.ret(X+9,8,X+119,110,0xa9aeae);
   for(int y=8;y<110;y+=5){im.escurecer(X+9,y,X+119,y+2,.80);im.escurecer(X+9,y+3,X+119,y+4,1.12);}
   im.ret(X+58,10,X+70,14,0x5a5e5e);continue;
  }
  im.ret(X+12,12,X+116,107,0x54717b,.62,1.05);
  if(i==0){
   im.ret(X+46,8,X+82,96,0x3c4a4f,.9,1.1);moldura(im,X+48,10,X+80,94,2,0xd8d5cc);
   im.ret(X+63,10,X+65,94,0xd8d5cc);im.ret(X+60,46,X+62,58,0xf2efe6);
   im.ret(X+18,16,X+40,48,0xb98a54,.7,1);im.ret(X+88,16,X+110,40,0x87a06a,.7,1);
  }else{
   const int tons[]={0xc7583e,0xe0b04a,0x5d8f6d,0x4b79a8,0xd8d2c4,0xa7663f};
   int linhas=i==2?2:4;mt19937 rng(300+i);
   for(int l=0;l<linhas;l++){
    int y=14+l*(i==2?40:22);im.ret(X+14,y,X+114,y+3,0xcfc7b8);
    for(int x=X+17;x<X+110;){int w=(i==2?12:5)+rng()%6,h=(i==2?18:9)+rng()%8;im.ret(x,y+3,min(x+w,X+112),y+3+h,tons[rng()%6],.7,.95);x+=w+(i==2?7:2);}
   }
   im.ret(X+63,12,X+66,107,0xd8d5cc);
  }
  // Reflexo inclinado no vidro.
  for(int y=12;y<107;y++)im.escurecer(X+20+y/3,y,X+30+y/3,y+1,1.18);
  im.ret(X+9,107,X+119,111,0xd8d5cc);
 }
 im.sujar(77,.03);return enviar(im);
}
// Quatro portas de 1,3 x 2,3 m e dois portões de garagem de 2,9 x 2,6 m.
GLuint portas;
GLuint montarPortas(){
 Imagem im(512,128,0xf3eee2);
 const int folhas[]={0x6b4a33,0x8f5f3e,0x3f5b57,0x7a3b30};
 for(int i=0;i<4;i++){
  int X=i*64;im.ret(X+7,0,X+57,119,folhas[i],.88,1.08);
  if(i%2){for(int y:{12,66}){im.escurecer(X+14,y,X+50,y+44,.80);im.ret(X+17,y+3,X+47,y+41,folhas[i],.98,1.05);}}
  else{for(int x=X+15;x<X+55;x+=8)im.escurecer(x,0,x+2,119,.76);im.ret(X+18,74,X+46,108,0x5f7f8a,.7,1.1);}
  im.ret(X+49,52,X+53,60,0xe3cf93);im.ret(X+2,0,X+62,4,0xa39b8d);
 }
 for(int i=0;i<2;i++){
  int X=256+i*128,cor=i?0x7b8889:0xdcd9cf;im.ret(X+6,0,X+122,120,cor,.90,1.06);
  if(i)for(int x=X+10;x<X+120;x+=9)im.escurecer(x,4,x+3,117,.68);
  else for(int y=14;y<118;y+=15)im.escurecer(X+6,y,X+122,y+2,.74);
  im.escurecer(X+6,117,X+122,120,.6);im.ret(X+60,48,X+68,51,0x5a5a56);
 }
 im.sujar(51,.02);return enviar(im);
}
// Letras de 5 x 7 pontos, uma linha por número, de cima para baixo.
const map<char,array<unsigned char,7>> letras={
 {'A',{14,17,17,31,17,17,17}},{'B',{30,17,17,30,17,17,30}},{'C',{14,17,16,16,16,17,14}},{'D',{30,17,17,17,17,17,30}},{'E',{31,16,16,30,16,16,31}},
 {'F',{31,16,16,30,16,16,16}},{'G',{14,17,16,23,17,17,15}},{'H',{17,17,17,31,17,17,17}},{'I',{14,4,4,4,4,4,14}},{'J',{7,2,2,2,2,18,12}},{'K',{17,18,20,24,20,18,17}},
 {'L',{16,16,16,16,16,16,31}},{'M',{17,27,21,21,17,17,17}},{'N',{17,25,21,19,17,17,17}},{'O',{14,17,17,17,17,17,14}},{'P',{30,17,17,30,16,16,16}},
 {'R',{30,17,17,30,20,18,17}},{'S',{15,16,16,14,1,1,30}},{'T',{31,4,4,4,4,4,4}},{'U',{17,17,17,17,17,17,14}},{'V',{17,17,17,17,17,10,4}},{'X',{17,17,10,4,10,17,17}},{'Z',{31,1,2,4,8,16,31}},
 {'Q',{14,17,17,17,21,18,13}},{'W',{17,17,17,21,21,27,17}},{'Y',{17,17,10,4,4,4,4}},{'0',{14,17,19,21,25,17,14}},{'1',{4,12,4,4,4,4,14}},{'2',{14,17,1,6,8,16,31}},{'3',{30,1,1,14,1,1,30}},{'4',{2,6,10,18,31,2,2}},
 {'5',{31,16,30,1,1,17,14}},{'6',{14,16,16,30,17,17,14}},{'7',{31,1,2,4,8,8,8}},{'8',{14,17,17,14,17,17,14}},{'9',{14,17,17,15,1,1,14}},{'&',{12,18,20,8,21,18,13}},{'-',{0,0,0,14,0,0,0}},{'.',{0,0,0,0,0,12,12}},{',',{0,0,0,0,12,4,8}},{'%',{25,25,2,4,8,19,19}}};
// Acentos das letras maiúsculas: segundo byte em UTF-8, letra e as duas linhas acima dela.
struct Acento{char base;unsigned char alto,baixo;};
const map<unsigned char,Acento> acentos={{0x81,{'A',2,4}},{0x82,{'A',4,10}},{0x83,{'A',13,22}},{0x87,{'C',0,0}},{0x89,{'E',2,4}},{0x8a,{'E',4,10}},
 {0x8d,{'I',2,4}},{0x93,{'O',2,4}},{0x94,{'O',4,10}},{0x95,{'O',13,22}},{0x9a,{'U',2,4}}};
// Tipos e nomes vêm de dados/placas.txt, na ordem usada por dados_reais.py.
constexpr int porColuna=42,placas=4*porColuna; // Quatro colunas de placas com 256 x 48 pontos.
struct Tipo{string rotulo;int fundo,letra,primeira,quantas;};
vector<Tipo> tipos;vector<string> nomes;
void carregarPlacas(){
 if(!tipos.empty())return;
 ifstream in("dados/placas.txt");string linha;
 while(getline(in,linha)){
  if(linha.empty()||linha[0]=='#')continue;
  if(linha.back()=='\r')linha.pop_back();
  stringstream campos(linha);string chave,rotulo,fundo,letra,lista,nome;
  getline(campos,chave,';');getline(campos,rotulo,';');getline(campos,fundo,';');getline(campos,letra,';');getline(campos,lista);
  Tipo t{rotulo,int(strtol(fundo.c_str(),nullptr,16)),int(strtol(letra.c_str(),nullptr,16)),int(nomes.size()),0};
  stringstream partes(lista);
  while(getline(partes,nome,'|')&&int(nomes.size())<placas){nomes.push_back(nome);t.quantas++;}
  tipos.push_back(t);
 }
}
void escrever(Imagem &im,const string &texto,int X,int y,int maior,int alto,int cor){
 int n=0;for(unsigned char c:texto)n+=(c&0xc0)!=0x80;
 int largo=clamp(248/max(1,6*n),1,maior),x=X+(256-(6*n-1)*largo)/2;
 auto linha=[&](int bits,int base){for(int b=0;b<5;b++)if(bits>>(4-b)&1)im.ret(x+b*largo,base,x+(b+1)*largo,base+alto,cor);};
 for(size_t i=0;i<texto.size();i++,x+=6*largo){
  char c=texto[i];
  if((unsigned char)c==0xc3&&i+1<texto.size()){
   unsigned char segundo=texto[++i];auto it=acentos.find(segundo);if(it==acentos.end())continue;
   c=it->second.base;linha(it->second.alto,y+8*alto);linha(it->second.baixo,y+7*alto);
   if(segundo==0x87)linha(4,y-alto);
  }
  auto it=letras.find(c);if(it==letras.end())continue;
  for(int l=0;l<7;l++)linha(it->second[l],y+(6-l)*alto);
 }
}
GLuint montarLetreiros(){
 carregarPlacas();
 Imagem im(1024,2048,0xffffff);
 for(auto &t:tipos)for(int k=0;k<t.quantas;k++){
  int i=t.primeira+k,X=(i/porColuna)*256,Y=(i%porColuna)*48;
  // Metade dos nomes inverte as cores do tipo.
  int fundo=k%2?t.letra:t.fundo,letra=k%2?t.fundo:t.letra;
  im.ret(X,Y,X+256,Y+48,fundo,.92,1.06);
  escrever(im,nomes[i],X,Y+20,4,3,letra);escrever(im,t.rotulo,X,Y+3,2,2,letra);
 }
 return enviar(im);
}
// Coordenadas de uma placa. x de 0 a 1 da esquerda para a direita de quem lê.
void coordPlaca(int i,double x,double y){glTexCoord2d((i/porColuna+.004+x*.992)/4,(i%porColuna+.02+y*.96)*48/2048);}
}
