// Joga a economia, as abordagens, as cinco missões e o salvamento sem janela gráfica.
void testarOperacao(){
 using namespace operacao;
 auto passar=[](double t){for(double k=0;k<t;k+=.05)update(.05,0,0,false,false);};
 auto levar=[](P q,bool aPe){
  pos=q;speed=0;pedalando=!aPe;bicicleta.p=aPe?q+P{0,1.4}:q;angle=camAngle=0;locate();
 };
 auto foto=[](const char *nome){
  world(960,540,0);gpu::enviar();glFinish();
  vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,(string("/tmp/operacao-")+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
 };
 auto entregarTudo=[&](auto &entregar)->void{
  assert(pedidoAtivo&&comPedido);
  P f=dir(0.);levar(destinoPedido-f*1.2,true);angle=camAngle=0;
  for(int i=0;i<16&&!tempoEntrega;i++){P g=dir(i*PI/8);pos=destinoPedido-g*1.2;atenderPedido();}
  assert(tempoEntrega);bool dupla=carteira::pedido.paradas>1;passar(2);
  if(dupla){assert(pedidoAtivo&&comPedido);entregar(entregar);}else assert(!pedidoAtivo);
 };
 auto entregar=[&](){entregarTudo(entregarTudo);};
 auto retirar=[&](){
  if(!pedidoAtivo){atenderPedido();assert(pedidoAtivo&&!comPedido);}
  if(entregas<=1){levar(pontoMac,true);atenderPedido();assert(retiradaMac.ativa());animarRetirada(retiradaMac.tempo);}
  else{
   levar(destinoPedido,false);atenderPedido();
   if(!comPedido){assert(carteira::pedido.pronto>elapsed);elapsed=carteira::pedido.pronto+.01;atenderPedido();}
  }
  assert(comPedido);
 };
 auto novaPartida=[](){sessao();celular.fechar();paused=false;};
 // Mapa inteiro nas salas.
 assert(inCity({-500,4320})&&inCity({-15000,2000})&&!inCity({-30000,0})&&!inCity({0,20000}));
 // Distância quase não muda o valor. A dupla só dobra depois do breque.
 carteira::reiniciar();
 assert(carteira::valorCorrida(300)==600&&carteira::valorCorrida(900)==630&&carteira::valorDupla(400)==950);
 carteira::minima=carteira::minimaDepois;assert(carteira::valorDupla(400)==2000);carteira::reiniciar();
 assert(carteira::reais(-2505)=="-R$ 25,05"&&carteira::reais(960)=="R$ 9,60");

 novaPartida();assert(missao.atual==PrimeiroDia&&!carteira::saldo);
 retirar();double d=(destinoPedido-pontoMac).len();assert(d>=300&&d<=500);
 // Atrasar paga, mas não cumpre a missão nem dá gorjeta.
 int pago=carteira::pedido.valor;carteira::pedido.limite=elapsed-1;entregar();
 assert(carteira::saldo==pago&&missao.atual==PrimeiroDia&&entregas==1);
 retirar();pago=carteira::saldo+carteira::pedido.valor;entregar();
 assert(carteira::saldo==pago+carteira::gorjeta&&missao.atual==Mocambinho&&missao.etapa==1);
 cerr<<"Pagamento, atraso, gorjeta e missão 1 OK"<<endl;

 retirar();d=(destinoPedido-pos).len();assert(d>=299&&d<=901);entregar();
 assert(missao.etapa==2&&alvo());
 missao.limite=elapsed-1;passar(.1);assert(missao.atual==Mocambinho&&missao.etapa==1);
 retirar();entregar();levar(cidade::locais[1].porta,true);cidade::interagir();passar(.1);
 assert(interior==2&&missao.atual==Documento);cidade::interagir();
 cerr<<"Convite, sessão perdida, nova tentativa e missão 2 OK"<<endl;

 // A abordagem ocorre com o pedido na mochila. Primeiro parar, depois fugir.
 auto provocar=[&](){
  retirar();P base=pos;
  for(int i=0;i<40&&missao.etapa==1;i++){
   auto q=sortearDestino(base,70,140);assert(q);levar(*q,false);passar(.05);
  }
  assert(missao.etapa==2&&abordagem.fase==Ordem);
 };
 provocar();speed=0;passar(.2);assert(abordagem.fase==Revista);foto("ordem");
 for(int i=0;i<700&&abordagem.fase==Revista;i++){passar(.05);if(i==160)foto("revista");}
 assert(abordagem.fase==Saida&&!policia::caso.nivel);passar(.1);assert(missao.etapa==3);
 passar(13);assert(!abordagem.fase);
 // Perder o pedido falha a missão e permite recomeçar.
 int antes=carteira::saldo,feitasDupla=0;policia::definirEstrelas(1);policia::encerrar(true);
 assert(missao.atual==Documento&&!missao.etapa&&carteira::saldo==antes-carteira::multa);
 provocar();levar(pos+dir(angle)*5,false);
 abordagem.parou=pos-P{9,0};abordagem.fase=Revista;abordagem.tempo=9;passar(.05);
 assert(policia::caso.nivel==1&&!abordagem.fase);passar(.1);assert(missao.etapa==3);
 policia::encerrar(false);entregar();assert(missao.atual==Bloqueio&&contaSuspensa());
 cerr<<"Revista, fuga, prisão, nova tentativa e missão 3 OK"<<endl;

 celular.abrir();assert(!oferta);celular.fechar();
 levar(pontoMac+P{300,0},true);atenderPedido();assert(!pedidoAtivo);
 for(int i=0;i<2;i++){levar(pontoMac,true);atenderPedido();assert(comPedido);entregar();}
 assert(missao.conta==2);missao.limite=elapsed-1;passar(.1);assert(missao.atual==Bloqueio&&!missao.conta);
 antes=carteira::saldo;
 for(int i=0;i<3;i++){levar(pontoMac,true);atenderPedido();assert(comPedido);entregar();}
 assert(carteira::saldo==antes+3*carteira::avulsa&&missao.atual==Breque&&!contaSuspensa());
 cerr<<"Conta suspensa, entregas por fora e missão 4 OK"<<endl;

 for(int i=0;i<3;i++){assert(!blocked(missao.colegas[i],.4));levar(missao.colegas[i]+P{1,1},true);atenderPedido();assert(missao.conta==i+1);}
 assert(missao.etapa==1);
 levar(missao.ato+dir(missao.rumo)*6,true);angle=camAngle=missao.rumo+PI;passar(.1);
 assert(missao.etapa==2);foto("breque");
 levar(missao.ato+dir(missao.rumo)*60,true);passar(9);assert(missao.atual==Breque&&missao.etapa==1&&missao.conta==3);
 levar(missao.ato+dir(missao.rumo)*6,true);passar(61);
 assert(missao.etapa==3&&policia::caso.nivel>=2);
 policia::encerrar(false);assert(missao.atual==Livre&&carteira::minima==carteira::minimaDepois);
 cerr<<"Breque, abandono do ponto, dispersão e final coletivo OK"<<endl;

 // Compra, volta com a moto própria e veículo roubado na revista.
 carteira::saldo=carteira::precoMoto-1;levar(pos,false);assert(!comprarMoto());
 carteira::saldo=carteira::precoMoto+500;assert(comprarMoto()&&carteira::saldo==500&&!comprarMoto());
 iniciarEntregador();assert(estiloMontaria.tipo==MontariaEletrica&&!estiloMontaria.roubada);
 estiloMontaria.roubada=true;iniciarAbordagem(pos+P{3,0},-1,true);abordagem.fase=Revista;abordagem.parou=pos;abordagem.tempo=.01;abordagem.agente=pos+P{1.2,0};
 passar(.05);assert(!abordagem.fase&&!estiloMontaria.roubada&&carteira::saldo==500-carteira::multa);
 // Diária, dívida limitada, espera do devedor e lanche.
 antes=carteira::saldo;elapsed=(carteira::diarias+1)*carteira::diaDoJogo+1;carteira::atualizar();
 assert(carteira::saldo==antes-carteira::diaria);
 for(int i=0;i<20;i++)carteira::debitar(carteira::diaria);
 assert(carteira::saldo==-carteira::dividaMaxima);
 carteira::proximaOferta=elapsed+40;prepararOferta();assert(!oferta);
 elapsed+=41;prepararOferta();assert(oferta&&clienteOferta);
 carteira::saldo=1000;myHP=30;assert(carteira::lanchar()&&myHP==80&&carteira::saldo==200&&!carteira::lanchar());
 // Dupla: dois clientes, um pagamento.
 carteira::minima=carteira::minimaAntes;bool achou=false;
 for(int i=0;i<200&&!achou;i++){prepararOferta();achou=oferta&&carteira::oferecido.paradas==2;}
 assert(achou&&carteira::oferecido.valor==950);
 atenderPedido();retirar();antes=carteira::saldo;feitasDupla=entregas;entregar();
 assert(entregas==feitasDupla+2&&carteira::saldo>=antes+950);carteira::minima=carteira::minimaDepois;
 cerr<<"Moto própria, entrega dupla, veículo roubado, diária, dívida e lanche OK"<<endl;

 // Salvar e continuar no mesmo ponto. Texto inválido não muda nada.
 carteira::saldo=200;passar(.1);string dados=partida::exportar();assert(dados.rfind("GRB 1 ",0)==0);
 P ponto=pos;double hora=elapsed;int feitas=entregas;
 novaPartida();assert(carteira::saldo==0);
 for(const char *ruim:{"","GRB 2 1","GRB 1 1 1 0 600 0 0 nan 1 1 1 100","GRB 1 1 1 0 700 0 0 5 700 4300 1 100","lixo"})assert(!partida::restaurar(ruim));
 assert(partida::restaurar(dados));
 assert((pos-ponto).len()<7.1&&abs(elapsed-hora)<.01&&entregas==feitas&&carteira::saldo==200&&carteira::moto&&carteira::minima==carteira::minimaDepois&&missao.atual==Livre&&myHP==80);
 policia::definirEstrelas(1);assert(partida::exportar().empty());
 // Ponto salvo dentro de um prédio volta à orla.
 novaPartida();assert(partida::restaurar("GRB 1 3 500 0 600 0 1 50.0 780.0 4200.0 1 90"));assert(!blocked(pos,.4)&&carteira::saldo==500);
 // Sem abordagem aleatória antes da quarta missão. Depois, a ronda aborda quem trabalha.
 novaPartida();missao.atual=Livre;desdeUltima=intervalo+1;
 int abordou=0;
 for(int i=0;i<24000&&!abordou;i++){update(.05,0,0,false,false);abordou=abordagem.fase;}
 cerr<<"Abordagem de rotina após "<<int(elapsed)<<" s parado na orla: "<<abordou<<endl;
 novaPartida();desdeUltima=intervalo+1;assert(!abordagem.fase);
 cerr<<"Operação Verão OK"<<endl;
}
