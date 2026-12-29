// Conducción por vehículo dentro del juego: perfiles, derrape, cámara, sonido y sala.
// Graba /tmp/direcao-*.png.
void testarDirecao(){
 sessao();celular.fechar();reset();paused=false;ajustes::transito=0;
 auto livre=[]{condutores.fill({});traffic.clear();vagas.clear();people.clear();fleet.clear();};
 auto foto=[](const string &nome){
  for(int i=0;i<5;i++)world(960,540,0);
  gpu::enviar();glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/direcao-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
 };
 auto andar=[&](int n,double gas,double volante,bool mao=false){for(int i=0;i<n;i++){livre();update(.01,gas,volante,mao,false);}};
 auto largar=[&](int tipo){
  zerarVeiculo();speed=0;pos=park=along(798,angle)+dir(angle).right()*2.48;camAngle=angle;modelo=tipo;driving=true;
 };
 map<int,double> tope,nota;
 for(auto [tipo,nome]:vector<pair<int,string>>{{celta::tipo,"celta"},{gol::tipo,"gol"},{tatica::tipo,"viatura"},{1,"esportivo"},{2,"utilitario"},{0x235954,"perua"}}){
  largar(tipo);andar(60,0,1);tope[tipo]=dinamica.rodas[0].esterco*180/PI;
  largar(tipo);andar(60,0,.5);double medio=dinamica.rodas[0].esterco*180/PI;
  assert(medio>.2*tope[tipo]&&medio<.45*tope[tipo]); // la palanca a la mitad da menos de la mitad
  largar(tipo);andar(150,1,0);nota[tipo]=somMotor::nota();double fala=somMotor::volume();
  andar(10,0,0);assert(somMotor::volume()<fala&&efeitos::freada<.6);
  double rumo=angle;andar(35,0,-1,true);andar(15,1,-1);
  double atraso=remainder(camAngle-angle,2*PI);
  cerr<<nome<<": tope "<<tope[tipo]<<" grados, medio "<<medio<<", motor "<<nota[tipo]<<" Hz, derrape "<<dinamica.deriva*180/PI
   <<", cámara "<<atraso*180/PI<<", chirrido "<<efeitos::freada<<", giro "<<remainder(angle-rumo,2*PI)*180/PI<<", balanceo "<<dinamica.rolagem*180/PI<<endl;
  assert(dinamica.deriva<-.14&&atraso>0&&efeitos::freada>.3&&dinamica.solto>.4);
  foto(nome);
  largar(tipo);andar(100,-1,0);assert(speed<-1); // marcha atrás
 }
 assert(tope[celta::tipo]>tope[tatica::tipo]&&tope[tatica::tipo]>tope[2]&&nota[1]>nota[2]);
 // En una sala, los ajustes de la consola no valen y cada coche conserva su perfil.
 dev::executar("esterco 60");myID=1;largar(gol::tipo);
 fisica::iniciar(pos.x,pos.y,angle,modelo,online()?fisica::Ajustes{}:tuning);
 fisica::Estado e;for(int i=0;i<60;i++)e=fisica::passo(.01,0,1,false);
 assert(online()&&abs(e.rodas[0].esterco*180/PI-tope[gol::tipo])<.1);
 myID=-1;zerarVeiculo();dev::executar("padrao");
 cerr<<dev::executar("esterco")<<" | "<<dev::executar("frente")<<" | "<<dev::executar("resposta 5.5")<<endl;dev::executar("padrao");
 // K recorre también la flota, y "frota" la apaga por partes.
 {set<int> vistos;largar(0);for(int i=0;i<19;i++){experimentarCarro();vistos.insert(modelo);}
  int n=0;for(int t:vistos)n+=frota::eh(t);assert(n==9&&vistos.size()==19);
  dev::executar("frota 0");assert(!frota::quantos());dev::executar("frota 1");}
 largar(0);experimentarCarro();assert(modelo==celta::tipo);experimentarCarro();assert(modelo==gol::tipo);
 cerr<<"Dirección OK"<<endl;
}
