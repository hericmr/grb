namespace cidade {
// A camada de asfalto acompanha os triângulos reais da via, sem recompilar os setores.
void asfalto(P eye,double intensidade){
 if(intensidade<.01)return;
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glBegin(GL_TRIANGLES);
 for(int i=int(floor(eye.x/256))-1;i<=int(floor(eye.x/256))+1;i++)
 for(int j=int(floor(eye.y/256))-1;j<=int(floor(eye.y/256))+1;j++){
  auto it=terreno::setores.find({i,j});if(it==terreno::setores.end())continue;
  for(auto &c:it->second)if(c.cor==0x646266)for(auto &tri:c.malha){
   P p[3];for(int k=0;k<3;k++)p[k]={i*256+tri.xy[k*2]/128.,j*256+tri.xy[k*2+1]/128.};
   if((p[0]-eye).len()>125)continue;
   for(P q:p){
    double brilho=.5+.5*sin(q.x*.7+q.y*.32);
    glColor4d(.056+.23*brilho,.11+.26*brilho,.17+.32*brilho,.62*intensidade);
    v(q,relevo::altura(q)+terreno::cotaRua+.014);
   }
  }
 }
 glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
// Plano perpendicular à câmera. Conserva a profundidade para os halos e o HUD.
void tela(double x,double y){
 P p=campo.olho+campo.frente*(campo.cosPitch-y*campo.ty*campo.senPitch)+campo.frente.right()*(x*campo.tx);
 v(p,campo.altura+campo.senPitch+y*campo.ty*campo.cosPitch);
}
void brilho(P p,double z,double r,double a,bool vertical){
 glBegin(GL_TRIANGLES);
 for(int k=0;k<16;k++){
  glColor4d(1,.73,.32,a);v(p,z);glColor4d(1,.62,.21,0);
  for(int j:{k,k+1}){
   P d=dir(j*PI/8)*r;
   if(vertical)v(p+campo.frente.right()*d.x,z+d.y);
   else v(p+d,z);
  }
 }
 glEnd();
}
void atmosfera(Tempo t){
 glDisable(GL_FOG);
 if(t.noite+t.neblina+t.chuva+t.poente<.001){glDisable(GL_STENCIL_TEST);return;}
 glDepthMask(GL_FALSE);glDisable(GL_DEPTH_TEST);glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 glBegin(GL_QUADS);
 for(int y:{-1,1}){
  double c=(t.neblina*.34+t.chuva*.13)*(1-.54*t.noite);
  double sol=t.poente*(1-.85*t.chuva)*(1-t.neblina);
  double luz=.57*t.noite+.17*sol+(.25*t.chuva+.18*t.neblina)*(1-.8*t.noite);
  glColor4d(.025+c+.46*sol,.049+c+.13*sol,.145+c,luz+(y>0?.10*t.noite:0));
  tela(-y,y);tela(y,y);
 }
 glEnd();glDisable(GL_STENCIL_TEST);glEnable(GL_DEPTH_TEST);
 if(t.noite>.04||t.chuva>.35){
  noturno::desenhar(t);
  glBlendFunc(GL_SRC_ALPHA,GL_ONE);
  int x=int(campo.olho.x/64),y=int(campo.olho.y/64);
  for(int i=x-2;i<=x+2;i++)for(int j=y-2;j<=y+2;j++){
   auto it=city.find({i,j});if(it==city.end())continue;
   for(auto &s:it->second.lamps){
    P p=s.pts[0],q=p+dir(s.h).right()*2;
    if(!campo.visivel(q,9,4)||!campo.dentro(q,110)||canalCollision(p,.3))continue;
    double a=max(t.noite,.48*t.chuva)*suave((110-(q-campo.olho).len())/45);
    brilho(q,relevo::altura(p)+7.84,1.58,.54*a,true);
    brilho(q,relevo::altura(p)+7.84,.53,1.55*a,true);
    box(q.x,q.y,relevo::altura(p)+7.86,.48,.48,.13,0xffedbf);
    brilho(q,relevo::altura(q)+terreno::alturaSolo(q)+.045,9.5,.60*a,false);
    if(t.molhado>.1)for(int k=-6;k<=6;k++){
     P r=q+campo.frente*(k*.43);
     brilho(r,relevo::altura(r)+terreno::alturaSolo(r)+.04,.58,.44*a*t.molhado,false);
    }
   }
  }
  glDepthMask(GL_FALSE);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 }
 if(t.chuva>.01){
  glDisable(GL_DEPTH_TEST);glBegin(GL_LINES);
  for(int i=0;i<630*t.chuva*qualidade::perfil().particulas;i++){
   double d=.45+(i%13)*.047;
   double y=1.1-fmod(elapsed*2.6*d+i*.631,2.2),x=fmod(i*.4277,2.2)-1.1+y*.08;
   glColor4d(.8,.91,1,.04);tela(x,y);
   glColor4d(.8,.91,1,.41*d);tela(x-.005*d,y-.062*d);
  }
  glEnd();glEnable(GL_DEPTH_TEST);
 }
 glDisable(GL_BLEND);glDepthMask(GL_TRUE);
}
}
