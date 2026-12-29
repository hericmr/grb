// Eixo local X ao longo da mureta. As medidas estão em metros.
namespace muretas {
struct Trecho{P a,b;int arte;};
const vector<Trecho> orla=[](){
 vector<Trecho> v;
 // Linha de costa e margem do estuário simplificadas, recuadas para o passeio.
 // Do fim da areia da Ponta da Praia até os acessos da balsa.
 vector<P> borda={{3224.5,6254},{3230.4,6285},{3229.6,6296},{3232.6,6307},
  {3236,6315},{3263,6415},{3263.8,6426},{3261.4,6444},{3265.8,6455},
  {3276,6462},{3287.4,6488},{3302.4,6511},{3322,6537},{3345,6565},
  {3360.4,6580},{3365.5,6593},{3376,6607.5},{3391.6,6610.5},{3409,6616.5},
  {3428,6631.4},{3470.5,6659.3},{3512,6681.7},{3529,6694.3},{3540.5,6702.2},
  {3554,6707},{3572,6711},{3585,6709},{3599,6711},{3651,6722},{3693,6735},
  {3711,6737},{3739,6733},{3799,6725},{3856,6715},{3894,6702},{3906,6704},
  {3914,6693},{3958,6670},{3997,6652},{4013,6645},{4117,6586},{4130,6588},
  {4145,6574},{4152,6564},{4228,6519},{4354,6443},{4510,6347},{4574,6309},{4611,6285}};
 // Aberturas nos dois acessos perpendiculares ao passeio.
 for(size_t i=1;i<borda.size();i++){
  P a=borda[i-1],b=borda[i];
  if(a.x==3391.6){
   // Encontro oblíquo da passarela de 6 m do Deck do Pescador com a orla.
   P f=(b-a)*(1/(b-a).len()),q=closest({3397.85,6612.71},a,b);
   v.push_back({a,q-f*3.15,0});v.push_back({q+f*3.15,b,0});
  }else if(a.x==4152){
   // Acesso ao passeio e, adiante, a saída oblíqua do Canal 7.
   P f=dir((b-a).angle()),q=closest({4203.54,6532.85},a,b);
   P boca=closest({4175.41,6560.98},a,b);
   v.push_back({a,boca-f*4.2,0});v.push_back({boca+f*4.2,q-f*1.7,0});
   v.push_back({q+f*1.7,b,0});
  }else if(a.x==3799){
   // Frente aberta da Ponte dos Práticos, com 13 m entre as duas pontas da mureta.
   P f=(b-a)*(1/(b-a).len());
   P q=closest({3801.52,6724.72},a,b);
   v.push_back({q+f*6.6,b,0});
  }else if(a.x==3739){
   P f=(b-a)*(1/(b-a).len());
   v.push_back({a,b-f*4.1,0});
  }else v.push_back({a,b,0});
 }
 // Instalações isoladas junto aos jardins. Posições aproximadas na frente das quadras.
 auto arte=[&](P p,double ang,int tipo){
  P d=dir(ang)*(tipo==2?4.35:1.52);
  v.push_back({p-d,p+d,tipo});
 };
 // Presidente Wilson 130, 94, 60 e 33
 arte({-650,4176},-.08,1);arte({-263,4195},.1,1);
 arte({106,4258},.11,1);arte({410,4269},.18,1);
 // Vicente de Carvalho 65 e 28
 arte({942,4408},.3,1);arte({1325,4570},.42,1);
 // Bartolomeu de Gusmão 15, 42, 68, Fonte do Sapo e 124
 arte({1740,4750},.49,1);arte({2085,4979},.62,1);arte({2390,5188},.62,1);
 arte({2630,5407},.79,1);arte({2964,5752},.8,2);
 // Emissário Submarino
 arte({-986,4420},0,2);
 return v;
}();

bool colisao(P p,double raio){
 if(p.y<4160-raio||p.x< -1000-raio||p.x>4620+raio)return false;
 for(auto &t:orla){
  if(t.arte==0&&p.y<6250-raio)continue;
  if((closest(p,t.a,t.b)-p).len()<raio+.19)return true;
 }
 return false;
}

constexpr int branco=0xf7f5ed;
constexpr int cores[]={0x067f91,0xff7250,0x2a679a,0xf6ba43,0x0a9d85,0xdd4a5d};
void circulo(double x,int lados,int tinta){
 // Duas faces, bisel e paredes internas: o furo é aberto até a outra face.
 auto faixa=[&](double r,double y,double R,double Y,double luz,double sol){
  for(int i=0;i<lados;i++){
   double a=i*2*PI/lados,b=(i+1)*2*PI/lados;
   color(tinta,luz+sol*sin((a+b)/2));
   glVertex3d(x+r*cos(a),y,.512+r*sin(a));glVertex3d(x+r*cos(b),y,.512+r*sin(b));
   glVertex3d(x+R*cos(b),Y,.512+R*sin(b));glVertex3d(x+R*cos(a),Y,.512+R*sin(a));
  }
 };
 glBegin(GL_QUADS);
 for(int s:{-1,1}){
  faixa(.178,s*.078,.192,s*.094,s>0?.83:.96,-.04);
  faixa(.192,s*.094,.273,s*.094,s>0?.81:.93,-.035);
 }
 faixa(.178,-.078,.178,.078,.62,-.22);
 faixa(.273,-.094,.273,.094,.73,.24);
 glEnd();
}
// Painel de quatro anéis entre pilastras com moldura e chapéu saliente.
constexpr double passo=.62,poste=.46;
void pilastra(double x,int lod,int topo){
 box(x,0,-.025,.54,.45,.13,0xc0bfb7);
 box(x,0,.105,.49,.41,.085,branco);
 box(x,0,.19,poste,.37,.88,branco);
 if(lod==2)for(int s:{-1,1}){
  box(x,s*.187,.30,.31,.01,.66,0xd6d6d2);
  for(int k:{-1,1})box(x+k*.166,s*.196,.27,.033,.03,.72,branco);
  for(double z:{.27,.96})box(x,s*.196,z,.30,.03,.03,branco);
 }
 box(x,0,1.07,.51,.41,.055,0xd8d8d3);
 box(x,0,1.125,.60,.48,.07,topo);
 box(x,0,1.195,.53,.42,.035,branco);
}
void molde(int n,int lod,bool arte,bool final){
 double L=n*passo+poste;
 int topo=arte?0x087b8d:branco;
 box(L/2,0,-.025,L,.39,.122,0xc0bfb7);
 box(L/2,0,.097,L,.315,.092,topo);
 box(L/2,0,.189,L,.266,.063,branco);
 box(L/2,0,.775,L,.26,.088,0xd7d6ce);
 box(L/2,0,.863,L,.32,.057,topo);
 box(L/2,0,.920,L,.405,.082,branco);
 for(int i=1;i<n;i++)box(poste/2+i*passo,0,.246,.08,.176,.534,branco);
 if(lod)for(int i=0;i<n;i++)circulo(poste/2+(i+.5)*passo,lod==2?24:10,arte?cores[i%6]:branco);
 pilastra(0,lod,topo);
 if(final)pilastra(L,lod,topo);
}
void trecho(double tamanho,double y,double olhoX,double olhoY,bool arte=false){
 if(tamanho<.25)return;
 // Repartir os anéis entre painéis evita um último trecho residual estreito.
 int paineis=max(1,int(round((tamanho-poste)/(4*passo+poste))));
 int total=clamp(int(round((tamanho-(paineis+1)*poste)/passo)),paineis,4*paineis);
 double escala=tamanho/(total*passo+(paineis+1)*poste);
 double inicio=poste*.5*escala;
 static map<int,GLuint> cache;
 for(int i=0;i<paineis;i++){
  int n=total/paineis+(i<total%paineis);
  double x=inicio,L=(n*passo+poste)*escala;
  inicio+=L;
  double d=hypot(olhoX-x-L*.5,olhoY-y);
  if(d>245)continue;
  int lod=d<38?2:d<100?1:0;
  bool final=i==paineis-1;
  int chave=n*10+lod+(arte?1000:0)+(final?100:0);
  GLuint &lista=cache[chave];
  if(!lista){
   lista=glGenLists(1);glNewList(lista,GL_COMPILE);molde(n,lod,arte,final);glEndList();
  }
  glPushMatrix();glTranslated(x,y,0);glScaled(escala,1,1);
  glCallList(lista);glPopMatrix();
 }
}
void letreiro(double L){
 // Letras sólidas voltadas para o calçadão, na ordem de leitura do pedestre.
 static const int letras[][7]={{31,16,16,31,1,1,31},{14,17,17,31,17,17,17},
  {17,25,25,21,19,19,17},{31,4,4,4,4,4,4},{14,17,17,17,17,17,14},{31,16,16,31,1,1,31}};
 for(int i=0;i<6;i++)for(int j=0;j<7;j++)for(int k=0;k<5;k++){
  if(letras[i][j]&(16>>k))box(L/2+(17.5-6*i-k)*.204,0,1.002+(6-j)*.204,.205,.275,.204,cores[i]);
 }
}
void desenhar(P olho){
 for(auto &t:orla){
  if((closest(olho,t.a,t.b)-olho).len()>245)continue;
  double L=(t.b-t.a).len();P f=(t.b-t.a)*(1/L),d=olho-t.a;
  glPushMatrix();glTranslated(t.a.x,t.a.y,0);glRotated(f.angle()*180/PI,0,0,1);
  // Sombra de contato do rodapé sobre o passeio.
  glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
  glDepthMask(GL_FALSE);glBegin(GL_QUADS);
  for(int s:{-1,1}){
   glColor4d(.08,.09,.11,.34);v({0,s*.18},.024);v({L,s*.18},.024);
   glColor4d(.08,.09,.11,0);v({L,s*.39},.024);v({0,s*.39},.024);
  }
  glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
  trecho(L,0,d.dot(f),d.dot(f.right()),t.arte!=0);
  if(t.arte==2)letreiro(L);
  glPopMatrix();
 }
}
}
