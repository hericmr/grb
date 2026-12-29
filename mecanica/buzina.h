// Buzinas do jogador, dos motoristas e das motos, a campainha da bicicleta e quem reage a elas.
namespace buzina {
struct Toque{float volume,tom,duracao;};
vector<Toque> fila;       // o que ainda não foi para o alto-falante
bool apertada=false;      // tecla G
atomic<float> jogador{0}; // volume da buzina contínua de quem dirige
float tomJogador=1;
double ultima=-9,ultimaJogador=-9,ultimaMoto=-9;
double tomDe(int cor){
 if(frota::eh(cor))switch(cor-frota::base){case frota::Hilux:return .82;case frota::Kombi:return .9;case frota::Camaro:case frota::Porsche:return .88;case frota::Uno:case frota::Palio:return 1.12;default:return 1.;}
 if(caminhao::eh(cor))return .7;
 return cor==celta::tipo?1.14:cor==gol::tipo?1.06:oficial(cor)?.94:.96+(unsigned(cor)%7)*.02;
}
void tocar(P p,double tom,double duracao,double forca=1){
 double d=(p-pos).len();if(d>75||fila.size()>=4)return;
 double k=1-d/75;fila.push_back({float(.62*forca*k*k),float(tom),float(duracao)});
}
// Pedestres apressam a travessia, saem da frente ou só olham. Motoristas seguem, abrem caminho ou respondem.
void reagir(P p,P f,bool doJogador){
 for(auto &w:people){
  if(w.boarded||w.fallen>0||w.panic>0)continue;
  P d=w.p-p;double m=d.len();if(m>22||m<.1)continue;
  double x=d.dot(f),y=d.dot(f.right());
  if(w.cruzando){if(x>-2)w.pressa=2.4;continue;}
  if(x>0&&x<15&&abs(y)<1.75&&w.susto<=0&&!w.sentado&&w.faixa<0){
   rotina::largar(w);
   // Está no caminho do carro: um passo rápido para o lado mais perto.
   w.esquiva=f.right()*(y<0?-1:1);w.susto=.36;w.pressa=2;continue;
  }
  if(m<13&&w.ouviu<=0&&!w.sentado&&!w.waiting&&w.look%3){
   w.ouviu=6;w.olha=d*(-1/m);w.olhando=1.1;
   if(!w.ficar&&!w.pause&&!w.lider)w.pause=.9;
   if(doJogador&&w.look%7==1){w.gesto=populacao::Reclamar;w.olhando=1.6;if(!w.ficar)w.pause=1.6;}
  }
 }
 if(!doJogador)return;
 for(size_t i=0;i<condutores.size();i++){
  auto &c=condutores[i];if(c.via<0||c.removido||oficial(c.cor))continue;
  P d=c.p-p;double x=d.dot(f),y=d.dot(f.right());
  if(x<2||x>26||abs(y)>3||c.f.dot(f)<.6)continue;
  c.pressa=3;c.cortesia=9;
  if(c.desviando<=0&&viario::comprimento(c.via)-c.s>16&&viario::ladoLivre(c,1.,12))c.ladoAlvo=1.;
  if(c.perfil==motoristas::Agressivo&&c.calado<=0){c.calado=7;tocar(c.p,tomDe(c.cor),.5);}
 }
}
void motorista(int id,P p,P f,int cor,int motivo,int perfil){
 // Nunca vira um coro: há um intervalo mínimo entre duas buzinas da rua.
 if(online()||elapsed-ultima<1.1)return;
 ultima=elapsed;bool nervoso=perfil>=motoristas::Apressado;
 tocar(p,tomDe(cor),nervoso?.75:.22);
 if(!nervoso&&id%2)tocar(p,tomDe(cor),-.2); // duração negativa: toque duplo
 if(motivo==motoristas::Pessoa||motivo==motoristas::Jogador)reagir(p,f,false);
}
// O "bi-bi" de quem passa no corredor.
void moto(P p,P){
 if(online()||elapsed-ultimaMoto<9||elapsed-ultima<1.1)return;
 ultima=ultimaMoto=elapsed;tocar(p,1.42,.1,.7);tocar(p,1.42,-.1,.7);
}
void atualizar(){
 if(elapsed<ultima)ultima=ultimaJogador=ultimaMoto=-9;
 bool podeCarro=apertada&&driving&&!paused&&!showMap&&myHP&&!porta.tempo&&tatica::modo!=2;
 bool eletrica=pedalando&&estiloMontaria.tipo!=0;
 if(apertada&&(podeCarro||(pedalando&&!paused&&!showMap&&myHP))){
  bool bici=pedalando&&!eletrica;
  tomJogador=float(pedalando?1.42:tomDe(modelo));jogador=bici?0.f:.55f;
  if(elapsed-ultimaJogador>(bici?.55:.4)){
   if(bici)efeitos::campainha=.5f;
   ultimaJogador=elapsed;if(!online())reagir(pos,dir(angle),true);
  }
 }else jogador=0;
}
}
