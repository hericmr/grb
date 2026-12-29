// Vistas e medidas da altura do mar, das praias, das margens e dos morros. Grava /tmp/topo-*.png.
void testarTopografia(){
 sessao();celular.fechar();paused=false;reset();driving=false;celular.fechar();
 auto foto=[](const string &nome,P p,P alvo,double z,double incl){
  elapsed=60;pos=p;angle=camAngle=(alvo-p).angle();refreshPeople=0;pe={};pe.agua=natacao::profundidade(p);pe.piso=terreno::alturaSolo(p);
  for(int i=0;i<8;i++){gpu::triangulos=0;world(960,540,0,z>0,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/topo-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 world(960,540,0);gpu::enviar();
 foto("praia",{882,4418},{950,4700},0,0);
 foto("praia-aerea",{820,4330},{950,4650},40,.25);
 foto("mar-a-pe",{990,4720},{900,4500},0,0);
 for(auto &c:canals)if(c.foz()&&(c.num==3||c.num==4)){
  string n=to_string(c.num);
  foto("canal-foz-"+n,c.b-c.f*25+c.r*22,c.b-c.f*5,3,.1);
  foto("canal-dentro-"+n,c.b+c.f*22+c.r*4,c.b,1.5,.05);
 }
 foto("cais",{3480,6640},{3700,6900},0,0);
 foto("cais-mar",{3300,6590},{3420,6630},2,.05);
 foto("nova-cintra",{-1000,1500},{-1200,900},25,.2);
 foto("deck",marcos::centroMarco(16)+P{30,30},marcos::centroMarco(16),3,.05);
 foto("pesca",marcos::centroMarco(14)+P{18,18},marcos::centroMarco(14),4,.1);
 foto("quebra-mar",{-925,4640},{-1000,4500},14,.1);
 foto("ilha",{-1130,4640},urubuquecaba::centro,12,.02);
 foto("lagoa",{-1540,1790},{-1450,1910},45,.4);
 foto("rio",{-260,-1330},{-200,-1700},14,.1);
 foto("canal-estuario",{4000,3800},{4200,4000},6,.05);
 foto("ponte",ponte_pensil::mundo(93,150),ponte_pensil::mundo(93,0),6,-.02);
 foto("morro-rua",{-1330,3420},{-1536,3232},0,0);
 // Medidas: rampa da praia sem degraus e ruas acima da água.
 double salto=0,baixo=0;
 for(double x:{-1500.,-700.,600.,900.,1500.})for(double y=4100;y<4900;y+=1){
  P p{x,y},q{x,y+1};
  auto areia=[](P a){return terreno::corSolo(a)==0xe2c69d;};
  if(!areia(p)||!areia(q)||quebra_mar::dentro(p)||quebra_mar::dentro(q))continue;
  salto=max(salto,abs(terreno::alturaSolo(p)-terreno::alturaSolo(q)));baixo=min(baixo,terreno::alturaSolo(p));
 }
 cerr<<"Praia: maior degrau por metro "<<salto<<", ponto mais baixo "<<baixo<<endl;
 assert(salto<.2&&baixo<-1.6&&baixo>=terreno::cotaMar);
 assert(terreno::cotaRua-terreno::cotaMar>1.5&&terreno::cotaMar==level);
 assert(relevo::altura({1024,960})>140&&relevo::altura({-1312,3232})>175&&relevo::altura({757,4110})==0);
 cerr<<"Topografia OK"<<endl;
}
