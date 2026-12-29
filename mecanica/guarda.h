// Guarda municipal e pessoas em situação de rua, só no modo solo.
// A dupla de azul faz ronda a pé e expulsa quem dorme na calçada. As pessoas
// recolhem o que sobrou, vão para mais adiante e depois voltam: nada se resolve.
// Quem mora na rua corre do perigo e não pode ser ferido pelo jogador.
namespace guarda {
enum Situacao {Paz,Abordado,Recolhendo,Saindo,Longe,Voltando,Fugindo};
struct Ponto{
 P casa,refugio,frente,p;
 int n=1;unsigned semente=0;
 int estado=Paz;double t=0,descanso=0;
 bool semCoberta=false; // a guarda levou os cobertores
 double rumo=0,passo=0;
 P desvio[3]{};
 P vaga(int k)const{return frente.right()*((k-(n-1)*.5)*1.25);}
 P pessoa(int k)const{return p+vaga(k)+desvio[k];}
 bool andando()const{return estado==Saindo||estado==Voltando||estado==Fugindo;}
 bool cao()const{return semente%3==0;}
};
struct Dupla{
 bool ativa=false;policia::Unidade g[2];
 enum Tarefa {Ronda,Indo,Abordagem} tarefa=Ronda;
 int ponto=-1,fala=0;double t=0,preso=0,filmando=0,carga=0;
 Walker guia{}; // caminha pela calçada na frente da dupla
};
deque<Ponto> pontos; // novos setores não mexem nas referências
set<pair<int,int>> setores;
array<Dupla,2> duplas;
double proxima=0,proximoSetor=0;
mt19937 sorteio(4021);
double acaso(double a,double b){return uniform_real_distribution<double>(a,b)(sorteio);}
void limpar(){duplas={};proxima=0;for(auto &p:pontos){p.estado=Paz;p.p=p.casa;p.t=p.descanso=0;p.semCoberta=false;fill(begin(p.desvio),end(p.desvio),P{});}}

bool chao(P q,double r=.3){return !blocked(q,r)&&!leito(q);}
bool caminho(P a,P b){
 int n=int((b-a).len())+1;
 for(int i=1;i<=n;i++)if(!chao(a+(b-a)*(double(i)/n)))return false;
 return true;
}
// Um lugar encostado na parede por setor de 128 m, com calçada livre ao lado.
void prepararSetor(int x,int y){
 mt19937 dado(unsigned(x*7919+y*104729+77));
 vector<Walkway> trechos;
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
  auto it=walks.find({x*2+i,y*2+j});if(it==walks.end())continue;
  for(auto &w:it->second)if((w.b-w.a).len()>19)trechos.push_back(w);
 }
 if(trechos.empty())return;
 for(int k=0;k<26;k++){
  auto w=trechos[dado()%trechos.size()];if(dado()%2)swap(w.a,w.b);
  double l=(w.b-w.a).len();P f=dir((w.b-w.a).angle()),r=f.right();
  P m=w.a+f*(4+dado()%4);
  if(any_of(pontos.begin(),pontos.end(),[&](auto &p){return (p.casa-m).len()<62;}))continue;
  for(int s:{1,-1}){
   double d=.5;while(d<8&&!blocked(m+r*(s*d),.1))d+=.15;
   if(d>=8||d<1.15)continue;
   P casa=m+r*(s*(d-.62)),frente=r*(-s);
   Ponto p;p.casa=p.p=casa;p.frente=frente;p.semente=dado();p.n=1+p.semente%3;
   bool cabe=true;
   for(int q=0;q<p.n;q++)cabe&=chao(p.pessoa(q),.26)&&chao(p.pessoa(q)+frente*1.5,.28);
   if(!cabe)continue;
   p.refugio=casa+frente*max(0.,d-1.4)*.5+f*min(l-7,30.);
   if((p.refugio-casa).len()<11||!caminho(casa+frente*.7,p.refugio))continue;
   p.rumo=frente.angle();pontos.push_back(p);return;
  }
 }
}
void prepararPontos(){
 int x=int(floor(pos.x/128)),y=int(floor(pos.y/128));
 for(int raio=0;raio<=1;raio++)for(int i=-raio;i<=raio;i++)for(int j=-raio;j<=raio;j++)
  if(setores.insert({x+i,y+j}).second){prepararSetor(x+i,y+j);return;} // um por vez
}
bool ouve(P p){return (p-pos).len()<19&&!driving;}
void falar(P p,const string &texto){if(ouve(p)&&!emCena())tell(texto);}
void assustar(Ponto &p,P origem){
 if(p.estado==Fugindo)return;
 // Corre para o lado mais longe do perigo.
 if((p.refugio-origem).len()<(p.casa-origem).len())swap(p.refugio,p.casa);
 p.estado=Fugindo;p.t=0;
}
void moverPontos(double dt){
 bool tiro=flash>0&&armed();
 P f=dir(angle)*(speed<0?-1:1);
 for(auto &p:pontos){
  double d=(p.p-pos).len();if(d>150)continue;
  p.descanso=max(0.,p.descanso-dt);p.t+=dt;
  bool carro=(driving||pedalando)&&abs(speed)>(pedalando?6:3);
  if(d<26&&tiro)assustar(p,pos);
  else if(carro&&d<5+abs(speed)*.9&&(p.p-pos).dot(f)>d*.93)assustar(p,pos);
  for(int k=0;k<p.n;k++){
   P q=p.pessoa(k);
   auto afastar=[&](P c,double a){
    if(!pertoDaLataria(q,c,a,.7))return;
    P r=dir(a).right();double s=(q-c).dot(r)<0?-1:1;
    for(P lado:{r*s,r*(-s),dir(a),dir(a)*(-1)})if(chao(q+lado*(dt*7),.2)){p.desvio[k]=p.desvio[k]+lado*(dt*7);return;}
   };
   if(d<14){if(driving)afastar(pos,angle);for(auto &t:traffic)if((t.p-q).len()<4)afastar(t.p,t.a);}
   P volta=p.desvio[k]*(1-min(1.,dt*.5));
   if(p.desvio[k].len()>.01&&chao(p.p+p.vaga(k)+volta,.2)&&!pertoDaLataria(p.p+p.vaga(k)+volta,driving?pos:park,driving?angle:parkAngle,.75))p.desvio[k]=volta;
  }
  if(p.andando()){
   P alvo=p.estado==Voltando?p.casa:p.refugio,l=alvo-p.p;
   double v=p.estado==Fugindo?4.3:1.15,passo=min(l.len(),v*dt);
   if(l.len()>.05){p.p=p.p+l*(passo/l.len());p.passo+=passo*3;p.rumo=l.angle();}
   else{
    p.t=0;
    if(p.estado==Voltando){p.estado=Paz;p.semCoberta=false;p.descanso=100;}
    else p.estado=Longe;
    p.rumo=p.frente.angle();
   }
  }else if(p.estado==Longe&&p.t>75&&!policia::caso.nivel)p.estado=Voltando,p.t=0;
 }
}
// Andar até um lugar contornando pessoas, carros e paredes.
bool andar(policia::Unidade &g,P alvo,double vel,double folga,double dt){
 P d=alvo-g.agente;double passo=min(vel*dt,max(0.,d.len()-folga));
 double rumo=d.angle();bool andou=false;
 g.desviar-=dt;
 if(passo>1e-4){
  double sinal=g.desviar>0?g.desvio:1;
  for(double giro:{0.,.5,-.5,1.,-1.,1.5,-1.5,2.1,-2.1}){
   P f=dir(rumo+giro*sinal),q=g.agente+f*passo;
   if(!policia::passagem(q,g)||!policia::passagem(q+f*.25,g))continue;
   if(giro){g.desvio=giro>0?sinal:-sinal;g.desviar=.7;}
   g.agente=q;g.passo+=passo*2.35;rumo=f.angle();andou=true;break;
  }
  g.rumoAgente+=clamp(remainder(rumo-g.rumoAgente,2*PI),-dt*6,dt*6);
 }
 g.ritmo+=clamp((andou?passo/dt/5.6:0)-g.ritmo,-dt*4,dt*4);
 return passo<=1e-4;
}
void olhar(policia::Unidade &g,P alvo,double dt){
 g.rumoAgente+=clamp(remainder((alvo-g.agente).angle()-g.rumoAgente,2*PI),-dt*5,dt*5);
}
void iniciarRonda(Dupla &d,P p,P f){
 d.tarefa=Dupla::Ronda;d.ponto=-1;d.t=d.preso=0;
 d.guia={};d.guia.p=p;d.guia.f=f;d.guia.range=1;d.guia.behind=1;
}
void soltarPonto(Dupla &d){
 if(d.ponto<0)return;
 auto &p=pontos[d.ponto];
 if(p.estado==Abordado||p.estado==Recolhendo){p.estado=Paz;p.t=0;p.descanso=150;}
 d.ponto=-1;
}
bool criarDupla(Dupla &d,bool paraPonto){
 auto nascer=[&](P q,P f){
  if((q-pos).len()<14||!chao(q,.4)||!livreDeCarros(q)||(campo.visivel(q,2.5)&&(q-pos).len()<40))return false;
  d={};d.ativa=true;
  for(int k:{0,1}){
   auto &g=d.g[k];g.ativa=g.aPe=g.semViatura=g.guarda=true;g.rumoAgente=f.angle();
   P l=q+f.right()*(k?-.42:.42);g.agente=g.p=chao(l)?l:q-f*(k*.8);
  }
  iniciarRonda(d,q+f*.6,f);return true;
 };
 if(paraPonto){
  vector<pair<double,int>> perto;
  for(int i=0;i<int(pontos.size());i++){
   auto &p=pontos[i];double l=(p.casa-pos).len();
   if(p.estado==Paz&&!p.descanso&&l<95)perto.push_back({l,i});
  }
  sort(perto.begin(),perto.end());
  for(auto [l,i]:perto){
   auto &p=pontos[i];P ida=dir((p.refugio-p.casa).angle()),saida=p.casa+p.frente*.9;
   // Chega pelo lado oposto ao que as pessoas vão usar para sair.
   for(double s:{20.,27.,34.,42.,14.})for(int lado:{-1,1}){
    P q=saida+ida*(lado*s);
    if(caminho(saida,q)&&nascer(q,ida*(-lado))){d.ponto=i;d.tarefa=Dupla::Indo;return true;}
   }
  }
  return false;
 }
 for(int k=0;k<10;k++){
  auto it=walks.find({int(pos.x/64)+int(sorteio()%5)-2,int(pos.y/64)+int(sorteio()%5)-2});
  if(it==walks.end()||it->second.empty())continue;
  auto w=it->second[sorteio()%it->second.size()];if(sorteio()%2)swap(w.a,w.b);
  double l=(w.b-w.a).len();if(l<8)continue;
  P q=(w.a+w.b)*.5,f=dir((w.b-w.a).angle());double longe=(q-pos).len();
  if(longe<30||longe>105||!nascer(q,f))continue;
  d.guia.range=l*.5;d.guia.behind=l*.5;return true;
 }
 return false;
}
void rondar(Dupla &d,double dt){
 auto &w=d.guia;
 double atras=(d.g[0].agente-w.p).len();
 if(atras<2.2){
  double passo=1.35*dt;
  if(w.range<passo&&!calcadas::continuar(w)){w.f=w.f*(-1);swap(w.behind,w.range);w.range=max(w.range,2.);}
  P q=w.p+w.f*passo;
  if(blocked(q+w.f*.3,.28)){w.f=w.f*(-1);swap(w.behind,w.range);}
  else{w.p=q;w.range-=passo;w.behind+=passo;}
 }
 d.preso=atras>2.6?d.preso+dt:0;
 if(d.preso>7){w.p=d.g[0].agente;w.f=w.f*(-1);swap(w.behind,w.range);d.preso=0;}
 for(int k:{0,1})andar(d.g[k],w.p+w.f.right()*(k?-.45:.45),1.9,.25,dt);
 d.t+=dt;
 if(d.t<6||policia::caso.nivel)return;
 for(int i=0;i<int(pontos.size());i++){
  auto &p=pontos[i];
  if(p.estado==Paz&&!p.descanso&&(p.p-d.g[0].agente).len()<24&&caminho(d.g[0].agente,p.p+p.frente*1.5)){
   soltarPonto(d);d.ponto=i;d.tarefa=Dupla::Indo;d.t=0;return;
  }
 }
}
const char *const falas[4][4]={
 {"Guarda: Circulando! Aqui não pode ficar.","— E a gente vai pra onde?","Guarda: Não é problema meu.","A guarda levou os cobertores"},
 {"Guarda: Bora, levanta. Vai atrapalhar o turista.","— Tô só descansando, não fiz nada.","Guarda: Ordem é ordem. Recolhe tudo.","A guarda levou os cobertores"},
 {"Guarda: De novo vocês? Pode ir saindo.","— Ontem mandaram a gente pra cá.","Guarda: Hoje é pra lá.","A guarda levou os cobertores"},
 {"Guarda: Calçada é pra passar, não pra morar.","— Então arruma um teto, ué.","Guarda: Sem conversa. Anda.","A guarda levou os cobertores"}};
constexpr double tempoFala[]={.4,3.3,6.1,9.};
void abordar(Dupla &d,double dt){
 auto &p=pontos[d.ponto];d.t+=dt;
 for(int k:{0,1}){
  // O segundo guarda avança para pegar as cobertas.
  double perto=k&&d.t>6.6&&d.t<9?.75:1.5;
  andar(d.g[k],p.p+p.frente*perto+p.frente.right()*(k?-.55:.55),1.6,.12,dt);
  if(d.g[k].ritmo<.12)olhar(d.g[k],p.p+p.vaga(min(k,p.n-1)),dt);
 }
 if(d.fala<4&&d.t>=tempoFala[d.fala])falar(p.p,falas[p.semente/7%4][d.fala++]);
 // Com o celular apontado para a cena, a guarda perde a coragem.
 bool filma=filmando()&&(p.p-pos).len()<14&&d.t>1&&d.t<9&&policia::livre(p.p+p.frente*1.5,pos);
 d.filmando=filma?d.filmando+dt:0;
 if(d.filmando>1.6){
  tell("Você filmou a abordagem • A guarda foi embora");
  soltarPonto(d);iniciarRonda(d,d.g[0].agente,p.frente.right());d.t=-40;return;
 }
 if(p.estado==Abordado&&d.t>6.4){p.estado=Recolhendo;p.t=0;}
 if(d.t>9&&!p.semCoberta){p.semCoberta=true;d.carga=26;}
 if(p.estado==Recolhendo&&d.t>9.6){p.estado=Saindo;p.t=0;}
 if(d.t>14||(p.estado!=Abordado&&p.estado!=Recolhendo&&p.estado!=Saindo)){
  P f=dir((p.casa-p.refugio).angle());
  d.ponto=-1;iniciarRonda(d,d.g[0].agente,f);d.t=-20;
 }
}
void atualizar(double dt){
 if(online()||dt<1e-8)return;
 if(elapsed>=proximoSetor||proximoSetor>elapsed+1){proximoSetor=elapsed+.2;prepararPontos();}
 moverPontos(dt);
 if(!policia::caso.nivel)policia::devolverGuarda();
 if(elapsed>=proxima||proxima>elapsed+40){
  proxima=elapsed+3;
  // Uma dupla procura quem expulsar. A outra só passa.
  bool abordando=any_of(duplas.begin(),duplas.end(),[](auto &d){return d.ativa&&d.ponto>=0;});
  for(auto &d:duplas)if(!d.ativa&&!policia::caso.nivel){
   if(!abordando&&criarDupla(d,true))proxima=elapsed+12;
   else if(&d==&duplas[1])criarDupla(d,false);
   break;
  }
 }
 for(auto &d:duplas){
  if(!d.ativa)continue;
  double longe=(d.g[0].agente-pos).len();
  if(longe>135||(d.t>45&&d.tarefa==Dupla::Ronda&&longe>70&&!campo.visivel(d.g[0].agente,3))){soltarPonto(d);d.ativa=false;continue;}
  d.carga=max(0.,d.carga-dt);
  if(d.tarefa==Dupla::Ronda){rondar(d,dt);continue;}
  auto &p=pontos[d.ponto];
  if(d.tarefa==Dupla::Abordagem){abordar(d,dt);continue;}
  d.t+=dt;
  if(p.estado!=Paz||d.t>50){d.ponto=-1;iniciarRonda(d,d.g[0].agente,dir(d.g[0].rumoAgente));continue;}
  bool chegou=true;
  for(int k:{0,1})chegou&=andar(d.g[k],p.p+p.frente*1.5+p.frente.right()*(k?-.55:.55),1.7,.3,dt)||(d.g[k].agente-p.p).len()<1.9;
  if(chegou){d.tarefa=Dupla::Abordagem;d.t=0;d.fala=0;d.filmando=0;p.estado=Abordado;p.t=0;}
 }
}
// O jogador não atravessa as pessoas sentadas nem os guardas.
void segurarPasso(P &passo){
 auto barrar=[&](P q){
  P d=pos-q;
  if((d+passo).len()<.62&&passo.dot(d)<0)passo=passo-d*(passo.dot(d)/max(1e-8,d.dot(d)));
 };
 for(auto &p:pontos)if((p.p-pos).len()<5)for(int k=0;k<p.n;k++)barrar(p.pessoa(k));
 for(auto &d:duplas)if(d.ativa)for(auto &g:d.g)barrar(g.agente);
}

void caramelo(P p,double a,bool deitado,double passo){
 glPushMatrix();glTranslated(p.x,p.y,basePessoa(p,false,-1));glRotated(a*180/PI,0,0,1);
 const int pelo=0xc98a45,claro=0xe2b071;
 double h=deitado?.02:.27;
 box(0,0,h,.5,.19,.19,pelo);box(.05,0,h-.005,.36,.12,.05,claro);
 box(.3,0,h+.13,.18,.16,.16,pelo);box(.42,0,h+.13,.12,.09,.085,claro);box(.485,0,h+.18,.025,.04,.03,0x241d1b);
 for(int s:{-1,1}){
  box(.28,s*.07,h+.27,.06,.045,.07,0xa66d33);box(.385,s*.05,h+.22,.015,.02,.02,0x1c1614);
  if(deitado)box(.24,s*.07,0,.2,.05,.05,claro);
  else for(double x:{.18,-.18})box(x+.05*sin(passo+(x>0?0:PI)+s),s*.065,0,.055,.05,h+.02,pelo);
 }
 glPushMatrix();glTranslated(-.25,0,h+.15);glRotated(20*sin(elapsed*(deitado?3:9)),0,0,1);glRotated(35,0,1,0);box(-.1,0,0,.22,.04,.04,pelo);glPopMatrix();
 glPopMatrix();
}
int aparencia(const Ponto &p,int k){return 1+int((p.semente/11+k*37)%99);}
void figura(const Ponto &p,int k){
 Postura pose;P q=p.pessoa(k);double a=p.rumo,passo=0,altura=0;
 bool em_pe=p.estado==Abordado&&p.t>4.5+k*.4;
 if(p.andando()){pose=misturar(p.passo+k*1.3,1,p.estado==Fugindo?1:0,0,0);if(p.estado!=Fugindo){pose.braco[1]=-34;pose.cotovelo[1]=-70;}}
 else if(p.estado==Recolhendo){pose.braco[0]=-62+8*sin(p.t*4+k);pose.braco[1]=-58-8*sin(p.t*4+k);}
 else if(em_pe){double g=sin(elapsed*3.1+k*2);pose.braco[k%2]=-42+g*12;pose.cotovelo[k%2]=-58+g*16;}
 else{
  // Sentado com as costas na parede. O joelho de cima varia.
  double r=.6*sin(elapsed*.9+k*2);
  pose.abaixar=.80;
  bool ler=(p.semente/5+k)%3==0,conversa=p.n>1&&(p.semente/5+k)%3==1;
  pose.coxa[0]=-128;pose.joelho[0]=112;pose.coxa[1]=ler?-128:-92;pose.joelho[1]=ler?112:8;
  if(ler){pose.braco[0]=pose.braco[1]=-46;pose.cotovelo[0]=pose.cotovelo[1]=-52+r;}
  else{pose.braco[0]=-52;pose.cotovelo[0]=-30;pose.braco[1]=conversa?-34+9*sin(elapsed*2.6+k):-14;pose.cotovelo[1]=conversa?-62+16*sin(elapsed*3.3+k):-34;}
  if(conversa)a+=k?.45:-.45;
 }
 person(q,a,passo,aparencia(p,k),0,false,&pose,altura,false,-1,false,0,false,true);
}
void pertences(const Ponto &p){
 P f=p.andando()?dir(p.rumo):p.frente;
 if(p.andando()){
  // Só o que dá para levar nos braços.
  for(int k=0;k<p.n;k++){
   P q=p.pessoa(k);if(p.estado==Fugindo&&k)break;
   glPushMatrix();glTranslated(q.x,q.y,basePessoa(q,false,-1));glRotated(p.rumo*180/PI,0,0,1);
   box(.27,.1,1.0,.2,.42,.24,k%2?0x55606c:0x6d5a45);box(.27,.1,1.05,.21,.43,.03,0x2f3338);glPopMatrix();
  }
  if(p.cao()){P q=p.p-f*1.1+f.right()*.5;caramelo(q,p.rumo,false,p.passo*2);}
  return;
 }
 const int mantas[]={0x8c3f3a,0x3d6a78,0x7a6a45,0x5b4a78};
 double a=p.frente.angle();
 for(int k=0;k<p.n;k++){
  P q=p.pessoa(k);
  glPushMatrix();glTranslated(q.x,q.y,basePessoa(q,false,-1));glRotated(a*180/PI,0,0,1);
  box(.25,0,.004,1.05,1.02,.018,0xb08a5c);box(.25,.02,.022,.03,1.,.004,0x8f6d45); // papelão
  if(!p.semCoberta&&p.estado!=Recolhendo){
   int cor=mantas[(p.semente/3+k)%4];
   box(.1,.02,.022,.72,.92,.045,cor);box(.1,.02,.067,.12,.925,.008,0xd5ccb6);
   if(k==0&&p.n==1){box(.05,-.62,0,.42,.32,.2,cor);}
  }
  if((p.semente/5+k)%3==0&&p.estado==Paz){box(.4,0,.47,.05,.24,.15,0xf2ead8);box(.425,0,.465,.02,.26,.17,0x355f8c);} // livro
  glPopMatrix();
 }
 P m=p.p+p.vaga(p.n-1)+p.frente.right()*.85;
 glPushMatrix();glTranslated(m.x,m.y,basePessoa(m,false,-1));glRotated(a*180/PI,0,0,1);
 box(-.12,0,0,.24,.36,.44,0x3f5a48);box(.01,0,.06,.06,.26,.2,0x32483a);box(-.12,0,.44,.1,.16,.05,0x26352b); // mochila
 cylinder({.32,-.2},0,.21,.045,.045,0x9aa6ad,8);cylinder({.32,-.2},.21,.26,.032,.03,0x33393f,8); // garrafa térmica
 cylinder({.4,.02},.0,.075,.032,.038,0xe9e3d6,8);
 glPopMatrix();
 if(p.cao()){P q=p.p+p.frente*.95+p.vaga(0)*.6;caramelo(q,a+.9,p.estado==Paz||p.estado==Longe,0);}
}
void figuraGuarda(const Dupla &d,int k){
 auto &g=d.g[k];
 Postura pose=misturar(g.passo,min(1.,g.ritmo*3.2),0,0,0);
 bool cena=d.tarefa==Dupla::Abordagem&&g.ritmo<.12;
 if(d.carga>0&&k)for(int i:{0,1}){pose.braco[i]=-42;pose.cotovelo[i]=-52;}
 else if(cena&&!k){
  // Aponta para longe enquanto fala.
  double v=sin(elapsed*5);bool fala=fmod(d.t,5.8)<2.9;
  pose.braco[1]=fala?-78+7*v:-22;pose.cotovelo[1]=fala?-12:-88;pose.braco[0]=-22;pose.cotovelo[0]=-88;
 }else if(cena&&d.t>6.6&&d.t<9){pose.braco[0]=pose.braco[1]=-70+8*sin(d.t*5);}
 else if(cena){pose.braco[0]=pose.braco[1]=-24;pose.cotovelo[0]=pose.cotovelo[1]=-84;}
 pessoas::Farda farda(true);
 person(g.agente,g.rumoAgente,0,8,0,false,&pose,0,false,-1,false,0,false,false,true);
 if(d.carga>0&&k){
  auto &q=g.agente;glPushMatrix();glTranslated(q.x,q.y,basePessoa(q,false,-1));glRotated(g.rumoAgente*180/PI,0,0,1);
  box(.33,0,.98,.28,.5,.13,0x3d6a78);box(.33,0,1.11,.27,.48,.1,0x8c3f3a);glPopMatrix();
 }
}
void cada(const function<void(P,const function<void()>&)> &f){
 for(auto &p:pontos)if((p.p-campo.olho).len()<80)for(int k=0;k<p.n;k++)f(p.pessoa(k),[&p,k]{figura(p,k);});
 for(auto &d:duplas)if(d.ativa&&(d.g[0].agente-campo.olho).len()<95)for(int k:{0,1})f(d.g[k].agente,[&d,k]{figuraGuarda(d,k);});
}
void desenhar(P eye){
 for(auto &p:pontos)if((p.p-eye).len()<80&&campo.visivel(p.p,4))pertences(p);
 cada([](P p,const function<void()> &figura){if(campo.visivel(p,2.4))figura();});
}
}
namespace policia {
bool mobilizar(guarda::Dupla &d){
 int livres=0;for(int i=primeiraGuarda;i<int(caso.equipe.size());i++)livres+=!caso.equipe[i].ativa;
 if(livres<2)return false;
 int k=0;
 for(int i=primeiraGuarda;i<int(caso.equipe.size())&&k<2;i++)if(!caso.equipe[i].ativa){
  auto &u=caso.equipe[i];u=d.g[k++];u.p=u.agente;u.espera=.7;u.vendo=true;u.desviar=0;
 }
 guarda::soltarPonto(d);d.ativa=false;return true;
}
void provocarGuarda(const function<bool(P)> &atingida){
 if(online())return;
 for(auto &d:guarda::duplas)if(d.ativa&&(atingida(d.g[0].agente)||atingida(d.g[1].agente)))mobilizar(d);
}
// Guardas que veem o jogador procurado largam a ronda.
void chamarGuarda(){
 for(auto &d:guarda::duplas)if(d.ativa&&(d.g[0].agente-pos).len()<40&&livre(d.g[0].agente,pos))mobilizar(d);
}
void devolverGuarda(){
 vector<Unidade> sobrou;
 for(int i=primeiraGuarda;i<int(caso.equipe.size());i++){
  auto &u=caso.equipe[i];if(u.ativa&&u.vida)sobrou.push_back(u);
  if(u.vida)u.ativa=false;
 }
 for(auto &d:guarda::duplas)if(!d.ativa&&sobrou.size()>=2){
  d={};d.ativa=true;
  for(int k:{0,1}){
   auto &u=sobrou.back();auto &g=d.g[k];g.ativa=g.aPe=g.semViatura=g.guarda=true;
   g.agente=g.p=u.agente;g.rumoAgente=u.rumoAgente;g.vida=u.vida;g.passo=u.passo;sobrou.pop_back();
  }
  guarda::iniciarRonda(d,d.g[0].agente,dir(d.g[0].rumoAgente));d.t=-30;
 }
}
}
