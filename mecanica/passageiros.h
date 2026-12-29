// Viagem do jogador no modo solo. O carro continua estacionado.
int linhaAberta(){
 if(pedalando||driving||observing||aBordo>=0||online()||porta.tempo||pe.z||pe.vz)return -1;
 int id=-1;double melhor=3.1;
 for(size_t i=0;i<fleet.size();i++){
  auto &b=fleet[i];
  if(b.wait<=0||(pos-b.p).dot(dir(b.a).right())<1.25)continue;
  double d=(pos-b.entrada()).len();
  if(d<melhor){melhor=d;id=int(i);}
 }
 return id;
}
bool desembarcar(Bus &b){
 P q;
 if(!saidaOnibus(b,q,true))return false;
 limparMovimento();pos=q;speed=0;angle=camAngle=b.a;
 tell("Desembarque • Linha "+b.number);
 return true;
}
int carroParaCarona();
void pedirCarona(int);
void usarTransporte(){
 if(vlt::usar())return;
 if(!driving&&!pedalando&&aBordo<0&&leito(pos))return;
 if(carona>=0){pedirCarona(-1);return;}
 int motorista=carroParaCarona();
 if(motorista>=0){pedirCarona(motorista);return;}
 if(aBordo>=0){
  auto &b=fleet[aBordo];
  if(b.wait>0&&desembarcar(b))return;
  pediuParada=true;
  tell(b.wait>0?"Saída bloqueada • próxima parada":"Parada solicitada");
  return;
 }
 if(pedalando){alternarBike();return;}
 int i=linhaAberta();
 if(i<0&&!driving&&montarOuRoubar())return;
 if(i<0){acionarPorta();return;}
 auto &b=fleet[i];
 limparMovimento();aBordo=selected=i;
 weapon=0;trigger=false;reloadTime=0;speed=0;
 angle=camAngle=b.a;pos=b.p;
 tell("Embarque • Linha "+b.number);
}
void viajar(double dt){
 updateStreet(dt);
 auto &b=fleet[aBordo];
 pos=b.p;angle=b.a;
 camAngle+=remainder(angle-camAngle,2*PI)*min(1.,dt*5);
 if(pediuParada&&b.wait>0)desembarcar(b);
}
