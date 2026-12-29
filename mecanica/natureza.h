// Gaivotas, pombos, papéis e efeitos de chuva no chão. Código próprio do GRB; o comportamento
// está descrito no LEIA-ME. É só visual: usa sorteio próprio e não altera a simulação.
namespace natureza {
// Cada grupo pode ser desligado nos Ajustes ou no console.
int aves=1,papeis=1,chuva=1;
mt19937 dado(4051);
double sorte(double a,double b){return uniform_real_distribution<double>(a,b)(dado);}
float chao(P p){return float(relevo::altura(p)+terreno::alturaSolo(p));}
bool naRua(P p){return terreno::alturaSolo(p)==terreno::cotaRua;}
bool pisavel(P p,double folga){
 double h=terreno::alturaSolo(p);
 return h>terreno::cotaMar+.3&&!canalCollision(p,folga+.6)&&!blocked(p,folga);
}
// Tudo o que anda depressa perto da câmera: serve para o susto, o vento e o borrifo.
struct Movel{P p,f;double v;};
vector<Movel> moveis;
void juntarMoveis(P olho){
 moveis.clear();
 if(driving)moveis.push_back({pos,dir(angle),speed});
 for(auto &t:traffic)if((t.p-olho).len()<60&&abs(t.v)>2)moveis.push_back({t.p,dir(t.a),t.v});
}

struct Gaivota{P centro;double raio,altura,giro,fase,ritmo;bool viva=false;};
array<Gaivota,12> gaivotas;
void renascer(Gaivota &g,P olho){
 // A maioria nasce à frente e baixo, onde a câmera alcança.
 P c=olho+dir(dado()%3?campo.frente.angle()+sorte(-.8,.8):sorte(0,2*PI))*sorte(18,80);
 if(terreno::distanciaMar(c)>130&&terreno::alturaSolo(c)>terreno::cotaMar)return;
 g={c,sorte(7,20),sorte(4,11),sorte(0,2*PI),sorte(0,20),sorte(.8,1.25)*(dado()%2?1:-1),true};
}
void desenharGaivota(const Gaivota &g){
 // Sobe e desce devagar enquanto dá a volta. Alterna batidas e planeio.
 double a=g.giro;
 P p=g.centro+dir(a)*g.raio;
 if(!campo.dentro(p,140)||!campo.visivel(p,1,g.altura))return;
 double z=g.altura+1.6*sin(elapsed*.31+g.fase)+max(0.,relevo::altura(p));
 constexpr double T=1.5; // Um pouco maior que a real, para aparecer de longe.
 P f=dir(a).right()*(dir(a).right().dot(dir(a+.1)-dir(a))*g.ritmo>0?1:-1),r=f.right()*T;f=f*T;
 double esforco=clamp(.35+.9*sin(elapsed*.55+g.fase),.06,1.),bate=sin(elapsed*8.5*abs(g.ritmo)+g.fase)*esforco;
 double meio=.13+.25*bate,ponta=.06+.69*sin(elapsed*8.5*abs(g.ritmo)+g.fase-.7)*esforco;
 double inclina=.16*(g.ritmo>0?1:-1);
 for(int s:{-1,1}){
  P o=p+r*(s*.07),m=p+r*(s*.36)+f*.05,t=p+r*(s*.78)-f*.13;
  double zo=z+.05,zm=z+meio+s*inclina*.36,zt=z+ponta+s*inclina*.78;
  color(0x9aa4ae);
  v(o+f*.13,zo);v(m+f*.09,zm);v(m-f*.10,zm);
  v(o+f*.13,zo);v(m-f*.10,zm);v(o-f*.13,zo);
  v(m+f*.09,zm);color(0x3a4046);v(t,zt);color(0x8b959f);v(m-f*.10,zm);
  color(s>0?0xffffff:0xe9edf0);
  v(p+f*.36,z+.03);v(o,z);v(p-f*.36,z+.02);
  v(p+f*.36,z+.03);v(p,z-.09);v(p-f*.36,z+.02);
 }
 color(0xe8a32c);v(p+f*.45,z+.01);v(p+f*.34+r*.02,z+.04);v(p+f*.34-r*.02,z);
}

struct Bando{
 struct Pombo{P p;double z=0,rumo=0,fase=0;P vel;double sobe=0;int tom=0;};
 array<Pombo,7> pombos;P centro;double voo=-1,espera=0;bool vivo=false;
};
array<Bando,3> bandos;
void pousar(Bando &b,P olho){
 P c=olho+dir(sorte(0,2*PI))*sorte(13,42);
 if(naRua(c)||terreno::distanciaMar(c)<6||!pisavel(c,.7))return;
 b.centro=c;b.voo=-1;b.vivo=true;
 for(auto &q:b.pombos){
  P p=c+dir(sorte(0,2*PI))*sorte(.2,1.7);
  if(naRua(p)||!pisavel(p,.15))p=c+dir(sorte(0,2*PI))*.4;
  q={p,chao(p),sorte(0,2*PI),sorte(0,9),{},0,int(dado()%3)};
 }
}
void espantarBando(Bando &b,P perigo){
 b.voo=0;
 for(auto &q:b.pombos){
  P fuga=q.p-perigo;double a=fuga.angle()+sorte(-.65,.65);
  q.rumo=a;q.vel=dir(a)*sorte(3.6,6.);q.sobe=sorte(2.2,3.6);
 }
}
void desenharPombo(const Bando::Pombo &q,double voo){
 constexpr int tons[]={0x7d8793,0x989ea6,0x626b77};
 P f=dir(q.rumo),r=f.right(),p=q.p;double z=q.z+(voo<0?.04:0);
 // No chão, cada um cisca em um momento diferente.
 double ciclo=fmod(elapsed*1.1+q.fase,4.),bica=voo<0&&ciclo<1.2?abs(sin(ciclo*PI/.4)):0;
 int tom=tons[q.tom];
 P peito=p+f*.12,rabo=p-f*.23,cab=p+f*(.14+.07*bica);double zp=z+.10,zc=z+.235-.17*bica;
 for(int s:{-1,1}){
  P lado=p+r*(s*.075)-f*.01;double sol=s>0?1:.82;
  color(tom,1.12*sol);v(peito,zp+.05);v(lado,z+.08);v(p-f*.03,z+.155);
  color(tom,.95*sol);v(rabo,z+.05);v(p-f*.03,z+.155);v(lado,z+.08);
  color(tom,.62*sol);v(peito,zp);v(p,z+.005);v(lado,z+.08);
  v(rabo,z+.05);v(lado,z+.08);v(p,z+.005);
  color(0x2c3138,sol);v(rabo-f*.05+r*(s*.035),z+.045);v(rabo+f*.08,z+.10);v(rabo+f*.05,z+.05); // cauda
  color(0x47705f,sol);v(peito-f*.05,zp+.055);v(peito+r*(s*.035),zp);v(cab,zc);                  // pescoço
  color(0x5d6874,sol);v(cab-f*.035,zc);v(cab+r*(s*.03),zc+.012);v(cab+f*.075,zc-.004);v(cab-f*.035,zc);v(cab+r*(s*.03),zc+.012);v(cab,zc+.042);
  if(voo<0){color(0xb4574c);P pe=p+r*(s*.03);v(pe,z+.03);v(pe+f*.03,z-.04);v(pe-f*.005,z-.04);continue;}
  double bate=sin(elapsed*27+q.fase);
  P o=p+r*(s*.05),m=p+r*(s*.2)+f*.05,t=p+r*(s*.36)-f*.06;
  color(tom,1.15*sol);v(o+f*.09,z+.13);v(m,z+.13+.11*bate);v(o-f*.11,z+.12);
  color(0x3d444d);v(m,z+.13+.11*bate);v(t,z+.13+.24*bate);v(o-f*.11,z+.12);
 }
}

struct Folha{P p,vel;double z=0,piso=0,sobe=0,giro=0,fase=0,tam=.1;int cor=0;bool voando=false,viva=false;};
array<Folha,26> folhas;
void soltar(Folha &n,P olho){
 P p=olho+dir(sorte(0,2*PI))*sorte(5,34);
 double h=terreno::alturaSolo(p);
 if(h<-.4||!pisavel(p,.1))return;
 constexpr int cores[]={0xf1eee4,0xe4dcc6,0xd9e2e8,0x8a6b35,0x6f7a35,0xa9803e};
 int k=dado()%6;
 n={p,{},0,chao(p)+.03,0,sorte(0,2*PI),sorte(0,9),k<3?sorte(.09,.15):sorte(.05,.08),cores[k],false,true};
 n.z=n.piso;
}
void moverFolha(Folha &n,double dt,double molhado){
 if(!n.voando){
  if(molhado>.35)return; // Papel molhado gruda no chão.
  for(auto &m:moveis){
   if(abs(m.v)<3.5)continue;
   P d=n.p-m.p;double lado=abs(d.dot(m.f.right())),frente=d.dot(m.f);
   if(lado>2.1||abs(frente)>3.4)continue;
   double forca=min(1.,abs(m.v)/16)*(1-.3*lado);
   n.voando=true;n.vel=m.f*(m.v*.24*forca)+dir(sorte(0,2*PI))*(1.1*forca);n.sobe=sorte(1.4,3.1)*forca;
   return;
  }
  // Rajada: o vento passa por faixas da rua, e não por todas as folhas de uma vez.
  if(sin(elapsed*.23+(n.p.x+n.p.y)*.02)>.94&&sorte(0,1)<dt*.5){
   n.voando=true;n.vel=dir(.7)*sorte(.8,1.9);n.sobe=sorte(.5,1.1);
  }
  return;
 }
 n.sobe-=dt*(2.6+3*molhado);n.sobe=max(n.sobe,-.75-molhado);
 n.vel=n.vel*exp(-1.1*dt);
 P balanco=dir(n.fase+elapsed*2.7)*(.5*min(1.,n.z-n.piso));
 n.p=n.p+(n.vel+balanco)*dt;n.z+=n.sobe*dt;n.giro+=dt*(3+2*n.vel.len());
 if(n.z<n.piso&&n.sobe<0){
  if(!pisavel(n.p,.05)){n.viva=false;return;}
  n.piso=chao(n.p)+.03;n.z=n.piso;n.voando=false;
 }
}
void desenharFolha(const Folha &n){
 if(!campo.dentro(n.p,42)||!campo.visivel(n.p,.5,n.z-relevo::altura(n.p)))return;
 P a=dir(n.giro)*n.tam,b=a.right()*.7;
 double x=n.voando?sin(elapsed*6+n.fase)*n.tam:.004,y=n.voando?cos(elapsed*4.3+n.fase)*n.tam*.8:.012;
 color(n.cor,n.voando?.92+.08*sin(elapsed*6+n.fase):.94);
 v(n.p+a+b,n.z+x);v(n.p+a-b,n.z+y);v(n.p-a-b,n.z-min(x,.0));
 v(n.p+a+b,n.z+x);v(n.p-a-b,n.z-min(x,.0));v(n.p-a+b,n.z+max(0.,-y));
}

// Avança e desenha aves e papéis. Tudo sai em um único lote, sem textura.
double antes=0;P olhoAntes{};
void vida(P olho,cidade::Tempo t){
 double dt=clamp(elapsed-antes,0.,.1);
 if(elapsed<antes||(olho-olhoAntes).len()>60){
  for(auto &g:gaivotas)g.viva=false;
  for(auto &b:bandos)b.vivo=false;
  for(auto &n:folhas)n.viva=false;
 }
 antes=elapsed;olhoAntes=olho;
 juntarMoveis(olho);
 double fator=qualidade::perfil().detalhe*(economia?.5:1);
 bool recolhe=t.chuva>.35||t.noite>.7;
 glDisable(GL_TEXTURE_2D);glBegin(GL_TRIANGLES);
 if(aves){
  int n=int(gaivotas.size()*fator),tentativas=1;
  for(int i=0;i<n;i++){
   auto &g=gaivotas[i];
   if(g.viva&&(g.centro-olho).len()>140)g.viva=false;
   if(!g.viva){if(!recolhe&&tentativas-->0)renascer(g,olho);continue;}
   g.giro+=dt*g.ritmo*7.5/g.raio;
   if(recolhe){g.altura+=dt*2.5;if(g.altura>45)g.viva=false;}
   desenharGaivota(g);
  }
  tentativas=1;
  for(auto &b:bandos){
   if(b.vivo&&(b.centro-olho).len()>58)b.vivo=false;
   if(!b.vivo){if(!recolhe&&elapsed>=b.espera&&tentativas-->0)pousar(b,olho);continue;}
   if(b.voo<0){
    double d=(pos-b.centro).len();
    if(d<(driving?6.5:pe.agachar>.5?2.:3.4)||(flash>0&&d<40)||recolhe)espantarBando(b,recolhe?b.centro-dir(.7)*5:pos);
    else for(auto &m:moveis)if((m.p-b.centro).len()<4.6){espantarBando(b,m.p);break;}
   }else b.voo+=dt;
   if(b.voo>5.5){b.vivo=false;b.espera=elapsed+sorte(4,12);continue;}
   bool ve=campo.dentro(b.centro,60);
   for(auto &q:b.pombos){
    if(b.voo>=0){q.p=q.p+q.vel*dt;q.z+=q.sobe*dt;q.vel=q.vel*(1+.25*dt);}
    if(ve&&campo.visivel(q.p,.6,q.z-relevo::altura(q.p)))desenharPombo(q,b.voo);
   }
  }
 }
 if(papeis){
  int n=int(folhas.size()*fator),tentativas=2;
  for(int i=0;i<n;i++){
   auto &q=folhas[i];
   if(q.viva&&(q.p-olho).len()>46)q.viva=false;
   if(!q.viva){if(tentativas-->0)soltar(q,olho);continue;}
   moverFolha(q,dt,t.molhado);if(q.viva)desenharFolha(q);
  }
 }
 glEnd();
}

// Poças: lugares fixos da rua, em uma grade de 9 m. O teste do chão é guardado.
struct Poca{bool existe=false;P c;double a,b,giro;};
map<pair<int,int>,Poca> pocas;
const Poca &poca(int i,int j){
 auto it=pocas.find({i,j});if(it!=pocas.end())return it->second;
 if(pocas.size()>3000)pocas.clear();
 Poca q;unsigned h=unsigned(i)*2654435761u^unsigned(j)*3266489917u;h^=h>>15;
 if(h%5<2){
  q.c={i*9.+1+(h>>4)%70*.1,j*9.+1+(h>>11)%70*.1};q.a=.7+(h>>18)%10*.11;q.b=q.a*(.45+(h>>22)%5*.07);q.giro=(h>>25)*.1;
  q.existe=naRua(q.c);
  for(int k=0;k<8&&q.existe;k++){P d=dir(k*PI/4);q.existe=naRua(q.c+dir(q.giro)*(d.x*q.a*1.15)+dir(q.giro).right()*(d.y*q.b*1.15));}
 }
 return pocas[{i,j}]=q;
}
void desenharPocas(P olho,cidade::Tempo t){
 if(!chuva||t.molhado<.05)return;
 double alcance=36*qualidade::perfil().particulas;
 glDisable(GL_TEXTURE_2D);glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glBegin(GL_TRIANGLES);
 int x=int(floor(olho.x/9)),y=int(floor(olho.y/9)),n=int(alcance/9)+1,novas=6;
 for(int i=x-n;i<=x+n;i++)for(int j=y-n;j<=y+n;j++){
  if(!pocas.count({i,j})&&novas--<=0)continue;
  auto &q=poca(i,j);if(!q.existe)continue;
  double d=(q.c-olho).len();
  if(d>alcance||!campo.visivel(q.c,1.6,0))continue;
  P f=dir(q.giro),r=f.right();
  double some=clamp((alcance-d)/9,0.,1.)*min(1.,t.molhado*1.3),dia=1-t.noite;
  // Reflexo do céu: mais claro e mais forte quanto mais rasante for a vista.
  double rasante=clamp(d/16,0.,1.),alfa=(.42+.33*rasante)*some;
  double R=.05+dia*(.17+.19*rasante),G=.065+dia*(.23+.22*rasante),B=.09+dia*(.25+.23*rasante);
  auto ponto=[&](double a,double k,double z){P e=dir(a),w=q.c+f*(e.x*q.a*k)+r*(e.y*q.b*k);v(w,relevo::altura(w)+terreno::cotaRua+z);};
  for(int k=0;k<14;k++){
   double a=k*PI/7,b=(k+1)*PI/7,ka=1+.13*sin(3*a+q.giro),kb=1+.13*sin(3*b+q.giro);
   glColor4d(R,G,B,alfa);ponto(0,0,.02);ponto(a,.8*ka,.02);ponto(b,.8*kb,.02);
   ponto(a,.8*ka,.02);glColor4d(R,G,B,0);ponto(a,ka,.02);ponto(b,kb,.02);
   glColor4d(R,G,B,alfa);ponto(a,.8*ka,.02);glColor4d(R,G,B,0);ponto(b,kb,.02);glColor4d(R,G,B,alfa);ponto(b,.8*kb,.02);
  }
  if(t.chuva<.1||d>17)continue;
  // Anéis das gotas, cada um em um ponto e um momento.
  for(int k=0;k<3;k++){
   double ciclo=elapsed*1.5+k*.37+q.giro,u=ciclo-floor(ciclo),s=floor(ciclo)*2.4+k;
   P c=q.c+f*(sin(s)*q.a*.5)+r*(cos(s*1.7)*q.b*.5);double raio=.04+.24*u,z=relevo::altura(c)+terreno::cotaRua+.026;
   glColor4d(.8,.87,.92,.45*(1-u)*t.chuva*some);
   for(int m=0;m<10;m++){
    P a=dir(m*PI/5),b=dir((m+1)*PI/5);
    v(c+a*raio,z);v(c+b*raio,z);v(c+b*(raio+.022),z);v(c+a*raio,z);v(c+b*(raio+.022),z);v(c+a*(raio+.022),z);
   }
  }
 }
 glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}

struct Respingo{P p;double z=0,quando=-9;};
array<Respingo,80> respingos;
// Respingos no chão e borrifo atrás das rodas.
void desenharChuva(P olho,cidade::Tempo t){
 if(!chuva||t.molhado<.05)return;
 glDisable(GL_TEXTURE_2D);glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 if(t.chuva>.05){
  constexpr double dura=.26;
  int n=int(respingos.size()*t.chuva*qualidade::perfil().particulas),novos=8;
  glBegin(GL_LINES);
  for(int i=0;i<n;i++){
   auto &g=respingos[i];double u=(elapsed-g.quando)/dura;
   if(u<0||u>1){
    if(novos--<=0)continue;
    P p=olho+dir(campo.frente.angle()+sorte(-.75,.75))*(2.5+15*sqrt(sorte(0,1)));
    double h=terreno::alturaSolo(p);
    g={p,h<terreno::cotaMar+.05?relevo::altura(p)+terreno::cotaMar:relevo::altura(p)+h,elapsed+sorte(0,.12)};
    continue;
   }
   double alto=.17*4*u*(1-u),abre=.03+.11*u;
   for(int k=0;k<4;k++){
    P d=dir(i+k*PI/2);
    glColor4d(.86,.92,.96,.1*(1-u));v(g.p+d*(abre*.4),g.z+.02);
    glColor4d(.88,.94,.98,.62*(1-u));v(g.p+d*abre,g.z+.03+alto);
   }
  }
  glEnd();
 }
 glBegin(GL_TRIANGLES);int feitos=0;
 // Gotas próximas em coordenadas do mundo: passam pela câmera quando o jogador anda.
 if(t.chuva>.05){
  constexpr double lado=15,alto=8;
  P vento=dir(.7)*(.10+.09*sin(elapsed*.37)+.05*sin(elapsed*1.3)),meia=campo.frente.right()*.006;
  auto volta=[](double x,double n){return x-floor(x/n)*n;};
  for(int i=0;i<int(170*t.chuva*qualidade::perfil().particulas);i++){
   double cai=volta(i*3.717-elapsed*(8.6+i%5*.4)-campo.altura,alto),z=campo.altura-alto*.45+cai;
   P p{olho.x-lado/2+volta(i*9.271-olho.x,lado),olho.y-lado/2+volta(i*5.639-olho.y,lado)};p=p-vento*cai;
   double d=(p-olho).dot(campo.frente);if(d<2||d>11)continue;
   double fio=.42+.05*(i%4),a=.34*min(1.,(d-2)*.8)*(1-.35*t.noite);P q=p-vento*fio;
   glColor4d(.84,.91,.97,0);v(q-meia,z+fio);v(q+meia,z+fio);glColor4d(.84,.91,.97,a);v(p+meia,z);
   glColor4d(.84,.91,.97,0);v(q-meia,z+fio);glColor4d(.84,.91,.97,a);v(p+meia,z);v(p-meia,z);
  }
 }
 for(auto &m:moveis){
  double forca=clamp((abs(m.v)-4)/14,0.,1.)*t.molhado;
  if(forca<.03||!campo.dentro(m.p,48)||!campo.visivel(m.p,5)||feitos>=7||!naRua(m.p))continue;
  feitos++;
  P tras=m.f*(m.v>0?-1:1);
  for(int s:{-1,1})for(int k=0;k<3;k++){
   double ciclo=elapsed*2.6+k/3.+s*.13,u=ciclo-floor(ciclo),raio=.16+.62*u*forca;
   P c=m.p+tras*(1.7+2.9*u*forca)+m.f.right()*(s*(.75+.22*u)),lado=dir((c-olho).angle()).right();
   double z=chao(m.p)+.16+.5*u*forca,a=.34*forca*(1-u)*min(1.,u*7);
   for(int w=0;w<7;w++){
    double g=w*2*PI/7,h=(w+1)*2*PI/7;
    glColor4d(.80,.85,.89,a*(1-.6*t.noite));v(c,z);
    glColor4d(.80,.85,.89,0);v(c+lado*(raio*cos(g)),z+raio*.75*sin(g));v(c+lado*(raio*cos(h)),z+raio*.75*sin(h));
   }
  }
 }
 glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
}
