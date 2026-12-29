// Incluído no namespace marcos, após as primitivas compartilhadas.
// Eixo X paralelo à ciclovia. A avenida fica em +Y.
namespace sapo {
constexpr double agua=.41;
constexpr int louca=0xfaf8ed,ouro=0xad8346,verde=0x278852;
void escultura(){
 // Sapo sentado, patas dobradas e olhos salientes, voltado para a borda.
 oval(0,1.19,1.36,.235,.34,.245,verde);
 oval(0,1.38,1.51,.226,.16,.22,0x83b66b);
 oval(0,1.41,1.69,.28,.235,.17,verde);
 oval(0,1.57,1.66,.208,.079,.02,0x174431);
 for(int s:{-1,1}){
  oval(s*.216,1.12,1.28,.145,.24,.15,0x25784b);
  oval(s*.255,1.27,1.16,.085,.28,.06,verde);
  ramo({s*.16,1.37},1.54,{s*.17,1.55},1.15,.067,.04,verde);
  oval(s*.18,1.57,1.145,.074,.118,.035,verde);
  oval(s*.147,1.45,1.81,.095,.097,.105,0x399454);
  oval(s*.147,1.525,1.83,.069,.05,.064,0xe4bf4b);
  oval(s*.147,1.569,1.83,.042,.018,.038,0x172c24);
 }
 // Corpos curvos dos peixes e caudas bifurcadas sob a taça.
 glRotated(45,0,0,1);
 for(int s:{-1,1}){
  for(int i=0;i<12;i++){
   double t=i/12.,u=(i+1)/12.;
   auto posPeixe=[&](double f){return P{s*.18*cos(f*PI),.68+s*.081*sin(f*PI)};};
   ramo(posPeixe(t),1.25+.48*t,posPeixe(u),1.25+.48*u,.113-.078*t,.113-.078*u,0xf19a8c,10);
  }
  oval(s*.18,.69,1.24,.125,.122,.143,0xe99083);
  oval(s*.18,.802,1.29,.022,.022,.022,0x392a23);
  for(int j:{-1,1})ramo({-s*.18,.68},1.72,{-s*.18+j*.085,.71},1.83,.029,.066,0xd06b60);
 }
}
struct Bico{P origem,destino;double altura;};
const array<Bico,128> bicos=[](){
 array<Bico,128> b{};
 int n=0;
 // Distribuição aproximada dos bicos nas quatro rodas e nas duas fileiras.
 for(int s:{-1,1}){
  for(P centro:{P{12.*s,0},P{8.5*s,-2.65}})
   for(int i=0;i<24;i++)b[n++]={centro+dir(i*PI/12)*2.85,centro+dir(i*PI/12)*.42,1.28};
  for(int i=0;i<16;i++){
   double x=(i-7.5)*1.36;
   b[n++]={{x,s*8.1},{x,s*5.35},1.65};
  }
 }
 assert(n==int(b.size()));return b;
}();
void modelo(bool perto){
 // Piso de circulação, faixas de grama nas extremidades e bordas baixas.
 box(0,0,0,46,32,.116,0xc6c1b6);
 for(int s:{-1,1}){
  box(0,13.95*s,.116,46,4.1,.012,0xb8bfbe);
  box(0,16*s,.06,46,.22,.15,0x818b83);
  box(18*s,0,.12,10,23.6,.025,0x618449);
  box(s*25,0,0,4,24,.128,0xb8bfbe);
  for(int k:{-1,1}){
   P c{23.*s,12.*k};
   for(int i=0;i<18;i++){
    auto curva=[&](int j){double a=j*PI/36;return c+P{s*4*cos(a),k*4*sin(a)};};
    P a=curva(i),b=curva(i+1);
    color(0xb8bfbe);glBegin(GL_TRIANGLES);v(c,.128);v(a,.128);v(b,.128);glEnd();
    color(0x818b83);quad(a,b,0,.21);
   }
   box(s*19,k*8.7,.09,5,1.05,.42,0x587339);
   if(perto)for(int i=0;i<24;i++)
    oval(s*19+2.3*cos(i*2.4),k*8.7+.48*sin(i*2.4),.52,.28,.26,.18,i%3?0x833c2c:0xa7963b);
  }
  // Iluminação do passeio, com braço duplo e luminárias baixas.
  if(perto){
   P base{0,s*11.92};
   ramo(base,.12,base,7.9,.104,.056,0xeeeae2,10);
   for(int k:{-1,1}){
    ramo(base,7.6,base+P{1.1*k,0},7.88,.047,.035,0xbdbebe);
    box(k*1.15,base.y,7.79,.54,.34,.13,0xedece0);
   }
  }
  // Bancos de alvenaria nos dois lados do passeio.
  for(int k:{-1,1}){
   box(21*s,k*4,.06,.68,4,.42,louca);
   box(21.26*s,k*4,.46,.16,4,.45,louca);
  }
 }
 // O contorno é um retângulo com duas meias-luas laterais.
 auto borda=[](P a,P b){
  P n=(b-a).right()*(-1./(b-a).len());
  color(0xbee1b3);quad(a,b,.07,.54);
  color(louca);quad(a+n*.42,b+n*.42,.07,.54);
  glBegin(GL_QUADS);
  for(auto f:{0.,.13}){
   color(f==0?0xf9f3e9:0xb35841);
   double fim=f==0?.13:.42;
   v(a+n*f,.54);v(b+n*f,.54);v(b+n*fim,.54);v(a+n*fim,.54);
  }
  glEnd();
 };
 for(int s:{-1,1}){
  borda({12.*s,10.*s},{-12.*s,10.*s});
  borda({12.*s,-10.*s},{12.*s,-5.5*s});borda({12.*s,5.5*s},{12.*s,10.*s});
  P c{12.*s,0};
  for(int i=0;i<32;i++){
   P a=c+dir(PI*(i/32.-.5))*(5.5*s),b=c+dir(PI*((i+1)/32.-.5))*(5.5*s);
   borda(a,b);glBegin(GL_TRIANGLES);color(0x3cbdd1);v(c,agua);v(a,agua);v(b,agua);glEnd();
  }
 }
 glBegin(GL_QUADS);
 for(int i=-24;i<24;i++)for(int j=-20;j<20;j++){
  for(P p:{P{0,0},P{1,0},P{1,1},P{0,1}}){
   double x=(i+p.x)*.5,y=(j+p.y)*.5;
   color(0x3cbdd1,1+.04*sin(3*x+y)*cos(5*y-x));v({x,y},agua);
  }
 }
 glEnd();
 // Floreira branca e saída de água do lado da praia.
 box(0,-10.9,.07,5,1.8,1.1,louca);box(0,-10.9,1.18,4.65,1.45,.08,0x568042);
 box(0,-10,1.2,3.9,.64,1.13,louca);
 if(perto)for(int i=-7;i<=7;i++)oval(i*.29,-11.1,1.33,.21,.36,.23,i%2?0x84a348:0x537231);
 // Tambor azul, prato branco e pedestal com molduras douradas.
 auto torno=[](double z,double h,double a,double b,int cor){cilindroCor({},z,h,a,b,48,cor);};
 torno(.4,1,1.85,1.85,0x269fd0);torno(.97,1.11,1.99,1.99,louca);
 anelM({},1.1,1.19,1.81,1.99,48,louca);
 torno(1.1,1.79,.68,.60,louca);torno(1.75,1.9,.72,.74,ouro);
 for(int i=0;i<10;i++){
  auto raio=[](double t){return .32+.82*t*t;};
  torno(1.9+i*.124,1.9+(i+1)*.124,raio(i*.1),raio((i+1)*.1),louca);
 }
 torno(3.14,3.23,1.14,1.19,ouro);anelM({},3.22,3.29,1.11,1.19,48,ouro);
 torno(3.23,3.25,1.1,1.1,0x75ced6);
 if(!perto)return;
 for(int i=0;i<4;i++){glPushMatrix();glRotated(i*90,0,0,1);escultura();glPopMatrix();}
 // Tubos submersos, visíveis em azul através da lâmina de água.
 for(int s:{-1,1}){
  for(P c:{P{12.*s,0},P{8.5*s,-2.65}})
   anelM(c,agua-.02,agua+.012,2.79,2.91,64,0x288da7);
  box(0,s*8.1,agua,20.5,.09,.012,0x328fa6);
 }
 for(auto &b:bicos)cilindroCor(b.origem,.41,.49,.056,.038,7,0x4b7e84);
}
// Fluxos parabólicos com gotas em movimento. Uma chamada para todos os jatos.
void jatos(double tempo){
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glBegin(GL_QUADS);
 int k=0;
 for(auto &b:bicos){
  double fase=++k*2.39,altura=b.altura+.09*sin(tempo*3+fase);
  P d=b.destino-b.origem,n=d.right()*(.016/d.len());
  auto z=[&](double t){return .49-.075*t+4*t*(1-t)*altura;};
  for(int i=0;i<12;i++){
   double t=i/12.,u=(i+1)/12.;
   P p=b.origem+d*t,q=b.origem+d*u;
   glColor4d(.87,.98,1,.55+.16*cos(20*t-10*tempo+fase));
   v(p-n,z(t));v(p+n,z(t));v(q+n,z(u));v(q-n,z(u));
  }
  for(int i=0;i<6;i++){
   double t=fmod(tempo*1.05+fase+i/6.,1.);
   P p=b.origem+d*t+n*(5*t*sin(i*3+fase));
   double h=z(t)+.06*sin(fase+i);
   glColor4d(.96,1,1,.85);
   v(p-n*2,h);v(p,h+.054);v(p+n*2,h);v(p,h-.054);
  }
  P q=b.destino;
  glColor4d(.91,1,1,.58);
  double onda=fmod(tempo*1.55+fase,1.);
  double raio=.08+.36*onda;
  glColor4d(.80,.98,1,.48*(1-onda));
  for(int i=0;i<8;i++){
   P a=dir(i*PI/4),b=dir((i+1)*PI/4);
   v(q+a*raio,agua+.017);v(q+b*raio,agua+.017);
   v(q+b*(raio+.025),agua+.017);v(q+a*(raio+.025),agua+.017);
  }
  glColor4d(.91,1,1,.65);
  double r=.08+.06*sin(fase+tempo*9);
  for(P p:{P{-r,0},P{0,r},P{r,0},P{0,-r}})v(q+p,agua+.013);
 }
 glEnd();
 ramo({},3.24,{},4.19+.14*sin(tempo*4),.12,.055,0xd7faff,10);
 glBegin(GL_QUADS);
 for(int i=0;i<80;i++){
  double t=fmod(tempo*1.2+i*.618,1.);
  P p=dir(i*2.39)*(.095+t*(.65+.13*sin(i*4.)));
  double h=3.26+4*t*(1-t)*(1.02+.24*cos(i*3.7));
  glColor4d(.97,1,1,.81);
  v(p+P{-.025,0},h);v(p,h+.063);v(p+P{.025,0},h);v(p,h-.063);
 }
 glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
}
