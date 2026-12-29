// Vistas fixas para comparar árvores, noite, câmera e roupa. Grava /tmp/visual-*.png.
void galeriaVisual(){
 auto foto=[](const string &nome){
  // Alguns quadros antes da captura, para montar as listas de janelas.
  for(int i=0;i<12;i++){gpu::triangulos=0;world(960,540,0);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/visual-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 sessao();celular.fechar();paused=false;
 auto passar=[](double t){for(double k=0;k<t;k+=.05)update(.05,0,0,false,false);};
 passar(3);foto("orla-dia");camAngle=angle+PI;foto("frente");camAngle=angle;
 elapsed=700;passar(1);foto("orla-noite");
 pos=bicicleta.p={737,4200};angle=camAngle=-1.5;bicicleta.f=dir(angle);iniciarTransito();
 elapsed=60;passar(4);foto("anacosta-dia");elapsed=700;passar(4);foto("anacosta-noite");
 elapsed=430;passar(2);foto("anacosta-chuva");
 pos=bicicleta.p={1150,3700};angle=camAngle=.4;for(auto &r:roads)if(r.h>5&&(r.pts[0]-pos).len()<120){pos=bicicleta.p=(r.pts[0]+r.pts[1])*.5;angle=camAngle=(r.pts[1]-r.pts[0]).angle();break;}
 bicicleta.f=dir(angle);iniciarTransito();elapsed=60;passar(4);foto("bairro-dia");elapsed=700;passar(4);foto("bairro-noite");
 // Uma fileira com todas as espécies e duas avenidas arborizadas.
 elapsed=60;pos=bicicleta.p={900,4900};
 {
  pos=bandeiras::mundo({-3,64});angle=camAngle=bandeiras::rumo;P f=dir(angle),r=f.right();
  const char *nomes[]={"inga","jambolao","ipe","flamboyant","cassia","paineira","setecopas","palmeira"};
  campo.definir(pos-f*30,6,pos,4,60,16./9);
  vector<Shape> fila;for(int i=0;i<8;i++)fila.push_back({9,{pos+f*(14+(i%2)*3.)+r*((i-3.5)*7.5)},nomes[i]});
  Cell &c=city[{int(pos.x/64),int(pos.y/64)}];auto antes=c.trees;
  for(auto &celula:city)if((P{celula.first.first*64.+32,celula.first.second*64.+32}-pos).len()<150)celula.second.trees.clear();
  c.trees=fila;foto("especies");c.trees=antes;
 }
 for(auto nome:{"Washington Lu","Cláudio Luiz da Costa","Francisco Glic"}){
  for(auto &rua:roads)if(rua.name.find(nome)!=string::npos&&(rua.pts[0]-rua.pts[1]).len()>40){
   pos=bicicleta.p=rua.pts[0]+(rua.pts[1]-rua.pts[0])*.3;angle=camAngle=(rua.pts[1]-rua.pts[0]).angle();break;}
  bicicleta.f=dir(angle);iniciarTransito();passar(2);foto(string("rua-")+nome[0]);
 }
 visitarMuseuPesca();paused=false;passar(1);foto("museu");
 sessao();celular.fechar();paused=false;
 // Uma viatura parada logo atrás não pode ocupar a tela.
 elapsed=60;iniciarEntregador();passar(1);usarTransporte();passar(.5);angle=camAngle=0;
 vagas.push_back({pos-dir(0.)*4.2,0,tatica::tipo});passar(1.5);foto("camera-viatura");vagas.pop_back();
 vagas.push_back({pos+dir(0.)*7+P{0,3},.6,gol::tipo});passar(1);foto("gol");
}

// Vistas do quebra-mar. Grava /tmp/qm-*.png.
void galeriaQuebraMar(){
 sessao();celular.fechar();paused=false;reset();driving=false;celular.fechar();
 auto foto=[](const string &nome,P p,double a,double z,double incl,double t=60){
  elapsed=t;pos=p;angle=camAngle=a;refreshPeople=0;
  for(int i=0;i<12;i++){gpu::triangulos=0;world(960,540,0,z>0,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/qm-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 // foto=true usa a altura e a inclinação dadas. A inclinação é a do alvo, em metros por metro.
 foto("aereo",{-925,4615},-2.2,34,.42);
 foto("entrada",{-992,4200},PI/2+.1,6,.12);
 foto("ponta",{-990,4500},PI/2,3,.05);
 foto("volta",{-975,4545},-PI/2-.25,9,.2);
 foto("skate",quebra_mar::planta(1495,372),-PI/2-.32,8,.42);
 foto("bowl",quebra_mar::planta(1330,330),-PI*.75,6,.35);
 assert(!blocked(P{-987.27,4571.88}+P{0,-24},.36));
 foto("rampa",quebra_mar::pista::centro+P{-9.5,12},-.6,0,0);
 // Relevo: atravessa a ilha a pé e volta ao nível do piso.
 pos=quebra_mar::pista::centro+P{12,5};angle=camAngle=PI;double topo=0;for(int i=0;i<500;i++){update(.02,1,0,false,false);topo=max(topo,pe.piso);if(pos.x<quebra_mar::pista::centro.x-7)break;}
 cerr<<"Subiu "<<topo<<" m, x "<<pos.x-quebra_mar::pista::centro.x<<endl;assert(topo>.8);
 assert(blocked(quebra_mar::pista::centro+quebra_mar::pista::tanque+P{11,0},.3));
 foto("parque",{-960,4330},PI*.8,14,.4);
 auto eu=[&](string n,double u,double w,double a,double t){foto(n,quebra_mar::planta(u,w),a,0,0,t);};
 foto("ilha-longe",quebra_mar::planta(1700,540),2.25,3,0);foto("ilha-perto",{-1090,4690},2.6,4,-.05);foto("ilha-aerea",{-1020,4560},2.35,45,.25);foto("ilha-praia",{-1560,4270},.95,2,0);
 eu("jogador",1120,262,PI/2,60);eu("noite",1120,262,PI/2,700);eu("pedras",1600,505,2.4,60);eu("restaurante",1500,200,-PI/2+.25,60);
}

// Vistas dos morros, para comparar com a Ilha Urubuqueçaba. Grava /tmp/morro-*.png.
void galeriaMorros(){
 sessao();celular.fechar();paused=false;reset();driving=false;celular.fechar();
 auto foto=[](const string &nome,P p,P alvo,double z,double incl,double t=60){
  elapsed=t;pos=p;angle=camAngle=(alvo-p).angle();refreshPeople=0;
  for(int i=0;i<12;i++){gpu::triangulos=0;world(960,540,0,z>0,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/morro-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 foto("ilha",{-1020,4560},urubuquecaba::centro,45,.25);
 foto("praia",{-500,4360},{-1536,3232},2,-.08);
 foto("aereo",{-900,3700},{-1536,3232},60,.1);
 foto("encosta",{-1250,3420},{-1536,3232},6,-.25);
 foto("trilha",{-1330,3260},{-1500,3180},1.7,-.05);
 foto("topo",{-1536,3232},{-1100,4300},14,.25);
 foto("centro",{1093,1500},{1093,1013},4,-.12);
 foto("centro-aereo",{1350,1300},{1093,1013},60,.25);
 // Câmera do jogo: rua no morro e dentro da mata.
 foto("jogador-rua",{-1330,3420},{-1536,3232},0,0);
 foto("jogador-mata",{-1330,3260},{-1500,3180},0,0);
 foto("noite",{-900,3700},{-1536,3232},60,.1,700);
}
