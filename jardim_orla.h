// Canteiros, bancos e guias do jardim da orla, lidos de dados/jardim-orla.txt (gerado por jardim_orla.py).
// A ciclovia usa os mesmos desenhos, com dados/ciclovia-orla.txt (gerado por ciclovia_orla.py).
// O chão (gramado, caminhos e calçadão) faz parte de dados/terreno.bin e dados/grama.bin.
namespace orla {
struct Planta{const char *nome;int folha,clara;double altura;int flor;double flores,largura;};
// Cores e alturas pelas espécies que a Prefeitura cita no jardim.
const Planta plantas[]={
 {"dracena",0x7d1c43,0xe04a86,.62,0,0,.055},{"lirio",0x3f6b2a,0x7ca444,.55,0xffcf2e,9,.042},{"pingo",0x8f9a2a,0xd9dc55,.46,0,0,.075},
 {"anel",0x8f9a2a,0xd9dc55,.42,0,0,.075},{"biri",0x3d6a30,0x7a9b3c,.85,0xe8402a,4,.085},{"agapanto",0x3b6a33,0x6f9d4a,.5,0x7a7fe0,7,.04},
 {"coleus",0x5d1630,0xa2324c,.34,0,0,.08},{"margarida",0x4a7434,0x86a955,.32,0xfffdf2,14,.035},{"crino",0x386a35,0x6c9c4c,.6,0xf6f3ea,4,.05},
 {"forracao",0x7d8f2b,0xc4cb48,.34,0,0,.07}};
struct Canteiro{const Planta *planta;vector<P> pts;P a,b;};
struct Guia{char tipo;vector<P> pts;}; // v: vermelha, c: clara, k: de concreto, mais alta, na ciclovia
struct Tinta{int cor;vector<P> pts;};
struct Banco{P p;double frente;};
struct Coberta{bool quiosque;vector<P> pts,balcao,colunas;};
struct Quadra{vector<Coberta> cobertas;vector<Canteiro> canteiros;vector<Guia> guias;vector<Banco> bancos,luminarias;vector<vector<P>> relvas,gramados,pisos;vector<Tinta> tintas;GLuint base=0,cores=0,folhas=0;};
constexpr int lado=48;
map<pair<int,int>,Quadra> quadras;
pair<int,int> chave(P p){return {int(floor(p.x/lado)),int(floor(p.y/lado))};}
void carregar(const char *arquivo){
 ifstream f(arquivo);string linha,tipo,nome;
 while(getline(f,linha)){
  istringstream l(linha);l>>tipo;if(!l||tipo[0]=='#')continue;
  auto pontos=[&]{int n=0;l>>n;vector<P> v(max(0,min(n,5000)));for(P &p:v)l>>p.x>>p.y;if(!l)throw runtime_error("Jardim da orla inválido");return v;};
  if(tipo=="guia"){
   l>>nome;auto v=pontos();
   // Cada pedaço fica na quadra do seu começo.
   for(size_t i=0;i+1<v.size();){
    size_t j=i+1;auto k=chave(v[i]);while(j+1<v.size()&&chave(v[j])==k)j++;
    quadras[k].guias.push_back({nome[0],{v.begin()+i,v.begin()+j+1}});i=j;
   }
  }else if(tipo=="canteiro"){
   l>>nome;auto v=pontos();if(v.size()<3)continue;
   Canteiro c{nullptr,v,{1e9,1e9},{-1e9,-1e9}};
   for(auto &q:plantas)if(nome==q.nome)c.planta=&q;
   if(!c.planta)throw runtime_error("Planta desconhecida no jardim da orla: "+nome);
   for(P p:v){c.a={min(c.a.x,p.x),min(c.a.y,p.y)};c.b={max(c.b.x,p.x),max(c.b.y,p.y)};}
   quadras[chave((c.a+c.b)*.5)].canteiros.push_back(c);
  }else if(tipo=="coberta"){
   l>>nome;Coberta c{nome=="quiosque",pontos(),{},{}};size_t n=c.pts.size();if(n<3)continue;
   P meio;for(P p:c.pts)meio=meio+p*(1./n);
   if(c.quiosque)for(P p:c.pts)c.balcao.push_back(meio+(p-meio)*.62);
   // Colunas nas quinas e a cada cinco metros, recuadas para dentro da borda do telhado.
   double soma=0;for(size_t i=0;i<n;i++){P a=c.pts[i],b=c.pts[(i+1)%n];soma+=a.x*b.y-b.x*a.y;}
   double falta=0;
   for(size_t i=0;i<n;i++){
    P a=c.pts[i],b=c.pts[(i+1)%n],d=b-a;double t=d.len();if(t<1e-6)continue;d=d*(1/t);
    P dentro=d.right()*(soma>0?.4:-.4);
    for(;falta<t;falta+=5){
     P p=a+d*max(.4,min(t-.4,falta))+dentro;bool longe=true;for(P q:c.colunas)longe&=(p-q).len()>2;
     if(longe)c.colunas.push_back(p);
    }
    falta=c.quiosque?0:falta-t;
   }
   quadras[chave(meio)].cobertas.push_back(c);
  }else if(tipo=="relva"||tipo=="gramado"||tipo=="piso"){
   auto v=pontos();if(v.size()<3)continue;
   P meio;for(P p:v)meio=meio+p*(1./v.size());
   auto &q=quadras[chave(meio)];(tipo=="relva"?q.relvas:tipo=="piso"?q.pisos:q.gramados).push_back(v);
  }else if(tipo=="tinta"){
   l>>nome;auto v=pontos();if(v.size()!=4)continue;
   quadras[chave(v[0])].tintas.push_back({nome=="amarela"?0xd9a53a:nome=="vermelha"?0x7d2f2c:0xeee9dd,v});
  }else if(tipo=="banco"||tipo=="luminaria"){
   Banco b;l>>b.p.x>>b.p.y>>b.frente;if(!l)continue;
   auto &q=quadras[chave(b.p)];(tipo=="banco"?q.bancos:q.luminarias).push_back(b);
  }
 }
}
void carregar(){carregar("dados/jardim-orla.txt");carregar("dados/ciclovia-orla.txt");}
template<class F> bool vizinhas(P p,F f){
 auto [i,j]=chave(p);
 for(int a=i-1;a<=i+1;a++)for(int b=j-1;b<=j+1;b++)if(auto q=quadras.find({a,b});q!=quadras.end()&&f(q->second))return true;
 return false;
}
bool semTufo(P p){
 return vizinhas(p,[&](const Quadra &q){
  for(auto &c:q.canteiros)if(p.x>c.a.x&&p.x<c.b.x&&p.y>c.a.y&&p.y<c.b.y&&jardim::no(c.pts,p))return true;
  return false;
 });
}
bool colisao(P p,double r){
 if(p.y<4000||p.y>6600||p.x<-1200||p.x>3600)return false;
 return vizinhas(p,[&](const Quadra &q){
  for(auto &b:q.bancos){P d=p-b.p,f=dir(b.frente);if(hypot(max(0.,abs(d.dot(f))-.3),max(0.,abs(d.dot(f.right()))-.95))<r)return true;}
  for(auto &b:q.luminarias)if((p-b.p).len()<r+.08)return true;
  for(auto &c:q.cobertas){
   for(P d:c.colunas)if((p-d).len()<r+.14)return true;
   if(c.balcao.empty())continue;
   if(jardim::no(c.balcao,p))return true;
   for(size_t i=0;i<c.balcao.size();i++){
    P a=c.balcao[i],d=c.balcao[(i+1)%c.balcao.size()]-a;double t=max(0.,min(1.,(p-a).dot(d)/max(1e-9,d.dot(d))));
    if((p-a-d*t).len()<r)return true;
   }
  }
  return false;
 });
}
void guia(const Guia &g){
 bool concreto=g.tipo=='k';int topo=concreto?0xc9c2b4:g.tipo=='v'?0xb9504a:0xe6dccb;const double h=concreto?.15:.10,e=concreto?.08:.065;
 vector<P> n(g.pts.size());
 for(size_t i=0;i<n.size();i++){
  P d=g.pts[min(i+1,n.size()-1)]-g.pts[i?i-1:0];double c=d.len();n[i]=c>1e-6?d.right()*(e/c):P{0,0};
 }
 for(size_t i=0;i+1<n.size();i++){
  P a=g.pts[i],b=g.pts[i+1],l=a-n[i],m=b-n[i+1],o=a+n[i],q=b+n[i+1];
  color(topo);v(l,h);v(m,h);v(q,h);v(o,h);
  color(topo,.80);v(l,0);v(m,0);v(m,h);v(l,h);v(o,h);v(q,h);v(q,0);v(o,0);
 }
}
// Volume baixo de folhas com a terra em volta. De longe basta ele, com algumas flores.
void massa(const Canteiro &c,mt19937 &rng){
 P meio;for(P p:c.pts)meio=meio+p*(1./c.pts.size());
 size_t n=c.pts.size();double sinal=0;
 for(size_t i=0;i<n;i++){P a=c.pts[i],b=c.pts[(i+1)%n];sinal+=a.x*b.y-b.x*a.y;}
 vector<P> fora(n),dentro(n);
 for(size_t i=0;i<n;i++){
  P d=c.pts[(i+1)%n]-c.pts[(i+n-1)%n];double k=max(1e-6,d.len());P r=d.right()*((sinal>0?-1:1)/k);
  fora[i]=c.pts[i]+r*.17;dentro[i]=c.pts[i]-r*.12;
 }
 double h=c.planta->altura*.62;
 mapa::Area terra,copa;bool chao=mapa::triangular(terra,fora),cobre=mapa::triangular(copa,dentro);
 glBegin(GL_TRIANGLES);
 if(chao){color(0x76533a);for(auto &t:terra.tris)for(P p:t)v(p,.03);}
 glEnd();
 // A textura da grama dá grão às folhas verdes; nas roxas ela mancharia a cor.
 bool verde=c.planta->flor;
 if(verde){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,gramado::textura);}
 glBegin(GL_TRIANGLES);
 if(cobre)for(auto &t:copa.tris){
  if(verde)color(0xc4d8b4);else color(c.planta->folha,.92+.2*double(rng()%100)/100);
  for(P p:t){glTexCoord2d(p.x/2.1,p.y/2.1);v(p,h);}
 }
 glEnd();if(verde)glDisable(GL_TEXTURE_2D);glBegin(GL_TRIANGLES);
 for(size_t i=0;i<n;i++){
  size_t j=(i+1)%n;P a=c.pts[i],b=c.pts[j];
  color(c.planta->folha,.66);v(a,.03);v(b,.03);color(c.planta->folha,.95);v(dentro[j],h);
  color(c.planta->folha,.66);v(a,.03);color(c.planta->folha,.95);v(dentro[j],h);v(dentro[i],h);
 }
 glEnd();
}
template<class F> void espalhar(const Canteiro &c,double porMetro,mt19937 &rng,F f){
 double area=(c.b.x-c.a.x)*(c.b.y-c.a.y);auto s=[&]{return double(rng()&65535)/65536;};
 for(int k=0,total=int(area*porMetro);k<total;k++){
  P p{c.a.x+(c.b.x-c.a.x)*s(),c.a.y+(c.b.y-c.a.y)*s()};
  if(jardim::no(c.pts,p))f(p,s);
 }
}
// Poste baixo e escuro com duas placas claras que rebatem a luz.
// A pintura acompanha a pista, que sobe onde encosta no piso de um lugar.
double cotaTinta(const Tinta &t){
 P m=(t.pts[0]+t.pts[2])*.5;double z=0;
 for(double r:{0.,.7,1.4})for(int k=0;k<8;k++)z=max(z,terreno::alturaSolo(m+dir(k*PI/4)*r));
 return z+.042;
}
void luminaria(const Banco &b){
 glPushMatrix();glTranslated(b.p.x,b.p.y,0);glRotated(b.frente*180/PI,0,0,1);
 box(0,0,0,.13,.13,4.7,0x3b3f42);box(0,0,4.05,.2,.2,.12,0x2f3335);
 for(int s:{-1,1}){
  glPushMatrix();glTranslated(s*.34,0,4.5);glRotated(s*-20,0,1,0);
  box(0,0,0,.62,.8,.04,0xe6ddcd);box(0,0,-.05,.5,.1,.05,0x3b3f42);glPopMatrix();
 }
 glPopMatrix();
}
// Faixa de grama entre a guia da ciclovia e a calçada.
void relva(const vector<P> &pts,double h=.07,bool cimento=false){
 mapa::Area a;if(!mapa::triangular(a,pts))return;
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,cimento?::pisos::cimento:gramado::textura);color(cimento?0xdedacf:0xffffff,.95);glBegin(GL_TRIANGLES);
 for(auto &t:a.tris)for(P p:t){glTexCoord2d(p.x/2.1,p.y/2.1);v(p,h);}
 glEnd();glDisable(GL_TEXTURE_2D);if(h<.05)return;
 color(0xa99f90);glBegin(GL_QUADS);
 for(size_t i=0;i<pts.size();i++){P p=pts[i],q=pts[(i+1)%pts.size()];v(p,0);v(q,0);v(q,.07);v(p,.07);}
 glEnd();
}
void banco(const Banco &b){
 glPushMatrix();glTranslated(b.p.x,b.p.y,0);glRotated(b.frente*180/PI,0,0,1);
 box(0,0,.012,.95,2.15,.03,0xcfc9be);
 for(int s:{-1,1}){
  box(0,s*.72,.04,.56,.12,.38,0xb9b3a6);box(-.24,s*.72,.42,.12,.12,.42,0xb9b3a6);
  // Furo redondo da lateral de concreto.
  double y=s*.79;color(0x4a4640);glBegin(GL_TRIANGLE_FAN);glVertex3d(.02,y,.23);
  for(int i=0;i<=12;i++){double a=i*PI/6*s;glVertex3d(.02+.12*cos(a),y,.23+.12*sin(a));}glEnd();
 }
 for(int i=0;i<3;i++)box(-.12+i*.17,0,.42,.15,1.86,.05,0x6e3a2c);
 for(int i=0;i<2;i++)box(-.17,0,.56+i*.17,.05,1.86,.14,0x7a4231);
 glPopMatrix();
}
void parede(const vector<P> &pts,double z0,double z1,int cor){
 glBegin(GL_QUADS);
 for(size_t i=0;i<pts.size();i++){
  P a=pts[i],b=pts[(i+1)%pts.size()],d=b-a;color(cor,.82+.18*abs(d.x)/max(1e-6,d.len()));
  v(a,z0);v(b,z0);v(b,z1);v(a,z1);
 }
 glEnd();
}
void tampa(const vector<P> &pts,double z,int cor){
 mapa::Area a;if(!mapa::triangular(a,pts))return;
 color(cor);glBegin(GL_TRIANGLES);for(auto &t:a.tris)for(P p:t)v(p,z);glEnd();
}
// Quiosque com balcão fechado e varanda em volta, ou pergolado aberto. A forma do telhado vem do mapa; o resto é aproximado.
void coberta(const Coberta &c){
 double h=c.quiosque?3.2:2.9;int telhado=c.quiosque?0xd9d4c8:0x7a4b33;
 for(P p:c.colunas)box(p.x,p.y,0,.22,.22,h,c.quiosque?0xcfc9be:0x5f3a28);
 parede(c.pts,h,h+.3,c.quiosque?0xb9b3a6:0x6a402c);tampa(c.pts,h,c.quiosque?0xa9a498:0x573524);tampa(c.pts,h+.3,telhado);
 if(c.balcao.empty())return;
 parede(c.balcao,0,1.05,0x2f7a78);parede(c.balcao,1.05,1.13,0xe9e4d8);parede(c.balcao,1.13,2.35,0x39444a);parede(c.balcao,2.35,h,0xe9e4d8);
}
void desenhar(P olho,P frente){
 double alcance=economia?110:navegador?170:240,perto=economia?6:navegador?14:22;
 for(auto &[k,q]:quadras){
  P d=P{(k.first+.5)*lado,(k.second+.5)*lado}-olho;double longe=d.len();
  if(longe>alcance+lado*.7||d.dot(frente)<-lado)continue;
  if(!q.base){
   mt19937 rng(unsigned(k.first)*73856093u^unsigned(k.second)*19349663u);
   q.base=glGenLists(1);glNewList(q.base,GL_COMPILE);
   glBegin(GL_QUADS);for(auto &g:q.guias)guia(g);glEnd();
   for(auto &c:q.canteiros)massa(c,rng);
   for(auto &r:q.relvas)relva(r);
   for(auto &r:q.gramados)relva(r,.02);
   for(auto &r:q.pisos)relva(r,.018,true);
   glBegin(GL_QUADS);for(auto &t:q.tintas){color(t.cor);double z=cotaTinta(t);for(P p:t.pts)v(p,z);}glEnd();
   for(auto &b:q.bancos)banco(b);
   for(auto &b:q.luminarias)luminaria(b);
   for(auto &c:q.cobertas)coberta(c);
   glEndList();
   q.cores=glGenLists(1);glNewList(q.cores,GL_COMPILE);glBegin(GL_TRIANGLES);
   for(auto &c:q.canteiros){
    const Planta &t=*c.planta;
    // Pontas grandes e poucas: dão a cor do conjunto à distância.
    espalhar(c,t.flor?t.flores*.8:9,rng,[&](P p,auto s){
     P a=dir(s()*2*PI),l=a.right()*.1;double h=t.altura*(.66+.2*s());
     color(t.flor?t.flor:t.clara,.85+.2*s());v(p-l,h);v(p+l,h);v(p+a*.17,h+.06);
    });
   }
   glEnd();glEndList();
  }
  glCallList(q.base);if(q.canteiros.empty()&&q.relvas.empty())continue;
  if(longe>perto+lado*.5){glCallList(q.cores);continue;}
  if(!q.folhas){
   mt19937 rng(unsigned(k.first)*19349663u^unsigned(k.second)*83492791u);
   q.folhas=glGenLists(1);glNewList(q.folhas,GL_COMPILE);glBegin(GL_TRIANGLES);
   for(auto &r:q.relvas){
    // Capim mais alto que o do gramado, como nas fotos.
    Canteiro c{nullptr,r,{1e9,1e9},{-1e9,-1e9}};
    for(P p:r){c.a={min(c.a.x,p.x),min(c.a.y,p.y)};c.b={max(c.b.x,p.x),max(c.b.y,p.y)};}
    espalhar(c,16,rng,[&](P p,auto s){
     double giro=s()*2*PI,h=.13+.13*s();
     for(int i=0;i<2;i++){P a=dir(giro+i*2.4),l=a.right()*.022;color(0x3f6f2a);v(p-l,.06);v(p+l,.06);color(0x86ab48,.85+.3*s());v(p+a*.09,h);}
    });
   }
   for(auto &c:q.canteiros){
    const Planta &t=*c.planta;
    espalhar(c,t.flor?22:18,rng,[&](P p,auto s){
     double giro=s()*2*PI,h=t.altura*(.78+.4*s());
     for(int i=0;i<3;i++){
      P a=dir(giro+i*2*PI/3+.5*s()),l=a.right()*t.largura;double u=.10+.14*s();
      color(t.folha,.85);v(p-l*.6,t.altura*.3);v(p+l*.6,t.altura*.3);color(t.clara,.8+.3*s());v(p+a*u,h*(.85+.2*s()));
     }
    });
    if(t.flor)espalhar(c,t.flores,rng,[&](P p,auto s){
     double h=t.altura*(1.02+.3*s()),g=s()*PI;
     for(int i=0;i<3;i++){P a=dir(g+i*2*PI/3);color(t.flor,.9+.15*s());v(p,h-.02);v(p+a*.07+a.right()*.035,h+.03);v(p+a*.07-a.right()*.035,h+.03);}
    });
   }
   glEnd();glEndList();
  }
  glCallList(q.folhas);
 }
}
}
