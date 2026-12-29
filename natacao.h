// Perfil visual da praia em maré fixa. Distâncias de jogo em metros.
namespace natacao {
constexpr double inicioNado=42.,nadoPleno=55.;
double bracadas(double agua){
 double t=clamp((agua*nadoPleno-inicioNado)/(nadoPleno-inicioNado),0.,1.);
 return t*t*(3.-2.*t);
}
double profundidade(P p){
 if(auto c=leito(p)){
  // O fundo volta a subir junto à faixa rasa da praia.
  double ateFoz=(c->b-p).dot(c->f);
  if(c->foz()&&c->num!=7)return clamp(ateFoz/6.,.025,1.);
  return 1.;
 }
 if(!baia(p))return 0;
 return clamp(terreno::distanciaMar(p)/nadoPleno,0.,1.);
}
double superficie(P p){
 if(auto c=leito(p))return level+(terreno::cotaMar-level)*c->pertoDoMar((p-c->a).dot(c->f));
 return terreno::cotaMar;
}
void animar(Postura &pose,double agua,double ritmo,double fase){
 if(agua<=0)return;
 // A água sobe pelo corpo enquanto os pés ainda tocam o fundo.
 double nado=bracadas(agua);
 pose.abaixar=pose.abaixar*(1.-nado)+1.27*agua+nado*(.07-.13*ritmo+.035*sin(fase*2));
 if(!nado)return;
 for(int i=0;i<2;i++){
  double t=fase+i*PI;
  auto misturar=[&](double &v,double alvo){v+=(alvo-v)*nado;};
  misturar(pose.braco[i],-74-ritmo*(56+73*cos(t))-10*sin(t));
  misturar(pose.cotovelo[i],-26-32*ritmo*max(0.,sin(t)));
  misturar(pose.coxa[i],(14+12*ritmo)*sin(2*fase+i*PI));
  misturar(pose.joelho[i],15+12*cos(2*fase+i*PI));
 }
}
void desenhar(P p,double a,int look,const Postura &pose,double agua,double ritmo){
 double ajuste=leito(p)?superficie(p)-basePessoa(p,false,-1):0.;
 person(p,a,0,look,0,false,&pose,ajuste,false,-1,false,0,agua>.80,false,false,bracadas(agua)*(.28+.72*ritmo));
}
void espuma(P p,double a,double agua,double ritmo,double fase){
 if(agua<.12)return;
 double z=superficie(p)+.045;
 P f=dir(a),r=f.right();
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 for(int j=0;j<3;j++){
  double t=fmod(fase/PI+j/3.,1.);
  P centro=p-f*(t*ritmo*1.35);
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=48;i++){
   double u=i*PI/24,raio=.28+.72*t+.035*sin(7*u+fase);
   P d=f*cos(u)+r*sin(u);
   glColor4d(.84,.98,1.,agua*(1-t)*(.3+.33*ritmo)*(.7+.3*sin(u*9+fase)));
   v(centro+d*raio,z);
   glColor4d(.8,.99,1.,0);
   v(centro+d*(raio+.09),z);
  }
  glEnd();
 }
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
}
