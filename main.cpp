#include <cstring>
#include "mecanica/temporizador.h"
#include "mecanica/qualidade.h"
#include "mecanica/diagnostico.h"
#ifdef SANTOS_WEB
#include "wasm/grafico.h"
#include "wasm/texturas.h"
#include "wasm/tela.h"
#else
#include <SDL2/SDL.h>
#define GL_GLEXT_PROTOTYPES
#include <GL/glu.h>
#include <cairo/cairo.h>
#include <bits/stdc++.h>
#endif
#include <functional>
#include <set>
#include "mecanica/tipos_veiculo.h"
using namespace std;
namespace orla {void carregar();}
bool navegador=false;
bool economia=false; // Placa de vídeo fraca ou ausente: alcance menor e sombras simples.
bool usarPng=false;
constexpr double PI=M_PI;
struct P{
 double x=0,y=0;
 P operator+(P b) const{return {x+b.x,y+b.y};}
 P operator-(P b) const{return {x-b.x,y-b.y};}
 P operator*(double s)const{return {x*s,y*s};}
 double dot(P b)const{return x*b.x+y*b.y;}
 double len()const{return sqrt(x*x+y*y);} // hypot custa bem mais no navegador
 P right()const{return {-y,x};}
 double angle()const{return atan2(y,x);}
};
P dir(double a){return {cos(a),sin(a)};}
P closest(P p,P a,P b){P v=b-a;return a+v*clamp((p-a).dot(v)/max(.00001,v.dot(v)),0.,1.);}
#include "canais.h"
struct Shape{
 double h;vector<P> pts;string name;
 bool inside(P p)const{
  bool hit=false;P a=pts.back();
  for(P b:pts){
   if((a.y>p.y)!=(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)hit=!hit;
   a=b;
  }return hit;
 }
};
struct Caixa{double x0,y0,x1,y1;bool perto(P p,double r)const{return p.x>=x0-r&&p.x<=x1+r&&p.y>=y0-r&&p.y<=y1+r;}};
struct Cell{
 vector<Shape> houses,trees,lamps,lines,bikes,passeios,ilhas;vector<int16_t> contornos;GLuint list=0,longe=0;bool longePronto=false;
 vector<Caixa> caixas;Caixa tudo{};
 // Limites de cada prédio e do setor, para a colisão descartar quase todos sem olhar as paredes.
 void medir(){
  if(caixas.size()==houses.size())return;
  caixas.clear();tudo={1e18,1e18,-1e18,-1e18};
  for(auto &s:houses){
   Caixa c{1e18,1e18,-1e18,-1e18};
   for(P p:s.pts)c={min(c.x0,p.x),min(c.y0,p.y),max(c.x1,p.x),max(c.y1,p.y)};
   caixas.push_back(c);tudo={min(tudo.x0,c.x0),min(tudo.y0,c.y0),max(tudo.x1,c.x1),max(tudo.y1,c.y1)};
  }
 }
};
map<pair<int,int>,Cell> city;
bool volumeMarco(const Shape &s);
namespace estuario {bool ocupa(const Shape &),eh(const Shape &);}
namespace vlt {bool ocupaVia(const Shape &);void liberarVia();bool colisao(P,double);}
#include "mapa_ajustes.h"
#include "edificacoes.h"
double planoPerto=.25; // Quanto mais longe da câmera, mais precisa fica a profundidade.
vector<Shape> roads,water,districts,ciclovias;
vector<P> route;
vector<double> dist;
P along(double t,double &a){
 int i=clamp(int(upper_bound(dist.begin(),dist.end(),t)-dist.begin()),1,int(route.size()-1));
 P v=route[i]-route[i-1];a=v.angle();return route[i-1]+dir(a)*(t-dist[i-1]);
}
bool volumeCine(const Shape &s);
bool volumeMuseuPesca(const Shape &s);
bool arvoreSobreMarco(P p);
set<pair<double,double>> arvoresFixas;
namespace quebra_mar {void plantar();}
namespace urubuquecaba {bool colisao(P p,double r);}
#include "ponte_tracado.h"
namespace porchat {bool carregar();}
namespace comercio {void carregar();}
namespace estuario {void instalar();}
namespace flora {void classificar(Shape &s);void separarAvenidas();}
void load(){
 string type;int n;
 Shape s;
 auto read=[&](const char *arquivo){
 ifstream in(arquivo);
 if(!in)throw runtime_error(string("Dados ausentes: ")+arquivo);
 while(in>>type>>s.h>>n){
  s.pts.resize(n);P mid;
  for(P &p:s.pts){in>>p.x>>p.y;mid=mid+p;}
  getline(in>>ws,s.name);mid=mid*(1./n);
  Cell &c=city[{int(mid.x/64),int(mid.y/64)}];
  // Casas inteiras dentro de outra: o telhado das duas ficaria no mesmo lugar.
  if(type=="house"&&((abs(s.pts[0].x-3111.94)<.01&&abs(s.pts[0].y-2528.76)<.01)||(abs(s.pts[0].x-219.16)<.01&&abs(s.pts[0].y-115.57)<.01)))continue;
  if(type=="house"&&!volumeCine(s)&&!volumeMuseuPesca(s)&&!volumeMarco(s)&&!estuario::ocupa(s))c.houses.push_back(s);
  // As árvores "fixa:" foram postas à mão e ficam mesmo dentro do recorte de um marco.
  if(bool fixa=s.name.rfind("fixa:",0)==0;type=="tree"&&(fixa||!arvoreSobreMarco(s.pts[0]))){c.trees.push_back(s);if(fixa)arvoresFixas.insert({s.pts[0].x,s.pts[0].y});}
  if(type=="lamp")c.lamps.push_back(s);
  if(type=="bairro")districts.push_back(s);
  if(type=="cycle")ciclovias.push_back(s);
  if(type=="cycle")for(int i=1;i<n;i++){
   P a=s.pts[i-1],b=s.pts[i],p=(a+b)*.5;
   city[{int(p.x/64),int(p.y/64)}].bikes.push_back({s.h,{a,b},s.name});
  }
  if(type=="road"){
   roads.push_back(s);
   if(s.h>=5)for(int i=1;i<n;i++){
    P a=s.pts[i-1],b=s.pts[i];P middle=(a+b)*.5;
    if(ponte_pensil::vao(middle))continue; // O tabuleiro de madeira não tem pintura.
    city[{int(middle.x/64),int(middle.y/64)}].lines.push_back({s.h,{a,b},""});
   }
  }
  if(type=="water")water.push_back(s);
  if(type=="route")route.insert(route.end(),s.pts.begin(),s.pts.end());
 }
 };
 if(!usarPng)porchat::carregar(); // Antes das casas e árvores, que dão lugar às do modelo.
 read("dados/cidade.txt");
 read("dados/ruas-sv.txt");
 edificacoes::carregar();estuario::instalar();comercio::carregar();
 sort(route.begin(),route.end(),[](P a,P b){return a.x<b.x;});
 route.erase(unique(route.begin(),route.end(),[](P a,P b){return (a-b).len()<.1;}),route.end());
 dist.push_back(0);
 for(size_t i=1;i<route.size();i++)dist.push_back(dist.back()+(route[i]-route[i-1]).len());
 flora::separarAvenidas();
 for(auto &c:city)for(auto &t:c.second.trees)flora::classificar(t);
 quebra_mar::plantar();orla::carregar();
 if(route.size()<3)throw runtime_error("Dados ausentes. Execute na pasta Santos3D.");
 // Completa os trechos da avenida da praia sem luminárias cadastradas.
 for(double s=12;s<dist.back();s+=25){
  double a;P p=along(s,a);p=p+dir(a).right()*6.55;
  // Poste em cima da ciclovia vai para a beira dela, do lado do jardim.
  for(auto &c:ciclovias)if(c.name=="orla")for(size_t i=1;i<c.pts.size();i++){
   P q=closest(p,c.pts[i-1],c.pts[i]);
   if((p-q).len()<1.75){P d=c.pts[i]-c.pts[i-1];p=q+(d*(1/max(.01,d.len()))).right()*1.9;break;}
  }
  int x=int(p.x/64),y=int(p.y/64);bool vizinha=false;
  for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
   auto it=city.find({i,j});if(it==city.end())continue;
   for(auto &l:it->second.lamps)if((l.pts.front()-p).len()<14)vizinha=true;
  }
  if(!vizinha)city[{x,y}].lamps.push_back({a+PI,{p},"orla"});
 }
}
#include "mecanica/maclixo.h"
void color(int c,double k=1){glColor3d((c>>16)*k/255,((c>>8)&255)*k/255,(c&255)*k/255);}
void v(P p,double h){glVertex3d(p.x,p.y,h);}
void quad(P a,P b,double l,double h){
 glBegin(GL_QUADS);v(a,l);v(b,l);v(b,h);v(a,h);glEnd();
}
void box(double x,double y,double z,double l,double w,double h,int c){
 P a{x-l/2,y-w/2},b{x+l/2,y-w/2},d{x-l/2,y+w/2},e{x+l/2,y+w/2};
 color(c,.84);quad(a,b,z,z+h);color(c,.68);quad(d,e,z,z+h);
 color(c,.76);quad(a,d,z,z+h);color(c,.92);quad(b,e,z,z+h);
 color(c);glBegin(GL_QUADS);v(a,z+h);v(b,z+h);v(e,z+h);v(d,z+h);glEnd();
}
#ifdef SANTOS_WEB

#else
GLuint texture(cairo_surface_t *s,bool repeat=false){
 GLuint id;glGenTextures(1,&id);glBindTexture(GL_TEXTURE_2D,id);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 for(auto a:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,a,repeat?GL_REPEAT:GL_CLAMP_TO_EDGE);
 if(SDL_GL_ExtensionSupported("GL_EXT_texture_filter_anisotropic"))glTexParameterf(GL_TEXTURE_2D,0x84FE,8);
 glTexParameteri(GL_TEXTURE_2D,GL_GENERATE_MIPMAP,GL_TRUE);
 cairo_surface_flush(s);
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,cairo_image_surface_get_width(s),cairo_image_surface_get_height(s),0,GL_BGRA,GL_UNSIGNED_BYTE,cairo_image_surface_get_data(s));
 cairo_surface_destroy(s);return id;
}
#endif
namespace terreno {
 // Mar em nível médio, 1,65 m abaixo do asfalto e na mesma altura da água dos canais.
 // cotaCabeceira é a pista da Ponte Pênsil junto às duas torres.
 constexpr double cotaRua=-.135,cotaMar=-1.78,cotaCabeceira=3.30;
 double alturaSolo(P p);
}
#include "relevo.h"
#include "visibilidade.h"
#include "paisagem.h"
#include "comercio.h"
#include "horizonte.h"
#include "porchat.h"
#include "cine_arte.h"
#include "jardim_cine.h"
#include "jardim_orla.h"
bool volumeCine(const Shape &s){return s.inside(cine::centro);}
#include "museu_pesca.h"
bool volumeMuseuPesca(const Shape &s){return s.inside(museu_pesca::centro)||s.inside(museu_pesca::anexoCentro);}
P deslocamentoPrevisto(double segundos);
#include "marcos_gerados.h"
#include "quebra_mar.h"
namespace terreno {bool quebraMar(P p){return quebra_mar::dentro(p);}double relevoPista(P p){return quebra_mar::pista::cota(p);}}
bool arvoreSobreMarco(P p){
 constexpr double tronco=.4;
 return bandeiras::semArvore(p)||porchat::marca(p)||marcos::colisao(p,tronco)||cine::colisao(p,tronco)||museu_pesca::colisao(p,tronco)||marcos::semArvores(p)||ponte_pensil::semArvore(p);
}
bool volumeMarco(const Shape &s){return vlt::ocupaVia(s)||porchat::volume(s.pts)||marcos::volume(s)||quebra_mar::volume(s);}
#include "agua.h"
#include "marcador.h"
#include "ana_costa.h"
#include "asfalto.h"
void drawCell(Cell &cell){
 if(cell.list){glCallList(cell.list);return;}
 cell.list=glGenLists(1);glNewList(cell.list,GL_COMPILE_AND_EXECUTE);
#ifdef SANTOS_WEB
 gpu::agrupar=true;
#endif
 asfalto::desenhar(cell.lines);
 for(auto &s:cell.ilhas)ilhaAna(s);
 for(auto &s:cell.passeios)passeioGonzaga(s);
 for(auto &s:cell.bikes)bikeLane(s.pts[0],s.pts[1],s.h,s.name=="orla");
 for(auto &s:cell.houses)if(s.name!="regional")building(s);
 desenharEdificacoes(cell);
 comercio::quadraInteira(cell);

 for(auto &s:cell.lamps){
  P p=s.pts[0];if(canalCollision(p,.3))continue;double base=relevo::altura(p);box(p.x,p.y,base,.14,.14,8,0x586371);
  glPushMatrix();glTranslated(p.x,p.y,base+8);glRotated(s.h*180/PI,0,0,1);
  box(0,1,0,.14,2,.12,0x738290);box(0,2,-.1,.45,1,.17,0xfff4d6);glPopMatrix();
 }
 glEndList();
}
#include "pistas.h"
#include "terreno.h"
#include "morros.h"
bool baia(P p){
 if(p.y<4050||p.x< -1700||p.x>3224||marcos::pisoSobreAgua(p))return false;
 // A malha costeira inclui a praia a oeste do polígono original.
 return terreno::alturaSolo(p)==terreno::cotaMar&&!canalCollision(p,0);
}
namespace abrigos {bool colisao(P,double);}
bool blocked(P p,double r,bool permitirMar=false){
 if(vlt::colisao(p,r)||abrigos::colisao(p,r)||cine::colisao(p,r)||jardim::colisao(p,r)||orla::colisao(p,r)||museu_pesca::colisao(p,r)||marcos::colisao(p,r)||quebra_mar::colisao(p,r)||urubuquecaba::colisao(p,r)||ponte_pensil::colisao(p,r)||porchat::colisao(p,r)||balcaoMac(p,r)||mapa::colisao(p,r))return true;
 if(permitirMar&&leito(p))return false;
 if(canalCollision(p,r)||muretas::colisao(p,r))return true;
 if(abs(p.x-759.3)<5+r&&abs(p.y-4043.8)<4+r)return true;
 if(bandeiras::colisao(p,r))return true;
 if(p.x<terreno::minX+r||p.y<terreno::minY+r||p.x>terreno::maxX-r||p.y>terreno::maxY-r)return true;
 // O contorno original da água termina em X = 0. A oeste vale a malha do terreno.
 if(!permitirMar&&p.x<2&&terreno::alturaSolo(p)==terreno::cotaMar&&!marcos::pisoSobreAgua(p))return true;
 if(!(permitirMar&&baia(p))&&!marcos::pisoSobreAgua(p))
  for(auto &s:water)if(s.inside(p))return true;
 for(int i=int(p.x/64)-2;i<=int(p.x/64)+2;i++)
 for(int j=int(p.y/64)-2;j<=int(p.y/64)+2;j++)
 {
  auto &c=edificacoes::setor(i,j);if(c.houses.empty())continue;
  c.medir();if(!c.tudo.perto(p,r))continue;
  for(size_t k=0;k<c.houses.size();k++)if(c.caixas[k].perto(p,r)){
   auto &s=c.houses[k];if(s.inside(p))return true;
   P a=s.pts.back();for(P b:s.pts){if((closest(p,a,b)-p).len()<r)return true;a=b;}
  }
 }return false;
}
map<pair<int,int>,GLuint> tiles;
void ground(P p){
 static const bool vetorial=!usarPng&&terreno::carregar();
 if(vetorial){terreno::desenhar(p);return;}
 glEnable(GL_TEXTURE_2D);color(0xffffff);
 for(auto it=tiles.begin();it!=tiles.end();){
  auto [i,j]=it->first;
  if(abs(i-int(p.x/256))>2||abs(j-int(p.y/256))>2){glDeleteTextures(1,&it->second);it=tiles.erase(it);}else ++it;
 }
 for(int i=int(p.x/256)-2;i<=int(p.x/256)+2;i++)
 for(int j=int(p.y/256)-2;j<=int(p.y/256)+2;j++){
  GLuint &id=tiles[{i,j}];
  if(!id){
#ifdef SANTOS_WEB
   if(i<0||i>=20||j<0||j>=32)continue;
   id=texturaWeb(to_string(i)+"_"+to_string(j),false);
#else
   string arquivo="dados/"+to_string(i)+"_"+to_string(j)+".png";
   auto s=cairo_image_surface_create_from_png(arquivo.c_str());
   if(cairo_surface_status(s)){cairo_surface_destroy(s);continue;}id=texture(s);
#endif
  }
  glBindTexture(GL_TEXTURE_2D,id);glBegin(GL_QUADS);
  for(P q:vector<P>{{0,0},{1,0},{1,1},{0,1}}){glTexCoord2d(q.x,q.y);v((P{double(i),double(j)}+q)*256,0);}
  glEnd();
 }
 glDisable(GL_TEXTURE_2D);
}
void wheel(double x,double y,double spin,double dz=0,double steer=0,double radius=.36,double halfWidth=.16){
 glPushMatrix();glTranslated(x,y,radius+.01+dz);glRotated(steer,0,0,1);glRotated(spin,0,1,0);
 for(int i=0;i<20;i++){
  P a=dir(i*PI/10)*radius,b=dir((i+1)*PI/10)*radius;
  color(0x1c2028);glBegin(GL_QUADS);
  for(double k:{-halfWidth,halfWidth}){glVertex3d(a.x,k,a.y);glVertex3d(b.x,k,b.y);swap(a,b);}glEnd();
 }
 for(int j:{-1,1}){
  int ring=0;
  for(double r:{radius,radius*.65,radius*.47,radius*.19}){
   color(ring==0?0x141922:ring==2?0x262e38:0xb3c2cd);ring++;
   glBegin(GL_POLYGON);for(int i=0;i<20;i++){P q=dir(i*PI/10)*r;glVertex3d(q.x,j*(halfWidth+.006),q.y);}glEnd();
  }
  color(0xcad0d2);glBegin(GL_QUADS);
  for(int i=0;i<8;i++){
   P f=dir(i*PI/4),r=f.right();
   double scale=radius/.36;
   for(P q:vector<P>{f*(.05*scale)-r*(.024*scale),f*(.05*scale)+r*(.024*scale),
                     f*(.2*scale)+r*(.014*scale),f*(.2*scale)-r*(.014*scale)})
    glVertex3d(q.x,j*(halfWidth+.011),q.y);
  }glEnd();
 }glPopMatrix();
}
#include "mecanica/fisica.h"
fisica::Estado dinamica;
bool ativo=false;
int modelo=0;
void zerarVeiculo();
#include "mecanica/animacao.h"
void limparMovimento();
void limparMontarias();
extern double elapsed;
#include "modelos.h"
#include "urubuquecaba.h"
#include "ponte_pensil.h"
P pos,park;double angle,parkAngle,speed,roll,elapsed,walk,camAngle;
bool driving=true,showMap=false,paused=false,braking=false,muted=false,hideHUD=false;
int view=0;
bool primeiraPessoa=false;
bool emPrimeira();
string notice,street,area;
double until=0;
void tell(string msg){notice=msg;until=elapsed+2.6;}
bool pedidoAtivo=false,pedalando=false,comPedido=false;
int entregas=0;
double tempoEntrega=0;
int aBordo=-1;
bool pediuParada=false;
namespace policia {
 enum Delito {
  Disparo,FurtoLeve,RouboVeiculo,RouboViatura,Agressao,NocauteCivil,
  Atropelamento,FerirCivil,FinalizarCivil,HomicidioCivil,
  AgredirPolicial,FerirPolicial,FinalizarPolicial,AbaterPolicial
 };
 void limpar();
 void tomarViatura(int id,P fuga,double rumo,bool daGuarda=false);
 void delito(Delito tipo);
 void ouvirDisparo();
 bool emPerseguicao();
 void tomarBike(P agente,double rumo,int via);
 void definirEstrelas(int nivel);
 void atropelarAgentes(P veiculo,double a,double v,bool carro);
 void colidirViatura(P veiculo,P sentido);
}
namespace guarda {void limpar();}
bool filmando();
int interior=0;
void reiniciarCidade();
void reset(){
 interior=0;reiniciarCidade();
 policia::limpar();guarda::limpar();
 tatica::modo=0;
 marcador.ativo=false;
 retiradaMac={};tempoEntrega=0;pedidoAtivo=comPedido=false;limparMovimento();limparMontarias();zerarVeiculo();modelo=0;
 observing=false;
 pos=along(798,angle);pos=pos+dir(angle).right()*2.48;
 park=pos;camAngle=parkAngle=angle;speed=0;driving=true;until=0;
}
void toggle(){
 observing=false;
 if(driving){
  if(abs(speed)>1.5){tell("Pare o carro para sair");return;}
  for(int s:{-1,1}){
   P q=pos+dir(angle).right()*(s*1.85);if(blocked(q,.35))continue;
   zerarVeiculo();park=pos;parkAngle=angle;pos=q;speed=0;driving=false;return;
  }tell("Sem espaço para sair");
 }else if((pos-park).len()<4){pos=park;angle=parkAngle;speed=0;driving=true;}
 else tell("Aproxime-se do carro");
}
struct Traffic{P p;double a;int paint;double v;int id;bool freio=false;double giro=0;int seta=0;};
vector<Traffic> traffic;
#include "rede.h"
#include "mecanica/setores.h"
#include "mecanica/nivel_simulacao.h"
#include "onibus.h"
#include "pontos_onibus.h"
#include "natacao.h"
struct Caminhada{
 struct Travessia{double tempo=0;P terra,agua;bool entrando=false;} margem;
 double agua=0,bracada=0;
 double firme=0,rumoGolpe=0;
 double z=0,vz=0,agachar=0,ritmo=0,corrida=0,inclinacao=0,piso=0;
 bool baixo=false;
 P velocidade;
 Postura pose;
} pe;
#include "mecanica/malha_viaria.h"
#include "rua.h"
#include "mecanica/transito.h"
#include "mecanica/ciclistas.h"
#include "mecanica/motos.h"
#include "mecanica/suavidade.h"
#include "mecanica/efeitos.h"
#include "mecanica/conducao.h"

#include "mecanica/pessoa.h"
#include "mecanica/carteira.h"
#include "mecanica/entregador.h"
#include "mecanica/loja.h"
#include "mecanica/buzina.h"
#include "mecanica/vlt.h"
#include "mecanica/passageiros.h"
#include "servidor.h"
#include "cliente.h"
#include "mecanica/policia.h"
#include "mecanica/guarda.h"
#include "mecanica/moradores.h"
#include "mecanica/luta.h"
#include "mecanica/cidade.h"
#include "mecanica/skatistas.h"
#include "mecanica/noturno.h"
#include "mecanica/clima.h"
#include "mecanica/penumbra.h"
#include "mecanica/sol.h"
double moradores::chuvaAgora(){return cidade::tempo(elapsed).chuva;}
double cidade::horaAgora(){return fmod(inicioRelogio+elapsed,1440.)/60.;}
double cidade::chuvaCaindo(){return tempo(elapsed).chuva;}
bool cidade::fimDeSemana(){return dia()<=1;}
#include "mecanica/ceu.h"
#include "mecanica/socorro.h"
#include "mecanica/ambiente.h"
#include "mecanica/natureza.h"
bool cidade::acidenteEm(P &p){if(!acidente.ativa())return false;p=acidente.ponto;return true;}
// Quem anda com a sirene ligada: o jogador na viatura e a polícia em perseguição.
void juntarSirenes(vector<Sirene> &v){
 if(online())return;
 if(driving&&modelo==tatica::tipo&&tatica::modo==2)v.push_back({pos,dir(angle)});
 if(policia::caso.nivel)for(auto &u:policia::caso.equipe)if(u.ativa&&u.vida&&u.comViatura()&&!u.aPe&&u.v>4)v.push_back({u.p,dir(u.a)});
}
void reiniciarCidade(){cidade::acidente={};cidade::acidente.proxima=elapsed+42;}
#include "mecanica/mapa_editado.h"
#include "mecanica/operacao.h"
#include "mecanica/mapa_aplicar.h"
#include "mecanica/rota.h"
#include "mecanica/salvar.h"
#include "mecanica/console.h"
// Reiniciar durante uma perseguição conta como prisão, para não apagar as estrelas de graça.
void recomecar(){
 if(online()){reset();return;}
 if(policia::caso.nivel){policia::encerrar(true);return;}
 bool perdeu=pedidoAtivo;iniciarEntregador();
 if(perdeu)operacao::aoPerder("Pedido abandonado");
}
// Para onde o jogador vai estar, para carregar antes o que fica no caminho.
P deslocamentoPrevisto(double segundos){
 return abs(speed)>8&&(driving||pedalando)?dir(angle)*(speed*segundos):P{};
}
void update(double dt,double gas,double steer,bool hand,bool run){
 diagnostico::Medir passo(diagnostico::simulacao);
 elapsed+=dt;
 vlt::atualizar();
 if(interior){cidade::andar(dt,gas,steer,run);operacao::atualizar(dt);return;}
 if(!luta::disponivel())luta::tempo=0;
 if(carona>=0){updateStreet(dt);return;}
 if(!online()){
  diagnostico::Medir decisoes(diagnostico::ia);
  vector<P> alvos={pos,driving?pos:park};
  for(auto &u:policia::caso.equipe)if(u.comViatura())alvos.push_back(u.p);
  cidade::acidente.atualizar(alvos);
  moverTransito(dt,alvos,true);
  policia::atualizar(dt);guarda::atualizar(dt);
  buzina::atualizar();
 }
 moradores::atualizar(dt);
 if(!online())moverBicicletas(dt);
 operacao::atualizar(dt);
 if(!online()){diagnostico::Medir decisoes(diagnostico::ia);moverMotos(dt,{pos,driving?pos:park},true);}
 if(tomada.ativa){animarTomada(dt);updateStreet(dt);return;}
 if(tempoEntrega){animarEntrega(dt);updateStreet(dt);return;}
 if(retiradaMac.ativa()){animarRetirada(dt);updateStreet(dt);return;}
 if(pe.margem.tempo){animarMargem(dt);updateStreet(dt);return;}
 if(pedalando){pedalar(dt,gas,steer,hand,run);updateStreet(dt);return;}
 if(vlt::viajando()){updateStreet(dt);vlt::viajar();return;}
 if(aBordo>=0){viajar(dt);return;}
 if(porta.tempo){animarPorta(dt);updateStreet(dt);return;}
 P step;
 if(driving){
  conduzir(dt,gas,steer,hand);
 }else{
  step=caminhar(dt,gas,steer,run);luta::atualizar(dt);
 }
 updateStreet(dt);
 if(!driving){
 if(pe.z<.85)for(auto &w:people)if(!w.boarded&&!w.fallen){
  P d=pos-w.p;
  if((d+step).len()<.63&&step.dot(d)<0)step=step-d*(step.dot(d)/max(1e-8,d.dot(d)));
 }
 if(!online()&&pe.z<.85)for(auto &u:policia::caso.equipe)if(u.ativa&&u.aPe&&u.vida){
  P d=pos-u.agente;
  if((d+step).len()<.64&&step.dot(d)<0)step=step-d*(step.dot(d)/max(1e-8,d.dot(d)));
 }
 if(!online()&&pe.z<.85)guarda::segurarPasso(step);
 if(pe.z<.85)moradores::segurarPasso(step);
 auto livre=[&](P q){
 bool hit=cidade::acidente.obstaculo(q)||colideCliente(q)||blocked(q,.31,true)||pertoDaLataria(q,park,parkAngle,.26);
 for(auto &v:vagas)if(pertoDaLataria(q,v.p,v.a,.26))hit=true;
 for(auto &v:traffic)if(pe.z<.85&&pertoDaLataria(q,v.p,v.a,.26)&&(q-v.p).len()<(pos-v.p).len())hit=true;
 for(auto &b:fleet)if(overlaps(q,b,driving?1.25:.32)&&(q-b.p).len()<(pos-b.p).len())hit=true;
 for(auto &[id,o]:others){
  P vehicle=o.wheel?o.shown:o.carPos;
  if((vehicle-q).len()<(driving?3.1:1.5)&&(vehicle-q).len()<(vehicle-pos).len())hit=true;
 }
 return !hit;
 };
 // Encostando em algo, escorrega ao longo do obstáculo em vez de parar.
 P passo=suave::deslizar(pos,step,livre);
 if((passo-step).len()>1e-9){
  if(passo.len()<1e-9){speed=0;pe.velocidade={};}
  else if(dt>1e-6)pe.velocidade=passo*(1/dt);
 }
 pos=pos+passo;
 }
 if(driving){
  // En el derrape la cámara mira hacia donde va el coche y deja ver el costado.
  double visto=ativo?clamp(dinamica.deriva,-.9,.9)*suave::ajuste::cameraDerrapagem*clamp((abs(dinamica.deriva)-.08)/.2,0.,1.):0;
  camAngle+=remainder(angle-visto-camAngle,2*PI)*(1-exp(-dt*suave::ajuste::giroCarro));
 }
 if(!driving)efeitos::freada=0;
}
void locate(){
 double best=45;street="";area="Santos • SP";
 for(auto &s:roads)if(s.name!="-"){
  for(size_t i=1;i<s.pts.size();i++){
   double d=(closest(pos,s.pts[i-1],s.pts[i])-pos).len();
   if(d<best){best=d;street=s.name;}
  }
 }
 for(auto &s:districts)if(s.inside(pos)){area=s.name;break;}
 rota::atualizar();
}
int modoViatura(){return !online()&&driving&&modelo==tatica::tipo?tatica::modo:-1;}
void usarViatura(){
 if(online()||paused||showMap||aBordo>=0||carona>=0||emCena()||porta.tempo||!myHP)return;
 if(policia::caso.nivel){tell("Viatura indisponível durante a perseguição");return;}
 if(abs(speed)>1.5){tell("Pare para trocar de veículo");return;}
 if(!driving){pos=park;angle=parkAngle;}
 limparMovimento();zerarVeiculo();driving=true;observing=false;
 modelo=tatica::tipo;camAngle=angle;speed=0;weapon=0;trigger=false;
 tatica::modo=1;locate();tell("Força Tática M-16021 • 4 para ligar a sirene");
}
// Solo en esta versión de prueba: K entra en un coche y pasa al siguiente.
void experimentarCarro(){
 if(online()||paused||showMap||aBordo>=0||carona>=0||pedalando||emCena()||porta.tempo||!myHP)return;
 if(abs(speed)>1.5){tell("Pare para trocar de carro");return;}
 static const pair<int,const char*> carros[]={{celta::tipo,"Celta: leve e ágil"},{gol::tipo,"Gol: esportivo e responsivo"},
  {tatica::tipo,"Força Tática: estável e freia forte"},{1,"Esportivo: arranca forte, traseira solta"},{2,"Utilitário (SUV): pesado e macio"},
  {0x235954,"Perua (caminhonete): balança e derrapa"},{0xf1ae26,"Cupê: rápido e solto"},{0x41526b,"Executivo: pesado e macio"},{0x8f4541,"Clássico: lento e solto"},{caminhao::base+1,"Caminhão leve: alto, pesado e lento"}};
 // Sigue desde el coche actual, aunque se enciendan o apaguen modelos.
 vector<pair<int,const char*>> lista(begin(carros),end(carros));
 for(int i=0;i<frota::quantos();i++){int t=frota::enesimo(i);lista.push_back({t,frota::fichas[t-frota::base].aviso});}
 auto atual=find_if(lista.begin(),lista.end(),[](auto &c){return c.first==modelo;});
 auto c=atual==lista.end()||atual+1==lista.end()?lista.front():*(atual+1);
 if(!driving){pos=park;angle=parkAngle;}
 limparMovimento();zerarVeiculo();driving=true;observing=false;modelo=c.first;camAngle=angle;speed=0;weapon=0;trigger=false;
 locate();tell(c.second);
}
void alternarSirene(){
 if(modoViatura()<0||paused||showMap||emCena())return;
 tatica::modo=(tatica::modo+1)%3;
 tell(tatica::modo==2?"Giroflex e sirene":tatica::modo?"Giroflex ligado":"Giroflex e sirene desligados");
}
void visitarAna(){
 reset();pos=park={757,4110};angle=camAngle=parkAngle=-1.46;paused=showMap=false;locate();
 }
void visitGonzaga(){
 reset();pos=park={642,4248.6};angle=camAngle=parkAngle=atan2(-12.27,-39.73);paused=showMap=false;locate();
}
void visitarCine(){
 reset();pos=cine::local(0,14.2);driving=false;angle=camAngle=(cine::centro-pos).angle();
 park=cine::local(-16,28);parkAngle=cine::giro;paused=showMap=false;locate();
 weapon=0;trigger=false;
}
void visitarMuseuPesca(){
 reset();pos=museu_pesca::local(0,23.5);driving=false;angle=camAngle=(museu_pesca::centro-pos).angle();
 park=museu_pesca::local(-18,33.5);parkAngle=museu_pesca::giro;paused=showMap=false;locate();
 weapon=0;trigger=false;
}
void visitarMarco(int idx){
 if(marcos::total()<1)return;
 idx=((idx%marcos::total())+marcos::total())%marcos::total();
 reset();driving=false;
 marcos::posicoesVisita(idx,pos,angle,park,parkAngle);
 camAngle=angle;paused=showMap=false;locate();
 weapon=0;trigger=false;tell("Marco: "+marcos::nome(idx));
}
void plaza(){
 reset();pos={714.4,4307.1};angle=camAngle=.61;driving=false;walk=speed=0;locate();
 park={715,4292};parkAngle=.24;paused=showMap=false;
}
void gardens(){
 reset();pos={863.5,4379.7};driving=false;angle=camAngle=-.31;
 park={862,4333};parkAngle=.31;walk=speed=0;paused=showMap=false;locate();
}
void visitCanal(int index){
 static const int ids[]={30,22,44,27,24,64,46};
 for(auto &c:canals)if(c.id==ids[index]&&c.length>40){
  P q=(c.a+c.b)*.5;
  for(int side:{1,-1}){
   P edge=q+c.r*(side*4.52);
   if(blocked(edge,.36))continue;
   reset();canalView=0;pos=edge;angle=camAngle=(q-edge).angle();driving=false;speed=walk=0;
   park=edge+c.r*(side*4.6)+c.f*5;parkAngle=c.f.angle();
   paused=showMap=false;observing=true;locate();return;
  }
 }
}
bool emPrimeira(){
 return armed()&&!pedalando&&aBordo<0&&carona<0&&!marcador.ativo&&!porta.tempo&&!emCena()&&myHP;
}
void alternarCamera(){
 if(observing){canalView=(canalView+1)%3;return;}
 if(driving||carona>=0){view=(view+1)%3;return;}
}
#include "mecanica/primeira_pessoa.h"
// Carro parado, vaga ou ônibus no lugar onde a câmera ficaria.
bool latariaNaCamera(P q){
 if(!driving&&carona<0&&pertoDaLataria(q,park,parkAngle,.4))return true;
 if(setores::algum(setores::Transito,traffic,q,3.2,[&](auto &c){return abs(c.v)<3&&pertoDaLataria(q,c.p,c.a,.4);}))return true;
 if(setores::algum(setores::Vagas,vagas,q,3.2,[&](auto &c){return pertoDaLataria(q,c.p,c.a,.4);}))return true;
 if(setores::algum(setores::Frota,fleet,q,6.6,[&](auto &b){return int(&b-fleet.data())!=aBordo&&b.velocity<3&&overlaps(q,b,.4);}))return true;
 return false;
}
#include "mecanica/camera.h"
// Folhas e troncos mais próximos que esta distância não tapam o personagem.
void cortarFolhas(double metros){
#ifdef SANTOS_WEB
 gpu::cortar(metros);
#else
 if(metros<=0){glDisable(GL_CLIP_PLANE0);return;}
 GLdouble plano[]={0,0,-1,-metros};
 glMatrixMode(GL_MODELVIEW);glPushMatrix();glLoadIdentity();glClipPlane(GL_CLIP_PLANE0,plano);glPopMatrix();
 glEnable(GL_CLIP_PLANE0);
#endif
}
bool fotoComGente=false; // as fotos de teste também mostram os moradores
void world(int w,int h,double orbit,bool foto=false,double alturaFoto=1.65,double decliveFoto=0){
 diagnostico::Medir tempo(diagnostico::desenho);streaming::novoQuadro();
 optional<CarroNoQuadro> noQuadro;if(!foto)noQuadro.emplace();
 glViewport(0,0,w,h);glClearColor(.76,.89,.94,1);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
 glMatrixMode(GL_PROJECTION);glLoadIdentity();glMatrixMode(GL_MODELVIEW);glLoadIdentity();
 glDisable(GL_DEPTH_TEST);glBegin(GL_QUADS);color(0xc2e3ef);glVertex2f(-1,-.22);glVertex2f(1,-.22);color(0x3c99db);glVertex2f(1,1);glVertex2f(-1,1);glEnd();
 glEnable(GL_DEPTH_TEST);
 if(interior&&!foto){cidade::ambienteInterno(double(w)/h);return;}
 auto clima=cidade::tempo(elapsed);
 auto sol=cidade::luzSolar(clima);
 bool fp=emPrimeira()&&!foto;
 // O campo de visão abre com a velocidade, sem saltar quando ela muda de repente.
 double fov=fp?72.:60+(foto?0:suave::ajuste::campoVelocidade*min(1.,abs(camera::estado.rapidez.valor)/42));
 glMatrixMode(GL_PROJECTION);gluPerspective(fov,double(w)/h,planoPerto=fp?.09:.25,600);
 glMatrixMode(GL_MODELVIEW);
 P f=dir(camAngle+orbit);
 P eye=pos,foco=pos;double z=0;
 if(!foto){
  auto c=camera::enquadrar(f,[&](P p){return !ponte_pensil::vao(p)&&blocked(p,.3,!driving&&!pedalando&&aBordo<0);},latariaNaCamera);
  eye=c.olho;foco=c.foco;z=c.z;
 }
 if(pedalando&&!blocked(eye+f.right()*1.1,.32))eye=eye+f.right()*1.1;
 z+=ponte_pensil::segurarCamera(pos,eye);
 P aim=foco+f*(driving?5:2.7);
 double targetZ=aBordo>=0?1.75:driving?.97:1.2;
 if(observing&&!driving){
  auto channel=nearestCanal(pos);
  if(channel){
   P q=closest(pos,channel->a,channel->b);
   P across=dir((q-pos).angle());
   eye=q-across*3.17;z=1.68;
   aim=q+channel->f*(.65+orbit*1.55);targetZ=level;
   if(canalView==1){eye=q-across*2.87;z=1.83;aim=q+channel->f*(9+orbit*3);targetZ=-.81;}
   if(canalView==2){eye=q-across*1.48;z=.77;aim=q+channel->f*(orbit*1.5);}
  }else observing=false;
 }
 if(armed()||fp){
  auto m=miraAtual();f=m.f;eye=m.ponto(-m.recuo);z=m.altura(-m.recuo);
  aim=m.ponto(14);targetZ=m.altura(14);
 }
 if(observing)f=dir((aim-eye).angle());
 else if(!armed()&&!fp){
  double elev=driving?0:pe.z*.72-pe.agachar*.28-pe.agua*.91;
  targetZ+=elev;z+=elev;
  if(!driving){
   // Gira em torno do tronco para manter o personagem no enquadramento.
   double ajuste=pe.inclinacao;
   {
    double recuo=(pos-eye).len();
    ajuste=min(ajuste,(z-.35)/recuo);
    z-=ajuste*recuo;
   }
   targetZ+=ajuste*(aim-pos).len();
  }
 }
 if(!fp&&noMac()&&!armed()&&!pedalando&&dir(camAngle).dot(frenteMac)<-.8){
  eye=fachadaMac+frenteMac*6.1-frenteMac.right()*2.65;
  aim=fachadaMac+frenteMac*.95;z=2.32;targetZ=1.68;f=dir((aim-eye).angle());
 }
 if(retiradaMac.ativa()){
  double foco=retiradaMac.margull()?.55:-.2;
  eye=fachadaMac+frenteMac*(2.9-foco)-frenteMac.right()*2.86;
  aim=fachadaMac+frenteMac*(1.28+foco*.45);f=dir((aim-eye).angle());z=1.82;targetZ=1.57;
 }
 if(tempoEntrega){
  aim=(pos+destinoPedido)*.5;
  P lado=dir(angle).right()*2.8;
  eye=blocked(aim+lado,.2)?aim-lado:aim+lado;
  f=dir((aim-eye).angle());z=1.63;targetZ=1.12;
 }
 if(foto){eye=pos;z=targetZ=alturaFoto;aim=eye+f*10;}
 double cotaPos=relevo::altura(pos)+(!driving&&!pedalando&&aBordo<0?pe.piso:terreno::alturaSolo(pos));

 if(foto){
  z+=relevo::altura(eye);
  targetZ=z-10*decliveFoto;
 }else{
  // A câmera segue o nível do jogador, sem cair no mar nem saltar na beira do cais.
  double solo=terreno::alturaSolo(pos);
  auto chao=[&](P p){
   if(ponte_pensil::perto(pos,150))return relevo::altura(p)+ponte_pensil::cotaCamera(p);
   return relevo::altura(p)+clamp(terreno::alturaSolo(p),solo-.25,solo+.25);
  };
  z+=fp?cotaPos:chao(eye);
  targetZ+=fp?cotaPos:chao(aim);
 }
 const Canal *nadando=(!foto&&!driving&&!pedalando&&!observing&&aBordo<0)?leito(pos):nullptr;
 if(nadando||pe.margem.tempo){
  // A câmera elevada mantém o nadador visível junto à parede.
  eye=pos-f*2.4;z=3.3;aim=pos+f*.65;targetZ=nadando?natacao::superficie(pos):0.;
 }
 if(marcador.ativo){
  aim=marcador.ponto;f=marcador.frente;
  eye=aim-f*(marcador.alto?.05:6.);
  targetZ=marcador.z();z=targetZ+(marcador.alto?17.:5.5);

 }
 if(!foto&&vlt::viajando())vlt::camera(eye,aim,z,targetZ,f);
 campo.definir(eye,z,aim,targetZ,fov,double(w)/h);
 gluLookAt(eye.x,-eye.y,z,aim.x,-aim.y,targetZ,0,0,1);
 glScaled(1,-1,1);
 ceu::desenhar(clima,sol);
 // Bits do stencil: 1 canais, 2 sombras, 4 superfícies que recebem a iluminação da cidade.
 glEnable(GL_STENCIL_TEST);glStencilMask(255);glClear(GL_STENCIL_BUFFER_BIT);
 glStencilMask(4);glStencilFunc(GL_ALWAYS,4,4);glStencilOp(GL_KEEP,GL_KEEP,GL_REPLACE);
 relevo::panorama(eye,f,double(w)/h,fov);
 double nevoa=clima.neblina;
 GLfloat fog[]={float(.79+.10*sol.calor-.08*nevoa),float(.855-.045*nevoa),float(.91-.08*sol.calor-.055*nevoa),1};
#ifdef SANTOS_WEB
 glUniform1f(gpu::densidade,nevoa);glUniform3fv(gpu::tomBruma,1,fog);
#endif
 glEnable(GL_FOG);glFogfv(GL_FOG_COLOR,fog);glFogi(GL_FOG_MODE,GL_LINEAR);glFogf(GL_FOG_START,14);glFogf(GL_FOG_END,295-220*nevoa);
 canalMask(pos);ground(pos);soil(pos);jardim::chao(eye);mapa::pisos(eye);gramado::detalhes(eye,f);glDepthMask(GL_TRUE);glStencilFunc(GL_ALWAYS,4,4);terreno::desenharOndas(eye,elapsed);renderCanals(eye,elapsed,nadando);muretas::desenhar(eye);waterfront(pos);square(pos,elapsed);bandeiras::coqueiral(eye);
 if((pos-P{600,4240}).len()<340)wilson();
 if((pos-andradas).len()<330)independencia();
double folhas=fp||foto||observing||interior?0:max(0.,(pos-eye).len()*.86);
 morros::desenhar(eye,folhas);
 auto noAlcance=[&](P delta){
  return delta.len()<349&&delta.dot(f)>-65&&(!navegador||(delta.len()<(economia?150:198)&&abs(delta.dot(f.right()))<delta.dot(f)*1.1+85));
 };
 // Do mais perto para o mais longe: o que fica escondido nem chega a ser pintado.
 struct Setor{double d;int i,j;};static vector<Setor> setores;setores.clear();
 for(int i=int(pos.x/64)-5;i<=int(pos.x/64)+5;i++)
 for(int j=int(pos.y/64)-5;j<=int(pos.y/64)+5;j++){
  P delta=P{i*64.+32,j*64.+32}-eye;if(noAlcance(delta))setores.push_back({delta.len(),i,j});
 }
 sort(setores.begin(),setores.end(),[](auto &a,auto &b){return a.d<b.d;});
 for(auto [distancia,i,j]:setores){
  P delta=P{i*64.+32,j*64.+32}-eye;
  {
#ifdef __EMSCRIPTEN__
   bool nova=!city[{i,j}].list;
   if(nova&&delta.len()>75&&!streaming::cabe())continue;
   optional<streaming::Trabalho> trabalho;if(nova)trabalho.emplace();
#endif
   auto &cell=edificacoes::setor(i,j);bool longe=delta.len()>horizonte::troca();
   if(longe)horizonte::bruma(true,nevoa);
   drawCell(cell);
#ifdef __EMSCRIPTEN__
   trabalho.reset();
#endif
   if(longe)horizonte::bruma(false,nevoa);

   for(auto &s:cell.trees){
    P offset=s.pts[0]-eye;double depth=offset.dot(f);
    double maxTreeDistance=economia?120:navegador?205:300;
    if(!(foto&&decliveFoto>1) &&
       (depth < -8 || depth>maxTreeDistance || abs(offset.dot(f.right()))>max(0.,depth)*w/h*.72+12))continue;
    if(!campo.visivel(s.pts[0],max(9.,s.h*1.4),s.h*.5))continue;
#ifdef SANTOS_WEB
    if(canalCollision(s.pts[0],.35))continue;
    bool perto=folhas>0&&depth<folhas+9*max(1.,s.h/10);
    if(perto)cortarFolhas(folhas);
    vegetation(s,depth<18*qualidade::perfil().detalhe?0:depth<110*qualidade::perfil().detalhe?1:2);
    if(perto)cortarFolhas(0);
#else
    if(canalCollision(s.pts[0],.35))continue;
    bool perto=folhas>0&&depth<folhas+9*max(1.,s.h/10);
    if(perto)cortarFolhas(folhas);
    vegetation(s,depth<45*qualidade::perfil().detalhe?0:depth<110*qualidade::perfil().detalhe?1:2);
    if(perto)cortarFolhas(0);
#endif
   }
  }
 }
 // Setores que ainda esperam a vez de carregar também aparecem assim.
 horizonte::desenhar(eye,f,nevoa,[&](int i,int j,P delta){
  return noAlcance(delta)&&abs(i-int(pos.x/64))<=5&&abs(j-int(pos.y/64))<=5&&(!navegador||city[{i,j}].list||delta.len()<=75);
 });
 cine::desenhar(eye);jardim::objetos(eye);orla::desenhar(eye,f);
 museu_pesca::desenhar(eye);
 vlt::desenhar(eye);
 marcos::desenhar(eye,elapsed);
 urubuquecaba::desenhar(eye);ponte_pensil::desenhar(eye);porchat::desenhar(eye,false);quebra_mar::desenhar(eye);quebra_mar::espuma(eye,elapsed,terreno::cotaMar);
 cidade::asfalto(eye,clima.molhado);
 natureza::desenharPocas(eye,clima);
 cidade::sombras(sol);
 mapa::objetos(eye);cidade::praia(eye,clima);cidade::visitas(eye);cidade::acidente.desenhar();
 abrigos::desenhar(eye);
 if(foto){if(fotoComGente){moradores::desenhar(eye);skatistas::desenhar(elapsed);skatistas::desenharPalmares(elapsed);}abrigos::vidros(eye);ceu::finalizar(sol,clima);return;}
 viario::desenharFaixas();drawStreet(eye);renderPeers();lojaMac();desenharCliente();
 estacionamentos();
 if(!online()){
  desenharBicicletas();
  desenharMontariasJogador();
 }
 desenharMotos();
 for(auto &t:traffic){
  ocupantes=!online()&&populacao::ligada&&t.id>=0&&(t.p-campo.olho).len()<38?t.id*13+1+(t.paint>>3&63):0;
  car(t.p,t.a,t.paint,t.giro,t.freio,nullptr,0,t.seta&&fmod(elapsed,.72)<.36?t.seta:0,t.id<0?elapsed-t.id*.17:-1);
 }
 ocupantes=0;
 if(!online()){policia::agentes();guarda::desenhar(eye);}
 moradores::desenhar(eye);
 operacao::desenhar();
 skatistas::desenhar(elapsed);skatistas::desenharPalmares(elapsed);
 car(driving?pos:park,driving?angle:parkAngle,corCarro(modelo,online()?colors[myID]:0xda2922),roll,braking,driving&&ativo?&dinamica:nullptr,porta.abertura(),0,modoViatura()>0?elapsed:-1);
 pneus::desenhar(eye);
 natureza::vida(eye,clima);natureza::desenharChuva(eye,clima);
 if(!fp&&carona<0&&!pedalando&&aBordo<0&&!driving&&!observing){
  if(pe.margem.tempo){
   person(pos,angle,0,online()?myID*7:0,0,false,&pe.pose,pe.z,false,-1,false,0,true);
  }else if((pe.agua>.05||nadando)&&myHP){
   natacao::desenhar(pos,angle,online()?myID*7:0,pe.pose,pe.agua,pe.ritmo);
   if(!nadando)natacao::espuma(pos,angle,pe.agua,pe.ritmo,pe.bracada);
  }else if(!(online()&&!myHP&&corpoDecapitado(pos,angle,myID*7)))person(posicaoVisual(),angle,0,online()?myID*7:0,armed()&&reloadTime<=0?weapon:0,!myHP,&pe.pose,pe.z);
 }
 if(nadando){
  glPushMatrix();glTranslated(nadando->a.x,nadando->a.y,0);glRotated(nadando->f.angle()*180/PI,0,0,1);
  stream(*nadando,eye,elapsed);glPopMatrix();
  natacao::espuma(pos,angle,pe.agua,pe.ritmo,pe.bracada);
 }
 abrigos::vidros(eye);
 ceu::finalizar(sol,clima);
 if(marcador.ativo){marcador.desenhar();return;}
 if(emCena()||(noMac()&&!fp)){glDisable(GL_FOG);return;}
 if(!fp)operacao::desenharAlvo(f.right());
 if(emServico()&&pedidoAtivo){
  P q=destinoPedido,r=f.right();
  color(0xff2244);glBegin(GL_QUADS);
  for(int i=0;i<32;i++){
   P u=dir(i*PI/16),w=dir((i+1)*PI/16);
   for(P p:{u*2,w*2,w*1.8,u*1.8})v(q+p,relevo::altura(q+p)+terreno::alturaSolo(q+p)+.065);
  }
  glEnd();double alto=2.3+.15*sin(4*elapsed);
  glBegin(GL_TRIANGLES);v(q-r*.55,alto+.6);v(q+r*.55,alto+.6);v(q,alto);glEnd();
 }
 glDisable(GL_FOG);
 if(fp)visao::desenhar(double(w)/h);
}
constexpr int W=1280,H=720;
#ifdef SANTOS_WEB

#else
cairo_surface_t *atlas,*regiao,*overlay;
GLuint hudTex;
cairo_t *ctx;
const int white=0xf7fafc,mint=0x42f6cc,navy=0x0c1826;
void ink(int c,double alpha=1){
 cairo_set_source_rgba(ctx,(c>>16)/255.,(c>>8&255)/255.,(c&255)/255.,alpha);
}
void panel(double x,double y,double w,double h,double r=14,int c=navy,double alpha=.91){
 ink(c,alpha);cairo_new_sub_path(ctx);
 for(int i=0;i<4;i++)cairo_arc(ctx,x+(i==1||i==2?r:w-r),y+(i<2?h-r:r),r,i*PI/2,(i+1)*PI/2);
 cairo_close_path(ctx);cairo_fill(ctx);
}
void label(string s,double x,double y,int size,int c=white,bool center=false,bool bold=true){
 ink(c);cairo_select_font_face(ctx,"DejaVu Sans",CAIRO_FONT_SLANT_NORMAL,bold?CAIRO_FONT_WEIGHT_BOLD:CAIRO_FONT_WEIGHT_NORMAL);
 cairo_set_font_size(ctx,size);cairo_text_extents_t e;cairo_text_extents(ctx,s.c_str(),&e);
 cairo_move_to(ctx,x-(center?e.x_advance/2:0),y);cairo_show_text(ctx,s.c_str());
}
void point(P p,double radius,int c){
 ink(c);cairo_arc(ctx,p.x,p.y,radius,0,PI*2);cairo_fill(ctx);
}
void mapDraw(){
 double scale=showMap?terreno::escalaMapa:.57;
 P mid=showMap?P{terreno::centroMapaX,terreno::centroMapaY}:P{128,586},focus=showMap?P{(terreno::minX+terreno::maxX)/2,(terreno::minY+terreno::maxY)/2}:pos;
 auto project=[&](P p){return mid+(p-focus)*scale;};
 if(!showMap){
  point(mid,103,0x080d14);
  ink(0xff73b3,.88);cairo_set_line_width(ctx,2.4);cairo_arc(ctx,mid.x,mid.y,98.5,0,PI*2);cairo_stroke(ctx);
 }
 cairo_save(ctx);
 if(showMap){cairo_set_source_surface(ctx,regiao,0,0);cairo_paint(ctx);cairo_rectangle(ctx,300,43,960,634);}
 else cairo_arc(ctx,mid.x,mid.y,95,0,PI*2);
 cairo_clip(ctx);
 if(!showMap){
 cairo_save(ctx);cairo_translate(ctx,mid.x-(focus.x-terreno::minX)*scale,mid.y-(focus.y-terreno::minY)*scale);cairo_scale(ctx,terreno::mundoPorPixelMapa*scale,terreno::mundoPorPixelMapa*scale);
 cairo_set_source_surface(ctx,atlas,0,0);cairo_paint(ctx);cairo_restore(ctx);
 }
 if(!online()){
  for(auto &via:vlt::vias){
   bool inicio=true;
   for(P p:via.path){P q=project(p);if(inicio)cairo_move_to(ctx,q.x,q.y);else cairo_line_to(ctx,q.x,q.y);inicio=false;}
   ink(0x007d83);cairo_set_line_width(ctx,2);cairo_stroke(ctx);
  }
  for(auto &e:vlt::estacoes){point(project(e.centro),4,0x00565c);point(project(e.centro),2,0xffffff);}
  for(auto &t:vlt::trens)point(project(t.p),3,0x00edda);
 }
 if(!rota::pontos.empty()){
  rota::aparar();
  auto tracar=[&]{
   P q=project(pos);cairo_move_to(ctx,q.x,q.y);
   for(size_t i=rota::indice;i<rota::pontos.size();i++){q=project(rota::pontos[i]);cairo_line_to(ctx,q.x,q.y);}
  };
  cairo_set_line_join(ctx,CAIRO_LINE_JOIN_ROUND);
  tracar();ink(0x080d14,.75);cairo_set_line_width(ctx,showMap?5:7.5);cairo_stroke(ctx);
  tracar();ink(rota::cor);cairo_set_line_width(ctx,showMap?2.6:4.5);cairo_stroke(ctx);
 }
 if(emServico()&&pedidoAtivo){
  P q=project(destinoPedido);
  if(!showMap&&(q-mid).len()>88)q=mid+(q-mid)*(88/(q-mid).len());
  point(q,9,0x080d14);point(q,7,showMap?0xff5268:0xff3b7f);point(q,2.5,white);
 }
 if(showMap){
  ink(0xffb545);cairo_set_line_width(ctx,2);
  for(auto &l:fleet[selected].parts){
   for(P p:l.path){P q=project(p);cairo_line_to(ctx,q.x,q.y);}cairo_stroke(ctx);
   for(auto &s:l.stops){P q=project(l.sample(s.at));point(q,2.4,navy);point(q,1.6,0xffbd50);}
  }
 }
 for(auto &b:fleet)if(!showMap||&b==&fleet[selected]){
  P q=project(b.p);point(q,showMap?8:4.5,navy);point(q,showMap?6:3.2,0xffb545);
 }
 if(!driving){point(project(park),7.5,0x080d14);point(project(park),5.5,0x5ef2d6);}
 for(auto &[id,o]:others){
  P pt=project(o.shown);point(pt,7,white);point(pt,5,colors[o.appearance]);
  if(showMap)label(o.name,pt.x,pt.y-11,12,white,true);
 }
 auto &busca=policia::caso;
 if(!online()&&busca.nivel&&!busca.vista&&!showMap){
  P centro=project(busca.ultimo);
  cairo_arc(ctx,centro.x,centro.y,scale*busca.raio(),0,2*PI);
  ink(0xffbb48,.16);cairo_fill_preserve(ctx);ink(0xffbb48,.78);cairo_set_line_width(ctx,1.5);cairo_stroke(ctx);
  point(centro,3,0xffbb48);
  for(auto &u:busca.equipe)if(u.ativa&&u.vida){
   P q=project(u.origem());
   cairo_move_to(ctx,q.x,q.y);
   cairo_arc(ctx,q.x,q.y,scale*busca.alcance(),u.rumo()-busca.abertura(),u.rumo()+busca.abertura());
   cairo_close_path(ctx);ink(0x368bff,.39);cairo_fill_preserve(ctx);ink(0x1d5bc4,.9);cairo_set_line_width(ctx,1.4);cairo_stroke(ctx);
  }
 }
 if(!online())for(auto &t:traffic)if(t.id>=0&&oficial(t.paint)){
  point(project(t.p),6,white);point(project(t.p),4,0x297cff);
 }
 if(!online())for(auto &c:ciclistas)if(c.policial&&!c.queda&&(c.p-pos).len()<220){
  point(project(c.p),3.6,white);point(project(c.p),2.4,0x297cff);
 }
 if(!online())for(auto &d:guarda::duplas)if(d.ativa&&(d.g[0].agente-pos).len()<220){
  point(project(d.g[0].agente),4.4,white);point(project(d.g[0].agente),3,0x35b6ff);
 }
 if(!online())for(auto &u:policia::caso.equipe)if(u.ativa&&u.vida){
  P q=project(u.aPe?u.agente:u.p);
  if(busca.vista&&!showMap&&(q-mid).len()<22)q=mid+dir((q-mid).angle())*22;
  point(q,6,white);point(q,4,fmod(elapsed,.6)<.3?0xec3744:0x297cff);
 }
 P player=project(pos);
 cairo_translate(ctx,player.x,player.y);cairo_rotate(ctx,angle);cairo_move_to(ctx,13,0);cairo_line_to(ctx,-9,8);cairo_line_to(ctx,-5,0);cairo_line_to(ctx,-9,-8);cairo_close_path(ctx);
 ink(0x080d14);cairo_set_line_width(ctx,3.2);cairo_stroke_preserve(ctx);ink(white);cairo_fill(ctx);cairo_restore(ctx);
 if(!showMap){point({128,490},11,0x080d14);ink(0xff73b3,.9);cairo_set_line_width(ctx,1.6);cairo_arc(ctx,128,490,10.5,0,PI*2);cairo_stroke(ctx);label("N",128,495,12,white,true);}
 else{
  auto &bus=fleet[selected];
  label("Linha "+bus.number,30,424,21,0xffbd50);
  label(bus.side?"Volta":"Ida",218,424,16,white,true);
 }
}
#include "sala.h"
#include "mecanica/celular.h"
#include "mecanica/dialogo.h"
string nomeVeiculoAtual(){
 if(driving){
  if(frota::eh(modelo))return frota::fichas[modelo-frota::base].nome;
  switch(modelo){
   case tatica::tipo:return "Força Tática";
   case guarda::tipo:return "Guarda Municipal";
   case 1:return "Esportivo";
   case 2:return "Utilitário";
   case caminhao::base:case caminhao::base+1:case caminhao::base+2:case caminhao::base+3:return "Caminhão leve";
   case gol::tipo:return "Volkswagen Gol";
   case celta::tipo:return "Celta";
   case 0x1d86ae:return "Compacto";
   case 0xf7f1e0:return "Sedã";
   case 0xf1ae26:return "Cupê";
   case 0x41526b:return "Executivo";
   case 0x8f4541:return "Clássico";
   case 0x235954:return "Perua";
   case 0xcac7c3:return "Hatch";
   case 0x282637:return "Noturno";
   default:return "Turismo";
  }
 }
 if(pedalando)return estiloMontaria.tipo==MontariaMoto?"Motocicleta":estiloMontaria.tipo==MontariaEletrica?"Moto Elétrica":"Bicicleta";
 if(vlt::viajando())return "VLT";
 if(aBordo>=0)return "Circular "+fleet[aBordo].number;
 return "";
}
void textoContorno(const string &s,double x,double y,int tam,int cor,int align=0,bool italico=false,double alpha=1){
 cairo_select_font_face(ctx,"DejaVu Sans",italico?CAIRO_FONT_SLANT_ITALIC:CAIRO_FONT_SLANT_NORMAL,CAIRO_FONT_WEIGHT_BOLD);
 cairo_set_font_size(ctx,tam);
 cairo_text_extents_t e;cairo_text_extents(ctx,s.c_str(),&e);
 double ox=align==2?x-e.x_advance:align==1?x-e.x_advance/2:x;
 cairo_move_to(ctx,ox+2,y+2.5);cairo_text_path(ctx,s.c_str());ink(0x04070d,.75*alpha);cairo_fill(ctx);
 cairo_move_to(ctx,ox,y);cairo_text_path(ctx,s.c_str());
 ink(0x05080f,.95*alpha);cairo_set_line_width(ctx,max(3.,tam*.16));cairo_set_line_join(ctx,CAIRO_LINE_JOIN_ROUND);cairo_stroke_preserve(ctx);
 ink(cor,alpha);cairo_fill(ctx);
}
void iconeArma(int id,double x,double y){
 cairo_save(ctx);cairo_translate(ctx,x,y);
 auto bloco=[&](double rx,double ry,double rw,double rh,double r=2){
  panel(rx+1.5,ry+1.5,rw,rh,r,0x05080f,.85);
  panel(rx,ry,rw,rh,r,0xf4f8fb,.95);
 };
 if(id==0){
  bloco(25,27,32,22,6);
  for(int i=0;i<4;i++)bloco(26+i*8,19,6.5,11,3);
  bloco(19,32,9,13,4);
 }else if(id==1){
  bloco(18,22,42,11,2);bloco(45,31,12,22,2);bloco(36,33,10,7,2);
 }else if(id==2){
  bloco(14,25,54,13,3);bloco(22,36,12,17,2);bloco(44,36,11,15,2);bloco(24,20,26,5,2);
 }else if(id==3){
  bloco(13,22,32,8,2);bloco(33,20,14,13,2);bloco(45,29,12,22,3);
 }else if(id==4){
  bloco(10,25,46,7,2);bloco(22,32,22,6,2);bloco(53,27,19,16,3);
 }else if(id==5){
  bloco(10,24,46,9,2);bloco(33,33,9,18,2);bloco(48,33,9,15,2);bloco(55,26,17,13,2);
 }else{
  bloco(8,26,50,6,2);bloco(25,18,22,6,2);bloco(36,32,8,14,2);bloco(56,27,18,14,2);
 }
 cairo_restore(ctx);
}
void apresentarHUD();
string minutos(double t){int s=int(ceil(t));char c[24];snprintf(c,sizeof c,"%d:%02d",s/60,s%60);return c;}
// Missão, prazo, abordagem e avisos grandes. A versão web repete este desenho em jogo.js.
void painelOperacao(){
 if(online()||paused)return;
 string titulo=operacao::titulo();
 if(!titulo.empty()&&!celular.aberto){
  double t=operacao::contagem();
  panel(26,76,372,58,4,0x05090f,.74);panel(26,76,4,58,2,0xffc414,1);
  label(titulo,42,98,13,0xffc414);label(operacao::objetivo(),42,121,15,white);
  if(t>=0)textoContorno(minutos(t),388,99,18,t<30?0xff5252:white,2);
 }
 auto &a=operacao::abordagem;
 if(a.fase==operacao::Ordem||a.fase==operacao::Revista){
  bool ordem=a.fase==operacao::Ordem;
  textoContorno(ordem?"POLÍCIA: ENCOSTA AÍ!":"REVISTA",640,190,34,0x8ad4ff,1,true);
  textoContorno(ordem?"Pare em "+to_string(int(ceil(a.tempo)))+" s ou fuja":"Fique parado • "+to_string(int(ceil(min(a.tempo,operacao::tempoRevista))))+" s",640,222,19,white,1);
 }
 auto &c=carteira::cartaz;
 if(elapsed<c.ate){
  double alfa=clamp(c.ate-elapsed,0.,1.);
  if(!c.titulo.empty())textoContorno(c.titulo,640,300,44,0xffc414,1,true,alfa);
  textoContorno(c.texto,640,c.titulo.empty()?600:338,21,white,1,false,alfa);
 }
}
void hud(){
 cairo_set_operator(ctx,CAIRO_OPERATOR_CLEAR);cairo_paint(ctx);cairo_set_operator(ctx,CAIRO_OPERATOR_OVER);
 static string ultimaRua,ultimoBairro,ultimoVeiculo,nomeVeicMostrado;
 static double ateRua=0,ateBairro=0,ateVeiculo=0;
 if(street!=ultimaRua){
  ultimaRua=street;
  if(!ultimaRua.empty())ateRua=elapsed+3.8;
 }
 if(area!=ultimoBairro&&!area.empty()){ultimoBairro=area;ateBairro=elapsed+3.8;}
 string veicAtual=nomeVeiculoAtual();
 if(veicAtual!=ultimoVeiculo){
  ultimoVeiculo=veicAtual;
  if(!veicAtual.empty()){nomeVeicMostrado=veicAtual;ateVeiculo=elapsed+3.5;}
 }
 if(tempoEntrega&&!paused){
  panel(432,612,416,56,8,0x060a10,.88);
  textoContorno("Valeu, Nathan!",640,648,22,0xffe484,1);
 }else if(retiradaMac.ativa()&&!paused)dialogo::legenda();
 else if(showMap)mapDraw();
 else{
 mapDraw();
 auto &busca=policia::caso;
 if(!celular.aberto){
  // Canto superior direito estilo GTA Vice City: Arma + Hora + Dinheiro + Vida + Estrelas.
  double wx=990,wy=24,ww=82,wh=82;
  panel(wx-3,wy-3,ww+6,wh+6,9,0x05080f,.92);
  panel(wx,wy,ww,wh,7,0x0d1724,.78);
  ink(armed()?0xff73b3:0x8ad4ff,.92);cairo_set_line_width(ctx,2.2);
  cairo_new_sub_path(ctx);
  for(int i=0;i<4;i++)cairo_arc(ctx,wx+(i==1||i==2?7:ww-7),wy+(i<2?wh-7:7),7,i*PI/2,(i+1)*PI/2);
  cairo_close_path(ctx);cairo_stroke(ctx);
  iconeArma(armed()?weapon:0,wx,wy-4);
  if(armed()){
   string mun=reloadTime>0?"RECARGA":to_string(roundsLeft[weapon])+"-"+to_string(capacity[weapon]);
   textoContorno(mun,wx+ww/2,wy+wh-8,reloadTime>0?12:14,white,1);
   // Mira compacta estilo FPS: abre com movimento e desaparece durante recarga.
   if(reloadTime<=0){
    double gap=7+speed*.45+espalhamentoArma*38;
    cairo_set_source_rgba(ctx,.94,.97,1.,.94);cairo_set_line_width(ctx,1.6);
    cairo_move_to(ctx,640-gap-6,360);cairo_line_to(ctx,640-gap,360);
    cairo_move_to(ctx,640+gap,360);cairo_line_to(ctx,640+gap+6,360);
    cairo_move_to(ctx,640,360-gap-6);cairo_line_to(ctx,640,360-gap);
    cairo_move_to(ctx,640,360+gap);cairo_line_to(ctx,640,360+gap+6);cairo_stroke(ctx);
    cairo_set_source_rgba(ctx,.08,.10,.12,.8);cairo_arc(ctx,640,360,1.5,0,2*PI);cairo_fill(ctx);
   }
  }
  int minutosTotais=(cidade::inicioRelogio+int(elapsed))%(24*60);
  char relogioTxt[8];snprintf(relogioTxt,sizeof relogioTxt,"%02d:%02d",minutosTotais/60,minutosTotais%60);
  textoContorno(cidade::dias[cidade::dia()],1151,46,15,0x8ad4ff,2);
  textoContorno(relogioTxt,1248,47,26,0x8ad4ff,2);
  if(online()){
   char granaTxt[16];snprintf(granaTxt,sizeof granaTxt,"$%08d",clamp(myScore*100,0,99999999));
   textoContorno(granaTxt,1248,76,26,0x47d16c,2);
  }else textoContorno(carteira::reais(carteira::saldo),1248,76,26,carteira::saldo<0?0xff5252:0x47d16c,2);
  int corVida=myHP<35||(busca.dano>0&&!online())?0xff2e43:0xff66a3;
  char vidaTxt[16];snprintf(vidaTxt,sizeof vidaTxt,"♥ %03d",clamp(myHP,0,999));
  textoContorno(vidaTxt,1248,105,26,corVida,2);
  int nivel=online()?0:busca.nivel;
  for(int i=0;i<6;i++){
   double sx=1236-i*37;
   bool ativa=i<nivel;
   bool acesa=ativa&&(busca.vista||fmod(elapsed,.86)<.52);
   if(ativa)textoContorno("★",sx,138,27,acesa?0xffd24a:0x8e6b2c,1);
   else{
    cairo_select_font_face(ctx,"DejaVu Sans",CAIRO_FONT_SLANT_NORMAL,CAIRO_FONT_WEIGHT_BOLD);
    cairo_set_font_size(ctx,25);cairo_text_extents_t e;cairo_text_extents(ctx,"★",&e);
    cairo_move_to(ctx,sx-e.x_advance/2,137);ink(0x060b12,.38);cairo_show_text(ctx,"★");
   }
  }
  if(nivel&&busca.retido>0)
   textoContorno("PRISÃO EM "+to_string(int(ceil(2-busca.retido)))+" s",1248,164,16,0xff5252,2);
  // Canto inferior direito: nome temporário do veículo e do bairro (estilo Vice City).
  if(elapsed<ateRua&&!ultimaRua.empty()){
   double a=clamp(ateRua-elapsed,0.,1.);
   textoContorno(ultimaRua,1244,594,23,0x8ad4ff,2,true,a);
  }
  if(elapsed<ateVeiculo&&!nomeVeicMostrado.empty()){
   double a=clamp(ateVeiculo-elapsed,0.,1.);
   textoContorno(nomeVeicMostrado,1244,630,26,0x62f5d6,2,true,a);
  }
  if(elapsed<ateBairro&&!ultimoBairro.empty()){
   double a=clamp(ateBairro-elapsed,0.,1.);
   textoContorno(ultimoBairro,1244,672,34,0xff7bb8,2,true,a);
  }
 }
 // Canto superior esquerdo: caixa de ajuda contextual estilo GTA Vice City (somente quando necessária).
 int acaoMont=acaoMontariaPerto();
 string veicNome=estiloMontaria.tipo==MontariaMoto?"moto":estiloMontaria.tipo==MontariaEletrica?"moto elétrica":"bicicleta";
 auto ch=nearestCanal(pos);
 string dica;
 if(elapsed<until&&!notice.empty())dica=notice;
 else if(interior||(!noMac()&&cidade::perto()))dica=cidade::dica();
 else if(ch&&!driving&&!pedalando&&!observing&&aBordo<0&&leito(pos))
  dica=ch->distance(pos)>1.4?"Espaço • Subir na margem":"Nade até a lateral para sair";
 else if(ch&&!driving&&!pedalando&&!observing&&aBordo<0&&ch->distance(pos)<5.3)
  dica="Espaço • Entrar no canal    F • Observar";
 else if(natacao::bracadas(pe.agua)>.8&&speed<.1)dica="Mova-se para nadar • Corra para nadar mais rápido";
 else if(!online()&&operacao::perto())dica=operacao::contaSuspensa()?"Pressione L para pegar uma entrega por fora":"Pressione L para chamar para o breque";
 else if(emServico()&&pedidoAtivo&&comPedido&&(pos-destinoPedido).len()<5)
  dica=pedalando?"Pare e pressione Enter para descer":(pos-destinoPedido).len()>2?"Aproxime-se do cliente":"Pressione L para entregar o pacote";
 else if(noMac())
  dica=pedalando?"Pare e pressione Enter para descer da "+veicNome:"Pressione L para receber o pacote";
 else if(vlt::viajando()||vlt::perto()>=0)dica=vlt::dica();
 else if(aBordo>=0&&fleet[aBordo].wait>0)dica="Pressione Enter para desembarcar";
 else if(linhaAberta()>=0)dica="Pressione Enter para embarcar na linha "+fleet[linhaAberta()].number;
 else if(acaoMont>0&&!armed()&&!observing)dica=dicaMontariaPerto();
 else if(!driving&&!pedalando&&aBordo<0&&!armed()&&!observing){
  if(tipoTomadaCarro()==2)dica="Enter · Roubar viatura";
  else if(carroOcupado()>=0)dica="Enter · Tomar carro";
  else if(vagaPerto()>=0)dica="Enter · Trocar carro";
  else if(ch)dica="Pressione F para observar o canal";
 }else if(observing)dica="F voltar à margem   •   C mudar ângulo";
 if(!dica.empty()){
  cairo_select_font_face(ctx,"DejaVu Sans",CAIRO_FONT_SLANT_NORMAL,CAIRO_FONT_WEIGHT_BOLD);
  cairo_set_font_size(ctx,16);cairo_text_extents_t e;cairo_text_extents(ctx,dica.c_str(),&e);
  double bw=clamp(e.x_advance+36,180.,480.);
  panel(26,24,bw,44,4,0x05090f,.84);
  panel(26,24,4,44,2,0xff73b3,1);
  label(dica,42,52,dica.size()>40?14:16,white);
 }
 painelOperacao();
 if(armed()&&!paused&&!celular.aberto){
  for(int i=0;i<4;i++){
   P d=dir(i*PI/2);ink(hitFlash>0?0xff5236:white);cairo_set_line_width(ctx,2.6);
   cairo_move_to(ctx,640+d.x*5,360+d.y*5);cairo_line_to(ctx,640+d.x*13,360+d.y*13);cairo_stroke(ctx);
  }
  point({640,360},1.7,white);
 }
 if(paused){
  panel(0,0,W,H,0,0x050910,.68);panel(405,178,470,364,12,0x09121d,.94);
  ink(0xff73b3,.9);cairo_set_line_width(ctx,2);cairo_rectangle(ctx,405,178,470,364);cairo_stroke(ctx);
  textoContorno("GRB",640,236,36,0xff7bb8,1,true);
  label("Esc    Continuar",640,286,18,white,true);
  label("M    Mapa     •     Tab    Celular iFoda",640,322,17,white,true);
  label("1 / 2 / 7    Armas     •     0    Guardar     •     R    Recarregar",640,356,15,white,true);
  label("F2    Multiplayer     •     F11    Tela cheia     •     V    Som",640,390,15,white,true);
  label("R (na pausa)    Reiniciar     •     Q    Sair",640,426,17,white,true);
  label("−   Sensibilidade do mouse   "+to_string(sensibilidade)+"%   +",640,466,17,0x62f5d6,true);
  label("Mapa © OpenStreetMap contributors • Google Open Buildings V3",640,512,12,white,true,false);
 }}
 celular.desenhar();
 multiplayerHUD();
 apresentarHUD();
}
void apresentarHUD(){
 cairo_surface_flush(overlay);
 glDisable(GL_DEPTH_TEST);glMatrixMode(GL_PROJECTION);glLoadIdentity();glMatrixMode(GL_MODELVIEW);glLoadIdentity();
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,hudTex);
 glTexSubImage2D(GL_TEXTURE_2D,0,0,0,W,H,GL_BGRA,GL_UNSIGNED_BYTE,cairo_image_surface_get_data(overlay));
 glEnable(GL_BLEND);glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA);color(white);glBegin(GL_QUADS);
 for(P q:vector<P>{{0,0},{1,0},{1,1},{0,1}}){glTexCoord2d(q.x,q.y);glVertex2d(q.x*2-1,1-q.y*2);}
 glEnd();glDisable(GL_BLEND);glDisable(GL_TEXTURE_2D);
}
#endif
void teleport(double x,double y){
 P click{(terreno::minX+terreno::maxX)/2+(x-terreno::centroMapaX)/terreno::escalaMapa,
         (terreno::minY+terreno::maxY)/2+(y-terreno::centroMapaY)/terreno::escalaMapa};
 double best=1e6;P dest;double a=0;
 for(auto &s:roads)if(s.h>=4)for(size_t i=1;i<s.pts.size();i++){
  P q=closest(click,s.pts[i-1],s.pts[i]);double d=(q-click).len();
  if(d<best&&!blocked(q,1.1)){dest=q;a=(s.pts[i]-s.pts[i-1]).angle();best=d;}
 }
 if(best<1e6){limparMovimento();zerarVeiculo();observing=false;pos=park=dest;camAngle=angle=parkAngle=a;speed=0;driving=true;showMap=false;locate();}
}
#ifdef SANTOS_WEB
#include "wasm/jogo.h"
#else
atomic<bool> sirene{false};
atomic<float> motor{0},forcaMotor{.8f};
void sound(void*,Uint8 *data,int len){
 bool alarme=sirene.load();static double tom=0,ciclo=0;
 static double phase=0,burst=0;static unsigned seed=7;
 if(shotSound.exchange(0))burst=1;
 float *samples=(float*)data;float rate=motor.load();
 for(int i=0;i<len/4;i++){
  phase=fmod(phase+2*PI*abs(rate)/48000,2*PI);
  seed=1664525u*seed+1013904223u;
  samples[i]=(rate?.05*forcaMotor*(sin(phase)+.45*sin(2*phase)+.19*sin(4*phase)):0)+burst*(.37*(double(seed)/2147483648.-1)+.11*sin(burst*72));
  if(alarme){
   ciclo=fmod(ciclo+3.8/48000,2*PI);
   tom=fmod(tom+2*PI*(880+260*sin(ciclo))/48000,2*PI);
   samples[i]+=.05*sin(tom);
  }
  burst=burst<.001?0:burst*.99936;
 }
 ambiente::misturar(samples,len/4);
 efeitos::misturar(samples,len/4);
 dialogo::misturar(samples,len/4);
}
void capture(int w,int h,string file){
 vector<unsigned char> data(w*h*4);glReadPixels(0,0,w,h,GL_BGRA,GL_UNSIGNED_BYTE,data.data());
 auto s=cairo_image_surface_create_for_data(data.data()+(h-1)*w*4,CAIRO_FORMAT_RGB24,w,h,-w*4);
 cairo_surface_write_to_png(s,file.c_str());cairo_surface_destroy(s);
}
#include "mecanica/teste_vlt.h"
#include "mecanica/teste_moradores.h"
#include "teste_rede.h"
#include "navegador.h"
void ajustarTouchpad(bool capturar);
string arquivoMouse,arquivoPartida;
bool existePartida(){string s;ifstream in(arquivoPartida);return getline(in,s)&&s.rfind("GRB ",0)==0;}
void salvarPartida(){
 static double proxima=0;static array<int,3> antes{-1,-1,-1};
 if(arquivoPartida.empty()||online())return;
 array<int,3> agora{entregas,carteira::saldo,operacao::missao.atual};
 double t=SDL_GetTicks64()*.001;
 if(agora==antes&&t<proxima)return;
 string dados=partida::exportar();
 if(dados.empty())return;
 // Grava ao lado e troca o arquivo, para não perder a partida se faltar energia.
 {ofstream out(arquivoPartida+".novo");out<<dados<<endl;if(!out)return;}
 error_code erro;filesystem::rename(arquivoPartida+".novo",arquivoPartida,erro);
 antes=agora;proxima=t+30;
}
bool continuarPartida(){
 string dados;ifstream in(arquivoPartida);
 return getline(in,dados)&&partida::restaurar(dados);
}
void carregarMouse(){
 if(char *pasta=SDL_GetPrefPath("Santos3D","Santos3D")){
  arquivoMouse=string(pasta)+"mouse.txt";arquivoPartida=string(pasta)+"partida.txt";
  SDL_free(pasta);
  int valor;
  if(ifstream(arquivoMouse)>>valor)definirSensibilidade(valor);
 }
}
void ajustarMouse(int delta){
 definirSensibilidade(sensibilidade+delta);
 ofstream saida(arquivoMouse);
 saida<<sensibilidade<<endl;
 tell("Mouse "+to_string(sensibilidade)+"%"+(saida?"":" (não salvo)"));
}
#include "mecanica/controle.h"
#include "menu_inicial.h"
bool vsync=false;
int main(int argc,char**argv){
 for(int i=1;i<argc;i++)if(string(argv[i])=="--terreno-png")usarPng=true;
 navegador=argc==5&&string(argv[1])=="--web";
 Navegador web;
 if(navegador){
  prctl(PR_SET_PDEATHSIG,SIGTERM);
  fcntl(0,F_SETFL,fcntl(0,F_GETFL)|O_NONBLOCK);
 }
 bool netTest=argc==5&&string(argv[1])=="--teste-rede";bool test=argc>1&&string(argv[1])=="--teste";
 if(char* base=SDL_GetBasePath()){filesystem::current_path(base);SDL_free(base);}
 load();initCanals();prepararAnaCosta();vlt::liberarVia();iniciarTransito();iniciarBicicletas();iniciarMotos();if(argc==1)mapa::abrirArquivo();reset();locate();
 if(argc==4&&string(argv[1])=="--sala-web")return runServer("127.0.0.1",atoi(argv[2]),argv[3]);
 if(argc>1&&string(argv[1])=="--servidor"){
  if(argc!=4){cerr<<"Use ./santos --servidor IPv4 CODIGO_DE_6_DIGITOS"<<endl;return 2;}
  return runServer(argv[2],PORT,argv[3]);
 }
 if(argc==3&&string(argv[1])=="--hospedar"){
  prctl(PR_SET_PDEATHSIG,SIGTERM);if(getppid()==1)return 2;
  return runServer("0.0.0.0",PORT,argv[2]);
 }
 if(SDL_Init(SDL_INIT_VIDEO|SDL_INIT_TIMER)) {cerr<<SDL_GetError();return 1;}
 if(!navegador)dialogo::carregar();
 if(navegador)signal(SIGTERM,SIG_DFL);
 SDL_GL_SetAttribute(SDL_GL_STENCIL_SIZE,8);SDL_GL_SetAttribute(SDL_GL_DEPTH_SIZE,24);SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER,1);
 SDL_GL_SetAttribute(SDL_GL_MULTISAMPLEBUFFERS,navegador?0:1);SDL_GL_SetAttribute(SDL_GL_MULTISAMPLESAMPLES,navegador?0:4);
 auto createWindow=[&](){return SDL_CreateWindow("GRB: Grande Roubo na Baixada",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,navegador?800:W,navegador?450:H,SDL_WINDOW_OPENGL|SDL_WINDOW_RESIZABLE|((navegador||test||netTest||(argc==2&&string(argv[1])=="--referencias"))?SDL_WINDOW_HIDDEN:0));
 };
 auto win=createWindow();
 if(!win){
  SDL_GL_SetAttribute(SDL_GL_MULTISAMPLEBUFFERS,0);SDL_GL_SetAttribute(SDL_GL_MULTISAMPLESAMPLES,0);
  win=createWindow();
 }
 if(!win||!SDL_GL_CreateContext(win)){cerr<<SDL_GetError();return 1;}
 vsync=SDL_GL_SetSwapInterval(1)==0;
 sediment=material("leito",true);granite=material("pedra",true);windows();prepararGonzaga();loadBuses();loadStreets();atlas=cairo_image_surface_create_from_png("dados/mapa.png");
 regiao=cairo_image_surface_create_from_png("dados/regiao.png");
 overlay=cairo_image_surface_create(CAIRO_FORMAT_ARGB32,W,H);ctx=cairo_create(overlay);
 glGenTextures(1,&hudTex);glBindTexture(GL_TEXTURE_2D,hudTex);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,W,H,0,GL_BGRA,GL_UNSIGNED_BYTE,nullptr);
 // Fotos para comparar lugares: --fotos ARQUIVO. Cada linha: X Y DIREÇÃO ALTURA DECLIVE SAIDA.png
 if(argc>1&&string(argv[1])=="--teste-vlt")return testarVLT();
 // Cota do chão em cada par x y da entrada: serve a lugares_lote*.py em ladeira.
 if(argc>1&&string(argv[1])=="--cotas"){P p;while(cin>>p.x>>p.y)printf("%.3f\n",relevo::altura(p)+terreno::alturaSolo(p));return 0;}
 if(argc>1&&string(argv[1])=="--obstaculos-vlt"){vlt::iniciar();return obstaculosVLT();}
 if(argc>1&&string(argv[1])=="--teste-moradores")return testarMoradores(argc>2?argv[2]:"");
 if(argc==3&&string(argv[1])=="--fotos"){
  ifstream in(argv[2]);double x,y,a,h,d;string saida;driving=pedalando=false;elapsed=getenv("HORA")?atof(getenv("HORA")):10;fotoComGente=true;
  while(in>>x>>y>>a>>h>>d>>saida){
   pos={x,y};angle=camAngle=a;moradores::atualizar(.02);
   if(saida!="-"){for(int i=0;i<6;i++)world(W,H,0,true,h,d);capture(W,H,saida);} // "-" só informa as cotas
   cout<<saida<<" cota "<<relevo::altura(pos)<<" solo "<<terreno::alturaSolo(pos)<<" bloqueado "<<blocked(pos,.36)<<endl;
  }
  return 0;
 }
 // Foto de um arquivo do editor: --foto-mapa ARQUIVO X Y DIREÇÃO SAIDA.png
 if(argc==7&&string(argv[1])=="--foto-mapa"){
  ifstream in(argv[2]);string s((istreambuf_iterator<char>(in)),{});if(int l=mapa::aplicar(s)){cerr<<"Linha "<<l<<endl;return 1;}
  iniciarEntregador();pos={atof(argv[3]),atof(argv[4])};angle=camAngle=atof(argv[5]);driving=pedalando=false;elapsed=10;
  for(int i=0;i<12;i++)world(W,H,0);
  capture(W,H,argv[6]);return 0;
 }
 if(argc==2&&string(argv[1])=="--teste-mapa"){
  using namespace mapa;Dados d;
  assert(ler("GRBMAPA 1\npiso grama 3 0 0 1 0\n",d)==2&&ler("viatura 1 nan 0",d)==1&&ler("piso lava 3 0 0 1 0 0 1",d)==1&&ler("GRBMAPA 2",d)==1);
  P o{760,4312};ostringstream m;m<<"GRBMAPA 1\n# exemplo\nnota 1 2 texto livre\n";
  P f=dir(-.6),r=f.right();auto q=[&](double x,double y){P p=o+f*x+r*y;ostringstream s;s<<setprecision(9)<<p.x<<" "<<p.y<<" ";return s.str();};
  for(int k=0;k<8;k++)m<<"piso "<<nomesPiso[k]<<" 4 "<<q(9,-10+k*2.5)<<q(15,-10+k*2.5)<<q(15,-7.6+k*2.5)<<q(9,-7.6+k*2.5)<<"\n";
  m<<"piso concreto 6 "<<q(20,-8)<<q(32,-8)<<q(32,8)<<q(26,8)<<q(26,-2)<<q(20,-2)<<"\n";
  m<<"viatura "<<q(23,-5)<<"0.3\nviatura "<<q(29,2)<<"1.2\npolicial "<<q(18,-1)<<"2.5\npolicial "<<q(18,.2)<<"2.5\ncavalete "<<q(17,3)<<"-.6\ncavalete "<<q(17,5.2)<<"-.6\ncone "<<q(16,1.5)<<"0\ntenda "<<q(23,6)<<"0\ncarro "<<q(36,-6)<<"1\narvore palmeira "<<q(30,-11)<<"9\n";
  double alto=0;P casa;for(auto &[k,c]:city)for(auto &s:c.houses)if((s.pts[0]-P{1400,4400}).len()<60&&s.h>alto){alto=s.h;casa={};for(P p:s.pts)casa=casa+p;casa=casa*(1./s.pts.size());if(!s.inside(casa))alto=0;}
  assert(alto>0&&blocked(casa,.3));m<<"predio "<<casa.x<<" "<<casa.y<<" 0\n";
  size_t antes=vagas.size();assert(aplicar(m.str())==0&&vagas.size()==antes+3&&!blocked(casa,.01));
  P cav=o+f*17+r*3,g=o+f*9.5-r*9;assert(blocked(cav,.3)&&pisoEm(g)==Grama&&pisoEm(o)==-1);
  for(double hora:{0.,705.})for(int k:{0,1}){
   elapsed=hora;pos=k?o+f*4-r*3:o-f*3;camAngle=-.6;for(int i=0;i<12;i++)world(W,H,0,true,k?3.2:8,k?.12:.32);
   assert(glGetError()==GL_NO_ERROR);capture(W,H,"/tmp/mapa-"+to_string(int(hora))+"-"+to_string(k)+".png");
  }
  pos=o+f*20-r*3;driving=false;pedalando=false;assert(viaturaPerto(24)&&!viaturaPerto(.5));
  assert(aplicar("GRBMAPA 1\n")==0&&vagas.size()==antes);cerr<<"Ajustes do mapa OK"<<endl;return 0;
 }
 if(argc==2&&string(argv[1])=="--teste-monumentos"){
  using namespace mapa;
  auto falha=[](string t){Dados d;return ler(t,d);};
  assert(falha("peca bloco 0 0 0 1 1 1 0 ffffff liso")==1&&falha("versao a 2 1 0 0 0 1 original x\nversao a 3 1 0 0 0 1 original y")==2&&falha("versao a 2 0 0 0 0 99 original x")==1);
  assert(falha("versao a 2 0 0 0 0 1 original x\npeca cubo 0 0 0 1 1 1 0 ffffff liso")==2&&falha("versao a 2 0 0 0 0 1 original x\npeca bloco 0 0 0 1 1 1 0 fffffg liso")==2);
  int m=0;while(marcos::slug(m)!="estatua-de-zito")m++;
  P antes=marcos::centroMarco(m),novo=antes+dir(marcos::tabela[m].giro)*-6;
  auto foto=[&](string nome){P f=dir(137*PI/180);pos=antes+f*-3+f.right()*8;camAngle=(marcos::centroMarco(m)-pos).angle();for(int i=0;i<8;i++)world(W,H,0,true,3.2,.06);assert(glGetError()==GL_NO_ERROR);capture(W,H,"/tmp/monumento-"+nome+".png");};
  elapsed=0;assert(blocked(antes,.3));foto("original");
  ostringstream t;t<<setprecision(9)<<"GRBMAPA 1\nversao estatua-de-zito 2 1 "<<novo.x<<" "<<novo.y<<" 137 1.5 original Praça nova\nobs livre\n"
   "peca bloco 0 0 0 9 7 .2 0 dedacf pedra-clara\npeca bloco -3.4 -1 .2 .7 .7 3 20 b85f42 reboco\npeca cilindro 3.4 -1 .2 .8 .5 3 0 ffffff concreto\npeca telhado4 -3.4 -1 3.2 1.6 1.6 .8 20 a84226 telha\n"
   "peca piramide 3.4 -1 3.2 1.4 1.4 1.2 0 3a86b0 liso\npeca esfera 0 -2.8 .2 1.4 1.4 1.4 0 3f7a35 liso\npeca bloco 0 -3.3 .2 4 .3 3 0 f4f1ea reboco\npeca porta -1 -3.13 .2 1 0 2.1 0 ffffff porta-colonial\npeca janela 1 -3.13 1.2 .9 0 1.4 0 ffffff janela-colonial\npeca telhado2 0 -3.3 3.2 4.4 1 .7 0 a84226 telha\n"
   "versao estatua-de-zito 3 0 0 0 0 1 nenhum reserva\n";
  assert(!aplicar(t.str())&&(marcos::centroMarco(m)-novo).len()<.01);
  assert(blocked(novo,.3)&&blocked(marcos::localDe(m,{-3.4,-1}),.3)&&!blocked(marcos::localDe(m,{0,4}),.3)&&!blocked(marcos::localDe(m,{0,3}),.3));foto("versao");
  // Só peças, sem o modelo.
  string so="GRBMAPA 1\nversao estatua-de-zito 2 1 "+to_string(antes.x)+" "+to_string(antes.y)+" 137 1 nenhum So pecas\npeca bloco 0 0 0 2 2 3 0 dedacf azulejo\n";
  assert(!trocarMonumentos(so)&&blocked(antes,.1)&&!blocked(marcos::localDe(m,{0,1.6}),.3));foto("pecas");
  pos=antes;driving=pedalando=false;sairDeDentro();assert(!blocked(pos,.6)&&(pos-antes).len()<8);
  assert(trocarMonumentos("versao x")==1&&(marcos::centroMarco(m)-antes).len()<.01);
  assert(!trocarMonumentos("GRBMAPA 1\n")&&!marcos::mudou(m)&&blocked(antes,.3));foto("volta");
  cerr<<"Monumentos OK"<<endl;return 0;
 }
 // Varre pontos da cidade e lista os que têm superfícies brigando pelo mesmo lugar.
 if(argc==2&&string(argv[1])=="--varredura"){
  mt19937 sorte(24);vector<pair<int,string>> piores;elapsed=0;
  vector<const Shape*> perto;for(auto &s:roads)if(s.h>5&&s.pts[0].x>-1700&&s.pts[0].x<4700&&s.pts[0].y>400&&s.pts[0].y<6700)perto.push_back(&s);
  for(int n=0;n<70;n++){
   auto &s=*perto[sorte()%perto.size()];size_t k=sorte()%s.pts.size();P o=n%3?s.pts[k]:along(dist.back()*(n+.5)/70,camAngle);
   camAngle=sorte()%628*.01;double alto=n%2?1.7:5;vector<unsigned char> f[3];
   for(int i=0;i<3;i++){pos=o;world(W,H,0,true,alto,.04);}
   for(int q=0;q<3;q++){pos=o+dir(camAngle).right()*(q*.002);world(W,H,0,true,alto,.04);f[q].resize(W*H*4);glReadPixels(0,0,W,H,GL_BGRA,GL_UNSIGNED_BYTE,f[q].data());}
   int densos=0;auto marca=f[0];
   for(int y=0;y+12<=H;y+=12)for(int x=0;x+12<=W;x+=12){int c=0;
    for(int j=0;j<12;j++)for(int i=0;i<12;i++){int b=4*((y+j)*W+x+i),d=0;for(int c2=0;c2<3;c2++)for(int q:{1,2})d=max(d,abs(int(f[q][b+c2])-f[q-1][b+c2]));c+=d>14;}
    if(c>32){densos++;for(int j=0;j<12;j++)for(int i:{0,11}){int b=4*((y+j)*W+x+i);marca[b]=marca[b+1]=0;marca[b+2]=255;}}}
   string arq="/tmp/var-"+to_string(n)+".png";auto im=cairo_image_surface_create_for_data(marca.data()+(H-1)*W*4,CAIRO_FORMAT_RGB24,W,H,-W*4);cairo_surface_write_to_png(im,arq.c_str());cairo_surface_destroy(im);
   piores.push_back({densos,arq+" "+to_string(int(o.x))+","+to_string(int(o.y))});
  }
  sort(piores.rbegin(),piores.rend());for(auto &p:piores)if(p.first)cout<<p.first<<" "<<p.second<<"\n";
  return 0;
 }
 // Mede cintilação: a câmera anda 2 mm e quase nenhum ponto da imagem deveria mudar.
 if(argc>=2&&string(argv[1])=="--cintilacao"){
  bool fotos=argc>2;struct Vista{P p;double a;double z,d;};
  const Vista vistas[]={{{760,4312},-.6,1.7,0},{{760,4312},1.9,6,0},{{1021,4400},.4,1.7,0},{{1400,4480},-1.4,1.7,0},{{1400,4480},-1.4,22,.05},{{2100,5130},-1.2,3,0},{andradas+P{0,25},-PI/2,2,0},{andradas+P{20,0},2.6,14,.05},{{900,3600},.3,2,0},{{1700,3900},2.2,2,0},{{600,4240},-1.3,2,0},{{876,4374},-1.46,16,.12}};
  int n=0;
  for(double hora:{0.,705.}){int soma=0;
   for(auto &q:vistas){
    elapsed=hora;camAngle=q.a;vector<unsigned char> f[3];
    for(int i=0;i<24;i++){pos=q.p;world(W,H,0,true,q.z,q.d);}
    for(int k=0;k<3;k++){pos=q.p+dir(q.a).right()*(k*.002);world(W,H,0,true,q.z,q.d);f[k].resize(W*H*4);glReadPixels(0,0,W,H,GL_BGRA,GL_UNSIGNED_BYTE,f[k].data());}
    int conta=0;vector<unsigned char> marca(f[0]);
    for(int i=0;i<W*H*4;i+=4){int d=0;for(int c=0;c<3;c++)for(int k:{1,2})d=max(d,abs(int(f[k][i+c])-f[k-1][i+c]));bool ruim=d>26;conta+=ruim;if(ruim){marca[i]=marca[i+1]=0;marca[i+2]=255;}}
    soma+=conta;cerr<<(hora?"noite ":"dia ")<<n%int(size(vistas))<<": "<<conta<<endl;
    if(fotos)for(int k:{0,1}){auto s=cairo_image_surface_create_for_data((k?marca:f[0]).data()+(H-1)*W*4,CAIRO_FORMAT_RGB24,W,H,-W*4);cairo_surface_write_to_png(s,("/tmp/cint-"+to_string(n)+(k?"-m":"")+".png").c_str());cairo_surface_destroy(s);}
    n++;
   }
   cerr<<(hora?"NOITE ":"DIA ")<<soma<<endl;
  }
  return 0;
 }
 if(argc==2&&string(argv[1])=="--foto-ceu"){
  pos=bandeiras::mundo({-3,64});
  for(int t:{0,360,430,530,700,1180,1243,1440+490}){
   elapsed=t;camAngle=t==1243?2.75:t==1930?.48:1.22;
   world(W,H,0,true,2.35,-.27);assert(ceu::programa.id&&glGetError()==GL_NO_ERROR);
   capture(W,H,"/tmp/ceu-"+to_string(t)+".png");
  }
  return 0;
 }
 if(argc==2&&string(argv[1])=="--foto-inclinados"){
  int total=0;
  for(auto &[chave,celula]:city)for(auto &s:celula.houses)
   if(inclinacaoOrla(s).len()>0)total++;
  assert(total==6);
  pos={876,4374};camAngle=-1.46;
  world(W,H,0,true,16,-.12);capture(W,H,"/tmp/orla-inclinados.png");
  pos={478,4278};camAngle=-1.40;
  world(W,H,0,true,17,-.14);capture(W,H,"/tmp/orla-inclinados-oeste.png");
  assert(glGetError()==GL_NO_ERROR);cerr<<total<<" prédios inclinados na orla"<<endl;return 0;
 }
 if(argc==2&&string(argv[1])=="--teste-cidade"){
  auto fotoCidade=[&](string nome){
   world(W,H,0);hud();capture(W,H,"/tmp/cidade-"+nome+".png");assert(glGetError()==GL_NO_ERROR);
  };
  reset();locate();
  for(int t:{0,430,490,530,700,1000,1190}){elapsed=t;fotoCidade(to_string(t));}
  assert(cidade::tempo(430).chuva>.99&&cidade::tempo(530).neblina>.99&&cidade::tempo(700).noite>.99&&cidade::tempo(360).chuva<.01);
  elapsed=0;driving=false;
  for(int i=0;i<2;i++){
   pos=cidade::locais[i].porta;assert(!blocked(pos,.31));
   cidade::interagir();assert(interior==i+1);fotoCidade(i?"cine":"mac");
   for(int k=0;k<600;k++)update(.01,1,0,false,false);
   assert(cidade::sala.y<0&&cidade::livre(cidade::sala));
   cidade::interagir();assert(!interior&&(pos-cidade::locais[i].porta).len()<.01);
  }
  elapsed=0;pos=bandeiras::mundo({-3,52});camAngle=bandeiras::rumo+PI/2;fotoCidade("praia");
  int sab=cidade::praia(pos,cidade::tempo(0));elapsed=2880;
  assert(cidade::dia()==2&&sab>cidade::praia(pos,cidade::tempo(0)));
  elapsed=0;reset();iniciarTransito();
  for(int i=0;i<800&&!cidade::acidente.ativa();i++)update(.1,0,0,false,false);
  assert(cidade::acidente.ativa());auto &a=cidade::acidente;
  elapsed=a.inicio+13;pos=a.ponto-a.f*21;camAngle=a.f.angle();
  world(W,H,0,true,5.6,.29);capture(W,H,"/tmp/cidade-resgate.png");
  assert(a.obstaculo(a.ponto));elapsed+=30;assert(!a.ativa());
  ambiente::preparar();for(auto &s:ambiente::sons)assert(*max_element(s.begin(),s.end())>.015);
  muted=true;for(float g:ambiente::mix())assert(!g);
  cerr<<"Cidade, clima, praia, interiores, socorro e som OK"<<endl;return 0;
 }
 if(argc==2&&string(argv[1])=="--teste-nado-canais"){
  for(int i=0;i<7;i++){
   visitCanal(i);observing=false;
   const Canal *c=nearestCanal(pos);assert(c);
   cerr<<"Canal "<<c->num<<endl;
   saltar();assert(pe.margem.tempo);
   for(int k=0;k<101;k++)update(.01,0,0,false,false);
   assert(leito(pos)==c&&pe.agua>.99&&blocked(pos,.31)&&!blocked(pos,.31,true));
   P inicio=pos;camAngle=c->f.angle();
   for(int k=0;k<100;k++)update(.01,1,0,false,false);
   assert((pos-inicio).dot(c->f)>1.3&&leito(pos)==c);
   if(i==0){
    world(W,H,0);hud();capture(W,H,"/tmp/nado-canal3.png");
   }
   saltar();assert(pe.margem.tempo);
   for(int k=0;k<101;k++)update(.01,0,0,false,false);
   assert(!leito(pos)&&!pe.agua&&!blocked(pos,.31));
  }
  for(auto &c:canals)if(c.foz()&&c.num==3){
   reset();driving=false;pos=c.b-c.f*9;camAngle=c.f.angle();pe.agua=1;
   for(int k=0;k<500;k++)update(.01,1,0,false,true);
   assert(!leito(pos)&&baia(pos));
  }
  cerr<<"Natação nos sete canais e saída para o mar OK"<<endl;
  return 0;
 }
 if(argc==2&&string(argv[1])=="--teste-mar"){
  reset();driving=false;pos={600,4518};angle=camAngle=PI/2;
  world(W,H,0);
  assert(!baia(pos));
  weapon=1;
  int patrulhas=count_if(ciclistas.begin(),ciclistas.end(),[](const Ciclista &c){return c.policial;});
  assert(patrulhas>0);
  for(auto &c:ciclistas)if(c.policial){
   assert(!c.queda&&c.via<vias.size());
   world(W,H,0,true,2.2,.13);
   capture(W,H,"/tmp/bobobike-pm.png");break;
  }
  int fotos=0;
  for(int i=0;i<3500&&pe.agua<1.;i++){
   double antes=pe.agua;
   update(.01,1,0,false,false);
   assert(pe.agua>=antes&&pe.agua-antes<.002);
   if(pe.agua>.1+.27*fotos&&fotos<4){
    if(fotos<3)assert(!natacao::bracadas(pe.agua));
    world(W,H,0);capture(W,H,("/tmp/raso-"+to_string(fotos++)+".png").c_str());
   }
  }
  assert(fotos==4&&pos.y>4576&&pos.y<4582);
  cerr<<"Mar "<<pos.x<<","<<pos.y<<" nado "<<pe.agua<<endl;
  assert(pe.agua>.95&&blocked(pos,.31)&&!blocked(pos,.31,true)&&!weapon);
  world(W,H,0);hud();capture(W,H,"/tmp/nado.png");
  for(int i=0;i<70;i++)update(.01,1,0,false,true);
  assert(speed>2.3);
  world(W,H,0);capture(W,H,"/tmp/nado-rapido.png");
  for(int i=0;i<120;i++)update(.01,0,0,false,false);
  assert(!speed&&pe.agua>.95);
  world(W,H,0);capture(W,H,"/tmp/boiar.png");
  camAngle=-PI/2;
  for(int i=0;i<2200&&pe.agua>0;i++){
   double antes=pe.agua;
   update(.01,1,0,false,true);
   assert(pe.agua<=antes&&antes-pe.agua<.002);
  }
  assert(!baia(pos)&&!pe.agua&&speed>5);
  cerr<<"Entrada, nado, flutuação e saída pela areia OK"<<endl;
  return 0;
 }
 if(argc==2&&string(argv[1])=="--foto-canais"){
  int saidas=0;
  for(const auto &c:canals)if(c.foz()){
   saidas++;
   assert(!muretas::colisao(c.b,.35));
   pos=c.b-c.f*min(12.,c.length*.75);camAngle=c.f.angle();
   world(W,H,0,true,2.3,.24);
   capture(W,H,("/tmp/foz-"+to_string(c.num)+".png").c_str());
   if(c.num==3){
    pos=c.a+c.f*14+c.r*4.6;camAngle=(c.a-pos).angle();
    world(W,H,0,true,1.7,.18);capture(W,H,"/tmp/travessia-3.png");
   }
  }
  int jardins=0;
  for(const auto &c:canals)if(c.jardim()){
   jardins++;
   P meio=(c.a+c.b)*.5;
   assert(!c.foz()&&canalCollision(meio+c.r*3.8,.1));
   pos=meio+c.r*6;camAngle=(meio-pos).angle();
   world(W,H,0,true,.93,.13);
   capture(W,H,("/tmp/mureta-jardim-"+to_string(c.num)+".png").c_str());
   pos=c.a-c.f*4;camAngle=c.f.angle();
   world(W,H,0,true,3.2,.22);
   capture(W,H,("/tmp/canal-jardim-"+to_string(c.num)+".png").c_str());
  }
  assert(jardins==6&&saidas==6&&glGetError()==GL_NO_ERROR);
  return 0;
 }
 if(argc==2&&string(argv[1])=="--foto-bandeiras"){
  using namespace bandeiras;
  plaza();assert(!blocked(pos,.35)&&!blocked(park,1.));
  assert(blocked(centro,.3)&&blocked(mundo(bonde),.3)&&blocked(mundo(mastro(13)),.3));
  assert(!blocked(mundo({-10,0}),.35)&&!blocked(mundo({0,12}),.35));
  for(P m:mastros)assert(passeioArco(m)&&blocked(mundo(m),.2));
  assert(mastro(13).y>mastro(0).y+8);
  assert(coqueiros.size()==40);
  for(auto &c:coqueiros)assert(blocked(c.p,.25));
  pos=centro+P{0,14};camAngle=-PI/2;
  world(W,H,0,true,108,95);capture(W,H,"/tmp/bandeiras-praia.png");
  pos=mundo({-3,52});camAngle=(centro-pos).angle();
  world(W,H,0,true,13,.23);capture(W,H,"/tmp/bandeiras-coqueiros.png");
  pos=mundo({0,4});camAngle=rumo-PI/2;
  world(W,H,0,true,47,105);capture(W,H,"/tmp/bandeiras-arco.png");
  pos=centro+P{0,3};camAngle=-PI/2;
  world(W,H,0,true,55,110);capture(W,H,"/tmp/bandeiras-alto.png");
  pos=mundo({-10,-8});camAngle=(mundo(bonde)-pos).angle();
  world(W,H,0,true,2.1);capture(W,H,"/tmp/bandeiras-bonde.png");
  pos=mundo({-13,-9});camAngle=(mundo({-2,4})-pos).angle();
  world(W,H,0,true,2.2);capture(W,H,"/tmp/bandeiras-rua.png");
  return glGetError()==GL_NO_ERROR?0:1;
 }
 if(argc==2&&string(argv[1])=="--foto-independencia"){
  pos=andradas+P{0,.75};camAngle=-PI/2;
  world(W,H,0,true,65,87);capture(W,H,"/tmp/independencia.png");
  pos=andradas+P{10,30};camAngle=(andradas-pos).angle();
  world(W,H,0,true,2.2,-.14);capture(W,H,"/tmp/independencia-rua.png");
  return 0;
 }
 if(argc==2&&string(argv[1])=="--foto-osm2world"){
  int aplicados=0;
  for(int i=2;i<=20;i++)for(int j=51;j<=70;j++)
   for(const auto &s:edificacoes::setor(i,j).houses)
    if(gonzaga_osm::buscar(s))aplicados++;
  cout<<"Gonzaga: "<<aplicados<<" de "<<gonzaga_osm::modelos.size()<<" modelos aplicados"<<endl;
  assert(aplicados>500 && size_t(aplicados)<=gonzaga_osm::modelos.size());
  pos={630,4100};camAngle=-1.45;
  world(W,H,0,true,74,.84);capture(W,H,"referencias/osm2world/Gonzaga.png");
  auto bairro=[&](P p,double angulo,string nome){
   pos=p;camAngle=angulo;
   world(W,H,0,true,80,.82);capture(W,H,"referencias/osm2world/"+nome+".png");
  };
  bairro({1560,4210},-1.3,"Boqueirao");
  bairro({3290,6040},-1.15,"Ponta-da-Praia");
  bairro({-4400,3600},-1.4,"Sao-Vicente");
  pos=andradas;camAngle=-1.78;
  world(W,H,0,true,41,.55);capture(W,H,"referencias/osm2world/Ana-Costa.png");
  pos={759,4035};camAngle=2.41;
  world(W,H,0,true,24,.21);capture(W,H,"referencias/osm2world/Losangos.png");
  return glGetError()==GL_NO_ERROR?0:1;
 }
 if(argc==2&&string(argv[1])=="--teste-fps"){
  reset();driving=false;park=pos-dir(angle)*12;assert(!emPrimeira());
  locate();until=0;
  for(int i=0;i<=armas::total;i++){
   chooseGun(i);assert(emPrimeira()==(i>0));
   until=0;world(W,H,0);hud();capture(W,H,"/tmp/fps-"+to_string(i)+".png");
  }
  return glGetError()==GL_NO_ERROR?0:1;
 }
 if(argc==2&&string(argv[1])=="--teste-policia"){
  reset();policia::definirEstrelas(3);
  for(int i=0;i<332;i++)update(.01,0,0,false,false);
  assert(policia::caso.nivel==3&&policia::caso.equipe[0].ativa);
  world(W,H,.58);hud();capture(W,H,"/tmp/santos-perseguicao.png");
  auto &busca=policia::caso;
  busca.ultimo=pos+dir(angle)*42;
  for(auto &u:busca.equipe)if(u.ativa)u.a=(u.p-pos).angle();
  busca.visao=0;traffic.clear();policia::atualizar(.05);
  assert(!busca.vista);
  world(W,H,.58);hud();capture(W,H,"/tmp/santos-busca.png");
  return glGetError()==GL_NO_ERROR?0:1;
 }
 if(argc==2&&string(argv[1])=="--referencias"){
  ifstream in("referencias/ana/cameras.txt");int id,n=0;double rumo;
  while(in>>id>>pos.x>>pos.y>>rumo){
   camAngle=angle=(rumo-90)*PI/180;world(W,H,0,true);
   capture(W,H,"/tmp/ana"+to_string(id)+".png");n++;
  }
  return n==15&&glGetError()==GL_NO_ERROR?0:1;
 }
 if(netTest)return probe(argv[2],argv[3],argv[4]);
 if(test){
  // Confirmar a expansão sob demanda e a colisão nos dois lados da origem.
  for(bool oeste:{false,true}){
   auto it=find_if(city.begin(),city.end(),[&](const auto &par){
    return (par.first.first<0)==oeste&&!par.second.contornos.empty();
   });
   assert(it!=city.end());
   auto [i,j]=it->first;
   auto &c=edificacoes::setor(i,j);
   assert(c.contornos.empty()&&!c.houses.empty());
   const auto &s=c.houses.back();
   P centro;
   for(P p:s.pts)centro=centro+p;
   centro=centro*(1./s.pts.size());
   assert(s.name=="regional"&&s.inside(centro)&&blocked(centro,.3));
  }
  if(!usarPng){
   assert(relevo::altura({1093,1013})>90&&relevo::altura({-1185,1550})>60);
   assert(relevo::altura({-1536,3232})>160&&relevo::altura({757,4110})==0);
   for(auto &c:canals)assert(relevo::altura(c.a)==0&&relevo::altura(c.b)==0);
   pos={-500,4360};camAngle=PI;world(W,H,0,true);capture(W,H,"/tmp/morros-santos.png");
   pos={-1185,1550};world(W,H,0);assert(glGetError()==GL_NO_ERROR);
  }
  reset();
  driving=false;assert(!emPrimeira());
  chooseGun(1);assert(emPrimeira());
  chooseGun(0);assert(!emPrimeira());
  reset();
  double antes=camAngle;
  olhar(100,50);assert(camAngle==antes&&!pe.inclinacao);
  driving=false;
  olhar(100,-50);
  assert(abs(remainder(camAngle-antes,2*PI)-.2)<1e-6&&angle==antes&&abs(pe.inclinacao-.1)<1e-6);
  definirSensibilidade(0);assert(sensibilidade==5);
  definirSensibilidade(200);assert(sensibilidade==150);
  definirSensibilidade(25);antes=camAngle;olhar(100,50);
  assert(abs(remainder(camAngle-antes,2*PI)-.1)<1e-6&&abs(pe.inclinacao-.05)<1e-6);
  definirSensibilidade(50);
  antes=camAngle;
  for(int i=0;i<10;i++){
   olhar(5,0);
   caminhar(.01,1,1,true);
  }
  assert(abs(remainder(camAngle-antes,2*PI)-.1)<1e-6);
  P frente=dir(camAngle);
  assert(caminhar(.1,1,0,false).dot(frente)>.3);
  assert(caminhar(.1,0,1,false).dot(frente.right())>.3);
  // Desarmado, o corpo vira para onde anda e a câmera fica. Armado, encara a mira.
  antes=camAngle;for(int i=0;i<80;i++)caminhar(.01,-1,0,false);
  assert(camAngle==antes&&abs(remainder(angle-camAngle-PI,2*PI))<.05);
  chooseGun(1);assert(angle==camAngle);for(int i=0;i<20;i++)caminhar(.01,-1,0,false);assert(angle==camAngle);
  chooseGun(0);
  showMap=true;antes=angle;olhar(100,0);assert(angle==antes);showMap=false;
  paused=true;olhar(-100,0);assert(angle==antes);paused=false;
  reset();
  cerr<<"Mouse, movimento relativo e pausa OK"<<endl;
  iniciarEntregador();locate();
  assert(pedalando&&!driving);
  assert(basePessoa({},true,-1)==0&&basePessoa({.69,0},false,0)==0);
  assert(basePessoa({1093,1013},false,-1)==relevo::altura({1093,1013}));
  world(W,H,0);hud();capture(W,H,"/tmp/entregador.png");
  world(W,H,1.22);capture(W,H,"/tmp/bike-lado.png");
  world(W,H,2.65);capture(W,H,"/tmp/bike-frente.png");
  P partida=pos;
  antes=angle;
  for(int i=0;i<55;i++){olhar(1,0);update(.01,1,0,false,false);}
  assert(abs(remainder(camAngle-antes,2*PI)-.11)<1e-6);
  assert(remainder(angle-antes,2*PI)>0&&bicicleta.guidao>0&&bicicleta.inclinacao>0);
  assert(abs(limiteGuidao(0)*180/PI-80)<.001);
  assert(limiteGuidao(10)<limiteGuidao(4));
  double rpm=bicicleta.cadencia,velAntes=speed;
  for(int i=0;i<30;i++)update(.01,0,0,false,false);
  assert(speed>0&&speed<velAntes&&bicicleta.cadencia<rpm*.1);
  assert((pos-partida).len()>.3);
  for(int i=0;i<30;i++)update(.01,0,0,true,false);
  assert(speed==0);
  usarTransporte();assert(!pedalando&&pertoDaBike());
  usarTransporte();assert(pedalando);
  celular.abrir(true);celular.atualizar(.3);
  assert(celular.aberto&&oferta);
  auto frotaAntesDaCena=fleet;auto sorteioAntesDaCena=randomStreet;
  P retirada=*oferta;
  world(W,H,0);hud();capture(W,H,"/tmp/celular.png");
  SDL_Event toque{};toque.type=SDL_MOUSEBUTTONDOWN;toque.button.button=SDL_BUTTON_LEFT;
  toque.button.x=550;toque.button.y=295;
  assert(celular.evento(toque,W/2,H/2));
  assert(!celular.aberto&&pedidoAtivo&&!comPedido&&(destinoPedido-retirada).len()<.01);
  celular.abrir();celular.acao();assert(celular.aberto&&!comPedido);
  assert((retirada-pontoMac).len()<.01&&!blocked(pontoMac,.4));
  assert(blocked(fachadaMac+frenteMac,.3));
  pos=destinoPedido;celular.acao();assert(!retiradaMac.ativa()&&!comPedido);
  celular.fechar();bicicleta.p=pos;bicicleta.f=frenteMac.right();angle=camAngle=bicicleta.f.angle();
  usarTransporte();assert(!pedalando);
  angle=camAngle=frenteMac.angle()-PI;until=0;locate();
  celular.fechar();celular.atualizar(.3);
  world(W,H,0);hud();capture(W,H,"/tmp/loja-mac.png");
  celular.abrir();celular.acao();assert(!celular.aberto&&retiradaMac.ativa()&&!comPedido);
  celular.atualizar(.3);
  for(int i=0;i<1475;i++){
   update(.01,1,1,false,false);
   if(i==535)assert(retiradaMac.fala()==1);
   if(i==850||i==1230){
    assert(retiradaMac.fala()==(i==850?2:3));
    world(W,H,0);hud();capture(W,H,i==850?"/tmp/bigmac.png":"/tmp/molho.png");
   }
   if(i==160||i==535){
    world(W,H,0);hud();capture(W,H,i==160?"/tmp/oi-margull.png":"/tmp/margull-pergunta.png");
   }
  }
  assert(retiradaMac.fala()==4);
  for(int cena:{0,1})for(double inicio:RetiradaMac::inicio[cena]){
   if(cena)inicio+=RetiradaMac::duracao[0];
   auto a=dialogo::audio.begin()+int(inicio*dialogo::taxa);
   assert(any_of(a,a+32000,[](Sint16 s){return abs(int(s))>200;}));
  }
  assert(!comPedido&&(pos-pontoMac).len()<.001);
  world(W,H,0);hud();capture(W,H,"/tmp/pacote-mac.png");
  for(int i=0;i<151;i++)update(.01,0,0,false,false);
  assert(!retiradaMac.ativa()&&comPedido&&pedidoAtivo&&(destinoPedido-pontoMac).len()>29);
  pos=destinoPedido;pedalando=true;atenderPedido();assert(!tempoEntrega&&comPedido);
  pedalando=false;pos=destinoPedido-P{3,0};atenderPedido();assert(!tempoEntrega&&comPedido);
  pos=destinoPedido-P{1.2,0};celular.abrir();celular.acao();celular.atualizar(.3);
  assert(!celular.aberto&&tempoEntrega&&pedidoAtivo&&entregas==0);
  update(.9,0,0,false,false);world(W,H,0);hud();capture(W,H,"/tmp/entrega-cliente.png");
  update(1.,0,0,false,false);assert(!pedidoAtivo&&!comPedido&&entregas==1);
  SDL_Event tecla{};tecla.type=SDL_KEYDOWN;tecla.key.keysym.sym=SDLK_TAB;
  assert(celular.evento(tecla,W,H)&&celular.aberto);
  celular.atualizar(.3);
  toque.button.x=1000;toque.button.y=200;
  assert(celular.evento(toque,W,H)&&showMap&&!celular.aberto);
  showMap=false;celular.evento(tecla,W,H);tecla.key.keysym.sym=SDLK_ESCAPE;
  assert(celular.evento(tecla,W,H)&&!celular.aberto&&!paused);
  celular.atualizar(.3);
  assert(proximaRetirada()&&(proximaRetirada().value()-pontoMac).len()<.01);
  pedalando=false;driving=false;pos=pontoMac;speed=0;aBordo=-1;
  pedidoAtivo=true;comPedido=false;destinoPedido=pontoMac;
  pos=pontoMac+frenteMac*3;atenderPedido();assert(!comPedido&&!emCena());
  pos=pontoMac;
  atenderPedido();assert(retiradaMac.ativa()&&retiradaMac.cena==1&&retiradaMac.margull());
  world(W,H,0);hud();capture(W,H,"/tmp/convite-margull.png");
  retiradaMac.tempo=RetiradaMac::duracao[1]-5.;
  animarRetirada(0);assert(retiradaMac.fala()==1&&!retiradaMac.margull());
  world(W,H,0);hud();capture(W,H,"/tmp/convite-atendente.png");
  for(int pagina=0;pagina<5;pagina++){
   const double tempos[]={1,5,9,14,19};
   retiradaMac.tempo=RetiradaMac::duracao[1]-tempos[pagina];
   animarRetirada(0);
   assert(retiradaMac.fala()==pagina);
   assert(retiradaMac.margull()==(pagina%2==0));
  }
  retiradaMac.tempo=RetiradaMac::duracao[1]-14.;
  world(W,H,0);hud();capture(W,H,"/tmp/convite-praca.png");
  animarRetirada(0);assert(retiradaMac.fala()==3&&!retiradaMac.margull());
  animarRetirada(retiradaMac.tempo);
  assert(!retiradaMac.ativa()&&comPedido&&(destinoPedido-pontoMac).len()>29);
  pedidoAtivo=comPedido=false;entregas=0;retiradaMac={};pe={};
  cerr<<"Celular, primeira entrega e convite animado do segundo pedido OK"<<endl;
  fleet=move(frotaAntesDaCena);randomStreet=sorteioAntesDaCena;
  temBicicleta=false;reset();iniciarTransito();
  cerr<<"Entregador e bicicleta OK"<<endl;
  assert(vagas.size()>=8);
  {
   auto originais=move(fleet);
   Bus teste;teste.number="Teste";
   P f=dir(angle),inicio=pos;
   teste.parts.push_back({{inicio,inicio+f*50},{0,50},{{4.85,"A"},{24.85,"B"}}});
   teste.start(0);fleet={teste};
   driving=false;park=inicio-f*15;pos=inicio+f*4.92+f.right()*3.3;
   assert(linhaAberta()<0);
   people.clear();refreshPeople=elapsed+100;
   people.push_back({pos+f, f,1,0,1.3,0,0,0,3,true});
   int anterior=selected;
   update(.01,0,0,false,false);
   assert(linhaAberta()==0);
   usarTransporte();assert(aBordo==0&&!driving);
   for(int i=0;i<360;i++)update(.01,1,1,false,false);
   assert(fleet[0].passageiros.size()==1&&fleet[0].wait==0);
   assert((pos-fleet[0].p).len()<.001);
   usarTransporte();assert(pediuParada);
   for(int i=0;i<1200&&aBordo>=0;i++)update(.01,0,0,false,false);
   assert(aBordo<0&&!pediuParada&&!overlaps(pos,fleet[0],.31));
   assert(fleet[0].paradas==2&&fleet[0].passageiros.empty());
   assert(people.size()==2&&!people.back().boarded&&people.back().look==3);
   fleet=move(originais);selected=anterior;people.clear();refreshPeople=elapsed=0;
   iniciarTransito();reset();
   cerr<<"Embarque, viagem e desembarque do jogador e do bot OK"<<endl;
  }
  assert(!ciclistas.empty());
  auto &bike=ciclistas.front();
  P inicio=bike.p;moverBicicletas(.1);
  assert((bike.p-inicio).len()>.1);
  people.push_back({bike.p,bike.f,5,0,1,0,0,0,1});
  impactoPessoas(bike.p,0,1);
  assert(!people.back().fallen&&!bike.queda);
  impactoPessoas(bike.p,0,-10);
  assert(people.back().fallen&&bike.queda);
  assert(people.back().impulso.velocidade.x<0&&bike.impulso.velocidade.x<0);
  auto lento=lancar(pos,pos,0,5),rapido=lancar(pos,pos,0,26);
  assert(rapido.velocidade.x>lento.velocidade.x&&rapido.vz>lento.vz);
  assert(gravidadeImpacto(5)==Errou&&gravidadeImpacto(26)==Decapitado);
  P queda=pos;rapido.avancar(queda,.1);assert(rapido.z>0);
  rapido.avancar(queda,4);assert(!rapido.z&&!rapido.velocidade.len());
  people.clear();iniciarBicicletas();
  assert(!motosRua.empty()&&!motosEletricas.empty());
  {
   auto &mr=motosRua.front();
   auto &me=motosEletricas.front();
   P iniMr=mr.p,iniMe=me.p;
   assert(abs(me.vel)>6.5);
   moverMotos(.1,{},true);
   assert((mr.p-iniMr).len()>.1&&(me.p-iniMe).len()>.1);
   impactoPessoas(mr.p,0,1);
   assert(!mr.queda);
   impactoPessoas(mr.p,0,-10);
   assert(mr.queda>0&&mr.impulso.velocidade.x<0);
   impactoPessoas(me.p,0,1);
   assert(!me.queda);
   impactoPessoas(me.p,0,-10);
   assert(me.queda>0&&me.impulso.velocidade.x<0);
   iniciarMotos();
   impactos.clear();
   // Capturas visuais de motociclista convencional e moto elétrica na ciclovia.
   {
    bool driveAnt=driving,pedAnt=pedalando,bikeAnt=temBicicleta;
    P parkAnt=park;double paAnt=parkAngle;
    driving=false;pedalando=true;temBicicleta=false;pe={};pe.inclinacao=-.12;
    park=motosRua.front().p+P{50,50};
    {
     auto &mFoto=motosRua.front();
     pos=mFoto.p;angle=camAngle=mFoto.f.angle();
     world(W,H,2.15);
     capture(W,H,"/tmp/moto-rua.png");
    }
    {
     auto &eFoto=motosEletricas.front();
     pos=eFoto.p;angle=camAngle=eFoto.f.angle();
     world(W,H,2.15);
     capture(W,H,"/tmp/moto-eletrica.png");
    }
    driving=driveAnt;pedalando=pedAnt;temBicicleta=bikeAnt;
    park=parkAnt;parkAngle=paAnt;pe={};
   }
   iniciarMotos();
   reset();
  }
  cerr<<"Motociclistas e motos elétricas na ciclovia OK"<<endl;
  {
   // Teste de roubo e pilotagem: bicicleta, moto elétrica e moto convencional.
   people.clear();impactos.clear();temBicicleta=false;limparMontarias();
   driving=false;pedalando=false;observing=false;aBordo=-1;
   auto concluirTomada=[](){
    usarTransporte();
    assert(tomada.ativa&&!pedalando);
    animarTomada(.46);
    assert(tomada.ativa&&!pedalando&&pe.pose.braco[0]<-30);
    if(tomada.piloto){
     world(W,H,1.1);capture(W,H,"/tmp/tomada-"+to_string(estiloMontaria.tipo)+".png");
    }
    animarTomada(.57);
    assert(!emCena()&&pedalando);
   };
   // 1. Roubo de bicicleta NPC.
   size_t nBikesAntes=ciclistas.size();
   P bikeAlvo=ciclistas.front().p;
   park=bikeAlvo+P{30,30};
   pos=bikeAlvo+dir(ciclistas.front().f.angle()).right()*1.1;
   assert(acaoMontariaPerto()==4);
   concluirTomada();
   assert(ciclistas.size()==nBikesAntes-1);
   assert(pedalando&&temBicicleta&&estiloMontaria.tipo==MontariaBike);
   assert(!people.empty()&&people.back().panic>0);
   for(int i=0;i<60;i++)update(.01,1,0,false,false);
   assert(speed>1.5);
   speed=0;alternarBike();
   assert(!pedalando);

   // 2. Roubo de moto elétrica NPC (deixa a bike estacionada).
   size_t nElAntes=motosEletricas.size();
   P elAlvo=motosEletricas.front().p;
   park=elAlvo+P{30,30};
   pos=elAlvo+dir(motosEletricas.front().f.angle()).right()*1.2;
   assert(acaoMontariaPerto()==5);
   concluirTomada();
   assert(motosEletricas.size()==nElAntes-1);
   assert(montariasParadas.size()==1&&montariasParadas.front().estilo.tipo==MontariaBike);
   assert(pedalando&&temBicicleta&&estiloMontaria.tipo==MontariaEletrica);
   for(int i=0;i<220;i++)pedalar(.01,1,0,false,true);
   assert(speed>11.0);
   // Captura visual da Margull na moto elétrica roubada.
   world(W,H,2.15);capture(W,H,"/tmp/roubo-eletrica.png");
   speed=0;alternarBike();
   assert(!pedalando);

   // 3. Moto rápida não pode ser roubada; lenta pode.
   auto &mRua=motosRua.front();
   mRua.queda=0;mRua.v=14.0;
   park=mRua.p+P{30,30};
   pos=mRua.p+mRua.f.right()*1.2;
   assert(acaoMontariaPerto()==0);
   mRua.v=3.0;
   assert(acaoMontariaPerto()==6);
   size_t nRuaAntes=motosRua.size();
   concluirTomada();
   assert(motosRua.size()==nRuaAntes-1);
   assert(montariasParadas.size()==2&&montariasParadas.back().estilo.tipo==MontariaEletrica);
   assert(pedalando&&temBicicleta&&estiloMontaria.tipo==MontariaMoto);
   for(int i=0;i<280;i++)pedalar(.01,1,0,false,true);
   assert(speed>20.0);
   // Captura visual da Margull na moto convencional roubada.
   world(W,H,2.15);capture(W,H,"/tmp/roubo-moto.png");
   speed=0;alternarBike();
   assert(!pedalando);

   // 4. Roubo de moto caída mantém piloto caído em people.
   auto &mCaida=motosRua.front();
   mCaida.queda=5.0;mCaida.corpo=mCaida.p+P{2,0};mCaida.semCabeca=false;
   park=mCaida.p+P{30,30};
   pos=mCaida.p+P{.8,0};
   size_t nPeopleAntes=people.size();
   assert(acaoMontariaPerto()==6);
   concluirTomada();
   assert(people.size()==nPeopleAntes+1&&people.back().fallen>0);
   speed=0;alternarBike();
   assert(!pedalando);

   // 5. Remontar veículo estacionado (troca com o atual).
   auto paradaBike=montariasParadas.front();
   park=paradaBike.estado.p+P{30,30};
   pos=paradaBike.estado.p+P{.7,0};
   assert(acaoMontariaPerto()==1);
   usarTransporte();
   assert(pedalando&&estiloMontaria.tipo==MontariaBike);

   temBicicleta=false;limparMontarias();people.clear();impactos.clear();
   iniciarBicicletas();iniciarMotos();reset();
  }
  auto frotaRe=fleet;auto vagasRe=vagas;
  for(auto tipo:{MontariaBike,MontariaEletrica,MontariaMoto}){
   reset();driving=false;pedalando=temBicicleta=true;estiloMontaria.tipo=tipo;
   park=pos+dir(angle)*20;traffic.clear();fleet.clear();vagas.clear();
   P inicio=pos;speed=1;
   for(int j=0;j<100;j++)pedalar(.01,-1,0,false,false);
   assert(speed<-1.5&&(pos-inicio).dot(dir(angle))<-.5);
   alternarBike();assert(pedalando);
   for(int j=0;j<50;j++)pedalar(.01,-1,0,true,false);
   assert(speed==0);
  }
  fleet=frotaRe;vagas=vagasRe;
  cerr<<"Ré e freio nas três montarias OK"<<endl;
  cerr<<"Roubo de bicicletas, motos elétricas e motos OK"<<endl;
  reset();driving=false;park=pos+dir(angle)*12;
  P alvo=pos;pos=alvo+dir(angle).right()*1.86;
  traffic={{alvo,angle,0x1d86ae,8,0}};
  assert(carroOcupado()<0);
  traffic.front().v=0;
  auto total=vagas.size();
  acionarPorta();
  assert(porta.tempo&&condutores[0].removido&&traffic.empty());
  assert(vagas.size()==total+1&&people.back().panic>0);
  animarPorta(.84);assert(driving&&modelo==0x1d86ae);
  people.clear();iniciarTransito();
  cerr<<"Impacto, ciclistas e tomada de veículo OK"<<endl;
  plaza();auto alvoVaga=vagas.front();pos=alvoVaga.p-dir(alvoVaga.a).right()*1.86;
  assert(vagaPerto()==0);acionarPorta();
  for(int i=0;i<90;i++)update(.01,0,0,false,false);
  assert(driving&&modelo==alvoVaga.tipo);iniciarTransito();
  visitarAna();assert(!blocked(pos,1)&&blocked(andradas,1));reset();
  update(.01,0,0,false,false);
  world(W,H,0);hud();capture(W,H,"/tmp/santos3d.png");
  acionarPorta();for(int i=0;i<90;i++)update(.01,0,0,false,false);assert(!driving&&!porta.tempo);
  saltar();for(int i=0;i<35;i++)update(.01,0,0,false,false);
  assert(pe.z>.8);world(W,H,0);capture(W,H,"/tmp/salto.png");
  for(int i=0;i<65;i++)update(.01,0,0,false,false);
  assert(pe.z==0);pe.baixo=true;for(int i=0;i<20;i++)update(.01,0,0,false,false);
  assert(pe.agachar>.99);world(W,H,0);capture(W,H,"/tmp/agachado.png");
  pe.baixo=false;for(int i=0;i<20;i++)update(.01,0,0,false,false);
  world(W,H,0);hud();capture(W,H,"/tmp/pe3d.png");
  acionarPorta();for(int i=0;i<40;i++)update(.01,0,0,false,false);
  world(W,H,0);capture(W,H,"/tmp/porta.png");
  for(int i=0;i<50;i++)update(.01,0,0,false,false);
  assert(driving&&!porta.tempo);reset();
  double nearest=1e6;
  for(int i=0;i<800;i++){
   update(.01,1,0,false,false);
   nearest=min(nearest,(pos-fleet[selected].p).len());
   assert(!overlaps(pos,fleet[selected],1.2));
  }
  cerr<<"velocidade "<<speed<<" pos "<<pos.x<<","<<pos.y<<"\n";
  cerr<<"Menor distância da linha 005: "<<nearest<<endl;assert(nearest<8);
  vector<Bus> saved;swap(saved,fleet);reset();
  for(int i=0;i<800;i++)update(.01,1,0,false,false);
  assert(speed>0);swap(saved,fleet);
  reset();
  for(int i=798;i<4220;i++){
   pos=along(i,angle);pos=pos+dir(angle).right()*2.4;
   assert(!blocked(pos,1));update(.01,0,0,false,false);
  }
  cerr<<"Percurso da orla livre."<<endl;
  visitarCine();assert(!blocked(pos,.36)&&blocked(cine::centro,.36));
  assert(!blocked(cine::local(0,6.35),.32)&&blocked(cine::local(5.65,-2),.25));
  world(W,H,0);hud();capture(W,H,"/tmp/cine-jogo.png");
  for(int i=0;i<5;i++){
   pos=cine::centro+dir(cine::frente.angle()+i*(i==4?.16:PI/2))*(i==3?10.7:16);
   camAngle=(cine::centro-pos).angle();
   world(W,H,0,true,i==3?3.93:3.64);capture(W,H,"/tmp/cine"+to_string(i)+".png");
  }
  pos=cine::local(-3.18,7.50);camAngle=(cine::local(-3.18,0)-pos).angle();
  world(W,H,0,true,2.04);capture(W,H,"/tmp/cine-cartaz.png");
  visitarMuseuPesca();
  assert(!blocked(pos,.36)&&blocked(museu_pesca::centro,.36)&&blocked(museu_pesca::anexoCentro,.36));
  // Frente (livre das árvores), isométrica elevada, traseira (mostrando anexo em T) e lateral.
  for(int y=10;y<=32;y++)assert(!blocked(museu_pesca::local(0,y),.36));
  pos=museu_pesca::local(17,54);camAngle=(museu_pesca::local(0,13)-pos).angle();
  world(W,H,0,true,19,.34);capture(W,H,"/tmp/museu-jardim.png");
  pos=museu_pesca::local(0,26);camAngle=(museu_pesca::centro-pos).angle();
  world(W,H,0,true,4.0);capture(W,H,"/tmp/museu-frente.png");
  pos=museu_pesca::local(44,38);camAngle=(museu_pesca::local(0,-6)-pos).angle();
  world(W,H,0,true,24);capture(W,H,"/tmp/museu-iso.png");
  pos=museu_pesca::local(-16,-34);camAngle=(museu_pesca::local(1,-12)-pos).angle();
  world(W,H,0,true,16);capture(W,H,"/tmp/museu-tras.png");
  pos=museu_pesca::local(-46,-12);camAngle=(museu_pesca::local(0,-8)-pos).angle();
  world(W,H,0,true,15);capture(W,H,"/tmp/museu-lado.png");
  for(auto &item:city)for(auto &tree:item.second.trees)assert(arvoresFixas.count({tree.pts[0].x,tree.pts[0].y})||!arvoreSobreMarco(tree.pts[0]));
  // Lugares abertos: do ponto de visita se chega a pé, em passos de meio metro, a cada destino.
  const map<string,vector<P>> passeios={{"luiz-la-scala",{{1.2,2.5}}},
   {"antigo-engenho-dos-erasmos",{{10,6}}},{"casa-martim-afonso",{{16,-2.5}}},{"chorinho-no-aquario",{{2.5,-1.5}}},
   {"complexo-esportivo-e-recreativo-reboucas",{{0,-20},{19,-107}}},{"ilha-diana",{{1,14},{-20,-2}}},
   {"lagoa-da-saudade",{{-9.5,18},{24,8},{-44,10}}},{"museu-de-veiculos-memorial-necropole-ecumenica",{{14,14}}},
   {"praca-da-biquinha-de-anchieta",{{-5,5.5}}},{"praca-do-sesc-santos",{{14,-18}}},{"praca-palmares",{{-14,23.5}}},
   {"quilombo-jose-theodoro-dos-santos-pereira",{{3,44}}},{"marco-oficial-do-quilombo-do-jabaquara",{{2,-3},{15,-6.5},{-9.6,14}}},{"morro-da-asa-delta-morro-do-voturua",{{4,14},{12,-8},{-14,4},{19.5,-12}}},
   {"praca-olimpio-de-lima",{{-20,-3},{0,0},{5,-.6},{14,0},{-14,5},{20,-4}}},
   {"ume-dos-andradas-l-bercario-maternal-jardim-e",{{2.6,21.5},{-14.7,18},{-14.5,-20},{-40.4,-20},{7.2,-43}}},
   {"e-e-prof-primo-ferreira",{{-9,8},{2,-20},{-20,-40}}},{"colegio-lamec",{{0,2.6},{6,4}}},{"policlinica-jabaquara",{{-1,2},{-1,-3.4},{5.5,-3.4},{11.3,4}}},{"codevida",{{-5.8,3},{0,8},{25,9}}},{"equoterapia",{{0,0},{-16.6,0},{17.5,6.5}}},{"ambesp-nelson-teixeira",{{-1.6,13},{-8.7,8},{-10.5,-10}}},{"policlinica-estuario",{{-1.2,2},{-1,-3.6}}},{"policlinica-sao-bento",{{-.5,2},{0,-2.6}}},{"policlinica-monte-serrat",{{-3.2,1},{-3.2,-1.4},{2.4,-1.4}}},{"policlinica-nova-cintra",{{0,.4},{-9,2}}},{"instituto-da-mulher-e-gestante",{{-.8,3},{-.8,-.6}}},{"policlinica-embare",{{-2.2,14},{0,8.6}}},{"policlinica-gonzaga",{{5.4,-9},{0,-16}}},{"ume-paulo-gomes-barbosa",{{8,19.6},{-10,-5},{12,-20},{-24,-12}}},{"expedicionarios-santistas",{{-4,28}}},{"escola-verde-canal-6",{{2.5,9},{1.6,-1.4},{1.5,-23}}},
   {"ume-doutor-porchat-assis",{{-3.9f,-12}}},{"sesc-santos",{{-52,56}}},{"vila-sapo",{{8,20}}},{"trabulsi",{{0,0}}},{"clube-do-choro",{{0,0}}},{"burakos-bar",{{0,0}}},{"tenda-de-umbanda-pai-benedito-das-almas",{{0,0}}},
   {"pinacoteca-benedicto-calixto",{{-12.4,5.6},{4.5,11},{12.2,-3}}},{"posto-2-escola-radical",{{0,-9},{0,20}}},{"relogio-de-sol",{{0,0},{0,5}}}};
  auto chega=[](P de,P ate){
   set<pair<int,int>> visto{{0,0}};deque<pair<int,int>> fila{{0,0}};
   while(!fila.empty()){
    auto [a,b]=fila.front();fila.pop_front();P q=de+P{a*.5,b*.5};if((q-ate).len()<1)return true;
    for(auto [x,y]:{pair{1,0},pair{-1,0},pair{0,1},pair{0,-1}}){pair<int,int> n{a+x,b+y};if(abs(n.first)<400&&abs(n.second)<400&&!visto.count(n)&&!blocked(de+P{n.first*.5,n.second*.5},.36)){visto.insert(n);fila.push_back(n);}}
   }
   return false;
  };
  for(int i=0;i<marcos::total();i++){
   visitarMarco(i);
   if(blocked(pos,.36))cerr<<"Chegada bloqueada: "<<marcos::slug(i)<<endl;
   assert(!blocked(pos,.36));
   if(marcos::slug(i)=="deck-do-pescador"){
    auto ponto=[&](double x,double y){return marcos::localDe(i,{x,y});};
    for(int k=-76;k<=24;k++)assert(!blocked(ponto(0,k*.5),.36));
    for(int s:{-1,1}){
     assert(!blocked(ponto(s*12,9),.36));
     assert(blocked(ponto(s*3,0),.36)&&blocked(ponto(s*5,0),.36));
    }
    assert(blocked(ponto(0,13),.36)&&blocked(ponto(0,15),.36));
   }else if(marcos::slug(i)=="memorial-dos-500-anos"){
    for(int k=-26;k<=28;k++){
     P q=marcos::localDe(i,{0,k*.5});
     assert(!blocked(q,.36)&&abs(relevo::altura(q)-relevo::altura(marcos::centroMarco(i)))<2);
    }
    pos=marcos::localDe(i,{0,11.6});camAngle=(marcos::centroMarco(i)-pos).angle();
    world(W,H,0,true,1.75);capture(W,H,"/tmp/memorial-entrada.png");
    assert(blocked(marcos::localDe(i,{0,-14.32}),.36));
    assert(blocked(marcos::localDe(i,{5.3,0}),.36));
   }else if(marcos::slug(i)=="monumento-maes-de-maio"){
    for(int k=0;k<=12;k++)assert(!blocked(marcos::localDe(i,{0,k*.5}),.36));
    assert(blocked(marcos::localDe(i,{0,-2.85}),.36));
   }else if(marcos::slug(i)=="ponte-dos-praticos"){
    // Da calçada pelo corredor central até o píer, e dali às duas pontas.
    for(int k=-64;k<=22;k++)assert(!blocked(marcos::localDe(i,{0,k*.5}),.36));
    for(int x=-25;x<=25;x++)assert(!blocked(marcos::localDe(i,{double(x),11}),.36));
   }else if(marcos::slug(i)=="fortaleza-da-barra-grande"){
    // Volta a pé pela frente das muralhas.
    for(int x=-40;x<=16;x++)assert(!blocked(marcos::localDe(i,{double(x),47.5}),.36));
    for(int y=-8;y<=47;y++)assert(!blocked(marcos::localDe(i,{-40,double(y)}),.36));
    assert(blocked(marcos::centroMarco(i),.36)&&blocked(marcos::localDe(i,{-10,40}),.36)&&blocked(marcos::localDe(i,{-10,60}),.36));
   }else if(marcos::slug(i)=="cemiterio-do-paqueta"){
    // Da rua à capela pela folha aberta do portão.
    for(int k=18;k<=204;k++)assert(!blocked(marcos::localDe(i,{.85,k*.5}),.36));
    assert(blocked(marcos::centroMarco(i),.36)&&blocked(marcos::localDe(i,{-.8,95}),.36));
   }else if(auto passeio=passeios.find(marcos::slug(i));passeio!=passeios.end()){
    for(P q:passeio->second)if(!chega(pos,marcos::localDe(i,q))){cerr<<"Sem caminho em "<<passeio->first<<" até "<<q.x<<","<<q.y<<endl;assert(false);}
    // O bowl fica mesmo abaixo da rua.
    if(double fundo=9;passeio->first=="praca-palmares"){for(int x=-28;x<30;x++)for(int y=10;y<36;y++)if(double z;pistas::cota(marcos::localDe(i,{double(x),double(y)}),z))fundo=min(fundo,z);assert(fundo<-1);}
   }else if(!blocked(marcos::centroMarco(i),.36)){cerr<<"Centro livre em "<<marcos::slug(i)<<endl;assert(false);}
   if(marcos::slug(i)=="estatua-de-iemanja-rainha-do-mar"){
    pos=marcos::localDe(i,{.6,2.35});camAngle=(marcos::centroMarco(i)-pos).angle();
    world(W,H,0,true,2.56);capture(W,H,"/tmp/iemanja-detalhe.png");
   }
   if(marcos::slug(i)=="maclixo-praia"){
    auto local=[&](double x,double y){return marcos::localDe(i,{x,y});};
    assert(blocked(local(3.15,26),.36)&&!blocked(local(3.15,29.5),.36));
    for(int y=16;y<=32;y++)assert(!blocked(local(-2,y),.36));
    pos=local(3.15,34);camAngle=(local(3.15,26)-pos).angle();
    world(W,H,0,true,1.88);capture(W,H,"/tmp/mac-praia-quiosque.png");
   }
   if(marcos::slug(i)=="fonte-do-sapo"){
    assert(marcos::sapo::bicos.size()==128);
    assert(blocked(marcos::localDe(i,{17,0}),.36));
    assert(!blocked(marcos::localDe(i,{17,8}),.36));
    pos=marcos::localDe(i,{1.6,4.2});camAngle=(marcos::centroMarco(i)-pos).angle();
    world(W,H,0,true,2.15,.08);capture(W,H,"/tmp/fonte-esculturas.png");
   }
   double hf=4,hi=22;
   marcos::posicoesFoto(i,false,pos,camAngle,hf);
   world(W,H,0,true,hf);capture(W,H,"/tmp/marco-"+marcos::slug(i)+"-frente.png");
   marcos::posicoesFoto(i,true,pos,camAngle,hi);
   world(W,H,0,true,hi,.8*hi/(pos-marcos::centroMarco(i)).len());capture(W,H,"/tmp/marco-"+marcos::slug(i)+"-iso.png");
  }
  assert(glGetError()==GL_NO_ERROR);
  visitGonzaga();assert(area=="Gonzaga"&&!blocked(pos,1));world(W,H,0);capture(W,H,"/tmp/gonzaga.png");
  plaza();
  world(W,H,0);capture(W,H,"/tmp/praca3d.png");
  reset();world(W,H,1.15);capture(W,H,"/tmp/jardim3d.png");
  gardens();
  world(W,H,0);capture(W,H,"/tmp/copas3d.png");
  if(!usarPng)assert(!gramado::setores.empty()&&gramado::tufos.size()<=25);
  assert(muretas::colisao({3224.5,6254},.32)&&!muretas::colisao({3230,6254},.32));
  assert(!muretas::colisao({3801.52,6724.72},.42)&&!muretas::colisao({4203.54,6532.85},.42));
  assert(calcada::naOrla({-878,4127})&&calcada::naOrla({1021,4405}));
  assert(calcada::naOrla({2750,5480})&&calcada::naOrla({3409,6616}));
  assert(!calcada::naOrla({757,4110})&&!calcada::naOrla({1617,643}));
  auto fotoPiso=[&](P p,double ang,const string &nome){
   pos=p;camAngle=ang;world(W,H,0,true,1.65,.58);
   capture(W,H,"/tmp/calcada-"+nome+".png");
  };
  fotoPiso({893,4347},.31,"gonzaga");
  fotoPiso({1192,4449},.25,"boqueirao");
  fotoPiso({-596,4117},.07,"jose-menino");
  fotoPiso({3440,6636},.58,"ponta");
  pos={3251.2,6359};camAngle=2.57;world(W,H,0,true);capture(W,H,"/tmp/mureta-ponta.png");
  pos={-986,4412};camAngle=PI/2;world(W,H,0,true);capture(W,H,"/tmp/mureta-arte.png");
  int stencilBits=0;glGetIntegerv(GL_STENCIL_BITS,&stencilBits);assert(stencilBits>0);
  for(int i=0;i<7;i++){
   observing=false;visitCanal(i);assert(observing&&nearestCanal(pos)&&!blocked(pos,.31));
   assert(canalCollision(closest(pos,nearestCanal(pos)->a,nearestCanal(pos)->b),.31));
   if(i==0||i==1){
    world(W,H,0);capture(W,H,i?"/tmp/canal6.png":"/tmp/canal3.png");
    if(!i){hud();capture(W,H,"/tmp/canal-hud.png");canalView=1;world(W,H,0);capture(W,H,"/tmp/perspectiva.png");
     canalView=2;world(W,H,0);capture(W,H,"/tmp/peixes.png");canalView=0;elapsed+=1;world(W,H,0);capture(W,H,"/tmp/tilapias2.png");}
    observing=false;world(W,H,0);capture(W,H,i?"/tmp/borda6.png":"/tmp/borda3.png");
   }
  }
  cerr<<"Margens e colisões verificadas nos sete canais."<<endl;
  assert(fleet.size()==80);
  reset();refreshPeople=0;populate();assert(!people.empty());visitBus();locate();populate();
  world(W,H,0);hud();capture(W,H,"/tmp/bus.png");
  reset();toggle();assert(!emPrimeira());chooseGun(1);assert(emPrimeira());populate();
  world(W,H,0);hud();capture(W,H,"/tmp/gun.png");
  shoot();assert(roundsLeft[1]==11);reloadGun();updateStreet(1.21);assert(roundsLeft[1]==12);
  people.clear();Walker dummy{};dummy.p=miraAtual().ponto(5);dummy.f=dir(angle);people.push_back(dummy);
  pe.inclinacao=-.06;
  chooseGun(2);shoot();assert(!people[0].fallen&&people[0].vida==83&&roundsLeft[2]==29);
  for(int i=2;i<=6;i++){cooldown=0;shoot();assert((people[0].fallen>0)==(i==6));}
  people[0]=dummy;chooseGun(1);
  for(int i=1;i<=3;i++){cooldown=0;shoot();assert((people[0].fallen>0)==(i==3));}
  people[0]=dummy;pe.inclinacao=.4;cooldown=0;shoot();assert(people[0].vida==100);
  pe.inclinacao=0;cooldown=0;shoot();assert(people[0].fallen>0);
  chooseGun(0);assert(!emPrimeira());
  int count=0;
  for(auto &b:fleet){
   assert(!b.parts.empty());
   for(auto &l:b.parts){
    assert(l.length()>0);
    for(size_t j=1;j<l.path.size();j++)assert((l.path[j]-l.path[j-1]).len()<19.1);
    count+=l.stops.size();
   }
  }
  Bus trial=fleet[selected];trial.start(0);for(int i=0;i<60000&&trial.wait<=0;i++)trial.advance(.05,false);
  assert(trial.wait>0&&trial.velocity==0);
  cerr<<fleet.size()<<" sentidos ativos, "<<count<<" paradas. Disparos e recarga verificados."<<endl;
  teleport(terreno::centroMapaX,terreno::centroMapaY);assert(pos.x<0&&!blocked(pos,1));
  assert(any_of(city.begin(),city.end(),[](const auto &c){return c.first.first<0&&!c.second.houses.empty();}));showMap=true;
  world(W,H,0);hud();capture(W,H,"/tmp/map3d.png");assert(glGetError()==GL_NO_ERROR);return 0;
 }
 if(!navegador){carregarMouse();iniciarEntregador();locate();celular.abrir(true);}
 if(!navegador)controle::ligar();
 if((argc==1||(argc==2&&string(argv[1])=="--teste-menu"))&&!abertura::abrir(win,argc==2)){
  disconnectRoom("");SDL_Quit();return 0;
 }
 if(!navegador&&SDL_InitSubSystem(SDL_INIT_AUDIO)==0){
  ambiente::preparar();efeitos::preparar();
  SDL_AudioSpec spec{};spec.freq=48000;spec.format=AUDIO_F32SYS;spec.channels=1;spec.samples=1024;spec.callback=sound;
  if(!SDL_OpenAudio(&spec,nullptr))SDL_PauseAudio(0);
 }
 if(navegador||(argc==5&&string(argv[1])=="--entrar")){
  serverIP=argv[2];roomPin=argv[3];nick=argv[4];showNetwork(true);connectRoom(false);
 }
 bool quit=false,full=false;double refresh=0,orbit=0;desempenho::Relogio cronometro;
 while(!quit){
  int w,h;SDL_GetWindowSize(win,&w,&h);SDL_Event e;
  if(navegador&&!web.ler())break;
  while(SDL_PollEvent(&e)){
   controle::traduzir(e);
   if(e.type==SDL_QUIT)quit=true;
   if((emCena()||interior)&&e.type==SDL_KEYDOWN&&e.key.keysym.sym==SDLK_F2)continue;
   if(netEvent(e))continue;
   if(!myHP)continue;
   if(e.type==SDL_WINDOWEVENT&&e.window.event==SDL_WINDOWEVENT_FOCUS_LOST&&!showMap)paused=true;
   if(emCena()){
    if(retiradaMac.ativa()&&e.type==SDL_KEYDOWN&&!e.key.repeat&&!paused&&e.key.keysym.sym==SDLK_SPACE)animarRetirada(retiradaMac.tempo);
    if(e.type!=SDL_KEYDOWN||(e.key.keysym.sym!=SDLK_ESCAPE&&e.key.keysym.sym!=SDLK_v&&!(paused&&e.key.keysym.sym==SDLK_q)))continue;
   }
   if(interior&&e.type==SDL_KEYDOWN&&!paused&&e.key.keysym.sym!=SDLK_ESCAPE&&e.key.keysym.sym!=SDLK_RETURN&&e.key.keysym.sym!=SDLK_v&&e.key.keysym.sym!=SDLK_l)continue;
   if(celular.evento(e,w,h))continue;
   if(e.type==SDL_MOUSEBUTTONDOWN&&e.button.button==SDL_BUTTON_LEFT)celular.clique=false;
   if(!interior&&e.type==SDL_MOUSEBUTTONDOWN&&e.button.button==SDL_BUTTON_LEFT&&!celular.aberto&&!celular.clique)luta::iniciar(false);
   if(e.type==SDL_MOUSEBUTTONDOWN&&e.button.button==SDL_BUTTON_LEFT&&!showMap&&!paused&&armed()){trigger=true;shoot();}
   if(e.type==SDL_MOUSEBUTTONUP&&e.button.button==SDL_BUTTON_LEFT)trigger=false;
   if(e.type==SDL_MOUSEMOTION&&!netMenu&&
      (SDL_GetRelativeMouseMode()||(e.motion.state&SDL_BUTTON_RMASK)))
    {if(camera::embarcado())camera::girarMouse(e.motion.xrel);else olhar(e.motion.xrel,e.motion.yrel);}
   if(e.type==SDL_KEYDOWN&&!e.key.repeat)switch(e.key.keysym.sym){
    case SDLK_ESCAPE:if(showMap)showMap=false;else paused=!paused;break;
    case SDLK_MINUS:case SDLK_KP_MINUS:ajustarMouse(-5);break;
    case SDLK_EQUALS:case SDLK_PLUS:case SDLK_KP_PLUS:ajustarMouse(5);break;
    case SDLK_4:alternarSirene();break;
    case SDLK_5:case SDLK_6:luta::iniciar(e.key.keysym.sym==SDLK_6);break;
    case SDLK_l:if(!paused&&!showMap){if(interior){if(interior==1)carteira::lanchar();}else atenderPedido();}break;
    case SDLK_q:if(paused)quit=true;break;
    case SDLK_b:if(showMap)selected=(selected+2)%fleet.size();break;
    case SDLK_n:if(showMap)selected^=1;break;
    case SDLK_7:if(!paused&&!showMap)chooseGun((weapon+1)%(armas::total+1));break;
    case SDLK_0:case SDLK_1:case SDLK_2:if(!paused&&!showMap)chooseGun(e.key.keysym.sym-SDLK_0);break;
    case SDLK_x:if(!paused&&!showMap)reloadGun();break;
    case SDLK_RETURN:if(!paused&&!showMap)cidade::interagir();break;
    case SDLK_SPACE:if(!paused&&!showMap)saltar();break;
    case SDLK_u:if(driving&&ativo&&abs(dinamica.rolagem)>1&&abs(speed)<2)zerarVeiculo();break;
    case SDLK_m:if(!paused)showMap=!showMap;break;
    case SDLK_h:hideHUD=!hideHUD;break;
    case SDLK_f:if(aBordo>=0||pedalando||paused||showMap)break;if(!driving&&!leito(pos)&&nearestCanal(pos)){weapon=0;observing=!observing;}break;
    case SDLK_r:if(paused){recomecar();paused=showMap=false;locate();}else if(!showMap)reloadGun();break;
    case SDLK_v:muted=!muted;tell(muted?"Som desligado":"Som ligado");break;
    case SDLK_c:alternarCamera();break;
    case SDLK_F8:if(!paused&&!showMap&&!emCena()&&!policia::caso.nivel)vlt::visitar();break;
    case SDLK_F11:full=!full;SDL_SetWindowFullscreen(win,full?SDL_WINDOW_FULLSCREEN_DESKTOP:0);break;
   }
  }
  auto key=navegador?web.teclas:SDL_GetKeyboardState(nullptr);
  buzina::apertada=key[SDL_SCANCODE_G]&&!celular.aberto;
  double dt=cronometro.quadro(navegador||online()?.1:desempenho::DELTA_MAXIMO);
  networkStep(dt);
  if(!navegador&&argc==1&&!paused)salvarPartida();
  if(navegador&&!generation){
   if(!connecting&&!online())break;
   SDL_Delay(8);continue;
  }
  if(paused||showMap||!armed()||!myHP||netMenu)trigger=false;
  if(!paused&&!showMap&&myHP&&!netMenu){
   if(armed()&&!celular.aberto)trigger=(!emPrimeira()&&key[SDL_SCANCODE_SPACE])||(!celular.clique&&(SDL_GetMouseState(nullptr,nullptr)&SDL_BUTTON_LMASK));
   auto comando=controle::ler(dt);
   if(comando.atirar&&!celular.aberto)trigger=true;
   pe.baixo=key[SDL_SCANCODE_LCTRL]||key[SDL_SCANCODE_RCTRL]||comando.agachar;
   double gas=(key[SDL_SCANCODE_W]||key[SDL_SCANCODE_UP])-(key[SDL_SCANCODE_S]||key[SDL_SCANCODE_DOWN]);
   double steer=(key[SDL_SCANCODE_D]||key[SDL_SCANCODE_RIGHT])-(key[SDL_SCANCODE_A]||key[SDL_SCANCODE_LEFT]);
   if(!gas)gas=comando.gas;
   if(!steer)steer=comando.volante;
   if(steer||gas){observing=false;if(celular.inicial)celular.fechar();}
   orbit=camera::orbita(dt,key[SDL_SCANCODE_E]-key[SDL_SCANCODE_Q]);
   for(double t=dt;t>0;t-=.01)update(min(.01,t),gas,steer,key[SDL_SCANCODE_SPACE]||comando.mao,key[SDL_SCANCODE_LSHIFT]||comando.correr);
   if(elapsed>=refresh){locate();refresh=elapsed+.35;}
  }
  else if(online()){if(ativo)fisica::parar();speed=0;elapsed+=dt;flash=0;}
  if(!navegador){
   celular.atualizar(dt);
   bool capturar=!emCena()&&!celular.aberto&&aBordo<0&&!paused&&!showMap&&!netMenu&&!observing&&!porta.tempo&&myHP
                 &&(SDL_GetWindowFlags(win)&SDL_WINDOW_INPUT_FOCUS);
   ajustarTouchpad(capturar);
   if(capturar!=bool(SDL_GetRelativeMouseMode()))
    SDL_SetRelativeMouseMode(capturar?SDL_TRUE:SDL_FALSE);
  }
  dialogo::alvo=retiradaMac.ativa()&&!paused&&!muted?int(((retiradaMac.cena?RetiradaMac::duracao[0]:0)+retiradaMac.decorrido())*dialogo::taxa):-1;
  bool semSom=paused||showMap||muted||netMenu||!myHP;
  ambiente::atualizar(semSom);efeitos::silencio=semSom;
  efeitos::buzinaJogador=semSom?0.f:buzina::jogador.load();efeitos::tomBuzina=buzina::tomJogador;
  for(auto &t:buzina::fila)if(t.duracao>0)for(auto &z:efeitos::vozes)if(z.volume==0){z.tom=t.tom;z.duracao=t.duracao;z.volume=t.volume;break;}
  buzina::fila.clear();
  sirene=!semSom&&(modoViatura()==2||(!online()&&policia::caso.som)||cidade::acidente.sirene());
  motor=!semSom?(driving?somMotor::nota():(pedalando&&estiloMontaria.tipo==MontariaMoto?68+speed*4.2:0)):0;
  forcaMotor=driving?float(somMotor::volume()):.8f;
  if(w>0&&h>0){world(w,h,orbit);if(!hideHUD||retiradaMac.ativa()||celular.aberto||paused||showMap||netMenu||!myHP)hud();
   if(navegador){if(!web.enviar(w,h))break;}
   else SDL_GL_SwapWindow(win);}
  // O vídeo da sala sai a 25 quadros por segundo. Na janela quem marca o ritmo é o VSync:
  // só espera aqui quando ele não existe, no mapa, na pausa ou no perfil de 30 quadros.
  if(navegador)cronometro.completar(.040);
  else if(paused||showMap)cronometro.completar(.035);
  else if(qualidade::perfil().fps<desempenho::FPS_ALVO)cronometro.completar(1./qualidade::perfil().fps);
  else if(!vsync)cronometro.completar(1./desempenho::FPS_ALVO);
 }
 if(!navegador&&argc==1)salvarPartida();
 ajustarTouchpad(false);
 disconnectRoom("");SDL_Quit();return 0;
}

#endif
