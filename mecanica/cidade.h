// Um segundo de simulação vale um minuto. A partida começa na manhã de sábado.
namespace cidade {
const char *dias[]={"SÁB","DOM","SEG","TER","QUA","QUI","SEX"};
// Minuto do dia em que a partida começa. Relógio, céu, sol e painel usam este valor.
constexpr int inicioRelogio=600,cicloClima=900;
int dia(){return int((inicioRelogio+elapsed)/1440)%7;}
struct Tempo {
 double noite,chuva,neblina,molhado,poente;
};
double chuvaTeste=-1; // De 0 a 1 fixa a chuva para testes. -1 segue o ciclo.
double suave(double x){x=clamp(x,0.,1.);return x*x*(3-2*x);}
Tempo tempo(double t){
 double h=fmod(inicioRelogio+t,1440.)/60.;
 double n=1-suave((h-5)/1.6)*suave((19.6-h)/1.8);
 if(chuvaTeste>=0)return {n,chuvaTeste,.42*chuvaTeste,chuvaTeste,4*n*(1-n)};
 double fase=fmod(t,double(cicloClima));
 auto janela=[&](double a,double b){return suave((fase-a)/19)*suave((b-fase)/25);};
 double chuva=janela(380,492);
 return {n,chuva,max(.42*chuva,janela(486,573)),janela(384,551),4*n*(1-n)};
}
struct Local{P porta,frente;const char *nome;};
const Local locais[]={{pontoMac,frenteMac,"MacLixo"},{cine::local(0,5.5),cine::frente,"Cine Arte"}};
P sala;
double rumoRua;
int perto(){
 if(online()||driving||pedalando||observing||aBordo>=0||carona>=0||emCena()||porta.tempo||policia::caso.nivel||pe.z||weapon)return 0;
 for(int i=0;i<2;i++)if((pos-locais[i].porta).len()<2.25)return i+1;
 return 0;
}
string dica(){
 if(interior)return string(locais[interior-1].nome)+(interior==1?"  •  L lanche "+carteira::reais(carteira::precoLanche):"")+"  •  Enter para sair";
 int i=perto();
 return i?string("Enter para entrar no ")+locais[i-1].nome:"";
}
void interagir(){
 if(interior){interior=0;angle=camAngle=rumoRua;pe={};until=0;return;}
 int i=perto();
 if(!i){usarTransporte();return;}
 interior=i;sala={0,4.1};rumoRua=camAngle;angle=camAngle=-PI/2;
 speed=0;pe={};trigger=false;until=0;
}
bool livre(P p){
 if(abs(p.x)>5.65||abs(p.y)>4.65)return false;
 if(interior==1){
  if(p.y< -2.15&&abs(p.x)<4.6)return false;
  for(double y:{0.,2.65})if(abs(abs(p.x)-3)<1.35&&abs(p.y-y)<1.03)return false;
 }else for(double y:{-1.8,-.15,1.5})if(abs(p.x)> .78&&abs(p.x)<5.1&&abs(p.y-y)<.72)return false;
 return true;
}
void andar(double dt,double gas,double steer,bool correr){
 P f=dir(camAngle),d=f*gas+f.right()*steer;
 d=d*(dt*(correr?4.:2.4)/max(1.,d.len()));
 if(livre(sala+P{d.x,0}))sala.x+=d.x;
 if(livre(sala+P{0,d.y}))sala.y+=d.y;
}
void visitante(P p,double a,int id,double passo=0,bool dentro=false){
 Postura gesto;
 if(!passo){gesto.cotovelo[id%2]=-42+18*sin(elapsed*4+id);gesto.braco[id%2]=-17;}
 person(p,a,passo,id,0,false,passo?nullptr:&gesto,dentro?-basePessoa(p,false,-1):0,false,-1,false,0,true,true);
}
void ambienteInterno(double aspecto){
 P alvo=sala+dir(camAngle);
 glDisable(GL_FOG);glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(75,aspecto,.04,35);
 glMatrixMode(GL_MODELVIEW);glLoadIdentity();
 gluLookAt(sala.x,-sala.y,1.62,alvo.x,-alvo.y,1.62+tan(pe.inclinacao),0,0,1);glScaled(1,-1,1);
 bool lanche=interior==1;
 int parede=lanche?0xf2d8a1:0x46263c;
 for(int i=-6;i<6;i++)for(int j=-5;j<5;j++)
  box(i+.5,j+.5,-.09,1,1,.09,lanche?((i+j)%2?0xbeb5a2:0xdad7c9):0x302738);
 for(int s:{-1,1}){
  box(s*6,0,0,.1,10,4,parede);box(0,s*5,0,12,.1,4,parede);
  box(s*5.9,0,1,.08,10,.15,lanche?0xb31c24:0xe5a654);
  for(int j=-3;j<=3;j+=3)box(s*3,j,3.89,2,.35,.08,lanche?0xfffcef:0xffc485);
 }
 box(0,0,4,12,10,.15,lanche?0xece4d6:0x211a2d);
 box(0,4.91,0,2,.1,2.55,0x413535);box(0,4.83,2.61,.94,.05,.21,0x55cf96);
 for(int s:{-1,1})box(.12*s,4.8,.88,.04,.08,.54,0xf9c760);
 if(lanche){
  box(0,-3,0,8,.86,1,0xbe3028);box(0,-3,1,8.3,1,.1,0xf4d096);
  for(int s:{-1,1}){
   box(s*2,-3,1.1,.56,.34,.36,0x303840);
   visitante({s*1.45,-4},PI/2,4+s,0,true);
   for(double y:{0.,2.65}){
    box(s*3,y,0,.15,.15,.78,0x404043);box(s*3,y,.78,1.4,1.1,.09,0xce8846);
    for(int k:{-1,1})box(s*3+k,y,0,.51,.85,.48,0xba2823);
    box(s*3,y,.87,.14,.14,.2,0xf2e2c6);
   }
  }
  for(int i=-2;i<=2;i++){
   box(i*1.66,-4.88,1.94,1.55,.1,1.13,0x252e32);
   for(int j=0;j<3;j++)box(i*1.66,-4.8,2.15+j*.26,1.-.18*j,.04,.065,j?0xffefbe:0xffae29);
  }
 }else{
  box(0,-4.8,.62,9.7,.16,3.17,0x121322);
  box(0,-4.68,.79,9.36,.1,2.84,0x96bed9);
  box(0,-4.6,.79,9.36,.05,1.04,0x377899);
  for(int i=0;i<18;i++)box(i*.5-4.3,-4.53,1.83,.46,.03,.2+.65*abs(sin(i*5.)),0x415776);
  double barco=fmod(elapsed*.35,8.)-4;
  box(barco,-4.49,1.34,1,.04,.16,0xf4e5be);box(barco,-4.48,1.5,.04,.04,.7,0xfff6ef);
  for(int s:{-1,1})for(int i=0;i<4;i++)for(double y:{-1.8,-.15,1.5}){
   double x=s*(1.55+i*.94);
   box(x,y,.32,.84,.72,.21,0x9b2646);box(x,y+.31,.35,.86,.16,.88,0x791e3d);
   box(x+.43,y,.1,.09,.65,.55,0x211926);
  }
 }
 for(int i=0;i<2;i++)if(fmod(elapsed+18*i,36.)>=12&&fmod(elapsed+18*i,36.)<24)
  visitante({i?1.8:-1.8,lanche?-1.65:3.},-PI/2,6+i,0,true);
}
void visitas(P eye){
 for(auto &l:locais)if((eye-l.porta).len()<55)for(int i=0;i<2;i++){
  double t=fmod(elapsed+18*i,36.);
  if(t>=12&&t<24)continue;
  double d=abs(t-18)-6;
  P p=l.porta+l.frente*(.1+min(2.,d*.62))+l.frente.right()*((i?1:-1)*max(0.,d-3)*.72);
  if(blocked(p,.22)||(pos-p).len()<.57)continue;
  P rumo=d>3?l.frente.right()*(i?1:-1):l.frente;
  visitante(p,rumo.angle()+(t<12?PI:0),6+i,24*sin(t*6));
 }
}
int praia(P eye,Tempo t){
 if(t.noite>.6||t.chuva>.5||eye.y<3950)return 0;
 int n=0;
 for(int i=int(floor(eye.x/16))-5;i<=int(floor(eye.x/16))+5;i++)
 for(int j=int(floor(eye.y/16))-5;j<=int(floor(eye.y/16))+5;j++){
  unsigned hash=unsigned(i)*2654435761u+unsigned(j)*7919u;
  if(dia()>1&&hash%5)continue;
  P p{i*16.+4+hash%8,j*16.+4+(hash/17)%8};
  if(!campo.visivel(p,5,1)||(eye-p).len()>70)continue;
  double h=terreno::alturaSolo(p);
  if(h>=-.01||h==terreno::cotaRua||h<=terreno::cotaMar||canalCollision(p,4.2))continue; // folga para quem passeia em volta
  int cor=hash%2?0xf47340:0x28a8ae;
  box(p.x,p.y,h,.05,.05,2.05,0xe9dfc2);
  glBegin(GL_TRIANGLES);
  for(int k=0;k<12;k++){
   color(k%2?cor:0xffefd6);v(p,h+2.45);v(p+dir(k*PI/6)*1.45,h+1.94);v(p+dir((k+1)*PI/6)*1.45,h+1.94);
  }
  glEnd();
  box(p.x,p.y+.74,h+.035,1.85,.73,.02,cor);
  visitante(p+P{-.7,-.83},0,1+hash%9);visitante(p+P{.7,-.83},PI,1+(hash/7)%9);
  double a=elapsed*.42+hash%17;
  visitante(p+dir(a)*3.5,a+PI/2,1+(hash/11)%9,29*sin(7*elapsed));
  if(++n>=14)return n;
 }
 return n;
}
}
