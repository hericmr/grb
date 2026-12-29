// Guarda municipal e pessoas em situação de rua. Grava /tmp/guarda-*.png.
void fotoGuarda(const string &nome){
 int antes=weapon;world(960,540,0);weapon=antes;gpu::enviar();glFinish();
 vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
 png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
 assert(png_image_write_to_file(&im,("/tmp/guarda-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
 assert(glGetError()==GL_NO_ERROR);
}
void testarGuarda(){
 using namespace guarda;
 sessao();celular.fechar();reset();
 P partida=pos;
 auto t0=chrono::steady_clock::now();
 for(int i=0;i<12;i++)prepararPontos();
 double ms=chrono::duration<double,milli>(chrono::steady_clock::now()-t0).count();
 double perto=1e9;for(auto &p:pontos)perto=min(perto,(p.casa-partida).len());
 cerr<<pontos.size()<<" pontos em 9 setores, "<<ms<<" ms, o mais próximo a "<<perto<<" m do início"<<endl;
 for(P q:{P{1500,3900},P{2400,3300},P{900,3400}}){pos=q;for(int i=0;i<12;i++)prepararPontos();}
 cerr<<pontos.size()<<" pontos em quatro bairros"<<endl;assert(pontos.size()>=8);
 for(auto &p:pontos){for(int k=0;k<p.n;k++)assert(!blocked(p.pessoa(k),.2));assert(caminho(p.casa+p.frente*.7,p.refugio));}
 driving=pedalando=false;temBicicleta=false;ajustes::transito=0;
 auto preparar=[&](Ponto &p,double dist){
  elapsed=ceil(elapsed/1440)*1440+60; // de manhã
  limpar();policia::limpar();people.clear();traffic.clear();vagas.clear();fleet.clear();weapon=0;speed=0;pe={};refreshPeople=elapsed+1e4;until=0;
  condutores.fill({});motosRua.clear();motosEletricas.clear();ciclistas.clear();
  pos=p.casa+p.frente*dist;park=pos+P{500,500};pe.piso=terreno::alturaSolo(pos);angle=camAngle=(p.casa-pos).angle();
 };
 auto passar=[&](double s){for(double t=0;t<s;t+=.02){elapsed+=.02;people.clear();guarda::atualizar(.02);policia::atualizar(.02);flash=0;}};
 // Uma cena completa: ronda, abordagem, saída, cobertores levados e volta.
 int cenas=0,fotos=0;double maiorChegada=0;
 for(size_t i=0;i<pontos.size()&&cenas<5;i++){
  auto &p=pontos[i];preparar(p,9);
  double t=0;while(p.estado==Paz&&t<90){passar(.2);t+=.2;}
  if(p.estado==Paz)continue;
  cenas++;maiorChegada=max(maiorChegada,t);
  auto cena=[&](const string &n){
   if(fotos>=2)return;
   pos=p.casa+p.frente*3.6+p.frente.right()*2.2;angle=camAngle=(p.casa+p.frente*.6-pos).angle();pe.piso=terreno::alturaSolo(pos);pe.inclinacao=-.13;
   weapon=1;for(int k=0;k<3;k++)world(960,540,0);fotoGuarda(n+to_string(fotos));weapon=0;pos=p.casa+p.frente*9;
  };
  Dupla *d=nullptr;for(auto &x:duplas)if(x.ativa&&x.ponto==int(i))d=&x;
  assert(d&&d->tarefa==Dupla::Abordagem);
  passar(2.);cena("abordagem");passar(5.6);cena("recolhe");assert(p.estado==Recolhendo);
  passar(3.6);assert(p.estado==Saindo&&p.semCoberta);cena("saida");
  passar(45);assert(p.estado==Longe&&(p.p-p.refugio).len()<.2);
  t=0;while(p.estado!=Paz&&t<140){passar(1);t++;}
  assert(p.estado==Paz&&(p.p-p.casa).len()<.2&&!p.semCoberta);fotos++;
 }
 cerr<<cenas<<" abordagens completas, a mais demorada começou em "<<maiorChegada<<" s"<<endl;assert(cenas>=3);
 // Fotos do dia a dia, sem guarda por perto.
 for(int k=0;k<6;){
  auto &p=pontos[k];
  preparar(p,3.4);proxima=elapsed+30;pos=pos+p.frente.right()*1.1;angle=camAngle=(p.casa-pos).angle();pe.inclinacao=-.2;weapon=1;
  for(int j=0;j<3;j++)world(960,540,0);fotoGuarda("paz"+to_string(k++));
 }
 // Filmar encerra a abordagem; bater dá estrela e a dupla persegue; tiro espanta.
 auto ateAbordar=[&](Ponto *&achado,Dupla *&d){
  for(size_t i=0;i<pontos.size();i++){
   auto &p=pontos[i];preparar(p,7);
   for(double t=0;t<60&&p.estado==Paz;t+=.2)passar(.2);
   if(p.estado!=Abordado)continue;
   for(auto &x:duplas)if(x.ativa&&x.ponto>=0){d=&x;achado=&p;return;}
  }
  assert(false);
 };
 Ponto *p;Dupla *d;
 ateAbordar(p,d);celular.aberto=true;passar(4);assert(p->estado==Paz&&d->ponto<0&&!policia::caso.nivel);celular.aberto=false;
 cerr<<"Filmagem: "<<notice<<endl;passar(8);assert(p->estado==Paz);
 ateAbordar(p,d);pos=d->g[0].agente+p->frente*.9;angle=(d->g[0].agente-pos).angle();
 luta::chute=true;luta::contato();assert(policia::caso.nivel==1);
 int guardas=0;for(int i=8;i<12;i++)guardas+=policia::caso.equipe[i].ativa&&policia::caso.equipe[i].guarda;
 assert(guardas==2&&p->estado==Paz);myHP=100;passar(1.2);
 angle=camAngle=(policia::caso.equipe[8].agente-pos).angle();weapon=1;world(960,540,0);fotoGuarda("reage");weapon=0;
 policia::encerrar(false);guardas=0;for(auto &x:duplas)guardas+=x.ativa;assert(guardas>=1);
 // Atropelar e atirar também chama a dupla. O corpo mantém a farda azul.
 ateAbordar(p,d);pos=d->g[0].agente+p->frente*5;angle=camAngle=(d->g[0].agente-pos).angle();
 {Mira m(pos,angle,0,0,true);double alcance=30;Acerto a=Errou;int alvo=policia::alvoPolicial(m,alcance,a);
  assert(alvo>=8);weapon=6;policia::ferirAgente(alvo,Cabeca);weapon=0;assert(policia::caso.nivel>=3&&impactos.back().look==lookGuarda);}
 impactos.clear();policia::limpar();
 ateAbordar(p,d);flash=.07;weapon=1;guarda::atualizar(.02);weapon=0;flash=0;assert(p->estado==Fugindo);
 // Carro em cima das pessoas: elas saem da frente.
 preparar(*p,12);driving=true;angle=(p->casa-pos).angle();speed=12;bool tocou=false;
 for(int i=0;i<150;i++){if((pos-p->casa).len()>3.2)pos=pos+dir(angle)*(speed*.01);guarda::atualizar(.01);}
 for(int j=0;j<p->n;j++)tocou|=pertoDaLataria(p->pessoa(j),pos,angle,.0);
 assert(!tocou&&p->estado!=Paz);driving=false;
 // Carro da guarda: ronda, roubo e aviso.
 preparar(*p,3);traffic.push_back({pos+dir(angle).right()*1.8,angle,guarda::tipo,0,3});
 condutores[3]={};int alvo=carroOcupado();assert(alvo==0&&tipoTomadaCarro()==2);
 pos=partida;driving=false;angle=camAngle=0;pe={};pe.piso=terreno::alturaSolo(pos);double a;P via=along(798,a);pos=via+dir(a).right()*6;angle=camAngle=a+PI-.5;
 traffic.clear();traffic.push_back({pos+dir(angle)*7,a+.2,guarda::tipo,0,3});weapon=1;pe.inclinacao=-.1;for(int j=0;j<3;j++)world(960,540,0);fotoGuarda("carro");weapon=0;
 // Fora do solo nada aparece.
 limpar();ajustes::transito=16;cerr<<"Guarda municipal OK"<<endl;
}
