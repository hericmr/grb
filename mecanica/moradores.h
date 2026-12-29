// Gente própria de cada lugar, com roupa, gesto, rotina e fala. Substitui as figuras paradas dos modelos.
// Quem mora onde está em dados/moradores.txt; quem saiu dos modelos dos marcos, em dados/gente.txt.
// De perto, cada um se move quadro a quadro. De longe, usa poses prontas guardadas na placa de vídeo.
namespace moradores {
using pessoas::Extra;using pessoas::Vetor;using trajes::vara;using trajes::bola;
struct Quadro{Postura p;Extra e;double sobe=0,giro=0,roda=0,sentar=0;};
enum Acao {Parado,Conversa,Sentado,SentadoFala,Aplauso,AplausoDePe,Violao,Cavaquinho,Flauta,Pandeiro,Tambor,Berimbau,Danca,Samba,Capoeira,Pescar,Remendar,
 Varrer,Pintar,Grafite,Foto,Ler,Declamar,Rezar,Beber,BeberSentado,Servir,Celular,Vender,Regar,Alongar,Segurar,Remar,Vigiar,Incenso,Rock,PandeiroDePe,Aceno,Andar,Correr,Voar,Cao,totalAcoes};
const char *const nomes[totalAcoes]={"parado","conversa","sentado","sentado-fala","aplauso","aplauso-de-pe","violao","cavaquinho","flauta","pandeiro","tambor","berimbau","danca","samba","capoeira","pescar","remendar",
 "varrer","pintar","grafite","foto","ler","declamar","rezar","beber","beber-sentado","servir","celular","vender","regar","alongar","segurar","remar","vigiar","incenso","rock","pandeiro-em-pe","aceno","andar","correr","voar","cao"};
// Duração de cada ciclo, em segundos.
const double periodos[totalAcoes]={7,6,8,6,.62,.62,2,1.4,4,1,1,1.5,3,1.1,9,9,3,2.2,5,4,8,9,7,8,6,8,6,9,8,5,8,3,2.6,10,4,1.2,1,1.6,1.05,.72,90,4};
int acharAcao(const string &s){for(int i=0;i<totalAcoes;i++)if(s==nomes[i])return i;return -1;}
double mix(double a,double b,double k){return a+(b-a)*k;}
double suave(double a,double b,double x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3-2*x);}
// Sobe entre a e b, fica, e desce entre c e d.
double janela(double x,double a,double b,double c,double d){return suave(a,b,x)*(1-suave(c,d,x));}
bool sentado(int a){return a==Sentado||a==SentadoFala||a==Aplauso||a==Violao||a==Cavaquinho||a==Flauta||a==Pandeiro||a==BeberSentado||a==Remendar||a==Remar;}
// Só estas largam o que fazem para acenar a quem chega.
bool sociavel(int a){return a==Parado||a==Conversa||a==Vigiar||a==Vender||a==Varrer||a==Beber||a==Celular;}
bool musica(int a){return a==Violao||a==Cavaquinho||a==Flauta||a==Pandeiro;}
Quadro quadro(int acao,double f,int v){
 Quadro q;auto &p=q.p;auto &e=q.e;const double t=f*2*PI,s=sin(t),c=cos(t),s2=sin(2*t);const int L=v&1,O=1-L; // lado em destaque
 auto braco=[&](int i,double ombro,double cotovelo,double abre=0,double cruza=0){p.braco[i]=ombro;p.cotovelo[i]=cotovelo;e.abre[i]=abre;e.cruza[i]=cruza;};
 if(sentado(acao)){
  q.sentar=1;p.abaixar=.40;for(int i:{0,1}){p.coxa[i]=-86;p.joelho[i]=84;e.perna[i]=6;braco(i,-30,-42,4,10);}
  e.inclina=2;
 }else{for(int i:{0,1}){braco(i,3+1.5*s,-9,7);e.perna[i]=3;}e.inclina=.8*s;}
 switch(acao){
 case Parado:
  // Troca o peso de perna e olha em volta.
  p.coxa[L]=-7;p.joelho[L]=12;e.vira=34*janela(f,.12,.2,.38,.46)-30*janela(f,.6,.68,.84,.93);e.torce=e.vira*.18;
  if(v&2)braco(O,-24,-88,2,38);else if(v&4)for(int i:{0,1})braco(i,26,-34,6,-18);break;
 case Conversa:
  braco(L,-34+15*s,-58+18*s2,10+7*c,8*s);braco(O,-8+8*janela(f,.4,.5,.7,.8)*-4,-22-40*janela(f,.4,.5,.7,.8),8);
  e.acena=5*s2;e.vira=9*s;p.coxa[O]=-5;p.joelho[O]=9;break;
 case Sentado:
  p.joelho[L]=84+7*abs(sin(4*t))*(f>.3);e.vira=(v&2?-24:24)*janela(f,.5,.57,.72,.8);e.acena=3+2.5*sin(4*t);e.inclina=2+2*s;e.torce=2.5*sin(2*t);
  if(v&4)braco(O,-44,-104,4,30);break;
 case SentadoFala:braco(L,-46+12*s,-62+20*s2,8,8*c);e.vira=14*s;e.acena=4*s2;e.inclina=5+3*s;break;
 case Aplauso:case AplausoDePe:{
  double k=.5+.5*c;for(int i:{0,1})braco(i,-46,-62,14*k-4,26-17*k);e.acena=2*s;break;}
 case Violao:braco(0,-16+3*s,-82+16*s2,26,34);braco(1,-40+1.5*s,-74,38,4);e.acena=8+4*s;e.vira=12+4*s;e.torce=4*s;p.joelho[0]=84-6*max(0.,s2);break;
 case Cavaquinho:braco(0,-24,-86+18*s2,16,36);braco(1,-44,-84,22,8);e.acena=5+4*s2;e.torce=5*s;e.vira=8;p.joelho[0]=84-8*max(0.,s2);break;
 case Flauta:braco(0,-66+3*s,-88,30,18);braco(1,-60+3*s,-96,-4,40);e.vira=-8;e.acena=3+5*s;e.torce=7*s;e.inclina=3+5*sin(t+.6);break;
 case Pandeiro:braco(1,-34+4*s2,-74,6,18);braco(0,-32,-68+24*s2,2,28+6*s2);e.acena=6*s2;e.torce=6*s;p.joelho[0]=84-9*max(0.,s2);break;
 case Tambor:{ // Uma mão desce enquanto a outra sobe, com o corpo no balanço.
  for(int i:{0,1}){double k=.5+.5*sin(t*(v&2?2:1)+i*PI);braco(i,-30-42*k,-44-26*k,14,14);}
  p.coxa[0]=-9*max(0.,s);p.joelho[0]=20*max(0.,s);p.coxa[1]=-9*max(0.,-s);p.joelho[1]=20*max(0.,-s);e.torce=7*s;e.vira=5*s;e.acena=4+4*s2;q.sobe=.012*abs(s);break;}
 case Berimbau:braco(1,-62,-58,8,12);braco(0,-46,-62+16*s2,12,24);e.acena=5*s;e.torce=5*s;p.coxa[0]=-5-5*s;p.joelho[0]=10+8*s;break;
 case Danca:{ // Giro largo com os braços abertos e a saia rodando.
  q.giro=360*suave(.5,.95,f);q.roda=1.1*janela(f,.45,.6,.88,1);
  braco(0,-30-30*s,-26,52+18*s);braco(1,-30+30*s,-26,52-18*s);for(int i:{0,1}){double k=max(0.,i?s2:-s2);p.coxa[i]=-20*k;p.joelho[i]=42*k;}e.torce=12*s;e.inclina=6*c;q.sobe=.02*abs(s2);break;}
 case Samba:{
  for(int i:{0,1}){double k=max(0.,i?s2:-s2);p.coxa[i]=-19*k+8*(1-k);p.joelho[i]=34*k+4;braco(i,-34+20*(i?s:-s),-70,20);}e.torce=11*s;e.vira=-8*s;q.sobe=.018*abs(s2)-.02;q.roda=.35*abs(s);break;}
 case Capoeira:{
  // Ginga; depois um solta a meia-lua e o outro desce na esquiva. O ciclo troca os papéis.
  double g=fmod(f+(v&1?.5:0),1.),b=sin(g*2*PI*6),chute=janela(g,.30,.36,.42,.49),desce=janela(g,.80,.85,.93,.99);
  for(int i:{0,1}){double k=i?b:-b;p.coxa[i]=-20-20*k;p.joelho[i]=42+20*max(0.,k)-12*k;braco(i,-40-34*k,-84,10,20);e.perna[i]=9;}
  p.abaixar=.09;e.torce=17*b;e.inclina=16;
  if(chute>0){q.giro=360*suave(.30,.49,g);p.coxa[1]=mix(p.coxa[1],-98,chute);p.joelho[1]=mix(p.joelho[1],2,chute);e.perna[1]=26*chute+9;p.coxa[0]=mix(p.coxa[0],-6,chute);p.joelho[0]=mix(p.joelho[0],16,chute);p.abaixar=mix(.09,.01,chute);e.inclina=mix(16,-26,chute);e.abre[0]=50*chute;e.abre[1]=55*chute;}
  if(desce>0){for(int i:{0,1}){p.coxa[i]=mix(p.coxa[i],-104,desce);p.joelho[i]=mix(p.joelho[i],136,desce);}p.abaixar=mix(.09,.56,desce);e.inclina=mix(16,34,desce);e.abre[0]=36*desce;}
  break;}
 case Pescar:{ // Espera, dá um tranco e recolhe a linha.
  double k=janela(f,.62,.66,.74,.82),r=janela(f,.74,.78,.95,1);braco(0,-44-26*k,-46+6*s,2,20);braco(1,-58-22*k,-38+9*sin(12*t)*r,2,16);e.inclina=5-13*k+.8*s;e.acena=8;e.vira=16*janela(f,.2,.27,.45,.52);p.coxa[1]=-16;p.joelho[1]=14;p.coxa[0]=10;break;}
 case Remendar:p.abaixar=.46;p.coxa[0]=p.coxa[1]=-92;p.joelho[0]=72;p.joelho[1]=96;braco(0,-42+13*s,-66-16*s,4,20-12*c);braco(1,-38,-64+3*s,2,18);e.inclina=15;e.acena=19+3*s;break;
 case Varrer:braco(0,-44+10*s,-44,2,30+16*s);braco(1,-26+12*s,-40,2,28+16*s);e.inclina=11;e.torce=18*s;e.acena=15;p.coxa[0]=-12*s;p.coxa[1]=12*s;p.joelho[0]=p.joelho[1]=8;break;
 case Pintar:braco(0,-72+9*sin(3*t),-28+10*sin(5*t),2,8+12*s);braco(1,-34,-84,6,18);e.vira=8*s;e.acena=5*janela(f,.7,.76,.9,1)*2;e.inclina=5+4*s;break;
 case Grafite:braco(0,-96+26*s,-14,10*c,26*c);braco(1,2,-14,8);e.inclina=5;e.torce=10*c;e.acena=-8*s;p.coxa[1]=-9*c;p.joelho[1]=8;break;
 case Foto:{double k=janela(f,.08,.16,.86,.94);for(int i:{0,1})braco(i,-62*k,-74*k-9*(1-k),4,24*k);e.vira=10*sin(2*t)*k;e.torce=e.vira;e.inclina=-3*k;p.abaixar=.10*janela(f,.45,.55,.7,.8);for(int i:{0,1}){p.coxa[i]=-p.abaixar*330;p.joelho[i]=p.abaixar*640;}break;}
 case Ler:for(int i:{0,1})braco(i,-36,-70+(i==0?-9*janela(f,.45,.48,.52,.56):0),0,20);e.acena=20+2*s;p.coxa[L]=-6;p.joelho[L]=10;break;
 case Declamar:braco(0,-52-44*janela(f,.1,.2,.35,.46)-30*janela(f,.6,.7,.82,.92),-18,24+18*s);braco(1,-40,-74,2,20);e.acena=-7+8*s;e.vira=22*s;e.torce=9*s;e.inclina=-2+4*s2;p.coxa[1]=-10;p.joelho[1]=8;break;
 case Rezar:for(int i:{0,1})braco(i,-34,-92,-2,31);e.acena=22+3*s;e.inclina=5+1.2*s;break;
 case Beber:{double k=janela(f,.3,.4,.5,.6);braco(0,-34-34*k,-66-46*k,2,16+12*k);e.acena=-13*k+3*s2;braco(1,2,-12,8);p.coxa[L]=-7;p.joelho[L]=11;e.vira=22*janela(f,.68,.74,.9,.97);break;}
 case BeberSentado:{double k=janela(f,.35,.43,.5,.58);braco(0,-46-24*k,-52-54*k,2,12+14*k);e.acena=-11*k;e.vira=-20*janela(f,.65,.71,.88,.95);braco(1,-42,-50+9*s2*(k<.1),4,16);break;}
 case Servir:braco(1,-40,-96,14,4);braco(0,-18-26*janela(f,.4,.5,.7,.8),-26,8);e.vira=26*s;e.inclina=2+9*janela(f,.4,.5,.7,.8);break;
 case Celular:braco(0,-38,-86+3*sin(6*t),0,24);braco(1,2,-12,7);e.acena=23-26*janela(f,.7,.75,.86,.93);e.vira=24*janela(f,.7,.75,.86,.93);p.coxa[L]=-8;p.joelho[L]=13;break;
 case Vender:{double k=janela(f,.1,.2,.38,.48);braco(0,-50*k-6,-24-20*k,16*k+6);braco(1,-24-46*janela(f,.55,.65,.8,.9),-70,6,12);e.acena=-4*k;e.vira=28*s;break;}
 case Regar:braco(0,-46+6*s,-22,4,12);braco(1,-20,-40,4,14);e.inclina=13;e.acena=15;e.torce=17*s;break;
 case Alongar:{double k=janela(f,.05,.2,.4,.5),m=janela(f,.55,.68,.85,.96);braco(0,-164*k,-10,6);braco(1,-164*k,-10,6);e.inclina=62*m;for(int i:{0,1})p.braco[i]-=60*m;e.acena=-9*k;p.coxa[1]=-18*k;p.coxa[0]=16*k;break;}
 case Segurar:for(int i:{0,1})braco(i,-150+6*s,-24,18+5*c);e.acena=-9;e.inclina=-4+4*s;p.coxa[0]=-10+4*s;p.joelho[0]=14;p.coxa[1]=12;break;
 case Remar:{p.abaixar=.58;for(int i:{0,1}){p.coxa[i]=-92;p.joelho[i]=52;}braco(0,-58-22*c,-34,2,24);braco(1,-72-20*c,-30,4,18);e.torce=16*s;e.inclina=9+11*c;break;}
 case Vigiar:for(int i:{0,1})braco(i,24,-52,16,-20);e.vira=46*s;e.torce=11*s;if(f>.62&&f<.9){double k=janela(f,.62,.68,.82,.9);braco(0,-74*k,-104*k-9,18*k,16*k);}break;
 case Incenso:braco(0,-46+16*s,-32,4,14);braco(1,-22,-62,4,16);e.torce=12*sin(t*.5*2);e.acena=9;break;
 case Rock:e.acena=17*s;e.inclina=9+7*s;braco(0,-118+12*s,-30,12);braco(1,-14,-40,10);for(int i:{0,1}){p.coxa[i]=-7-5*s;p.joelho[i]=15+9*s;}p.abaixar=.02;break;
 case PandeiroDePe:braco(1,-34+4*s2,-74,6,18);braco(0,-32,-68+24*s2,2,28+6*s2);e.acena=5*s2;e.torce=8*s;for(int i:{0,1}){double k=max(0.,i?s:-s);p.coxa[i]=-9*k;p.joelho[i]=20*k;}q.sobe=.012*abs(s);break;
 case Aceno:braco(0,-156,-26,22+20*s);e.vira=0;e.acena=-3;break;
 case Andar:case Correr:p=misturar(t,1,acao==Correr?1:0,0,0);e.torce=5*s;q.sobe=(acao==Correr?.05:.015)*abs(s);q.roda=.25;break;
 }
 // O índice 1 é o lado direito do corpo: troca os lados para a mão 0 acima ser a direita.
 for(auto par:{&p.coxa[0],&p.joelho[0],&p.braco[0],&p.cotovelo[0]})swap(par[0],par[1]);
 for(auto par:{&e.abre[0],&e.cruza[0],&e.perna[0]})swap(par[0],par[1]);
 e.vira=-e.vira;e.torce=-e.torce;q.giro=-q.giro;
 return q;
}
// ------------------------------------------------------------------ objetos nas mãos
enum Objeto {Nada,OViolao,OCavaquinho,OFlauta,OPandeiro,OTambor,OSurdo,OBerimbau,OVara,ORede,OVassoura,OSpray,OPincel,OCaneca,OCelular,OLivro,OBandeja,ORegador,ORemo,OIncenso,OFlores,OPrancha,OCachorro,OGuardaSol,OSkate,OCarrinho,OCavalo,OCavaleiro,OSacola,OGuardaChuva,OCafe,OIsopor,totalObjetos};
const char *const nomesObjeto[totalObjetos]={"-","violao","cavaquinho","flauta","pandeiro","tambor","surdo","berimbau","vara","rede","vassoura","spray","pincel","caneca","celular","livro","bandeja","regador","remo","incenso","flores","prancha","cachorro","guarda-sol","skate","carrinho","cavalo","cavaleiro","sacola","guarda-chuva","cafe","isopor"};
int acharObjeto(const string &s){for(int i=0;i<totalObjetos;i++)if(s==nomesObjeto[i])return i;return 0;}
int objetoPadrao(int a){
 switch(a){case Violao:return OViolao;case Cavaquinho:return OCavaquinho;case Flauta:return OFlauta;case Pandeiro:return OPandeiro;case Tambor:return OTambor;case Berimbau:return OBerimbau;case Pescar:return OVara;
  case Remendar:return ORede;case Varrer:return OVassoura;case Grafite:return OSpray;case Pintar:return OPincel;case Beber:case BeberSentado:return OCaneca;case Foto:case Celular:return OCelular;case Ler:case Declamar:return OLivro;
  case Servir:return OBandeja;case Regar:return ORegador;case Remar:return ORemo;case Incenso:return OIncenso;}
 return Nada;
}
// Disco com o eixo para a frente, como o tampo de um violão.
void disco(double x,double y,double z,double r,double esp,int c,int n=14){glPushMatrix();glTranslated(x,y,z);glRotated(90,0,1,0);cylinder({},0,esp,r,r,c,n);glPopMatrix();}
void segurar(int o,const Quadro &q,int cor,double f){
 if(!o)return;
 Vetor D=pessoas::mao(q.p,q.e,1),E=pessoas::mao(q.p,q.e,0);auto em=[](Vetor a,double x,double y,double z){return Vetor{float(a.x+x),float(a.y+y),float(a.z+z)};};
 auto entre=[](Vetor a,Vetor b,double k){return Vetor{float(a.x+(b.x-a.x)*k),float(a.y+(b.y-a.y)*k),float(a.z+(b.z-a.z)*k)};};
 switch(o){
 case OViolao:case OCavaquinho:{
  bool g=o==OViolao;double k=g?1:.62,z=g?1.0:1.10,x=.155;int m=cor>=0?cor:g?0xb8742e:0xc98a44;
  disco(x,.10*k,z-.02,.185*k,.085,m);disco(x,-.10*k,z+.03,.14*k,.085,m);disco(x+.086,-.03*k,z+.01,.05*k,.004,0x1c1410,10);
  vara({float(x+.07),float(-.16*k),float(z+.05)},{float(x+.07),float(-.66*k),float(z+.20)},.021,.019,0x3a2418,5);
  vara({float(x+.07),float(-.66*k),float(z+.20)},{float(x+.05),float(-.80*k),float(z+.24)},.032,.03,0x2a1a12,5);break;}
 case OFlauta:vara({.13f,-.05f,1.555f},{.17f,.52f,1.50f},.012,.012,0xd9dcdf,6);break;
 case OPandeiro:{Vetor m=em(E,.06,.06,.05);glPushMatrix();glTranslated(m.x,m.y,m.z);glRotated(-28+14*sin(f*4*PI),0,1,0);cylinder({},-.03,.03,.155,.155,0xa8502a,14);cylinder({},.03,.034,.145,.145,0xf0ead8,14);for(int k=0;k<5;k++){P p=dir(k*1.257)*.158;box(p.x,p.y,-.014,.02,.05,.028,0xe2c45a);}glPopMatrix();break;}
 case OTambor:case OSurdo:{
  bool s=o==OSurdo;double r=s?.27:.19,h=s?.50:.34,x=.36,z=.62+(s?-.10:.02);int c=cor>=0?cor:0xd8402f;cylinder({x,0},z,z+h,r,r,c,16);cylinder({x,0},z+h-.03,z+h+.004,r*1.04,r*1.04,0xd9dcdd,16);cylinder({x,0},z+h+.004,z+h+.008,r*.95,r*.95,0xf4f0e2,16);cylinder({x,0},z-.01,z+.03,r*1.04,r*1.04,0xd9dcdd,16);
  for(int k=0;k<8;k++){P p=P{x,0}+dir(k*PI/4)*(r*1.03);box(p.x,p.y,z,.014,.014,h,0xe8c65a);}
  vara({.02f,.12f,1.46f},{float(x-.1),float(.1),float(z+h)},.014,.014,0xf4f2ea,4);
  for(Vetor m:{D,E}){Vetor b=em(m,.17,0,-.05);vara(m,b,.010,.012,0xd9b48a,5);if(s)bola(b.x,b.y,b.z,.035,0xf4f2ea,6);}break;}
 case OBerimbau:{
  Vetor b=em(E,.03,0,-.42);double alto=1.62;Vetor ant=b;const int N=9;
  for(int k=1;k<=N;k++){double u=double(k)/N;Vetor n{float(b.x+.20*sin(PI*u)*.9),b.y,float(b.z+alto*u)};vara(ant,n,.014,.013,0xa8743a,5);ant=n;}
  vara(b,ant,.003,.003,0xe6e6e0,3);bola(E.x-.10,E.y,E.z-.12,.095,0xc08a4a,10);vara(D,em(D,.22,-.10,.06),.006,.004,0xd9b48a,4);break;}
 case OVara:{Vetor a=entre(D,E,-.35),m=entre(D,E,.5);double k=q.e.inclina<0?.25:0;Vetor ponta{float(m.x+2.35-k),float(m.y+.05),float(m.z+1.15+k*2)};vara(a,ponta,.017,.004,0x8a6a3a,5);vara(ponta,{float(ponta.x+1.1),ponta.y,-.9f},.0025,.0025,0xe6eef0,3);cylinder({ponta.x+1.1,ponta.y},-.42,-.34,.03,.03,0xd8402f,6);break;}
 case ORede:{
  glBegin(GL_LINES);color(cor>=0?cor:0xdfe6d8);
  auto pt=[&](int i,int j){double u=i/9.,w=j/9.;double x=.18+u*1.05,y=(w-.5)*(.5+u*.9);double z=u<.32?.80-u*.5+.02*sin(i*2+j):max(.42,.64-(u-.32)*2.2)-.40*suave(.32,.62,u)+.40+.02*sin(i+j*2.);glVertex3d(x,y,z-.02);};
  for(int i=0;i<10;i++)for(int j=0;j<10;j++){if(i<9){pt(i,j);pt(i+1,j);}if(j<9){pt(i,j);pt(i,j+1);}}
  glEnd();for(int j=0;j<6;j++)bola(1.18,-.62+j*.25,.44,.035,0xe8641e,6);break;}
 case OVassoura:{Vetor chao{.62f,float(-.42*sin(f*2*PI)),.05f},topo{float(D.x+(D.x-chao.x)*.22),float(D.y+(D.y-chao.y)*.22),float(D.z+(D.z-chao.z)*.22)};vara(topo,chao,.013,.013,0xb98a4a,5);cylinder({chao.x,chao.y},.0,.22,.13,.03,0xc9a24a,8);break;}
 case OSpray:{Vetor m=em(D,.03,0,.02);cylinder({m.x,m.y},m.z-.07,m.z+.09,.032,.032,cor>=0?cor:0x2f6fb0,8);cylinder({m.x,m.y},m.z+.09,m.z+.12,.016,.012,0xf4f2ea,6);
  for(int k=1;k<4;k++)bola(m.x+.09*k,m.y+.01*sin(k*9+f*40),m.z+.10+.012*k*sin(k*5+f*60),.012+.012*k,cor>=0?cor:0x2f6fb0,6);break;}
 case OPincel:vara(D,em(D,.20,0,.05),.007,.005,0xa8743a,5);bola(D.x+.21,D.y,D.z+.052,.014,0xd8402f,6);
  glPushMatrix();glTranslated(E.x+.05,E.y,E.z+.03);cylinder({},0,.012,.17,.17,0xb07a44,12);for(int k=0;k<6;k++){P p=dir(k*1.05)*.11;const int t[]={0xd8402f,0x2f6fb0,0xf0c84a,0x4c9a5c,0xf4f2ea,0x6a4a8a};cylinder(p,.012,.02,.026,.022,t[k],6);}glPopMatrix();break;
 case OCaneca:{Vetor m=em(D,.045,0,0);if(cor==0x5a3418){cylinder({m.x,m.y},m.z-.09,m.z+.08,.034,.034,cor,8);cylinder({m.x,m.y},m.z+.08,m.z+.17,.032,.013,cor,8);}else{cylinder({m.x,m.y},m.z-.055,m.z+.06,.034,.04,cor>=0?cor:0xe8b83a,8);cylinder({m.x,m.y},m.z+.06,m.z+.08,.042,.036,0xfaf6ea,8);}break;}
 case OCelular:{Vetor m=em(D,.05,.02,.05);box(m.x,m.y,m.z-.03,.014,.075,.15,0x17191d);box(m.x-.009,m.y,m.z-.018,.004,.064,.126,0x8fc4e0);break;}
 case OLivro:{Vetor m=q.e.cruza[0]>15?entre(D,E,.5):E;m=em(m,.06,0,.05);int c=cor>=0?cor:0x7a2a34;glPushMatrix();glTranslated(m.x,m.y,m.z);glRotated(-38,0,1,0);for(int s:{-1,1}){glPushMatrix();glRotated(s*12,1,0,0);box(0,s*.085,0,.23,.165,.014,c);box(0,s*.083,.014,.21,.155,.012,0xf4efe0);glPopMatrix();}glPopMatrix();break;}
 case OBandeja:{Vetor m=em(E,.03,0,.07);cylinder({m.x,m.y},m.z,m.z+.014,.19,.20,0xb9bec2,16);cylinder({m.x+.05,m.y+.06},m.z+.014,m.z+.23,.034,.03,0x5a3418,8);cylinder({m.x+.05,m.y+.06},m.z+.23,m.z+.30,.03,.013,0x5a3418,8);for(int s:{0,1})cylinder({m.x-.07,m.y-.07+s*.13},m.z+.014,m.z+.12,.028,.032,0xe8c65a,8);break;}
 case ORegador:{Vetor m=em(D,.04,0,-.12);cylinder({m.x,m.y},m.z-.11,m.z+.09,.095,.085,0x4a8a6a,10);vara({float(m.x+.07),m.y,float(m.z-.06)},{float(m.x+.33),m.y,float(m.z+.10)},.018,.014,0x4a8a6a,5);for(int k=0;k<5;k++){double u=fmod(f*3+k*.2,1.);box(m.x+.34+.18*u,m.y+.02*(k-2),m.z+.10-.55*u*u-.1*u,.008,.008,.05,0xa8d4e8);}break;}
 case ORemo:{Vetor a=entre(D,E,-.3),b=entre(D,E,1.);Vetor pa{float(b.x+.28),float(.62),float(.10)};(void)a;vara(E,pa,.017,.017,0xa8743a,5);glPushMatrix();glTranslated(pa.x,pa.y,pa.z-.28);box(0,0,0,.05,.14,.34,0xb98a4a);glPopMatrix();break;}
 case OIncenso:{for(int s:{-1,1})vara(em(D,0,s*.03,0),em(D,.05,0,-.42),.004,.004,0xc9a24a,3);Vetor m=em(D,.05,0,-.52);cylinder({m.x,m.y},m.z-.05,m.z+.05,.045,.075,0xc9a24a,10);for(int k=0;k<5;k++){double u=fmod(f+k*.2,1.);bola(m.x+.05*sin(u*7+k),m.y+.05*cos(u*6+k),m.z+.1+.8*u,.012+.03*u,0xd9d9d4,6);}break;}
 case OFlores:{Vetor m=em(entre(D,E,.5),.05,0,.03);vara(em(m,0,0,-.16),em(m,.02,0,.06),.03,.05,0x4f7a34,6);for(int k=0;k<9;k++){P p=dir(k*2.4)*(.028*sqrt(k+.5));bola(m.x+p.x+.03,m.y+p.y,m.z+.12+.02*(k%3),.032,k%3?(cor>=0?cor:0xf2f0ea):0xf0c84a,6);}break;}
 case OPrancha:{glPushMatrix();glTranslated(.05,.33,.98);for(int k=0;k<7;k++){double x=(k-3)*.30,w=.26*sqrt(max(.08,1-pow((k-3)/3.6,2)));box(x,0,-w/2*1.9,.302,.055,w*1.9,k==3?0xf4f2ea:cor>=0?cor:0x2f8fc0);}glPopMatrix();break;}
 case OSacola:{Vetor m=em(E,0,0,-.05);int c=cor>=0?cor:0xf2efe6;box(m.x,m.y,m.z-.40,.13,.30,.32,c);for(int s:{-1,1})vara(em(m,s*.03,-.07,-.08),em(m,0,0,.03),.006,.006,0x4a4038,3);break;}
 case OGuardaChuva:{Vetor m=em(D,.04,0,0);vara(em(m,0,0,-.08),{m.x,m.y,2.12f},.010,.010,0x2a2c30,4);cylinder({m.x,m.y},1.93,2.16,.62,.05,cor>=0?cor:0x23303f,10);break;}
 case OIsopor:{box(.30,0,.84,.30,.46,.28,0xf6f7f5);box(.30,0,1.12,.32,.48,.035,cor>=0?cor:0x2f8fc0);for(int s:{-1,1})vara({.30f,float(s*.22),1.12f},{.02f,float(s*.13),1.45f},.012,.012,0x3a4a5a,4);break;}
 case OCafe:{Vetor m=em(D,.045,0,0);cylinder({m.x,m.y},m.z-.05,m.z+.05,.028,.035,0xf6f3ea,8);break;}
 case OGuardaSol:vara({.35f,0,0},{.35f,0,2.35f},.022,.022,0xe8e8e4,6);cylinder({.35,0},2.02,2.4,1.25,.05,cor>=0?cor:0xc8372d,12);break;
 case OCarrinho:{ // Carrinho de flores, pipoca ou coco, à frente de quem vende
  int c=cor>=0?cor:0xd8402f;box(.95,0,.42,.62,1.10,.42,c);box(.95,0,.84,.70,1.18,.05,0xf4f2ea);for(int s:{-1,1}){vara({.95f,float(s*.60),.24f},{.95f,float(s*.66),.24f},.24,.24,0x26282c,14);box(.95,s*.50,.89,.04,.04,1.05,0xe8e8e4);}
  box(.95,0,1.92,.95,1.30,.05,c);box(.95,0,1.86,.97,1.32,.06,0xf4f2ea);for(int k=0;k<18;k++){const int t[]={0xf2f0ea,0xe0486a,0xf0c84a,0xc84a7a};double x=.78+.17*(k%3),y=-.46+.185*(k/3);cylinder({x,y},.89,1.10,.035,.05,0x4f7a34,6);bola(x,y,1.14,.06,t[(k*7+k/3)%4],6);}break;}
 }
}
// ------------------------------------------------------------------ quem mora em cada lugar
struct Chave{int look,acao,v,quadro,objeto,cor;auto tie()const{return std::tie(look,acao,v,quadro,objeto,cor);}bool operator<(const Chave &o)const{return tie()<o.tie();}};
struct Morador{
 mutable Chave ultima{-1,0,0,0,0,0};
 int look=0,acao=Parado,objeto=Nada,cor=-1,v=0;
 vector<P> local;double giroLocal=0,z=0;bool cotaFixa=false,canoa=false; // como está no arquivo, no eixo do lugar
 vector<P> rota;P p;double rumo=0,altura=0; // no mundo
 double fase=0,passo=0,pausa=0,frente=0,olha=0,aceno=0,t=0;int trecho=0,sentido=1;
 enum {Normal,Fugindo,Fora} estado=Normal;P fuga;double vel=0;
 bool andando()const{return rota.size()>1&&acao!=Voar;}
};
struct Lugar{string slug;int marco=-1;bool show=false;P centro;double giro=0,escala=0,raio=0;vector<Morador> gente;vector<string> falas;double silencio=0;int fala=0;};
vector<Lugar> lugares;bool lido=false;
Lugar &lugarDe(const string &slug){
 for(auto &l:lugares)if(l.slug==slug)return l;
 lugares.push_back({});auto &l=lugares.back();l.slug=slug;
 for(int i=0;i<marcos::total();i++)if(marcos::slug(i)==slug)l.marco=i;
 if(l.marco<0)cerr<<"moradores: lugar desconhecido "<<slug<<endl;
 return l;
}
struct Papel{int look=-1,acao=-1,objeto=-1,cor=-1;};
Papel lerPapel(const string &s,int linha){ // traje/ação/objeto:cor
 Papel r;istringstream i(s);string a,b,c;getline(i,a,'/');getline(i,b,'/');getline(i,c,'/');
 r.look=a=="cao"?0:trajes::achar(a);if(r.look<0)cerr<<"moradores.txt "<<linha<<": traje "<<a<<endl;
 if(!b.empty()&&(r.acao=acharAcao(b))<0)cerr<<"moradores.txt "<<linha<<": ação "<<b<<endl;
 if(!c.empty()){auto k=c.find(':');r.objeto=acharObjeto(c.substr(0,k));if(k!=string::npos)r.cor=trajes::hex(c.substr(k+1),-1);}
 return r;
}
void completar(Morador &m,int indice){
 if(m.objeto<0||(!m.objeto&&objetoPadrao(m.acao)))m.objeto=objetoPadrao(m.acao);
 m.v=(indice*5+indice/3)%8;bool junto=m.acao==Capoeira||musica(m.acao)||m.acao==Tambor;
 if(m.acao==Capoeira)m.v=indice%2;
 m.fase=junto?0:fmod(indice*.618+.13,1.);
}
void ler(){
 lido=true;map<string,map<string,vector<Papel>>> elenco;string l;int n=0;
 ifstream arq("dados/moradores.txt");Lugar *aqui=nullptr;
 while(getline(arq,l)){
  n++;istringstream s(l);string k;if(!(s>>k)||k[0]=='#')continue;
  if(k=="lugar"){string g;s>>g;aqui=&lugarDe(g);continue;}
  if(!aqui)continue;
  if(k=="show")aqui->show=true;
  else if(k=="fala"){string f;getline(s>>ws,f);aqui->falas.push_back(f);}
  else if(k=="elenco"){string pose,q;s>>pose;while(s>>q)elenco[aqui->slug][pose].push_back(lerPapel(q,n));}
  else if(k=="pessoa"||k=="canoa"){ // pessoa traje/ação/objeto z giro x y [x y ...]
   string q,z;Morador m;s>>q>>z>>m.giroLocal;Papel r=lerPapel(q,n);m.look=r.look;m.acao=max(0,r.acao);m.objeto=r.objeto;m.cor=r.cor;m.canoa=k=="canoa";
   if(z!="-"){m.z=atof(z.c_str());m.cotaFixa=true;}
   P p;while(s>>p.x>>p.y)m.local.push_back(p);
   if(m.local.empty()||m.look<0){cerr<<"moradores.txt "<<n<<": linha incompleta"<<endl;continue;}
   if(q.rfind("cao",0)==0)m.acao=Cao;
   completar(m,int(aqui->gente.size()));aqui->gente.push_back(m);
  }
 }
 // Gente que estava parada nos modelos: slug x y z giro pose objeto camisa calça pele.
 ifstream antigos("dados/gente.txt");map<string,int> conta;
 while(getline(antigos,l)){
  if(l.empty()||l[0]=='#')continue;
  istringstream s(l);string slug,pose,objeto,camisa;Morador m;P p;
  if(!(s>>slug>>p.x>>p.y>>m.z>>m.giroLocal>>pose>>objeto>>camisa))continue;
  auto &casa=lugarDe(slug);m.local={p};m.cotaFixa=true;
  if(pose=="cao"){m.acao=Cao;m.cor=trajes::hex(camisa,-1);completar(m,int(casa.gente.size()));casa.gente.push_back(m);continue;}
  auto &papeis=elenco[slug];string chave=papeis.count(objeto)?objeto:pose;
  auto &v=papeis[chave];int i=conta[slug+chave]++;Papel r;
  if(!v.empty())r=v[(i+i/int(v.size())*2)%v.size()];
  else{r.look=1+(i*37+int(slug.size())*11)%99;}
  int a=acharAcao(objeto);
  m.look=max(0,r.look);m.acao=r.acao>=0?r.acao:pose=="tocando"&&a>=0?a:pose=="sentado"||pose=="tocando"?i%4==3?SentadoFala:Sentado:i%3?Conversa:Parado;
  m.objeto=r.objeto>=0?r.objeto:acharObjeto(objeto);m.cor=r.cor;completar(m,int(casa.gente.size()));casa.gente.push_back(m);
 }
}
// Passa as posições para o mundo. Repete se o lugar mudar no editor de monumentos.
void situar(Lugar &l){
 auto &t=marcos::tabela[l.marco];double e=marcos::estado[l.marco].escala;
 if(l.centro.x==t.centro.x&&l.centro.y==t.centro.y&&l.giro==t.giro&&l.escala==e)return;
 l.centro=t.centro;l.giro=t.giro;l.escala=e;l.raio=0;
 for(auto &m:l.gente){
  m.rota.clear();for(P q:m.local){m.rota.push_back(marcos::localDe(l.marco,q));l.raio=max(l.raio,(m.rota.back()-l.centro).len());}
  m.p=m.rota[0];m.frente=m.rumo=l.giro+PI/2+m.giroLocal*PI/180;m.trecho=0;m.sentido=1;m.estado=Morador::Normal;
  double chao=basePessoa(m.p,false,-1),fixo=relevo::altura(l.centro)+m.z*e;m.altura=m.cotaFixa&&(m.canoa||(fixo>chao-.06&&fixo<chao+6))?fixo-chao:0;
 }
}
bool presente(const Lugar &l){return l.marco>=0&&marcos::estado[l.marco].modelo==0;}
void preparar(){if(!lido)ler();}
// A cada 58 s a música para e a plateia aplaude.
bool intervalo(const Lugar &l){return l.show&&fmod(elapsed,58.)>51;}
int acaoDe(const Lugar &l,const Morador &m){
 if(m.estado==Morador::Fugindo)return Correr;
 if(m.aceno>0)return Aceno;
 if(m.andando()&&m.vel>0)return m.acao==Correr?Correr:Andar;
 if(m.acao==Andar||m.acao==Correr)return m.acao==Correr?Alongar:Parado;
 if(intervalo(l)){if(m.acao==Sentado||m.acao==SentadoFala)return Aplauso;if(musica(m.acao))return Parado;if(m.acao==Samba||m.acao==Danca||m.acao==Parado)return AplausoDePe;}
 return m.acao;
}
double faseDe(const Morador &m,int a){
 if(a==Andar||a==Correr)return fmod(m.passo/(a==Correr?2.5:1.42),1.);
 if(a==Aceno)return fmod(m.aceno/periodos[Aceno],1.);
 return fmod(elapsed/periodos[a]+m.fase,1.);
}
void falar(Lugar &l){
 if(l.falas.empty()||l.silencio>elapsed||emCena()||until>elapsed)return;
 tell(l.falas[l.fala++%l.falas.size()]);l.silencio=elapsed+11;
}
Walker andarilho(const Morador &m,P f,double panico){
 Walker w{};w.p=m.p;w.f=f;w.range=40;w.behind=0;w.phase=m.passo;w.pace=1.3;w.panic=panico;w.look=max(1,m.look);return w;
}
// Quem foge vira pedestre comum, com a mesma roupa. Assim pode ser atingido, socorrido e investigado.
bool soltar(Morador &m,P f,double panico,bool aForca=false){
 if(m.acao==Cao||m.acao==Voar||m.canoa||m.estado==Morador::Fora)return false;
 if(int(people.size())>=limiteLocal+26||(!aForca&&blocked(m.p,.27)))return false;
 people.push_back(andarilho(m,f,panico));m.estado=Morador::Fora;m.t=0;return true;
}
void espantar(P origem,double raio){
 if(online())return;
 preparar();
 for(auto &l:lugares)if(presente(l)&&(l.centro-origem).len()<l.raio+raio)for(auto &m:l.gente){
  if(m.estado!=Morador::Normal||(m.p-origem).len()>raio||m.acao==Voar||m.canoa)continue;
  m.fuga=dir((m.p-origem).angle()+.5*sin(m.fase*40));m.t=0;m.aceno=0;
  if(!soltar(m,m.fuga,7))m.estado=Morador::Fugindo;
 }
}
// Antes de um tiro: quem está na linha da mira precisa existir para a bala.
void naMira(P origem,P f,double alcance){
 if(online())return;
 preparar();
 for(auto &l:lugares)if(presente(l)&&(l.centro-origem).len()<l.raio+alcance)for(auto &m:l.gente){
  if(m.estado==Morador::Fora)continue;
  P d=m.p-origem;double a=d.dot(f);if(a>.4&&a<alcance&&abs(d.dot(f.right()))<.55)soltar(m,f,0,true);
 }
}
void naLuta(P origem,P f){
 if(online())return;
 for(auto &l:lugares)if(presente(l)&&(l.centro-origem).len()<l.raio+3)for(auto &m:l.gente){
  if(m.estado==Morador::Fora)continue;
  P d=m.p-origem;double a=d.len();if(a<1.7&&d.dot(f)>a*.6)soltar(m,f,0,true);
 }
}
void mover(Lugar &l,Morador &m,double dt){
 double dist=(m.p-pos).len();m.t+=dt;m.aceno=max(0.,m.aceno-dt);
 if(m.estado==Morador::Fora){
  if((m.t>60&&!campo.visivel(m.rota[0],3)&&(m.rota[0]-pos).len()>25)||(m.rota[0]-pos).len()>150){m.estado=Morador::Normal;m.p=m.rota[0];m.trecho=0;m.sentido=1;m.rumo=m.frente;}
  return;
 }
 if(m.estado==Morador::Fugindo){
  // Sai do meio das cadeiras e só depois corre como pedestre.
  P q=m.p+m.fuga*(4.6*dt);bool preso=blocked(m.p,.27);if(preso||!blocked(q,.27))m.p=q;else m.fuga=m.fuga.right();
  m.passo+=4.6*dt;m.rumo=m.fuga.angle();
  if(m.t>.5&&!soltar(m,m.fuga,6)&&m.t>9){m.estado=Morador::Fora;m.t=0;}
  return;
 }
 if(m.acao==Cao||m.acao==Voar)return;
 P f=dir(m.rumo);bool perto=dist<4.6&&!driving&&aBordo<0;
 if(m.andando()){
  if(m.pausa>0){m.pausa-=dt;m.vel=0;}
  else{
   P alvo=m.rota[m.trecho+m.sentido],d=alvo-m.p;double v=m.acao==Correr?2.7:m.canoa?.8:1.05,len=d.len();
   bool barrado=!m.canoa&&!driving&&dist<1.05&&(pos-m.p).dot(d)>0;
   m.vel=barrado?0:v;
   if(!barrado){
    if(len<=v*dt){
     m.p=alvo;m.trecho+=m.sentido;bool ponta=m.trecho==0||m.trecho==int(m.rota.size())-1;
     bool volta=m.rota.size()>3&&(m.rota.front()-m.rota.back()).len()<.5; // circuito fechado
     if(ponta){if(volta){m.trecho=0;}else m.sentido=-m.sentido;}
     if(!m.canoa&&(m.acao!=Correr||ponta)&&!(volta&&m.acao==Correr))m.pausa=3+fmod(m.fase*17+m.trecho*2.3,5);
    }else{m.p=m.p+d*(v*dt/len);m.passo+=v*dt;}
    if(len>.05)m.rumo+=clamp(remainder(d.angle()-m.rumo,2*PI),-dt*(m.canoa?.7:5),dt*(m.canoa?.7:5));
   }
  }
 }
 // Olha para quem chega, acena uma vez e puxa conversa.
 double giro=remainder((pos-m.p).angle()-m.rumo,2*PI)*180/PI,alvo=perto&&!m.canoa&&abs(giro)<115?clamp(giro,-64.,64.):0;
 m.olha+=clamp(alvo-m.olha,-dt*170,dt*170);
 if(perto&&dist<3.1&&abs(giro)<95&&!online()){
  if(l.silencio<=elapsed){
   falar(l);
   if(sociavel(m.acao)&&!m.objeto&&!m.andando())m.aceno=2*periodos[Aceno];
  }
 }
 (void)f;
}
void atualizar(double dt){
 if(dt<1e-8)return;
 preparar();
 bool rapido=(driving||pedalando)&&abs(speed)>(pedalando?6:3);P f=dir(angle)*(speed<0?-1:1);
 for(auto &l:lugares){
  if(!presente(l))continue;
  situar(l);if((l.centro-pos).len()>l.raio+170)continue;
  for(auto &m:l.gente)mover(l,m,dt);
  if(rapido&&!online())for(auto &m:l.gente){
   P d=m.p-pos;double q=d.len();
   if(m.estado==Morador::Normal&&q<3+abs(speed)*.8&&d.dot(f)>q*.9&&m.acao!=Voar&&!m.canoa){
    double lado=d.dot(f.right())<0?-1:1;m.fuga=dir((f*.5+f.right()*lado).angle());m.t=0;m.aceno=0;if(!soltar(m,m.fuga,4))m.estado=Morador::Fugindo;
   }
  }
 }
}
// O jogador não atravessa quem está em pé. Cadeiras e mesas já têm colisão no lugar.
void segurarPasso(P &passo){
 for(auto &l:lugares)if(presente(l)&&(l.centro-pos).len()<l.raio+2)for(auto &m:l.gente){
  if(m.estado==Morador::Fora||m.acao==Voar||m.canoa)continue;
  P d=pos-m.p;if((d+passo).len()<.6&&passo.dot(d)<0)passo=passo-d*(passo.dot(d)/max(1e-8,d.dot(d)));
 }
}
// ------------------------------------------------------------------ desenho
map<Chave,int> prontos;int novasNoQuadro=0;
void corpo(int look,int acao,double f,int v,int objeto,int cor,bool longe,double olha=0){
 Quadro q=quadro(acao,f,v);
 if(objeto==OBandeja&&acao==Andar){auto b=quadro(Servir,0,v);q.p.braco[0]=b.p.braco[0];q.p.cotovelo[0]=b.p.cotovelo[0];q.e.abre[0]=b.e.abre[0];q.e.cruza[0]=b.e.cruza[0];} // a bandeja vai no alto
 if(olha){double k=min(1.,abs(olha)/20);q.e.vira=q.e.vira*(1-k)+(olha-q.giro)*.75;q.e.torce+=olha*.22;if(q.e.acena>8)q.e.acena*=1-k*.7;}
 double k=escalaPessoa(look);glPushMatrix();glScaled(1,k,k);glRotated(q.giro,0,0,1);glTranslated(0,0,q.sobe-q.p.abaixar);
 const Extra *antes=pessoas::extra;pessoas::extra=&q.e;
 pessoas::desenhar(look,0,&q.p,0,false,false,longe);pessoas::extra=antes;
 // Acessórios acompanham o tronco inclinado.
 glPushMatrix();glTranslated(0,0,.93);glRotated(q.e.inclina,0,1,0);glRotated(q.e.torce,0,0,1);glTranslated(0,0,-.93);
 if(auto t=trajes::de(look)){
  for(auto &a:t->acessorios)if(a.nome!="joelheira")trajes::noCorpo(a,q.sentar,q.roda);
  glTranslated(0,0,1.5);glRotated(q.e.vira,0,0,1);glRotated(q.e.acena,0,1,0);glTranslated(0,0,-1.5);
  for(auto &a:t->acessorios)trajes::naCabeca(a);
 }
 glPopMatrix();
 segurar(objeto,q,cor,f);glPopMatrix();
}
void desenharPronto(const Morador &m,int a,double f,int objeto){
 int n=a==Sentado||a==SentadoFala?14:clamp(int(periodos[a]*9),10,36);Chave k{m.look,a,m.v,int(f*n)%n,objeto,m.cor};
 auto it=prontos.find(k);
 // Poucas poses novas por quadro: enquanto a certa não vem, vale a última da pessoa.
 if(it==prontos.end()&&novasNoQuadro>=4&&m.ultima.look==k.look&&m.ultima.acao==k.acao)if(auto v=prontos.find(m.ultima);v!=prontos.end())it=v;
 if(it==prontos.end()){
  novasNoQuadro++;
  if(prontos.size()>1800){for(auto &[q,id]:prontos){
#ifdef SANTOS_WEB
   gpu::enviar();gpu::apagar(id);
#else
   glDeleteLists(id,1);
#endif
  }prontos.clear();}
  int id=glGenLists(1);
#ifdef SANTOS_WEB
  gpu::agrupar=true;
#endif
  glNewList(id,GL_COMPILE);corpo(m.look,a,(k.quadro+.5)/n,m.v,objeto,m.cor,true);glEndList();it=prontos.emplace(k,id).first;
 }
 m.ultima=it->first;color(0xffffff);glCallList(it->second);
}
void desenharCorpo(const Morador &m,int a,double f,bool perto){
 int objeto=(a==Andar||a==Aceno||a==Correr||a==Parado)&&objetoPadrao(m.acao)==m.objeto&&m.objeto!=OBandeja&&!musica(m.acao)&&m.acao!=Pescar?Nada:m.estado==Morador::Fugindo?Nada:m.objeto;
 if(a==Parado&&musica(m.acao)){a=Sentado;}
 if(perto){corpo(m.look,a,f,m.v,objeto,m.cor,false,m.olha);return;}
 desenharPronto(m,a,f,objeto);
}
bool look_comum(const Walker &w){return w.look<pessoas::primeiroTraje;}
// Pedestres com traje próprio, gesto ou algo nas mãos (populacao.h). Os comuns continuam no desenho de sempre.
bool desenharNaRua(const Walker &w,bool perto){
 using namespace populacao;
 if(!w.id||online())return false;
 bool andando=!w.ficar&&w.pause<=0&&!w.waiting&&!(w.faixa>=0&&!w.cruzando),correndo=andando&&(w.panic>0||w.pace*(w.pressa>0?1.6:1)>2.2);
 static constexpr Acao gestos[totalGestos]={Parado,moradores::Celular,moradores::Conversa,Parado,moradores::Foto,moradores::Beber,moradores::Vender,moradores::Alongar,moradores::Varrer,moradores::Sentado,moradores::SentadoFala,Ler,moradores::Vigiar,Aceno};
 if(look_comum(w)&&!w.carga&&(andando?!correndo||w.panic>0:!w.gesto))return false;
 int a=andando?(correndo?Correr:Andar):gestos[clamp(w.gesto,0,totalGestos-1)],v=andando?0:w.look%4;
 double f=andando?fmod(w.phase/(2*PI),1.):fmod(elapsed/periodos[a]+w.id*.37,1.);
 static constexpr int cargas[totalCargas]={Nada,OSacola,OGuardaChuva,OPrancha,OCafe,OLivro,OVassoura,OIsopor,OCarrinho};
 int o=w.panic>0?Nada:cargas[clamp(w.carga,0,totalCargas-1)];if(!o&&!andando)o=objetoPadrao(a);
 static constexpr int panos[]={0x23303f,0xb8322e,0x2f6b4c,0x6a4a8a},sacos[]={0xf2efe6,0xd9483b,0x2f8fc0,0xe8ac2c};
 int cor=o==OGuardaChuva?panos[w.id%4]:o==OSacola||o==OIsopor||o==OCarrinho?sacos[1+w.id%3]:-1;
 glPushMatrix();glTranslated(w.p.x,w.p.y,basePessoa(w.p,false,-1));
 glRotated((w.olhando>0&&!w.sentado?w.olha.angle():w.f.angle())*180/PI,0,0,1);
 if(perto)corpo(w.look,a,f,v,o,cor,false,0);
 else{
  // De longe, a mesma pose pronta serve para todos com esta roupa.
  Morador m;m.look=w.look;m.acao=a;m.v=v;m.objeto=o;m.cor=cor;desenharPronto(m,a,f,o);
 }
 glPopMatrix();return true;
}
void casco(int cor){ // Canoa de madeira, com a proa para a frente
 const int N=12;auto borda=[&](int i,int s){double u=-1+2.*i/N,w=.42*pow(max(0.,1-u*u),.6);return Vetor{float(u*2.1),float(s*w),float(.38+.20*u*u*u*u)};};
 for(int s:{-1,1})for(int i=0;i<N;i++){
  Vetor a=borda(i,s),b=borda(i+1,s);color(cor,s>0?.92:.74);glBegin(GL_QUADS);glVertex3d(a.x,a.y,a.z);glVertex3d(b.x,b.y,b.z);glVertex3d(b.x*.9,b.y*.45,-.05);glVertex3d(a.x*.9,a.y*.45,-.05);glEnd();
  color(0x8a6a46,s>0?.8:.95);glBegin(GL_QUADS);glVertex3d(a.x,a.y*.88,a.z-.02);glVertex3d(b.x,b.y*.88,b.z-.02);glVertex3d(b.x*.9,0,.10);glVertex3d(a.x*.9,0,.10);glEnd();
  vara(a,b,.022,.022,0xefe9da,4);
 }
 for(double x:{-.55,.75})box(x,0,.26,.24,.66,.035,0xa07e56);
}
// ------------------------------------------------------------------ parapente
double chuvaAgora(); // em mecanica/cidade.h, incluído depois
struct Voo{P p;double z=0,rumo=0,rola=0;int fase=0;double t=0;}; // fase: 0 espera, 1 corre, 2 voa, 3 volta a pé
Voo voo(const Lugar &l,const Morador &m){
 Voo v;P base=m.rota[0],f=dir(m.frente),r=f.right();double solo=relevo::altura(base)+terreno::alturaSolo(base);
 double t=fmod(elapsed+m.fase*periodos[Voar],periodos[Voar]);if(chuvaAgora()>.3)t=fmod(t,9.);
 auto chao=[](P p){return relevo::altura(p)+terreno::alturaSolo(p);};v.rumo=m.frente;v.p=base;v.z=solo;v.t=t;
 // Pontos do voo no eixo da decolagem: à frente, ao lado e acima da rampa. Um a cada 8 s.
 static const double w[][3]={{-20,0,0},{9,0,.5},{62,14,3},{118,62,13},{170,18,24},{150,-52,27},{86,-84,22},{24,-62,15},{-22,-34,7},{-16,-9,1.2},{-9,-4,0}};
 constexpr int trechos=8;constexpr double cada=7.4;double fim=15+trechos*cada;
 auto curva=[&](double u,double *o){
  u=clamp(u,0.,trechos-1e-6);int i=int(u);u-=i;
  for(int k=0;k<3;k++){double a=w[i][k],b=w[i+1][k],c=w[i+2][k],d=w[i+3][k];o[k]=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u*u*u);}
 };
 auto mundo=[&](const double *o){return base+f*o[0]+r*o[1];};
 if(t<12)return v;
 if(t<15){v.fase=1;double u=(t-12)/3;v.p=base+f*(9*u*u);v.z=max(chao(v.p),solo+.5*u*u);return v;}
 if(t<fim){
  v.fase=2;double a[3],b[3],c[3],u=(t-15)/cada;curva(u,a);curva(u+.03,b);curva(u+.12,c);
  v.p=mundo(a);P d=mundo(b)-v.p,e=mundo(c)-mundo(b);v.rumo=d.len()>1e-4?d.angle():m.frente;v.rola=clamp(remainder(e.angle()-v.rumo,2*PI)*3.2,-.6,.6);
  double folga=5*janela(u,.2,1.4,trechos-1.6,trechos-.15);v.z=max(solo+a[2],chao(v.p)+folga);return v;
 }
 // Pousou: recolhe a vela e volta andando até a rampa.
 v.fase=3;double o[]={w[trechos+1][0],w[trechos+1][1],0};P a=mundo(o),d=base-a;double u=clamp((t-fim-3)/(periodos[Voar]-fim-5),0.,1.);v.p=a+d*u;v.z=chao(v.p);v.rumo=u>0&&u<1?d.angle():m.frente;v.t=u;return v;
}
void vela(int c0,int c1,int c2){
 static map<int,int> listas;auto it=listas.find(c0);
 if(it==listas.end()){
  int id=glGenLists(1);glNewList(id,GL_COMPILE);const int N=30;const double R=6.4,am=5.3/R;const double pf[7][2]={{0,0},{.05,.055},{.25,.105},{.6,.07},{1,0},{.6,.008},{.25,-.012}};
  auto ponto=[&](int i,int j){double u=-1+2.*i/N,a=u*am,c=2.7*sqrt(max(.05,1-pow(.93*u,2))),k=1+.1*(i%2);return Vetor{float(.42*c-pf[j][0]*c),float(-(R*sin(a)+sin(a)*pf[j][1]*c*k)),float(R*cos(a)-R+cos(a)*pf[j][1]*c*k)};};
  glBegin(GL_QUADS);
  for(int i=0;i<N;i++)for(int j=0;j<7;j++){
   double u=abs(-1+2.*(i+.5)/N),w=pf[j][0]*.35+u;color(u>.86||(j<2&&u<.55-.4*j)?c1:w>.55&&w<.68?c2:c0,(j>3?.72:1)*(i%2?1:.93));
   for(Vetor q:{ponto(i,j),ponto(i+1,j),ponto(i+1,(j+1)%7),ponto(i,(j+1)%7)})glVertex3d(q.x,q.y,q.z);
  }
  glEnd();glBegin(GL_LINES);color(0xc8ccd0);
  for(int i=2;i<=N;i+=3)for(double k:{.30,-.25}){double u=-1+2.*i/N,a=u*am,c=2.7*sqrt(max(.05,1-pow(.93*u,2)));glVertex3d(k*c,-R*sin(a),R*cos(a)-R);glVertex3d(-.04,u>0?-.24:.24,-6.28);}
  glEnd();glEndList();it=listas.emplace(c0,id).first;
 }
 color(0xffffff);glCallList(it->second);
}
void figuraVoo(const Lugar &l,const Morador &m,bool sombra=false){
 Voo v=voo(l,m);double longe=(v.p-campo.olho).len();if(longe>(sombra?60:460))return;
 static const int cores[][3]={{0x3aa6d8,0xd3de3c,0x1d2430},{0xe2552c,0xf4f2ea,0x7a2a34},{0x4c9a5c,0xf0c84a,0x1d2430}};auto &c=cores[m.v%3];
 glPushMatrix();glTranslated(v.p.x,v.p.y,v.z);glRotated(v.rumo*180/PI,0,0,1);
 if(v.fase==2){glTranslated(0,0,7.6);glRotated(-v.rola*180/PI,1,0,0);glTranslated(0,0,-7.6);}
 if(v.fase<3&&!sombra){double b=v.fase==0?5*sin(elapsed*.8+m.fase*9):0;glPushMatrix();glTranslated(0,0,1.3);glRotated(b,1,0,0);glRotated(v.fase==0?-10+3*sin(elapsed*1.1):0,0,1,0);glTranslated(0,0,6.3);vela(c[0],c[1],c[2]);glPopMatrix();}
 if(longe<200){
  if(v.fase==2){ // Sentado na selete, com as mãos nos batoques
   Quadro q;q.p.coxa[0]=q.p.coxa[1]=-70;q.p.joelho[0]=q.p.joelho[1]=38+4*sin(elapsed);double k=v.rola*24;
   for(int i:{0,1}){q.p.braco[i]=-158+(i?k:-k);q.p.cotovelo[i]=-24;q.e.abre[i]=10;}
   q.e.inclina=-14;q.e.vira=-v.rola*40;if(v.t>15+7*7.4){double p=suave(15+7*7.4,15+7.9*7.4,v.t);for(int i:{0,1}){q.p.coxa[i]*=1-p;q.p.joelho[i]*=1-p;}q.e.inclina*=1-p;}
   auto antes=pessoas::extra;pessoas::extra=&q.e;pessoas::desenhar(m.look,0,&q.p,0,false,false,longe>25);pessoas::extra=antes;trajes::vestir(m.look);
  }else{
   int a=v.fase==0?Segurar:v.fase==1?Correr:v.t>0&&v.t<1?Andar:Parado;double f=v.fase==1?fmod((v.p-m.rota[0]).len()/2.5,1.):v.fase==3?fmod((v.p-m.rota[0]).len()/1.42+100,1.):fmod(elapsed/periodos[a],1.);
   if(a==Andar)f=1-f;
   corpo(m.look,a,f,m.v,Nada,-1,longe>25);
   if(v.fase==3)trajes::bola(-.42,0,1.15,.36,c[0],10);
  }
 }
 glPopMatrix();
}
// ------------------------------------------------------------------ cavalos
// Centro do corpo na origem, de frente para +X. O passo é a distância andada, em metros.
void cavalo(double passo,bool anda,int pelo,double fase){
 const bool claro=((pelo>>8)&255)>150;const int crina=claro?0xe9e6dd:0x2a1b16,casco_=0x2c2622,foc=claro?0xc9b9b0:0x3a2620;auto v=[](double x,double y,double z){return Vetor{float(x),float(y),float(z)};};
 double t=elapsed*.8+fase*9,no=anda?.04*sin(passo*4.4):.05*sin(t)+.10*janela(fmod(t*.11,1.),.3,.4,.6,.7),b=anda?.02*sin(passo*8.8):0;
 vara(v(-.52,0,1.14+b),v(.42,0,1.12+b),.31,.30,pelo,12);trajes::bola(-.55,0,1.16+b,.325,pelo,12);trajes::bola(.44,0,1.13+b,.31,pelo,12);
 vara(v(.50,0,1.24+b),v(.98,0,1.80+b-no),.23,.125,pelo,10);trajes::bola(1.0,0,1.82+b-no,.135,pelo,10);
 vara(v(1.0,0,1.82+b-no),v(1.38,0,1.52+b-no*1.5),.13,.078,pelo,10);trajes::bola(1.40,0,1.505+b-no*1.5,.082,foc,8);
 for(int s:{-1,1}){vara(v(.97,s*.07,1.92+b-no),v(.98,s*.085,2.06+b-no),.035,.008,pelo,5);trajes::bola(1.12,s*.105,1.78+b-no,.022,0x120d0b,6);}
 for(int i=0;i<6;i++){double k=i/5.;trajes::bola(.44+.46*k,0,1.47+.43*k+b-no*k,.075,crina,6);} // crina
 for(double x:{1.13,1.27}){double k=(x-1.)/.38,R=.137-.052*k;vara(v(x,0,1.82-.30*k+b-no*(1+.5*k)),v(x+.022,0,1.803-.30*k+b-no*(1+.5*k)),R,R,0xb23428,10);} // cabresto
 double r=.10*sin(elapsed*1.7+fase*7);vara(v(-.82,0,1.28+b),v(-1.0,r*.5,1.0),.06,.075,crina,6);vara(v(-1.0,r*.5,1.0),v(-1.02,r,.55),.075,.02,crina,6);
 const double giro=passo*4.4,ordem[4]={0,PI,PI*1.5,PI*.5};int i=0;
 for(double x:{.42,-.56})for(int s:{-1,1}){
  double f=giro+ordem[i++],a=anda?.30*sin(f):0,d=anda?.10*max(0.,cos(f)):0;Vetor o=v(x,s*.16,1.02+b),j=v(x+a*.55,s*.15,.56+d*.5),c=v(x+a-(d*1.3),s*.15,.10+d);
  vara(o,j,x<0?.15:.115,.062,pelo,8);vara(j,c,.056,.045,pelo,7);trajes::bola(j.x,j.y,j.z,.066,pelo,6);vara(c,v(c.x+.03,c.y,c.z-.10),.055,.075,casco_,7);
 }
}
// Quem conduz vai ao lado da cabeça. Com "cavaleiro", leva alguém montado, de capacete.
void conduzido(const Morador &m,bool sombra){
 P f=dir(m.rumo),q=m.p-f*.95+f.right()*.72;bool anda=m.vel>0;int pelo=m.cor>=0?m.cor:0x7a3f22;double z=basePessoa(m.p,false,-1)+m.altura;
 glPushMatrix();glTranslated(q.x,q.y,z);glRotated(m.rumo*180/PI,0,0,1);cavalo(m.passo,anda,pelo,m.fase);
 if(m.objeto==OCavaleiro){
  box(-.08,0,1.36,.62,.64,.07,0x3a3f8a);box(-.08,0,1.42,.46,.36,.06,0x2a1b16);for(int s:{-1,1})vara({0,float(s*.32),1.36f},{.05f,float(s*.36),.92f},.012,.012,0x2a1b16,4);
  Quadro a;a.p.coxa[0]=a.p.coxa[1]=-48;a.p.joelho[0]=a.p.joelho[1]=52;for(int i:{0,1}){a.p.braco[i]=-34+3*sin(m.passo*4.4);a.p.cotovelo[i]=-46;a.e.perna[i]=24;a.e.abre[i]=6;a.e.cruza[i]=14;}a.e.inclina=2+1.5*sin(m.passo*4.4);
  static const int look=max(1,trajes::achar("cavaleiro"));glTranslated(-.10,0,.60+(anda?.02*sin(m.passo*8.8):0));auto antes=pessoas::extra;pessoas::extra=&a.e;pessoas::desenhar(look,0,&a.p,0,false,false,sombra);pessoas::extra=antes;trajes::vestir(look);
 }
 glPopMatrix();
 if(!sombra){P b=q+f*1.3;vara({float(m.p.x+f.x*.2),float(m.p.y+f.y*.2),float(z+1.05)},{float(b.x),float(b.y),float(z+1.5)},.01,.01,0x1c1a1c,4);}
}
void figura(const Lugar &l,const Morador &m,bool sombra,bool perto){
 if(m.acao==Voar){figuraVoo(l,m,sombra);return;}
 if(m.acao==Cao&&m.objeto==OCavalo){glPushMatrix();glTranslated(m.p.x,m.p.y,basePessoa(m.p,false,-1)+m.altura);glRotated(m.rumo*180/PI,0,0,1);cavalo(0,false,m.cor>=0?m.cor:0x7a3f22,m.fase);glPopMatrix();return;}
 if(m.acao==Cao){guarda::caramelo(m.p,m.rumo,m.v%3!=1,0);return;}
 int a=acaoDe(l,m);double f=faseDe(m,a);
 glPushMatrix();glTranslated(m.p.x,m.p.y,basePessoa(m.p,false,-1)+(m.estado==Morador::Normal?m.altura:0));
 if(m.canoa){double b=.02*sin(elapsed*1.3+m.fase*9);glTranslated(0,0,b);glRotated(m.rumo*180/PI,0,0,1);glRotated(2*sin(elapsed*1.1),1,0,0);if(!sombra)casco(m.cor>=0?m.cor:0x2b5fa8);glTranslated(-.5,0,-.03);}
 else glRotated(m.rumo*180/PI,0,0,1);
 desenharCorpo(m,m.canoa?m.acao:a,m.canoa?fmod(elapsed/periodos[m.acao]+m.fase,1.):f,perto&&!sombra);glPopMatrix();
 if((m.objeto==OCavalo||m.objeto==OCavaleiro)&&m.estado==Morador::Normal)conduzido(m,sombra);
 if(m.objeto==OCachorro&&m.estado==Morador::Normal){
  P q=m.p+dir(m.rumo)*1.15+dir(m.rumo).right()*-.35;guarda::caramelo(q,m.rumo,false,m.passo*5*(m.vel>0));
  if(!sombra){double z=basePessoa(q,false,-1);vara({float(m.p.x),float(m.p.y),float(z+.85)},{float(q.x),float(q.y),float(z+.42)},.007,.007,0xc8372d,4);}
 }
}
double alcance(){return economia?48:78;}
void cada(const function<void(P,const function<void()>&)> &f){
 for(auto &l:lugares)if(presente(l)&&(l.centro-campo.olho).len()<l.raio+40)for(auto &m:l.gente){
  if(m.estado==Morador::Fora||m.canoa||(m.acao!=Voar&&(m.p-campo.olho).len()>(economia?14:24)))continue;
  if(m.acao==Voar){Voo v=voo(l,m);if(v.fase!=2)f(v.p,[&l,&m]{figura(l,m,true,false);});continue;}
  f(m.p,[&l,&m]{figura(l,m,true,false);});
 }
}
void desenhar(P eye){
 novasNoQuadro=0;
 // Os mais próximos se movem quadro a quadro; o resto da plateia usa as poses guardadas.
 static vector<pair<double,pair<Lugar*,Morador*>>> fila;fila.clear();
 for(auto &l:lugares){
  if(!presente(l)||l.escala==0)continue;
  double d=(l.centro-eye).len();
  if(d<l.raio+480)for(auto &m:l.gente)if(m.acao==Voar)figura(l,m,false,false);
  if(d>l.raio+alcance())continue;
  for(auto &m:l.gente){
   if(m.acao==Voar||m.estado==Morador::Fora)continue;
   double q=(m.p-eye).len();if(q<alcance()&&campo.visivel(m.p,m.canoa?4:2.6))fila.push_back({q,{&l,&m}});
  }
 }
 // No modo econômico a fila é cortada, então quem toca passa na frente da plateia.
 auto ordem=[](auto &x){return x.first-(economia&&musica(x.second.second->acao)?100:0);};
 sort(fila.begin(),fila.end(),[&](auto &a,auto &b){return ordem(a)<ordem(b);});
 if(economia&&fila.size()>40)fila.resize(40); // máquina fraca: só os mais próximos
 int n=0;for(auto &[q,x]:fila){bool perto=q<18&&n<(economia?5:12);n+=perto;figura(*x.first,*x.second,false,perto);}
}
}
