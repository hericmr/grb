// Confere os abrigos e fotografa um de cada tipo. Grava /tmp/ponto-*.png.
void galeriaPontos(){
 using namespace abrigos;
 sessao();celular.fechar();reset();driving=false;quadro(.02,960,540);
 int n[4]={};
 for(auto &b:todos){
  n[b.tipo]++;Medida m=medidas[b.tipo];
  for(double x:{-m.comprimento/2,0.,m.comprimento/2})for(double y:{-m.frente,m.fundo})assert(terreno::alturaSolo(b.mundo({x,y}))>-.05);
  assert(!blocked(b.espera(),.3)&&livreDeCarros(b.espera()));
  if(b.tipo==Vidro)assert(colisao(b.mundo({-1,.75}),.2)&&!colisao(b.mundo({-1,-.1}),.3)&&!colisao(b.mundo({0,-.8}),.3));
 }
 assert(n[Vidro]>20&&n[Maua]==3&&n[Metal]>150);
 const char *so=getenv("PONTO"); // "x y dx dy altura inclinação nome": câmera no eixo do abrigo mais próximo.
 auto foto=[](const Abrigo &b,P de,P para,double z,double incl,const string &nome,double t=60){
  elapsed=t;pos=b.mundo(de);angle=camAngle=(b.mundo(para)-pos).angle();pe.piso=terreno::alturaSolo(pos);
  for(int i=0;i<80;i++){gpu::triangulos=0;world(960,540,0,true,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/ponto-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<b.p.x<<" "<<b.p.y<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 auto perto=[&](P p,int tipo)->const Abrigo&{
  const Abrigo *m=nullptr;for(auto &b:todos)if(b.tipo==tipo&&(!m||(b.p-p).len()<(m->p-p).len()))m=&b;return *m;
 };
 if(so){
  istringstream in(so);P p,de;double z,i;int t;string nome;in>>t>>p.x>>p.y>>de.x>>de.y>>z>>i>>nome;foto(perto(p,t),de,{},z,i,nome);return;
 }
 auto &v=perto({1404,4532},Vidro);
 foto(v,{0,6.4},{},1.5,0,"vidro-fundo");foto(v,{-3.6,-4.8},{.1,0},1.45,0,"vidro-rua");foto(v,{0,14},{},16,.95,"vidro-cima");foto(v,{-3.6,-4.8},{.1,0},1.45,0,"vidro-noite",700);
 foto(perto({1125,305},Maua),{6.5,2.6},{0,0},1.6,0,"maua");
 auto &m=perto({737,3700},Metal);foto(m,{-3.5,-4.8},{},1.6,0,"metal");foto(perto({1500,2500},Estaca),{-3.2,-3},{},1.6,0,"estaca");
 cerr<<"Pontos de ônibus OK"<<endl;
}
