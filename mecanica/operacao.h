// Operação Verão: abordagens sem crime e as cinco missões da história.
void fecharCelular();
namespace operacao {
mt19937 dados(1906);
double acaso(double a,double b){return uniform_real_distribution<double>(a,b)(dados);}
enum Fase{Nenhuma,Ordem,Revista,Saida};
struct Abordagem{
 Fase fase=Nenhuma;
 double tempo=0,rumo=0,passo=0,ritmo=0,caminho=0;
 P origem,agente,parou;
 bool roteiro=false;
} abordagem;
constexpr double tempoParar=7,tempoRevista=15,intervalo=300;
double desdeUltima=0,proximoSorteio=0;
enum {PrimeiroDia,Mocambinho,Documento,Bloqueio,Breque,Livre};
const char *nomes[]={"PRIMEIRO DIA","MOCAMBINHO, O FILME","DOCUMENTO","CONTA BLOQUEADA","BREQUE"};
struct Missao{
 int atual=PrimeiroDia,etapa=0,conta=0;
 double limite=0,fora=0;
 P partida;
 array<P,3> colegas{};
 P ato;double rumo=0;
} missao;

bool orlaTuristica(){
 for(const char *b:{"Gonzaga","Boqueirão","Embaré","Aparecida","Ponta da Praia","José Menino","Pompéia","Pompeia"})
  if(area==b)return true;
 return false;
}
// Um sorteio por segundo quando a ronda passa perto. A orla é mais vigiada.
double chance(){
 double c=orlaTuristica()?.22:.05;
 return c*(1+.6*cidade::tempo(elapsed).noite);
}
bool podeAbordar(){
 return !online()&&emServico()&&!interior&&!emCena()&&!porta.tempo&&!observing&&!leito(pos)&&pe.agua<.05
  &&myHP&&!policia::caso.nivel&&!abordagem.fase;
}
void iniciarAbordagem(P origem,int ronda,bool roteiro){
 abordagem={};abordagem.fase=Ordem;abordagem.tempo=tempoParar;
 abordagem.origem=abordagem.agente=origem;abordagem.rumo=(pos-origem).angle();abordagem.roteiro=roteiro;
 ajustes::rondaParada=ronda;desdeUltima=0;
 fecharCelular();
}
void encerrarAbordagem(){abordagem={};ajustes::rondaParada=-1;}
void fugir(){
 auto a=abordagem;bool aPe=a.roteiro||(a.agente-a.origem).len()>3;
 encerrarAbordagem();
 policia::definirEstrelas(1);
 if(aPe)policia::tomarViatura(0,a.agente,a.rumo);
 tell("Fuga da abordagem");
}
bool ficarProximo(){
 // Procura um ponto livre e visível para a dupla a pé da missão.
 for(double d:{13.,16.,10.,20.})for(int i=0;i<12;i++){
  P q=pos+dir(angle+(i%2?-1:1)*(i/2)*.5)*d;
  if(blocked(q,.4)||leito(q)||!livreDeCarros(q)||!policia::livre(q,pos))continue;
  iniciarAbordagem(q,-1,true);return true;
 }
 return false;
}
void andar(P alvo,double folga,double dt){
 auto &a=abordagem;P d=alvo-a.agente;double falta=d.len()-folga,anda=clamp(falta,0.,3.4*dt);
 a.ritmo=anda>1e-4?.6:0;
 if(anda>1e-4){a.agente=a.agente+d*(anda/d.len());a.passo+=anda*2.35;}
 if(d.len()>.05)a.rumo+=clamp(remainder(d.angle()-a.rumo,2*PI),-dt*6,dt*6);
}
void concluirRevista(){
 auto &a=abordagem;
 if(estiloMontaria.roubada&&(pedalando||pertoDaBike())){
  encerrarAbordagem();policia::encerrar(true);
  carteira::anunciar("VEÍCULO ROUBADO","A revista terminou em prisão");return;
 }
 a.fase=Saida;a.tempo=12;ajustes::rondaParada=-1;
 tell("Liberado • Nada encontrado");
}
void atualizarAbordagem(double dt){
 auto &a=abordagem;
 desdeUltima+=dt;
 if(!a.fase){
  if(missao.atual<Bloqueio||missao.atual==Breque||desdeUltima<intervalo||elapsed<proximoSorteio||!podeAbordar())return;
  proximoSorteio=elapsed+1;
  for(auto &t:traffic)if(t.id>=0&&t.paint==tatica::tipo&&(t.p-pos).len()<26&&policia::livre(t.p,pos)){
   if(acaso(0,1)>=chance())return;
   P r=dir(t.a).right();double lado=(pos-t.p).dot(r)>0?1:-1;
   iniciarAbordagem(t.p+r*(lado*1.7),t.id,false);return;
  }
  if(auto o=mapa::viaturaPerto(24)){
   // O posto fixo da operação para mais gente que a ronda.
   if(acaso(0,1)>=min(.5,1.6*chance()))return;
   P r=dir(o->a).right();double lado=(pos-o->p).dot(r)>0?1:-1;
   iniciarAbordagem(o->tipo==mapa::Viatura?o->p+r*(lado*1.7):o->p+dir((pos-o->p).angle())*.7,-1,false);
  }
  return;
 }
 if(policia::caso.nivel||!myHP){encerrarAbordagem();return;}
 if(emCena())return;
 if(a.fase!=Saida&&(interior||driving||aBordo>=0||armed()||leito(pos)||pe.agua>.05)){fugir();return;}
 a.tempo-=dt;
 if(a.fase==Ordem){
  a.rumo=(pos-a.agente).angle();
  if((pos-a.origem).len()>48||a.tempo<=0){fugir();return;}
  if(abs(speed)<.6){a.fase=Revista;a.tempo=tempoRevista;a.parou=pos;}
 }else if(a.fase==Revista){
  if((pos-a.parou).len()>2.6){fugir();return;}
  andar(pos,1.3,dt);
  // A revista começa quando o agente chega. O limite evita espera sem fim.
  if((pos-a.agente).len()>1.6&&a.caminho<14){a.caminho+=dt;a.tempo+=dt;}
  if(a.tempo<=0)concluirRevista();
 }else{
  andar(a.origem,.2,dt);
  if(a.tempo<=0||(a.origem-a.agente).len()<.3)encerrarAbordagem();
 }
}

P calcadaPerto(P alvo){
 double melhor=1e9;P q=alvo;
 for(auto &c:walks)if(abs(c.first.first-int(alvo.x/64))<3&&abs(c.first.second-int(alvo.y/64))<3)
  for(auto &w:c.second){
   P p=closest(alvo,w.a,w.b);double d=(p-alvo).len();
   if(d<melhor&&!blocked(p,.45)){melhor=d;q=p;}
  }
 return q;
}
void preparar(){
 auto &m=missao;int atual=m.atual;m=Missao{};m.atual=atual;
 if(atual==Mocambinho&&entregas>=2)m.etapa=1;
 if(atual==Breque){
  m.colegas={calcadaPerto({905,4350}),calcadaPerto({560,4236}),calcadaPerto({733,4205})};
  // Lado sul da Praça da Independência, entre o monumento e a Ana Costa.
  m.ato=andradas+P{0,15};m.rumo=PI/2;
 }
}
void reiniciar(){missao={};encerrarAbordagem();desdeUltima=0;proximoSorteio=0;preparar();}
bool contaSuspensa(){return !online()&&missao.atual==Bloqueio;}
void concluir(){
 int feita=missao.atual++;
 preparar();
 switch(feita){
 case PrimeiroDia:carteira::anunciar("MISSÃO CUMPRIDA","Primeira entrega no prazo");break;
 case Mocambinho:myHP=100;carteira::anunciar("MISSÃO CUMPRIDA","A gente nem lembra que o filme começou");break;
 case Documento:carteira::anunciar("CONTA SUSPENSA","O app culpou você pelo atraso",7);break;
 case Bloqueio:carteira::anunciar("CONTA LIBERADA","Sem aviso e sem explicação",6);break;
 case Breque:carteira::minima=carteira::minimaDepois;carteira::anunciar("O BREQUE DEU CERTO","A entrega mínima subiu para R$ 10,00 e a dupla paga o dobro",9);break;
 }
 if(feita==Bloqueio)carteira::proximaOferta=0;
}
void falhar(string motivo){
 int feitos=missao.atual==Breque&&missao.etapa>0;
 preparar();
 // Quem já chamou os colegas volta direto à praça.
 if(feitos){missao.etapa=1;missao.conta=3;}
 carteira::anunciar("MISSÃO FALHOU",motivo+" • Tente de novo");
}
void aoRetirar(bool convite){
 auto &m=missao;
 if(m.atual==Mocambinho&&m.etapa==0&&convite)m.etapa=1;
 if(m.atual==Documento){m.etapa=1;m.partida=pos;}
}
void aoEntregar(bool noPrazo){
 auto &m=missao;
 if(m.atual==PrimeiroDia){
  if(noPrazo)concluir();else falhar("Pedido atrasado");
 }else if(m.atual==Mocambinho&&m.etapa==1){
  m.etapa=2;m.limite=elapsed+60+(pos-cidade::locais[1].porta).len()*.36;
 }else if(m.atual==Documento){
  if(m.etapa==3)concluir();else m.etapa=0;
 }else if(m.atual==Bloqueio&&++m.conta==3)concluir();
}
void aoPerder(const char *motivo){
 encerrarAbordagem();
 if(missao.atual<Livre)falhar(motivo);
}
void aoDespistar(){if(missao.atual==Breque&&missao.etapa==3)concluir();}
// L também fala com os colegas e pega entregas por fora no balcão.
bool conversar(){
 auto &m=missao;
 if(m.atual==Breque&&m.etapa==0&&(pos-m.colegas[m.conta]).len()<4){
  if(abs(speed)>1.5){tell("Pare para conversar");return true;}
  static const char *respostas[]={"Atravessar a rua ou a cidade paga igual. Tô dentro.","Duas entregas e a segunda sai quase de graça? Bora.","Se eu quebrar a perna, quem paga meu aluguel? Te vejo na praça."};
  carteira::anunciar("",respostas[m.conta]);
  if(++m.conta==3)m.etapa=1;
  return true;
 }
 if(!contaSuspensa()||pedidoAtivo)return false;
 if((pos-pontoMac).len()>2.2){tell("Conta suspensa • Procure o MacLixo");return true;}
 if(pedalando){tell("Desça com Enter");return true;}
 auto cliente=sortearDestino(pontoMac,250,450);
 if(!cliente){tell("Sem endereço disponível");return true;}
 pedidoAtivo=comPedido=true;destinoPedido=*cliente;
 carteira::pedido={};carteira::pedido.valor=carteira::avulsa;carteira::pedido.avulso=true;carteira::iniciarPrazo((destinoPedido-pos).len());
 if(!m.limite)m.limite=elapsed+840;
 tell("Entrega por fora • "+carteira::reais(carteira::avulsa)+" sem taxa");
 return true;
}
bool perto(){
 auto &m=missao;
 return (m.atual==Breque&&m.etapa==0&&(pos-m.colegas[m.conta]).len()<4)
  ||(contaSuspensa()&&!pedidoAtivo&&!pedalando&&(pos-pontoMac).len()<2.2);
}
optional<P> alvo(){
 auto &m=missao;
 if(online())return nullopt;
 if(m.atual==Mocambinho&&m.etapa==2)return cidade::locais[1].porta;
 if(m.atual==Bloqueio&&!pedidoAtivo)return pontoMac;
 if(m.atual==Breque&&m.etapa==0)return m.colegas[m.conta];
 if(m.atual==Breque&&m.etapa<3)return m.ato;
 return nullopt;
}
string titulo(){
 return missao.atual<Livre?to_string(missao.atual+1)+"/5  "+nomes[missao.atual]:pedidoAtivo&&comPedido?"ENTREGA":"";
}
string objetivo(){
 auto &m=missao;
 string pedido=!pedidoAtivo?"Aceite um pedido no celular":!comPedido?(carteira::pedido.pronto>elapsed?"Espere o pedido ficar pronto":"Retire o pedido"):"Leve o pacote ao cliente";
 switch(m.atual){
 case PrimeiroDia:return comPedido?"Entregue antes do prazo":pedido;
 case Mocambinho:return m.etapa==2?"Entre no Cine Arte antes da sessão":m.etapa?"Termine a entrega para ir ao cinema":pedido;
 case Documento:return m.etapa==2?"Pare para a revista ou fuja":m.etapa==3?"Entregue o pedido, mesmo atrasado":pedido;
 case Bloqueio:return (pedidoAtivo?"Leve a entrega por fora":"Pegue entregas por fora no MacLixo")+string(" (")+to_string(m.conta)+"/3)";
 case Breque:return m.etapa==0?"Chame os entregadores ("+to_string(m.conta)+"/3)":m.etapa==1?"Vá ao ato na Praça da Independência":
  m.etapa==2?"Fique no ato com o pessoal":"Despiste a polícia";
 }
 return pedido;
}
// Prazo mostrado no painel. Valor negativo significa que não há contagem.
double contagem(){
 auto &m=missao;
 if(m.atual==Breque&&m.etapa==2)return max(0.,m.limite-elapsed);
 if(m.atual==Mocambinho&&m.etapa==2)return max(0.,m.limite-elapsed);
 if(pedidoAtivo&&comPedido)return max(0.,carteira::restante());
 if(pedidoAtivo&&carteira::pedido.pronto>elapsed)return carteira::pedido.pronto-elapsed;
 return -1;
}
void atualizarMissao(double dt){
 auto &m=missao;
 if(emCena()&&!interior)return;
 if(m.atual==Mocambinho&&m.etapa==2){
  if(interior==2){concluir();return;}
  if(elapsed>m.limite)falhar("Você perdeu a sessão");
 }else if(m.atual==Documento){
  if(m.etapa==1&&comPedido&&(pos-m.partida).len()>60&&podeAbordar()&&ficarProximo())m.etapa=2;
  else if(m.etapa==2&&(!abordagem.fase||abordagem.fase==Saida))m.etapa=3;
 }else if(m.atual==Bloqueio){
  if(m.limite&&elapsed>m.limite){pedidoAtivo=comPedido=false;falhar("O dia acabou");}
 }else if(m.atual==Breque){
  P d=pos-m.ato;
  if(m.etapa==1&&d.len()<13&&!driving){m.etapa=2;m.limite=elapsed+60;m.fora=0;carteira::anunciar("BREQUE","Taxa justa já!");}
  else if(m.etapa==2){
   m.fora=d.len()>25?m.fora+dt:0;
   if(m.fora>8){falhar("Você deixou o ato");return;}
   if(elapsed>=m.limite){
    m.etapa=3;policia::definirEstrelas(2);
    carteira::anunciar("A TROPA CHEGOU","Saia da praça e despiste a polícia");
   }
  }else if(m.etapa==3&&!policia::caso.nivel)concluir();
 }
}
void atualizar(double dt){
 if(online())return;
 carteira::atualizar();atualizarAbordagem(dt);atualizarMissao(dt);
}
void desenhar(){
 if(online())return;
 auto &a=abordagem;
 if(a.fase&&campo.visivel(a.agente,2))uniformePM::agente(a.agente,a.rumo,a.passo,a.ritmo);
 auto &m=missao;
 if(m.atual!=Breque||(pos-m.ato).len()>130){
  if(m.atual!=Breque||m.etapa)return;
 }
// Outros aplicativos também param: algumas caixas têm outras cores e nenhuma marca.
 auto corCaixa=[](int i){return i%5==3?0xf0a71c:i%7==4?0x1c8f55:0xec0929;};
 auto colega=[&](P p,double rumo,int i,bool bolsa){
  if(!campo.visivel(p,2))return;
  Postura gesto;
  if(m.etapa==2){
   double onda=18*sin(elapsed*5+i*1.7);
   if(i%4==1)for(int k:{0,1}){gesto.braco[k]=-105+onda*(k?-1:1);gesto.cotovelo[k]=-35;} // palmas
   else{gesto.braco[i%2]=-150+onda;gesto.cotovelo[i%2]=-12;}
  }
  person(p,rumo,0,2+i*3,0,false,&gesto,0,false,-1,false,0,false);
  if(!bolsa)return;
  glPushMatrix();glTranslated(p.x,p.y,basePessoa(p,false,-1));glRotated(rumo*180/PI,0,0,1);
  mochilaCostas(corCaixa(i),corCaixa(i)==0xec0929);glPopMatrix();
 };
 auto bike=[&](P p,double rumo){Ciclista b{};b.p=p;b.f=dir(rumo);desenharBike(b,false,false);};
 if(!m.etapa){
  for(int i=m.conta;i<3;i++){
   P q=m.colegas[i];double olhar=(pos-q).angle();
   colega(q,olhar,i,true);
   // O segundo colega trabalha de moto.
   if(i==1){MotoRua moto;moto.p=q+dir(olhar).right()*1.05;moto.f=dir(olhar+.25);moto.bau=true;desenharMotoCombustao(moto,false,false,0);}
   else bike(q+dir(olhar).right()*.85,olhar+.25);
  }
  return;
 }
 P f=dir(m.rumo),r=f.right(),c=m.ato;
 glPushMatrix();glTranslated(0,0,.11); // piso elevado da praça
 auto solo=[&](P p){return relevo::altura(p)+terreno::alturaSolo(p);};
 // Duas pilhas de caixas, com quatro fileiras cada uma.
 int n=0;
 for(int lado:{-1,1})for(int alto=0;alto<4;alto++)for(int k=0;k<5-alto;k++,n++){
  P p=c+r*(lado*4.3+(k-(4-alto)*.5)*.66)+f*(.05*((n*7)%3-1));
  if(!campo.visivel(p,1))continue;
  glPushMatrix();glTranslated(p.x,p.y,solo(p)+alto*.635-.777);
  glRotated(m.rumo*180/PI+(n%2?180:0)+((n*37)%13-6),0,0,1);glTranslated(.34,0,0);
  caixaEntrega(corCaixa(n),corCaixa(n)==0xec0929);glPopMatrix();
 }
 // Motos estacionadas em volta das caixas. Em metade delas o piloto continua montado.
 const int cores[]={0xc81d25,0x1c4f9c,0x20252c,0xd8d8d2,0xb8241c,0x2b6e48};
 for(int i=0;i<12;i++){
  int lado=i<6?-1:1;double x=(i%6-2.5)*2.15;
  if(abs(x)<.4)continue;
  MotoRua moto;moto.p=c+r*x+f*(lado*(3.4+.25*(i%2)));moto.f=dir(m.rumo+(lado>0?0:PI)+(i%2?.45:-.35));
  moto.cor=cores[i%6];moto.bau=true;moto.look=5+i*4;moto.capacete=i%3?0x1c222b:0xc81d25;
  desenharMotoCombustao(moto,false,i%2==0,0);
  if(i%2)colega(moto.p+moto.f.right()*.95,moto.f.angle(),20+i,false);
 }
 for(int i=0;i<4;i++){
  MotoEletrica e;e.p=c+r*((i%2?1:-1)*6.6)+f*((i/2?1:-1)*1.5);e.f=dir(m.rumo+i*1.3);e.look=30+i*5;desenharMotoEletrica(e,false,i%2==0,0);
 }
 // O pessoal a pé e de bicicleta, em fileiras irregulares dos dois lados.
 for(int i=0;i<26;i++){
  int lado=i%2?1:-1;
  double x=((i/2)%7-3)*1.75+.35*((i*5)%3-1),y=lado*(1.45+(i/14)*4.1+.3*((i*3)%4));
  colega(c+r*x+f*y,m.rumo+(lado>0?0:PI)+.25*((i*7)%5-2),i,i%3!=1);
 }
 for(int i=0;i<8;i++)bike(c+r*((i%4-1.5)*3.1)+f*((i<4?-1:1)*7.6),m.rumo+PI/2+.2*(i%3));
 glPopMatrix();
}
void desenharAlvo(P direita){
 auto q=alvo();
 if(!q||(*q-pos).len()>260)return;
 double chao=relevo::altura(*q)+terreno::alturaSolo(*q);
 color(0xffc414);glBegin(GL_QUADS);
 for(int i=0;i<32;i++){
  P u=dir(i*PI/16),w=dir((i+1)*PI/16);
  for(P p:{u*2,w*2,w*1.8,u*1.8})v(*q+p,relevo::altura(*q+p)+terreno::alturaSolo(*q+p)+.07);
 }
 glEnd();
 double alto=chao+2.5+.15*sin(4*elapsed);
 glBegin(GL_TRIANGLES);v(*q-direita*.55,alto+.6);v(*q+direita*.55,alto+.6);v(*q,alto);glEnd();
}
}
