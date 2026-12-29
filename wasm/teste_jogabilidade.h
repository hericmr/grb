// Fluidez do carro, câmera, giro do personagem e contato com paredes.
// Grava /tmp/jogo-*.png.
void testarJogabilidade(){
 sessao();celular.fechar();paused=false;reset();celular.fechar();
 auto foto=[](const string &nome){
  world(960,540,0);gpu::enviar();
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/jogo-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);
 };
 // Um quadro de jogo, com os passos de update() usados na tela.
 auto quadroJogo=[](double dt,int gas,int volante,bool mao=false){
  for(double t=dt;t>0;t-=.01)update(min(t,.01),gas,volante,mao,false);
 };
 world(960,540,0);gpu::enviar();
 // Reta pela avenida: compara o avanço entre quadros com a velocidade média.
 auto frotaJog=fleet; // sem ônibus à frente nas medições do carro
 traffic.clear();vagas.clear();people.clear();fleet.clear();
 double cru=0,liso=0;P ultCru=pos,ultLiso=pos;
 for(int i=0;i<150;i++){
  double dt=i%2?.0163:.0171;quadroJogo(dt,1,0);traffic.clear();fleet.clear();
  P desenhado;{CarroNoQuadro q;assert(q.ativa);desenhado=pos;}
  if(i>90){cru=max(cru,abs((pos-ultCru).len()/dt/speed-1));liso=max(liso,abs((desenhado-ultLiso).len()/dt/speed-1));}
  ultCru=pos;ultLiso=desenhado;
 }
 cerr<<"Carro a "<<speed*3.6<<" km/h: variação do avanço por quadro "<<cru*100<<"% antes, "<<liso*100<<"% depois"<<endl;
 assert(speed>8&&liso<.05&&liso<cru*.25);foto("carro");
 P antesDesenho=pos;world(960,540,0);assert((pos-antesDesenho).len()==0);
 // O mouse gira a câmera do carro sem mudar o rumo e ela volta andando.
 double rumo=angle;camera::girar(1.2);assert(angle==rumo&&abs(camera::orbita(.01,0)-1.2)<1e-6);
 for(int i=0;i<500;i++)camera::orbita(.01,0);
 assert(abs(camera::orbita(.01,0))<.02);
 // Freada forte: som e parada.
 quadroJogo(.02,0,0,true);assert(efeitos::freada>.3);
 for(int i=0;i<400&&abs(speed)>.05;i++)quadroJogo(.0167,0,0,true);
 quadroJogo(.02,0,0,true);assert(efeitos::freada==0);
 // Derrapagem: marcas, fumaça e som, e o carro volta a se alinhar.
 zerarVeiculo();speed=0;pos=along(798,angle)+dir(angle).right()*2.48;
 auto livre=[]{condutores.fill({});traffic.clear();vagas.clear();people.clear();};
 int transitoAntes=ajustes::transito;ajustes::transito=0; // só o carro na pista
 for(int i=0;i<150;i++){livre();quadroJogo(.0167,1,0);}
 for(int i=0;i<30;i++){livre();quadroJogo(.0167,0,-1,true);}
 double soltura=0;for(int i=0;i<25;i++){livre();quadroJogo(.0167,1,-1);world(960,540,0);soltura=max(soltura,abs(dinamica.deriva));}
 cerr<<"Derrapagem de "<<soltura*180/PI<<" graus, "<<pneus::marcas.size()<<" marcas, "<<pneus::fumaca.size()<<" nuvens"<<endl;
 assert(soltura>.3&&pneus::marcas.size()>10&&!pneus::fumaca.empty()&&efeitos::freada>.3);
 for(int i=0;i<6;i++)world(960,540,0);
 foto("derrapagem");ajustes::transito=transitoAntes;zerarVeiculo();speed=0;
 // Batida: tremida curta, limitada e que termina.
 efeitos::ultimaBatida=-9;efeitos::bater(18);assert(efeitos::tremor>.8&&efeitos::batida>0);
 double maior=0;for(int i=0;i<90;i++){P a=efeitos::tremida(.0167);maior=max(maior,a.len());elapsed+=.0167;}
 assert(maior<.12&&efeitos::tremor<.01);
 // A pé: câmera próxima, corpo vira para o lado em que anda e a câmera não.
 zerarVeiculo();park=pos;parkAngle=angle;driving=false;pe={};speed=0;camAngle=angle;
 pos=park+dir(angle).right()*3;for(int i=0;i<60&&blocked(pos,.6);i++)pos=pos+dir(angle)*1.5;
 park=pos-dir(angle)*40;people.clear();traffic.clear();vagas.clear();refreshPeople=elapsed+999;
 for(int i=0;i<60;i++){quadroJogo(.0167,0,0);world(960,540,0);}
 foto("a-pe-parado");double antes=camAngle;
 float passos=0;
 for(int i=0;i<60;i++){quadroJogo(.0167,0,1);world(960,540,0);passos+=efeitos::passo.exchange(0)>0;}
 assert(camAngle==antes&&abs(remainder(angle-camAngle-PI/2,2*PI))<.1&&passos>=2);foto("a-pe-lado");
 // Golpe vira para a pessoa próxima.
 pe.velocidade={};speed=0;Walker w{};w.p=pos+dir(angle+.9)*1;w.f=dir(angle);w.vida=100;people={w};
 luta::iniciar(false);for(int i=0;i<30;i++){caminhar(.01,0,0,false);luta::atualizar(.01);}
 assert(people[0].vida<100);people.clear();
 // Em cada parede próxima, andar na diagonal desliza e nunca atravessa.
 int paredes=0;double andado=0;P base=pos;
 for(int k=0;k<72&&paredes<8;k++){
  P f=dir(k*PI/36);double d=0;P q=base;
  while(d<40&&!blocked(q+f*.1,.31,true)){q=q+f*.1;d+=.1;}
  if(d>=40||d<1)continue;
  pos=q;pe={};camAngle=angle=f.angle()+.8;P ini=pos;paredes++;
  for(int i=0;i<120;i++){quadroJogo(.0167,1,0);assert(!blocked(pos,.30,true));people.clear();traffic.clear();}
  andado+=(pos-ini).len();
 }
 cerr<<paredes<<" paredes, "<<andado/max(1,paredes)<<" m em média ao longo delas em 2 s"<<endl;
 assert(paredes>=3&&andado/paredes>1.5);
 world(960,540,0);foto("parede");
 // De bicicleta, a câmera fica um pouco mais longe e acompanha.
 sessao();celular.fechar();assert(pedalando);
 for(int i=0;i<120;i++){quadroJogo(.0167,1,0);if(i%4==0)world(960,540,0);}
 foto("bicicleta");
 // Rota pelas ruas: começa e termina nos pontos pedidos e segue a malha. Só
 // falta caminho entre áreas que o mapa não liga por rua, como o Guarujá.
 vector<int> area(viario::nos.size());iota(area.begin(),area.end(),0);
 auto raiz=[&](int n){while(area[n]!=n)n=area[n]=area[area[n]];return n;};
 for(auto &r:viario::ruas)area[raiz(r.de)]=raiz(r.ate);
 double pior=0;int achadas=0;P de=pos;
 for(int i=0;i<40;i++){
  int na=(i*7919+13)%viario::nos.size(),nb=(i*104729+77)%viario::nos.size();
  auto &a=viario::nos[na].p,&b=viario::nos[nb].p;
  auto t0=chrono::steady_clock::now();auto r=rota::calcular(a,b,true);
  pior=max(pior,chrono::duration<double,milli>(chrono::steady_clock::now()-t0).count());
  assert((r.size()>=2)==(raiz(na)==raiz(nb)));
  if(r.size()<2)continue;
  achadas++;double l=0;for(size_t k=1;k<r.size();k++)l+=(r[k]-r[k-1]).len();
  assert((r.back()-b).len()<.01&&(r[0]-a).len()<15&&l>=(a-b).len()-16);
 }
 cerr<<achadas<<" de 40 rotas, a mais lenta em "<<pior<<" ms"<<endl;assert(achadas>=20);
 pos=de;pedidoAtivo=true;comPedido=true;destinoPedido=de+P{420,-380};
 elapsed+=2;locate();assert(rota::pontos.size()>2&&rota::cor==0xff3b7f);
 double antesRota=rota::distancia();cerr<<"Entrega a "<<(destinoPedido-de).len()<<" m em linha reta, "<<antesRota<<" m pelas ruas"<<endl;
 assert(antesRota>=(destinoPedido-de).len()-1);
 // Percorrer a rota consome os pontos. Chegando, ela some.
 auto trajeto=rota::pontos;for(size_t i=1;i+1<trajeto.size();i++){pos=trajeto[i];elapsed+=.4;locate();assert(!rota::pontos.empty()||(destinoPedido-pos).len()<rota::minimo);}
 pos=destinoPedido;locate();assert(rota::pontos.empty());pedidoAtivo=comPedido=false;pos=de;
 // Meio curso do comando anda a meia velocidade.
 driving=pedalando=false;pe={};camAngle=0;for(int i=0;i<200;i++)caminhar(.01,.5,0,false);
 assert(abs(speed-1.65)<.1);
 fleet=move(frotaJog);
 cerr<<"Jogabilidade OK"<<endl;
}
