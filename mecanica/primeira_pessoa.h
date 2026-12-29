// Modelo em espaço da câmera. X aponta para a frente, Y para a direita.
namespace visao {
constexpr int tecido=0x273343,couro=0x181f27,borracha=0x0e141a,metal=0x455563,aco=0x82919c;
void tubo(double x,double y,double z,double X,double Y,double Z,double r,double R,int tinta){
 double l=hypot(X-x,Y-y);
 glPushMatrix();glTranslated(x,y,z);
 glRotated(atan2(Y-y,X-x)*180/PI,0,0,1);
 glRotated(atan2(l,Z-z)*180/PI,0,1,0);
 cylinder({},0,hypot(l,Z-z),r,R,tinta,12);glPopMatrix();
}
void luva(double x,double y,double z,int lado,bool punho){
 tubo(.04,lado*.25,-.34,x-.054,y+.02*lado,z-.046,.078,.046,0xa96f4e);
 tubo(x-.105,y+.045*lado,z-.091,x-.043,y+.017*lado,z-.036,.058,.052,tecido);
 tubo(x-.066,y+.027*lado,z-.057,x-.052,y+.021*lado,z-.044,.057,.057,borracha);
 glPushMatrix();glTranslated(x,y,z);glScaled(1,lado,1);
 tubo(-.064,.021,-.051,.024,0,.01,.048,.053,couro);
 tubo(-.046,.033,-.034,.012,.032,.018,.034,.037,tecido);
 for(int i=0;i<4;i++){
  double a=.025-i*.021,b=.042-.005*abs(i-1);
  tubo(b,.032,a,b+.013,-.029,a-.004,.013,.012,i==0?metal:couro);
  tubo(b+.012,-.029,a-.004,b-.009,-.047,a-.013,.012,.011,tecido);
  tubo(b-.023,.034,a,b-.006,.034,a,.011,.013,0x35414a);
 }
 tubo(-.028,-.032,-.026,.011,-.047,.021,.019,.016,tecido);
 tubo(.011,-.047,.021,.033,-.03,.027,.016,.013,couro);
 if(punho)for(int i=0;i<4;i++)
  tubo(-.019,.032-i*.021,.025,.024,.032-i*.021,.034,.013,.014,tecido);
 glPopMatrix();
}
void arma(){
 double ponta=armas::desenhar(weapon);
 if(flash>.01){
  tubo(ponta,0,0,ponta+.14,0,0,.046,.001,0xffaa32);
  tubo(ponta-.012,0,0,ponta+.045,0,0,.018,.038,0xfff5bd);
 }
}
void desenhar(double aspecto){
 // A camada dos braços tem profundidade própria para evitar cortes nas paredes.
 glDisable(GL_FOG);glDisable(GL_TEXTURE_2D);glEnable(GL_DEPTH_TEST);
 glClear(GL_DEPTH_BUFFER_BIT);
 glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(63,aspecto,.02,3);
 glMatrixMode(GL_MODELVIEW);glLoadIdentity();gluLookAt(0,0,0,1,0,0,0,0,1);glScaled(1,-1,1);
 double balanco=pe.ritmo*(pe.z>0?.2:1);
 double sobe=.005*cos(walk*2)*balanco+.0018*sin(elapsed*2.4);
 glTranslated(0,.009*sin(walk)*balanco,sobe-clamp(pe.vz*.004,-.018,.018));
 if(!armed()){
  for(int s:{-1,1}){
   double t=luta::tempo,pico=.17;
   double golpe=t&&!luta::chute&&luta::mao==(s>0)?sin(PI*.5*clamp(min(t/pico,(.43-t)/.26),0.,1.)):0;
   luva(.34+.34*golpe,s*(.237-.20*golpe),-.158+.124*golpe,s,true);
  }
  if(luta::tempo&&luta::chute){
   double k=sin(PI*clamp(luta::tempo/.76,0.,1.));
   tubo(.09,.123,-.44,.62*k,.083,-.45+.33*k,.11,.072,tecido);
   tubo(.59*k,.083,-.45+.33*k,.72*k,.083,-.412+.36*k,.08,.067,borracha);
  }
  return;
 }
 const auto &modelo=armas::modelos[weapon];
 double recarga=sin(PI*clamp(reloadTime/1.18,0.,1.)),recuo=flash/.074;
 double corrida=clamp(pe.corrida,0.,1.);
 double armaBalanco=speed>.02?sin(walk*2):0;
 double deslocamentoX=armaBalanco*(.018*corrida+.007);
 double deslocamentoY=sin(walk)*(.012*corrida+.004);
 glPushMatrix();
 glTranslated(-.028*recuo-deslocamentoX-recoilYaw,.147+deslocamentoY,
              -.133-.046*recarga-(modelo.apoio>.1?.046:0)-armaKick);
 glRotated(modelo.apoio>.2?-8:-12,0,0,1);glRotated(-5-6*recuo+12*recarga-recoilPitch*18,0,1,0);
 glRotated(-38*recarga,1,0,0);
 glTranslated(.428,0,0);
 arma();
 luva(0,.02,-modelo.altura,1,false);
 luva(modelo.apoio-.085*recarga,-.035,-modelo.altura+.01-.18*recarga,-1,false);
 glPopMatrix();
}
}
