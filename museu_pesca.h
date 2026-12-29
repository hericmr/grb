// Museu de Pesca de Santos (#222) — Ponta da Praia.
// Posição e orientação exatas da planta real (dados/cidade.txt linhas 3327-3328).
// +X segue ao longo da fachada para SE; +Y aponta para a frente (Av. Rei Pelé / mar).
namespace museu_pesca {
const P centro{3450.31,6562.96};
const P anexoCentro{3460.48,6550.80};
const double giro=35.49*PI/180;
const P eixo=dir(giro),frente=eixo.right();
P local(double x,double y){return centro+eixo*x+frente*y;}

bool colisao(P p,double r){
 P d=p-centro;
 if(abs(d.x)>42+r||abs(d.y)>42+r)return false;
 double x=d.dot(eixo),y=d.dot(frente);
 auto ret=[&](double a,double b,double l,double w){
  return hypot(max(0.,abs(x-a)-l/2),max(0.,abs(y-b)-w/2))<=r;
 };
 // Ala principal, corpo central, pavilhões de esquina e anexo traseiro em T.
 return ret(0,.7,48.4,10.)||ret(0,6.78,10.2,2.25)
     ||ret(-27.35,.48,6.3,14.95)||ret(27.35,.48,6.3,14.95)
     ||ret(1.22,-15.7,8.8,22.8);
}

constexpr int creme=0xefe0ba,branco=0xf6f2e7,pedra=0xc6bfb0,telhaEscura=0x8d3520,piso=0xd7cfc0,meioFio=0xb9b09f;
GLuint reboco,telha,janela,porta;

// Painel vertical com UV de textura inteira ou repetida.
void painel(GLuint id,P a,P b,double z0,double z1,double u0=0,double u1=1,double v0=1,double v1=0,double luz=1){
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);color(0xffffff,luz);
 glBegin(GL_QUADS);
 glTexCoord2d(u0,v0);v(a,z0);glTexCoord2d(u1,v0);v(b,z0);
 glTexCoord2d(u1,v1);v(b,z1);glTexCoord2d(u0,v1);v(a,z1);
 glEnd();glDisable(GL_TEXTURE_2D);
}

// Parede externa com reboco repetido na escala métrica.
void paredeReboco(P a,P b,double z0,double z1,double luz=1){
 double l=(b-a).len();
 painel(reboco,a,b,z0,z1,0,l/6.5,0,(z1-z0)/6.5,luz);
}

// Abertura (janela ou porta) deslocada levemente para fora da parede.
void abertura(GLuint id,P a,P b,double t0,double t1,double z0,double z1,double off,double luz=1){
 P d=b-a;double l=d.len();if(l<.01)return;
 P n=d.right()*(off/l);
 // Garante normal sempre coerente com a face passada (a -> b).
 P p0=a+d*t0+n,p1=a+d*t1+n;
 painel(id,p0,p1,z0,z1,0,1,1,0,luz);
}

// Faixa horizontal saliente (embasamento, friso, cimalha) ao longo do segmento.
void faixa(P a,P b,double z0,double z1,double saliencia,int cor,double luz=1){
 P d=b-a;double l=d.len();if(l<.01)return;
 P n=d.right()*(saliencia/l);
 P A=a+n,B=b+n;
 color(cor,luz);quad(A,B,z0,z1);
 color(cor,luz*1.08);glBegin(GL_QUADS);v(a,z1);v(b,z1);v(B,z1);v(A,z1);glEnd();
 color(cor,luz*.72);glBegin(GL_QUADS);v(a,z0);v(b,z0);v(B,z0);v(A,z0);glEnd();
}

// Platibanda com ameias/dentículos brancos alinhados à aresta.
void ameias(P a,P b,double zBase,double off,bool perto){
 faixa(a,b,zBase,zBase+.34,off,branco,1.0);
 double l=(b-a).len();if(l<.6)return;
 P d=b-a,u=d*(1/l),n=u.right();
 double passo=perto?.90:1.70;
 int qtd=max(1,int(l/passo));
 for(int i=0;i<qtd;i++){
  double s=(i+.5)*l/qtd;
  P c=a+u*s,e=c+n*off,p0=c-u*.20,p1=c+u*.20,q0=e-u*.20,q1=e+u*.20;
  color(branco,1.0);quad(q0,q1,zBase+.34,zBase+.62);
  color(branco,.88);quad(p0,p1,zBase+.34,zBase+.62);
  color(branco,.92);quad(p0,q0,zBase+.34,zBase+.62);quad(p1,q1,zBase+.34,zBase+.62);
  color(branco,1.06);glBegin(GL_QUADS);v(p0,zBase+.62);v(p1,zBase+.62);v(q1,zBase+.62);v(q0,zBase+.62);glEnd();
 }
}

// Janelas em arco em 1 ou 2 pavimentos ao longo de um segmento externo.
void serieJanelas(P a,P b,int qtd,double wJan,bool doisAndares,double zT0,double zT1,double zS0,double zS1,double luz,bool perto){
 P d=b-a;double l=d.len();if(l<.2||qtd<1)return;
 double ht=wJan/l;
 for(int i=0;i<qtd;i++){
  double tc=(i+.5)/qtd;
  double t0=tc-ht*.5,t1=tc+ht*.5;
  abertura(janela,a,b,t0,t1,zT0,zT1,.075,luz);
  if(doisAndares)abertura(janela,a,b,t0,t1,zS0,zS1,.075,luz);
  if(perto){
   P n=d.right()*(.11/l);
   P p0=a+d*t0+n,p1=a+d*t1+n;
   color(branco,luz*.95);quad(p0,p1,zT0-.09,zT0);
   if(doisAndares)quad(p0,p1,zS0-.09,zS0);
  }
 }
}

// Pilastras brancas verticais entre os vãos da fachada.
void pilastras(P a,P b,int qtd,double z0,double z1,double off,double luz){
 P d=b-a;double l=d.len();if(l<.5||qtd<1)return;
 P n=d.right()*(off/l),u=d*(.13/l);
 for(int i=0;i<=qtd;i++){
  double t=double(i)/qtd;
  P c=a+d*t+n;
  color(branco,luz*.97);quad(c-u,c+u,z0,z1);
 }
}

void panoTelhado(P a,double za,P b,double zb,P c,double zc,P d,double zd,double luz=1){
 double u=max(1.,(b-a).len()/2.8),vv=max(1.,hypot((d-a).len(),zd-za)/2.8);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,telha);color(0xffffff,luz);
 glBegin(GL_QUADS);
 glTexCoord2d(0,0);v(a,za);
 glTexCoord2d(u,0);v(b,zb);
 glTexCoord2d(u,vv);v(c,zc);
 glTexCoord2d(0,vv);v(d,zd);
 glEnd();glDisable(GL_TEXTURE_2D);
}

void triTelhado(P a,double za,P b,double zb,P c,double zc,double luz=1){
 double u=max(1.,(b-a).len()/2.8),vv=max(1.,hypot((c-(a+b)*.5).len(),zc-za)/2.8);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,telha);color(0xffffff,luz);
 glBegin(GL_TRIANGLES);
 glTexCoord2d(0,0);v(a,za);
 glTexCoord2d(u,0);v(b,zb);
 glTexCoord2d(u*.5,vv);v(c,zc);
 glEnd();glDisable(GL_TEXTURE_2D);
}

// Telhado em quatro águas genérico.
void telhado4Aguas(double x0,double x1,double y0,double y1,double zBeiral,double zCum,double recuo,double luz=1){
 P A{x0,y0},B{x1,y0},C{x1,y1},D{x0,y1};
 double lx=x1-x0,ly=y1-y0;
 if(lx>=ly){
  double rc=min(recuo,lx*.42);
  P R0{x0+rc,(y0+y1)*.5},R1{x1-rc,(y0+y1)*.5};
  panoTelhado(A,zBeiral,B,zBeiral,R1,zCum,R0,zCum,luz*.9);
  panoTelhado(C,zBeiral,D,zBeiral,R0,zCum,R1,zCum,luz*1.04);
  triTelhado(B,zBeiral,C,zBeiral,R1,zCum,luz*.96);
  triTelhado(D,zBeiral,A,zBeiral,R0,zCum,luz*.86);
  ramo(R0,zCum+.05,R1,zCum+.05,.12,.12,telhaEscura,6);
 }else{
  double rc=min(recuo,ly*.42);
  P R0{(x0+x1)*.5,y0+rc},R1{(x0+x1)*.5,y1-rc};
  panoTelhado(B,zBeiral,C,zBeiral,R1,zCum,R0,zCum,luz*.98);
  panoTelhado(D,zBeiral,A,zBeiral,R0,zCum,R1,zCum,luz*.88);
  triTelhado(A,zBeiral,B,zBeiral,R0,zCum,luz*.92);
  triTelhado(C,zBeiral,D,zBeiral,R1,zCum,luz*1.02);
  ramo(R0,zCum+.05,R1,zCum+.05,.12,.12,telhaEscura,6);
 }
}

// Pavilhão de esquina chanfrado (s = -1 esquerda, s = +1 direita).
void pavilhao(int s,bool perto){
 double xi=s*24.2,xo=s*30.5;
 double yF=5.7,yFc=7.75,yB=-7.0;
 // Contorno ordenado com normal externa apontando para fora em cada aresta.
 vector<P> poly;
 if(s<0){
  poly={{xi,yF},{xi-1.45,yFc},{xo+1.45,yFc},{xo,yF},{xo,yB},{xi,yB}};
 }else{
  poly={{xi,yB},{xo,yB},{xo,yF},{xo-1.45,yFc},{xi+1.45,yFc},{xi,yF}};
 }
 // Verifica área com sinal para manter face externa consistente.
 double area=0;
 for(size_t i=0;i<poly.size();i++){P a=poly[i],b=poly[(i+1)%poly.size()];area+=a.x*b.y-b.x*a.y;}
 if(area>0)reverse(poly.begin(),poly.end());

 // Laje superior sob a platibanda
 color(pedra,.9);glBegin(GL_POLYGON);for(P p:poly)v(p,8.82);glEnd();

 // Paredes, frisos, platibanda e janelas em cada face externa do pavilhão
 for(size_t i=0;i<poly.size();i++){
  P a=poly[i],b=poly[(i+1)%poly.size()];
  // Aresta interna ligada à ala principal não recebe janela nem friso
  if(abs(a.x-xi)<.05&&abs(b.x-xi)<.05)continue;
  P n=(b-a).right();double l=(b-a).len();n=n*(1/max(.001,l));
  double luz=.88+.14*n.y+.06*n.x;
  paredeReboco(a,b,.30,8.85,luz);
  faixa(a,b,0,1.05,.09,pedra,luz);
  faixa(a,b,4.42,4.78,.14,branco,luz);
  faixa(a,b,8.42,8.82,.23,branco,luz);
  ameias(a,b,8.82,.15,perto);
  if(l>=5.0){
   // Fachadas laterais e traseira do pavilhão
   int q=l>9.0?4:2;
   serieJanelas(a,b,q,1.25,true,1.25,3.72,5.15,7.62,luz,perto);
   if(perto)pilastras(a,b,q,1.05,8.42,.08,luz);
  }else if(l>=1.8){
   // Faces chanfradas frontais: 1 janela em arco por andar em cada face
   serieJanelas(a,b,1,1.15,true,1.25,3.72,5.15,7.62,luz,perto);
  }
 }
 // Telhado em quatro águas do pavilhão
 double x0=min(xi,xo)+.22,x1=max(xi,xo)-.22;
 telhado4Aguas(x0,x1,yB+.22,yFc-.22,9.02,11.15,3.1,1.0);
}

// Corpo central projetado com 3 arcos, sacada com balaustrada e frontão clássico.
void corpoCentral(bool perto){
 double x0=-5.1,x1=5.1,y0=5.7,y1=7.85;
 P A{x0,y1},B{x1,y1},L0{x0,y0},R0{x1,y0};
 // Face frontal (y = 7.85, normal +Y) — em nosso eixo local d=(B-A) aponta +X, d.right()=(0,+1)=+Y!
 paredeReboco(A,B,.30,9.05,1.02);
 paredeReboco(L0,A,.30,9.05,.90);
 paredeReboco(B,R0,.30,9.05,.94);
 faixa(A,B,0,1.02,.10,pedra,1.02);
 faixa(L0,A,0,1.02,.09,pedra,.90);
 faixa(B,R0,0,1.02,.09,pedra,.94);
 faixa(A,B,4.42,4.78,.16,branco,1.02);
 faixa(L0,A,4.42,4.78,.14,branco,.90);
 faixa(B,R0,4.42,4.78,.14,branco,.94);
 faixa(A,B,8.42,8.88,.25,branco,1.02);
 faixa(L0,A,8.42,8.88,.22,branco,.90);
 faixa(B,R0,8.42,8.88,.22,branco,.94);

 // 3 portas em arco no térreo (central maior)
 abertura(porta,A,B,.09,.31,.38,3.62,.08,1.02);
 abertura(porta,A,B,.37,.63,.38,3.92,.09,1.04);
 abertura(porta,A,B,.69,.91,.38,3.62,.08,1.02);

 // Escadaria frontal e patamar de entrada
 box(0,8.32,.04,7.6,1.15,.16,pedra);
 box(0,8.12,.20,7.2,.80,.18,0xdcd4c4);

 // Sacada projetada com balaustrada no pavimento superior
 box(0,8.28,4.44,8.9,.86,.24,branco);
 box(0,8.65,5.38,8.9,.18,.13,branco);
 if(perto){
  for(int i=0;i<=18;i++){
   double bx=-4.25+i*(8.5/18.);
   box(bx,8.65,4.68,.12,.12,.70,branco);
  }
  for(double sx:{-4.36,4.36}){
   box(sx,8.28,4.68,.16,.84,.70,branco);
  }
  // Pilastras ornamentais do corpo central
  for(double px:{-4.95,-2.95,-1.55,1.55,2.95,4.95}){
   box(px,7.92,.95,.28,.16,7.47,branco);
  }
 }else{
  box(0,8.65,4.68,8.8,.12,.70,branco);
 }

 // Pavimento superior: janela em arco duplo central + 2 arcos simples
 abertura(janela,A,B,.10,.28,5.15,7.65,.08,1.02);
 abertura(janela,A,B,.35,.495,5.15,7.80,.08,1.04);
 abertura(janela,A,B,.505,.65,5.15,7.80,.08,1.04);
 abertura(janela,A,B,.72,.90,5.15,7.65,.08,1.02);

 // Platibanda elevada, arco suave central e frontão clássico triangular
 box(0,7.42,8.88,10.35,.95,1.15,creme);
 box(0,7.96,9.88,10.55,.28,.24,branco);
 // Cimalha em arco suave acima do corpo central (nítida à frente da platibanda)
 glBegin(GL_POLYGON);color(branco,1.03);
 for(int i=0;i<=12;i++){
  double t=-1.+2.*i/12.;
  v({t*2.55,8.05},9.80+.68*cos(t*PI*.5));
 }
 v({2.55,8.05},9.42);v({-2.55,8.05},9.42);
 glEnd();
 // Moldura frontal branca para destacar o corpo central
 for(double sx:{-5.05,5.05})box(sx,7.94,8.88,.24,.18,1.02,branco);
 box(0,8.00,9.02,10.0,.08,.18,branco);
 // Frontão triangular clássico ornamentado
 glBegin(GL_TRIANGLES);
 color(creme,.98);v({-3.65,8.04},10.12);v({3.65,8.04},10.12);v({0,8.04},11.88);
 color(branco,1.05);v({-3.65,7.25},10.12);v({3.65,7.25},10.12);v({0,7.25},11.88);
 glEnd();
 ramo({-3.8,8.08},10.12,{0,8.08},11.96,.18,.18,branco,6);
 ramo({0,8.08},11.96,{3.8,8.08},10.12,.18,.18,branco,6);
 ramo({-3.8,8.08},10.10,{3.8,8.08},10.10,.16,.16,branco,6);
 box(0,7.64,10.12,7.1,.78,.22,branco);
 // Fecha as laterais inclinadas do frontão
 glBegin(GL_QUADS);
 color(branco,.92);v({-3.65,7.25},10.12);v({-3.65,8.04},10.12);v({0,8.04},11.88);v({0,7.25},11.88);
 color(branco,.96);v({3.65,8.04},10.12);v({3.65,7.25},10.12);v({0,7.25},11.88);v({0,8.04},11.88);
 glEnd();
}

// Anexo traseiro perpendicular formando a planta real em T.
void anexoTraseiro(bool perto){
 double x0=-3.18,x1=5.62,y0=-27.1,y1=-4.3,h=6.0;
 // Ordem horária em tela (area < 0) para d.right() apontar para FORA em todas as 3 faces.
 P FL{x0,y1},BL{x0,y0},BR{x1,y0},FR{x1,y1};
 auto lado=[&](P u,P w,int q,double luz){
  paredeReboco(u,w,.30,h,luz);
  faixa(u,w,0,1.02,.08,pedra,luz);
  faixa(u,w,h-.42,h,.20,branco,luz);
  serieJanelas(u,w,q,1.25,false,1.35,4.15,0,0,luz,perto);
  if(perto)pilastras(u,w,q,1.02,h-.42,.08,luz);
 };
 lado(BL,FL,6,.88); // face esquerda (normal -X)
 lado(BR,BL,3,.82); // face de fundo (normal -Y)
 lado(FR,BR,6,.94); // face direita (normal +X)
 // Telhado vermelho em quatro águas encaixando na parede traseira da ala principal
 telhado4Aguas(x0-.28,x1+.28,y0-.28,y1+.25,h-.06,7.85,4.4,1.0);
}

GLuint gramaJardim;
void jardim(bool perto){
 // Quatro canteiros com passeios em cruz até a avenida.
 box(0,21,.01,62,23,.04,piso);
 for(int s:{-1,1})for(double y:{15.75,26.25}){
  double x=s*16.;
  box(x,y,.05,27.6,9,.04,meioFio);
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,gramaJardim);
  color(0xfff9e9);glBegin(GL_QUADS);
  for(P d:{P{-13.6,-4.3},P{13.6,-4.3},P{13.6,4.3},P{-13.6,4.3}}){
   glTexCoord2d(d.x/6,d.y/6);v({x+d.x,y+d.y},.098);
  }
  glEnd();glDisable(GL_TEXTURE_2D);
  if(perto)for(int i=0;i<22;i++){
   double xx=x-12.6+i*1.2,yy=y+(y<21?-3.7:3.7);
   box(xx,yy,.10,1.19,.65,.32+.05*sin(i*3.),i%2?0x577738:0x587d3f);
   for(int k=0;k<3;k++)box(xx-.4+k*.36,yy+.13*sin(i+k),.42,.15,.16,.10,k%2?0xffb650:0xdc6962);
  }
 }
}
void modelo(bool perto){
 jardim(perto);
 // Calçada / embasamento plano em volta do volume em T
 box(0,.7,.01,64.4,18.2,.10,piso);
 box(1.22,-15.7,.01,11.8,24.6,.10,piso);
 box(0,.7,.11,62.4,16.2,.24,pedra);
 box(1.22,-15.7,.11,9.4,23.6,.24,pedra);

 // Ala frontal principal: esquerda ([-24.2,-5.1]) e direita ([5.1,24.2])
 double yF=5.7,yB=-4.3;
 for(double sx:{-1.,1.}){
  double xa=sx<0?-24.2:5.1,xb=sx<0?-5.1:24.2;
  // Face frontal (+Y) e traseira (-Y)
  P f0{xa,yF},f1{xb,yF},b0{xb,yB},b1{xa,yB};
  paredeReboco(f0,f1,.30,8.85,1.0);
  paredeReboco(b0,b1,.30,8.85,.84);
  faixa(f0,f1,0,1.05,.09,pedra,1.0);
  faixa(b0,b1,0,1.05,.09,pedra,.84);
  faixa(f0,f1,4.42,4.78,.14,branco,1.0);
  faixa(b0,b1,4.42,4.78,.14,branco,.84);
  faixa(f0,f1,8.42,8.82,.23,branco,1.0);
  faixa(b0,b1,8.42,8.82,.23,branco,.84);
  ameias(f0,f1,8.82,.15,perto);
  ameias(b0,b1,8.82,.15,perto);
  serieJanelas(f0,f1,7,1.22,true,1.25,3.72,5.15,7.62,1.0,perto);
  serieJanelas(b0,b1,7,1.22,true,1.25,3.72,5.15,7.62,.84,perto);
  if(perto){
   pilastras(f0,f1,7,1.05,8.42,.08,1.0);
   pilastras(b0,b1,7,1.05,8.42,.08,.84);
  }
 }
 // Fecha o vão central na parede posterior (-Y) com janela/reboco (parte fora do anexo)
 P cb0{5.1,yB},cb1{-5.1,yB};
 paredeReboco(cb0,cb1,.30,8.85,.84);
 faixa(cb0,cb1,4.42,4.78,.14,branco,.84);
 faixa(cb0,cb1,8.42,8.82,.23,branco,.84);
 ameias(cb0,cb1,8.82,.15,perto);
 serieJanelas(cb0,cb1,3,1.22,true,1.25,3.72,5.15,7.62,.84,perto);

 // Laje de topo sob o telhado principal
 box(0,.7,8.76,48.6,10.0,.12,pedra);

 // Telhado vermelho Marselha principal em quatro águas
 telhado4Aguas(-24.6,24.6,-4.15,5.55,9.00,11.45,5.2,1.0);

 pavilhao(-1,perto);
 pavilhao(1,perto);
 corpoCentral(perto);
 anexoTraseiro(perto);
}

void desenhar(P olho){
 double dist=(olho-centro).len();if(dist>480)return;
 static GLuint listas=0;
 if(!listas){
  gramaJardim=gramado::textura?gramado::textura:material("grama",true);
  reboco=material("museu-reboco",true);
  telha=material("museu-telha",true);
  janela=material("museu-janela",false);
  porta=material("museu-porta",false);
  listas=glGenLists(2);
  for(int k=0;k<2;k++){
   glNewList(listas+k,GL_COMPILE);
   modelo(k==0);
   glEndList();
  }
 }
 glPushMatrix();
 glTranslated(centro.x,centro.y,0);
 glRotated(giro*180/PI,0,0,1);
 glCallList(listas+(dist>140));
 if(dist<115){
  // Penumbra suave entre a base do edifício e o piso.
  glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
  glBegin(GL_QUADS);
  for(int s:{-1,1}){
   double yy=s>0?5.72:-4.32;
   glColor4d(.12,.09,.06,.32);v({-24.3,yy},.125);v({24.3,yy},.125);
   glColor4d(.12,.09,.06,0);v({25.4,yy+s*1.25},.125);v({-25.4,yy+s*1.25},.125);
  }
  glColor4d(.12,.09,.06,.32);v({-5.2,7.88},.125);v({5.2,7.88},.125);
  glColor4d(.12,.09,.06,0);v({5.9,9.35},.125);v({-5.9,9.35},.125);
  glEnd();
  glDepthMask(GL_TRUE);glDisable(GL_BLEND);
 }
 glPopMatrix();
}
}
