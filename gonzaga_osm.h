// Vãos e coberturas extraídos do GLB. A planta do jogo define a chave e as paredes.
namespace gonzaga_osm {
struct Janela { uint16_t lado, inicio, fim, baixo, alto; };
struct Vertice { float x,y,z; };
static_assert(sizeof(Janela)==10 && sizeof(Vertice)==12);
struct Parede { GLuint textura; int colunas,andares; };
struct Modelo { vector<Parede> paredes; vector<Vertice> teto; double altura; };
using Chave=vector<int32_t>;
map<Chave,Modelo> modelos;

// Usada também por construcoes.h e noturno.h.
GLuint enviarTextura(const unsigned char *pixels,int N){
 GLuint id;glGenTextures(1,&id);(glBindTexture)(GL_TEXTURE_2D,id);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 for(auto eixo:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,eixo,GL_REPEAT);
#ifndef SANTOS_WEB
 glTexParameteri(GL_TEXTURE_2D,GL_GENERATE_MIPMAP,GL_TRUE);
#endif
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,N,N,0,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
#ifdef SANTOS_WEB
 glGenerateMipmap(GL_TEXTURE_2D);
#endif
 return id;
}

void carregar(){
 ifstream f("dados/gonzaga.bin",ios::binary);
 uint32_t cab[2];
 if(!f.read((char*)cab,8)||cab[0]!=0x314e4f47||cab[1]>1000)return;
 map<Chave,Modelo> novos;
 map<pair<int,int>,GLuint> texturas;
 for(unsigned i=0;i<cab[1];i++){
  uint16_t n[4];
  if(!f.read((char*)n,8)||n[0]<3||n[0]>128||!n[2]||!n[3]||n[3]%3)return;
  // A chave usa só a planta. A altura do prédio pode vir de outra base.
  Chave k(1+2*n[0]);k[0]=0;
  if(!f.read((char*)&k[1],8*n[0]))return;
  auto &m=novos[k];m.altura=n[1]*.01;
  vector<Janela> janelas(n[2]);m.teto.resize(n[3]);
  if(!f.read((char*)janelas.data(),n[2]*sizeof(Janela))||
     !f.read((char*)m.teto.data(),n[3]*sizeof(Vertice)))return;
  // Todas as paredes de um edifício usam o mesmo estilo.
  unsigned sorte=unsigned(k[1])*73u+unsigned(k[2])*151u;sorte^=sorte>>9;
  constexpr int altos[]={fachadas::Simples,fachadas::Sacada,fachadas::Pilastra,fachadas::Pastilha,fachadas::Sacada,fachadas::Faixa,fachadas::Cobogo};
  int estilo=n[1]>1000?altos[sorte%7]:sorte%2?fachadas::Veneziana:fachadas::Grade;
  vector<map<int,int>> linhas(n[0]);
  vector<int> margem(n[0],65535);
  for(auto j:janelas){
   if(j.lado>=n[0]||j.inicio>=j.fim||j.baixo>=j.alto||j.alto>n[1])return;
   linhas[j.lado][j.baixo]++;
   margem[j.lado]=min(margem[j.lado],int(j.inicio));
  }
  for(int l=0;l<n[0];l++){
   if(linhas[l].empty())return;
   int cols=linhas[l].begin()->second;
   for(auto &linha:linhas[l])if(linha.second!=cols)return;
   int a=1+2*l,b=1+2*((l+n[0]-1)%n[0]);
   double largura=hypot(double(k[a])-k[b],double(k[a+1])-k[b+1])/10;
   if(largura<1)return;
   // Margens agrupadas de 8 em 8 pontos, para poucas texturas servirem a todos.
   int borda=clamp(int(round(16.*margem[l]*cols/largura))*8,8,40);
   GLuint &id=texturas[{estilo,borda}];
   if(!id)id=fachadas::janela(estilo,borda);
   m.paredes.push_back({id,cols,int(linhas[l].size())});
  }
 }
 modelos.swap(novos);
}
const Modelo *buscar(const Shape &s){
 if(modelos.empty()||s.pts.empty()||(s.name!="regional"&&s.name!="-"))return nullptr;
 P a=s.pts.front();
 if(a.x<150||a.x>1300||a.y<3300||a.y>4500)return nullptr;
 Chave k;k.reserve(1+s.pts.size()*2);k.push_back(0);
 for(P p:s.pts){k.push_back(lround(p.x*1000));k.push_back(lround(p.y*1000));}
 auto it=modelos.find(k);
 return it==modelos.end()?nullptr:&it->second;
}

// Mantém o pé-direito das janelas quando o prédio muda de altura.
int andares(const Parede &p,const Modelo &m,double h){return max(1,int(lround(p.andares*h/max(1.,m.altura))));}
void desenhar(const Modelo &m,const Shape &s,P centro,int seed){
 double sobe=s.h-m.altura; // Diferença para a altura em que o telhado foi modelado.
 constexpr int tintas[]={0xfff1dc,0xecd5bd,0xc8dedc,0xf1d2bd,0xf4e8cd,0xe6e6df,0xf6d9a4,0xc9d8bd,0xe9b99c,0xb9cfdc,0xf8f4ea,0xd9c3a9};
 int tinta=tintas[seed/3%12];
 P b=s.pts.back();
 double base=relevo::altura(centro);
 for(P a:s.pts)base=max(base,relevo::altura(a));
 glEnable(GL_TEXTURE_2D);
 for(size_t i=0;i<s.pts.size();i++){
  P a=s.pts[i],normal=(b-a).right()*(1/max(.001,(b-a).len()));
  if(normal.dot(a-centro)<0)normal=normal*(-1);
  double luz=.87-.14*normal.x-.16*normal.y;
  auto parede=m.paredes[i];parede.andares=andares(parede,m,s.h);
  glBindTexture(GL_TEXTURE_2D,parede.textura);
  glBegin(GL_QUADS);
  color(tinta,luz*.77);
  // Rodapé sem repetição de janelas abaixo da cota da fachada.
  glTexCoord2d(0,0);v(a,relevo::altura(a)-base-.2);v(b,relevo::altura(b)-base-.2);
  v(b,0);v(a,0);
  glTexCoord2d(0,0);v(a,0);
  glTexCoord2d(parede.colunas*.5,0);v(b,0);
  color(tinta,luz*1.08);
  glTexCoord2d(parede.colunas*.5,parede.andares*.5);v(b,s.h);
  glTexCoord2d(0,parede.andares*.5);v(a,s.h);
  glEnd();
  b=a;
 }
 glDisable(GL_TEXTURE_2D);
 constexpr int telhas[]={0xb76b50,0xa55840,0x956253};
 glBegin(GL_TRIANGLES);
 for(size_t i=0;i<m.teto.size();i+=3){
  auto a=m.teto[i],b=m.teto[i+1],c=m.teto[i+2];
  double x=(b.y-a.y)*(c.z-a.z)-(b.z-a.z)*(c.y-a.y);
  double y=(b.z-a.z)*(c.x-a.x)-(b.x-a.x)*(c.z-a.z);
  double z=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
  double luz=.9-.24*copysign(1.,z)*(x+y)/max(1e-9,hypot(x,y,z));
  color(max({a.z,b.z,c.z})>m.altura+.001?telhas[seed%3]:0xd5cbbb,luz);
  for(auto p:{a,b,c})v({p.x,p.y},p.z+sobe);
 }
 glEnd();
}
}
