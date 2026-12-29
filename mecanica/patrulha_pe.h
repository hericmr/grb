// Movimento local dos agentes. Só usa a posição comunicada durante a busca.
bool passagem(P q,const Unidade &u){
 if(blocked(q,.28)||!livreDeCarros(q))return false;
 for(auto &b:fleet)if(overlaps(q,b,.31))return false;
 for(auto &v:caso.equipe)if(v.ativa){
  if(!v.semViatura&&pertoDaLataria(q,v.p,v.a,.29))return false;
  if(&v!=&u&&v.aPe&&v.vida&&(v.agente-q).len()<.67&&(v.agente-q).len()<(v.agente-u.agente).len())return false;
 }
 for(auto &w:people)if(!w.fallen&&!w.boarded&&(w.p-q).len()<.58&&(w.p-q).len()<(w.p-u.agente).len())return false;
 return true;
}
void andarAgente(Unidade &u,P alvo,double dt,int indice,bool varrer){
 double distancia=(alvo-u.agente).len();
 if(u.bloqueio){
  // Atrás da barreira, só acompanha o jogador com os olhos.
  u.voltando=false;u.movimento={};u.ritmo=max(0.,u.ritmo-dt*6);
  u.rumoAgente+=clamp(remainder((alvo-u.agente).angle()-u.rumoAgente,2*PI),-dt*6,dt*6);
  return;
 }
 bool veiculo=caso.veiculo>=0||caso.montado;
 if(!u.semViatura&&veiculo&&distancia>23)u.voltando=true;
 if(!veiculo||distancia<12)u.voltando=false;
 bool mira=u.vendo&&!u.voltando;
 bool lateral=mira&&atirador(indice)&&distancia<distanciaTiro()*.92&&linhaTiro(u.agente,alvo);
 if(u.voltando){
  P lado=dir(u.a).right();
  alvo=u.p+lado*((u.agente-u.p).dot(lado)>0?1.8:-1.8);
  if((alvo-u.agente).len()<1.3){u.aPe=u.voltando=false;u.refazer=0;u.parada=u.ritmo=0;u.movimento={};return;}
 }else if(varrer){
  if(distancia<3||u.setor||caso.semContato>4){
   if((u.destino-u.agente).len()<1.2)u.procura=0;
   alvo=buscar(u,indice,dt);
  }
 }else if(lateral){
  // Alternar o lado em intervalos diferentes para cada equipe.
  u.trocaLado-=dt;
  if(u.trocaLado<=0){
   u.lado=u.lado?-u.lado:(indice%2?1:-1);
   u.trocaLado=2.2+.37*indice;
  }
  P frente=dir((alvo-u.agente).angle());
  double avancar=clamp(distancia-(10+indice*1.6),-4.,4.);
  alvo=u.agente+frente*avancar+frente.right()*(u.lado*3.2);
 }else if(mira&&distancia>4){
  // Aproximação por lados diferentes, convergindo apenas nos últimos metros.
  P f=dir((alvo-u.agente).angle());
  alvo=alvo+f.right()*((indice%2?1:-1)*min(3.,(distancia-4)*.32));
 }
 P delta=alvo-u.agente;
 double folga=lateral?0:u.voltando||varrer?.8:1.24;
 double vmax=lateral?2.25:varrer?3.4:distancia>11?6.5:5.6; // Dispara enquanto está longe.
 double vel=min(vmax,max(0.,(delta.len()-folga)*5));
 if(!lateral&&mira&&distancia<1.34)vel=0;
 if(mira&&u.ataque>0)vel=min(vel,1.1);
 P desejado=dir(delta.angle())*vel;
 u.movimento=u.movimento+(desejado-u.movimento)*min(1.,dt*10);
 double passo=min(vel*dt,u.movimento.len()*dt);
 double rumo=u.movimento.angle();
 u.desviar-=dt;
 if(passo>dt*.02){
  double sinal=u.desviar>0?u.desvio:(indice%2?1:-1);
  bool andou=false;
  for(double giro:{0.,.56,-.56,1.08,-1.08,1.53,-1.53,2.1,-2.1}){
   P f=dir(rumo+giro*sinal),q=u.agente+f*passo;
   if(!passagem(q,u)||!passagem(q+f*.24,u))continue;
   if(giro!=0){u.desvio=giro>0?sinal:-sinal;u.desviar=.7;}
   u.agente=q;u.passo+=passo*2.35;u.movimento=f*(passo/dt);
   rumo=f.angle();andou=true;break;
  }
  if(!andou){passo=0;u.movimento={};u.trocaLado=0;u.procura=0;}
 }
 double olhar=mira?(caso.ultimo-u.agente).angle():passo>dt*.02?rumo:u.rumoAgente+(varrer?dt*1.4:0);
 u.rumoAgente+=clamp(remainder(olhar-u.rumoAgente,2*PI),-dt*6,dt*6);
 u.ritmo+=clamp(passo/dt/5.6-u.ritmo,-dt*6,dt*6);
}
