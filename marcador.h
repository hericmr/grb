// Ponto de implantação do objeto. X leste, Y sul, Z para cima, em metros.
struct Marcador {
 bool ativo=false,alto=false;
 P ponto,origem,frente;
 double rumo=0,tempo=0;
 string aviso;
 void abrir(P p,double camera){
  ativo=true;alto=false;origem=p;frente=dir(camera);
  ponto=p+frente*4;
  rumo=fmod(camera*180/PI+90,360.);
  if(rumo<0)rumo+=360;
  tempo=0;
 }
 void mover(double dt,int avanco,int lateral,int giro,bool fino){
  tempo=max(0.,tempo-dt);
  P d=frente*avanco+frente.right()*lateral;
  P delta=ponto-origem+d*(dt*(fino?.55:5.)/max(1.,d.len()));
  ponto=origem+delta*(45./max(45.,delta.len()));
  rumo=fmod(rumo+360+giro*dt*(fino?10:90),360.);
 }
 double z()const{return relevo::altura(ponto);}
 string resumo()const{
  ostringstream s;
  s<<fixed<<setprecision(2)<<"X "<<ponto.x<<"   Y "<<ponto.y<<"   Z "<<z()
   <<" m    •    Frente "<<setprecision(1)<<rumo<<"°";
  return s.str();
 }
 string texto()const{
  // Inverso de mapa.py::coordenada. As coordenadas locais são a referência do jogo.
  double lat=-23.931034-ponto.y*.056473/(11520*.545);
  double lon=-46.340332+ponto.x*.048065/(8960*.545);
  ostringstream s;
  s<<fixed<<setprecision(2)<<"Santos3D | X="<<ponto.x<<" Y="<<ponto.y<<" Z="<<z()
   <<" m | frente="<<setprecision(1)<<rumo<<"° (0=N, 90=L) | GPS aprox. "<<setprecision(7)<<lat<<", "<<lon;
  return s.str();
 }
 void desenhar()const{
  // A seta continua visível quando a âncora entra na projeção de um prédio.
  glDisable(GL_FOG);glDisable(GL_DEPTH_TEST);glDepthMask(GL_FALSE);
  P f=dir((rumo-90)*PI/180),r=f.right();
  double h=z()+.13;
  for(int camada:{0,1}){
   double e=camada?0:.045;
   color(camada?0x47ffcf:0x092838);
   glBegin(GL_QUAD_STRIP);
   for(int i=0;i<=48;i++){
    P d=dir(i*PI/24);
    v(ponto+d*(.50-e),h);v(ponto+d*(.60+e),h);
   }
   glEnd();
   glBegin(GL_QUADS);
   for(P q:{ponto-r*(.055+e),ponto+r*(.055+e),ponto+f*1.22+r*(.055+e),ponto+f*1.22-r*(.055+e)})v(q,h);
   glEnd();
   glBegin(GL_TRIANGLES);
   v(ponto+f*(1.61+e*2),h);
   for(int lado:{-1,1})v(ponto+f*(1.08-e)+r*((.245+e)*lado),h);
   glEnd();
  }
  cylinder(ponto,h,h+.07,.105,.105,0xffbb48,16);
  glDepthMask(GL_TRUE);glEnable(GL_DEPTH_TEST);
 }
#ifndef SANTOS_WEB
 void copiar(){
  string linha=texto();
  bool copiado=SDL_SetClipboardText(linha.c_str())==0;
  ofstream arquivo("marcacoes.txt",ios::app);
  bool salvo=bool(arquivo<<linha<<endl);
  aviso=copiado?(salvo?"Copiado e salvo em marcacoes.txt":"Coordenadas copiadas"):
                 (salvo?"Salvo em marcacoes.txt":"Falha ao copiar e salvar");
  tempo=2.5;
 }
#endif
} marcador;
