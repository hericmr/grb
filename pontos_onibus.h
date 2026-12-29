// Abrigos de ônibus. O vidro da orla e da Praça da Independência segue as fotos de 2024.
// Eixos locais: x no sentido do ônibus, y para longe da rua, origem no centro do abrigo.
// dados/pontos-onibus.txt é gravado por `santos-gles --gerar-pontos`.
namespace abrigos {
enum Tipo {Estaca,Vidro,Maua,Metal};
struct Abrigo{
 P p;double a=0;int tipo=0;bool lixeira=false;
 P local(P q)const{P d=q-p,f=dir(a);return {d.dot(f),d.dot(f.right())};}
 P mundo(P q)const{P f=dir(a);return p+f*q.x+f.right()*q.y;}
 // Onde alguém espera, sob a cobertura e perto da porta da frente do ônibus.
 P espera()const{return mundo(tipo==Estaca?P{-.8,.1}:P{.9,-.15});}
};
struct Medida{double comprimento,frente,fundo;};
constexpr Medida medidas[]={{.4,.2,.2},{3.6,.82,.80},{5.2,1.25,.85},{3.1,.80,.70}};
vector<Abrigo> todos;
map<pair<int,int>,vector<int>> quadras;
pair<int,int> chave(P p){return {int(floor(p.x/32)),int(floor(p.y/32))};}
const P lixo{2.55,.35};
void carregar(){
 todos.clear();quadras.clear();
 ifstream in("dados/pontos-onibus.txt");Abrigo b;
 while(in>>b.tipo>>b.p.x>>b.p.y>>b.a>>b.lixeira){
  if(b.tipo<0||b.tipo>3)throw runtime_error("Ponto de ônibus inválido");
  quadras[chave(b.p)].push_back(int(todos.size()));todos.push_back(b);
 }
 if(todos.empty())throw runtime_error("Sem pontos de ônibus");
}
bool colisao(P p,double r){
 auto [x,y]=chave(p);
 auto caixa=[&](P q,double x0,double x1,double y0,double y1){
  P d{q.x-clamp(q.x,x0,x1),q.y-clamp(q.y,y0,y1)};return d.dot(d)<r*r;
 };
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto it=quadras.find({i,j});if(it==quadras.end())continue;
  for(int k:it->second){
   auto &b=todos[k];P q=b.local(p);if(q.dot(q)>16)continue;
   if(b.lixeira&&caixa(q,lixo.x-.28,lixo.x+.28,lixo.y-.28,lixo.y+.28))return true;
   if(b.tipo==Estaca&&caixa(q,-.05,.05,-.05,.05))return true;
   if(b.tipo==Vidro&&(caixa(q,-1.75,1.75,.72,.78)||caixa(q,-1.75,-1.72,.3,.75)||caixa(q,1.72,1.75,.3,.75)||caixa(q,-.25,1.7,.3,.75)))return true;
   if(b.tipo==Metal&&caixa(q,-1.25,1.25,.25,.6))return true;
   if(b.tipo==Maua)for(double s:{-2.3,2.3})if(caixa(q,s-.09,s+.09,.1,.62)||caixa(q,-1.5,1.5,.2,.62))return true;
  }
 }
 return false;
}
struct V3{double x,y,z;};
V3 operator+(V3 a,V3 b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
V3 operator-(V3 a,V3 b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
V3 operator*(V3 a,double k){return {a.x*k,a.y*k,a.z*k};}
V3 vetorial(V3 a,V3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V3 unitario(V3 a){return a*(1/max(1e-9,sqrt(a.x*a.x+a.y*a.y+a.z*a.z)));}
void ponto(V3 p){glVertex3d(p.x,p.y,p.z);}
void face(V3 a,V3 b,V3 c,V3 d,V3 n,int cor){
 color(cor,.80+.20*n.z-.07*n.x-.05*n.y);glBegin(GL_QUADS);ponto(a);ponto(b);ponto(c);ponto(d);glEnd();
}
// Perfil retangular entre dois pontos: l no lado u, e na outra espessura.
void perfil(V3 a,V3 b,V3 u,double l,double e,int cor){
 V3 f=unitario(b-a),w=unitario(vetorial(f,u));u=unitario(vetorial(w,f));
 V3 p=u*(l/2),q=w*(e/2);
 V3 A[4]={a+p+q,a-p+q,a-p-q,a+p-q},B[4]={b+p+q,b-p+q,b-p-q,b+p-q},n[4]={w,u*-1,w*-1,u};
 for(int i=0;i<4;i++)face(A[i],A[(i+1)%4],B[(i+1)%4],B[i],n[i],cor);
 face(A[0],A[1],A[2],A[3],f*-1,cor);face(B[0],B[1],B[2],B[3],f,cor);
}
GLuint textura=0,modelos=0,simples=0;
// Recorte do atlas em pixels, com a de cima à esquerda de quem olha.
void adesivo(V3 a,V3 b,double z0,double z1,int x0,int y0,int x1,int y1){
 constexpr double t=512;color(0xffffff);
 glBegin(GL_QUADS);
 glTexCoord2d(x0/t,y1/t);glVertex3d(a.x,a.y,z0);glTexCoord2d(x1/t,y1/t);glVertex3d(b.x,b.y,z0);
 glTexCoord2d(x1/t,y0/t);glVertex3d(b.x,b.y,z1);glTexCoord2d(x0/t,y0/t);glVertex3d(a.x,a.y,z1);
 glEnd();
}
void comAdesivos(const function<void()> &f){
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);f();glDisable(GL_TEXTURE_2D);
}
constexpr double altoFundo=2.44,altoFrente=2.56; // Cobertura de vidro, um pouco mais alta na rua.
constexpr int aco=0x6e483c,acoClaro=0x7b5346,grafite=0x4a4f52,galvanizado=0x9aa2a5,verdeMaua=0x17c234;
void modeloVidro(bool perto){
 // Quatro pernas em X e a viga de cobertura que sai do topo de cada uma.
 struct Perna{double topo,x,z;};
 const Perna pernas[]={{-1.62,-.07,.76},{-.64,-1.72,0},{.58,1.70,0},{1.70,-.80,0}};
 for(auto &q:pernas){
  perfil({q.topo,.68,altoFundo-.05},{q.x,.68,q.z},{1,0,0},.085,.10,aco);
  perfil({q.topo,.72,altoFundo-.06},{q.topo,-.66,altoFrente-.07},{1,0,0},.075,.12,acoClaro);
 }
 // Banco em chapa de aço, com a borda dobrada e dois apoios.
 perfil({-.30,.44,.49},{1.62,.44,.49},{0,1,0},.40,.035,acoClaro);
 perfil({-.30,.25,.465},{1.62,.25,.465},{0,1,0},.02,.07,aco);
 for(double x:{-.12,1.40})perfil({x,.66,.32},{x,.32,.47},{1,0,0},.05,.05,aco);
 if(!perto)return;
 // Garras que prendem as chapas de vidro.
 for(auto [x,z]:{pair{-1.66,.56},{1.62,.56},{-.32,1.0},{.30,1.02},{-1.36,2.13},{-.78,2.10},{.72,2.10},{1.42,2.13}}){
  perfil({x-.07,.70,z},{x+.07,.70,z},{0,0,1},.05,.02,aco);perfil({x,.69,z},{x,.76,z},{1,0,0},.04,.04,0xb9bdbd);
 }
 for(double x:{-1.62,-.64,.58,1.70})for(double t:{.12,.85}){
  double y=.72-1.38*t,z=altoFundo+(altoFrente-altoFundo)*t;perfil({x+.05,y,z-.05},{x+.05,y,z+.012},{1,0,0},.05,.05,0x55504c);
 }
 comAdesivos([]{
  // Cartaz e acessibilidade, legíveis para quem está na calçada; brancos por trás.
  adesivo({-1.17,.728,0},{-1.59,.728,0},1.18,1.72,0,0,256,320);
  adesivo({-.30,.728,0},{-.52,.728,0},.92,1.14,256,0,384,128);
  adesivo({-.52,.772,0},{-.30,.772,0},.92,1.14,256,0,384,128);
 });
 color(0xdfe5e4);quad({-1.59,.772},{-1.17,.772},1.18,1.72);
}
void modeloMaua(bool perto){
 // Mosaico português sob o abrigo: no jogo, a beira da praça é grama.
 constexpr double m=2.4;color(0xffffff);glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,mosaic);glBegin(GL_QUADS);
 for(P q:{P{-2.9,-1.1},P{2.9,-1.1},P{2.9,1.1},P{-2.9,1.1}}){glTexCoord2d(q.x/m,q.y/m);glVertex3d(q.x,q.y,.03);}
 glEnd();glDisable(GL_TEXTURE_2D);
 for(double x:{-2.3,2.3}){
  box(x,.36,0,.20,.56,.10,0x8f8b80);
  // Pilar verde com o recorte em onda do lado da rua.
  constexpr int n=10;auto borda=[](double t){return .10+.15*sin(PI*clamp((t-.18)/.70,0.,1.));};
  for(int i=0;i<n;i++){
   double t=double(i)/n,u=double(i+1)/n,z0=.10+2.45*t,z1=.10+2.45*u,y0=borda(t),y1=borda(u);
   for(double s:{-.08,.08})face({x+s,y0,z0},{x+s,.62,z0},{x+s,.62,z1},{x+s,y1,z1},{s>0?1.:-1.,0,0},verdeMaua);
   face({x-.08,y0,z0},{x+.08,y0,z0},{x+.08,y1,z1},{x-.08,y1,z1},{0,-1,0},grafite);
   face({x-.08,.62,z0},{x+.08,.62,z0},{x+.08,.62,z1},{x-.08,.62,z1},{0,1,0},verdeMaua);
  }
  perfil({x,.62,2.62},{x,-1.05,2.78},{1,0,0},.05,.07,grafite);
 }
 perfil({-2.42,.36,2.66},{2.42,.36,2.66},{0,1,0},.52,.20,grafite);
 perfil({-2.42,-.72,2.74},{2.42,-.72,2.74},{0,1,0},.06,.06,grafite);
 // O banco nasce de um aro dobrado que também segura o painel.
 perfil({-1.45,.42,.46},{1.45,.42,.46},{0,1,0},.44,.09,grafite);
 for(double x:{-1.45,1.45}){perfil({x,.60,0},{x,.60,2.6},{1,0,0},.07,.07,grafite);perfil({x,.42,.03},{x,.42,.44},{1,0,0},.09,.30,grafite);}
 if(perto)comAdesivos([]{for(double x:{-2.3,2.3})for(int s:{-1,1})adesivo({x+s*.083,s>0?.56:.30,0},{x+s*.083,s>0?.30:.56,0},2.06,2.32,384,0,512,128);});
}
void modeloMetal(bool perto){
 for(double x:{-1.2,1.2}){
  cylinder({x,.55},0,2.18,.038,.038,galvanizado,perto?10:5);
  V3 a{x,.55,2.16};
  for(int i=1;i<=5;i++){double t=i/5.;V3 b{x,.55-1.25*t,2.16+.24*sin(t*PI*.62)};perfil(a,b,{1,0,0},.05,.05,galvanizado);a=b;}
 }
 for(auto [y,z]:{pair{.55,2.16},{-.20,2.37},{-.70,2.40}})perfil({-1.45,y,z-.03},{1.45,y,z-.03},{0,1,0},.04,.04,galvanizado);
 perfil({-1.2,.40,.45},{1.2,.40,.45},{0,1,0},.30,.035,0x5f676b);
 perfil({-1.2,.53,.80},{1.2,.53,.80},{0,0,1},.22,.03,0x5f676b);
 for(double x:{-1.2,1.2})perfil({x,.55,.42},{x,.28,.42},{1,0,0},.04,.04,galvanizado);
 if(!perto)return;
 perfil({-1.2,.50,1.42},{-.74,.50,1.42},{0,0,1},.60,.02,0xc9cecd);
 comAdesivos([]{adesivo({-.76,.485,0},{-1.18,.485,0},1.15,1.69,0,0,256,320);});
}
void modeloEstaca(){
 perfil({0,0,0},{0,0,2.55},{1,0,0},.09,.09,0x77573c);
 // Placa em bandeira, virada para quem vem pela rua e pela calçada.
 perfil({-.015,.27,2.16},{.015,.27,2.16},{0,0,1},.60,.42,0x1f5fa6);
 comAdesivos([]{for(int s:{-1,1})adesivo({s*.018,s>0?.47:.07,0},{s*.018,s>0?.07:.47,0},1.87,2.45,256,128,384,320);});
}
void modeloLixeira(){
 box(lixo.x,lixo.y,.04,.54,.54,.80,0x1f5c3f);box(lixo.x,lixo.y,.84,.58,.58,.06,0x2c6d4d);
 comAdesivos([]{
  constexpr double r=.274;P c=lixo;
  adesivo({c.x+r,c.y-r,0},{c.x-r,c.y-r,0},.06,.82,384,128,512,320);adesivo({c.x-r,c.y+r,0},{c.x+r,c.y+r,0},.06,.82,384,128,512,320);
  adesivo({c.x+r,c.y+r,0},{c.x+r,c.y-r,0},.06,.82,384,128,512,320);adesivo({c.x-r,c.y-r,0},{c.x-r,c.y+r,0},.06,.82,384,128,512,320);
 });
}
void tinta(int c,double alfa){glColor4d((c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.,alfa);}
void chapa(V3 a,V3 b,V3 c,V3 d,int cor,double alfa){tinta(cor,alfa);glBegin(GL_QUADS);ponto(a);ponto(b);ponto(c);ponto(d);glEnd();}
// Só as partes que deixam ver através. Entram depois de tudo que é opaco.
void transparencias(int tipo,bool perto){
 if(tipo==Vidro){
  constexpr double X=1.75,Y=.75,z=.035,w=.007;constexpr int claro=0xcfe3dc,borda=0x3f6458;
  double Z=altoFundo;
  chapa({-X,Y,z},{0,Y,z},{0,Y,Z},{-X,Y,Z},claro,.13);chapa({0,Y,z},{X,Y,z},{X,Y,Z},{0,Y,Z},claro,.13);
  for(double x:{-X,X})chapa({x,Y,z},{x,.30,z},{x,.30,Z},{x,Y,Z},claro,.20);
  // Película fumê no teto.
  V3 a{-1.86,.80,altoFundo+.012},b{1.86,.80,altoFundo+.012},c{1.86,-.82,altoFrente+.02},d{-1.86,-.82,altoFrente+.02};
  chapa(a,b,c,d,0x4c5b57,.52);
  if(!perto)return;
  // Reflexo inclinado do céu no fundo e quinas esverdeadas.
  chapa({-1.5,Y-.003,z},{-1.1,Y-.003,z},{-.1,Y-.003,Z},{-.7,Y-.003,Z},0xffffff,.07);
  chapa({.5,Y-.003,z},{.65,Y-.003,z},{1.6,Y-.003,Z},{1.4,Y-.003,Z},0xffffff,.07);
  for(double x:{-X,0.,X})chapa({x-w,Y-.004,z},{x+w,Y-.004,z},{x+w,Y-.004,Z},{x-w,Y-.004,Z},borda,x?.75:.45);
  for(double x:{-X,X})chapa({x-w,.30,z},{x+w,.30,z},{x+w,.30,Z},{x-w,.30,Z},borda,.75);
  chapa({-X,Y-.004,z-.02},{X,Y-.004,z-.02},{X,Y-.004,z+.015},{-X,Y-.004,z+.015},0x20302b,.85);
  chapa(d,c,c+V3{0,0,-.016},d+V3{0,0,-.016},0x26332f,.9);chapa(a,b,b+V3{0,0,-.016},a+V3{0,0,-.016},0x26332f,.9);
  chapa(a,d,d+V3{0,0,-.016},a+V3{0,0,-.016},0x26332f,.9);chapa(b,c,c+V3{0,0,-.016},b+V3{0,0,-.016},0x26332f,.9);
 }else if(tipo==Maua){
  chapa({-2.5,.80,2.64},{2.5,.80,2.64},{2.5,-1.25,2.84},{-2.5,-1.25,2.84},0x2a3134,.72);
  chapa({-1.42,.60,.55},{1.42,.60,.55},{1.42,.60,2.5},{-1.42,.60,2.5},0x2a3134,.55);
 }else if(tipo==Metal){
  V3 a{0,.70,2.13};
  for(int i=1;i<=6;i++){
   double t=i/6.;V3 b{0,.70-1.50*t,2.13+.29*sin(t*PI*.62)};
   chapa(a+V3{-1.52,0,0},a+V3{1.52,0,0},b+V3{1.52,0,0},b+V3{-1.52,0,0},0x4b4640,.68+.03*(i%2));a=b;
  }
 }
}
void preparar(){
 if(modelos)return;
 textura=material("pontos-onibus");modelos=glGenLists(8);simples=glGenLists(1);
 for(int t=0;t<4;t++)for(int longe:{0,1}){
  glNewList(modelos+t*2+longe,GL_COMPILE);
  if(t==Vidro)modeloVidro(!longe);else if(t==Maua)modeloMaua(!longe);else if(t==Metal)modeloMetal(!longe);else modeloEstaca();
  glEndList();
 }
 glNewList(simples,GL_COMPILE);modeloLixeira();glEndList();
}
// A câmera que segue o jogador passa na altura da cobertura: o abrigo some enquanto ela o atravessa.
bool tapaCamera(const Abrigo &b){
 if(b.tipo==Estaca||campo.altura-relevo::altura(b.p)<2.1||campo.altura-relevo::altura(b.p)>3.2)return false;
 P q=b.local(campo.olho);Medida m=medidas[b.tipo];
 return abs(q.x)<m.comprimento/2+.35&&q.y>-m.frente-.35&&q.y<m.fundo+.35;
}
template<class F> void cada(P eye,double alcance,F f){
 int n=int(ceil(alcance/32));auto [x,y]=chave(eye);
 for(int i=x-n;i<=x+n;i++)for(int j=y-n;j<=y+n;j++){
  auto it=quadras.find({i,j});if(it==quadras.end())continue;
  for(int k:it->second){auto &b=todos[k];double d=(b.p-eye).len();if(d<alcance&&campo.visivel(b.p,3.6)&&!tapaCamera(b))f(b,d);}
 }
}
void colocar(const Abrigo &b){
 glPushMatrix();glTranslated(b.p.x,b.p.y,relevo::altura(b.p));glRotated(b.a*180/PI,0,0,1);
}
void modelo(const Abrigo &b,double dist){
 preparar();colocar(b);glCallList(modelos+b.tipo*2+(dist>34));
 if(b.lixeira&&dist<70)glCallList(simples);
 glPopMatrix();
}
double alcance(){return economia?75:115;}
void desenhar(P eye){cada(eye,alcance(),[](const Abrigo &b,double d){modelo(b,d);});}
void vidros(P eye){
 vector<pair<double,const Abrigo*>> perto;
 cada(eye,alcance(),[&](const Abrigo &b,double d){if(b.tipo!=Estaca)perto.push_back({d,&b});});
 if(perto.empty())return;
 sort(perto.rbegin(),perto.rend()); // Do mais longe para o mais perto.
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 for(auto [d,b]:perto){colocar(*b);transparencias(b->tipo,d<34);glPopMatrix();}
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
}
