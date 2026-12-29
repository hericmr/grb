// Deslocamento lateral inferior a um pixel por quadro, com a fachada de frente.
void testarFachada(int tipo){
 const Shape *s=nullptr;
 for(auto &par:city)for(const auto &c:par.second.houses)
  if(tipo<0 ? c.h>=30&&c.pts.size()==4&&gonzaga_osm::buscar(c)&&(!s||c.h>s->h)
            : construcoes::tipoAna(c.name)==tipo)s=&c;
 assert(s);
 P centro;
 for(P p:s->pts)centro=centro+p;
 centro=centro*(1./s->pts.size());
 cerr<<"Fachada "<<s->name<<endl;
 P a=s->pts[0],b=s->pts[1];
 P meio=(a+b)*.5,f=(a-b)*(1/(a-b).len()),n=f.right();
 if(n.dot(meio-centro)<0)n=n*(-1);
 glEnable(GL_DEPTH_TEST);glDisable(GL_FOG);
 glViewport(0,0,960,540);
 glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(60,960./540,.055,600);
 glMatrixMode(GL_MODELVIEW);
 GLuint lista=glGenLists(1);glNewList(lista,GL_COMPILE);
 if(tipo<0)gonzaga_osm::desenhar(*gonzaga_osm::buscar(*s),*s,centro,1);
 else construcoes::paredeAna(a,b,relevo::altura(centro),s->h,tipo,1);
 glEndList();
 for(double d:{65.,150.,215.}){
  int w=int(420*(a-b).len()/d),h=int(420*s->h/d);
  vector<unsigned char> ant,px(w*h*4);
  long long soma=0,fortes=0;
  for(int i=0;i<25;i++){
   P alvo=meio+f*((i-12)*.015),eye=alvo+n*d;
   glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);glLoadIdentity();
   gluLookAt(eye.x,-eye.y,s->h*.5,alvo.x,-alvo.y,s->h*.5,0,0,1);
   glScaled(1,-1,1);glCallList(lista);
   glReadPixels(480-w/2,270-h/2,w,h,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
   if(i)for(size_t j=1;j<px.size();j+=4){
    int dif=abs(int(px[j])-ant[j]);soma+=dif;fortes+=dif>50;
   }
   ant=px;
  }
  double total=24.*w*h;
  cerr<<d<<" m: variacao "<<soma/total<<" saltos "<<fortes/total<<endl;
  assert(glGetError()==GL_NO_ERROR&&soma>0);
  assert(fortes/total<.0005);
 }
}
void testarGonzaga(){
 for(int tipo=-1;tipo<3;tipo++)testarFachada(tipo);
}
