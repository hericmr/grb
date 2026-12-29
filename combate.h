// A linha central da câmera passa pelo ponto de mira a 14 m.
struct Mira{
 P origem,f;
 double inclinacao,elevacao,recuo=2.18,lado=.48;
 bool primeira;
 P ponto(double t)const{return origem+f*t+f.right()*(lado*(14-t)/(14+recuo));}
 double altura(double t)const{if(primeira)return 1.62+elevacao+t*tan(inclinacao);return 1.57+elevacao+(14*inclinacao-.29)*(t+recuo)/(14+recuo);}
 Mira(P p,double a,double inc,double elev,bool fp=false):origem(p),f(dir(a)),inclinacao(inc),elevacao(elev),primeira(fp){
  if(fp){recuo=lado=0;return;}
  if(blocked(ponto(-recuo),.12)){recuo=.66;lado=.33;}
 }
};
Mira miraAtual(){
 if(emPrimeira())return {pos,angle,pe.inclinacao,pe.z-pe.agachar*.4,true};
 return {pos,angle,clamp(pe.inclinacao,-.46,.62),pe.z*.72-pe.agachar*.28};
}
enum Acerto{Errou,Corpo,Cabeca,Decapitado};
Acerto localizar(const Walker &w,const Mira &m,double t){
 double k=escalaPessoa(w.look),z=m.altura(t)/k;
 double lado=abs((w.p-m.ponto(t)).dot(m.f.right()));
 if(z>=1.5&&z<=1.85&&lado<=.16*k)return Cabeca;
 return z>=0&&z<1.5&&lado<=.31*k?Corpo:Errou;
}
bool arrancaNoTiro(int arma);
Acerto ferir(Walker &w,Acerto golpe,int arma){
 w.vida=golpe==Cabeca?0:max(0,w.vida-armas::modelos[arma].dano);
 if(!w.vida){
  w.fallen=9;
  w.semCabeca=golpe==Cabeca&&arrancaNoTiro(arma);
 }
 return w.semCabeca?Decapitado:golpe;
}
// Policiais não têm número de aparência. O valor nunca vai para a rede.
constexpr int lookPM=-1,lookGuarda=-2;
// Na sala, o jogador 0 tem aparência 0, que o protocolo não aceita. Vai como 100.
constexpr int lookJogadorZero=100;
struct Impacto{
 P p,f;double z,inicio;int look;Acerto golpe;
 bool emPe=false;double rumo=0;int capacete=0; // corpo que ainda fica de pé, e para onde olha
};
vector<Impacto> impactos;
void sangue(P p,P f,double z,int look,Acerto golpe,bool emPe=false,int capacete=0){
 if(impactos.size()>=32)impactos.erase(impactos.begin());
 impactos.push_back({p,f,z,elapsed,look,golpe,emPe,f.angle()+PI,capacete});
}
// Sem a cabeça, o corpo cambaleia, cede os joelhos e cai de costas.
namespace decapitado {
constexpr double dePe=.85,queda=.45,jorro=3.6;
double tombo(double t){
 if(t<dePe)return .045*sin(t*19)*(1-.3*t);
 double u=min(1.,(t-dePe)/queda);return .02+.98*u*u;
}
Impacto *achar(P p,int look){
 for(auto i=impactos.rbegin();i!=impactos.rend();++i)
  if(i->golpe==Decapitado&&i->emPe&&i->look==look&&(i->p-p).len()<1.2)return &*i;
 return nullptr;
}
// Base do pescoço em relação aos pés: recuo para trás e altura.
P pescoco(double t,double k){double a=tombo(t)*PI/2;return {-1.5*k*sin(a),1.5*k*cos(a)+.21*tombo(t)};}
}
// Desenha o corpo sem cabeça a partir do instante do golpe.
bool corpoDecapitado(P p,double a,int look){
 auto *i=decapitado::achar(p,look);
 if(!i)return false;
 i->rumo=a;
 double t=elapsed-i->inicio,cede=clamp((t-.45)/.4,0.,1.)*(1-clamp((t-1.)/.3,0.,1.));
 Postura pose;
 double treme=sin(t*31)*max(0.,1-t*.7);
 for(int l:{0,1}){
  double s=l?1:-1;
  pose.braco[l]=-34*max(0.,1-t*.6)+s*11*treme;pose.cotovelo[l]=-38*max(0.,1-t*.5)-9*treme;
  pose.coxa[l]=-24*cede+s*5*(1-cede);pose.joelho[l]=46*cede;
 }
 pose.abaixar=.075*cede;
 bool pm=look<0;pessoas::Farda farda(look==lookGuarda);
 tomboCorpo=decapitado::tombo(t);
 person(p,a,0,pm?8:look,0,true,&pose,0,false,-1,true,0,false,false,pm);
 tomboCorpo=1;
 return true;
}
// Chance de um tiro na cabeça arrancá-la, por arma, e a do golpe que derruba.
bool arrancaNoTiro(int arma){
 constexpr double chance[]={0,.4,.4,.65,.9,.75,1};
 static_assert(size(chance)==armas::total+1);
 return rnd(0,1)<chance[clamp(arma,0,armas::total)];
}
bool arrancaNoGolpe(bool chute){return rnd(0,1)<(chute?.5:.15);}
void jorroPescoco(const Impacto &i,double t,double k,double chao){
 P tras=dir(i.rumo),lado=tras.right();
 for(int n=0;n<44;n++){
  double saiu=n*(decapitado::jorro/44),u=t-saiu;
  if(u<0)break;
  double forca=(1-.72*saiu/decapitado::jorro)*(.72+.28*sin(saiu*15));
  double a=decapitado::tombo(saiu)*PI/2;
  P base=decapitado::pescoco(saiu,k);
  double espalha=.32*sin(n*2.4),x=-sin(a)*3.3*forca+.34*cos(n*1.7),vz=cos(a)*3.4*forca+.35;
  double fim=(vz+sqrt(vz*vz+19.62*base.y))/9.81,s=min(u,fim),r=.021+.006*(n%4);
  P q=i.p+tras*(base.x+x*s)+lado*(espalha*s);
  if(u>=fim)cylinder(q,chao,chao+.002+.0002*(n%4),r*2.3,r*2.3,0x850916,7);
  else box(q.x,q.y,chao+base.y+vz*s-4.905*s*s,r,r,r*2.3,n%3?0xc40921:0x8c0616);
 }
 // A poça cresce onde o pescoço para.
 double poca=1.05*(1-exp(-max(0.,t-1.)*.6));
 if(poca>.02)cylinder(i.p-tras*(1.55*k),chao,chao+.0035,poca,poca,0x6d0613,15);
}
void desenharCabecaSolta(int look,int capacete,bool pm){
 if(capacete&&!pm)cabeca(look,skins[look/3%5],-1,capacete);
 else pessoas::desenharCabeca(look,pm,capacete!=0);
 if(capacete&&pm)capaceteBike(capacete);
 cylinder({},1.475,1.53,.062,.078,0x8c0711,8);
}
void desenharImpactos(P eye,P frente){
 impactos.erase(remove_if(impactos.begin(),impactos.end(),[](const Impacto &i){return elapsed-i.inicio>=9;}),impactos.end());
 for(auto &i:impactos){
  P d=i.p-eye;
  if(d.len()>70||d.dot(frente)<-4)continue;
  double t=elapsed-i.inicio;
  bool forte=i.golpe>=Cabeca;
  double raio=min(1.,t*1.7)*(i.emPe&&i.golpe==Decapitado?.3:forte?.78:.39);
  double chao=basePessoa(i.p,false,-1)+.012;
  cylinder(i.p,chao,chao+.003,raio,raio,0x740716,13);
  // Jatos balísticos que deixam respingos no chão.
  for(int n=0;n<(forte?68:32);n++){
   double vz=.55+fmod(n*2.67,forte?5.7:3.8);
   double fim=(vz+sqrt(vz*vz+19.62*i.z))/9.81;
   if(t>=fim&&n%5)continue;
   double u=min(t,fim);
   P v=i.f*(.7+.32*(n%6))+dir(n*2.4)*(.41+.29*(n%7));
   P q=i.p+v*u;
   double r=(.022+.011*(n%5))*(i.emPe?.7:1);
   if(t>=fim)cylinder(q,chao,chao+.002,r*1.6,r*1.6,0x900a18,6);
   else box(q.x,q.y,chao+i.z+vz*u-4.905*u*u,r,r,r*1.9,n%3?0xc40921:0x700514);
  }
  if(i.golpe!=Decapitado)continue;
  bool pm=i.look<0;int look=pm?8:i.look;pessoas::Farda farda(i.look==lookGuarda);
  double k=escalaPessoa(look),h=1.66*k-.17,v=3.5;
  double queda=(v+sqrt(v*v+19.62*h))/9.81;
  double salto=.34*(9.81*queda-v),u=clamp(t-queda,0.,2*salto/9.81);
  double z=t<queda?h+v*t-4.905*t*t:salto*u-4.905*u*u;
  double curso=min(t,queda)+u*.55;
  P desvio=i.f*1.85+i.f.right()*(look%2?.72:-.72);
  if(i.emPe)jorroPescoco(i,t,k,chao);
  // Pingos no caminho da cabeça e uma mancha onde ela para.
  for(int n=1;n<=5;n++){
   double c=queda+n*.17*salto;if(curso<c)break;
   P g=i.p+desvio*c;cylinder(g,chao,chao+.002,.05-.004*n,.05-.004*n,0x7d0815,7);
  }
  P q=i.p+desvio*curso;
  glPushMatrix();glTranslated(q.x,q.y,chao+.17+z);
  glRotated(i.f.angle()*180/PI,0,0,1);glRotated(540*curso,0,1,0);
  glScaled(1,k,k);glTranslated(0,0,-1.66);
  desenharCabecaSolta(look,i.capacete,pm);glPopMatrix();
 }
}
