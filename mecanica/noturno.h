// Luzes da cidade à noite: janelas, vitrines e faróis, somadas depois do escurecimento.
namespace noturno {
GLuint textura=0;
map<pair<int,int>,GLuint> listas;
void iniciar(){
 // Mosaico de 8 x 8 janelas. Cerca de um terço fica aceso, em tons diferentes.
 constexpr int N=512,M=64;
 vector<unsigned char> px(N*N*4,0);
 mt19937 rng(2121);
 const int tons[]={0xffc873,0xffd894,0xffe9c4,0xffb75e,0xdfe9ff,0x8fb4ff};
 for(int j=0;j<8;j++)for(int i=0;i<8;i++){
  bool acesa=rng()%100<36;int tom=tons[rng()%6];double forca=.55+.45*double(rng()%100)/100,cortina=.25+.5*double(rng()%100)/100;
  for(int y=0;y<M;y++)for(int x=0;x<M;x++){
   int k=4*((j*M+y)*N+i*M+x);px[k+3]=255;
   double u=(x+.5)/M,w=(y+.5)/M;
   if(!acesa||u<.28||u>.72||w<.32||w>.79||abs(u-.5)<.012)continue;
   double b=forca*(w>.79-.47*cortina?.62:1);
   for(int c=0;c<3;c++)px[k+c]=(unsigned char)(((tom>>(16-8*c))&255)*b);
  }
 }
 textura=gonzaga_osm::enviarTextura(px.data(),N);
}
void apagarLista(GLuint id){
#ifdef SANTOS_WEB
 gpu::apagar(id);
#else
 glDeleteLists(id,1);
#endif
}
GLuint montar(const Cell &cell){
 GLuint id=glGenLists(1);glNewList(id,GL_COMPILE);
 struct Vitrine{P a,b;double z;int tom;};vector<Vitrine> vitrines;
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);color(0xffffff);glBegin(GL_QUADS);
 for(auto &s:cell.houses){
  if(s.pts.size()<3)continue;
  P centro;double base=-1e9;
  for(P p:s.pts){centro=centro+p;base=max(base,relevo::altura(p));}
  centro=centro*(1./s.pts.size());base=max(base,relevo::altura(centro));
  auto modelo=gonzaga_osm::buscar(s);
  int ana=construcoes::tipoAna(s.name);P desvio=s.name=="regional"?P{}:inclinacaoOrla(s);
  unsigned semente=unsigned(abs(int(centro.x*13+centro.y*71)));
  P a=s.pts.back();
  for(size_t i=0;i<s.pts.size();i++){
   P b=s.pts[i],ab=b-a;double l=ab.len();
   if(l<1.5){a=b;continue;}
   P n=(ab*(1/l)).right();if(n.dot(a-centro)<0)n=n*(-1);
   double baixo=ana>=0?3:0,colunas=round(l/2),andares=max(1.,round(s.h/3.1));
   if(modelo){colunas=modelo->paredes[i].colunas;andares=gonzaga_osm::andares(modelo->paredes[i],*modelo,s.h);}
   else if(estuario::eh(s)){colunas=max(1.,round(l/3.05));andares=s.h>30?14:8;}
   else if(ana>=0){colunas=max(1.,round(l/3.4));andares=max(1.,andares-1);}
   // O térreo com loja já tem vitrine. Uma janela acesa ali disputaria o mesmo lugar.
   bool torre=estuario::eh(s);auto lojas=ana<0&&!torre&&s.h>=3.5?comercio::naParede(a,b):vector<pair<double,int>>{};int loja=!lojas.empty();double solo=loja?s.h/andares:baixo;
   double u=(semente/3+i*3)%8/8.,w=(semente/11+i)%8/8.;
   auto ponto=[&](P q,double z,double x,double y){glTexCoord2d(u+x/8,w+y/8);v(q+desvio*z+n*(torre?.18:.06),base+z);};
   ponto(a,solo,0,loja);ponto(b,solo,colunas,loja);ponto(b,s.h,colunas,andares);ponto(a,s.h,0,andares);
   for(auto [x,placa]:lojas)if((semente+placa)%5<3){P f=ab*(1/l),q=a+n*.17;vitrines.push_back({q+f*(x-comercio::meia),q+f*(x+comercio::meia),base,int((semente+placa)%3)});}
   a=b;
  }
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 glBegin(GL_QUADS);
 const int tons[]={0x8a6430,0x6f6a5c,0x7a4a2a};
 for(auto &q:vitrines){
  P d=q.b-q.a;
  color(tons[q.tom]);v(q.a+d*.05,q.z+.55);v(q.a+d*.95,q.z+.55);
  color(tons[q.tom],.55);v(q.a+d*.95,q.z+2.55);v(q.a+d*.05,q.z+2.55);
 }
 glEnd();glEndList();return id;
}
void ponto(P p,double z,double raio,int cor,double alfa){
 double r=(cor>>16)/255.,g=(cor>>8&255)/255.,b=(cor&255)/255.;P lado=campo.frente.right();
 for(int k=0;k<10;k++){
  glColor4d(r,g,b,alfa);v(p,z);glColor4d(r,g,b,0);
  for(int j:{k,k+1}){P d=dir(j*PI/5)*raio;v(p+lado*d.x,z+d.y);}
 }
}
void farois(P p,double a,double frente,double lado,double alto,double traseira,double alcance,double forca,bool freio){
 if(!campo.dentro(p,85)||!campo.visivel(p,alcance*.6+4))return;
 P f=dir(a),r=f.right();double chao=relevo::altura(p)+terreno::alturaSolo(p);
 bool duasRodas=lado<.01;double tras=duasRodas?.5:1;
 bool deFrente=(campo.olho-p).dot(f)>0;
 double some=clamp((85-(p-campo.olho).len())/25,0.,1.)*forca;
 for(int s:{-1,1}){
  if(s>0&&lado<.01)break;
  if(deFrente){ponto(p+f*frente+r*(s*lado),chao+alto,.62,0xfff0cf,.75*some);ponto(p+f*frente+r*(s*lado),chao+alto,.17,0xffffff,some);}
  else{ponto(p-f*traseira+r*(s*lado),chao+(duasRodas?.62:alto+.05),(freio?.55:.34)*tras,0xff2a18,(freio?.95:.6)*some);}
 }
 // Facho no asfalto, mais claro no centro.
 constexpr int N=6;
 auto q=[&](int i,int j){double t=double(i)/N;return p+f*(frente+.4+alcance*t)+r*(j*(lado*.7+.35+alcance*.17*t));};
 auto brilho=[&](int i,int j){double t=double(i)/N;return j?0.:.34*some*(1-t)*min(1.,t*5+.35);};
 for(int i=0;i<N;i++)for(int j:{-1,0})for(auto [x,y]:{pair<int,int>{i,j},{i,j+1},{i+1,j+1},{i,j},{i+1,j+1},{i+1,j}}){
  glColor4d(1,.90,.66,brilho(x,y));P c=q(x,y);v(c,relevo::altura(c)+chao-relevo::altura(p)+.055);
 }
}
void desenhar(const cidade::Tempo &t){
 double forca=max(t.noite,.7*t.chuva);
 glDisable(GL_FOG);glDepthMask(GL_FALSE);glEnable(GL_BLEND);
 if(t.noite>.04&&!usarPng){
  // Longe, a luz e a parede caem na mesma profundidade. O deslocamento evita que pisquem.
  glEnable(GL_POLYGON_OFFSET_FILL);glPolygonOffset(-2,-12);
  if(!textura)iniciar();
  int x=int(floor(campo.olho.x/64)),y=int(floor(campo.olho.y/64)),novas=4;
  glBlendFunc(GL_CONSTANT_ALPHA,GL_ONE);
  for(int i=x-3;i<=x+3;i++)for(int j=y-3;j<=y+3;j++){
   auto it=city.find({i,j});if(it==city.end()||it->second.houses.empty())continue;
   P meio{i*64.+32,j*64.+32};P d=meio-campo.olho;
   if(d.len()>210||d.dot(campo.frente)<-60||!it->second.list)continue;
   double fim=225,faixa=90;
   if(navegador){if(d.len()>=196||abs(d.dot(campo.frente.right()))>=d.dot(campo.frente)*1.1+85)continue;fim=196;faixa=70;}
   GLuint &id=listas[{i,j}];
   if(!id){if(novas--<=0)continue;id=montar(it->second);}
   glBlendColor(0,0,0,float(t.noite*clamp((fim-d.len())/faixa,0.,1.)*.92));
   glCallList(id);
  }
  glPolygonOffset(0,0);glDisable(GL_POLYGON_OFFSET_FILL);
  if(listas.size()>150)for(auto it=listas.begin();it!=listas.end();){
   if(abs(it->first.first-x)>5||abs(it->first.second-y)>5){if(it->second)apagarLista(it->second);it=listas.erase(it);}else ++it;
  }
 }
 glDepthMask(GL_FALSE);glBlendFunc(GL_SRC_ALPHA,GL_ONE);
 glBegin(GL_TRIANGLES);
 quebra_mar::luzes(campo.olho,t.noite,ponto);
 for(auto &c:traffic)farois(c.p,c.a,2.27,.62,.68,2.27,13,forca,c.freio);
 if(driving)farois(pos,angle,2.27,.62,.68,2.27,17,forca,braking);
 for(auto &b:fleet)farois(b.p,b.a,5.55,.95,.85,5.6,14,forca,b.velocity<.5);
 for(auto &m:motosRua)if(m.queda<=0)farois(m.p,m.f.angle(),.95,0,.92,.95,11,forca,m.freio);
 if(!online())for(auto &m:motosEletricas)if(m.queda<=0)farois(m.p,m.f.angle(),.7,0,.85,.75,8,forca,m.freio);
 if(!online()&&pedalando)farois(pos,angle,.75,0,.95,.8,estiloMontaria.tipo==MontariaBike?8:12,forca,estiloMontaria.freio);
 glEnd();glDepthMask(GL_TRUE);glDepthMask(GL_FALSE);
}
}
