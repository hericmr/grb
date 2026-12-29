// Travessia e vistas da Ponte Pênsil. Grava /tmp/ponte-*.png.
void testarPonte(){
 using namespace ponte_pensil;
 sessao();celular.fechar();paused=false;reset();celular.fechar();
 auto foto=[](const string &nome,P p,double a,double z,double incl,double t=60){
  elapsed=t;pos=p;angle=camAngle=a;refreshPeople=0;
  for(int i=0;i<8;i++){gpu::triangulos=0;world(960,540,0,z>0,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/ponte-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 const double rumo=eixo.angle(),meio=vaoLivre*.5;
 world(960,540,0);gpu::enviar(); // Carrega o terreno antes de medir alturas.
 auto chao=[](P p){return relevo::altura(p)+terreno::alturaSolo(p);};
 // Pista livre, treliças e torres sólidas, água por baixo e chegada sem degrau.
 for(double s=-3;s<vaoLivre+3;s+=.5)assert(!blocked(mundo(s,0),1.02));
 for(int j:{-1,1}){
  for(double s=3;s<vaoLivre-3;s+=2)assert(blocked(mundo(s,j*3.6),.31));
  assert(blocked(mundo(0,j*3.5),.31)&&blocked(mundo(vaoLivre,j*3.5),.31));
 }
 assert(abs(chao(mundo(meio,0))-terreno::cotaCabeceira)<.001&&terreno::alturaSolo(mundo(meio,8))==terreno::cotaMar);
 for(double s:{10.,60.,150.,180.})for(double l:{-9.,-6.,-4.5,4.5,6.,9.})assert(terreno::alturaSolo(mundo(s,l))==terreno::cotaMar);
 for(double s=-6;s<vaoLivre+6;s+=.25)
  assert(abs(chao(mundo(s,0))-chao(mundo(s+.25,0)))<.16);
 // Atravessa de carro e a pé nos dois sentidos.
 for(bool carro:{true,false})for(int sentido:{1,-1}){
  reset();limparMovimento();zerarVeiculo();celular.fechar();driving=carro;speed=0;elapsed=60;
  double fim=sentido>0?vaoLivre+7:-7;
  pos=mundo(sentido>0?-7:vaoLivre+7,0);angle=camAngle=rumo+(sentido>0?0:PI);
  if(carro)park=pos;else park=mundo(-60,0);
  double topo=-9,fundo=99;int k=0;
  for(;k<12000&&(fim-local(pos).x)*sentido>0;k++){
   double erro=remainder(angle-(rumo+(sentido>0?0:PI)),2*PI)+local(pos).y*sentido*.12;
   if(!carro)camAngle=rumo+(sentido>0?0:PI)-clamp(local(pos).y*sentido*.3,-.4,.4);
   int volante=carro?(erro>.02?-1:erro<-.02?1:0):0;
   update(.01,!carro||speed<14?1:0,volante,false,true);
   topo=max(topo,chao(pos));if(sobre(pos))fundo=min(fundo,chao(pos));
  }
  cerr<<(carro?"Carro ":"A pé ")<<sentido<<": "<<k*.01<<" s, pista de "<<fundo<<" a "<<topo<<" m, desvio "<<local(pos).y<<endl;
  assert(k<12000&&abs(fundo-terreno::cotaCabeceira)<.001);
 }
 locate();
 // O trânsito automático fica fora do tabuleiro e não encalha nas cabeceiras.
 int fechadas=count(viario::fechadas.begin(),viario::fechadas.end(),1);cerr<<fechadas<<" trechos sem trânsito automático"<<endl;
 assert(fechadas>0&&fechadas<40);
 reset();celular.fechar();driving=false;pos=mundo(meio,2);park=mundo(meio+12,0);iniciarTransito();people.clear();
 int gente=0;
 for(int k=0;k<1200;k++){
  update(.05,0,0,false,false);
  for(auto &t:traffic)assert(!vao(t.p));
  int n=0;for(auto &w:people)if(sobre(w.p))n++;
  gente=max(gente,n);
 }
 cerr<<gente<<" pedestres no tabuleiro"<<endl;assert(gente>0);
 reset();celular.fechar();driving=false;park=mundo(-60,0);
 foto("aerea",mundo(-55,-95),rumo+.55,42,.28);
 foto("margem",mundo(-14,-30),rumo+.42,3.5,-.04);
 foto("lateral",mundo(meio,120),rumo-PI/2,6,-.03);
 foto("cabeceira",mundo(-34,-1),rumo+.03,3,-.12);
 foto("sao-vicente",mundo(vaoLivre+30,-24),rumo+PI-.55,5,-.12);
 foto("tabuleiro",mundo(30,0),rumo,1.9,-.02);
 foto("longe",mundo(meio-250,430),rumo-.95,30,.02);
 driving=true;foto("carro",mundo(60,0),rumo,0,0);
 driving=false;foto("a-pe",mundo(80,2.4),rumo-.3,0,0);
 driving=true;foto("noite",mundo(12,0),rumo,0,0,700);
 cerr<<"Ponte Pênsil OK"<<endl;
}
