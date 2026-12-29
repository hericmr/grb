GLuint grove;

void ramo(P a,double z,P b,double h,double ra,double rb,int bark,int n=6){
 P u=b-a;double len=u.len(),rise=h-z;
 P d=len>.0001?u*(1/len):P{1,0};
 double length=max(.0001,hypot(len,rise));
 glBegin(GL_QUAD_STRIP);
 for(int j=0;j<=n;j++){
  double angle=j*2*PI/n;
  P q=d.right()*cos(angle)+d*(sin(angle)*rise/length);
  double dz=-sin(angle)*len/length;
  color(bark,.76-.18*q.x-.15*q.y+.18*dz);
  v(a+q*ra,z+ra*dz);v(b+q*rb,h+rb*dz);
 }
 glEnd();
}

namespace bodhi {
struct Vertex {
 float x,y,z,u,v;
 unsigned char r,g,b,a;
};
struct Piece {float x,y,z;GLuint list;};

GLuint atlas(){
 static GLuint texture=material("bodhi");
 return texture;
}

template<int N> struct Model {
 Piece pieces[N];
 explicit Model(const string &name){
  static_assert(sizeof(Vertex)==24);
  ifstream in("dados/"+name+".bin",ios::binary);
  auto read=[&](auto *data,size_t count){
   if(!in.read(reinterpret_cast<char*>(data),count*sizeof(*data)))
    throw runtime_error("Malha incompleta: "+name);
  };
  GLuint texture=atlas();
  for(auto &piece:pieces){
   unsigned counts[2];
   read(&piece.x,1);read(&piece.y,1);read(&piece.z,1);read(counts,2);
   piece.list=glGenLists(1);glNewList(piece.list,GL_COMPILE);
   for(int textured=0;textured<2;textured++){
    if(!counts[textured])continue;
    if(!textured||counts[textured]>30000||counts[textured]%3)
     throw runtime_error("Malha inválida: "+name);
    vector<Vertex> vertices(counts[textured]);read(vertices.data(),vertices.size());
    glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,texture);
    glBegin(GL_TRIANGLES);
    for(auto &vertex:vertices){
     glColor4f(vertex.r/255.f,vertex.g/255.f,vertex.b/255.f,vertex.a/255.f);
     glTexCoord2d(vertex.u,vertex.v);glVertex3d(vertex.x,vertex.y,vertex.z);
    }
    glEnd();glDisable(GL_TEXTURE_2D);
   }
   glEndList();
  }
 }
 void draw()const{
  for(auto &piece:pieces){
   glPushMatrix();glTranslated(piece.x,piece.y,piece.z);
   glCallList(piece.list);glPopMatrix();
  }
 }
};

Model<3>& nearModel(){
 static Model<3> model("bodhi");
 return model;
}

Model<1>& midModel(){
 static Model<1> model("bodhi-mid");
 return model;
}
}

void bodhiSilhouette(){
 color(0x67503a);
 glBegin(GL_QUADS);
 for(int i=0;i<8;i++){
  P a=dir(i*PI/4)*.23,b=dir((i+1)*PI/4)*.23;
  P A=dir(i*PI/4)*.11,B=dir((i+1)*PI/4)*.11;
  v(a,0);v(b,0);v(B,5.25);v(A,5.25);
 }
 glEnd();
 auto crown=[](P center,double rx,double ry,double base,double height,int shade){
  constexpr int sides=10;
  for(int ring=0;ring<2;ring++){
   double lower=ring?base+height*.48:base;
   double upper=ring?base+height:base+height*.48;
   double lowerScale=ring?1.:.67,upperScale=ring?.52:.94;
   glBegin(GL_TRIANGLES);
   for(int i=0;i<sides;i++){
    P a=dir(i*2*PI/sides),b=dir((i+1)*2*PI/sides);
    color(shade,.86+.13*cos(i*2*PI/sides));
     v(center+P{a.x*rx*lowerScale,a.y*ry*lowerScale},lower);
     v(center+P{b.x*rx*lowerScale,b.y*ry*lowerScale},lower);
     v(center+P{b.x*rx*upperScale,b.y*ry*upperScale},upper);
     v(center+P{a.x*rx*upperScale,a.y*ry*upperScale},upper);
     v(center+P{b.x*rx*upperScale,b.y*ry*upperScale},upper);
     v(center+P{a.x*rx*upperScale,a.y*ry*upperScale},upper);
   }
   glEnd();
  }
 };
 crown({0,0},3.45,3.05,4.35,5.25,0x587447);
 crown({-1.8,.15},1.95,1.8,4.2,3.55,0x627d4b);
 crown({1.75,-.1},1.85,1.75,4.45,3.3,0x4f6e40);
}

// Chapéus-de-sol (Terminalia catappa) e palmeiras. As copas usam as texturas
// de materiais.py e poucos polígonos, em três níveis de distância.
namespace flora {
GLuint palma[3],sete[3][3];
const char *PALMEIRA="palmeira",*SETE="setecopas",*FIGUEIRA="figueira";
// Copas arredondadas. O jogo se passa em dezembro: pelo catálogo de floração da
// Prefeitura, flamboyant, cássia e paineira têm flor, e os ipês estão só com folhas.
struct Especie{const char *nome;double raio,base,topo,achatada,tronco;int casca,quadro,tom;int tufos;};
constexpr int especies=6;
const Especie lista[especies]={
 {"inga",      4.2,3.0, 8.6,.55,.24,0x6f6252,0,0xf2ffe6,46},
 {"jambolao",  3.7,2.9,10.4,.25,.30,0x7d7365,0,0xb4cbaa,50},
 {"ipe",       2.7,3.7, 9.8,.15,.17,0x7a6a58,0,0xffffdc,32},
 {"flamboyant",5.3,3.7, 7.7,.85,.29,0x85796a,1,0xffffff,50},
 {"cassia",    3.4,3.0, 8.3,.40,.19,0x74624f,2,0xffffff,38},
 {"paineira",  3.9,4.2,11.6,.30,.40,0x74806a,3,0xffffff,46}};
GLuint copas[especies][3];
void folhagem(bool ligar,GLuint textura=0);
void copaRedonda(const Especie &e,int nivel,GLuint folhas){
 mt19937 rng(77+e.quadro*13+e.casca%97);
 auto sorte=[&](double a,double b){return a+(b-a)*double(rng()%10000)/10000;};
 int lados=nivel==0?8:5;double garfo=e.base*.82,alto=e.topo-e.base;
 ramo({0,0},-.1,{.06,.04},garfo,e.tronco*1.35,e.tronco*.9,e.casca,lados);
 for(int i=0;i<(nivel==2?0:nivel==1?4:7);i++){
  double a=i*2.39996,q=.35+.3*(i%3);
  ramo({.06,.04},garfo-.1,dir(a)*(e.raio*q),e.base+alto*(.62-.35*q),e.tronco*.55,.05,e.casca,nivel?3:5);
 }
 int total=nivel==0?e.tufos:nivel==1?e.tufos*3/5:e.tufos/3;
 double lado=nivel==0?1:nivel==1?1.22:1.55;
 folhagem(true,folhas);glBegin(GL_QUADS);
 double u0=(e.quadro%2)*.5+.004,v0=(e.quadro/2)*.5+.004,passo=.492;
 for(int i=0;i<total;i++){
  // Espiral sobre uma cúpula. A espécie decide se ela é alta ou espalhada.
  double t=(i+.5)/total,sobe=1-t*1.12,plano=sqrt(max(0.,1-sobe*sobe));
  double a=i*2.39996+sorte(-.2,.2),fora=e.raio*.80*(plano*(1-e.achatada*.12)+e.achatada*.10)*sorte(.82,1.06);
  double z=e.base+alto*(.22+.66*max(-.1,sobe)*(1-e.achatada*.22))+sorte(-.25,.25);
  P c=dir(a)*fora;double m=(1.05+.17*e.raio)*lado*sorte(.86,1.14),luz=.62+.40*clamp((z-e.base)/alto,0.,1.);
  for(int k=0;k<(nivel==0?3:2);k++){
   P r=dir(a+PI/2+(k==1?1.25:0)),n=r.right();double giro=sorte(-.5,.5);
   color(e.tom,luz*(1-.07*k));
   for(int j=0;j<4;j++){
    double x=(j==1||j==2?1:-1)*m,y=(j>1?1:-1)*m*.86,X=x*cos(giro)-y*sin(giro),Y=x*sin(giro)+y*cos(giro);
    glTexCoord2d(u0+(j==1||j==2?passo:0),v0+(j>1?0:passo));
    // O terceiro plano fica deitado e fecha a copa vista de cima.
    if(k==2||(nivel&&k==1&&i%2))v(c+r*X+n*Y,z+.16*Y);
    else v(c+r*X+n*(Y*-.35),z+Y*.93);
   }
  }
 }
 glEnd();folhagem(false);
}
void folhagem(bool ligar,GLuint textura){
 if(ligar){glEnable(GL_ALPHA_TEST);glAlphaFunc(GL_GREATER,.45f);glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);}
 else{glDisable(GL_TEXTURE_2D);glDisable(GL_ALPHA_TEST);}
}
void palmeira(int nivel,GLuint folha){
 // Tronco com leve curva e anéis claros. O topo fica a 10,7 m.
 int partes=nivel==0?7:nivel==1?4:2,lados=nivel==0?9:nivel==1?6:4;
 auto eixo=[](double t){return P{.29*t*t,.19*t*t};};
 for(int i=0;i<partes;i++){
  double a=double(i)/partes,b=double(i+1)/partes;
  ramo(eixo(a),10.7*a,eixo(b),10.7*b,.235-.10*a+(i?0:.09),.235-.10*b,i%2?0x9a8a72:0x8b7b66,lados);
 }
 P topo=eixo(1);
 if(nivel<2)ramo(topo,10.5,topo,11.25,.16,.07,0x6d7f3a,lados);
 int folhas=nivel==0?19:nivel==1?13:8,dobras=nivel==0?5:nivel==1?3:2;
 folhagem(true,folha);
 for(int i=0;i<folhas;i++){
  double giro=i*2.39996,altura=double(i)/folhas;
  // As mais novas sobem. As antigas pendem junto ao tronco.
  double inicio=1.12-1.35*altura,comprimento=2.7+.75*sin(i*1.7),largura=.62;
  P d=dir(giro),r=d.right();
  vector<array<double,3>> linha;double x=.05,z=11.02-.22*altura,ang=inicio;
  for(int k=0;k<=dobras;k++){
   linha.push_back({x,z,sin(PI*(.12+.88*k/dobras))});
   x+=cos(ang)*comprimento/dobras;z+=sin(ang)*comprimento/dobras;ang-=(1.32+.25*altura)/dobras;
  }
  for(int s:{-1,1}){
   glBegin(GL_QUADS);
   for(int k=0;k<dobras;k++){
    color(0xffffff,.98-.28*altura-(s<0?.12:0));
    auto ponto=[&](int j,bool borda){
     auto &q=linha[j];double w=borda?largura*(j==dobras?.35:1):0;
     glTexCoord2d(1-double(j)/dobras*.97,borda?(s<0?.03:.97):.5);
     v(topo+d*q[0]+r*(s*w),q[1]-(borda?.17:0));
    };
    ponto(k,false);ponto(k+1,false);ponto(k+1,true);ponto(k,true);
   }
   glEnd();
  }
 }
 folhagem(false);
}
void seteCopas(int nivel,int variante,GLuint copa){
 // Galhos horizontais em andares, como nas árvores da orla de Santos.
 mt19937 rng(410+variante*17);
 auto sorte=[&](double a,double b){return a+(b-a)*double(rng()%10000)/10000;};
 int lados=nivel==0?8:5;
 ramo({0,0},-.1,{.05,.03},4.2,.33,.23,0x6e5a49,lados);
 ramo({.05,.03},4.2,{0,.08},8.2,.23,.07,0x6a5645,lados);
 struct Tufo{P p;double z,l,a;};vector<Tufo> tufos;
 const double alturas[]={4.0,5.5,6.9,8.0},raios[]={4.3,4.7,4.0,2.4};
 const int galhos[]={7,8,7,5};
 for(int andar=0;andar<4;andar++){
  double fase=sorte(0,6);
  for(int g=0;g<galhos[andar];g++){
   double a=fase+g*2*PI/galhos[andar]+sorte(-.16,.16),raio=raios[andar]*sorte(.86,1.08);
   P fim=dir(a)*raio;double z=alturas[andar]+sorte(-.15,.2);
   if(nivel<2)ramo({0,0},z-.25,fim*.86,z+.12,.085,.03,0x66513f,nivel?3:5);
   tufos.push_back({fim*.80,z,2.5+.4*sorte(0,1),a});
   if(andar<3&&nivel<2)tufos.push_back({dir(a+.42)*(raio*.45),z+.12,2.0,a+1});
  }
 }
 tufos.push_back({{0,.08},8.25,2.6,.4});
 folhagem(true,copa);
 glBegin(GL_QUADS);
 for(auto &t:tufos){
  double luz=.74+.028*t.z,meia=t.l*.5,alto=t.l*.5;
  int planos=nivel==0?3:nivel==1?2:1;
  for(int k=0;k<planos;k++){
   P r=dir(t.a+k*PI/planos+(nivel==2?.6:0))*meia;
   color(0xffffff,luz-.05*k);
   glTexCoord2d(0,1);v(t.p-r,t.z-.34*alto);glTexCoord2d(1,1);v(t.p+r,t.z-.34*alto);
   glTexCoord2d(1,0);v(t.p+r,t.z+.66*alto);glTexCoord2d(0,0);v(t.p-r,t.z+.66*alto);
  }
  // Camada deitada: fecha o andar visto de cima e projeta sombra larga.
  P f=dir(t.a)*meia,l=f.right();color(0xffffff,luz+.05);
  glTexCoord2d(0,.95);v(t.p-f-l,t.z+.02);glTexCoord2d(1,.95);v(t.p+f-l,t.z+.06);
  glTexCoord2d(1,.02);v(t.p+f+l,t.z+.06);glTexCoord2d(0,.02);v(t.p-f+l,t.z+.02);
 }
 glEnd();folhagem(false);
}
void iniciar(){
 GLuint folha=material("folha");
 for(int k=0;k<3;k++){palma[k]=glGenLists(1);glNewList(palma[k],GL_COMPILE);palmeira(k,folha);glEndList();}
 for(int i=0;i<3;i++){
  GLuint copa=material("copa"+to_string(i));
  for(int k=0;k<3;k++){sete[i][k]=glGenLists(1);glNewList(sete[i][k],GL_COMPILE);seteCopas(k,i,copa);glEndList();}
 }

 GLuint folhas=material("copas");
 for(int e=0;e<especies;e++)for(int k=0;k<3;k++){copas[e][k]=glGenLists(1);glNewList(copas[e][k],GL_COMPILE);copaRedonda(lista[e],k,folhas);glEndList();}
}
// Avenidas com espécies citadas na página de arborização da Prefeitura de Santos.
struct Avenida{const char *nome;int parte[4];const char *quais[4];};
const Avenida avenidas[]={
 {"Washington Lu",{74,86,94,100},{"jambolao","inga","setecopas","palmeira"}},
 {"Pinheiro Machado",{44,82,92,100},{"inga","jambolao","setecopas","palmeira"}},
 {"Cláudio Luiz da Costa",{55,75,90,100},{"flamboyant","inga","ipe","palmeira"}},
 {"Francisco Glic",{30,56,80,100},{"jambolao","ipe","flamboyant","inga"}}};
vector<pair<Shape,const Avenida*>> trechos;
void separarAvenidas(){
 trechos.clear();
 for(auto &r:roads)for(auto &a:avenidas)if(r.name.find(a.nome)!=string::npos)trechos.push_back({r,&a});
}
// Escolhe a espécie uma vez, ao carregar o mapa. A orla concentra as palmeiras e
// os chapéus-de-sol. A figueira aparece só em alguns pontos.
void classificar(Shape &s){
 // Espécie definida à mão em cidade.txt, como no jardim do Cine Arte.
 if(s.name.rfind("fixa:",0)==0){s.name=s.name.substr(5);return;}
 P p=s.pts[0];double orla=1e9;
 for(size_t i=1;i<route.size();i++)orla=min(orla,(closest(p,route[i-1],route[i])-p).len());
 unsigned sorteio=(unsigned(int(p.x*10))*2654435761u^unsigned(int(p.y*10))*7919u)>>7;sorteio%=100;
 if(orla<95){s.name=sorteio<37?PALMEIRA:sorteio<96?SETE:FIGUEIRA;return;}
 for(auto &[rua,avenida]:trechos)for(size_t i=1;i<rua.pts.size();i++)
  if((closest(p,rua.pts[i-1],rua.pts[i])-p).len()<rua.h*.5+13){
   for(int k=0;k<4;k++)if(int(sorteio)<avenida->parte[k]){s.name=avenida->quais[k];return;}
  }
 // Nas outras ruas, as mais numerosas da lista vêm primeiro. As proporções são estimadas.
 struct{unsigned ate;const char *nome;} mistura[]={{23,"inga"},{43,SETE},{59,"ipe"},{74,PALMEIRA},{84,"jambolao"},
  {89,"cassia"},{93,"flamboyant"},{97,"paineira"},{100,FIGUEIRA}};
 for(auto &m:mistura)if(sorteio<m.ate){s.name=m.nome;return;}
}
}

void initTrees(){
 flora::iniciar();
 bodhi::nearModel();bodhi::midModel();
 grove=glGenLists(1);
 glNewList(grove,GL_COMPILE);bodhiSilhouette();glEndList();
}

void vegetation(const Shape &s,int lod){
 P p=s.pts[0];int id=abs(int(71*p.x+92*p.y));
 double scale=s.h/10;
 for(int e=0;e<flora::especies;e++)if(s.name==flora::lista[e].nome){
  scale*=.80+.035*(id%5);
  glPushMatrix();glTranslated(p.x,p.y,relevo::altura(p));glRotated(id%360,0,0,1);
  glScaled(scale,scale,scale);glCallList(flora::copas[e][clamp(lod,0,2)]);glPopMatrix();return;
 }
 bool palmeira=s.name==flora::PALMEIRA||s.name=="imperial";
 if(palmeira||s.name==flora::SETE){
  int nivel=clamp(lod,0,2);
  glPushMatrix();glTranslated(p.x,p.y,relevo::altura(p));glRotated(id%360,0,0,1);
  if(palmeira){
   // As imperiais da Ana Costa são retas e altas. As da orla variam mais.
   double alto=s.name=="imperial"?s.h/11:s.h*(1.02+.05*(id%5))/11,largo=.82+.028*s.h;
   glScaled(largo,largo,alto);glCallList(flora::palma[nivel]);
  }else{
   scale*=.80+.03*(id%4);glScaled(scale,scale,scale);glCallList(flora::sete[id/7%3][nivel]);
  }
  glPopMatrix();return;
 }
 glPushMatrix();glTranslated(p.x,p.y,relevo::altura(p));
 glRotated(id%360,0,0,1);glScaled(scale,scale,scale);
 if(lod==0||lod==1){
  glEnable(GL_ALPHA_TEST);glAlphaFunc(GL_GREATER,.5f);
  if(lod==0)bodhi::nearModel().draw();else bodhi::midModel().draw();
  glDisable(GL_ALPHA_TEST);
 }else glCallList(grove);
 glPopMatrix();
}
