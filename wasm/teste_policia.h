void testarPolicia(){
 using namespace policia;
 sessao();reset();
 auto simular=[](int n){
  for(int i=0;i<n;i++){
   traffic.clear();
   atualizar(.05);
  }
 };
 // Progressão gradual estilo GTA: crimes leves não escalam além do teto.
 for(int i=0;i<40;i++)delito(Disparo);
 for(int i=0;i<5;i++){delito(FurtoLeve);delito(RouboVeiculo);}
 assert(!caso.nivel);
 delito(HomicidioCivil);simular(1200);delito(FinalizarCivil);
 assert(!caso.nivel);
 simular(1199);delito(HomicidioCivil);assert(caso.nivel==1);
 reset();
 // Submetralhadora em um civil conta por vítima (1 estrela), não por projétil.
 auto abaterCivilSMG=[&](){
  delito(FerirCivil);
  for(int b=0;b<4;b++)ouvirDisparo();
  delito(FinalizarCivil);
 };
 abaterCivilSMG();assert(!caso.nivel);
 abaterCivilSMG();assert(caso.nivel==1);
 abaterCivilSMG();assert(caso.nivel==1);
 abaterCivilSMG();assert(caso.nivel==2);
 for(int i=0;i<5;i++)abaterCivilSMG();
 assert(caso.nivel==3);
 for(int i=0;i<12;i++)delito(HomicidioCivil);
 assert(caso.nivel==3);
 // Roubo de viatura sobe direto para 2 estrelas; furto civil oculto durante busca não entrega a posição.
 reset();delito(RouboViatura);assert(caso.nivel==2);
 caso.vista=false;caso.semContato=6;P antigo=caso.ultimo;pos.x+=120;traffic.clear();
 delito(RouboVeiculo);assert(caso.semContato==6&&(caso.ultimo-antigo).len()<.001);
 // Resfriamento reduz apenas a sobra dentro da estrela atual.
 double antesCalor=caso.calor+20;caso.calor=antesCalor;
 simular(160);assert(caso.nivel==2&&caso.calor<antesCalor&&caso.calor>=limiarEstrela[1]);
 // Escalada contra policiais: 1º ferido -> 2★, 1º abatido -> 3★, 3º -> 4★, 6º -> 5★, 10º -> 6★.
 reset();definirEstrelas(1);assert(caso.nivel==1);
 delito(FerirPolicial);assert(caso.nivel==2);
 delito(FinalizarPolicial);assert(caso.nivel==3);
 delito(AbaterPolicial);assert(caso.nivel==3);
 delito(AbaterPolicial);assert(caso.nivel==4);
 delito(AbaterPolicial);delito(AbaterPolicial);assert(caso.nivel==4);
 delito(AbaterPolicial);assert(caso.nivel==5);
 delito(AbaterPolicial);delito(AbaterPolicial);delito(AbaterPolicial);assert(caso.nivel==5);
 delito(AbaterPolicial);assert(caso.nivel==6);
 cerr<<"Progressão estilo GTA, tetos por crime, furto discreto e resfriamento OK"<<endl;

 reset();definirEstrelas(1);simular(6);
 auto &u=caso.equipe[0];
 cerr<<"Despacho "<<u.ativa<<" distância "<<(u.p-pos).len()<<endl;
 assert(caso.nivel==1&&u.ativa);
 // A viatura continua no trânsito e avança entre decisões de visão.
 for(int j=0;j<4;j++){
  P antes=u.p;traffic.clear();atualizar(.01);
  assert(traffic.size()==1&&traffic.front().id==-1);
  assert((u.p-antes).len()>.01&&(u.p-antes).len()<.3);
 }
 double inicio=(u.p-pos).len();
 simular(30);assert((u.p-pos).len()<inicio-5);
 simular(180);
 cerr<<"Após abordagem "<<caso.nivel<<" "<<notice<<endl;
 assert(!caso.nivel&&notice.find("Presa")!=string::npos);
 reset();definirEstrelas(6);simular(80);assert(caso.nivel==6);
 int total=0;for(auto &v:caso.equipe)total+=v.ativa;
 cerr<<"Reforços "<<total<<endl;assert(total>=2&&total<=4);
 pos.x+=250;simular(60);assert(!caso.vista&&!caso.som&&caso.nivel==6);
 simular(520);assert(!caso.nivel&&notice.find("despistou")!=string::npos);
 reset();driving=false;pos=park+dir(angle).right()*2;definirEstrelas(1);
 u.ativa=true;u.p=park-dir(angle)*7;u.a=angle;
 simular(6);assert(u.aPe);
 simular(120);assert(!caso.nivel&&notice.find("Presa")!=string::npos);
 sessao();celular.fechar();pedalando=false;chooseGun(1);shoot();assert(!caso.nivel);definirEstrelas(1);
 assert(caso.nivel==1);
 bool avistou=false;
 int passosRua=0;
 for(;passosRua<2500&&caso.nivel;passosRua++){
  update(.01,0,0,false,false);
  avistou|=u.ativa&&caso.vista;
 }
 cerr<<"Resultado na rua "<<notice<<endl;
 assert(avistou&&!caso.nivel&&notice.find("Presa")!=string::npos);
 reset();definirEstrelas(3);
 u.ativa=true;u.p=pos-dir(angle)*16;u.a=angle;
 assert(observar(u,.25));
 u.a+=PI;assert(!observar(u,.25));
 P confirmado=caso.ultimo;
 pos=pos+dir(angle)*2;
 caso.despacho=10;
 simular(2);
 assert(!caso.vista&&(caso.ultimo-confirmado).len()<.001);
 u.a=angle;caso.semContato=2;modelo=1;
 for(int i=0;i<5;i++)assert(!observar(u,.25));
 assert(observar(u,.25));
 u.a+=PI;assert(!observar(u,.25)&&u.reconhecendo==0);
 u.a=angle;caso.semContato=3;caso.visao=0;modelo=0;
 simular(1);assert(caso.vista&&caso.semContato==0&&(caso.ultimo-pos).len()<.001);
 auto &outra=caso.equipe[1];outra.ativa=true;outra.p=u.p;outra.a=angle;
 P a=buscar(u,0,.05),b=buscar(outra,1,.05);
 assert((a-b).len()>5&&(a-pos).len()<=caso.raio()&&(b-pos).len()<=caso.raio());
 // O obstáculo do Gonzaga bloqueia o reconhecimento mesmo dentro do cone.
 u.p={747.3,4043.8};u.a=0;pos={771.3,4043.8};assert(!observar(u,.25));
 reset();definirEstrelas(1);u.ativa=u.aPe=true;u.p=pos-dir(angle)*35;
 u.agente=u.p+dir(angle)*9;P antes=u.agente;
 perseguir(u,.05,0);assert(u.aPe&&u.voltando&&(antes-u.agente).len()<=.29);
 cerr<<"Visão, posição conhecida, troca de carro, setores e retorno a pé OK"<<endl;
 reset();driving=false;park=pos-dir(angle)*25;
 people.clear();traffic.clear();vagas.clear();fleet.clear();motosRua.clear();motosEletricas.clear();
 definirEstrelas(1);u.ativa=u.aPe=u.vendo=true;
 // Uma viatura distante não limita quem está perseguindo a pé.
 P inicioAgente=pos+dir(angle)*8;
 u.p=pos+dir(angle)*40;u.agente=inicioAgente;u.ativa=u.aPe=u.vendo=true;
 u.rumoAgente=angle+PI;caso.vista=true;
 for(int j=0;j<4;j++){
  P antes=u.agente;traffic.clear();atualizar(.01);
  assert(u.aPe&&(u.agente-antes).len()>0&&(u.agente-antes).len()<.06);
 }
 for(int j=0;j<10;j++)perseguir(u,.05,0);
 assert(!u.voltando&&u.aPe&&(u.agente-pos).len()<7);
 u.movimento={};u.ritmo=0;
 u.agente=pos+dir(angle)*1.45;u.p=pos+dir(angle)*18;u.rumoAgente=angle+PI;
 u.espera=0;
 combater(u,0,.05);assert(!atirador(0)&&myHP==100&&u.ataque>0);
 for(int j=0;j<9;j++)combater(u,0,.05);
 assert(myHP==88&&u.golpe>0&&!u.clarao);
 definirEstrelas(2);assert(caso.nivel==2&&!atirador(0)&&atirador(1));
 outra.ativa=outra.aPe=outra.vendo=true;outra.agente=pos+dir(angle)*12;
 outra.p=pos+dir(angle)*21;outra.rumoAgente=angle+PI;
 P antesLado=outra.agente;
 for(int j=0;j<12;j++)perseguir(outra,.05,1);
 assert(abs((outra.agente-antesLado).dot(dir(angle).right()))>.3);
 outra.agente=antesLado;outra.rumoAgente=angle+PI;outra.movimento={};
 cerr<<"Perseguição longe da viatura e deslocamento lateral OK"<<endl;
 vagas.push_back({pos+dir(angle)*6,angle,0});
 for(int j=0;j<45;j++)combater(outra,1,.05);
 assert(myHP==88&&!outra.clarao&&!outra.ataque);
 vagas.clear();
 bool disparou=false;
 for(int j=0;j<160;j++){combater(outra,1,.05);disparou|=outra.clarao>0;}
 assert(disparou&&myHP<88);
 u.ativa=false;
 chooseGun(1);pe.inclinacao=0;roundsLeft[1]=12;cooldown=0;
 vagas.push_back({pos+dir(angle)*6,angle,0});shoot();assert(outra.vida==100);
 vagas.clear();
 for(int j=0;j<3;j++){cooldown=0;shoot();}
 assert(!outra.vida&&!outra.vendo&&outra.queda>0&&caso.nivel==3&&atirador(1));
 int vida=myHP;caso.despacho=10;simular(3);assert(myHP==vida&&!caso.vista);
 P abandonada=outra.p;
 assert(outra.semViatura&&traffic.empty()&&vagas.size()==1);
 simular(145);assert(!outra.ativa);
 encerrar(false);
 assert(vagas.size()==1&&vagas[0].tipo==tatica::tipo&&(vagas[0].p-abandonada).len()<.001);
 assert(!livreDeCarros(abandonada));
 pos=abandonada+dir(vagas[0].a).right()*1.86;
 assert(vagaPerto()==0);
 trocarCarro(0);assert(modelo==tatica::tipo&&(park-abandonada).len()<.001);
 iniciarTransito();
 for(int j=0;j<100;j++)estacionarCarro({pos+P{double(j),0},angle,tatica::tipo});
 assert(vagas.size()==vagasFixas+limiteExtras);
 iniciarTransito();
 cerr<<"Viatura estacionada após morte e fim da busca, colisão e limite de vagas OK"<<endl;
 reset();driving=false;park=pos-dir(angle)*25;
 definirEstrelas(1);u.ativa=u.aPe=u.vendo=true;u.agente=pos+dir(angle)*1.5;
 u.rumoAgente=angle+PI;u.p=pos+dir(angle)*9;u.espera=0;myHP=5;
 simular(12);assert(!caso.nivel&&myHP==100&&notice.find("Sem vida")!=string::npos);
 cerr<<"Cassetete, disparos, cobertura nos dois sentidos, queda e retorno à orla OK"<<endl;
 // A ronda e a viatura de perseguição transferem o carro uma única vez.
 for(int id:{0,-1}){
  reset();driving=false;vagas.clear();traffic.clear();fleet.clear();people.clear();
  P local=pos;park=pos+dir(angle)*20;pos=local+dir(angle).right()*1.86;
  if(id<0){
   definirEstrelas(1);u.ativa=u.aPe=true;u.p=local;u.a=angle;
   u.agente=local-dir(angle)*6;
  }
  traffic.push_back({local,angle,tatica::tipo,0,id});
  assert(tipoTomadaCarro()==2);acionarPorta();animarPorta(.84);
  assert(driving&&modelo==tatica::tipo&&caso.nivel==2&&people.empty());
  assert(u.ativa&&u.aPe&&u.semViatura);
  if(id<0)assert((u.agente-local).len()>5);
  atualizar(.01);
  for(auto &t:traffic)assert((t.p-local).len()>4);
 }
 cerr<<"Tomada de viaturas de ronda e perseguição OK"<<endl;
 reset();myID=1;delito(AbaterPolicial);assert(!caso.nivel);
 cerr<<"Perseguição, prisão, busca, fuga e isolamento da sala OK"<<endl;
}
