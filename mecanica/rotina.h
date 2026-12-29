// O que cada pedestre faz: gesto, companhia, banco, chuva e curiosidade. Usa as regiões de populacao.h.
namespace cidade {bool acidenteEm(P&);}
bool livreDeCarros(P);
bool pertoDaLataria(P p,P q,double a,double raio);
namespace rotina {
int proximoId=1;
vector<P> cenas; // acidente e corpos que chamam atenção
// Alguns passeios do mapa correm rente à rua. Ninguém fica parado onde passa carro.
bool naPista(P q){
 auto it=viario::setores.find({int(floor(q.x/128)),int(floor(q.y/128))});
 if(it!=viario::setores.end())for(int i:it->second){
  auto &r=viario::ruas[i];P a=viario::nos[r.de].p,b=viario::nos[r.ate].p,l=dir((b-a).angle()).right()*(r.faixa*.01);
  if((closest(q,a+l,b+l)-q).len()<2.4)return true;
 }
 return false;
}
// Quem ficou colado num carro parado sai de lado. Sem isso, os dois se esperam para sempre.
bool descolar(Walker &w,double dt){
 const Traffic *carro=nullptr;
 setores::algum(setores::Transito,traffic,w.p,3.2,[&](const Traffic &t){if(t.v>.5||!pertoDaLataria(w.p,t.p,t.a,.42))return false;carro=&t;return true;});
 if(!carro)return false;
 P l=dir(carro->a).right();double y=(w.p-carro->p).dot(l);
 for(double s:{y<0?-1.:1.,y<0?1.:-1.}){
  P q=w.p+l*(s*dt*1.6);
  if(blocked(q,.25)||blocked(w.p+l*(s*(1.45-s*y)),.25))continue;
  w.p=q;w.phase+=dt*5;w.pause=0;return true;
 }
 return false;
}
void vestir(Walker &w){
 using namespace populacao;
 w.id=proximoId++;
 auto &t=sortear(w.p,randomStreet);
 w.look=aparencia(t,randomStreet);w.carga=t.carga;
 double chuva=cidade::chuvaCaindo();
 if(chuva>.25){if(rnd(0,1)<.62)w.carga=GuardaChuva;}
 if(w.waiting){w.gesto=rnd(0,1)<.4?Celular:Nenhum;w.passoCalmo=w.pace;return;}
 if(t.ritmo>0)w.pace=t.ritmo*rnd(.88,1.12);
 else if(chuva<.25&&!naPista(w.p)){w.gesto=t.gesto;w.ficar=true;}
 w.passoCalmo=w.pace;
}
// Volta a ser um pedestre comum: por susto, chuva ou queda.
void largar(Walker &w){
 if(w.sentado){
  P q=w.p+w.f*.85;if(!blocked(q,.27))w.p=q;
  w.sentado=false;
 }
 if(w.ficar){w.ficar=false;w.gesto=0;if(w.range<4){w.range=7;w.behind=7;}}
 w.lider=0;w.olhando=0;
}
// Quem acabou de aparecer pode vir com alguém ao lado ou estar numa rodinha.
void acompanhar(int teto){
 using namespace populacao;
 if(int(people.size())>=teto||cidade::chuvaCaindo()>.3)return;
 auto &f=ficha(regiao(people.back().p));int s=int(rnd(0,100));
 Walker w=people.back();
 if(w.pace>2)return; // quem corre vai sozinho
 auto cabe=[&](P q){return !blocked(q,.3)&&!tocaOnibus(q,.35)&&(q-pos).len()>1.2&&
  !setores::algum(setores::Pessoas,people,q,.7,[&](const Walker &v){return (v.p-q).len()<.65;});};
 auto entrar=[&](Walker n){n.id=proximoId++;n.look=1+int(rnd(0,99));n.carga=0;people.push_back(n);};
 if(!w.ficar&&s<f.casais){
  for(double lado:{.78,-.78}){
   Walker n=w;n.p=w.p+w.f.right()*lado;if(!cabe(n.p))continue;
   n.lider=w.id;n.ladoGrupo=lado;n.phase+=2.1;entrar(n);
   if(s>=f.casais/4||int(people.size())>=teto)break; // um em cada quatro grupos tem três pessoas
  }
 }else if(s<f.casais+f.rodas&&!naPista(w.p)){
  int n=s%3?1:2;P meio=w.p+w.f.right()*.55;double inicio=w.f.right().angle();
  bool alguem=false;
  for(int k=1;k<=n&&int(people.size())<teto;k++){
   Walker v=w;v.p=meio+dir(inicio+PI+k*2*PI/(n+1))*.62;if(!cabe(v.p)||naPista(v.p))continue;
   v.f=dir((meio-v.p).angle());v.ficar=true;v.gesto=Conversa;v.phase+=k*1.7;entrar(v);alguem=true;
  }
  if(alguem){
   for(auto &v:people)if(v.id==w.id){v.ficar=true;v.gesto=Conversa;v.f=dir((meio-v.p).angle());}
  }
 }
}
// Os bancos do jardim da orla. Fica bom tempo para sentar só sem chuva.
void ocuparBancos(int teto,bool chegada){
 using namespace populacao;
 if(cidade::chuvaCaindo()>.2)return;
 auto [x,y]=orla::chave(pos);
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto it=orla::quadras.find({i,j});if(it==orla::quadras.end())continue;
  for(auto &b:it->second.bancos){
   if(int(people.size())>=teto)return;
   if(rnd(0,1)>(chegada?.34:.04)||(b.p-pos).len()<3||(b.p-pos).len()>75)continue;
   if(!chegada&&campo.visivel(b.p,2))continue;
   if(setores::algum(setores::Pessoas,people,b.p,2,[&](const Walker &w){return (w.p-b.p).len()<2;}))continue;
   int n=rnd(0,1)<.45?2:1;P r=dir(b.frente).right();
   for(int k=0;k<n&&int(people.size())<teto;k++){
    Walker w{};w.p=b.p+r*(n==2?(k?.42:-.42):rnd(-.4,.4));w.f=dir(b.frente);w.range=w.behind=7;w.phase=rnd(0,6);
    w.look=1;vestir(w);w.pace=w.passoCalmo=1.25;w.look=w.look>=pessoas::primeiroTraje&&rnd(0,1)<.5?w.look:1+int(rnd(0,99));
    w.ficar=w.sentado=true;w.carga=0;
    w.gesto=n==2?SentadoFala:rnd(0,1)<.5?Lendo:Sentado;if(w.gesto==Lendo)w.carga=Livro;
    people.push_back(w);
   }
  }
 }
}
// Quem vende na praia: caixa de isopor a tiracolo ou carrinho, andando pela areia seca. Chuva e noite recolhem todos.
void venderNaAreia(int teto,bool chegada){
 using namespace populacao;
 double hora=cidade::horaAgora();
 if(cidade::chuvaCaindo()>.2||hora<8.5||hora>18.5||int(people.size())>=teto+2)return;
 if(pos.y<3950)return; // longe da praia
 int ja=0;for(auto &w:people)ja+=w.carga==Isopor||w.carga==Carrinho;
 for(int t=0;t<(chegada?24:5)&&ja<3&&int(people.size())<teto+2;t++){
  P q=pos+dir(rnd(0,2*PI))*rnd(chegada?14:40,90);double mar=terreno::distanciaMar(q);
  if(mar<22||mar>150||!terreno::areia(q)||blocked(q,.6)||(!chegada&&campo.visivel(q,1.5)))continue;
  if(setores::algum(setores::Pessoas,people,q,6,[&](const Walker &w){return (w.p-q).len()<6;}))continue;
  // Paralelo à água: a direção em que a distância do mar não muda.
  P sobe{terreno::distanciaMar(q+P{2,0})-terreno::distanciaMar(q-P{2,0}),terreno::distanciaMar(q+P{0,2})-terreno::distanciaMar(q-P{0,2})};
  if(sobe.len()<.5)continue;
  P f=dir(sobe.angle()).right();if(randomStreet()%2)f=f*(-1);
  auto livre=[&](P d){double l=0;while(l<40){P r=q+d*(l+2);if(!terreno::areia(r)||blocked(r,.6)||terreno::distanciaMar(r)<15)break;l+=2;}return l;};
  Walker w{};w.p=q;w.f=f;w.range=livre(f);w.behind=livre(f*(-1));if(w.range+w.behind<14||w.range<3)continue;
  w.phase=rnd(0,6);w.id=proximoId++;w.look=1+int(rnd(0,99));w.pace=w.passoCalmo=rnd(.75,1.);
  w.carga=randomStreet()%3?Isopor:Carrinho;if(randomStreet()%3==0){w.ficar=true;w.gesto=Vender;}
  people.push_back(w);ja++;
 }
}
void observar(){
 static double proxima=0;
 if(elapsed>=proxima||proxima>elapsed+1){
  proxima=elapsed+.4;cenas.clear();
  P q;if(cidade::acidenteEm(q))cenas.push_back(q);
  for(auto &w:people)if(!w.vida&&w.fallen>0&&cenas.size()<4)cenas.push_back(w.p);
 }
}
// Chamado umas seis vezes por segundo para cada pessoa.
void decidir(Walker &w){
 using namespace populacao;
 double chuva=cidade::chuvaCaindo();
 if(w.panic>0||w.cruzando||w.faixa>=0)return;
 if(chuva>.35){
  // Uns abrem o guarda-chuva, outros correm para o abrigo mais perto.
  if(w.carga!=GuardaChuva&&!w.waiting){
   if(w.look%5<2){largar(w);w.carga=GuardaChuva;w.pace=w.passoCalmo;}
   else if(w.passoCalmo&&w.pace<2.6){
    largar(w);w.pace=2.8;
    for(P q:shelters){
     P d=q-w.p;double l=d.len();if(l>30||l<.5)continue;
     int espera=0;for(auto &v:people)if(v.waiting&&(v.p-q).len()<2)espera++;
     bool livre=espera<3;P f=d*(1/l);for(double k=.5;k<l-1&&livre;k+=1)livre=!blocked(w.p+f*k,.27);
     if(livre){w.f=f;w.range=l;w.behind=0;w.social=60;w.gesto=Olhando;break;}
    }
   }else if(w.gesto==Olhando&&w.range<1.4&&w.range>0){w.waiting=true;w.gesto=0;}
  }
 }else if(chuva<.12){
  if(w.carga==GuardaChuva)w.carga=0;
  if(w.passoCalmo&&w.pace>w.passoCalmo+.2)w.pace=w.passoCalmo;
 }
 // Acidente na rua: alguns param, olham e filmam. Diante de um corpo, outros fogem.
 if(w.curioso<=0&&!w.sentado&&!w.waiting)for(P q:cenas){
  P d=q-w.p;double l=d.len();if(l>24||l<4||naPista(w.p))continue;
  w.curioso=26;
  if(w.look%4==3){if(l<12&&w.passoCalmo)calcadas::fugir(w,d*(-1),2.4);break;}
  if(w.look%4==2)break;
  if(!w.ficar){w.pause=rnd(4,9);w.gesto=w.look%4?Olhando:Foto;}
  w.olha=dir(d.angle());w.olhando=w.ficar?3:w.pause;break;
 }
 if(!w.ficar&&w.gesto&&!w.waiting&&w.pause<=0&&!(chuva>.35))w.gesto=0;
}
// Anda ao lado de quem lidera. Sem ele por perto, segue sozinho.
bool seguir(Walker &w,double dt){
 if(w.panic>0||w.waiting){w.lider=0;return false;}
 const Walker *guia=nullptr;
 setores::algum(setores::Pessoas,people,w.p,7,[&](const Walker &v){if(v.id==w.lider){guia=&v;return true;}return false;});
 if(!guia||guia->panic>0||guia->waiting||guia->faixa>=0||(guia->p-w.p).len()>6){w.lider=0;w.range=min(w.range,3.);return false;}
 P alvo=guia->p+guia->f.right()*w.ladoGrupo,d=alvo-w.p;double l=d.len();
 w.pace=guia->pace;
 if(l<.12){w.f=guia->f;w.pause=guia->pause;if(!guia->pause)w.phase+=dt*guia->pace*3;return true;}
 double v=min(l/dt,guia->pause>0?1.2:guia->pace*(l>.5?1.35:1.05));
 P q=w.p+d*(v*dt/l);w.pause=0;
 if(int(w.phase*3)!=int((w.phase+v*dt*3)*3)&&(blocked(q,.25)||!livreDeCarros(q))){
  // Calçada estreita: passa para trás do outro.
  w.ladoGrupo*=.5;return true;
 }
 w.p=q;w.phase+=v*dt*3;w.f=l>.5?d*(1/l):guia->f;return true;
}
}
