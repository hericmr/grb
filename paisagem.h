// Materiais e paisagismo da orla. Todos os vértices usam metros.
GLuint mosaic,areiaTex,lajotaTex;
GLuint skyTex,grain,signs[5];
GLuint material(string name,bool wrap=false){
#ifdef SANTOS_WEB
 return texturaWeb(name,wrap);
#else
 auto s=cairo_image_surface_create_from_png(("dados/"+name+".png").c_str());
 if(cairo_surface_status(s))throw runtime_error("Material ausente: "+name);
 return texture(s,wrap);
#endif
}
#include "calcada_orla.h"
#include "gramado.h"
#include "arvores.h"
#include "fachadas.h"
#include "pisos.h"
#include "gonzaga_osm.h"
namespace construcoes { void iniciar(); }
namespace morros { void carregar(); }
void windows(){
 gonzaga_osm::carregar();
 construcoes::iniciar();pisos::iniciar();
 gramado::carregar();
 relevo::carregar();relevo::textura=material("mata",true);morros::carregar();
 for(int i=0;i<5;i++)signs[i]=material("placa"+to_string(i));
 calcada::textura=material("calcada-orla",true);
 mosaic=material("mosaico",true);
 areiaTex=material("areia",true);
 lajotaTex=material("lajota",true);
 grain=material("granito",true);
 initTrees();
}
void cylinder(P p,double h,double z,double r,double R,int c,int n=16){
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=n;i++){
  P d=dir(i*2*PI/n);color(c,.79-.2*d.y-.11*d.x);v(p+d*r,h);v(p+d*R,z);
 }glEnd();
 color(c);glBegin(GL_POLYGON);for(int i=0;i<n;i++)v(p+dir(i*2*PI/n)*R,z);glEnd();
}
void sky(P eye){
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,skyTex);color(0xffffff);
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=160;i++){
  double t=i/160.;P p=eye+dir(t*PI*2)*450;
  glTexCoord2d(t,.998);v(p,-15);glTexCoord2d(t,.002);v(p,356);
 }glEnd();glDisable(GL_TEXTURE_2D);
}
void soil(P pos){
 if(!usarPng||relevo::altura(pos)>0)return;
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,grain);color(0xffffff);
 glDisable(GL_FOG);glEnable(GL_BLEND);glBlendFunc(GL_DST_COLOR,GL_SRC_COLOR);
 glDepthMask(GL_FALSE);glDepthFunc(GL_LEQUAL);
 glBegin(GL_QUADS);
 for(P offset:vector<P>{{-1,-1},{1,-1},{1,1},{-1,1}}){
  P a=pos+offset*125;glTexCoord2d(a.x/9,a.y/9);v(a,.006);
 }
 glEnd();glDepthFunc(GL_LESS);glDepthMask(GL_TRUE);glDisable(GL_BLEND);glEnable(GL_FOG);glDisable(GL_TEXTURE_2D);
}
#include "gonzaga.h"
// Triangular telhados côncavos (ex.: edifício em U atrás do Museu de Pesca) por ear-clipping 2D.
void telhadoPoligono(const vector<P> &orig,double h){
 vector<P> pts;pts.reserve(orig.size());
 for(P p:orig)if(pts.empty()||(p-pts.back()).len()>1e-4)pts.push_back(p);
 if(pts.size()>1&&(pts.front()-pts.back()).len()<=1e-4)pts.pop_back();
 if(pts.size()<3)return;
 if(pts.size()<=4){glBegin(GL_POLYGON);for(P b:pts)v(b,h);glEnd();return;}
 double area=0;
 for(size_t i=0;i<pts.size();i++){P a=pts[i],b=pts[(i+1)%pts.size()];area+=a.x*b.y-b.x*a.y;}
 if(area<0)reverse(pts.begin(),pts.end());
 auto cross=[](P a,P b,P c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);};
 glBegin(GL_TRIANGLES);
 while(pts.size()>3){
  bool achou=false;
  size_t n=pts.size();
  for(size_t i=0;i<n;i++){
   P a=pts[(i+n-1)%n],b=pts[i],c=pts[(i+1)%n];
   if(cross(a,b,c)<=1e-6)continue;
   bool livre=true;
   for(size_t j=0;j<n;j++){
    if(j==(i+n-1)%n||j==i||j==(i+1)%n)continue;
    P p=pts[j];
    if(cross(a,b,p)>=-1e-7&&cross(b,c,p)>=-1e-7&&cross(c,a,p)>=-1e-7){livre=false;break;}
   }
   if(livre){
    v(a,h);v(b,h);v(c,h);
    pts.erase(pts.begin()+i);
    achou=true;break;
   }
  }
  if(!achou)break;
 }
 if(pts.size()==3){v(pts[0],h);v(pts[1],h);v(pts[2],h);}
 glEnd();
}
#include "construcoes.h"
#include "coberturas_geradas.h"
bool telhadoOSM2World(const Shape &s){
 if(s.pts.size()!=4||s.h>10||s.name!="-")return false;
 array<int,9> chave{};
 for(int i=0;i<4;i++){
  chave[2*i]=lround(s.pts[i].x*100);
  chave[2*i+1]=lround(s.pts[i].y*100);
 }
 // A altura é o último campo. Basta a planta coincidir, e o telhado acompanha a parede.
 chave[8]=INT_MIN;
 auto it=coberturas::faixas.lower_bound(chave);
 if(it==coberturas::faixas.end()||!equal(chave.begin(),chave.end()-1,it->first.begin()))return false;
 double sobe=s.h-it->first[8]*.01;
 glBegin(GL_TRIANGLES);
 for(int i=it->second.first;i<it->second.second;i++){
  const auto &f=coberturas::faces[i];
  color(f.cor,f.luz);
  for(int j=0;j<9;j+=3)v({f.xyz[j],f.xyz[j+1]},f.xyz[j+2]+sobe);
 }
 glEnd();
 return true;
}
// Deslocamento horizontal por metro de altura. A planta e as entradas ficam fixas.
// O primeiro vértice identifica cada edifício da base local, sem alterar seus vizinhos.
P inclinacaoOrla(const Shape &s){
 if(s.name=="regional"||s.pts.empty())return {};
 P a=s.pts[0];
 if(a.y<4190||a.y>4320||a.x<470||a.x>915)return {};
 struct Torre{P inicio;double altura;P desvio;};
 static constexpr Torre torres[]={
  {{477.59,4198.02},60,{.042,.012}},
  {{513.85,4206.49},38,{-.032,.014}},
  {{791.35,4284.74},31,{-.052,-.013}},
  {{861.39,4308.45},47,{.055,.011}},
  {{879.67,4312.32},47,{-.031,.006}},
  {{906.11,4310.38},36,{.036,.018}}
 };
 for(auto &t:torres)if(s.h==t.altura&&(a-t.inicio).len()<.02)return t.desvio;
 return {};
}
#include "estuario.h"
void building(const Shape &s){
 if(estuario::eh(s)){estuario::desenhar(s);return;}
 P a=s.pts.back(),mid;for(P b:s.pts)mid=mid+b;mid=mid*(1./s.pts.size());
 int seed=abs(int(a.x*13+a.y*71));
 double base=relevo::altura(mid);
 for(P p:s.pts)base=max(base,relevo::altura(p));
 glPushMatrix();glTranslated(0,0,base);
 P desvio=inclinacaoOrla(s);
 if(desvio.x||desvio.y){
#ifdef SANTOS_WEB
  Mat m;m.m[8]=desvio.x;m.m[9]=desvio.y;obj=obj*m;
#else
  GLdouble m[]={1,0,0,0,0,1,0,0,desvio.x,desvio.y,1,0,0,0,0,1};
  glMultMatrixd(m);
#endif
 }
 auto modelo=gonzaga_osm::buscar(s);
 if(modelo)gonzaga_osm::desenhar(*modelo,s,mid,seed);
 bool inclinado=modelo||telhadoOSM2World(s);
 double h=s.h;
 bool local=noGonzaga(mid);
 int tipo=construcoes::tipoAna(s.name);
 bool especial=tipo>=0;
 // Cada passagem usa uma só textura: paredes, portas e peças lisas. As lojas ficam em comercio.h.
 struct Lado{P a,b,n;double l,luz;};
 vector<Lado> lados;
 for(P b:s.pts){
  P ab=b-a;double l=ab.len();if(l<.01){a=b;continue;}
  P n=ab.right()*(1/l);if(n.dot(a-mid)<0)n=n*(-1);
  lados.push_back({a,b,n,l,.85-.17*n.x-.17*n.y});
  a=b;
 }
 int tinta=construcoes::tinta(seed);
 if(!modelo&&!especial){
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,construcoes::modulos[construcoes::estilo(s,seed)]);
  glBegin(GL_QUADS);
  for(auto &q:lados)construcoes::parede(q.a,q.b,base,h,tinta,q.luz,-base);
  glEnd();glDisable(GL_TEXTURE_2D);
 }
 if(!modelo&&!especial){
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,fachadas::portas);glBegin(GL_QUADS);
  for(auto &q:lados)construcoes::entradas(q.a,q.b,q.n,0,q.luz,seed);
  glEnd();glDisable(GL_TEXTURE_2D);
 }
 for(auto &q:lados){
  P a=q.a,b=q.b,n=q.n,ab=b-a,f=ab*(1/q.l);double l=q.l,br=q.luz;
  if(especial)construcoes::paredeAna(a,b,base,h,tipo,br);
  if(local&&h<=8&&l>7&&l<38&&n.y>.5){
   // Gradil baixo sobre mureta, com abertura central para o portão.
   P A=a+n*.35;
   for(int lado:{0,1}){
    P C=A+ab*(lado*.56),D=C+ab*.44;
    color(0xe8dfca,br);quad(C,D,0,.46);
    color(0x34403d,br);quad(C,D,1.78,1.85);
    for(double j=0;j<l*.44;j+=.19)quad(C+f*j,C+f*(j+.035),.46,1.78);
    for(P t:{C,D})box(t.x,t.y,0,.23,.23,2.02,0xece4d3);
   }
  }
  if(especial){color(0xe1d9ca,br);quad(a,b,h,h+.4);}
 }
 if(!inclinado){
  if(especial){color(0xd5cbbb);telhadoPoligono(s.pts,h);}
  else construcoes::cobertura(s,h,seed);
 }else if(modelo&&h>10)construcoes::topoPredio(s,h,seed);
 glPopMatrix();
}
// Na orla, a pintura e as guias vêm de dados/ciclovia-orla.txt.
void bikeLane(P a,P b,double width=2.26,bool orla=false){
 P d=b-a;double L=d.len();if(L<.1)return;
 P f=d*(1/L),r=f.right();double half=max(1.15,width*.62);
 auto cota=[](P q,double extra){return relevo::altura(q)+terreno::alturaSolo(q)+extra;};
 // Asfalto terracota da ciclovia, acompanhando rampas entre rua e calçada.
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,pisos::cimento);color(orla?0xa65a50:0xb85f42,1.06);glBegin(GL_QUADS);
 int partes=max(1,int(ceil(L/2.6)));
 for(int k=0;k<partes;k++){
  P u=a+d*(double(k)/partes),w=a+d*(double(k+1)/partes);
  // Ao cruzar uma guia, fatias curtas acompanham o degrau sem deixar o piso atravessar.
  double c[]={cota(u-r*half,0),cota(u+r*half,0),cota(w+r*half,0),cota(w-r*half,0),cota((u+w)*.5,0)};
  int fatias=*max_element(c,c+5)-*min_element(c,c+5)>.03?8:1;
  for(int q=0;q<fatias;q++){
   P e=u+(w-u)*(double(q)/fatias),g=u+(w-u)*(double(q+1)/fatias);
   // Na orla, a fatia que encosta na calçada fica inteira no nível dela, sem degrau no meio da pista.
   double nivel=-1e9;
   if(orla&&fatias>1)for(P m:{e,g,(e+g)*.5})for(int k=-4;k<=4;k++)nivel=max(nivel,cota(m+r*(half*k*.25),0));
   for(int lado=0;lado<(fatias>1?4:1);lado++){
    double x0=fatias>1?-half+half*.5*lado:-half,x1=fatias>1?x0+half*.5:half;
    P p[]={e+r*x0,e+r*x1,g+r*x1,g+r*x0};
    double alto=-1e9;for(P k:p)alto=max(alto,cota(k,0));alto=max(alto,cota((p[0]+p[2])*.5,0));alto=max(alto,nivel);
    for(P k:p){glTexCoord2d(k.x/3.1,k.y/3.1);v(k,(fatias>1?alto:cota(k,0))+(orla?.031:.023));}
   }
  }
 }
 glEnd();
 // Pontas arredondadas cobrem a falha entre dois trechos que mudam de direção.
 for(P o:{a,b}){
  double z=cota(o,orla?.030:.022);
  if(abs(cota(o+f*half,.022)-z)>.03||abs(cota(o-f*half,.022)-z)>.03||abs(cota(o+r*half,.022)-z)>.03||abs(cota(o-r*half,.022)-z)>.03)continue;
  glBegin(GL_TRIANGLES);
  for(int k=0;k<14;k++)for(P q:{o,o+dir(k*PI/7)*half,o+dir((k+1)*PI/7)*half}){glTexCoord2d(q.x/3.1,q.y/3.1);v(q,z);}
  glEnd();
 }
 glDisable(GL_TEXTURE_2D);
 if(orla)return;
 // Linha central branca tracejada.
 color(0xf4eee2);glBegin(GL_QUADS);
 for(double t=1.1;t<L;t+=5.3){
  P p=a+f*t,q=a+f*min(t+2.2,L);
  double zp=cota(p,.027),zq=cota(q,.027);
  v(p-r*.055,zp);v(p+r*.055,zp);v(q+r*.055,zq);v(q-r*.055,zq);
 }
 glEnd();
 // Símbolo simplificado de bicicleta em traço, repetido ao longo do trecho.
 auto segmento=[&](P x,P y){
  glBegin(GL_QUADS);P n=(y-x).right();double z=n.len();if(z>.001)n=n*(.045/z);
  double zx=cota(x,.031),zy=cota(y,.031);
  v(x-n,zx);v(x+n,zx);v(y+n,zy);v(y-n,zy);glEnd();
 };
 for(double t=10;t<L-4;t+=42){
  P c=a+f*t,w1=c-f*1.05-r*.31,w2=c+f*1.05-r*.31,bb=c-r*.48;
  color(0xf4eee2);
  for(P w:{w1,w2}){glBegin(GL_LINE_LOOP);for(int i=0;i<16;i++){P q=w+dir(i*2*PI/16)*.34;v(q,cota(q,.032));}glEnd();}
  segmento(w1,bb);segmento(bb,w2);segmento(w1,w2);segmento(bb,c+f*.35+r*.45);
  segmento(c+f*.35+r*.45,c-f*.12+r*.48);segmento(c-f*.12+r*.48,w2);
  segmento(c+f*.35+r*.45,c+f*.55+r*.08);
  segmento(w1,c-f*.55-r*.05);
 }
}
void waterfront(P pos){
 for(int i=20;i<4090;i+=20){
  double a;P p=along(i,a);if((p-pos).len()>240)continue;
  P f=dir(a),r=f.right();
  if(i%280==0){
   P q=p+r*6.7;cylinder(q,0,5,.09,.07,0x96968e);
   P b=q-r*3.4; color(0x525a5b);quad(b,q,4.85,5);
   glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,signs[min(4,i/900)]);color(0xffffff);
   glBegin(GL_QUADS);glTexCoord2d(0,0);v(b,4);glTexCoord2d(1,0);v(q,4);glTexCoord2d(1,1);v(q,4.85);glTexCoord2d(0,1);v(b,4.85);glEnd();glDisable(GL_TEXTURE_2D);
  }
  if(i%160==60){
   double zFaixa=(usarPng?0.:terreno::cotaRua)+.022;
   color(0xeee8da);glBegin(GL_QUADS);
   for(int j=-6;j<=6;j++){
    P b=p+r*(j*.82);v(b,zFaixa);v(b+r*.44,zFaixa);v(b+r*.44+f*3.3,zFaixa);v(b+f*3.3,zFaixa);
   }glEnd();
  }
 }
}
#include "bandeiras.h"
void square(P pos,double clock){
 if((pos-bandeiras::centro).len()>280)return;
 glPushMatrix();glTranslated(bandeiras::centro.x,bandeiras::centro.y,0);
 glRotated(bandeiras::rumo*180/PI,0,0,1);
 static GLuint lista=0;
 if(!lista){
  lista=glGenLists(1);glNewList(lista,GL_COMPILE);
  bandeiras::chao();bandeiras::baseBandeiras();bandeiras::fonte();bandeiras::carroEletrico();
  for(int i=0;i<27;i++){
   P p=bandeiras::mastro(i);
   cylinder(p,.06,.38,.19,.15,0xf4ede1,8);
   cylinder(p,.38,10,.064,.047,0xd3d4d1,8);
   cylinder(p,10,10.14,.086,.04,0xe0b554,8);
  }
  glEndList();
 }
 glCallList(lista);
 P q{};
 glBegin(GL_LINES);
 for(int i=0;i<100;i++){
  P d=dir(i*2.4);
  for(int j=0;j<12;j++){
   color(i%2?0xd7f4fc:0xa1dce3);
   for(int k=0;k<2;k++){
    double t=(j+k)/12.;
    if(i<65)v(q+d*(1.18+t*4.25),.57+(1-t)*2.55+6*t*(1-t));
    else v(q+d*t*.95,3.34+(12+sin(clock+i)*3)*t*(1-t));
   }
  }
 }glEnd();
 int shades[]={0x2b61a0,0x2a864e,0xd64534,0xe7b746,0xeeeeee};
 for(int i=0;i<27;i++){
  P p=bandeiras::mastro(i);
  int stripes=i==9?13:3;
  for(int j=0;j<stripes;j++){
   color(i==13?0x13854a:i==9?(j%2?0xf8f6ee:0x151922):shades[(i+j)%5]);glBegin(GL_QUAD_STRIP);
   for(int l=0;l<=8;l++){
    double t=l/8.;P b=p+P{t*1.62,.27*sin(t*6+clock*2+i)*t};
    double h=9.8-j*1.26/stripes-.68*t+.1*sin(t*5+clock*2);
    v(b,h);v(b,h-1.26/stripes);
   }glEnd();
  }
  if(i==13){
   auto flagVertex=[&](double t,double h){v(p+P{t*1.62,.27*sin(t*6+clock*2+i)*t-.055},9.17-.68*t+.1*sin(t*5+clock*2)+h);};
   color(0xfadb2a);glBegin(GL_QUAD_STRIP);
   for(int j=1;j<=9;j++){double t=j*.1,h=.48-abs(t-.5)*1.2;flagVertex(t,h);flagVertex(t,-h);}glEnd();
   color(0x1e4285);glBegin(GL_POLYGON);
   for(int j=0;j<24;j++){P t=dir(j*PI/12);v(p+P{.81+t.x*.235,-.27},8.83+t.y*.24);}glEnd();
  }
 }
 glPopMatrix();
}

// Agrupar fachadas por textura mantém o custo de desenho por quadra baixo.
void desenharEdificacoes(const Cell &cell){
 struct Predio{const Shape *s;P centro;double topo;int tom;};
 array<vector<Predio>,fachadas::total> grupos;
 bool vazio=true;
 for(const auto &s:cell.houses)if(s.name=="regional"){
  P centro;double base=0;
  for(P p:s.pts){centro=centro+p;base=max(base,relevo::altura(p));}
  centro=centro*(1./s.pts.size());
  int tom=abs(int(centro.x*13+centro.y*71));
  if(auto modelo=gonzaga_osm::buscar(s)){
   glPushMatrix();glTranslated(0,0,max(base,relevo::altura(centro)));
   gonzaga_osm::desenhar(*modelo,s,centro,tom);
   if(s.h>10)construcoes::topoPredio(s,s.h,tom);
   glPopMatrix();continue;
  }
  grupos[construcoes::estilo(s,tom)].push_back({&s,centro,max(base,relevo::altura(centro))+s.h,tom});
  vazio=false;
 }
 if(vazio)return;
 glEnable(GL_TEXTURE_2D);
 for(int k=0;k<fachadas::total;k++)if(!grupos[k].empty()){
  glBindTexture(GL_TEXTURE_2D,construcoes::modulos[k]);glBegin(GL_QUADS);
  for(auto &p:grupos[k]){
   P a=p.s->pts.back();
   for(P b:p.s->pts){
    P n=(b-a).right()*(1/max(.001,(b-a).len()));
    if(n.dot(a-p.centro)<0)n=n*(-1);
    construcoes::parede(a,b,p.topo-p.s->h,p.s->h,construcoes::tinta(p.tom),.87-.14*n.x-.16*n.y);
    a=b;
   }
  }
  glEnd();
 }
 glBindTexture(GL_TEXTURE_2D,fachadas::portas);glBegin(GL_QUADS);
 for(auto &grupo:grupos)for(auto &p:grupo){
  P a=p.s->pts.back();
  for(P b:p.s->pts){
   P n=(b-a).right()*(1/max(.001,(b-a).len()));if(n.dot(a-p.centro)<0)n=n*(-1);
   construcoes::entradas(a,b,n,p.topo-p.s->h,.87-.14*n.x-.16*n.y,p.tom);a=b;
  }
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 for(auto &grupo:grupos)for(auto &p:grupo)construcoes::cobertura(*p.s,p.topo,p.tom);
}
