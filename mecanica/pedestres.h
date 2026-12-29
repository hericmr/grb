// Decisões espaçadas por pedestre. As animações continuam a cada quadro.
namespace rotina{void largar(Walker&);}
namespace calcadas {
using Chave=pair<int,int>;
map<Chave,vector<Walkway>> pontas;
Chave chave(P p){return {int(floor(p.x/4)),int(floor(p.y/4))};}
void registrar(Walkway w){
 if((w.b-w.a).len()<.25)return;
 pontas[chave(w.a)].push_back(w);
 pontas[chave(w.b)].push_back({w.b,w.a});
}
bool continuar(Walker &w,double alcance=2.6){
 auto [x,y]=chave(w.p);
 P destino;double maior=-100;
 for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
  auto it=pontas.find({i,j});if(it==pontas.end())continue;
  for(auto &t:it->second){
   double gap=(t.a-w.p).len();
   if(gap>alcance||(t.b-w.p).len()<1)continue;
   P f=dir((t.b-w.p).angle());
   double reta=f.dot(w.f);
   if(reta<-.65)continue;
   double valor=reta*.55-gap*.4+rnd(0,1);
   if(valor>maior){maior=valor;destino=t.b;}
  }
 }
 if(maior<=-100)return false;
 P d=destino-w.p;
 P f=dir(d.angle());
 if(blocked(w.p+f*min(1.,d.len()),.25))return false;
 w.range=d.len();w.behind=0;w.f=f;return true;
}
void sairConversa(Walker &w){
 if(w.conversa){w.f=w.anterior;w.conversa=false;w.pause=0;}
}
void fugir(Walker &w,P distancia,double segundos){
 sairConversa(w);rotina::largar(w);
 w.faixa=-1;w.cruzando=false;
 w.panic=segundos;w.pause=0;w.desvio=0;
 if(w.waiting){w.waiting=false;w.range=6;w.behind=5;}
 if(w.f.dot(distancia)<0){w.f=w.f*(-1);swap(w.behind,w.range);}
}
void interagir(Walker &w){
 if(w.faixa>=0||w.panic>0||w.pause>0||w.waiting)return;
 for(int i:setores::emOrdem(setores::Pessoas,people,w.p,1.7)){
  auto &v=people[i];
  if(&v==&w||v.fallen||v.boarded||v.panic>0||v.faixa>=0||v.ficar||(w.id&&(v.lider==w.id||w.lider==v.id||(w.lider&&v.lider==w.lider))))continue;
  P d=v.p-w.p;double d2=d.dot(d);
  if(d2>2.89||d2<.01||w.f.dot(d)<=0)continue;
  if(d2>.92&&w.social<=0&&v.social<=0&&!v.waiting&&!v.pause&&
     w.f.dot(v.f)<.1&&rnd(0,1)<.23){
   double tempo=rnd(2.2,5.);
   for(auto pessoa:{&v,&w}){
    pessoa->anterior=pessoa->f;pessoa->conversa=true;
    pessoa->pause=tempo;pessoa->social=tempo+18;
   }
   w.f=dir(d.angle());v.f=w.f*(-1);return;
  }
  if(abs(d.dot(w.f.right()))<.62){
   if(w.f.dot(v.f)>.7&&d2>.65){w.pause=.28;return;}
   // Em sentidos opostos, cada um abre espaço pela própria direita.
   w.desvio=.42;return;
  }
 }
}
bool seguro(P p,P a,double vel,P inicio,P fim){
 P q=closest(p,inicio,fim);
 if((q-p).len()<3.2)return false;
 P futuro=p+a*clamp(vel*1.6,-30.,30.);
 for(int k=1;k<=5;k++){
  P t=p+(futuro-p)*(k*.2);
  if((closest(t,inicio,fim)-t).len()<2.4)return false;
 }
 return true;
}
bool atravessar(Walker &w,double dt){
 if(w.faixa<0)return false;
 const auto &s=viario::faixas[w.faixa];
 if(!w.cruzando){
  w.pause=.2;
  w.decisao-=dt;if(w.decisao>0)return true;
  w.decisao=.3;
  if(!s.podeCruzar())return true;
  for(auto &t:traffic)if(!seguro(t.p,dir(t.a),t.v,w.p,w.destino))return true;
  // O ônibus mais rápido prevê no máximo 30 m adiante.
  if(setores::algum(setores::Frota,fleet,(w.p+w.destino)*.5,(w.destino-w.p).len()*.5+34,
    [&](const Bus &b){return !seguro(b.p,dir(b.a),b.velocity,w.p,w.destino);}))return true;
  if(driving&&!seguro(pos,dir(angle),speed,w.p,w.destino))return true;
  w.cruzando=true;w.pause=0;
 }
 double passo=min(w.range,dt*(w.pressa>0?3.7:2.1)); // quem ouve a buzina aperta o passo
 w.p=w.p+w.f*passo;w.phase+=passo*3;w.range-=passo;
 if(w.range<.001){
  w.faixa=-1;w.cruzando=false;
  if(!continuar(w,5)){w.f=w.f.right();w.range=7;w.behind=0;}
 }
 return true;
}
}
