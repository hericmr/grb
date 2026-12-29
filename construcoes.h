// A mesma malha de janelas do Gonzaga, dimensionada pela planta local.
// A textura é compartilhada por quadra e não exige uma malha GLB por casa.
namespace construcoes {
constexpr int cores=12;
constexpr int tintas[cores]={0xfff1dc,0xecd5bd,0xc8dedc,0xf1d2bd,0xf4e8cd,0xe6e6df,0xf6d9a4,0xc9d8bd,0xe9b99c,0xb9cfdc,0xf8f4ea,0xd9c3a9};
constexpr int telhas[]={0xb76b50,0xa55840,0x956253};
GLuint modulos[fachadas::total];
// Os três marcos da Ana Costa têm acabamento próprio. Cada textura cobre
// dois andares por duas colunas, mantendo o desenho alternado dos losangos.
GLuint acabamento[4];
GLuint acabamentoAna(int tipo){
 constexpr int N=256;
 vector<unsigned char> pixels(N*N*4);
 for(int y=0;y<N;y++)for(int x=0;x<N;x++){
  double u=(x%128+.5)/128,v=(y%128+.5)/128;
  bool vidro=tipo==1;
  int rgb=vidro?0x49817a:tipo==0?0xf6f1e8:0xd79e58;
  if(tipo==3){
   rgb=u<.12?0xe7d7bf:v<.07?0xd4d0bf:v>.85?0x344046:
       v>.725?0x84999a:abs(u-.56)<.01?0x344046:0x516e74;
  }else if(tipo==0&&(x/128+y/128)%2==1){
   double dx=abs(u-.5),dy=abs(v-.5);
   if(dx<.468&&dy<.48-dx*.513)rgb=0xa53a39;
  }else{
   double recuo=vidro?.04:.21;
   if(v<.035)rgb=0xe1ded5;
   if(u>recuo&&u<1-recuo&&v>.29&&v<.79)rgb=vidro?0x244945:0x425361;
  }
  int k=4*(y*N+x);
  pixels[k]=rgb>>16;pixels[k+1]=rgb>>8;pixels[k+2]=rgb;pixels[k+3]=255;
 }
 return gonzaga_osm::enviarTextura(pixels.data(),N);
}
int tipoAna(const string &nome){
 return nome=="losangos"?0:nome=="vidro"?1:nome=="ocre"?2:-1;
}
void paredeAna(P a,P b,double base,double h,int tipo,double luz){
 double u=max(1.,round((b-a).len()/3.4))*.5;
 double andares=max(1.,round(h/3.1)-1)*.5;
 color(0xffffff,luz);
 glEnable(GL_TEXTURE_2D);
 glBindTexture(GL_TEXTURE_2D,acabamento[3]);
 glBegin(GL_QUADS);
 glTexCoord2d(0,0);v(a,relevo::altura(a)-base-.2);v(b,relevo::altura(b)-base-.2);
 v(b,0);v(a,0);
 v(a,0);glTexCoord2d(u,0);v(b,0);
 glTexCoord2d(u,.5);v(b,3);glTexCoord2d(0,.5);v(a,3);
 glEnd();
 glBindTexture(GL_TEXTURE_2D,acabamento[tipo]);
 glBegin(GL_QUADS);
 glTexCoord2d(0,0);v(a,3);glTexCoord2d(u,0);v(b,3);
 glTexCoord2d(u,andares);v(b,h);glTexCoord2d(0,andares);v(a,h);
 glEnd();glDisable(GL_TEXTURE_2D);
}
void iniciar(){
 for(int i=0;i<4;i++)acabamento[i]=acabamentoAna(i);
 constexpr int margens[fachadas::total]={32,28,24,28,34,30,38,33};
 for(int i=0;i<fachadas::total;i++)modulos[i]=fachadas::janela(i,margens[i]);
 fachadas::loja=fachadas::montarLoja();fachadas::letreiros=fachadas::montarLetreiros();fachadas::portas=fachadas::montarPortas();
}

// Casas alternam dois ou três estilos por quadra. Isso mantém poucas trocas de textura.
int estilo(const Shape &s,int tom){
 constexpr int casas[]={fachadas::Simples,fachadas::Veneziana,fachadas::Grade};
 constexpr int altos[]={fachadas::Sacada,fachadas::Pilastra,fachadas::Simples,fachadas::Pastilha,fachadas::Cobogo,fachadas::Faixa,fachadas::Sacada};
 return s.h<=10?casas[tom%3]:altos[tom/7%7];
}
int tinta(int tom){return tintas[(tom/3)%cores];}

// Chamado dentro de GL_QUADS. Abaixo da soleira só há reboco.
void parede(P a,P b,double base,double h,int tinta,double luz,double deslocamento=0){
 double comprimento=(a-b).len();
 double u=comprimento<1.5?0.:round(comprimento/2.);
 double andares=max(1.,round(h/3.1));
 u*=.5;andares*=.5; // Cada textura tem duas janelas em cada direção.
 color(tinta,luz*.77);
 glTexCoord2d(0,0);
 v(a,min(base,relevo::altura(a))-.2+deslocamento);
 v(b,min(base,relevo::altura(b))-.2+deslocamento);
 base+=deslocamento;
 v(b,base);v(a,base);
 v(a,base);glTexCoord2d(u,0);v(b,base);
 color(tinta,luz*1.08);
 glTexCoord2d(u,andares);v(b,base+h);
 glTexCoord2d(0,andares);v(a,base+h);
}

// Apenas quadriláteros convexos comportam esta cumeeira sem sair da planta.
bool quatroAguas(const Shape &s,double topo,int tom){
 if(s.h>10||s.pts.size()!=4)return false;
 const auto &p=s.pts;
 double sentido=0;
 for(int i=0;i<4;i++){
  P a=p[(i+1)%4]-p[i],b=p[(i+2)%4]-p[(i+1)%4];
  double curva=a.x*b.y-a.y*b.x;
  if(abs(curva)<.01||curva*sentido<0)return false;
  sentido=curva;
 }
 int k=(p[1]-p[0]).len()>(p[2]-p[1]).len()?1:0;
 P a=p[k],b=p[k+1],c=p[k+2],d=p[(k+3)%4];
 P meio=(a+b)*.5,eixo=(c+d)*.5-meio;
 double largura=((b-a).len()+(c-d).len())*.5;
 double recuo=min(.5,largura*.5/max(.01,eixo.len()));
 P r=meio+eixo*recuo,t=meio+eixo*(1-recuo);
 double z=topo+min(2.,largura*.23);
 int telha=telhas[tom%3];
 auto face=[&](P u,P w,P ponta,P fim){
  P n=(w-u).right();n=n*((sentido>0?-1.:1.)/max(.01,n.len()));
  color(telha,.9-.12*(n.x+n.y));
  v(u,topo);v(w,topo);v(ponta,z);
  if((fim-ponta).len()>.00001){v(u,topo);v(ponta,z);v(fim,z);}
 };
 glBegin(GL_TRIANGLES);
 face(a,b,r,r);face(b,c,t,r);face(c,d,t,t);face(d,a,r,t);
 glEnd();
 return true;
}
// Platibanda, casa de máquinas, caixa d'água e antena, que recortam o céu.
void topoPredio(const Shape &s,double topo,int tom){
 const auto &p=s.pts;P centro;double area=0;
 for(size_t i=0;i<p.size();i++){P a=p[i],b=p[(i+1)%p.size()];centro=centro+a;area+=(a.x*b.y-b.x*a.y)*.5;}
 centro=centro*(1./p.size());area=abs(area);
 bool alto=s.h>10;
 if(alto){
  P a=p.back();int cor=tinta(tom);glBegin(GL_QUADS);
  for(P b:p){
   P n=(b-a).right()*(1/max(.001,(b-a).len()));if(n.dot(a-centro)<0)n=n*(-1);
   double luz=.92-.14*n.x-.16*n.y;P d=n*-.22;
   color(cor,luz);v(a,topo);v(b,topo);v(b,topo+.95);v(a,topo+.95);
   color(0xefe9dc,.98);v(a,topo+.95);v(b,topo+.95);v(b+d,topo+.95);v(a+d,topo+.95);
   color(cor,luz*.66);v(a+d,topo);v(b+d,topo);v(b+d,topo+.95);v(a+d,topo+.95);
   a=b;
  }
  glEnd();
 }
 if(area<45||!s.inside(centro))return;
 double lado=1e9;P a=p.back();for(P b:p){lado=min(lado,(closest(centro,a,b)-centro).len());a=b;}
 if(alto){
  if(lado<2.2)return;
  double l=min(3.4,lado*.62),h=2.6+tom%3*.5;
  P f=p[1]-p[0];
  glPushMatrix();glTranslated(centro.x,centro.y,topo);glRotated(f.angle()*180/PI,0,0,1);
  box(0,0,0,l*2,l*1.3,h,0xe2dacb);box(0,0,h,l*2+.3,l*1.3+.3,.18,0xb9b1a3);
  if(tom%2)box(l*.3,0,h+.18,l,l,1.3,0xd4ccbd);
  box(-l*.7,0,h+.18,.07,.07,3.2,0x70767a);box(-l*.7,0,h+2.6,.05,1.3,.05,0x70767a);
  glPopMatrix();
 }else if(tom%3==0&&lado>1.3){
  // Caixa d'água azul das casas de laje.
  P q=centro+dir(tom)*min(1.6,lado-1.1);
  cylinder(q,topo,topo+.35,.5,.5,0xbdb5a7,8);cylinder(q,topo+.35,topo+1.2,.62,.74,0x3f7fb5,10);cylinder(q,topo+1.2,topo+1.34,.78,.4,0x5b97c6,10);
 }
}
// Porta e garagem das casas, dentro de GL_QUADS com fachadas::portas. Encaixam entre as colunas de janelas.
void entradas(P a,P b,P n,double z,double luz,int tom){
 double l=(b-a).len();if(l<5)return;
 int u=int(round(l/2.));P f=(b-a)*(1/l),A=a+n*.05;double passo=l/u;
 int meio=clamp(int(u*(.3+.1*(tom%5))),1,u-1);
 color(0xffffff,min(1.1,luz*1.1));
 auto folha=[&](double x,double meia,double h,double u0,double u1){
  P p=A+f*(x-meia),q=A+f*(x+meia);
  glTexCoord2d(u0,0);v(p,z);glTexCoord2d(u1,0);v(q,z);glTexCoord2d(u1,.99);v(q,z+h);glTexCoord2d(u0,.99);v(p,z+h);
 };
 double x=meio*passo,u0=(tom/3%4)*.125;folha(x,.62,2.3,u0+.004,u0+.121);
 if(l<8||tom%3==0)return;
 double g=clamp((meio>u/2?1:u-1)*passo,1.7,l-1.7);
 u0=.5+.25*(tom/5%2);if(abs(g-x)>2.2)folha(g,1.45,2.6,u0+.002,u0+.248);
}
void cobertura(const Shape &s,double topo,int tom){
 if(quatroAguas(s,topo,tom))return;
 constexpr int lajes[]={0xd5cbbb,0xb9b4aa,0xc9b8a0,0xa9aba8};
 color(s.h<=10&&tom%3?telhas[tom%3]:lajes[tom/5%4],.94);
 telhadoPoligono(s.pts,topo);topoPredio(s,topo,tom);
}
}
