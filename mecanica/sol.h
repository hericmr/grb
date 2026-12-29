namespace cidade {
struct Sol {
 P rumo;
 double elevacao,forca,calor;
};
Sol luzSolar(Tempo clima){
 double hora=fmod(elapsed+inicioRelogio,1440.)/60.;
 double fase=clamp((hora-5.6)/13.3,0.,1.);
 double altura=sin(PI*fase);
 return {dir(2.96-2.56*fase),1.07*altura,
  suave(altura*7)*(1-.92*clima.chuva)*(1-.82*clima.neblina),
  1-suave((altura-.06)/.85)};
}
// Desenha o disco solar e a dispersão no céu antes dos objetos opacos.
void ceuSolar(P olho,double z,Sol s){
 if(s.forca<.01)return;
 P eixo=s.rumo.right(),centro=olho+s.rumo*(285*cos(s.elevacao));
 double altura=z+285*sin(s.elevacao);
 glDisable(GL_TEXTURE_2D);glEnable(GL_BLEND);glDepthMask(GL_FALSE);
 glBlendFunc(GL_SRC_ALPHA,GL_ONE);
 auto ponto=[&](double x,double y){
  v(centro+eixo*x-s.rumo*(y*sin(s.elevacao)),altura+y*cos(s.elevacao));
 };
 glBegin(GL_TRIANGLES);
 for(double raio:{155.,55.,15.,3.6})for(int k=0;k<48;k++){
  double a=s.forca*(raio>100?.17:raio>30?.31:raio>10?.68:1.);
  for(int j:{-1,k,k+1}){
   P d=j<0?P{}:dir(j*PI/24)*raio;
   glColor4d(1,.91-.22*s.calor,.73-.42*s.calor,j<0||raio<4?a:0.);
   ponto(d.x,d.y);
  }
 }
 glEnd();glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}
// Projeta as copas, inclusive os recortes das folhas, sobre o piso.
// O stencil combina as silhuetas sem escurecer duas vezes áreas de sobreposição.
void sombrasFixas(Sol s){
 P d=s.rumo*(-min(2.65,1./tan(s.elevacao)));
 glDisable(GL_FOG);glDepthMask(GL_FALSE);glEnable(GL_STENCIL_TEST);
 glStencilMask(2);glStencilFunc(GL_EQUAL,2,1);glStencilOp(GL_KEEP,GL_KEEP,GL_REPLACE);
 glColorMask(0,0,0,0);
 const double alcance=qualidade::alcanceSombra();
 int x=int(campo.olho.x/64),y=int(campo.olho.y/64);
 for(int i=x-2;i<=x+2;i++)for(int j=y-2;j<=y+2;j++){
  auto it=city.find({i,j});if(it==city.end())continue;
  auto &c=it->second;
  for(auto &arv:c.trees){
   P p=arv.pts.front();
   if(!campo.dentro(p,58*alcance)||!campo.visivel(p+d*(arv.h*.6),12)||canalCollision(p,.3))continue;
   double h=relevo::altura(p);
   if(h>.3)continue;
   GLdouble m[]={1,0,0,0,0,1,0,0,d.x,d.y,0,0,-h*d.x,-h*d.y,h+.041,1};
   glPushMatrix();
#ifdef SANTOS_WEB
   Mat projecao;copy(m,m+16,projecao.m);obj=obj*projecao;
#else
   glMultMatrixd(m);
#endif
   vegetation(arv,1);glPopMatrix();
  }
  glBegin(GL_QUADS);
  for(auto &l:c.lamps){
   P p=l.pts[0];if(!campo.dentro(p,72*alcance)||relevo::altura(p)>.3||canalCollision(p,.3))continue;
   P r=s.rumo.right()*.082,q=p+d*8;
   for(P a:{p-r,q-r,q+r,p+r})v(a,.034);
   for(P a:{q-r,q+dir(l.h).right()*2-r,q+dir(l.h).right()*2+r,q+r})v(a,.034);
  }
  for(auto &b:c.houses){
   if(b.pts.empty()||!campo.dentro(b.pts[0],100*alcance)||relevo::altura(b.pts[0])>.3)continue;
   P a=b.pts.back(),u=d*min(b.h,34.)+inclinacaoOrla(b)*b.h;
   // As paredes viradas para a sombra bastam para cobrir toda a silhueta.
   double area=0;P e=a;for(P q:b.pts){area+=e.x*q.y-q.x*e.y;e=q;}
   for(P q:b.pts){
    if((q-a).right().dot(u)*area<0&&campo.visivel((a+q+u)*.5,((a-q).len()+u.len())*.55))
     for(P p:{a,q,q+u,a+u})v(p,.028);
    a=q;
   }
  }
  glEnd();
 }
 glColorMask(1,1,1,1);glStencilMask(255);glStencilFunc(GL_EQUAL,2,2);
 glStencilOp(GL_KEEP,GL_KEEP,GL_KEEP);glDisable(GL_DEPTH_TEST);glEnable(GL_BLEND);
 glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 glColor4d(.058,.113,.19,.46*s.forca);
 glBegin(GL_QUADS);tela(-1,-1);tela(1,-1);tela(1,1);tela(-1,1);glEnd();
 glDisable(GL_BLEND);glEnable(GL_DEPTH_TEST);
}
// Veículos e pessoas projetam a própria malha no mapa, que depois é desfocado.
// Longe da câmera, ou sobre rampas, uma mancha macia basta.
void sombras(Sol s){
 if(s.forca<.035||usarPng)return;
 const bool suave=!economia&&qualidade::perfil().sombra&&penumbra.preparar();
 P d=s.rumo*(-min(2.65,1./tan(s.elevacao)));
 struct Mancha{P p,f;double l,w,z;};static vector<Mancha> manchas;manchas.clear();
 const double detalhe=32*qualidade::alcanceSombra();
 auto chao=[](P p){return relevo::altura(p)+terreno::alturaSolo(p);};
 // Achata a malha no plano do chão, na direção contrária à do sol.
 auto projetar=[&](P p,auto desenho){
  double h=chao(p);
  GLdouble m[]={1,0,0,0,0,1,0,0,d.x,d.y,0,0,-h*d.x,-h*d.y,h,1};
  glPushMatrix();
#ifdef SANTOS_WEB
  Mat projecao;copy(m,m+16,projecao.m);obj=obj*projecao;
#else
  glMultMatrixd(m);
#endif
  desenho();glPopMatrix();
 };
 auto mancha=[&](P p,P f,double l,double w){if(campo.dentro(p,62)&&campo.visivel(p,9))manchas.push_back({p,f,l,w,chao(p)+.07});};
 // Usa a malha perto da câmera e em piso baixo. Nos demais casos, a mancha.
 auto sombra=[&](P p,double raio,P f,double l,double w,double h,auto desenho){
  if(suave&&campo.dentro(p,detalhe+raio)&&terreno::alturaSolo(p)<.05){
   if(campo.visivel(p,raio+3))projetar(p,desenho);
  }else mancha(p+d*(h*.45),f,l,w);
 };
 if(suave){
  glDisable(GL_FOG);penumbra.comecar();glDepthMask(GL_FALSE);pessoas::silhueta=true;
 }
 for(auto &t:traffic)sombra(t.p,3,dir(t.a),2.6,1.3,1.3,[&]{car(t.p,t.a,t.paint,t.giro);});
 abrigos::cada(campo.olho,detalhe+3,[&](const abrigos::Abrigo &b,double){if(suave&&b.tipo)sombra(b.p,3,dir(b.a),1.7,.8,1.2,[&]{abrigos::modelo(b,99);});});
 for(auto &b:fleet)sombra(b.p,8,dir(b.a),6,1.8,3,[&]{busModel(b);});
 P carro=driving?pos:park;double rumoCarro=driving?angle:parkAngle;
 sombra(carro,3,dir(rumoCarro),2.6,1.3,1.3,[&]{car(carro,rumoCarro,corCarro(modelo,online()?colors[myID]:0xda2922),roll,false,driving&&ativo?&dinamica:nullptr,porta.abertura());});
 for(size_t i=0;i<motosRua.size();i++){
  auto &m=motosRua[i];
  if(!online()||(m.naOrla&&i%3==0))sombra(m.p,1,m.f,1.1,.45,.9,[&]{desenharMotoCombustao(m,false,m.queda<=0);});
 }
 if(!online()){
  for(auto &m:motosEletricas)sombra(m.p,1,m.f,1.,.42,.9,[&]{desenharMotoEletrica(m,false,m.queda<=0);});
  for(auto &c:ciclistas)sombra(c.p,1,c.f,1.,.4,.9,[&]{desenharBike(c,false,!c.queda);});
  for(auto &mp:montariasParadas)sombra(mp.estado.p,1,mp.estado.f,1.,.35,.5,[&]{desenharMontaria(mp.estado,mp.estilo,false,false);});
  if(temBicicleta)sombra(bicicleta.p,1,bicicleta.f,1.,.4,.9,[&]{desenharMontaria(bicicleta,estiloMontaria,true,pedalando);});
 }else for(auto &[id,r]:others){
  P lugar=r.wheel?r.shown:r.carPos;double rumo=r.wheel?r.yaw:r.carAngle;int cor=colors[r.appearance];
  sombra(lugar,3,dir(rumo),2.6,1.3,1.3,[&]{car(lugar,rumo,cor,0);});
  if(!r.wheel&&r.motorista<0&&!leito(r.shown)){int quem=id*7;auto &outro=r;sombra(r.shown,1,s.rumo,.5,.35,.9,[&]{person(outro.shown,outro.yaw,0,quem,0,!outro.hp);});}
 }
 if(!driving&&!pedalando&&carona<0&&aBordo<0&&!observing&&!leito(pos)&&pe.agua<.05)
  sombra(pos,1,s.rumo,.5,.35,.9,[&]{person(posicaoVisual(),angle,0,online()?myID*7:0,armed()&&reloadTime<=0?weapon:0,!myHP,&pe.pose,pe.z);});
 for(auto &w:people)if(!w.boarded&&!leito(w.p))
  sombra(w.p,1,s.rumo,.5,.35,.9,[&]{person(w.p,w.f.angle(),w.pause>0?0:sin(w.phase)*(w.panic>0?45:24),w.look,0,w.fallen>0,nullptr,w.impulso.z);});
 moradores::cada([&](P p,const function<void()> &figura){sombra(p,1,s.rumo,.5,.35,.9,figura);});
 if(!online())guarda::cada([&](P p,const function<void()> &figura){sombra(p,1,s.rumo,.5,.35,.9,figura);});
 pessoas::silhueta=false;if(suave)penumbra.terminar();
 // As folhas, os postes e os prédios mantêm o recorte nítido.
 sombrasFixas(s);
 // A borda suave só entra onde ainda não há sombra nem canal.
 glStencilMask(0);glStencilFunc(GL_EQUAL,0,3);glStencilOp(GL_KEEP,GL_KEEP,GL_KEEP);
 glDepthMask(GL_FALSE);glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
 if(suave)penumbra.aplicar(s.forca);
 glBegin(GL_TRIANGLES);
 for(auto &m:manchas)for(int j=0;j<16;j++){
  auto borda=[&](int k){return m.p+m.f*(m.l*1.2*cos(k*PI/8))+m.f.right()*(m.w*1.2*sin(k*PI/8));};
  glColor4d(.058,.113,.19,.5*s.forca);v(m.p,m.z);glColor4d(.058,.113,.19,0);v(borda(j),m.z);v(borda(j+1),m.z);
 }
 glEnd();
 glDisable(GL_BLEND);glStencilMask(4);glStencilFunc(GL_ALWAYS,4,4);glStencilOp(GL_KEEP,GL_KEEP,GL_REPLACE);
 glEnable(GL_DEPTH_TEST);glDepthMask(GL_TRUE);glEnable(GL_FOG);
}
// Luz quente nas altas luzes e reflexo difuso ao olhar na direção do sol.
void exposicao(Sol s){
 if(s.forca<.01)return;
 glDisable(GL_FOG);glDisable(GL_DEPTH_TEST);glDepthMask(GL_FALSE);glEnable(GL_BLEND);
 glBlendFunc(GL_DST_COLOR,GL_ONE);
 double frente=campo.frente.dot(s.rumo),lado=campo.frente.right().dot(s.rumo);
 glBegin(GL_QUADS);
 for(int y:{-1,1})for(int x:{y,-y}){
  double quente=s.calor;
  double a=s.forca*(.066+.065*quente+.082*max(0.,frente+x*lado*.55)*(y>0?1.:.21));
  glColor4d(a,a*(.92-.21*quente),a*(.72-.31*quente),1);
  tela(x,y);
 }
 glEnd();glDisable(GL_BLEND);glDepthMask(GL_TRUE);glEnable(GL_DEPTH_TEST);
}
}
