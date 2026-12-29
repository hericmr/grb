namespace bandeiras {bool piso(P p);}
namespace jardim {bool semTufo(P p);}
namespace orla {bool semTufo(P p);}
namespace pistas {bool piso(P p,double &z);}
// Gramados recortados previamente por grama.py. Só os tufos próximos usam geometria extra.
namespace gramado {
struct Face{P a,b,c;};
using Chave=pair<int,int>;
map<Chave,vector<Face>> setores;
map<Chave,GLuint> tufos;
GLuint textura;
constexpr int lado=8;
void carregar(){
 if(usarPng)return;
 ifstream f("dados/grama.bin",ios::binary);
 auto ler=[&](auto &x){return bool(f.read((char*)&x,sizeof x));};
 uint32_t assinatura;
 if(!ler(assinatura)||assinatura!=0x31415247)throw runtime_error("Gramado inválido");
 while(f.peek()!=EOF){
  int16_t i,j;uint32_t n;
  if(!ler(i)||!ler(j)||!ler(n)||n>100000)throw runtime_error("Setor de grama inválido");
  auto &faces=setores[{i,j}];
  for(unsigned k=0;k<n;k++){
   uint16_t xy[6];
   if(!ler(xy))throw runtime_error("Gramado incompleto");
   auto p=[&](int t){return P{i*256+xy[t]/128.,j*256+xy[t+1]/128.};};
   faces.push_back({p(0),p(2),p(4)});
  }
 }
 textura=material("grama",true);
}
void tapete(int i,int j){
 auto it=setores.find({i,j});if(it==setores.end())return;
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);
 glBegin(GL_TRIANGLES);
 for(auto &t:it->second)for(P p:{t.a,t.b,t.c}){
  color(0xfff9e9,.95+.06*sin(p.x*.19+p.y*.15));
  glTexCoord2d((p.x+.31*p.y)/6.5,(p.y-.31*p.x)/6.5);v(p,.012);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
bool contem(const Face &t,P p){
 auto cruz=[](P u,P w){return u.x*w.y-u.y*w.x;};
 double a=cruz(t.b-t.a,p-t.a),b=cruz(t.c-t.b,p-t.b),c=cruz(t.a-t.c,p-t.c);
 return (a>=0&&b>=0&&c>=0)||(a<=0&&b<=0&&c<=0);
}
GLuint gerar(int i,int j){
 double x=i*lado,y=j*lado;
 auto it=setores.find({int(floor(x/256)),int(floor(y/256))});
 if(it==setores.end())return 0;
 vector<const Face*> candidatas;
 for(auto &t:it->second){
  if(max({t.a.x,t.b.x,t.c.x})<x||min({t.a.x,t.b.x,t.c.x})>x+lado||
     max({t.a.y,t.b.y,t.c.y})<y||min({t.a.y,t.b.y,t.c.y})>y+lado)continue;
  candidatas.push_back(&t);
 }
 if(candidatas.empty())return 0;
 mt19937 rng(unsigned(i)*73856093u^unsigned(j)*19349663u);
 auto sorte=[&](){return double(rng()&65535)/65536;};
 GLuint id=glGenLists(1);glNewList(id,GL_COMPILE);glBegin(GL_TRIANGLES);
 for(int k=0;k<240;k++){
  P p{x+lado*sorte(),y+lado*sorte()};
  if(double z;bandeiras::piso(p)||jardim::semTufo(p)||orla::semTufo(p)||pistas::piso(p,z))continue;
  int editado=mapa::pisoEm(p);if(editado>=0&&editado!=mapa::Grama)continue;
  if(!any_of(candidatas.begin(),candidatas.end(),[&](const Face *t){return contem(*t,p);}))continue;
  double ang=sorte()*2*PI,h=.045+.058*sorte();
  for(int folha=0;folha<3;folha++){
   P d=dir(ang+folha*2.1),base=p+d*.018,r=d.right()*.012;
   color(0x436328);v(base-r,.012);v(base+r,.012);
   color(folha==0?0xcbcd68:0x94bd58,.84+.16*sorte());v(base+d*.035,h);
  }
 }
 glEnd();glEndList();return id;
}
void detalhes(P olho,P frente){
 if(setores.empty())return;
 int x=int(floor(olho.x/lado)),y=int(floor(olho.y/lado));
 for(auto it=tufos.begin();it!=tufos.end();){
  auto [i,j]=it->first;
  if(abs(i-x)<=2&&abs(j-y)<=2){++it;continue;}
  if(it->second){
#ifdef SANTOS_WEB
   gpu::apagar(it->second);
#else
   glDeleteLists(it->second,1);
#endif
  }
  it=tufos.erase(it);
 }
 for(int i=x-2;i<=x+2;i++)for(int j=y-2;j<=y+2;j++){
  P d=P{(i+.5)*lado,(j+.5)*lado}-olho;
  if(d.dot(d)>16*16||d.dot(frente)<-6)continue;
  auto [it,novo]=tufos.try_emplace({i,j},0);
  if(novo)it->second=gerar(i,j);
  if(it->second)glCallList(it->second);
 }
}
}
