// Parque Roberto Mario Santini, no quebra-mar do José Menino. O desenho segue a
// planta do novo parque, ajustada aos contornos do OpenStreetMap.
// U cresce para o mar e V cresce para oeste, em quartos de pixel da planta.
namespace quebra_mar {
P planta(double u,double w){return {-960-(w/4-27)*.80,4444+(u/4-293)*.86};}
vector<P> tracar(initializer_list<P> pontos){
 vector<P> saida;for(P p:pontos)saida.push_back(planta(p.x,p.y));return saida;
}
const Shape contorno{0,tracar({{0,40},{60,95},{88,55},{140,72},{300,92},{480,88},{620,103},{760,112},{1010,103},{1450,103},{1600,112},
 {1700,122},{1772,155},{1812,205},{1820,260},{1814,330},{1806,410},{1798,485},{1760,528},{1690,555},{1500,560},{1300,563},{1100,563},
 {900,572},{760,588},{650,592},{440,585},{395,540},{335,500},{260,470},{190,482},{120,505},{60,535},{0,545}}),""};
constexpr double yMar=4320; // Daqui para o sul as bordas têm pedras.
bool perto(P p,double folga){return p.x>-1066-folga&&p.x<-945+folga&&p.y>4185-folga&&p.y<4596+folga;}
bool dentro(P p){return perto(p,0)&&contorno.inside(p);}
bool volume(const Shape &s){
 if(s.pts.empty()||!perto(s.pts[0],0))return false;
 P c;for(P p:s.pts)c=c+p;
 return dentro(c*(1./s.pts.size()));
}
// Blocos retos: centro na planta, meia medida em metros (y para o mar, x para leste) e altura.
struct Bloco{double u,w,ly,lx,h;};
const Bloco blocos[]={{1088,405,14.6,6.2,4.2},{1365,135,15.4,5.2,4.1},{1225,136,6.6,5.4,1.6},{1122,132,4.2,3.6,8.2},{1767,205,3.2,.7,.9},{1390,352.5,2.4,1.3,.5}};
const vector<P> postes=tracar({{730,130},{1040,195},{1330,190},{1600,150},{640,470},{880,480},{1180,470},{1500,520},{330,430},{300,120}});
const vector<P> hexagono=tracar({{870,272},{902,228},{975,228},{1012,272},{975,310},{902,310}});
constexpr double base=.016,piso=.030;
// Pista de skate com relevo. X cresce para leste e Y para o mar, em metros.
namespace pista {
const P centro=planta(1342,406);
constexpr double rx=15.2,ry=31.6;
const P tanque{0,-20.5};              // Bowl elevado, junto à base de esportes.
constexpr double tx=11,ty=9.2,altoTanque=1.3;
double suave(double t){t=clamp(t,0.,1.);return t*t*(3-2*t);}
double raioTanque(P q){P d=q-tanque;return hypot(d.x/tx,d.y/ty);}
// Borda alta a oeste e ao sul, com transição curva para dentro.
double borda(P q){
 double a=atan2(q.y/ry,-q.x/rx);
 return 1.25*suave((a+.45)/.35)*suave((1.75-a)/.3);
}
// Partes somadas: borda, ilha, onda, cunha, bowl e o acesso a ele.
enum{Borda=1,Ilha=2,Onda=4,Cunha=8,Tanque=16,Tudo=31};
double eixoOnda(double x){return -7.4-1.6*sin((x-6.5)*.42);}
double altura(P q,int partes=Tudo){
 double e=hypot(q.x/rx,q.y/ry);if(e>1.2)return 0;
 double dist=(1-e)*(e>.05?q.len()/e:rx);
 double alto=borda(q);
 if(e>1)return alto*(1-suave(-dist/2.3));
 double t=clamp((4.6-dist)/3.4,0.,1.),h=partes&Borda?alto*t*t:0;
 // Ilha central: patamar com rampa em volta e escada ao norte.
 if(partes&Ilha){
  P c=q-P{1,5};double fora=c.y>=0?c.len():abs(c.x);
  h=max(h,.95*clamp((6.8-fora)/3.2,0.,1.)*(c.y<0?clamp((c.y+5.6)/2.6,0.,1.):1));
 }
 // Onda a nordeste e cunha perto da ponta.
 if(partes&Onda&&abs(q.x-6.5)<7)h=max(h,.8*suave(1-abs(q.y-eixoOnda(q.x))/2.5)*suave((7-abs(q.x-6.5))/2.5));
 P w=q-P{2,22.5};if(partes&Cunha&&abs(w.x)<5.5)h=max(h,.85*clamp(1-abs(w.y+w.x*.25)/2.7,0.,1.));
 if(!(partes&Tanque))return h;
 double k=raioTanque(q);
 if(k<1){
  double fundo=clamp((k-.30)/.45,0.,1.);
  return .12+(altoTanque-.12)*(1-sqrt(max(0.,1-fundo*fundo)));
 }
 P d=q-tanque;if(d.y>0&&abs(d.x+5)<2.6){double u=d.x/tx,y=d.y-ty*sqrt(1-u*u);h=max(h,altoTanque*clamp(1-y/5.8,0.,1.));}
 return h;
}
double cota(P p){P q=p-centro;return abs(q.x)<19&&abs(q.y)<38?altura(q):0;}
bool parede(P p,double r){
 P q=p-centro;if(abs(q.x)>12||abs(q.y+20.5)>11)return false;
 P d=q-tanque;if(d.y>0&&abs(d.x+5)<2.6-r)return false;
 return abs(raioTanque(q)-1)*min(tx,ty)<.12+r;
}
// Concreto alisado com juntas a cada 4 m, trincas e marcas de roda.
GLuint concreto(){
 static GLuint id=0;if(id)return id;
 constexpr int L=512;fachadas::Imagem im(L,L,0xf2efec);mt19937 rng(1342);
 auto risco=[&](double x,double y,double rumo,int passos,double k,double curva,int largura){
  for(int i=0;i<passos;i++){
   int a=(int(x)%L+L)%L,b=(int(y)%L+L)%L;im.escurecer(a,b,a+largura,b+largura,k);
   rumo+=curva*(double(rng()%2001)/1000-1);x+=cos(rumo);y+=sin(rumo);
  }
 };
 for(int i=0;i<9;i++)risco(rng()%L,rng()%L,(rng()%628)*.01,60+rng()%120,.972,.05,2);
 for(int i=0;i<3;i++)risco(rng()%L,rng()%L,(rng()%628)*.01,70+rng()%90,.86,.55,1);
 for(int i=0;i<L;i+=L/2){im.escurecer(0,i,L,i+2,.78);im.escurecer(i,0,i+2,L,.78);im.escurecer(0,i+3,L,i+5,1.05);}
 im.sujar(8,.045);return id=fachadas::enviar(im);
}
constexpr double ladrilho=8;
void pontoLiso(P q,double z){glTexCoord2d(q.x/ladrilho,q.y/ladrilho);v(centro+q,z);}
// Cor e luz por vértice: a pintura acompanha a inclinação sem recortes quadrados.
void tinta(P q,int partes){
 constexpr double e=.14;
 P g{(altura(q+P{e,0},partes)-altura(q-P{e,0},partes))/(2*e),(altura(q+P{0,e},partes)-altura(q-P{0,e},partes))/(2*e)};
 double t=0,e2=hypot(q.x/rx,q.y/ry);
 switch(partes){ // A pintura segue o traçado da peça, com borda de um palmo.
  case Tanque:{double k=raioTanque(q);t=suave((k-.30)/.04)*suave((.79-k)/.03);break;}
  case Borda:t=suave((borda(q)-.04)/.10)*suave((4.35-(1-e2)*(e2>.05?q.len()/e2:rx))/.22);break;
  case Ilha:t=suave(((q-P{1,5}).len()-3.5)/.2);break;
  default:t=suave(altura(q,partes)/.05);
 }
 double luz=clamp(1-.34*g.x+.22*g.y,.6,1.25);
 constexpr double claro[]={.86,.84,.84},barro[]={.76,.42,.33};
 double c[3];for(int i=0;i<3;i++)c[i]=(claro[i]+(barro[i]-claro[i])*t)*luz;
 glColor3d(c[0],c[1],c[2]);
}
// Grade que acompanha a forma de cada peça, para a borda pintada sair limpa.
template<class F> void malha(int partes,int nu,int nv,F em){
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,concreto());
 glBegin(GL_QUADS);
 for(int i=0;i<nu;i++)for(int j=0;j<nv;j++){
  P q[]={em(double(i)/nu,double(j)/nv),em(double(i+1)/nu,double(j)/nv),em(double(i+1)/nu,double(j+1)/nv),em(double(i)/nu,double(j+1)/nv)};
  P m=(q[0]+q[1]+q[2]+q[3])*.25;double z[4];for(int k=0;k<4;k++)z[k]=altura(q[k]+(m-q[k])*.0008,partes);
  if(max({z[0],z[1],z[2],z[3]})<.004)continue;
  // O talude por fora da borda é gramado.
  if(hypot(m.x/rx,m.y/ry)>1.0001){
   constexpr double e=.12;
   double gx=(altura(m+P{e,0},partes)-altura(m-P{e,0},partes))/(2*e),gy=(altura(m+P{0,e},partes)-altura(m-P{0,e},partes))/(2*e);
   color(0x5f9336,clamp(1-.34*gx+.22*gy,.6,1.25));for(int k=0;k<4;k++)pontoLiso(q[k],piso+z[k]);
  }else for(int k=0;k<4;k++){tinta(q[k]+(m-q[k])*.0008,partes);pontoLiso(q[k],piso+z[k]);}
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
void corrimao(P a,double za,P b,double zb,double h=.95){
 int n=max(1,int((b-a).len()/1.9+.5));
 for(int i=0;i<=n;i++){double t=double(i)/n;P p=a+(b-a)*t;cylinder(centro+p,za+(zb-za)*t,za+(zb-za)*t+h,.03,.03,0x646b70,4);}
 for(double k:{.5,1.})ramo(centro+a,za+h*k,centro+b,zb+h*k,.03,.03,0x747c81,4);
}
void desenhar(bool detalhe){
 int k=detalhe?3:1;
 auto oval=[](double t,double a){P d=dir(a*2*PI);return P{d.x*rx*t,d.y*ry*t};};
 malha(Borda,8*k,56*k,[&](double u,double w){return oval(.6+.4*u,w);});
 malha(Borda,2*k,42*k,[&](double u,double w){return oval(1+.16*u,w);});
 malha(Ilha,5*k,14*k,[&](double u,double w){P d=dir(w*PI);return P{1,5}+d*(6.8*u);});
 malha(Ilha,17,4*k,[&](double u,double w){return P{1-6.8+13.6*u,5-5.6*w};});
 malha(Onda,8*k,6*k,[&](double u,double w){double x=-.5+14*u;return P{x,eixoOnda(x)-2.5+5*w};});
 malha(Cunha,4*k,6,[&](double u,double w){double x=-5.5+11*u;return P{2+x,22.5-x*.25-2.7+5.4*w};});
 malha(Tanque,6*k,20*k,[&](double u,double w){P d=dir(w*2*PI)*(u*.999);return tanque+P{d.x*tx,d.y*ty};});
 for(int j=0;j<40;j++){
  auto em=[&](int l){P d=dir(l*PI/20);return tanque+P{d.x*tx,d.y*ty};};
  P a=em(j),b=em(j+1);double luz=.8+.2*dir(j*PI/20).x;
  // Mural em volta do bowl: concreto embaixo e ondas pintadas.
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,concreto());glBegin(GL_QUADS);
  auto onda=[&](int l,int faixa){return (faixa==0?.0:faixa==1?.42+.13*sin(l*PI/5):faixa==2?.70+.16*sin(l*PI/5+.7):faixa==3?.92+.12*sin(l*PI/5+1.4):altoTanque)+(faixa==4?piso:0);};
  constexpr int cores[]={0x2f7f8f,0x57aeb0,0xf0c777,0xd9d3cc};
  for(int f=0;f<4;f++){
   color(cores[f],luz);
   glTexCoord2d(j*.21,onda(j,f)/4);v(centro+a,onda(j,f));glTexCoord2d((j+1)*.21,onda(j+1,f)/4);v(centro+b,onda(j+1,f));
   glTexCoord2d((j+1)*.21,onda(j+1,f+1)/4);v(centro+b,onda(j+1,f+1));glTexCoord2d(j*.21,onda(j,f+1)/4);v(centro+a,onda(j,f+1));
  }
  glEnd();glDisable(GL_TEXTURE_2D);
  if(!detalhe)continue;
  P m=(a+b)*.5-tanque;if(m.y>0&&abs(m.x+5)<2.9)continue;
  corrimao(tanque+(a-tanque)*.985,altoTanque+piso,tanque+(b-tanque)*.985,altoTanque+piso);
 }
 // Rampa de acesso ao bowl.
 auto rampa=[&](double x){double u=(x-tanque.x)/tx;return tanque.y+ty*sqrt(1-u*u);};
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,concreto());color(0xc26b54,1.1);glBegin(GL_QUADS);
 pontoLiso({-7.6,rampa(-7.6)-.1},altoTanque+piso+.01);pontoLiso({-2.4,rampa(-2.4)-.1},altoTanque+piso+.01);pontoLiso({-2.4,rampa(-2.4)+5.8},piso);pontoLiso({-7.6,rampa(-7.6)+5.8},piso);
 glEnd();glDisable(GL_TEXTURE_2D);glBegin(GL_QUADS);
 color(0x8f8a88);for(double x:{-7.6,-2.4}){v(centro+P{x,rampa(x)-.1},piso);v(centro+P{x,rampa(x)-.1},altoTanque+piso);v(centro+P{x,rampa(x)+5.8},piso);v(centro+P{x,rampa(x)+5.8},piso);}
 glEnd();
 // Escada da ilha, com corrimãos.
 for(int i=0;i<5;i++)box(centro.x+1,centro.y+5-3.1-i*.5,0,4.4,.52,.98-i*.19+piso,i%2?0xb9b5b2:0xc9c5c2);
 // Caixotes a leste e trilhos.
 box(centro.x+9.6,centro.y+10.6,0,2,4.8,.5,0xb06a58);box(centro.x+8.4,centro.y+10.6,0,.36,4.8,.74,0xc28a2f);box(centro.x+11,centro.y+10.6,0,.4,3.4,.55,0xa19e9b);
 if(!detalhe)return;
 for(int s:{-1,1})corrimao({1+s*2.3,1.95},.98,{1+s*2.3,-.4},.05);
 corrimao({-.6,5.2},.98,{2.6,6.4},.98,.4);corrimao({-6.6,-6.8},.03,{-6.6,-3.4},.03,.4);
 // Guarda-corpo na borda alta.
 for(int j=0;j<30;j++){
  auto em=[&](int l){double a=-.2+l*.0585;return P{-cos(a)*rx,sin(a)*ry};};
  P a=em(j),b=em(j+1);corrimao(a,borda(a)+piso,b,borda(b)+piso);
 }
}
}
bool colisao(P p,double r){
 if(!perto(p,12))return false;
 if(pista::parede(p,min(r,.3)))return true;
 for(auto &b:blocos){P d=p-planta(b.u,b.w);if(abs(d.x)<b.lx+r&&abs(d.y)<b.ly+r)return true;}
 for(P q:postes)if((p-q).len()<.28+r)return true;
 static const Shape museu{0,hexagono,""};
 bool fora=!contorno.inside(p);P a=hexagono.back();
 if(museu.inside(p))return true;
 for(P b:hexagono){if((closest(p,a,b)-p).len()<r)return true;a=b;}
 if(!fora||p.y<yMar)return false;
 a=contorno.pts.back();
 for(P b:contorno.pts){
  if(min(a.y,b.y)>yMar-6&&(closest(p,a,b)-p).len()<6.2+r)return true;
  a=b;
 }
 return false;
}
// Direção para fora do parque, suavizada nos cantos.
P saida(P q){
 P soma,a=contorno.pts.back();
 for(P b:contorno.pts){
  if((closest(q,a,b)-q).len()<.4){P n=dir((b-a).angle()).right();if(contorno.inside((a+b)*.5+n*.5))n=n*(-1);soma=soma+n;}
  a=b;
 }
 double l=soma.len();return l>.01?soma*(1/l):P{0,1};
}
double area(const vector<P> &p){double s=0;P a=p.back();for(P b:p){s+=a.x*b.y-a.y*b.x;a=b;}return s;}
template<class F> void triangular(vector<P> p,F ponto){
 if(area(p)<0)reverse(p.begin(),p.end());
 auto giro=[](P a,P b,P c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);};
 while(p.size()>2){
  size_t n=p.size(),i=0;
  for(;i<n;i++){
   P a=p[(i+n-1)%n],b=p[i],c=p[(i+1)%n];
   if(giro(a,b,c)<=1e-9)continue;
   bool livre=true;
   for(size_t k=0;k<n&&livre;k++)
    if(k!=i&&k!=(i+1)%n&&k!=(i+n-1)%n&&giro(a,b,p[k])>=0&&giro(b,c,p[k])>=0&&giro(c,a,p[k])>=0)livre=false;
   if(livre){ponto(a);ponto(b);ponto(c);break;}
  }
  p.erase(p.begin()+(i<n?i:0));
 }
}
void area(const vector<P> &p,int cor,double z=piso,GLuint textura=0,double escala=5){
 if(textura){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);}
 color(cor);glBegin(GL_TRIANGLES);
 triangular(p,[&](P q){if(textura)glTexCoord2d(q.x/escala,q.y/escala);v(q,z);});
 glEnd();if(textura)glDisable(GL_TEXTURE_2D);
}
vector<P> curva(const vector<P> &c,bool fechada=false,int passos=7){
 vector<P> s;int n=c.size();
 auto em=[&](int i){return fechada?c[(i%n+n)%n]:c[clamp(i,0,n-1)];};
 for(int i=0;i<(fechada?n:n-1);i++)for(int k=0;k<passos;k++){
  double t=double(k)/passos;P a=em(i-1),b=em(i),d=em(i+1),e=em(i+2);
  s.push_back((b*2+(d-a)*t+(a*2-b*5+d*4-e)*(t*t)+(b*3-a-d*3+e)*(t*t*t))*.5);
 }
 s.push_back(em(fechada?0:n-1));return s;
}
void faixa(const vector<P> &c,double largura,int cor,GLuint textura=0,double desvio=0){
 if(textura){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);}
 color(cor);glBegin(GL_QUAD_STRIP);
 for(size_t i=0;i<c.size();i++){
  P r=dir((c[min(i+1,c.size()-1)]-c[i?i-1:0]).angle()).right();
  for(int s:{-1,1}){P q=c[i]+r*(desvio+s*largura/2);if(textura)glTexCoord2d(q.x/5,q.y/5);v(q,piso);}
 }
 glEnd();if(textura)glDisable(GL_TEXTURE_2D);
}
void elipse(P c,double rx,double ry,int cor,double giro=0){
 P e=dir(giro),f=e.right();color(cor);glBegin(GL_POLYGON);
 for(int i=0;i<28;i++){P d=dir(i*PI/14);v(c+e*(d.x*rx)+f*(d.y*ry),piso);}
 glEnd();
}
// O caminho branco em curva atravessa o parque inteiro.
const vector<P> caminho=curva(tracar({{0,325},{150,325},{285,325},{340,292},{400,257},{470,244},{545,251},{610,284},{680,322},{760,350},{850,358},
 {940,343},{1030,304},{1120,262},{1220,232},{1320,222},{1420,230},{1485,260},{1540,310},{1590,348},{1650,370},{1708,374}}));
const vector<P> rua=curva(tracar({{0,520},{60,503},{100,455},{150,400},{230,388},{320,412},{420,452},{520,505},{620,538},{720,538},{850,519},{1000,500},
 {1150,499},{1300,507},{1400,504},{1480,479},{1560,430},{1620,380},{1658,310},{1670,235},{1655,205}}));
void pisos(){
 constexpr int claro=0xfaf4e8,rosado=0xc99f88,cinza=0x6b6964,concreto=0xe3e0da;
 // Bancadas verdes do anfiteatro na chegada.
 for(auto [r,c]:{pair<double,int>{17,0x67a63e},{14,0x8cc653},{11.6,0x5a9638},{9.2,0xb9dc8c},{6.4,0xe6e2d6},{2.4,0xcfa593}})elipse(planta(34,212),r,r,c);
 area(tracar({{330,205},{375,222},{425,140},{715,142},{745,193},{825,200},{865,140},{1015,140},{1020,184},{1450,184},{1480,210},{1560,250},
  {1668,282},{1640,372},{1550,446},{1500,372},{1440,292},{1370,262},{1310,290},{1170,330},{1162,365},{1000,365},{985,408},{890,408},{835,452},
  {715,450},{770,374},{640,302},{545,266},{430,292},{384,312},{386,416},{318,346}}),0xd2c8b8,piso,lajotaTex);
 area(tracar({{318,212},{375,222},{420,236},{345,290}}),rosado);
 area(tracar({{1012,184},{1090,184},{1085,250},{1010,290},{960,330},{1000,240}}),rosado);
 area(tracar({{1230,190},{1470,186},{1480,210},{1560,250},{1668,282},{1650,345},{1560,250},{1420,206},{1300,200}}),rosado);
 area(tracar({{1480,290},{1555,352},{1625,380},{1550,446},{1515,390}}),rosado);
 area(tracar({{180,152},{270,152},{340,245},{300,302},{180,302}}),0xe0dad0,piso,mosaic,3.8);
 area(tracar({{132,85},{264,104},{260,122},{130,100}}),concreto);
 // Piso azulado em volta do museu, como na vista aérea.
 area(tracar({{862,222},{905,206},{1004,206},{1036,262},{1000,316},{962,330},{890,330},{846,280}}),0xa9cbd0,piso,lajotaTex);
 // Parquinho colorido.
 area(tracar({{380,226},{425,142},{572,146},{586,226}}),0xf7f5f0);
 for(auto [u,w,r,c]:{tuple<double,double,double,int>{446,172,7.2,0xd8413a},{446,172,5.4,0xf6f2e6},{446,172,4.2,0x2f9a55},{446,172,2.2,0xf0c33a},
   {502,164,3,0x6cc04a},{500,208,3.4,0xf2a93b},{500,208,2,0xf7f5f0},{545,166,4,0x54b848},{560,205,2.6,0x3f8fd0},{410,212,2.6,0x7f58b0}})elipse(planta(u,w),r,r,c);
 area(tracar({{592,148},{712,150},{738,196},{640,200},{596,184}}),0xe9c9c4);
 // Praça da água, com ondas e anéis.
 area(tracar({{825,200},{865,141},{1012,143},{1008,196},{930,206}}),0xf2eff8);
 faixa(curva(tracar({{890,200},{902,172},{925,156},{960,160},{1000,158}})),2.6,0x5b4bb0);
 faixa(curva(tracar({{905,200},{914,180},{932,166},{962,170},{1000,168}})),1.2,0x9b8fe0);
 for(auto [r,c]:{pair<double,int>{5.2,0x7cc3dd},{3.8,0xf4e6a0},{2.6,0x4d9cc9},{1.2,0xf2b33a}})elipse(planta(946,178),r,r,c);
 area(tracar({{888,406},{940,366},{975,369},{990,406}}),0x87d8cf);
 // Canteiros, campo sintético e quadra de basquete.
 for(auto &c:{tracar({{680,224},{740,232},{790,216},{812,252},{806,280},{832,302},{826,324},{796,326},{766,288},{700,268}}),
              tracar({{370,318},{430,290},{512,276},{545,292},{530,340},{512,356},{468,330},{386,340}}),
              tracar({{1165,330},{1200,292},{1290,290},{1370,264},{1440,292},{1500,372},{1512,425},{1490,480},{1460,420},{1420,340},{1250,335}})})
  area(c,0xd9e6b4,piso,gramado::textura,4);
 area(tracar({{388,352},{486,356},{484,420},{388,416}}),0x3f6b2e);
 area(tracar({{488,378},{590,378},{634,404},{632,460},{498,458}}),0xf0c62c);
 area(tracar({{508,394},{580,396},{580,450},{508,448}}),0x2b3f9d);
 elipse(planta(544,430),5.2,5.2,0xf2d98a);elipse(planta(544,430),3.6,3.6,0xd8c9a4);
 // Pista ondulada para bicicletas.
 faixa(curva(tracar({{562,350},{580,302},{606,294},{636,336},{662,368},{712,366},{730,388},{716,424},{692,434},{660,398},{604,362}}),true),2,0x8d9188);
 // Rua de serviço com ciclofaixa.
 faixa(rua,6.8,cinza);faixa(rua,1.7,0xa8503a,0,2.4);
 elipse(planta(1652,203),6.6,6.6,cinza);
 for(size_t i=0;i+2<rua.size();i+=3){vector<P> t{rua[i],rua[i+1]};faixa(t,.13,0xf2efe4,0,-.9);}
 faixa(caminho,8.4,claro,lajotaTex);faixa(caminho,.28,0xc9c0ae,0,4.1);faixa(caminho,.28,0xc9c0ae,0,-4.1);
 // Praça da escultura e quadra na ponta.
 area(tracar({{1668,245},{1814,245},{1812,306},{1782,350},{1730,370},{1722,398},{1690,398},{1640,374}}),0xe0dad0,piso,mosaic,3.8);
 area(tracar({{1618,392},{1692,392},{1692,410},{1614,408}}),cinza);
 area(tracar({{1692,396},{1790,396},{1788,490},{1692,490}}),0xcfcbc0);
 auto moldura=tracar({{1700,404},{1782,404},{1780,482},{1700,482},{1700,404}});
 for(int i=0;i<4;i++)faixa({moldura[i],moldura[i+1]},.3,0xf1c22e);
 faixa(tracar({{1741,404},{1741,482}}),.25,0xf1c22e);elipse(planta(1741,443),2.6,2.6,0xf1c22e);elipse(planta(1741,443),2.3,2.3,0xcfcbc0);
 // Base clara da pista de skate. As rampas ficam por cima.
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,pista::concreto());glColor3d(.86,.84,.84);glBegin(GL_POLYGON);
 for(int i=0;i<84;i++){P d=dir(i*PI/42);pista::pontoLiso({d.x*pista::rx,d.y*pista::ry},piso);}
 glEnd();glDisable(GL_TEXTURE_2D);
}
// Dois arcos paralelos com travessas, sobre a chegada e junto ao restaurante.
void arco(P c,double giro,double vao,double alto,double largura){
 P e=dir(giro),f=e.right();auto em=[&](double t){return e*(-cos(t)*vao/2);};
 for(int i=0;i<16;i++){
  double a=i*PI/16,b=(i+1)*PI/16;
  for(int s:{-1,1})ramo(c+em(a)+f*(s*largura/2),alto*sin(a),c+em(b)+f*(s*largura/2),alto*sin(b),.17,.17,0xe3df3c,6);
  if(i)ramo(c+em(a)-f*(largura/2),alto*sin(a),c+em(a)+f*(largura/2),alto*sin(a),.07,.07,0xf0ec77,4);
 }
}
void caixa(P c,double z,double ly,double lx,double h,int cor){box(c.x,c.y,z,lx*2,ly*2,h,cor);}
void predio(const vector<P> &p,double z,double h,int parede,int telhado){
 P a=p.back();for(P b:p){color(parede,.8+.16*dir((b-a).angle()).x);quad(a,b,z,z+h);a=b;}
 color(telhado);glBegin(GL_POLYGON);for(P q:p)v(q,z+h);glEnd();
}
void construcoes(bool detalhe){
 // Museu do Surfe: vidro escuro sob uma laje hexagonal.
 vector<P> aba;P m=planta(941,270);for(P p:hexagono)aba.push_back(m+(p-m)*1.13);
 predio(hexagono,0,3.6,0x3f5660,0x3f5660);predio(aba,3.6,.55,0xdedbd4,0xf3f1ec);
 if(detalhe)for(P p:hexagono)caixa(m+(p-m)*.99,0,.16,.16,3.6,0xe8e4da);
 // Base de esportes: vidro sob uma laje larga, com colunas em V e lateral laranja.
 P b=planta(1088,405);
 caixa(b,0,16.6,7.4,.22,0xb3aca4);caixa(b+P{0,-1.5},.22,12.6,5.6,3.6,0x3d4a4c);
 caixa(b+P{0,-14.4},.22,.5,6.4,3.9,0xe0862c);caixa(b+P{-5.75,-5},.22,8,.18,3.7,0xd97a26);
 caixa(b,4.1,17.4,8.3,.42,0x6d6f70);caixa(b,4.52,17,7.9,.06,0xe9e7e2);
 for(int s:{-1,1})for(double y:{-9.,1.,11.}){
  if(detalhe)for(int k:{-1,1})ramo(b+P{s*6.9,y},.2,b+P{s*7.4,y+k*1.5},4.15,.14,.14,0xf2f0ea,5);
  else caixa(b+P{s*7.,y},.2,.2,.2,3.9,0xf2f0ea);
 }
 if(detalhe)for(int s:{-1,1})for(int i=-5;i<=5;i++)caixa(b+P{s*5.63,-1.5+i*2.4},.22,.05,.05,3.6,0xc9cdcb);
 for(auto [u,w,r]:{tuple<double,double,double>{1122,409,2.4},{1143,384,1.5},{1146,432,1.5}})cylinder(planta(u,w),4.58,4.8,r,r,0x23282b,14);
 // Restaurante envidraçado sobre o mar, com deque de madeira.
 P r=planta(1365,135);
 caixa(r,0,16.4,6.2,.32,0xa77a50);caixa(r+P{0,3},.32,11.2,4.4,3.2,0xb6d3d8);
 for(int i=-4;i<=4;i++)for(int s:{-1,1})caixa(r+P{s*4.44,3+i*2.75},.32,.08,.05,3.2,0xffffff);
 caixa(r+P{.3,2.4},3.52,12.6,5.6,.22,0xffffff);caixa(r+P{.4,7},3.74,5.4,3.2,.42,0xf4f4f0);
 if(detalhe)for(int i=0;i<4;i++){
  P t=r+P{i%2?2.6:-2.2,-14.6+i*1.5};cylinder(t,.32,1.08,.05,.05,0x5b4a3b,5);cylinder(t,1.08,1.13,.48,.48,0xe9e2d2,10);
 }
 // Arquibancada voltada para as ondas.
 P q=planta(1225,136);
 for(int i=0;i<5;i++)caixa(q+P{4.1-i*2.05,0},0,6.5,1.02,.32+i*.32,i%2?0xd3cec4:0xe2ddd3);
 P t=planta(1122,132);
 caixa(t,0,4,3.4,8,0x3e4644);caixa(t+P{3.42,0},4.7,3.2,.05,2.1,0x89a9b0);caixa(t+P{-1,-2},3.3,7.6,5.2,.3,0xffffff);
 arco(planta(1262,196),PI/2,13,7.6,2.4);
 arco(planta(78,325),0,19,8.6,2.6);arco(planta(142,325),0,17,7.6,2.6);
 // Banco vermelho comprido junto à ponta.
 caixa(planta(1767,205),0,3.2,.7,.5,0xe4473b);caixa(planta(1767,205)+P{.55,0},.5,3.2,.12,.42,0xcf3a30);
 pista::desenhar(detalhe);
 // Brinquedo de escalar.
 P o=planta(1540,165);
 for(int i=0;i<4;i++){P d=dir(PI/4+i*PI/2)*2.1;cylinder(o+d,0,3.1,.11,.11,0xef8a24,6);}
 caixa(o,1.3,1.6,1.6,.16,0xf3a13c);
 color(0xe57a1e);glBegin(GL_TRIANGLES);
 for(int i=0;i<4;i++){v(o+dir(PI/4+i*PI/2)*2.6,3.1);v(o+dir(PI/4+(i+1)*PI/2)*2.6,3.1);v(o,4.3);}
 glEnd();
 color(0xf5b642);glBegin(GL_QUADS);v(o+P{-.5,1.6},1.4);v(o+P{.5,1.6},1.4);v(o+P{.5,5.2},.1);v(o+P{-.5,5.2},.1);glEnd();
 for(P p:postes){
  cylinder(p,0,15.5,.2,.12,0xb9bdbd,7);
  for(double z:{14.4,15.2})caixa(p,z,.2,1.7,.12,0x9ba0a1);
  for(int i=-2;i<=2;i++)caixa(p+P{i*.7,0},15.3,.18,.24,.42,0xe9edee);
 }
 if(!detalhe)return;
 // Tabela de basquete, aparelhos de ginástica, bancos redondos e guarda-corpo.
 P k=planta(492,420);cylinder(k,0,3.2,.09,.09,0x51565a,6);caixa(k+P{0,.5},2.7,.04,.9,1.1,0xf4f4f4);caixa(k+P{0,.86},3,.24,.24,.04,0xe0592a);
 for(int i=0;i<6;i++){
  P g=planta(612+i*20,164+(i%2)*18);
  for(int s:{-1,1})cylinder(g+P{s*.8,0},0,2.2-.5*(i%3),.05,.05,0x2f6fb0,5);
  box(g.x,g.y,2.15-.5*(i%3),1.7,.08,.08,0xf0c233);
 }
 for(auto [u,w]:{pair<double,double>{1520,210},{1532,222},{1518,224},{1580,199},{1574,514},{1590,514},{1582,498}}){P g=planta(u,w);marcos::oval(g.x,g.y,.36,.42,.42,.38,0xf6f4ee);}
 auto grade=tracar({{1700,246},{1812,247},{1810,306},{1781,349},{1732,369}});
 for(size_t i=1;i<grade.size();i++){
  P a=grade[i-1],b=grade[i];int n=max(1,int((b-a).len()/1.8));
  for(int j=0;j<=n;j++){P g=a+(b-a)*(double(j)/n);cylinder(g,0,1.05,.035,.035,0xd7dadb,4);}
  for(double z:{.55,1.05})ramo(a,z,b,z,.03,.03,0xe6e8e9,4);
 }
 for(auto [u,w]:{pair<double,double>{640,258},{760,300},{1060,330},{1240,205},{1420,206},{1500,250},{230,175},{230,280}}){
  P g=planta(u,w);caixa(g,.36,1.1,.26,.09,0x9b6a42);for(int s:{-1,1})caixa(g+P{0,s*.8},0,.08,.22,.36,0x77736b);
 }
}
void arbustos(){
 mt19937 rng(1010);auto sorte=[&](double a,double b){return a+(b-a)*double(rng()%10000)/10000;};
 auto moita=[&](double u,double w,double r){
  P p=planta(u,w);int tons[]={0x3d6a2c,0x4f7f36,0x5d8a3a,0x33592a};
  marcos::oval(p.x,p.y,r*.35,r*sorte(.85,1.2),r*sorte(.85,1.2),r*sorte(.6,.85),tons[rng()%4]);
 };
 auto faixaVerde=[&](double u0,double w0,double u1,double w1,int n){
  for(int i=0;i<n;i++){double t=(i+.5)/n;moita(u0+(u1-u0)*t+sorte(-7,7),w0+(w1-w0)*t+sorte(-6,6),sorte(.7,1.3));}
 };
 faixaVerde(640,122,1005,125,26);faixaVerde(700,240,815,300,18);faixaVerde(385,325,525,305,16);faixaVerde(1150,176,1445,176,30);
 faixaVerde(1180,315,1340,285,12);faixaVerde(290,140,400,175,14);faixaVerde(1500,130,1690,132,8);faixaVerde(170,440,330,455,10);faixaVerde(1735,385,1795,370,5);
}
// Enrocamento: pedras irregulares em blocos de 32 m ao longo das bordas do mar.
struct Trecho{P centro;GLuint perto=0,longe=0;vector<pair<P,P>> bordas;};
vector<Trecho> trechos;
void pedras(const Trecho &t,int passo){
 mt19937 rng(unsigned(t.centro.x*-7+t.centro.y*13));
 auto sorte=[&](double a,double b){return a+(b-a)*double(rng()%10000)/10000;};
 const int tons[]={0x8d8a82,0x7a776f,0x9a958a,0x6a6963,0x84796a};
 for(auto &[a,b]:t.bordas){
  P d=b-a,n=d.right()*(1/d.len());if(contorno.inside((a+b)*.5+n*.5))n=n*(-1);
  P na=saida(a),nb=saida(b);
  color(0x5f5c55);glBegin(GL_QUADS);v(a,base);v(b,base);v(b+nb*8.4,terreno::cotaMar-.5);v(a+na*8.4,terreno::cotaMar-.5);glEnd();
  int quantas=max(1,int(d.len()/1.5));
  for(int i=0;i<quantas;i++)for(int fila=0;fila<4;fila++){
   double largo=sorte(.75,1.3)*(passo>1?1.7:1),alto=sorte(.55,.95)*(passo>1?1.25:1);
   double anda=(i+sorte(.1,.9))/quantas;P c=a+d*anda+(na*(1-anda)+nb*anda)*(.7+fila*1.75+sorte(-.4,.5));int cor=tons[rng()%5];double giro=sorte(0,6);
   if((i*4+fila)%passo)continue;
   double z=.12-fila*.5;if(fila==3)cor=0x4f5a4c;
   P anel[6],topo[6];
   for(int k=0;k<6;k++){P e=dir(giro+k*PI/3);double m=sorte(.8,1.15)*largo;anel[k]=c+e*m;topo[k]=c+e*(m*.55);}
   glBegin(GL_QUADS);
   for(int k=0;k<6;k++){int j=(k+1)%6;color(cor,.72+.2*dir(giro+k*PI/3+.5).x);v(anel[k],z-.55);v(anel[j],z-.55);color(cor,.95+.1*dir(giro+k*PI/3).x);v(topo[j],z+alto*.62);v(topo[k],z+alto*.7);}
   glEnd();
   color(cor,1.12);glBegin(GL_POLYGON);for(int k=0;k<6;k++)v(topo[k],z+alto*(k%2?.7:.62));glEnd();
  }
 }
}
// Palmeiras, árvores e postes entram nos setores da cidade e herdam sombra, detalhe e luz.
void plantar(){
 auto guardar=[](P p)->Cell&{return city[{int(p.x/64),int(p.y/64)}];};
 for(auto &c:city)for(auto lista:{&c.second.trees,&c.second.lamps})
  lista->erase(remove_if(lista->begin(),lista->end(),[](const Shape &s){return dentro(s.pts[0]);}),lista->end());
 int i=0;
 for(P p:tracar({{620,212},{640,192},{855,224},{1070,214},{1090,200},{1100,335},{1085,350},{1225,300},{1245,285},{1300,303},{1590,318},{1602,335},{995,384},
   {915,448},{930,462},{760,470},{820,455},{1010,470},{700,250},{745,262},{800,310},{440,308},{500,290},{520,320},{330,430},{360,470},{560,480},
   {1530,470},{1490,500},{1640,440},{1650,520},{1720,215},{1700,150},{1600,215},{1470,160},{340,170},{310,140},{395,190},{230,440},{1150,540},{1350,540}})){
  bool folhosa=i%6==3;guardar(p).trees.push_back({folhosa?7.5:6.5+(i*37%40)/10.,{p},folhosa?flora::SETE:flora::PALMEIRA});i++;
 }
 for(size_t k=6;k<caminho.size();k+=9){
  P f=dir((caminho[min(k+1,caminho.size()-1)]-caminho[k-1]).angle()),p=caminho[k]+f.right()*(k/9%2?4.9:-4.9);
  guardar(p).lamps.push_back({f.angle()+(k/9%2?PI:0),{p},"parque"});
 }
}
GLuint listas=0;
void desenhar(P olho){
 if(usarPng||!perto(olho,330))return;
 if(!listas){
  listas=glGenLists(6);
  glNewList(listas,GL_COMPILE);area(contorno.pts,0xe3ecc2,base,gramado::textura,4);
  // Muro de contenção até abaixo da areia e da água.
  {P a=contorno.pts.back();for(P b:contorno.pts){color(0x9d978a,.85+.15*dir((b-a).angle()).x);quad(a,b,terreno::cotaMar-.6,base);a=b;}}
  glEndList();
  glNewList(listas+1,GL_COMPILE);pisos();glEndList();
  glNewList(listas+2,GL_COMPILE);construcoes(true);glEndList();
  glNewList(listas+3,GL_COMPILE);construcoes(false);glEndList();
  glNewList(listas+4,GL_COMPILE);arbustos();glEndList();
  P a=contorno.pts.back();
  for(P b:contorno.pts){
   if(min(a.y,b.y)>yMar-6){
    int n=max(1,int(ceil((b-a).len()/32)));
    for(int k=0;k<n;k++){P c=a+(b-a)*(double(k)/n),e=a+(b-a)*(double(k+1)/n);trechos.push_back({(c+e)*.5,0,0,{{c,e}}});}
   }
   a=b;
  }
  for(auto &t:trechos){
   t.perto=glGenLists(1);glNewList(t.perto,GL_COMPILE);pedras(t,1);glEndList();
   t.longe=glGenLists(1);glNewList(t.longe,GL_COMPILE);pedras(t,3);glEndList();
  }
 }
 // O deslocamento de profundidade evita falhas entre camadas quase iguais vistas de longe.
 glEnable(GL_POLYGON_OFFSET_FILL);glPolygonOffset(-1,-2);glCallList(listas);
 // Os pisos ficam no mesmo plano. A ordem de desenho decide qual aparece.
 glDepthMask(GL_FALSE);glPolygonOffset(-2,-8);glCallList(listas+1);glDepthMask(GL_TRUE);
 glPolygonOffset(0,0);glDisable(GL_POLYGON_OFFSET_FILL);
 double d=1e9;for(double y=4210;y<4590;y+=60)d=min(d,(olho-P{-1005,y}).len());
 glCallList(listas+(d<95?2:3));if(d<130)glCallList(listas+4);
 for(auto &t:trechos)if(campo.visivel(t.centro,24,0)){
  double l=(olho-t.centro).len();
  if(l<300)glCallList(l<70?t.perto:t.longe);
 }
}
// Refletores e fachadas de vidro à noite. Chamado com a mistura aditiva ativa.
void luzes(P olho,double noite,void (*brilho)(P,double,double,int,double)){
 if(!perto(olho,260)||noite<.04)return;
 for(P p:postes){
  brilho(p,15.5,2.6,0xeef3ff,.5*noite);brilho(p,15.5,.7,0xffffff,.9*noite);
  for(int k=0;k<20;k++){
   glColor4d(.86,.92,1,.30*noite);v(p,.075);glColor4d(.86,.92,1,0);v(p+dir(k*PI/10)*19,.075);v(p+dir((k+1)*PI/10)*19,.075);
  }
 }
 auto vidro=[&](P a,P b,double z,double h){
  glColor4d(1,.80,.50,.42*noite);v(a,z);v(b,z);v(b,h);v(a,z);v(b,h);v(a,h);
 };
 P r=planta(1365,135)+P{0,3},c[]={r+P{-4.46,-11.25},r+P{4.46,-11.25},r+P{4.46,11.25},r+P{-4.46,11.25}};
 for(int i=0;i<4;i++)vidro(c[i],c[(i+1)%4],.34,3.5);
 P m=planta(941,270),a=m+(hexagono.back()-m)*1.012;
 for(P p:hexagono){P b=m+(p-m)*1.012;vidro(a,b,.2,3.5);a=b;}
}
// Espuma que avança e recua nas pedras.
void espuma(P olho,double relogio,double nivelMar){
 if(usarPng||!perto(olho,130)||trechos.empty())return;
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);glBegin(GL_QUADS);
 for(auto &t:trechos)if(campo.visivel(t.centro,24,0)&&(olho-t.centro).len()<150)for(auto &[a,b]:t.bordas){
  P e=b-a;static map<pair<double,double>,P> guardadas;
  auto fora=[&](P q){auto [it,nova]=guardadas.try_emplace({q.x,q.y});if(nova)it->second=saida(q);return it->second;};
  P na=fora(a),nb=fora(b);
  int partes=max(1,int(e.len()/4));
  auto onda=[&](P q){return 6.6+.9*sin(relogio*.9+q.x*.11+q.y*.17)+.5*sin(relogio*1.7+q.y*.4);};
  for(int i=0;i<partes;i++){
   P c=a+e*(double(i)/partes),g=a+e*(double(i+1)/partes);double z=nivelMar+.03;P n=na*(1-double(i)/partes)+nb*(double(i)/partes),m=na*(1-double(i+1)/partes)+nb*(double(i+1)/partes);
   glColor4d(.93,.97,.96,.78);v(c+n*onda(c),z);v(g+m*onda(g),z);glColor4d(.93,.97,.96,0);v(g+m*(onda(g)+3.2),z);v(c+n*(onda(c)+3.2),z);
  }
 }
 glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
}
