// Malhas estáticas em quadrados de 256 m. Cada coordenada local usa 1/128 m.
namespace terreno {
constexpr int minI=-80,maxI=20,minJ=-14,maxJ=52;
constexpr double minX=minI*256.,maxX=maxI*256.,minY=minJ*256.,maxY=maxJ*256.;
constexpr double mundoPorPixelMapa=4.,escalaMapa=.0375;
constexpr int centroMapaX=780,centroMapaY=360;
constexpr bool dentroMapa(double x,double y){return x>=300&&x<1260&&y>=43&&y<677;}
struct Triangulo {uint16_t xy[6];};
struct Camada {uint32_t cor;vector<Triangulo> malha;};
using Chave=pair<int,int>;
map<Chave,vector<Camada>> setores;
map<Chave,GLuint> listas;

struct CostaSeg {P a,b,normal;};
map<Chave,vector<CostaSeg>> costaSetor,bordaAreiaSetor;
struct TriSolo {uint32_t cor;P a,b,c;};
struct IndiceSolo {
 vector<TriSolo> tris;
 array<vector<uint16_t>,256> grade;
};
map<Chave,IndiceSolo> indicesSolo;

uint32_t empacotarVert(uint16_t x,uint16_t y){return (uint32_t(x)<<16)|y;}
uint64_t empacotarAresta(uint32_t a,uint32_t b){
 if(a>b)swap(a,b);
 return (uint64_t(a)<<32)|b;
}
bool naBordaSetor(uint16_t ax,uint16_t ay,uint16_t bx,uint16_t by){
 return (ax==0&&bx==0)||(ax==32768&&bx==32768)||(ay==0&&by==0)||(ay==32768&&by==32768);
}
struct ArestaBruta {
 uint64_t chave;
 uint16_t ax,ay,bx,by,cx,cy;
};
vector<ArestaBruta> bordasCamada(const vector<Triangulo> &malha){
 vector<ArestaBruta> todas,unicas;
 todas.reserve(malha.size()*3);
 for(auto &t:malha){
  for(int e=0;e<3;e++){
   int e1=(e+1)%3,e2=(e+2)%3;
   uint16_t ax=t.xy[e*2],ay=t.xy[e*2+1],bx=t.xy[e1*2],by=t.xy[e1*2+1],cx=t.xy[e2*2],cy=t.xy[e2*2+1];
   todas.push_back({empacotarAresta(empacotarVert(ax,ay),empacotarVert(bx,by)),ax,ay,bx,by,cx,cy});
  }
 }
 sort(todas.begin(),todas.end(),[](const ArestaBruta &u,const ArestaBruta &w){return u.chave<w.chave;});
 for(size_t k=0;k<todas.size();){
  size_t m=k+1;
  while(m<todas.size()&&todas[m].chave==todas[k].chave)m++;
  if(m==k+1&&!naBordaSetor(todas[k].ax,todas[k].ay,todas[k].bx,todas[k].by))unicas.push_back(todas[k]);
  k=m;
 }
 return unicas;
}
void registrarCosta(Chave k,const vector<Camada> &camadas){
 const vector<Triangulo> *praia=nullptr,*agua=nullptr;
 for(auto &c:camadas){
  if(c.cor==0xe2c69d)praia=&c.malha;
  if(c.cor==0x418c93)agua=&c.malha;
 }
 if(!praia)return;
 auto bp=bordasCamada(*praia);
 // A areia pode subdividir uma única aresta longa da água em vários trechos.
 // Compare a posição das bordas com tolerância para o arredondamento da malha.
 auto bordasMar=agua?bordasCamada(*agua):vector<ArestaBruta>{};
 double ox=k.first*256.,oy=k.second*256.;
 auto &lista=costaSetor[k];lista.clear();
 auto &borda=bordaAreiaSetor[k];borda.clear();
 for(auto &e:bp){
  P a{ox+e.ax/128.,oy+e.ay/128.},b{ox+e.bx/128.,oy+e.by/128.},c{ox+e.cx/128.,oy+e.cy/128.};
  P ab=b-a;double l=ab.len();if(l<.05)continue;
  P n=ab.right()*(1./l);
  if(n.dot(c-a)<0)n=n*(-1); // Aponta para dentro da areia.
  bool praiaMar=any_of(bordasMar.begin(),bordasMar.end(),[&](const ArestaBruta &m){
   if(m.chave==e.chave)return true;
   P u{ox+m.ax/128.,oy+m.ay/128.},v{ox+m.bx/128.,oy+m.by/128.};
   return (a-closest(a,u,v)).len()<.025&&(b-closest(b,u,v)).len()<.025;
  });
  if(praiaMar)lista.push_back({a,b,n});
  else borda.push_back({a,b,n});
 }
 if(lista.empty())costaSetor.erase(k);
 if(borda.empty())bordaAreiaSetor.erase(k);
}

// Troca o asfalto por água sob a Ponte Pênsil. Definida em ponte_pensil.h.
void abrirVao(Chave k,vector<Camada> &camadas);
// Abre no chão o lugar das pistas que têm malha própria, como o bowl da Praça Palmares.
void abrirPistas(Chave k,vector<Camada> &camadas){
 P canto{k.first*256.,k.second*256.};
 for(auto &t:pistas::lista){
  if((canto+P{128,128}-t.centro).len()>240)continue;
  for(auto &c:camadas){
   vector<Triangulo> fora;
   for(auto &tri:c.malha){
    vector<P> pol;for(int i=0;i<6;i+=2)pol.push_back(pistas::local(t,canto+P{tri.xy[i]/128.,tri.xy[i+1]/128.}));
    vector<vector<P>> guardados;
    // Cada lado da borda separa o que fica de fora; o que sobra no fim é o buraco.
    for(size_t l=0;l<t.borda.size()&&pol.size()>2;l++){
     P o=t.borda[l],d=t.borda[(l+1)%t.borda.size()]-o;auto medida=[&](P p){P r=p-o;return d.x*r.y-d.y*r.x;};
     vector<P> dentro,parte;P p=pol.back();double u=medida(p);
     for(P q:pol){
      double w=medida(q);
      if(u*w<0){P m=p+(q-p)*(u/(u-w));dentro.push_back(m);parte.push_back(m);}
      if(w>=0)dentro.push_back(q);
      if(w<=0)parte.push_back(q);
      p=q;u=w;
     }
     if(parte.size()>2)guardados.push_back(parte);
     pol=dentro;
    }
    if(pol.size()<3){fora.push_back(tri);continue;}
    for(auto &g:guardados)for(size_t i=2;i<g.size();i++){
     Triangulo n;int e=0;
     for(P q:{g[0],g[i-1],g[i]}){P m=pistas::mundo(t,q)-canto;n.xy[e++]=uint16_t(clamp(lround(m.x*128),0l,32768l));n.xy[e++]=uint16_t(clamp(lround(m.y*128),0l,32768l));}
     long cr=(long(n.xy[2])-n.xy[0])*(long(n.xy[5])-n.xy[1])-(long(n.xy[3])-n.xy[1])*(long(n.xy[4])-n.xy[0]);
     if(cr)fora.push_back(n);
    }
   }
   c.malha=std::move(fora);
  }
  camadas.erase(remove_if(camadas.begin(),camadas.end(),[](const Camada &c){return c.malha.empty();}),camadas.end());
 }
}
// Põe água sob a Ilha Urubuqueçaba, que tem malha própria até o mar.
void cercarIlha(Chave k,vector<Camada> &camadas){
 const P ilha{-1246,4784};P canto{k.first*256.,k.second*256.};
 if((canto+P{128,128}-ilha).len()>400)return;
 vector<Triangulo> agua;
 for(auto &c:camadas)if(c.cor!=0x418c93)c.malha.erase(remove_if(c.malha.begin(),c.malha.end(),[&](const Triangulo &t){
  P m;for(int i=0;i<6;i+=2)m=m+canto+P{t.xy[i]/128.,t.xy[i+1]/128.};
  if((m*(1./3)-ilha).len()>165)return false;
  agua.push_back(t);return true;
 }),c.malha.end());
 if(agua.empty())return;
 camadas.erase(remove_if(camadas.begin(),camadas.end(),[](const Camada &c){return c.malha.empty();}),camadas.end());
 for(auto &c:camadas)if(c.cor==0x418c93){c.malha.insert(c.malha.end(),agua.begin(),agua.end());return;}
 camadas.push_back({0x418c93,std::move(agua)});
}

bool incorporar(istream &f){
 auto ler=[&](auto &a){return bool(f.read(reinterpret_cast<char*>(&a),sizeof a));};
 uint32_t assinatura;
 if(!ler(assinatura)||assinatura!=0x314d534f)return false;
 map<Chave,vector<Camada>> dados;
 while(f.peek()!=EOF){
  int16_t i,j;
  uint32_t cor,n;
  if(!ler(i)||!ler(j)||!ler(cor)||!ler(n)||i<minI||i>=maxI||j<minJ||j>=maxJ||!n||n>100000)return false;
  auto &c=dados[{i,j}].emplace_back();
  c.cor=cor;c.malha.resize(n);
  if(!f.read(reinterpret_cast<char*>(c.malha.data()),n*sizeof(Triangulo)))return false;
 }
 if(dados.empty())return false;
 for(auto &[k,v]:dados){
  abrirVao(k,v);cercarIlha(k,v);abrirPistas(k,v);
  auto [it,inserido]=setores.emplace(k,std::move(v));
  if(inserido){
   registrarCosta(k,it->second);
   for(int di=-1;di<=1;di++)for(int dj=-1;dj<=1;dj++){
    auto lid=listas.find({k.first+di,k.second+dj});
    if(lid!=listas.end()&&lid->second){
#ifdef SANTOS_WEB
     gpu::apagar(lid->second);
#else
     glDeleteLists(lid->second,1);
#endif
     listas.erase(lid);
    }
   }
  }
 }
 return true;
}
#ifdef __EMSCRIPTEN__
string bloco;
extern "C" EMSCRIPTEN_KEEPALIVE char *reservarTerreno(int n){
 if(n<4||n>3000000)return nullptr;
 bloco.resize(n);return bloco.data();
}
extern "C" EMSCRIPTEN_KEEPALIVE int instalarTerreno(){
 istringstream entrada(bloco);
 return incorporar(entrada);
}
#endif
bool carregar(){
#ifdef __EMSCRIPTEN__
 ifstream f("dados/inicio.bin",ios::binary);
#else
 ifstream f("dados/terreno.bin",ios::binary);
#endif
 return incorporar(f);
}

double distanciaMar(P p){
 int ix=int(floor(p.x/256)),jy=int(floor(p.y/256));
 double melhor=160.;
 for(int u=ix-1;u<=ix+1;u++)for(int w=jy-1;w<=jy+1;w++){
  auto it=costaSetor.find({u,w});
  if(it==costaSetor.end())continue;
  for(auto &s:it->second){
   double d=(closest(p,s.a,s.b)-p).len();
   if(d<melhor)melhor=d;
  }
 }
 return melhor;
}
double distanciaJardimAreia(P p){
 int ix=int(floor(p.x/256)),jy=int(floor(p.y/256));
 double melhor=130.;
 for(int u=ix-1;u<=ix+1;u++)for(int w=jy-1;w<=jy+1;w++){
  auto it=bordaAreiaSetor.find({u,w});
  if(it==bordaAreiaSetor.end())continue;
  for(auto &s:it->second){
   double d=(closest(p,s.a,s.b)-p).len();
   if(d<melhor)melhor=d;
  }
 }
 return melhor;
}
double ondulacaoAreia(P p){
 return sin(p.x*.095+p.y*.062)*cos(p.x*.054-p.y*.115)
       +.52*sin(p.x*.21-p.y*.17)+.30*cos(p.x*.37+p.y*.31);
}
// Lagos sem ligação com o mar ficam logo abaixo da própria margem.
constexpr double folgaLago=.35;
bool lago(P p){
 for(auto &c:lagos)if(p.x>=c[0]&&p.y>=c[1]&&p.x<=c[2]&&p.y<=c[3])return true;
 return false;
}
double cotaAgua(P p){return lago(p)?relevo::altura(p)-folgaLago:cotaMar;}
// A areia sobe da linha d'água até o jardim. Nas praias largas a rampa tem 110 m.
constexpr double rampaPraia=110.,topoPraia=-.07;
double cotaAreia(P p,double dMar){
 double seco=clamp((dMar-18.)/36.,0.,1.);
 double dJardim=distanciaJardimAreia(p);
 double rampa=cotaMar+.005+(topoPraia-cotaMar-.005)*clamp(dMar/max(.01,min(rampaPraia,dMar+dJardim)),0.,1.);
 double comoro=.026*exp(-dJardim/9.)*seco;
 return rampa+comoro+.052*seco*seco*ondulacaoAreia(p);
}
void verticeAreia(P p,double baseZ){
 double dMar=distanciaMar(p);
 double z=baseZ+cotaAreia(p,dMar);
 double dz=cotaAreia(p+P{.9,.9},dMar)-cotaAreia(p-P{.9,.9},dMar);
 double sol=clamp(1.+dz*2.35,.80,1.15);
 // Faixa seca e clara junto aos jardins -> areia firme intermediária -> areia batida escura e úmida na beira-mar.
 double firme=1.-clamp((dMar-22.)/45.,0.,1.);
 double molhado=1.-clamp(dMar/24.,0.,1.);
 double m=molhado*molhado*(3-2*molhado);
 double r=(1.05-.07*firme)*(1-m)+.63*m;
 double g=(1.00-.09*firme)*(1-m)+.55*m;
 double b=(.92-.11*firme)*(1-m)+.48*m;
 r*=sol*.93;g*=sol*.934;b*=sol*.95;
 if(dMar<5.){
  double espelho=(1.-dMar/5.)*.13;
  r+=espelho*.65;g+=espelho*.92;b+=espelho*1.25;
 }
 glColor3d(clamp(r,0.,1.),clamp(g,0.,1.),clamp(b,0.,1.));
 glTexCoord2d((p.x*.92+p.y*.39)/5.2,(-p.x*.39+p.y*.92)/5.2);
 v(p,z);
}

bool pontoNoTri(P p,P a,P b,P c){
 auto cruz=[](P u,P w){return u.x*w.y-u.y*w.x;};
 if(abs(cruz(b-a,c-a))<1e-5)return false; // Triângulo sem área: aceitaria pontos longe dele.
 double c1=cruz(b-a,p-a),c2=cruz(c-b,p-b),c3=cruz(a-c,p-c);
 return (c1>=-1e-5&&c2>=-1e-5&&c3>=-1e-5)||(c1<=1e-5&&c2<=1e-5&&c3<=1e-5);
}
const IndiceSolo *obterIndice(Chave k){
 auto it=indicesSolo.find(k);
 if(it!=indicesSolo.end())return &it->second;
 auto sit=setores.find(k);
 if(sit==setores.end())return nullptr;
 if(indicesSolo.size()>64)indicesSolo.clear();
 IndiceSolo &idx=indicesSolo[k];
 double ox=k.first*256.,oy=k.second*256.;
 for(auto &c:sit->second){
  if(c.cor!=0x646266&&c.cor!=0xe2c69d&&c.cor!=0x418c93)continue;
  for(auto &t:c.malha){
   P a{ox+t.xy[0]/128.,oy+t.xy[1]/128.},b{ox+t.xy[2]/128.,oy+t.xy[3]/128.},d{ox+t.xy[4]/128.,oy+t.xy[5]/128.};
   if(idx.tris.size()>=65530)break;
   uint16_t id=uint16_t(idx.tris.size());
   idx.tris.push_back({c.cor,a,b,d});
   int x0=clamp(int((min({a.x,b.x,d.x})-ox)/16),0,15),x1=clamp(int((max({a.x,b.x,d.x})-ox)/16),0,15);
   int y0=clamp(int((min({a.y,b.y,d.y})-oy)/16),0,15),y1=clamp(int((max({a.y,b.y,d.y})-oy)/16),0,15);
   for(int gx=x0;gx<=x1;gx++)for(int gy=y0;gy<=y1;gy++)idx.grade[gy*16+gx].push_back(id);
  }
 }
 return &idx;
}
// Cor da camada sob o ponto, ou zero sem dados. Usa a malha inteira, não só o índice.
uint32_t corSolo(P p){
 Chave k{int(floor(p.x/256)),int(floor(p.y/256))};
 auto it=setores.find(k);if(it==setores.end())return 0;
 double ox=k.first*256.,oy=k.second*256.;
 for(auto &c:it->second)for(auto &t:c.malha){
  P a{ox+t.xy[0]/128.,oy+t.xy[1]/128.},b{ox+t.xy[2]/128.,oy+t.xy[3]/128.},d{ox+t.xy[4]/128.,oy+t.xy[5]/128.};
  if(pontoNoTri(p,a,b,d))return c.cor;
 }
 return 0;
}
bool quebraMar(P p);}namespace jardim {bool calcado(P p);}namespace marcos {bool pisoSobreAgua(P p);}namespace terreno {double relevoPista(P p);
double alturaSolo(P p){
 if(ponte_pensil::sobre(p))return ponte_pensil::cota(p)-relevo::altura(p);
 if(abs(p.x-bandeiras::centro.x)<32&&abs(p.y-bandeiras::centro.y)<32&&bandeiras::piso(p))
  return bandeiras::passeioArco(bandeiras::local(p))?.10:.064;
 if(jardim::calcado(p))return 0;
 if(quebraMar(p))return .03+relevoPista(p);
 if(double z;pistas::cota(p,z)||pistas::piso(p,z))return z;
 if(usarPng||setores.empty())return 0.;
 int ix=int(floor(p.x/256)),jy=int(floor(p.y/256));
 auto idx=obterIndice({ix,jy});
 if(!idx)return 0.;
 int gx=clamp(int((p.x-ix*256.)/16),0,15),gy=clamp(int((p.y-jy*256.)/16),0,15);
 for(uint16_t id:idx->grade[gy*16+gx]){
  const auto &t=idx->tris[id];
  if(!pontoNoTri(p,t.a,t.b,t.c))continue;
  if(t.cor==0x646266)return cotaRua;
  if(t.cor==0xe2c69d)return cotaAreia(p,distanciaMar(p));
  // Deques e pontes dos marcos têm o piso no nível da calçada, acima da água.
  if(t.cor==0x418c93)return marcos::pisoSobreAgua(p)?.05:lago(p)?-folgaLago:cotaMar;
 }
 return 0.;
}

// O chão deste ponto é a areia da praia?
bool areia(P p){
 if(usarPng||setores.empty()||jardim::calcado(p))return false;
 int ix=int(floor(p.x/256)),jy=int(floor(p.y/256));auto idx=obterIndice({ix,jy});if(!idx)return false;
 int gx=clamp(int((p.x-ix*256.)/16),0,15),gy=clamp(int((p.y-jy*256.)/16),0,15);
 for(uint16_t id:idx->grade[gy*16+gx]){const auto &t=idx->tris[id];if(pontoNoTri(p,t.a,t.b,t.c))return t.cor==0xe2c69d;}
 return false;
}

void desenharGuiasSetor(int i,int j,const vector<Camada> &camadas,bool morro){
 const vector<Triangulo> *via=nullptr,*praia=nullptr,*agua=nullptr;
 for(auto &c:camadas){
  if(c.cor==0x646266)via=&c.malha;
  if(c.cor==0xe2c69d)praia=&c.malha;
  if(c.cor==0x418c93)agua=&c.malha;
 }
 double ox=i*256.,oy=j*256.;
 auto zBase=[&](P q){return morro?relevo::altura(q):0.;};
 glDisable(GL_TEXTURE_2D);
 if(via){
  auto bordas=porchat::dividir(bordasCamada(*via),ox,oy);
  glBegin(GL_QUADS);
  for(auto &e:bordas){
   P a{ox+e.ax/128.,oy+e.ay/128.},b{ox+e.bx/128.,oy+e.by/128.},c{ox+e.cx/128.,oy+e.cy/128.};
   P ab=b-a;double l=ab.len();if(l<.04)continue;
   P n=ab.right()*(1./l);
   if(n.dot(c-a)>0)n=n*(-1); // Aponta da pista para a calçada.
   double za=zBase(a),zb=zBase(b);
   double luz=clamp(.82-.24*n.x-.16*n.y,.52,1.08);
   // Sarjeta escura junto ao pé do meio-fio para marcar o degrau no asfalto.
   color(0x343438);v(a,za+cotaRua+.002);v(b,zb+cotaRua+.002);
   color(0x5b5a5f);v(b-n*.30,zb+cotaRua+.002);v(a-n*.30,za+cotaRua+.002);
   // Espelho vertical chanfrado da guia de concreto (14 cm).
   P aTopo=a+n*.025,bTopo=b+n*.025;
   color(0xa29c8e,luz);v(a,za+cotaRua);v(b,zb+cotaRua);
   color(0xe7e0d2,luz);v(bTopo,zb+.008);v(aTopo,za+.008);
   // Topo da pedra de guia (meio-fio) de 19 cm.
   int bloco=((e.ax/128)+(e.ay/128))&1;
   color(bloco?0xeae3d4:0xdfd8c9,clamp(luz*.18+.86,.82,1.06));
   P aGuia=a+n*.21,bGuia=b+n*.21;
   v(aTopo,za+.008);v(bTopo,zb+.008);v(bGuia,zb+.008);v(aGuia,za+.008);
   color(0xc9c2b3,luz);
   v(aGuia,za+.008);v(bGuia,zb+.008);v(b+n*.23,zb+.001);v(a+n*.23,za+.001);
  }
  glEnd();
 }
 if(praia){
  auto bp=bordasCamada(*praia);
  vector<uint64_t> excluir;
  if(agua)for(auto &e:bordasCamada(*agua))excluir.push_back(e.chave);
  if(via)for(auto &e:bordasCamada(*via))excluir.push_back(e.chave);
  sort(excluir.begin(),excluir.end());
  glBegin(GL_QUADS);
  for(auto &e:bp){
   if(binary_search(excluir.begin(),excluir.end(),e.chave))continue;
   P a{ox+e.ax/128.,oy+e.ay/128.},b{ox+e.bx/128.,oy+e.by/128.},c{ox+e.cx/128.,oy+e.cy/128.};
   P ab=b-a;double l=ab.len();if(l<.04)continue;
   P n=ab.right()*(1./l);
   if(distanciaMar((a+b)*.5)<.03)continue; // A malha divide a linha d'água em arestas diferentes.
   if(n.dot(c-a)>0)n=n*(-1); // Aponta da areia para o jardim/calçadão.
   double za=zBase(a),zb=zBase(b),luz=clamp(.84-.22*n.x-.15*n.y,.56,1.08);
   // Muretinha baixa de contenção entre o jardim/calçadão e a areia fofa.
   color(0xa99f8c,luz);v(a,za-.18);v(b,zb-.18);
   color(0xebe3d1,luz);v(b+n*.02,zb+.025);v(a+n*.02,za+.025);
   color(0xefe8d8,clamp(luz*.15+.88,.85,1.06));
   v(a+n*.02,za+.025);v(b+n*.02,zb+.025);v(b+n*.19,zb+.025);v(a+n*.19,za+.025);
   color(0xcbc3b2,luz);
   v(a+n*.19,za+.025);v(b+n*.19,zb+.025);v(b+n*.21,zb+.001);v(a+n*.21,za+.001);
  }
  glEnd();
 }
 // Margens entre a terra e a água: cais de pedra na cidade, barranco no mato.
 if(agua){
  glBegin(GL_QUADS);
  for(auto &e:bordasCamada(*agua)){
   P a{ox+e.ax/128.,oy+e.ay/128.},b{ox+e.bx/128.,oy+e.by/128.},c{ox+e.cx/128.,oy+e.cy/128.};
   P ab=b-a;double l=ab.len();if(l<.04)continue;
   P n=ab.right()*(1./l);
   if(n.dot(c-a)>0)n=n*(-1); // Aponta da água para a terra.
   P meio=(a+b)*.5+n*.12;uint32_t cor=corSolo(meio);
   if(cor==0x418c93||cor==0xe2c69d)continue; // A praia já desce até a água.
   bool natural=cor==0x85984e||(cor==0xcdbda7&&(!via||via->size()<60)),rua=cor==0x646266;
   double topo=rua?cotaRua:0.,luz=clamp(.86+.22*n.x+.15*n.y,.56,1.08);
   int partes=max(1,int(ceil(l/8)));
   for(int k=0;k<partes;k++){
    P u=a+ab*(double(k)/partes),w=a+ab*(double(k+1)/partes);
    double zu=relevo::altura(u)+topo,zw=relevo::altura(w)+topo,fu=cotaAgua(u),fw=cotaAgua(w);
    double mu=min(zu,fu+.45),mw=min(zw,fw+.45);
    int alto=natural?0x7d7a52:0xb9b2a3,pe=natural?0x5d5238:0x6f6d60;
    color(pe,luz*.8);v(u,fu-.6);v(w,fw-.6);color(pe,luz);v(w,mw);v(u,mu);
    color(alto,luz*.86);v(u,mu);v(w,mw);color(alto,luz);v(w,zw);v(u,zu);
   }
  }
  glEnd();
 }
}

void desenharOndas(P olho,double tempo){
 if(usarPng||costaSetor.empty())return;
 int ix=int(floor(olho.x/256)),jy=int(floor(olho.y/256));
 glDisable(GL_TEXTURE_2D);
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 glDepthMask(GL_FALSE);
 glBegin(GL_QUADS);
 for(int u=ix-1;u<=ix+1;u++)for(int w=jy-1;w<=jy+1;w++){
  auto it=costaSetor.find({u,w});
  if(it==costaSetor.end())continue;
  for(auto &s:it->second){
   P meio=(s.a+s.b)*.5;
   if((meio-olho).len()>235)continue;
   double L=(s.b-s.a).len();
   int partes=max(1,int(ceil(L/5.)));
   for(int k=0;k<partes;k++){
    P a=s.a+(s.b-s.a)*(double(k)/partes),b=s.a+(s.b-s.a)*(double(k+1)/partes);
    double fa=tempo*1.32+(a.x+a.y)*.055,fb=tempo*1.32+(b.x+b.y)*.055;
    double sa=.5+.5*sin(fa),sb=.5+.5*sin(fb);
    double da=.35+3.4*sa,db=.35+3.4*sb;
    P pa0=a-s.normal*1.4,pb0=b-s.normal*1.4;
    P pa1=a+s.normal*da,pb1=b+s.normal*db;
    // A lâmina some nas duas bordas, sem uma faixa de espuma contínua.
    double z0=cotaMar+.012;
    glColor4d(.32,.68,.69,0);v(pa0,z0);v(pb0,z0);
    glColor4d(.32,.68,.69,.32);v(b,z0);v(a,z0);
    v(a,z0);v(b,z0);
    glColor4d(.40,.75,.74,0);
    v(pb1,cotaAreia(pb1,db)+.012);v(pa1,cotaAreia(pa1,da)+.012);
   }
  }
 }
 glEnd();
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}

void desenhar(P olho){
 int x=int(floor(olho.x/256)),y=int(floor(olho.y/256));
 for(auto it=listas.begin();it!=listas.end();){
  auto [i,j]=it->first;
  if(abs(i-x)<=2&&abs(j-y)<=2){++it;continue;}
#ifdef SANTOS_WEB
  gpu::apagar(it->second);
#else
  glDeleteLists(it->second,1);
#endif
  it=listas.erase(it);
 }
#ifdef __EMSCRIPTEN__
 // Prepare primeiro o chão sob a câmera, depois até dois setores por quadro.
 vector<pair<double,Chave>> novos;
 for(int i=x-2;i<=x+2;i++)for(int j=y-2;j<=y+2;j++){
  if(!setores.count({i,j})||listas.count({i,j}))continue;
  double dx=max(0.,abs(olho.x-i*256-128)-128);
  double dy=max(0.,abs(olho.y-j*256-128)-128);
  novos.push_back({dx*dx+dy*dy,{i,j}});
 }
 sort(novos.begin(),novos.end());
 for(size_t n=0;n<min(size_t(2),novos.size());n++)
  if(novos[n].first<=415*415)listas.emplace(novos[n].second,0);
#endif
 glDisable(GL_TEXTURE_2D);
 glDepthFunc(GL_LEQUAL);
 // A névoa bege da cidade formava uma faixa branca sobre o mar.
 // Desenhe a água em uma passagem própria, também no WebGL.
 glDisable(GL_FOG);glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,grain);
 glBegin(GL_TRIANGLES);
 for(int i=x-2;i<=x+2;i++)for(int j=y-2;j<=y+2;j++){
  auto setor=setores.find({i,j});if(setor==setores.end())continue;
  for(auto &c:setor->second)if(c.cor==0x418c93)
   for(auto &t:c.malha)for(int k=0;k<6;k+=2){
    P p{i*256+t.xy[k]/128.,j*256+t.xy[k+1]/128.};
    double raso=1.-clamp(distanciaMar(p)/42.,0.,1.);
    color(raso>.01?0x4b9a9e:0x3d868f,1.78+.18*raso);
    glTexCoord2d(p.x/16.,p.y/16.);v(p,cotaAgua(p));
   }
 }
 glEnd();glDisable(GL_TEXTURE_2D);glEnable(GL_FOG);
 for(bool morro:{false,true}){
 if(morro)glDisable(GL_FOG);
 for(int i=x-2;i<=x+2;i++)for(int j=y-2;j<=y+2;j++){
  double dx=max(0.,abs(olho.x-i*256-128)-128);
  double dy=max(0.,abs(olho.y-j*256-128)-128);
  if(dx*dx+dy*dy>415*415)continue;
  auto setor=setores.find({i,j});if(setor==setores.end())continue;
  if(morro!=relevo::inclinado(i,j))continue;
#ifdef __EMSCRIPTEN__
  if(!listas.count({i,j}))continue;
#endif
  GLuint &id=listas[{i,j}];
  if(id){glCallList(id);continue;}
  id=glGenLists(1);glNewList(id,GL_COMPILE_AND_EXECUTE);
  for(auto &c:setor->second){
   if(c.cor==0x418c93)continue;
   bool mata=morro&&relevo::vegetal(c.cor);
   bool via=c.cor==0x646266,areia=c.cor==0xe2c69d;
   bool passeio=c.cor==0xdedacf||c.cor==0xe5dfca;
   bool concreto=c.cor==0xd3ccc0; // Caminhos do jardim da orla.
   bool ciclovia=!morro&&(c.cor==0xb85f42||concreto);
   bool lajota=passeio||(!morro&&(c.cor==0xcdbda7||c.cor==0xabaea6));
   double nivelCamada=via?cotaRua:(c.cor==0xe5dfca?.002:c.cor==0xb85f42?.003:0.);
   vector<array<P,3>> mosaicos,lotes[pisos::tipos];
   if(mata){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,relevo::textura);}
   else if(areia){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,areiaTex);}
   else if(via){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,pisos::asfalto);}
   else if(ciclovia){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,pisos::cimento);}
   else if(lajota){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,lajotaTex);}
   glBegin(GL_TRIANGLES);
   if(via)color(0x666568,1.88);
   else if(!areia)color(c.cor);
   for(auto &t:c.malha){
    relevo::Poligono pts;
    for(int k=0;k<6;k+=2)pts[k/2]={i*256+t.xy[k]/128.,j*256+t.xy[k+1]/128.};
    if(passeio&&calcada::naOrla((pts[0]+pts[1]+pts[2])*(1./3))&&
       (!morro||relevo::altura(pts[0])+relevo::altura(pts[1])+relevo::altura(pts[2])==0)){
     mosaicos.push_back({pts[0],pts[1],pts[2]});continue;
    }
    if(passeio&&!morro)if(int tipo=pisos::tipoPasseio((pts[0]+pts[1]+pts[2])*(1./3));tipo&&!porchat::toca(pts[0],pts[1],pts[2])){
     lotes[tipo].push_back({pts[0],pts[1],pts[2]});continue;
    }
    if(porchat::toca(pts[0],pts[1],pts[2])&&!areia){
     porchat::fatiar(pts[0],pts[1],pts[2],via||passeio,[&](P a,P b,P d){
      for(P p:{a,b,d}){
       double z=relevo::altura(p)-(via||passeio?0:.12);
       if(via)glTexCoord2d(p.x/6.5,p.y/6.5);
       else if(lajota)glTexCoord2d(p.x/(passeio?2.4:4.8),p.y/(passeio?2.4:4.8));
       if(mata)relevo::mata(p,z,c.cor);
       v(p,z+nivelCamada);
      }
     });
     continue;
    }
    if(areia){
     for(int k=0;k<3;k++){
      P p=pts[k];
      verticeAreia(p,morro?relevo::altura(p):0.);
     }
     continue;
    }
    if(morro&&!via){
     relevo::recortar(pts,3,0,c.cor,nivelCamada);
     continue;
    }
    for(int k=0;k<3;k++){
     P p=pts[k];
     double z=(morro?relevo::altura(p):0.)+nivelCamada;
     if(via)glTexCoord2d(p.x/6.5,p.y/6.5);
     else if(ciclovia)glTexCoord2d(p.x/3.1,p.y/3.1);
     else if(lajota){
      double esc=passeio?2.4:4.8;
      glTexCoord2d(p.x/esc,p.y/esc);
     }
     v(p,z);
    }
   }
   glEnd();
   if(mata||areia||via||lajota||ciclovia)glDisable(GL_TEXTURE_2D);
   for(int tipo=1;tipo<pisos::tipos;tipo++)if(!lotes[tipo].empty()){
    auto acabamento=pisos::passeio(tipo,lajotaTex);
    glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,acabamento.textura);color(acabamento.cor);glBegin(GL_TRIANGLES);
    for(auto &tri:lotes[tipo])for(P p:tri){glTexCoord2d(p.x/acabamento.escala,p.y/acabamento.escala);v(p,nivelCamada);}
    glEnd();glDisable(GL_TEXTURE_2D);
   }
   if(!mosaicos.empty()){
    glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,calcada::textura);color(0xffffff);
    glBegin(GL_TRIANGLES);
    for(auto &tri:mosaicos)for(P p:tri)calcada::vertice(p,.002);
    glEnd();glDisable(GL_TEXTURE_2D);
   }
  }
  gramado::tapete(i,j);
  desenharGuiasSetor(i,j,setor->second,morro);
  glEndList();
 }
 }
 glEnable(GL_FOG);glDepthFunc(GL_LESS);
}
}
