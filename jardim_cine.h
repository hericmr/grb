// Jardim da orla em volta do Cine Arte, traçado sobre uma vista aérea.
// Os pontos estão em pixels dessa vista: 5,95 px por metro, praia no alto.
namespace jardim {
P planta(double u,double w){return cine::local(1.7+(u-410)/5.95,7.6+(w-167)/5.95);}
// O cinema do jogo fica 1,2 m a oeste do contorno da vista.
P perto(double u,double w){return planta(u-7,w);}
vector<P> tracar(const vector<P> &v){vector<P> r;for(P p:v)r.push_back(planta(p.x,p.y));return r;}
bool no(const vector<P> &v,P p){
 bool d=false;
 for(size_t i=0,j=v.size()-1;i<v.size();j=i++)
  if((v[i].y>p.y)!=(v[j].y>p.y)&&p.x<(v[j].x-v[i].x)*(p.y-v[i].y)/(v[j].y-v[i].y)+v[i].x)d=!d;
 return d;
}
// Contorno externo do passeio, do lado da ciclovia até o caminho leste.
const vector<P> terrenoTodo=tracar({{47,243},{60,205},{80,150},{100,105},{115,75},{140,56},{190,47},{300,46},{342,45},{362,34},{392,27},{438,27},{460,36},{478,44},{560,44},{640,43},{699,42},{699,243}});
const vector<P> passeioMar=tracar({{47,243},{60,205},{80,150},{100,105},{115,75},{140,56},{190,47},{300,46},{342,45},{362,34},{392,27},{438,27},{460,36},{478,44},{560,44},{640,43},{699,42},
 {699,71},{640,72},{560,73},{478,75},{342,77},{300,79},{195,81},{160,88},{138,99},{121,118},{100,160},{82,208},{72,243}});
const vector<P> alameda=tracar({{-12,243},{12,190},{44,130},{76,76},{108,62},{118,76},{100,105},{80,150},{60,205},{47,243}});
const vector<P> patio={perto(328,74),perto(346,112),perto(378,180),perto(392,215),perto(398,244),perto(434,244),perto(438,215),perto(449,175),perto(472,118),perto(480,74)};
const vector<P> caminhoLeste=tracar({{665,60},{699,60},{699,243},{665,243}});
const P roda=planta(498,140);
constexpr double raioRoda=3.5;
const vector<P> ligacao=tracar({{455,104},{490,120},{486,157},{448,150}});
const vector<P> terra=tracar({{232,170},{235,186},{222,206},{206,216},{199,232},{183,231},{189,213},{204,199},{216,180}});
vector<P> petalas(P c,const vector<P> &pontas,double largura){
 // Pétalas arredondadas que se encontram no centro.
 vector<pair<double,P>> ordem;for(P q:pontas)ordem.push_back({(q-c).angle(),q});
 sort(ordem.begin(),ordem.end(),[](auto &a,auto &b){return a.first<b.first;});
 vector<P> r;
 for(auto &[ang,q]:ordem){
  P d=dir(ang),l=d.right();double comp=(q-c).len();
  r.push_back(c+d*(largura*.62)-l*(largura*.42));
  for(int i=0;i<=8;i++){double t=-PI/2+i*PI/8;r.push_back(c+d*(comp-largura*.5+largura*.5*cos(t))+l*(largura*.5*sin(t)));}
  r.push_back(c+d*(largura*.62)+l*(largura*.42));
 }
 return r;
}
vector<P> meiaLua(P c,double raio,double largura,double de,double ate){
 vector<P> r;
 for(int i=0;i<=14;i++)r.push_back(c+dir(de+(ate-de)*i/14)*(raio+largura/2));
 for(int i=14;i>=0;i--)r.push_back(c+dir(de+(ate-de)*i/14)*(raio-largura/2));
 return r;
}
const vector<vector<P>> flores={
 petalas(planta(303,213),{planta(288,193),planta(331,212),planta(287,232)},1.9),
 petalas(planta(538,212),{planta(496,214),planta(525,181),planta(587,237)},2.5),
 meiaLua(planta(164,133),3.6,1.6,cine::giro+PI*.72,cine::giro+PI*1.52)};
const vector<P> bancos={planta(270,173),planta(279,173),planta(651,163),planta(660,165),planta(470,171)};
bool dentro(P p){
 P d=p-cine::centro;if(abs(d.x)>75||abs(d.y)>45)return false;
 return no(terrenoTodo,p)||no(alameda,p);
}
bool calcado(P p){
 P d=p-cine::centro;if(abs(d.x)>75||abs(d.y)>45)return false;
 return no(alameda,p)||no(passeioMar,p)||no(patio,p)||no(caminhoLeste,p)||no(ligacao,p)||(p-roda).len()<raioRoda;
}
bool semTufo(P p){
 P d=p-cine::centro;if(abs(d.x)>75||abs(d.y)>45)return false;
 if(calcado(p)||no(terra,p))return true;
 for(auto &f:flores)if(no(f,p))return true;
 return false;
}
bool colisao(P p,double r){
 P d=p-cine::centro;if(abs(d.x)>75||abs(d.y)>45)return false;
 if((p-roda).len()<.95+r)return true;
 for(P b:bancos){P q=p-b;if(hypot(max(0.,abs(q.dot(cine::eixo))-.27),max(0.,abs(q.dot(cine::frente))-1.7))<r)return true;}
 return false;
}
enum Tinta{Lisa,Relva,Mosaico,Laje};
void area(const vector<P> &pontos,int cor,Tinta tinta,double z){
 mapa::Area a;if(!mapa::triangular(a,pontos))return;
 if(tinta!=Lisa){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,tinta==Relva?gramado::textura:tinta==Mosaico?calcada::textura:lajotaTex);}
 glBegin(GL_TRIANGLES);
 for(auto &t:a.tris)for(P p:t){
  if(tinta==Relva){color(cor,.95+.06*sin(p.x*.19+p.y*.15));glTexCoord2d((p.x+.31*p.y)/6.5,(p.y-.31*p.x)/6.5);}
  else color(cor);
  if(tinta==Mosaico)calcada::coordenadas(p);
  if(tinta==Laje){P q=p-cine::centro;glTexCoord2d(q.dot(cine::eixo)/5,q.dot(cine::frente)/5);}
  v(p,z);
 }
 glEnd();if(tinta!=Lisa)glDisable(GL_TEXTURE_2D);
}
vector<P> circulo(P c,double r){vector<P> v;for(int i=0;i<32;i++)v.push_back(c+dir(i*PI/16)*r);return v;}
// Guia clara nas bordas do gramado.
void guia(const vector<P> &v,bool fechada=true){
 color(0xe6dccb);glBegin(GL_QUADS);
 for(size_t i=0;i+(fechada?0:1)<v.size();i++){
  P a=v[i],b=v[(i+1)%v.size()],d=b-a;double l=d.len();if(l<.01)continue;
  P n=d.right()*(.09/l);d=d*(.09/l);
  ::v(a-n-d,.018);::v(b-n+d,.018);::v(b+n+d,.018);::v(a+n-d,.018);
 }
 glEnd();
}
bool aoAlcance(P olho,double d){return (olho-cine::centro).len()<d;}
// Pintado logo depois do terreno, antes dos pisos do editor.
void chao(P olho){
 if(!aoAlcance(olho,340))return;
 static GLuint listas=0;
 if(!listas){
  listas=glGenLists(2);glNewList(listas,GL_COMPILE);
  constexpr int rosado=0xe3bda8;
  area(alameda,0xd9bfab,Laje,.014);
  area(terrenoTodo,0xfff9e9,Relva,.014);
  glEndList();glNewList(listas+1,GL_COMPILE);
  area(patio,rosado,Laje,.015);area(ligacao,rosado,Laje,.015);area(caminhoLeste,rosado,Laje,.015);
  area(circulo(roda,raioRoda),0xecd2c2,Laje,.016);
  area(passeioMar,0xffffff,Mosaico,.017);
  guia(passeioMar);guia({patio.begin(),patio.begin()+5},false);guia({patio.begin()+5,patio.end()},false);
  guia({caminhoLeste[0],caminhoLeste[3]},false);
  area(terra,0x9d7650,Lisa,.016);
  for(auto &f:flores){
   P c;for(P p:f)c=c+p*(1./f.size());
   vector<P> borda;for(P p:f)borda.push_back(p+(p-c)*(.16/max(.3,(p-c).len())));
   area(borda,0xb9a245,Lisa,.017);area(f,0x5a2230,Lisa,.018);
  }
  glEndList();
 }
 glEnable(GL_POLYGON_OFFSET_FILL);glPolygonOffset(-1,-2);
 glCallList(listas);
 // Os pisos de cima ficam no mesmo plano: vale a ordem em que são pintados.
 glDepthMask(GL_FALSE);glPolygonOffset(-3,-8);glCallList(listas+1);glDepthMask(GL_TRUE);
 glPolygonOffset(0,0);glDisable(GL_POLYGON_OFFSET_FILL);
}
void objetos(P olho){
 if(!aoAlcance(olho,170))return;
 static GLuint lista=0;
 if(!lista){
  lista=glGenLists(1);glNewList(lista,GL_COMPILE);
  // Folhagem roxa dos canteiros.
  mt19937 rng(4418);auto sorte=[&]{return double(rng()&65535)/65536;};
  constexpr int tons[]={0x8c2342,0x7a1d3c,0xa32f4c,0x6b1a3a};
  glBegin(GL_TRIANGLES);
  for(auto &f:flores){
   P a{1e9,1e9},b{-1e9,-1e9};for(P p:f){a={min(a.x,p.x),min(a.y,p.y)};b={max(b.x,p.x),max(b.y,p.y)};}
   for(double x=a.x;x<b.x;x+=.27)for(double y=a.y;y<b.y;y+=.27){
    P p{x+.2*sorte(),y+.2*sorte()};if(!no(f,p))continue;
    double giro=sorte()*2*PI,h=.24+.2*sorte();int tom=tons[rng()%4];
    for(int k=0;k<4;k++){
     P d=dir(giro+k*PI/2),l=d.right()*.1;
     color(tom,.62);v(p,.02);color(tom,.95+.25*sorte());v(p+d*.2-l,h);v(p+d*.2+l,h*.9);
    }
   }
  }
  glEnd();
  for(P b:bancos){
   glPushMatrix();glTranslated(b.x,b.y,0);glRotated(cine::giro*180/PI,0,0,1);
   for(int s:{-1,1})box(0,s*1.2,.01,.42,.18,.4,0xd9d5ca);
   box(0,0,.41,.54,3.4,.09,0xf6f3ea);glPopMatrix();
  }
  // Pedestal baixo no centro da roda.
  glPushMatrix();glTranslated(roda.x,roda.y,0);
  cylinder({},.01,.18,.95,.95,0xd8cdbc,24);cylinder({},.18,.2,.95,.01,0xe6dccd,24);
  cylinder({},.18,.5,.6,.55,0x9a958c,8);cylinder({},.5,.52,.55,.01,0xb2ada3,8);
  cylinder({},.5,1.25,.26,.2,0x857f77,8);cylinder({},1.25,1.36,.32,.32,0xa29c92,8);cylinder({},1.36,1.38,.32,.01,0xb2ada3,8);
  glPopMatrix();
  glEndList();
 }
 glCallList(lista);
}
}
