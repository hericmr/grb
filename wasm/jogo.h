// A interface JavaScript fornece controles, mensagens de rede e a apresentação do painel.
#include "../mecanica/celular.h"
bool teclas[128]{};
string painel,saida;
double gasAnalogico=0,volanteAnalogico=0; // toque e controle, de -1 a 1
double relogio=0,proximaRua=0;bool arrastando=false;
void iniciarCena(){
 navegador=true;gpu::iniciar();load();initCanals();prepararAnaCosta();
 sediment=material("leito",true);granite=material("pedra",true);
 windows();prepararGonzaga();loadBuses();loadStreets();iniciarTransito();iniciarBicicletas();iniciarMotos();reset();locate();
}
extern "C" {
EMSCRIPTEN_KEEPALIVE float *camadaSom(int i){
 ambiente::preparar();return ambiente::sons[clamp(i,0,int(ambiente::Total)-1)].data();
}
EMSCRIPTEN_KEEPALIVE float *volumesCidade(){
 static array<float,ambiente::Total> volumes;volumes=ambiente::mix();return volumes.data();
}
// Amostras e volumes dos efeitos. A leitura de passo e batida consome o evento.
EMSCRIPTEN_KEEPALIVE float *amostrasEfeito(int i){
 efeitos::preparar();return efeitos::sons[clamp(i,0,int(efeitos::Total)-1)].data();
}
EMSCRIPTEN_KEEPALIVE float *volumesEfeitos(){
 static float v[efeitos::Total];
 v[0]=efeitos::passo.exchange(0);v[1]=efeitos::batida.exchange(0);v[2]=efeitos::freada;
 if(muted||paused||showMap||!myHP)fill(begin(v),end(v),0.f);
 return v;
}
// Buzina de quem joga (volume, tom), campainha e a fila da rua: quantidade e depois volume, tom e duração.
EMSCRIPTEN_KEEPALIVE float *buzinas(){
 static float v[4+4*3];fill(begin(v),end(v),0.f);
 bool mudo=muted||paused||showMap||!myHP;float sino=efeitos::campainha.exchange(0);
 if(!mudo){
  v[0]=buzina::jogador;v[1]=buzina::tomJogador;v[2]=sino;
  for(auto &t:buzina::fila){int k=int(v[3]);if(k>=4)break;v[4+k*3]=t.volume;v[5+k*3]=t.tom;v[6+k*3]=t.duracao;v[3]++;}
 }
 buzina::fila.clear();return v;
}
EMSCRIPTEN_KEEPALIVE float *somCarro(){
 static float v[2];v[0]=float(somMotor::nota());v[1]=float(somMotor::volume());return v;
}
EMSCRIPTEN_KEEPALIVE const char *comandoDev(const char *linha){
 dev::resultado=dev::executar(linha);return dev::resultado.c_str();
}
// Suavização das bordas: 0, 2 ou 4 amostras. Pode mudar durante o jogo.
EMSCRIPTEN_KEEPALIVE void suavizar(int n){gpu::amostras=n;}
EMSCRIPTEN_KEEPALIVE void perfilGrafico(int n,double memoria){
 qualidade::atual=clamp(n,0,2);qualidade::memoriaMaxima=memoria;
}
EMSCRIPTEN_KEEPALIVE void medirQuadros(int ligar){
 diagnostico::ligado=ligar;diagnostico::quadros=0;setores::verificacoes=0;
 diagnostico::fisica=diagnostico::ia=diagnostico::simulacao=diagnostico::desenho=0;
}
// Médias por quadro desde a última leitura, no formato "nome valor", uma por linha.
EMSCRIPTEN_KEEPALIVE const char *lerDiagnostico(){
 static string texto;ostringstream out;out<<fixed<<setprecision(3);
 using namespace diagnostico;double n=max(1,quadros);
 int simples=0,ativos=0,longe=0,pedestres=0;
 for(auto &c:condutores)if(c.via>=0&&!c.removido){if(c.ritmo.nivel)simples++;else ativos++;}
 if(!online())for(auto &m:motosRua){if((m.p-pos).len()>200)continue;if(m.ritmo.nivel)simples++;else ativos++;}
 for(auto &w:people)if(!w.boarded){if((w.p-pos).len()>nivel::LIMITES[0])longe++;else pedestres++;}
 int ocupados=0;for(auto &g:setores::grades)ocupados+=g.ocupados();
 out<<"fisica "<<diagnostico::fisica/n<<"\nia "<<ia/n<<"\nsimulacao "<<simulacao/n<<"\ndesenho "<<desenho/n
    <<"\ncomparacoes "<<setores::verificacoes/n<<"\nsetores "<<ocupados
    <<"\nveiculos "<<ativos<<"\nveiculosSimples "<<simples<<"\npedestres "<<pedestres<<"\npedestresSimples "<<longe
    <<"\nobjetos "<<gpu::objetos<<"\nchamadas "<<gpu::chamadas<<"\ntriangulos "<<gpu::triangulos
    <<"\nmodelos "<<marcos::carregados()<<"\ntexturas "<<bytesTexturas()/1048576;
 medirQuadros(1);texto=out.str();return texto.c_str();
}
EMSCRIPTEN_KEEPALIVE void efeitosCidade(int vida,int chuva){natureza::aves=natureza::papeis=vida;natureza::chuva=chuva;}
EMSCRIPTEN_KEEPALIVE void economizar(int ligar){economia=ligar;}
// semPlaca: o navegador desenha pelo processador, sem aceleração gráfica.
EMSCRIPTEN_KEEPALIVE int iniciar(int semPlaca=0){
 economia=semPlaca;if(semPlaca)gpu::amostras=0;
#ifdef __EMSCRIPTEN__
 EmscriptenWebGLContextAttributes op;emscripten_webgl_init_context_attributes(&op);
 op.majorVersion=2;op.alpha=false;op.stencil=true;op.antialias=false; // Quem suaviza é wasm/tela.h.
 op.powerPreference=EM_WEBGL_POWER_PREFERENCE_HIGH_PERFORMANCE;
 auto ctx=emscripten_webgl_create_context("#jogo",&op);
 if(ctx<=0||emscripten_webgl_make_context_current(ctx)!=EMSCRIPTEN_RESULT_SUCCESS)return 0;
#endif
 iniciarCena();return glGetError()==GL_NO_ERROR;
}
EMSCRIPTEN_KEEPALIVE int receber(const char* dados){
 istringstream in(dados);string line;
 while(getline(in,line))if(!line.empty()&&!response(line))return 0;
 return 1;
}
EMSCRIPTEN_KEEPALIVE const char* enviar(){
 saida.swap(server.output);server.output.clear();return saida.c_str();
}
EMSCRIPTEN_KEEPALIVE void sessao(){
 fill(begin(teclas),end(teclas),false);buzina::apertada=false;gasAnalogico=volanteAnalogico=0;
 carona=-1;myID=-1;myHP=100;myScore=generation=0;others.clear();traces.clear();impactos.clear();
 people.clear();server.output.clear();paused=showMap=hideHUD=muted=false;
 limparMontarias();
 elapsed=proximaRua=refreshPeople=0;carteira::reiniciar();operacao::reiniciar();weapon=0;roundsLeft=capacity;entregas=0;comPedido=false;celular={};
 iniciarTransito();iniciarBicicletas();iniciarMotos();iniciarEntregador();locate();celular.abrir(true);
}
EMSCRIPTEN_KEEPALIVE const char *salvar(){
 static string dados;
 dados=partida::exportar();return dados.c_str();
}
// Zero quando deu certo. Caso contrário, a linha com problema.
#ifdef __EMSCRIPTEN__
EMSCRIPTEN_KEEPALIVE int ajustarMapa(){return mapa::aplicar(terreno::bloco);}
EMSCRIPTEN_KEEPALIVE int ajustarMonumentos(){
 int linha=mapa::trocarMonumentos(terreno::bloco);
 if(!linha)mapa::sairDeDentro();
 return linha;
}
#endif
EMSCRIPTEN_KEEPALIVE int restaurar(const char *dados){
 if(!partida::restaurar(dados))return 0;
 celular.fechar();return 1;
}
EMSCRIPTEN_KEEPALIVE const char* coordenadas(){
 static string texto;
 texto=marcador.ativo?marcador.texto():"";
 return texto.c_str();
}
EMSCRIPTEN_KEEPALIVE const char* itinerario(){
 static string dados;
 ostringstream out;
 for(auto &l:fleet[selected].parts){
  for(P p:l.path)out<<round(p.x)<<" "<<round(p.y)<<" ";
  out<<"|";
  for(auto &s:l.stops){P p=l.sample(s.at);out<<round(p.x)<<" "<<round(p.y)<<" ";}
  out<<"\n";
 }
 dados=out.str();return dados.c_str();
}
// Traçado e estações do VLT: uma linha por via, "x y x y…", e a última com os nomes e centros.
EMSCRIPTEN_KEEPALIVE const char* tracadoVLT(){
 static string dados;ostringstream out;vlt::iniciar();
 for(auto &l:vlt::vias){for(P p:l.path)out<<round(p.x)<<" "<<round(p.y)<<" ";out<<"\n";}
 for(auto &e:vlt::estacoes)out<<round(e.centro.x)<<" "<<round(e.centro.y)<<" ";
 dados=out.str();return dados.c_str();
}
EMSCRIPTEN_KEEPALIVE const char* trensVLT(){
 static string dados;ostringstream out;
 if(!online())for(auto &t:vlt::trens)out<<round(t.p.x)<<" "<<round(t.p.y)<<" ";
 dados=out.str();return dados.c_str();
}
EMSCRIPTEN_KEEPALIVE void apontar(int x,int y){
 if(celular.aberto)celular.tocar(x,y);
}
EMSCRIPTEN_KEEPALIVE void mirar(double dx,double dy){
 if(myHP&&!emCena()&&!celular.aberto){if(camera::embarcado())camera::girarMouse(dx);else olhar(dx,dy);}
}
EMSCRIPTEN_KEEPALIVE void analogico(double gas,double volante){
 gasAnalogico=clamp(gas,-1.,1.);volanteAnalogico=clamp(volante,-1.,1.);
}
// Alavanca direita do controle, em radianos.
EMSCRIPTEN_KEEPALIVE void girarVista(double x,double y){
 if(!myHP||emCena()||celular.aberto)return;
 if(camera::embarcado())camera::girar(x);
 else{double px=100./(.004*sensibilidade);olhar(x*px,y*px);}
}
// O texto da rota só muda quando muda a versão.
EMSCRIPTEN_KEEPALIVE int versaoRota(){rota::aparar();return rota::pontos.empty()?0:rota::versao;}
EMSCRIPTEN_KEEPALIVE const char *lerRota(){
 static string texto;ostringstream out;out<<rota::cor;
 for(size_t i=rota::indice;i<rota::pontos.size();i++)out<<" "<<round(rota::pontos[i].x)<<" "<<round(rota::pontos[i].y);
 texto=out.str();return texto.c_str();
}
EMSCRIPTEN_KEEPALIVE void orbitar(double dx){
 arrastando=dx!=0;
 if(dx)camera::girar(dx*.009);
}
EMSCRIPTEN_KEEPALIVE void ajustar(int valor){
 definirSensibilidade(valor);
}
EMSCRIPTEN_KEEPALIVE void tecla(int k,int on){
 if(k<0||k>=128)return;
 teclas[k]=on;
 if(k=='g')buzina::apertada=on;
 if(!on||!myHP)return;
 if(interior&&!paused&&k!=13&&k!=27&&k!='v'){if(k=='l'&&interior==1)carteira::lanchar();return;}
 if(carona>=0&&k!=13&&k!=27&&k!='v'&&k!='c')return;
 if(emCena()){
  if(retiradaMac.ativa()&&k==32&&!paused)animarRetirada(retiradaMac.tempo);
  if(k!=27&&k!='v')return;
 }
 if(celular.aberto){
  if(k==9||k==27){celular.fechar();return;}
  if(k=='l'||k==13){celular.acao();return;}
  if(k=='b'){comprarMoto();return;}
  if(k=='m')celular.fechar();
 }
 switch(k){
 case 9:celular.abrir();break;
 case 8:if(!paused&&!showMap&&!emCena()&&!policia::caso.nivel)vlt::visitar();break;
 case '4':alternarSirene();break;
 case '5':case '6':luta::iniciar(k=='6');break;
 case 'l':if(!paused&&!showMap)atenderPedido();break;
 case 7:if(armed()&&!paused&&!showMap&&!celular.aberto)shoot();break;
 case 32:
  if(!paused&&!showMap&&!celular.aberto){
   if(armed()&&!emPrimeira())shoot();else saltar();
  }
  break;
 case 27:if(showMap)showMap=false;else paused=!paused;break;
 case 'm':if(!paused)showMap=!showMap;break;
 case 'b':if(showMap)selected=(selected+2)%fleet.size();break;
 case 'n':if(showMap)selected^=1;break;
 case 'k':experimentarCarro();break;
 case 'v':muted=!muted;tell(muted?"Som desligado":"Som ligado");break;
 case 'h':hideHUD=!hideHUD;break;
 case 'c':alternarCamera();break;
 case '7':if(!paused&&!showMap)chooseGun((weapon+1)%(armas::total+1));break;
 case '0':case '1':case '2':if(!paused&&!showMap)chooseGun(k-'0');break;
 case 'x':if(!paused&&!showMap)reloadGun();break;
 case 13:if(!paused&&!showMap)cidade::interagir();break;
 case 'f':if(!paused&&!showMap&&!pedalando&&aBordo<0&&!driving&&!leito(pos)&&nearestCanal(pos)){weapon=0;observing=!observing;}break;
 case 'r':if(paused){recomecar();paused=showMap=false;locate();}else if(!showMap)reloadGun();break;
 }
}
EMSCRIPTEN_KEEPALIVE int triangulosQuadro(){return gpu::triangulos;}
EMSCRIPTEN_KEEPALIVE const char* quadro(double dt,int w,int h){
 gpu::triangulos=gpu::chamadas=gpu::objetos=0;diagnostico::quadros++;
 dt=clamp(dt,0.,.1);relogio+=dt;
 animarSala(dt);
 traces.erase(remove_if(traces.begin(),traces.end(),[](Trace t){return t.end<tickTime();}),traces.end());
 trigger=myHP&&armed()&&!paused&&!showMap&&(teclas[7]||(!emPrimeira()&&teclas[32]))&&!celular.aberto;
 if(!paused&&!showMap&&myHP){
  double gas=teclas['w']-teclas['s'],steer=teclas['d']-teclas['a'];
  if(!gas)gas=gasAnalogico;
  if(!steer)steer=volanteAnalogico;
  pe.baixo=teclas[17];
  if(gas||steer){observing=false;if(celular.inicial)celular.fechar();}
  for(double t=dt;t>0;t-=.01)update(min(t,.01),gas,steer,teclas[32],teclas[16]);
  if(elapsed>=proximaRua){locate();proximaRua=elapsed+.35;}
 }else if(online()){speed=0;elapsed+=dt;}
 celular.atualizar(dt);
 if(online()&&generation&&tickTime()-lastSent>.045)sendPose();
 if(online()&&celular.inicial)celular.fechar();
 if(!showMap){
  if(arrastando)camera::estado.semMouse=0;
  gpu::tela.comecar(w,h);
  world(w,h,camera::orbita(paused?0:dt,teclas['e']-teclas['q']));gpu::enviar();
  gpu::tela.terminar();
  // Percorrer a cidade inteira custa caro: basta uma vez a cada dois segundos.
  static double proximaLimpeza=0;
  if(relogio>=proximaLimpeza&&(proximaLimpeza=relogio+2,true))for(auto &[key,c]:city)if(c.list&&
   (abs(key.first-int(pos.x/64))>5||abs(key.second-int(pos.y/64))>5)){
   gpu::apagar(c.list);c.list=0;
  }
 }
 P alvo=pedidoAtivo?destinoPedido:oferta.value_or(pos);
 int fala=retiradaMac.ativa()?retiradaMac.fala():-1;
 double offset=fala<0?0:retiradaMac.decorrido()-RetiradaMac::inicio[retiradaMac.cena][fala];
 int linha=linhaAberta();
 ostringstream out;out<<fixed<<setprecision(2);
 out<<pos.x<<" "<<pos.y<<" "<<angle<<" "<<speed<<" "<<driving<<" "<<myHP<<" "<<myScore<<" "
    <<modelo<<" "<<capacity[weapon]<<" "<<elapsed<<" "<<showMap<<" "<<paused<<" "<<hideHUD<<" "
    <<(armed()?weapon:0)<<" "<<roundsLeft[weapon]<<" "<<muted<<" "<<shotSound.exchange(0)<<" "
    <<hitFlash<<" "<<reloadTime<<" "<<fleet[selected].p.x<<" "<<fleet[selected].p.y<<" "<<fleet[selected].number
    <<" "<<fleet[selected].side<<" "<<pedalando<<" "<<emServico()<<" "<<celular.aberto<<" "<<celular.topo()
    <<" "<<pedidoAtivo<<" "<<comPedido<<" "<<entregas<<" "<<alvo.x<<" "<<alvo.y<<" "<<fala<<" "<<offset
    <<" "<<noMac()<<" "<<(vlt::viajando()?"VLT":aBordo>=0?fleet[aBordo].number:"-")<<" "<<(vlt::viajando()?vlt::trens[vlt::escolhido].aberto:aBordo>=0&&fleet[aBordo].wait>0)
    <<" "<<(linha>=0?fleet[linha].number:"-")<<" "<<pertoDaBike()<<" "<<tipoTomadaCarro()<<" "<<observing
    <<" "<<pediuParada<<" "<<online()<<" "<<carona<<" "<<carroParaCarona()<<" "<<retiradaMac.cena<<" "<<marcador.ativo<<" "<<marcador.ponto.x<<" "<<marcador.ponto.y
    <<" "<<marcador.z()<<" "<<marcador.rumo<<" "<<marcador.alto<<" "<<tempoEntrega<<" "<<fala
    <<" "<<int(estiloMontaria.tipo)<<" "<<acaoMontariaPerto()<<" "<<modoViatura();
 auto &busca=policia::caso;
 out<<" "<<(online()?0:busca.nivel)<<" "<<busca.vista<<" "<<ceil(busca.prazo()-busca.semContato)<<" "<<ceil(2-busca.retido)<<" "<<(busca.retido>0)<<" "<<((!online()&&busca.som)||cidade::acidente.sirene());
 out<<" "<<busca.ultimo.x<<" "<<busca.ultimo.y<<" "<<busca.raio()<<" "<<busca.alcance()<<" "<<busca.abertura();
 if(!online())for(auto &t:traffic)if(t.id>=0&&oficial(t.paint))out<<" "<<t.p.x<<" "<<t.p.y<<" 0 0";
 if(!online())for(auto &c:ciclistas)if(c.policial&&!c.queda&&(c.p-pos).len()<220)out<<" "<<c.p.x<<" "<<c.p.y<<" 0 0";
 if(!online())for(auto &d:guarda::duplas)if(d.ativa&&(d.g[0].agente-pos).len()<220)out<<" "<<d.g[0].agente.x<<" "<<d.g[0].agente.y<<" 0 0";
 if(!online())for(auto &u:busca.equipe)if(u.ativa&&u.vida){
  P q=u.origem();out<<" "<<q.x<<" "<<q.y<<" "<<u.rumo()<<" 1";
 }
 string dica=elapsed<until?notice:noMac()&&!interior?"":cidade::dica();
 if(dica.empty())dica=vlt::dica();
 if(dica.empty()&&!driving&&!pedalando&&!observing&&aBordo<0&&carona<0&&!emCena()){
  auto c=nearestCanal(pos);
  if(c&&leito(pos))dica=c->distance(pos)>1.4?"Espaço • Subir na margem":"Nade até a lateral para sair";
  else if(c&&c->distance(pos)<5.3&&!weapon)dica="Espaço • Entrar no canal";
 }
 out<<"\n"<<area<<"\n"<<street<<"\n"<<dica<<"\n";
 // Carteira, missão e abordagem, separados por tabulação.
 if(!online()){
  auto alvoMissao=operacao::alvo();auto &a=operacao::abordagem;auto &c=carteira::cartaz;
  int valor=pedidoAtivo?carteira::pedido.valor:oferta?carteira::oferecido.valor:0;
  out<<carteira::saldo<<"\t"<<operacao::titulo()<<"\t"<<operacao::objetivo()<<"\t"<<operacao::contagem()
   <<"\t"<<(elapsed<c.ate?c.titulo:"")<<"\t"<<(elapsed<c.ate?c.texto:"")<<"\t"<<c.ate-elapsed
   <<"\t"<<bool(alvoMissao)<<"\t"<<alvoMissao.value_or(P{}).x<<"\t"<<alvoMissao.value_or(P{}).y
   <<"\t"<<valor<<"\t"<<(clienteOferta&&oferta?(*clienteOferta-*oferta).len():0)<<"\t"<<carteira::moto
   <<"\t"<<operacao::contaSuspensa()<<"\t"<<bool(oferta)<<"\t"<<int(a.fase)<<"\t"<<min(a.tempo,operacao::tempoRevista)
   <<"\t"<<operacao::perto()<<"\t"<<carteira::oferecido.cobrado<<"\t"<<operacao::missao.atual<<"\t"<<carteira::oferecido.paradas;
 }
 out<<"\n";
 for(auto &tag:tags)if(others.count(tag.id)){
  auto &p=others[tag.id];out<<p.name<<" "<<tag.x<<" "<<tag.y<<" "<<p.hp<<"\n";
 }
 painel=out.str();return painel.c_str();
}
}
extern "C" EMSCRIPTEN_KEEPALIVE int minutoInicial(){return cidade::inicioRelogio;}
#ifndef __EMSCRIPTEN__
#include "teste_gl.h"
#endif
