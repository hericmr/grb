namespace mapa {struct Objeto;const Objeto *viaturaPerto(double raio);}
#include "tipos_veiculo.h"
#include "motoristas.h"
namespace ajustes {
 int ronda=1,transito=16,ritmo=100,visao=60;
 int rondaParada=-1; // condutor da viatura que faz uma abordagem
}
struct Condutor{
 nivel::Ritmo ritmo;
 int via=-1,proxima=-1,perfil=0,cor=0;
 double s=0,v=0,giro=0,alerta=0,parado=0;
 // Aceleração atual, reação ao sair, cortesia com pedestres, pressa depois de uma buzina e silêncio da própria.
 double a=0,reacao=0,cortesia=0,pressa=0,calado=0;
 // Metros para a direita da faixa: serve para contornar um obstáculo e para abrir caminho.
 double lado=0,ladoAlvo=0,guinada=0,desviando=0;P obstaculo{};
 int motivo=0;double lider=60,vLider=0;
 bool removido=false,freio=false;
 P p{},f{},entrada{};
};
namespace viario {double proximoLote=0;bool primeira=true;mt19937 sorteio(1978);}
array<Condutor,38> condutores;
struct Estacionado{P p;double a;int tipo;};
vector<Estacionado> vagas;
// Mantém o estacionamento original e limita os carros deixados durante a partida.
size_t vagasFixas=0;
constexpr size_t limiteExtras=16;
void estacionarCarro(Estacionado carro){
 if(vagas.size()>=vagasFixas+limiteExtras){
  auto distancia=[](const Estacionado &v){P d=v.p-pos;return d.dot(d);};
  auto longe=max_element(vagas.begin()+vagasFixas,vagas.end(),[&](const auto &a,const auto &b){
   return distancia(a)<distancia(b);
  });
  *longe=carro;
 }else vagas.push_back(carro);
}
// Carros que fazem ronda: PM e guarda municipal.
bool oficial(int tipo){return tipo==tatica::tipo||tipo==guarda::tipo;}
int corCarro(int tipo,int padrao){return tipo>=3?tipo:tipo==1?0xffb634:tipo==2?0x24889b:padrao;}
void iniciarTransito(){
 viario::carregar();viario::proximoLote=0;viario::primeira=true;viario::sorteio.seed(1978);
 condutores.fill({});traffic.clear();viario::proximas.clear();
 vagas.clear();
 const int comuns[]={1,2,gol::tipo,celta::tipo};
 auto modeloVaga=[&](size_t n){n%=size(comuns)+frota::quantos();return n<size(comuns)?comuns[n]:frota::enesimo(int(n-size(comuns)));};
 for(int s:{585,651,1080,1368,1660,1970,2280,2530,2810,3040,3300,3650,3990}){
  double a;P p=along(s,a)+P{};
  p=p+dir(a).right()*4.36;
  if(!blocked(p,1.1)&&!blocked(p+dir(a)*2,1)&&!blocked(p-dir(a)*2,1))
   vagas.push_back({p,a,modeloVaga(vagas.size())});
 }
 for(auto &o:mapa::dados.objetos)if(o.tipo==mapa::Viatura||o.tipo==mapa::Carro)
  vagas.push_back({o.p,o.a,o.tipo==mapa::Viatura?tatica::tipo:modeloVaga(vagas.size())});
 vagasFixas=vagas.size();
}
int vagaPerto(){
 double melhor=min(3.6,(pos-park).len());int id=-1;
 for(size_t i=0;i<vagas.size();i++){
  double d=(pos-vagas[i].p).len();if(d<melhor){id=int(i);melhor=d;}
 }
 return id;
}
void trocarCarro(int i){
 auto &v=vagas.at(i);swap(park,v.p);swap(parkAngle,v.a);swap(modelo,v.tipo);
}
void estacionamentos(){
 for(auto &v:vagas){
  bool plantao=v.tipo==tatica::tipo&&any_of(mapa::dados.objetos.begin(),mapa::dados.objetos.end(),[&](const mapa::Objeto &o){return o.tipo==mapa::Viatura&&(o.p-v.p).len()<.5;});
  car(v.p,v.a,corCarro(v.tipo,0xda2922),0,false,nullptr,0,0,plantao?elapsed+v.p.x*.13:-1);
 }
}
bool pertoDaLataria(P p,P q,double a,double raio){
 P d=p-q,f=dir(a);return abs(d.dot(f))<2.25+raio&&abs(d.dot(f.right()))<.97+raio;
}
double distanciaMotoNaFrente(P p,P f);
void registrarMotos();
namespace viario {
P rumo(int id){
 auto r=ruas[id];return dir((nos[r.ate].p-nos[r.de].p).angle());
}
double comprimento(int id){
 auto r=ruas[id];return (nos[r.ate].p-nos[r.de].p).len();
}
// Interpola a linha da faixa antes e depois da esquina.
P amostra(const Condutor &c,double s){
 auto r=ruas[c.via];P f=rumo(c.via);
 P a=nos[r.de].p+f.right()*(r.faixa*.01);
 double l=comprimento(c.via);
 P p=a+f*s+f.right()*c.lado;
 if(s<4)p=p+c.entrada*max(0.,1-s/min(l*.5,4.));
 if(c.proxima>=0&&l-s<4){
  P g=rumo(c.proxima);
  P delta=g.right()*(ruas[c.proxima].faixa*.01)-f.right()*(r.faixa*.01);
  p=p+delta*(.5*max(0.,1-(l-s)/min(l*.5,4.)));
 }
 return p;
}
void escolher(Condutor &c){
 auto &r=ruas[c.via];P f=rumo(c.via);
 c.proxima=-1;double maior=-1e6;
 for(int j:nos[r.ate].saidas){
  if(ruas[j].ate==r.de||fechadas[j])continue;
  double alinhado=f.dot(rumo(j));
  if(alinhado<-.7)continue;
  double peso=alinhado*.85+double(sorteio()%100)/100.;
  if(peso>maior){maior=peso;c.proxima=j;}
 }
}
void atualizarPosicao(Condutor &c){
 double l=comprimento(c.via);
 c.p=amostra(c,c.s);
 P tang=amostra(c,min(l,c.s+.7))-amostra(c,max(0.,c.s-.7));
 c.f=dir(tang.angle());
}
void povoar(){
 atualizarFaixas();
 int x=int(floor(pos.x/128)),y=int(floor(pos.y/128));
 vector<int> candidatos;
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto it=setores.find({i,j});
  if(it!=setores.end())candidatos.insert(candidatos.end(),it->second.begin(),it->second.end());
 }
 if(candidatos.empty())return;
 int tentativas=primeira?110:36;
 int limite=clamp(7+int(candidatos.size()/12),8,16);
 limite=int(ceil(min(limite,ajustes::transito)*qualidade::perfil().veiculos*populacao::transito(pos)));
 bool ronda=ajustes::ronda,rondaGuarda=ajustes::ronda;
 for(auto &c:condutores)if(c.via>=0&&!c.removido){
  --limite;if(c.cor==tatica::tipo)ronda=false;if(c.cor==guarda::tipo)rondaGuarda=false;
 }
 for(auto &c:condutores){
  if(limite<=0||tentativas<=0)break;
  if(c.via>=0&&!c.removido)continue;
  while(tentativas-->0){
   Condutor novo;
   novo.via=candidatos[sorteio()%candidatos.size()];
   if(fechadas[novo.via])continue;
   double l=comprimento(novo.via);
   novo.s=3+(l-6)*(sorteio()%1000)*.001;
   escolher(novo);
   if(novo.proxima<0)continue;
   atualizarPosicao(novo);
   P d=novo.p-pos;
   if(d.len()<(primeira?18:98)||d.len()>147||d.dot(novo.f)>65)continue;
   bool livre=true;
   for(auto &outro:condutores)if(outro.via>=0&&!outro.removido&&(outro.p-novo.p).len()<17)livre=false;
   if(livre&&tocaOnibus(novo.p,4))livre=false;
   auto junto=[&](auto &o){return (novo.p-o.p).len()<6;};
   if(livre&&(setores::algum(setores::Vagas,vagas,novo.p,6,junto)||setores::algum(setores::Pessoas,people,novo.p,6,junto)))livre=false;
   if(!livre||blocked(novo.p,1.)||blocked(novo.p+novo.f*3,1.))continue;
   novo.perfil=populacao::motorista(novo.p,sorteio);novo.cor=populacao::veiculo(novo.p,sorteio);
   if(ronda&&(!primeira||d.len()<78)){
    novo.cor=tatica::tipo;novo.perfil=motoristas::Normal;ronda=false;
   }else if(rondaGuarda&&limite>1){
    novo.cor=guarda::tipo;novo.perfil=motoristas::Normal;rondaGuarda=false;
   }
   novo.v=ruas[novo.via].ritmo*.55;
   c=novo;--limite;break;
  }
 }
 primeira=false;
}
// Distância até a linha da travessia, ou um valor negativo quando ela não corta o caminho.
double ateFaixa(const Faixa &s,P p,P f){
 P d=s.meio()-p,l=s.b-s.a;
 double det=f.dot(l.right());
 if(abs(det)<.45*l.len())return -1;
 double x=d.dot(l.right())/det;
 return abs(d.dot(f.right())/det)>.5?-1:x;
}
// Com v, quem já não consegue parar antes da linha termina de passar.
double limiteSinal(P p,P f,double v=0){
 double livre=60;
 for(int id:proximas){
  auto &s=faixas[id];if(!s.sinal||s.fase()<21)continue;
  double x=ateFaixa(s,p,f);
  if(x<2.4||x>44)continue;
  if(s.fase()<24&&x<10)continue;
  if(s.fase()<25.2&&v*v>9*max(0.,x-4.5))continue;
  livre=min(livre,x-4.5);
 }
 return livre;
}
// Quem está na faixa ou parado na beira dela.
struct Pedestre{int faixa;bool cruzando;};
vector<Pedestre> travessias;
vector<Sirene> sirenes;
double limiteTravessia(const Condutor &c){
 double livre=60;
 for(auto &t:travessias){
  auto &s=faixas[t.faixa];
  if(!t.cruzando&&(s.sinal||c.cortesia>=motoristas::jeito(c.perfil).espera))continue;
  double x=ateFaixa(s,c.p,c.f);
  if(x<2.4||x>32||c.v*c.v>2*(t.cruzando?6.:motoristas::FREIO_SUAVE)*max(0.,x-4.5))continue;
  livre=min(livre,x-4.5);
 }
 return livre;
}
// Cabe um carro com esse deslocamento lateral pelos próximos metros?
bool ladoLivre(const Condutor &c,double desloca,double metros,P ignorar={1e9,1e9}){
 for(double k=0;k<=metros;k+=2.5){
  P q=c.p+c.f*k+c.f.right()*desloca;
  if(blocked(q,1.))return false;
  if(setores::algum(setores::Vagas,vagas,q,3.6,[&](auto &v){return (v.p-ignorar).len()>.5&&pertoDaLataria(q,v.p,v.a,.95);}))return false;
 }
 return true;
}
// Ninguém vindo pela faixa que o desvio invade.
bool contramaoLivre(const Condutor &c,double desloca,double metros){
 P q=c.p+c.f.right()*desloca;bool livre=true;
 auto ver=[&](P p,P f,double v){
  P d=p-q;double x=d.dot(c.f);
  if(x>-4&&x<metros+max(0.,-f.dot(c.f))*v*3&&abs(d.dot(c.f.right()))<2.3)livre=false;
 };
 setores::perto(setores::Condutores,condutores,q,metros+32,[&](auto &b){if(&b!=&c&&b.via>=0&&!b.removido)ver(b.p,b.f,b.v);});
 setores::perto(setores::Frota,fleet,q,metros+32,[&](auto &b){P f=dir(b.a);ver(b.p-f*4,f,b.velocity);ver(b.p+f*4,f,b.velocity);});
 ver(pos,dir(angle),driving?abs(speed):0.);
 return livre&&distanciaMotoNaFrente(q,c.f)>metros;
}
// Alguém largou o carro na faixa: escolhe o lado com menos volta e segue quando der.
void contornar(Condutor &c,P obstaculo,double sobra){
 P d=obstaculo-c.p;double x=d.dot(c.f),y=d.dot(c.f.right());
 if(c.desviando>0||c.s<4||sobra<x+13||x>22)return;
 double esquerda=y-2.3,direita=y+2.3;
 if(abs(direita)<abs(esquerda))swap(esquerda,direita);
 for(double k:{esquerda,direita})if(abs(k)<3.4&&ladoLivre(c,k,x+8,obstaculo)&&contramaoLivre(c,k,x+14)){
  c.ladoAlvo=c.lado+k;c.obstaculo=obstaculo;c.desviando=14;return;
 }
}
// Metros até encostar na lataria de b, contando bico e traseira. 60 se ela não está no corredor de c.
double ateLataria(const Condutor &c,const Condutor &b){
 double perto=60;
 for(double k:{-2.1,-1.,0.,1.,2.1}){P d=b.p+b.f*k-c.p;double x=d.dot(c.f);if(x>.5&&abs(d.dot(c.f.right()))<1.9)perto=min(perto,x-2.8);}
 return perto;
}
// A lataria de b já está dentro do corredor por onde c vai passar?
bool invade(const Condutor &b,const Condutor &c){
 for(double k:{-2.1,0.,2.1}){P d=b.p+b.f*k-c.p;double x=d.dot(c.f);if(x>1.&&x<24&&abs(d.dot(c.f.right()))<1.85)return true;}
 return false;
}
// Quanto c ainda pode andar sem pôr o bico no corredor de b.
double ateCorredor(const Condutor &c,const Condutor &b){
 P r=b.f.right();double lado=(c.p-b.p).dot(r),k=c.f.dot(r);
 if(lado*k>=0||abs(k)<.2)return 60; // paralelo ou se afastando
 return (abs(lado)-2.4*abs(k)-abs(c.f.dot(b.f))-1.3)/abs(k);
}
// Quem passa primeiro no cruzamento. A resposta é sempre oposta à do outro motorista.
bool outroPrimeiro(const Condutor &c,const Condutor &b,double sobra,double outro,size_t i,size_t j){
 if(b.parado>2.5&&c.parado>2.5)return b.parado!=c.parado?b.parado>c.parado:j<i;
 // Quem já pôs o bico no caminho do outro termina de passar.
 bool dele0=invade(b,c),meu0=invade(c,b);if(dele0!=meu0)return dele0;
 if((outro<3)!=(sobra<3))return outro<3;
 double tc=sobra/max(c.v,2.5)-(c.perfil==motoristas::Agressivo?.7:0),tb=outro/max(b.v,2.5)-(b.perfil==motoristas::Agressivo?.7:0);
 if(abs(tb-tc)>2.2)return tb<tc;
 // Avenida antes de rua. Entre iguais, passa quem vem da direita.
 int via=ruas[b.via].ritmo-ruas[c.via].ritmo;
 if(abs(via)>=2)return via>0;
 P d=b.p-c.p;bool dele=d.dot(c.f.right())>0,minha=d.dot(b.f.right())<0;
 if(dele!=minha)return dele;
 return tb!=tc?tb<tc:j<i;
}
void dirigir(double dt,const vector<P> &alvos){
 using namespace motoristas;
 if(elapsed>=proximoLote){povoar();proximoLote=elapsed+.5;}
 setores::atualizar(setores::Condutores,condutores);
 setores::atualizar(setores::Vagas,vagas);setores::atualizar(setores::Frota,fleet);
 setores::atualizar(setores::Pessoas,people);registrarMotos();
 travessias.clear();sirenes.clear();juntarSirenes(sirenes);
 for(auto &w:people)if(w.faixa>=0&&!w.boarded&&w.fallen<=0)travessias.push_back({w.faixa,w.cruzando});
 for(size_t i=0;i<condutores.size();i++){
  auto &c=condutores[i];
  if(c.via<0||c.removido)continue;
  double longe=(c.p-pos).len();
  if(longe>172){c.via=-1;continue;}
  auto &r=ruas[c.via];double sobra=comprimento(c.via)-c.s;
  const Jeito &eu=jeito(c.perfil);
  double livre=c.ritmo.livre;
  if(c.ritmo.olhar(longe,dt,i)||!nivel::espacar){
  livre=60;c.motivo=Livre;c.lider=60;c.vLider=0;
  auto limitar=[&](double x,int motivo){if(x<livre){livre=x;c.motivo=motivo;}};
  auto detectar=[&](P q,double folga,double largura,int motivo){
   P d=q-c.p;double x=d.dot(c.f);
   if(x>0&&x<45&&abs(d.dot(c.f.right()))<largura)limitar(x-folga,motivo);
  };
  // Parado na faixa e sem motorista. Fica longe o bastante para conseguir sair de lado.
  auto largado=[&](P q,double largura){
   P d=q-c.p;double x=d.dot(c.f);
   if(x<=0||x>=45||abs(d.dot(c.f.right()))>=largura)return;
   if(c.desviando>0&&(q-c.obstaculo).len()<1)return;
   if(longe<100)contornar(c,q,sobra);
   if(c.desviando<=0)limitar(x-(sobra>x+13?9.5:5.2),Obstaculo);
  };
  limitar(limiteSinal(c.p,c.f,c.v),Sinal);
  limitar(limiteTravessia(c),Travessia);
  for(size_t k=0;k<alvos.size();k++){
   if(k==1&&!driving)largado(alvos[k],2.05);
   else detectar(alvos[k],5.2,2.05,k?Obstaculo:Jogador);
  }
  constexpr double visao=setores::RAIO_DETECCAO_CARRO;
  setores::adiante(setores::Vagas,vagas,c.p,c.f,visao,2.1,[&](auto &v){largado(v.p,2.02);});
  setores::adiante(setores::Frota,fleet,c.p,c.f,visao,2.4,[&](auto &b){detectar(b.p,8.6,2.35,Fila);});
  // O corredor é mais largo que a faixa porque também conta onde a pessoa vai estar quando o carro chegar.
  setores::adiante(setores::Pessoas,people,c.p,c.f,visao+3,8.,[&](auto &w){
   if(w.boarded||w.fallen)return;
   detectar(w.p,3.7,1.48,Pessoa);
   if(w.pause||w.waiting)return;
   double chega=clamp((w.p-c.p).dot(c.f)/max(c.v,4.),.5,w.cruzando||w.panic>0?1.8:.9);
   detectar(w.p+w.f*(chega*(w.cruzando?2.1:w.panic>0?4.9:w.pace)),3.7,1.45,Pessoa);
  });
  limitar(distanciaMotoNaFrente(c.p,c.f),Fila);
  setores::perto(setores::Condutores,condutores,c.p,visao,[&](auto &b){
   size_t j=size_t(&b-condutores.data());if(j==i||b.removido||b.via<0)return;
   P d=b.p-c.p;
   if(d.dot(d)>visao*visao)return;
   if(c.f.dot(b.f)>.6){
    double x=d.dot(c.f);
    if(x>0&&abs(d.dot(c.f.right()))<1.95){
     limitar(x-eu.folga,Fila);
     if(x-eu.folga<c.lider){c.lider=x-eu.folga;c.vLider=b.v;}
    }else if(b.via!=c.via&&(x>.3||(x>-.3&&i>j))&&c.parado<6){
     // Duas ruas que se juntam: quem está atrás espera a traseira do outro sair da frente.
     limitar(ateLataria(c,b),Fila);
    }
   }else if(c.f.dot(b.f)>-.65){
    double outro=comprimento(b.via)-b.s;
    if(r.ate==ruas[b.via].ate&&outro<19&&sobra<22){
     if(outroPrimeiro(c,b,sobra,outro,i,j))limitar(min(sobra-5.,ateCorredor(c,b)),Cruzamento);
     else if(c.parado<6)limitar(ateLataria(c,b),Cruzamento);
    }else{
     // O outro já cruzou a frente ou está esperando de lado. Evita
     // que os dois motoristas se deem passagem para sempre.
     double x=d.dot(c.f),y=abs(d.dot(c.f.right()));
     if(x<1.8&&y>1.95)return;
     if(b.parado>1.5&&c.parado>1.5){
      double frente=-d.dot(b.f);
      if(frente>x+.1||(abs(frente-x)<=.1&&i<j))return;
     }
     detectar(b.p,4.4,c.parado>10?2.:2.8,Cruzamento);
     if(c.parado<3)for(double k:{-2.,2.})detectar(b.p+b.f*k,2.9,1.9,Cruzamento);
    }
   }
  });
  c.ritmo.livre=livre;
  }
  c.pressa=max(0.,c.pressa-dt);c.calado=max(0.,c.calado-dt);
  c.desviando=max(0.,c.desviando-dt);
  double alvo=r.ritmo*eu.ritmo*ajustes::ritmo/100;
  if(oficial(c.cor))alvo=min(alvo,9.);
  if(c.pressa>0)alvo*=1.2;
  if(c.alerta>0){
   c.alerta=max(0.,c.alerta-dt);
   // Uns hesitam ao ouvir o disparo. Outros tentam sair dali logo.
   alvo=c.perfil==Cauteloso&&c.alerta>2.6?0:alvo*1.35;
  }
  // Abre para a sirene que vem atrás e segura para a que vem de frente.
  bool cede=false;
  if(!oficial(c.cor))for(auto &s:sirenes){
   P d=c.p-s.p;double m=d.len();
   if(m>55||d.dot(s.f)<0||abs(d.dot(s.f.right()))>9)continue;
   cede=true;alvo*=c.f.dot(s.f)>0?.4:.65;
   if(c.desviando<=0&&c.ladoAlvo<=0&&c.f.dot(s.f)>.5&&sobra>16&&ladoLivre(c,1.1,14))c.ladoAlvo=1.1;
   break;
  }
  if(c.desviando>0){
   alvo=min(alvo,5.5);
   if((c.obstaculo-c.p).dot(c.f)<-5.5||(c.obstaculo-c.p).len()>32)c.desviando=0;
  }else if(!cede&&c.pressa<=0)c.ladoAlvo=0;
  if(sobra<12)c.ladoAlvo=0;
  alvo=min(alvo,16.);
  if(c.proxima<0){if(sobra-.5<livre){livre=sobra-.5;c.motivo=Livre;}}
  else if(sobra<15&&c.f.dot(rumo(c.proxima))<.85)alvo=min(alvo,4.5+sobra*.32);
  // Distância de segurança que cresce com a velocidade.
  if(c.lider<45)alvo=min(alvo,max(0.,c.vLider+(c.lider-eu.segundos*c.v)*.7));
  c.lider=max(0.,c.lider+(c.vLider-c.v)*dt);
  alvo=min(alvo,sqrt(max(0.,livre*2*FREIO_SUAVE)));
  if(int(i)==ajustes::rondaParada)alvo=0;
  // Ninguém arranca no mesmo instante em que o caminho abre.
  if(c.v<.2&&alvo>.8){
   c.reacao+=dt;
   if(c.reacao<eu.demora&&c.pressa<=0&&c.alerta<=0)alvo=0;
  }else c.reacao=c.v<.2?max(0.,c.reacao-dt):0;
  double quer=clamp((alvo-c.v)/.3,-FREIO_SUAVE*1.6,eu.acelera);
  double preciso=c.v*c.v/(2*max(livre,.05));
  if(preciso>FREIO_SUAVE*1.15&&alvo<c.v)c.a=-min(FREIO_FORTE,preciso*1.15); // emergência: pisa de uma vez
  else c.a+=clamp(quer-c.a,-dt*16,dt*(c.a<0?16:5));
  c.freio=c.a<-.9||(c.v<.4&&alvo<.6);
  c.v=max(0.,c.v+c.a*dt);
  if(c.v==0&&c.a<0)c.a=0;
  double passo=min(c.v*dt,max(0.,livre));
  if(passo<c.v*dt){c.v=0;c.a=0;}
  c.parado=c.v<.3?c.parado+dt:0;
  c.cortesia=c.motivo==Travessia&&c.v<.5?c.cortesia+dt:max(0.,c.cortesia-dt*.25);
  if(c.parado>14&&!campo.dentro(c.p,92)){c.via=-1;continue;}
  // Buzina só quem tem do que reclamar. No vermelho e na faixa, espera calado.
  if(c.calado<=0&&c.parado>eu.paciencia&&longe<70&&!oficial(c.cor)&&
     (c.motivo==Jogador||c.motivo==Pessoa||c.motivo==Obstaculo||(c.motivo==Fila&&c.parado>eu.paciencia*2.5&&limiteSinal(c.p,c.f)>40))){
   buzina::motorista(int(i),c.p,c.f,c.cor,c.motivo,c.perfil);
   c.calado=5+double(sorteio()%80)*.1;
  }
  c.ritmo.livre-=passo;
  double antes=c.lado;
  c.lado+=clamp(c.ladoAlvo-c.lado,-passo*.5,passo*.5);
  if(passo>1e-6)c.guinada+=(atan((c.lado-antes)/passo)-c.guinada)*(1-exp(-passo*1.4));
  c.s+=passo;c.giro=fmod(c.giro+passo*158,360.);
  while(c.s>=comprimento(c.via)&&c.proxima>=0){
   c.s-=comprimento(c.via);
   P a=rumo(c.via).right(),b=rumo(c.proxima).right();
   c.entrada=(a*(ruas[c.via].faixa*.01)-b*(ruas[c.proxima].faixa*.01))*.5+(a-b)*c.lado;
   c.via=c.proxima;escolher(c);
  }
  atualizarPosicao(c);
  if(c.proxima<0&&!campo.dentro(c.p,90)){c.via=-1;continue;}
  int seta=0;
  if(c.desviando>0)seta=c.ladoAlvo<c.lado-.2?-1:c.ladoAlvo>c.lado+.2?1:0;
  if(c.proxima>=0&&comprimento(c.via)-c.s<13){
   double lado=rumo(c.via).right().dot(rumo(c.proxima));
   if(abs(lado)>.45)seta=lado>0?1:-1;
  }
  traffic.push_back({c.p,c.f.angle()+c.guinada,c.cor,c.v,int(i),c.freio,c.giro,seta});
 }
}
}
void alertarCondutores(P origem){
 for(auto &c:condutores)if(c.via>=0&&!c.removido&&!oficial(c.cor)&&(c.p-origem).len()<45)c.alerta=3.5;
}
void moverTransito(double dt,const vector<P>& alvos,bool simular){
 traffic.clear();
 if(simular){viario::dirigir(dt,alvos);setores::atualizar(setores::Transito,traffic);return;}
 // As salas usam o mesmo relógio e os mesmos oito veículos em todos os clientes.
 for(size_t i=0;i<condutores.size();i+=5){
  double a,s=fmod(830+i*dist.back()/condutores.size()+max(0.,tempoTransito)*11,dist.back());
  P p=along(s,a);p=p-dir(a).right()*2.45;
  if((p-pos).len()<160)traffic.push_back({p,a,populacao::tintas[(i/5)%8],11,int(i),false,fmod(s*158,360.)});
 }
 setores::atualizar(setores::Transito,traffic);
}
// O jogador precisa alcançar a lateral de um carro quase parado.
int carroOcupado(){
 if(driving||online())return -1;
 int alvo=-1;
 double melhor=min(3.,(pos-park).len());
 int vaga=vagaPerto();
 if(vaga>=0)melhor=(vagas[vaga].p-pos).len();
 for(size_t i=0;i<traffic.size();++i){
  auto &t=traffic[i];if(t.id<0&&t.paint!=tatica::tipo)continue;P d=pos-t.p;
  if(abs(t.v)<=2&&abs(d.dot(dir(t.a)))<1.65&&d.len()<melhor){
   melhor=d.len();alvo=int(i);
  }
 }
 return alvo;
}
int tipoTomadaCarro(){
 int i=carroOcupado();
 return i<0?0:oficial(traffic[i].paint)?2:1;
}
bool livreDeCarros(P q){
 if(pertoDaLataria(q,driving?pos:park,driving?angle:parkAngle,.36))return false;
 auto encosta=[&](auto &v){return pertoDaLataria(q,v.p,v.a,.36);};
 return !setores::algum(setores::Vagas,vagas,q,3.2,encosta)&&!setores::algum(setores::Transito,traffic,q,3.2,encosta);
}
