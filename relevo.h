#include "lagos.h"
// Cotas em decímetros. A diagonal de cada quadrado une nordeste e sudoeste.
namespace urubuquecaba {void fundo(P olho);}
namespace porchat {bool altura(P p,double &z);bool cobre(P p);void desenhar(P olho,bool fundo);}
namespace ponte_pensil {void fundo(P olho);}
namespace morros {extern GLuint textura;double verde(P p,double z);void tinta(P p,double nx,double nz,double fresta,double alfa);}
namespace relevo {
GLuint textura;
int x0,y0,passo,nx,ny;
vector<uint16_t> cotas;
void carregar(){
 if(usarPng)return;
 ifstream arq("dados/relevo.bin",ios::binary);
 int cab[6];
 if(!arq.read((char*)cab,sizeof cab)||cab[0]!=0x314d4544||cab[3]!=32||cab[4]!=1537||cab[5]!=961)
  throw runtime_error("Grade de relevo ausente ou inválida");
 x0=cab[1];y0=cab[2];passo=cab[3];nx=cab[4];ny=cab[5];
 cotas.resize(nx*ny);
 if(!arq.read((char*)cotas.data(),cotas.size()*2))throw runtime_error("Grade de relevo incompleta");
 // A ilha Urubuqueçaba tem malha própria. A elevação provisória da grade sai.
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)
  if((P{double(x0+i*passo),double(y0+j*passo)}-P{-1246,4784}).len()<210)cotas[i+j*nx]=0;
}
double altura(P p){
 if(cotas.empty())return 0;
 if(double z;porchat::altura(p,z))return z;
 double x=(p.x-x0)/passo,y=(p.y-y0)/passo;
 if(x<0||y<0||x>=nx-1||y>=ny-1)return 0;
 int i=int(x),j=int(y);
 auto c=&cotas[i+j*nx];
 x-=i;y-=j;
 if(x+y<=1)return .1*(c[0]*(1-x-y)+c[1]*x+c[nx]*y);
 return .1*(c[nx+1]*(x+y-1)+c[1]*(1-y)+c[nx]*(1-x));
}
bool inclinado(int i,int j){
 if(cotas.empty())return false;
 for(int x=0;x<=256;x+=passo)for(int y=0;y<=256;y+=passo)
  if(altura({i*256.+x,j*256.+y})>0)return true;
 return false;
}
void apoiar(P p,double a){
 P f=dir(a),r=f.right();
 auto cota=[](P q){return altura(q)+terreno::alturaSolo(q);};
 double zf=cota(p+f*1.1),zb=cota(p-f*1.1),zr=cota(p+r*.65),zl=cota(p-r*.65);
 glTranslated(p.x,p.y,(zf+zb+zr+zl)*.25);glRotated(a*180/PI,0,0,1);
 glRotated(atan((zb-zf)/2.2)*180/PI,0,1,0);
 glRotated(atan((zr-zl)/1.3)*180/PI,1,0,0);
}
// Base clara e parques. As copas de morros.h crescem só sobre estas camadas.
bool vegetal(uint32_t cor){return cor==0xcdbda7||cor==0x85984e;}
// Chão dos morros: do tom da cidade, embaixo, ao verde-oliva sombreado da Ilha Urubuqueçaba.
// Luz de noroeste calculada sobre a mesma superfície nas duas escalas.
// bruma leva a encosta ao tom do horizonte conforme a distância.
void mata(P p,double z,uint32_t cor=0xcdbda7,double bruma=0){
 double sombra=clamp((altura(p+P{24,24})-altura(p-P{24,24}))/170.,-.13,.14);
 double t=min(1.,z/13.),l=sombra+.025*sin(p.x*1.27+p.y*2.3)+.022*cos(p.y*.37);
 double base[3]={.99,.93,.82},chao[3]={.40+l,.43+l,.25+l*.7},ceu[3]={.80,.90,.93};
 if(cor!=0xcdbda7)for(int k=0;k<3;k++)base[k]=min(1.,(cor>>(16-8*k)&255)/255./.8);
 for(int k=0;k<3;k++){base[k]+=(chao[k]-base[k])*t;base[k]+=(ceu[k]-base[k])*max(bruma,bruma>0?t:0.);}
 glTexCoord2d(p.x/145.,p.y/145.);glColor3d(base[0],base[1],base[2]);
}
// Divide a cartografia nos planos da grade, inclusive nas diagonais.
// Assim a faixa de asfalto e a base usam a mesma superfície.
using Poligono=array<P,12>;
void recortar(const Poligono &pts,int n,int eixo,int cor,double offset){
 for(;eixo<3;eixo++){
  P normal=eixo==0?P{1,0}:eixo==1?P{0,1}:P{1,1};
  double lo=pts[0].dot(normal),hi=lo;
  for(int k=1;k<n;k++){double t=pts[k].dot(normal);lo=min(lo,t);hi=max(hi,t);}
  double limite=(floor((lo+1e-6)/passo)+1)*passo;
  if(limite>=hi-1e-6)continue;
  Poligono a,b;int na=0,nb=0;
  P p=pts[n-1];double u=p.dot(normal)-limite;
  for(int k=0;k<n;k++){
   P q=pts[k];double t=q.dot(normal)-limite;
   if(u*t<0){P s=p+(q-p)*(u/(u-t));a[na++]=b[nb++]=s;}
   if(t<=0)a[na++]=q;
   if(t>=0)b[nb++]=q;
   p=q;u=t;
  }
  if(na>=3)recortar(a,na,eixo+1,cor,offset);
  if(nb>=3)recortar(b,nb,eixo,cor,offset);
  return;
 }
 for(int i=1;i+1<n;i++)for(P p:{pts[0],pts[i],pts[i+1]}){
  double z=altura(p);
  if(vegetal(cor))mata(p,z,cor);
  else color(cor);
  v(p,z+offset);
 }
}
// Cada bloco distante tem o chão opaco e, por cima, uma camada de copas.
struct Horizonte{GLuint chao=0,copas=0;P olho;};
Horizonte horizonte(int x,int y,int lado,P olho){
 // As serras mais afastadas usam metade da resolução, e as do fundo, um quarto.
 Horizonte r;r.olho=olho;const double longe=(P{x+lado*.5,y+lado*.5}-olho).len(),s=longe>9000?256:longe>3500?128:64;
 auto bruma=[&](P p){return .80*(1-exp(-max(0.,(p-olho).len()-500)/6500));};
 auto percorrer=[&](auto usar){
  for(int j=y;j<y+lado;j+=s)for(int i=x;i<x+lado;i+=s){
   P a{double(i),double(j)},b=a+P{s,0},c=a+P{0,s},e=a+P{s,s};
   if(porchat::cobre(a)||porchat::cobre(b)||porchat::cobre(c)||porchat::cobre(e))continue;
   if(altura(a)+altura(b)+altura(c)+altura(e)>0)usar(array<P,6>{a,b,c,c,b,e});
  }
 };
 r.chao=glGenLists(1);glNewList(r.chao,GL_COMPILE);glBindTexture(GL_TEXTURE_2D,textura);glBegin(GL_TRIANGLES);
 percorrer([&](const array<P,6> &q){for(P p:q){double z=altura(p);mata(p,z,0xcdbda7,bruma(p));v(p,z);}});
 glEnd();glEndList();
 bool tem=false;percorrer([&](const array<P,6> &q){for(P p:q)tem|=morros::verde(p,altura(p))>0;});
 if(!tem)return r;
 r.copas=glGenLists(1);glNewList(r.copas,GL_COMPILE);glBindTexture(GL_TEXTURE_2D,morros::textura);glBegin(GL_TRIANGLES);
 percorrer([&](const array<P,6> &q){
  double m[6],soma=0;for(int k=0;k<6;k++)soma+=m[k]=morros::verde(q[k],altura(q[k]));
  if(soma==0)return;
  for(int k=0;k<6;k++){
   P p=q[k];double z=altura(p),gx=(altura(p+P{32,0})-altura(p-P{32,0}))/64,gy=(altura(p+P{0,32})-altura(p-P{0,32}))/64,l=sqrt(1+gx*gx+gy*gy);
   morros::tinta(p,-gx/l,1/l,clamp(.42+1.1*(gx+gy)*-.5,.12,.8),m[k]*(1-bruma(p)));v(p,z+.4+5*m[k]);
  }
 });
 glEnd();glEndList();return r;
}
// Segundo plano com projeção própria para manter a precisão perto do jogador.
void panorama(P eye,P frente,double aspecto,double abertura){
 if(cotas.empty())return;
 glDepthMask(GL_TRUE);glClear(GL_DEPTH_BUFFER_BIT);
 glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(abertura,aspecto,180,22000);
 glMatrixMode(GL_MODELVIEW);
 // A planície entre o observador e as serras também cobre o fundo ao olhar do alto.
 color(0xbecbc1);glBegin(GL_QUADS);
 for(P r:{P{-1,-1},P{-1,1},P{1,1},P{1,-1}})v(eye+r*20000,-2);
 glEnd();
 // O mar, os rios e a baía aparecem inteiros por trás da malha local, até o horizonte.
 static GLuint mar=0;
 if(!mar){
  mar=glGenLists(1);glNewList(mar,GL_COMPILE);color(0x417d83);glBegin(GL_QUADS);
  constexpr double xm=-20480,ym=-3584,xM=5120,yM=13312,z=terreno::cotaMar;
  for(auto &q:marLonge){
   double y=ym+q[0]*64,a=xm+q[1]*64,b=xm+q[2]*64;
   v({a,y},z);v({b,y},z);v({b,y+64},z);v({a,y+64},z);
  }
  v({-12000,yM},z);v({xM,yM},z);v({10000,21000},z);v({-12000,21000},z);
  v({xM,10800},z);v({10000,21000},z);v({xM,yM},z);v({xM,yM},z);
  glEnd();glEndList();
 }
 glCallList(mar);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);
 static map<pair<int,int>,Horizonte> blocos;bool refazer=true;vector<GLuint> visiveis;
 constexpr int lado=2048;
 for(int y=y0;y<y0+(ny-1)*passo;y+=lado)for(int x=x0;x<x0+(nx-1)*passo;x+=lado){
  P d=P{x+lado*.5,y+lado*.5}-eye;
  double dist=d.len(),prof=d.dot(frente);
  if(dist>21000||prof< -1500||abs(d.dot(frente.right()))>max(0.,prof)*aspecto+3400)continue;
  auto &bloco=blocos[{x,y}];
  // A bruma depende da distância. Um bloco por quadro acompanha o jogador.
  if(bloco.chao&&(bloco.olho-eye).len()>700&&refazer){
   refazer=false;
   for(GLuint id:{bloco.chao,bloco.copas})if(id){
#ifdef SANTOS_WEB
    gpu::apagar(id);
#else
    glDeleteLists(id,1);
#endif
   }
   bloco={};
  }
  if(!bloco.chao)bloco=horizonte(x,y,lado,eye);
  glCallList(bloco.chao);if(bloco.copas)visiveis.push_back(bloco.copas);
 }
 // As copas usam as fotos da ilha. A transparência deixa ver a bruma e a base clara.
 glBindTexture(GL_TEXTURE_2D,morros::textura);
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 for(GLuint id:visiveis)glCallList(id);
 glDisable(GL_BLEND);
 glDisable(GL_TEXTURE_2D);urubuquecaba::fundo(eye);ponte_pensil::fundo(eye);porchat::desenhar(eye,true);
 glDepthMask(GL_TRUE);glClear(GL_DEPTH_BUFFER_BIT);
 glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(abertura,aspecto,planoPerto,600);
 glMatrixMode(GL_MODELVIEW);
}
}
