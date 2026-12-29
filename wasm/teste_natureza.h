// Fotos e medição das aves, dos papéis e da chuva. Com um argumento extra, só mede.
// A medição sorteia o grupo ligado a cada quadro, para a temperatura e outros programas pesarem igual.
void testarNatureza(bool medir){
 sessao();celular.fechar();reset();paused=false;
 constexpr int L=960,A=540;
 auto foto=[&](const string &nome){
  world(L,A,0);gpu::enviar();glFinish();assert(glGetError()==GL_NO_ERROR);
  vector<unsigned char> px(L*A*4);glReadPixels(0,0,L,A,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=L;im.height=A;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/natureza-"+nome+".png").c_str(),0,px.data(),-L*4,nullptr));
 };
 auto passar=[&](double s,double gas=0){for(int i=0;i<s*50;i++){update(.02,gas,0,false,false);if(i%2)world(L,A,0);gpu::vertices.clear();gpu::dinamica.partes.clear();}};
 auto ligar=[](int vida,int chuva){natureza::aves=natureza::papeis=vida;natureza::chuva=chuva;};
 auto grupo=[](int k){natureza::aves=k==1;natureza::papeis=k==2;natureza::chuva=k==3;}; // 0 desliga tudo
 struct Cena{const char *nome;double chuva;bool carro,praia=false;};
 for(Cena c:{Cena{"praia",0,false,true},Cena{"calcada",0,false},Cena{"chuva",1,false},Cena{"chuva-carro",1,true}}){
  sessao();celular.fechar();reset();cidade::chuvaTeste=c.chuva;ligar(1,1);
  if(c.carro){zerarVeiculo();pos=park=along(798,angle)+dir(angle).right()*2.48;camAngle=angle;driving=true;modelo=celta::tipo;}
  else{
   driving=false;pedalando=false;P mar=dir(angle).right();
   if(c.praia)for(int i=0;i<400&&!(terreno::alturaSolo(pos)<-.2&&terreno::alturaSolo(pos)>-1.2&&!canalCollision(pos,3));i++)pos=pos+mar;
   else for(int i=0;i<40&&(natureza::naRua(pos)||blocked(pos,.6));i++)pos=pos+mar*.5;
   if(c.praia)camAngle=angle=mar.angle()+.5;
  }
  passar(4,c.carro?.8:0);
  if(!c.carro&&!c.chuva){ // Um bando bem à frente, para conferir o desenho.
   auto &b=natureza::bandos[0];b.vivo=true;b.voo=-1;b.centro=pos+dir(camAngle)*4.2+dir(camAngle).right()*1.3;int i=0;
   for(auto &q:b.pombos){P p=b.centro+dir(i*.9)*(.25+.12*i);q={p,natureza::chao(p),i*1.3,i*.8,{},0,i%3};i++;}
  }
  foto(c.nome);
  if(!c.carro&&!c.chuva){natureza::espantarBando(natureza::bandos[0],pos);for(int i=0;i<18;i++){elapsed+=.02;world(L,A,0);}foto(string(c.nome)+"-voo");}
  int g=0,p=0,f=0;for(auto &x:natureza::gaivotas)g+=x.viva;for(auto &x:natureza::bandos)p+=x.vivo;for(auto &x:natureza::folhas)f+=x.viva;
  cerr<<c.nome<<": "<<g<<" gaivotas, "<<p<<" bandos, "<<f<<" papéis"<<endl;
  if(!medir)continue;
  vector<double> ms[4],cpu[4];int tri[4]{},cham[4]{};
  for(int k=0;k<1240;k++){
   static mt19937 ordem(7);int on=ordem()%4;grupo(on);elapsed+=.008;
   gpu::triangulos=gpu::chamadas=0;glFinish();auto a=chrono::steady_clock::now();
   world(L,A,0);gpu::enviar();auto b=chrono::steady_clock::now();glFinish();auto e=chrono::steady_clock::now();
   if(k<40)continue;
   cpu[on].push_back(chrono::duration<double,milli>(b-a).count());ms[on].push_back(chrono::duration<double,milli>(e-a).count());
   tri[on]=gpu::triangulos;cham[on]=gpu::chamadas;
  }
  for(int on:{0,1,2,3}){
   sort(ms[on].begin(),ms[on].end());sort(cpu[on].begin(),cpu[on].end());size_t n=ms[on].size();
   cerr<<"  "<<array<const char*,4>{"desligado","aves     ","papéis   ","chuva    "}[on]<<" quadro "<<ms[on][n/2]<<" ms, p95 "<<ms[on][n*95/100]<<" | CPU "<<cpu[on][n/2]<<" ms | "<<tri[on]<<" triângulos, "<<cham[on]<<" chamadas"<<endl;
  }
 }
 // Reações: bando foge de quem chega perto; papel sobe com o carro e fica no chão molhado.
 {
  using namespace natureza;ligar(1,1);cidade::chuvaTeste=0;driving=false;elapsed=30;
  auto &b=bandos[0];b.vivo=true;b.voo=-1;b.centro=pos+P{2,0};for(auto &q:b.pombos)q={b.centro,chao(b.centro),0,0,{},0,0};
  vida(pos,cidade::tempo(elapsed));assert(b.voo>=0);
  moveis={{pos,dir(0),14}};Folha n;n.p=pos+P{0,1};n.viva=true;
  Folha seca=n,molhada=n;moverFolha(seca,.02,0);moverFolha(molhada,.02,1);assert(seca.voando&&!molhada.voando);
  for(int i=0;i<600&&seca.voando&&seca.viva;i++)moverFolha(seca,.02,0);assert(!seca.voando||!seca.viva);
 }
 cidade::chuvaTeste=-1;cerr<<"Natureza OK"<<endl;
}
