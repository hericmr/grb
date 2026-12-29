void letreiroMac(double x,double largura,double z,double altura){
#ifdef SANTOS_WEB
 static GLuint marca=texturaWeb("maclixo",false);
#else
 static GLuint marca=0;
 if(!marca){
  auto s=cairo_image_surface_create(CAIRO_FORMAT_RGB24,768,144);
  auto c=cairo_create(s);
  cairo_set_source_rgb(c,.74,.056,.083);cairo_paint(c);
  cairo_select_font_face(c,"DejaVu Sans",CAIRO_FONT_SLANT_ITALIC,CAIRO_FONT_WEIGHT_BOLD);
  cairo_set_font_size(c,128);
  auto arcos=cairo_image_surface_create_from_png("dados/maclixo-m.png");
  bool imagem=cairo_surface_status(arcos)==CAIRO_STATUS_SUCCESS;
  cairo_text_extents_t texto;
  cairo_text_extents(c,imagem?"acLixo":"MacLixo",&texto);
  double escala=imagem?108./cairo_image_surface_get_height(arcos):0;
  double larguraM=imagem?escala*cairo_image_surface_get_width(arcos)+4:0;
  double esquerda=(768-larguraM-texto.x_advance)/2;
  if(imagem){
   cairo_save(c);
   cairo_translate(c,esquerda,10);cairo_scale(c,escala,escala);
   cairo_set_source_surface(c,arcos,0,0);
   cairo_pattern_set_filter(cairo_get_source(c),CAIRO_FILTER_BEST);
   cairo_paint(c);cairo_restore(c);
  }
  cairo_surface_destroy(arcos);
  cairo_set_source_rgb(c,1,.80,0);cairo_move_to(c,esquerda+larguraM,117);
  cairo_show_text(c,imagem?"ac":"Mac");
  cairo_set_source_rgb(c,1,.99,.9);cairo_show_text(c,"Lixo");
  cairo_destroy(c);marca=texture(s);
 }
#endif
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,marca);color(0xffffff);
 glBegin(GL_QUADS);
 for(P uv:vector<P>{{0,0},{1,0},{1,1},{0,1}}){
  glTexCoord2d(uv.x,uv.y);glVertex3d(x,(.5-uv.x)*largura,z+(1-uv.y)*altura);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
void lojaMac(){
 if((pos-fachadaMac).len()>115)return;
 glPushMatrix();glTranslated(fachadaMac.x,fachadaMac.y,0);
 glRotated(frenteMac.angle()*180/PI,0,0,1);
 // Marquise, vitrines e balcão de retirada.
 box(.04,0,.01,.14,8.9,3.65,0x211f25);
 for(int lado:{-1,1}){
  box(.13,2.98*lado,.28,.09,2.74,2.32,0x345466);
  for(int i=0;i<4;i++)box(.20,lado*(1.63+.89*i),.14,.11,.066,2.55,0x1e2326);
  box(.21,2.98*lado,1.16,.055,2.7,.08,0xffc62f);
  box(.67,lado*1.47,0,1.24,.12,2.73,0xb92024);
 }
 box(.70,0,2.61,1.55,8.94,.14,0xf5c747);
 box(.70,0,2.75,1.55,8.94,.94,0xbd0e15);
 letreiroMac(1.48,4.65,2.79,.87);
 box(.19,0,1.26,.12,2.78,1.16,0x56312a);
 for(int i=-6;i<=6;i++)box(.26,.2*i,1.26,.035,.035,1.16,0xc08956);
 box(1.04,0,.01,.43,2.91,.94,0xa21420);
 box(1.04,0,.95,.56,3.04,.085,0xffdc8c);
 box(1.27,0,.18,.03,2.91,.07,0xfabb25);
 letreiroMac(1.28,1.91,.43,.36);
 if((pos-fachadaMac).len()<45){
  auto &r=retiradaMac;
  double passa=r.ativa()?r.trecho(0,.87):0;
  double recebe=r.ativa()?r.trecho(.87,1.6):0;
  double guardar=r.ativa()?r.trecho(1.6,2.4):0;
  Postura pose;
  for(int i:{0,1}){
   pose.braco[i]=-10-51*passa*(1-recebe);
   pose.cotovelo[i]=-76+43*passa*(1-recebe);
  }
  double fala=r.ativa()&&!r.margull()?abs(sin(16*r.tempo)*cos(6*r.tempo)):0;
  person({.69,0},0,0,8,0,false,&pose,.085,false,fala);
  if(r.ativa()||(pedidoAtivo&&!comPedido&&entregas<=1)){
   // Do balcão às mãos do jogador e então à mochila.
   double x=1.08+.25*passa+.30*recebe+.69*guardar;
   double z=1.04+.12*passa+.04*recebe+.47*sin(PI*guardar)-.18*guardar;
   glPushMatrix();glTranslated(x,-.405*sin(PI*guardar),z);
   box(0,0,0,.226,.36,.35,0xe7b469);
   box(0,0,.35,.20,.37,.055,0xb87840);
   box(0,0,.395,.08,.34,.022,0xfbd596);
   box(.115,0,.29,.01,.071,.11,0xc52124);
   letreiroMac(.116,.34,.12,.095);
   glPushMatrix();glRotated(-90,0,0,1);letreiroMac(.183,.21,.12,.08);glPopMatrix();
   glPopMatrix();
  }
 }
 glPopMatrix();
}
