// Padrão de cores e malha dos morros, tirado da Ilha Urubuqueçaba.
// A textura das copas vem das fotos da ilha (gerar_morros.py). As copas têm
// volume, ficam sobre o relevo e respeitam ruas, trilhas, casas, areia e água.
bool arvoreSobreMarco(P p);
void cortarFolhas(double metros);
namespace morros {
GLuint textura=0;
void carregar(){if(!usarPng)textura=material("copa-morro",true);}
constexpr double metrosTextura=145;       // mesma escala das fotos na ilha. Junto ao jogador, metade.
constexpr double pisoCopa=4.2;            // altura livre sob as copas
constexpr P porchat{-3010,5410};          // a Ilha Porchat tem aparência própria
double suave(double a,double b,double x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3-2*x);}
// Quanto de mata cabe no ponto, só pela cota.
double verde(P p,double z){return z<5?0:suave(5,13,z)*suave(280,330,(p-porchat).len());}
double acaso(int i,int j,int k){
 unsigned h=unsigned(i)*374761393u^unsigned(j)*668265263u^unsigned(k)*2246822519u;
 h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&65535)/65536.;
}
double ondas(P p){return sin(p.x*.031+1.7*sin(p.y*.017))*cos(p.y*.027-1.3*sin(p.x*.013));}
// Copas arredondadas de tamanhos diferentes, com vãos entre elas. De 0 a 9,5 m.
double copa(P p){
 constexpr double lado=10;int i=int(floor(p.x/lado)),j=int(floor(p.y/lado));double h=0;
 for(int a=i-1;a<=i+1;a++)for(int b=j-1;b<=j+1;b++){
  P c{(a+.15+.7*acaso(a,b,1))*lado,(b+.15+.7*acaso(a,b,2))*lado};
  double r=6+3.4*acaso(a,b,3),d=(p-c).len()/r;
  if(d<1)h=max(h,4.4*acaso(a,b,4)+5.1*sqrt(1-d*d));
 }
 return h;
}
// Mesma luz do alto que gerar_ilha.py aplica na ilha, mais o escuro entre as copas.
void tinta(P p,double nx,double nz,double fresta,double alfa=1){
 // O fator .77 iguala a média das encostas à média medida na mata da ilha.
 double luz=.77*clamp(.80+.22*nz+.07*nx,.55,1.05)*(1-.42*fresta),tom=ondas(p);
 glColor4d(luz*(.97+.06*tom),luz*(.97+.02*tom),luz*(.94-.05*tom),alfa);
 glTexCoord2d(p.x/metrosTextura,p.y/metrosTextura);
}
// Nas laterais das copas a foto acompanha a altura. Vista de cima ela ficaria esticada.
struct Ponto{P p;double z,m,nx,nz,fresta;};
void face(const Ponto &a,const Ponto &b,const Ponto &c,double escala){
 P u=b.p-a.p,w=c.p-a.p;double uz=b.z-a.z,wz=c.z-a.z;
 double nx=abs(u.y*wz-uz*w.y),ny=abs(uz*w.x-u.x*wz),nz=abs(u.x*w.y-u.y*w.x);
 for(auto *q:{&a,&b,&c}){
  tinta(q->p,q->nx,q->nz,max(q->fresta,.8*(1-q->m)));
  bool lateral=max(nx,ny)>1.2*nz;
  glTexCoord2d((lateral&&nx>ny?q->p.y:q->p.x)/escala,(lateral?q->z:q->p.y)/escala);
  v(q->p,q->z);
 }
}
// Tudo que não é mata nem base clara: ruas, calçadas, trilhas, quadras, areia, água e casas.
struct Livre {
 vector<array<P,3>> tri;vector<const Shape*> casas;P lo,hi;
 static constexpr double alcance=12;
 bool toca(P a,P b)const{return b.x>lo.x&&a.x<hi.x&&b.y>lo.y&&a.y<hi.y;}
 Livre(P canto,double lado):lo(canto-P{alcance,alcance}),hi(canto+P{lado+alcance,lado+alcance}){
  for(int i=int(floor(lo.x/256));i<=int(floor(hi.x/256));i++)for(int j=int(floor(lo.y/256));j<=int(floor(hi.y/256));j++){
   auto s=terreno::setores.find({i,j});if(s==terreno::setores.end())continue;
   for(auto &c:s->second){
    if(relevo::vegetal(c.cor))continue;
    for(auto &t:c.malha){
     array<P,3> q;for(int k=0;k<3;k++)q[k]={i*256+t.xy[k*2]/128.,j*256+t.xy[k*2+1]/128.};
     if(toca({min({q[0].x,q[1].x,q[2].x}),min({q[0].y,q[1].y,q[2].y})},{max({q[0].x,q[1].x,q[2].x}),max({q[0].y,q[1].y,q[2].y})}))tri.push_back(q);
    }
   }
  }
  int ci=int(floor(canto.x/64)),cj=int(floor(canto.y/64));
  for(int i=ci-1;i<=ci+1;i++)for(int j=cj-1;j<=cj+1;j++)
   for(auto &s:edificacoes::setor(i,j).houses)if(!s.pts.empty()){
    P a=s.pts[0],b=a;for(P p:s.pts){a={min(a.x,p.x),min(a.y,p.y)};b={max(b.x,p.x),max(b.y,p.y)};}
    if(toca(a,b))casas.push_back(&s);
   }
 }
 double mata(P p)const{
  if(arvoreSobreMarco(p))return 0;
  double d=alcance;
  for(auto &t:tri){
   if(terreno::pontoNoTri(p,t[0],t[1],t[2]))return 0;
   for(int k=0;k<3;k++)d=min(d,(closest(p,t[k],t[(k+1)%3])-p).len());
  }
  for(auto *s:casas){
   if(s->inside(p))return 0;
   P a=s->pts.back();for(P b:s->pts){d=min(d,(closest(p,a,b)-p).len());a=b;}
  }
  return suave(2.5,11,d);
 }
};
constexpr int lado=64;
constexpr int niveis=3,partes[niveis]={32,16,8}; // malhas de 2, 4 e 8 m
struct Bloco{GLuint lista[niveis]={0,0,0};bool pronto[niveis]={false,false,false};};
map<pair<int,int>,Bloco> blocos;
void apagar(GLuint id){
 if(!id)return;
#ifdef SANTOS_WEB
 gpu::apagar(id);
#else
 glDeleteLists(id,1);
#endif
}
bool temMata(int bi,int bj){
 for(int i=0;i<=4;i++)for(int j=0;j<=4;j++){P p{bi*64.+i*16,bj*64.+j*16};if(verde(p,relevo::altura(p))>0)return true;}
 return false;
}
// Malha irregular como a da ilha, com triângulos de cerca de 2 m junto ao jogador.
GLuint gerar(int bi,int bj,int nivel){
 if(!temMata(bi,bj))return 0;
 const int n=partes[nivel];const double escala=nivel?metrosTextura:metrosTextura/2;const double passo=double(lado)/n;P canto{double(bi*lado),double(bj*lado)};
 Livre livre(canto,lado);
 vector<Ponto> pts((n+1)*(n+1));bool algum=false;
 for(int j=0;j<=n;j++)for(int i=0;i<=n;i++){
  P p=canto+P{i*passo,j*passo};bool borda=!i||!j||i==n||j==n;
  if(!borda)p=p+P{acaso(bi*n+i,bj*n+j,20+nivel)-.5,acaso(bi*n+i,bj*n+j,30+nivel)-.5}*(passo*.6);
  double chao=relevo::altura(p),m=verde(p,chao);if(m>0)m*=livre.mata(p);
  double h=copa(p);
  auto topo=[&](P q){return relevo::altura(q)+copa(q);};
  double gx=(topo(p+P{2,0})-topo(p-P{2,0}))/4,gy=(topo(p+P{0,2})-topo(p-P{0,2}))/4,l=sqrt(1+gx*gx+gy*gy);
  pts[i+j*(n+1)]={p,chao+m*(pisoCopa+h)-(1-m)*1.2,m,-gx/l,1/l,clamp(1-h/6.,0.,1.)};algum|=m>0;
 }
 if(!algum)return 0;
 // As bordas seguem sempre os pontos de 8 m, para as duas malhas se encontrarem sem fresta.
 const int salto=n/8;
 if(salto>1)for(int k=0;k<n;k++)if(k%salto)for(int lado=0;lado<4;lado++){
  int anda=lado<2?n+1:1,q=(lado==0?0:lado==1?n:lado==2?0:n*(n+1))+k*anda,a=q-(k%salto)*anda,b=a+salto*anda;
  double t=double(k%salto)/salto;pts[q].z=pts[a].z*(1-t)+pts[b].z*t;
 }
 GLuint id=glGenLists(1);glNewList(id,GL_COMPILE);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,textura);glBegin(GL_TRIANGLES);
 for(int j=0;j<n;j++)for(int i=0;i<n;i++){
  auto &a=pts[i+j*(n+1)],&b=pts[i+1+j*(n+1)],&c=pts[i+(j+1)*(n+1)],&d=pts[i+1+(j+1)*(n+1)];
  if(a.m+b.m+c.m+d.m==0)continue;
  if((i+j)&1){face(a,b,c,escala);face(c,b,d,escala);}else{face(a,b,d,escala);face(a,d,c,escala);}
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 // Troncos simples sustentam a mata para quem passa por baixo.
 if(nivel<2){
  // Nos mesmos lugares nas duas malhas de perto.
  glBegin(GL_QUADS);const int pulo=n/16;
  for(int b=1;b<16;b++)for(int a=1;a<16;a++){
   const int i=a*pulo,j=b*pulo;if(acaso(bi*16+a,bj*16+b,9)>.28)continue;
   auto &q=pts[i+j*(n+1)];if(q.m<.85)continue;
   double base=relevo::altura(q.p),r=.13+.12*acaso(bi*16+a,bj*16+b,10);
   for(int k=0;k<4;k++){
    P e=dir(k*PI/2)*r,f=dir((k+1)*PI/2)*r;color(0x6b5a48,.62+.1*k);
    v(q.p+e*1.5,base-.4);v(q.p+f*1.5,base-.4);v(q.p+f,q.z-.3);v(q.p+e,q.z-.3);
   }
  }
  glEnd();
 }
 glEndList();return id;
}
void desenhar(P olho,double folhas){
 if(usarPng||!textura)return;
 int si=int(floor(olho.x/256)),sj=int(floor(olho.y/256));
 for(auto it=blocos.begin();it!=blocos.end();){
  if(abs((it->first.first>>2)-si)<=3&&abs((it->first.second>>2)-sj)<=3){++it;continue;}
  for(GLuint id:it->second.lista)apagar(id);
  it=blocos.erase(it);
 }
#ifdef __EMSCRIPTEN__
 int novos=3;
#endif
 glDisable(GL_FOG);
 // Os mesmos setores que terreno::desenhar já preparou, para a mata nunca flutuar.
 for(int i=si-2;i<=si+2;i++)for(int j=sj-2;j<=sj+2;j++){
  double dx=max(0.,abs(olho.x-i*256-128)-128),dy=max(0.,abs(olho.y-j*256-128)-128);
  if(dx*dx+dy*dy>415*415||!terreno::listas.count({i,j}))continue;
  for(int a=i*4;a<i*4+4;a++)for(int b=j*4;b<j*4+4;b++){
   P meio{a*64.+32,b*64.+32};double d=(meio-olho).len();
   if(d>60&&!campo.visivel(meio,75,8))continue;
   auto &bloco=blocos[{a,b}];int nivel=d<75?0:d<170?1:2;
   if(!bloco.pronto[nivel]){
#ifdef __EMSCRIPTEN__
    if(novos<=0){
     for(GLuint id:bloco.lista)if(id){glCallList(id);break;}
     continue;
    }
#endif
    bloco.lista[nivel]=gerar(a,b,nivel);bloco.pronto[nivel]=true;
#ifdef __EMSCRIPTEN__
    if(temMata(a,b))novos--;
#endif
   }
   if(!bloco.lista[nivel])continue;
   bool corta=folhas>0&&d<50+folhas;
   if(corta)cortarFolhas(folhas);
   glCallList(bloco.lista[nivel]);
   if(corta)cortarFolhas(0);
  }
 }
 glEnable(GL_FOG);
}
}
