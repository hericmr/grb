// Trajes dos moradores: dados/moradores.png e dados/trajes.txt, de gerar_moradores.py.
// Um traje é uma aparência a partir de `primeiroTraje`, aceita em qualquer lugar que receba `look`.
namespace trajes {
struct Acessorio{string nome;int cor=0xffffff,cor2=0xffffff;string tipo;};
struct Traje{string nome;int base=0;vector<Acessorio> acessorios;};
int hex(const string &s,int padrao){return s.size()==6&&s.find_first_not_of("0123456789abcdef")==string::npos?stoi(s,nullptr,16):padrao;}
const vector<Traje> &todos(){
 static const vector<Traje> lista=[]{
  vector<Traje> v;ifstream arq("dados/trajes.txt");string l;
  while(getline(arq,l)){
   if(l.empty()||l[0]=='#')continue;
   istringstream s(l);Traje t;s>>t.nome>>t.base;string q;
   while(s>>q){
    istringstream p(q);Acessorio a;string c;getline(p,a.nome,':');getline(p,c,':');a.cor=hex(c,0xffffff);
    getline(p,a.tipo);a.cor2=hex(a.tipo,a.cor);t.acessorios.push_back(a);
   }
   v.push_back(t);
  }
  if(v.empty())throw runtime_error("Faltam os trajes em dados/trajes.txt");
  return v;
 }();
 return lista;
}
int achar(const string &nome){
 auto &v=todos();for(size_t i=0;i<v.size();i++)if(v[i].nome==nome)return pessoas::primeiroTraje+int(i);
 return -1;
}
const Traje *de(int look){int i=look-pessoas::primeiroTraje;return i>=0&&i<int(todos().size())?&todos()[i]:nullptr;}
void bola(double x,double y,double z,double r,int c,int n=8){
 for(int k=0;k<4;k++){double a=-PI/2+k*PI/4,b=a+PI/4;cylinder({x,y},z+r*sin(a),z+r*sin(b),max(.001,r*cos(a)),max(.001,r*cos(b)),c,n);}
}
void vara(pessoas::Vetor a,pessoas::Vetor b,double r,double R,int c,int n=6){
 double x=b.x-a.x,y=b.y-a.y,z=b.z-a.z,h=hypot(x,y),l=hypot(h,z);if(l<1e-4)return;
 glPushMatrix();glTranslated(a.x,a.y,a.z);if(h>1e-6)glRotated(atan2(y,x)*180/PI,0,0,1);glRotated(atan2(h,z)*180/PI,0,1,0);
 cylinder({},0,l,r,R,c,n);glPopMatrix();
}
// Na cabeça: some junto com ela.
void naCabeca(const Acessorio &a){
 const string &n=a.nome;int c=a.cor;
 if(n=="chapeu"){
  bool panama=a.tipo=="panama",boina=a.tipo=="boina",palheta=a.tipo=="palheta";
  if(boina){cylinder({-.01,0},1.735,1.765,.125,.165,c,14);cylinder({-.02,.015},1.765,1.81,.165,.05,c,14);return;}
  double aba=a.tipo=="aba"?.30:.225;
  cylinder({},1.742,1.752,aba,aba*.98,c,18);cylinder({},1.735,1.742,.10,aba,c,18);
  cylinder({},1.752,palheta?1.835:1.86,.128,palheta?.126:.098,c,14);cylinder({},1.753,1.783,.131,.129,panama||palheta?0x1d1b20:a.cor2,14);
 }else if(n=="bone"){
  cylinder({-.005,0},1.70,1.78,.134,.112,c,12);cylinder({-.005,0},1.78,1.825,.112,.03,c,12);box(.165,0,1.715,.13,.17,.018,c);
 }else if(n=="viseira"){cylinder({-.005,0},1.70,1.735,.135,.134,c,12);box(.165,0,1.712,.12,.17,.016,c);
 }else if(n=="capacete"){cylinder({-.005,0},1.66,1.77,.142,.126,c,14);cylinder({-.005,0},1.77,1.84,.126,.03,c,14);
 }else if(n=="gorro"){cylinder({-.005,0},1.725,1.80,.128,.112,c,14);
 }else if(n=="turbante"){
  cylinder({-.01,0},1.70,1.76,.132,.152,c,14);cylinder({-.02,0},1.76,1.86,.152,.09,c,14);bola(.115,0,1.775,.045,a.cor2);
 }else if(n=="lenco"){
  cylinder({-.01,0},1.70,1.78,.133,.118,c,12);cylinder({-.01,0},1.78,1.825,.118,.03,c,12);box(-.14,0,1.55,.03,.14,.17,c);
 }else if(n=="veu"){
  cylinder({-.01,0},1.72,1.80,.135,.115,c,12);cylinder({-.01,0},1.80,1.83,.115,.03,c,12);box(-.13,0,1.38,.03,.26,.38,c);for(int s:{-1,1})box(-.05,s*.13,1.46,.15,.02,.28,c);
 }else if(n=="moicano"){for(int k=0;k<6;k++)box(.10-.045*k,0,1.77-.006*k*k*.6,.05,.022,.13-.008*abs(k-2),c);
 }else if(n=="oculos"){box(.118,0,1.655,.02,.17,.035,c);for(int s:{-1,1})box(.05,s*.103,1.668,.14,.008,.012,c);
 }else if(n=="oculos-grau"){
  for(int s:{-1,1}){for(double z:{1.648,1.69})box(.122,s*.042,z,.008,.06,.006,c);for(double e:{-.028,.028})box(.122,s*.042+e,1.65,.008,.006,.045,c);box(.06,s*.102,1.68,.13,.006,.007,c);}
 }else if(n=="mascara"){box(.112,0,1.56,.03,.13,.075,c);box(.128,.035,1.565,.03,.04,.04,0x5c6166);
 }else if(n=="flor"){bola(.03,.115,1.72,.035,c);bola(.03,.13,1.72,.014,0xf6d65a);
 }else if(n=="brincos"){for(int s:{-1,1})box(.0,s*.108,1.575,.012,.012,.055,c);}
}
// No corpo. As saias seguem as pernas quando a pessoa senta.
void noCorpo(const Acessorio &a,double sentar,double roda){
 const string &n=a.nome;int c=a.cor;
 if(n=="saia"){
  if(sentar>.5){box(.23,0,.82,.52,.36,.17,c);box(.47,0,.50,.05,.36,.34,c);box(.497,0,.50,.008,.37,.05,a.cor2);return;}
  double r=.25+.10*roda;const int N=16;
  auto anel=[&](double z0,double z1,double r0,double r1,int cor){
   glBegin(GL_QUAD_STRIP);
   for(int i=0;i<=N;i++){P d=dir(i*2*PI/N);double k=i%2?1.07:.95;color(cor,.86-.14*d.y-(i%2?0:.1));v(d*(r0*(1+(k-1)*.3)),z0);v(d*(r1*k),z1);}
   glEnd();
  };
  anel(1.0,.72,.165,.21,c);anel(.72,.32,.21,r,c);anel(.32,.24,r,r*1.03,a.cor2);
 }else if(n=="avental"){
  if(sentar>.5){box(.26,0,1.0,.42,.28,.012,c);return;}
  box(.135,0,1.02,.02,.24,.30,c);box(.15,0,.52,.02,.32,.50,c);box(-.14,0,1.0,.02,.12,.05,c);for(int s:{-1,1})box(0,s*.17,1.0,.28,.012,.03,c);
 }else if(n=="colar"){for(int k=0;k<9;k++){double t=PI*k/8;box(.095+.03*sin(t),.085*cos(t),1.44-.13*sin(t),.016,.016,.016,c);}
 }else if(n=="mochila"){box(-.20,0,1.0,.19,.30,.42,c);box(-.30,0,1.03,.06,.22,.20,a.cor2);for(int s:{-1,1})box(.115,s*.11,1.08,.015,.04,.34,0x23262b);
 }else if(n=="selete"){box(-.19,0,.86,.20,.36,.50,c);for(int s:{-1,1})box(.12,s*.11,.98,.015,.045,.44,0x23262b);box(.125,0,1.18,.015,.26,.04,0x23262b);
 }else if(n=="bolsa"){box(.02,.24,.82,.24,.08,.20,c);vara({.0,.24,1.02},{.02,-.05,1.46},.010,.010,c,4);
 }else if(n=="corda"){for(int s:{0,1})box(.12,-.05-s*.045,.62+s*.06,.02,.025,.30-s*.06,c);
 }else if(n=="radio"){box(.03,-.17,.98,.06,.03,.12,0x202328);box(.03,-.185,1.1,.012,.012,.12,0x202328);
 }else if(n=="camera"){box(.17,0,1.16,.07,.12,.08,c);cylinder({.21,0},1.17,1.23,.02,.02,0x4a4f56,7);for(int s:{-1,1})vara({.15f,s*.05f,1.24f},{.08f,s*.09f,1.45f},.006,.006,0x2a2c30,4);
 }else if(n=="apito"){box(.135,0,1.22,.02,.02,.035,c);
 }else if(n=="joelheira"){/* fica na perna: veja moradores.h */}
}
void vestir(int look,bool semCabeca=false,double sentar=0,double roda=0){
 auto t=de(look);if(!t)return;
 for(auto &a:t->acessorios)noCorpo(a,sentar,roda);
 if(!semCabeca)for(auto &a:t->acessorios)naCabeca(a);
}
}
