void testarFluxo(){
 using namespace viario;
 assert(!ruas.empty()&&!faixas.empty());
 for(auto &r:ruas)assert(r.de!=r.ate&&r.ritmo>0);
 auto sinal=find_if(faixas.begin(),faixas.end(),[](const Faixa &s){return s.sinal;});
 assert(sinal!=faixas.end());
 proximas={int(sinal-faixas.begin())};
 P f=dir((sinal->b-sinal->a).angle()).right(),antes=sinal->meio()-f*19;
 elapsed=42-sinal->fase();
 assert(limiteSinal(antes,f)==60&&!sinal->podeCruzar());
 elapsed+=27;
 assert(abs(limiteSinal(antes,f)-14.5)<.01&&sinal->podeCruzar());
 assert(!calcadas::seguro(antes,f,15,sinal->a,sinal->b));
 assert(calcadas::seguro(antes,f,0,sinal->a,sinal->b));
 // Teste em separado para não depender de encontros aleatórios na rua.
 people={{{0,0},{1,0},5,0,1,0,0,0,1},{{1.3,0},{-1,0},5,0,1,0,0,0,2}};
 for(int i=0;i<100&&!people[0].conversa;i++)calcadas::interagir(people[0]);
 assert(people[0].conversa&&people[1].conversa&&people[1].pause==people[0].pause);
 calcadas::fugir(people[0],{-1,0},3);
 assert(people[0].panic==3&&!people[0].conversa&&!people[0].pause&&people[0].f.x<0);
 // Regressão de duas filas que se bloqueavam mutuamente na orla.
 people.clear();iniciarTransito();park=pos;elapsed=refreshPeople=0;
 int circulando=0;
 for(int k=0;k<1800;k++){
  elapsed+=.066;
  moverTransito(.066,{pos},true);moverMotos(.066,{pos},true);
  moveBuses(.066);updatePeople(.066);
  if(k>=1650)for(auto &t:traffic)if(t.v>1)circulando++;
 }
 cerr<<"Média de carros em movimento nos últimos 10 s: "<<circulando/150.<<endl;
 assert(circulando>150*3);
 int totalTravessias=0;
 // Nem todo sorteio leva alguém a atravessar em 30 s. Três sorteios fixos evitam depender da sorte.
 const P partida=pos;
 for(unsigned semente:{1u,2u,3u})for(P bairro:{partida,P{1129,4388},P{759,4010}}){
  randomStreet.seed(semente);
  pos=bairro;park=pos;people.clear();iniciarTransito();
  refreshPeople=elapsed;campo.definir(pos,2,pos+P{10,0},1,60,16./9);
  int mudancas=0,ativos=0,conversas=0,atravessando=0,freando=0;
  array<int,38> ultimas;ultimas.fill(-1);
  auto inicio=chrono::steady_clock::now();
  for(int k=0;k<600;k++){
   elapsed+=.05;
   moverTransito(.05,{pos},true);
   updatePeople(.05);
   assert(traffic.size()<=16&&people.size()<=limiteLocal);
   for(auto &v:traffic){
    auto &c=condutores[v.id];
    assert(isfinite(v.p.x)&&isfinite(v.p.y)&&v.v>=0&&v.v<17);
    if(ultimas[v.id]>=0&&ultimas[v.id]!=c.via&&ruas[ultimas[v.id]].ate==ruas[c.via].de)mudancas++;
    ultimas[v.id]=c.via;
    if(c.freio)freando++;
    if(c.v>1)ativos++;
   }
   for(auto &w:people){conversas+=w.conversa;atravessando+=w.cruzando;}
  }
  double ms=chrono::duration<double,milli>(chrono::steady_clock::now()-inicio).count()/600;
  cerr<<pos.x<<","<<pos.y<<" | "<<traffic.size()<<" carros, "<<people.size()<<" pedestres | transições "<<mudancas
      <<" | amostras de movimento "<<ativos<<", frenagem "<<freando<<", conversa "<<conversas<<", travessia "<<atravessando<<" | "<<ms<<" ms/passo"<<endl;
  assert(ativos>100&&mudancas>0);
  totalTravessias+=atravessando;
 }
 assert(totalTravessias>0);
 people.clear();fleet.clear();refreshPeople=elapsed+100;
 Walker alvo{};alvo.p=pos;alvo.f={1,0};alvo.look=1;
 people.assign(limiteLocal,alvo);
 people.front().p.x+=100;
 adicionarOcupante(alvo);
 assert(people.size()==limiteLocal&&(people.front().p-pos).len()<.01);
 people.assign(3,alvo);
 ferir(people[0],Cabeca,1);
 atropelar(people[1],pos,0,14);
 atropelar(people[2],pos,0,5);
 assert(!people[0].vida&&!people[1].vida&&people[2].vida);
 updatePeople(10);
 assert(people.size()==1&&people.front().vida&&!people.front().fallen);
 people.clear();
 ciclistas.resize(1);motosRua.resize(1);motosEletricas.resize(1);
 ciclistas.front().p=motosRua.front().p=motosEletricas.front().p=pos;
 impactoPessoas(pos,0,18);
 moverBicicletas(10);moverMotos(10,{},true);
 assert(ciclistas.empty()&&motosRua.empty()&&motosEletricas.empty());
 cerr<<"Mortes definitivas e recuperação de queda leve OK"<<endl;
 cerr<<"Fluxo OK"<<endl;
}
