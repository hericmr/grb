// ./santos --teste-moradores [fotos]: confere os dados, a rotina e as reações. Grava /tmp/morador-*.png.
int testarMoradores(const string &modo){
 using namespace moradores;fotoComGente=true;
 driving=pedalando=false;elapsed=20;weapon=0;people.clear();traffic.clear();refreshPeople=1e9;preparar();
 int total=0,semLugar=0;for(auto &l:lugares){semLugar+=l.marco<0;total+=l.gente.size();if(l.marco>=0)situar(l);}
 cerr<<lugares.size()<<" lugares, "<<total<<" moradores"<<endl;assert(!semLugar&&total>50);
 for(int a=0;a<totalAcoes;a++)for(int k=0;k<40;k++){auto q=quadro(a,k/40.,k%8);for(int i:{0,1})assert(isfinite(q.p.coxa[i]+q.p.braco[i]+q.e.abre[i]+q.giro));}
 if(modo=="acoes"){ // Catálogo: cada ação em quatro momentos
  P chao;int folha=0; // Um trecho aberto perto do Vicente de Carvalho
  {P c=lugarDe("vicente-de-carvalho").centro;bool achou=false;
   for(double r=30;r<200&&!achou;r+=6)for(int k=0;k<24&&!achou;k++){P q=c+dir(k*PI/12)*r;bool livre=true;for(double x=-2;x<=14&&livre;x+=1)for(double y=-7;y<=7&&livre;y+=1)livre=!blocked(q+P{x,y},.4);if(livre){chao=q;achou=true;}}
   assert(achou);cerr<<"Catálogo em "<<chao.x<<" "<<chao.y<<endl;}
  const char *so=getenv("ACAO");
  for(int a=0;a<totalAcoes;a+=1){
   if(so&&nomes[a]!=string(so))continue;
   if(a==Voar||a==Cao)continue;
   pos=chao;angle=camAngle=0;elapsed=100;
   static vector<pair<int,int>> quem;quem={{trajes::achar("cavaquinista"),0}};
   lugares.clear();lugares.push_back({});auto &l=lugares.back();l.marco=0;l.centro=chao+P{4.5,0};l.giro=marcos::tabela[0].giro;l.escala=1;l.raio=5;
   P guardado=marcos::tabela[0].centro;marcos::tabela[0].centro=l.centro;marcos::mudancas++;l.escala=marcos::estado[0].escala;
   for(int k=0;k<5;k++){Morador m;m.look=trajes::todos().size()?pessoas::primeiroTraje+(a*5+k*7)%int(trajes::todos().size()):1;m.acao=a;m.objeto=-1;completar(m,k);m.fase=k/5.-fmod(elapsed/periodos[a],1.)+1;m.v=k%2+(k/2)*2;m.p=chao+P{4.6,(k-2)*1.5};m.rota={m.p};m.rumo=PI-.5+.25*k;l.gente.push_back(m);}
   for(int i=0;i<4;i++)world(W,H,0,true,1.3,.05);capture(W,H,string("/tmp/acao-")+(folha<10?"0":"")+to_string(folha)+".png");folha++;marcos::tabela[0].centro=guardado;marcos::mudancas++;
  }
  return 0;
 }
 if(modo=="cenas"){ // Fotos em coordenadas do lugar, de /tmp/cenas.txt: SLUG X Y OLHA_X OLHA_Y ALTURA DECLIVE SEGUNDOS SAIDA.png
  ifstream in("/tmp/cenas.txt");string slug,saida;double x,y,u,v,h,d,t;
  while(in>>slug>>x>>y>>u>>v>>h>>d>>t>>saida){
   auto &l=lugarDe(slug);assert(l.marco>=0);pos=marcos::localDe(l.marco,{x,y});angle=camAngle=(marcos::localDe(l.marco,{u,v})-pos).angle();
   P aqui=pos;pos=pos-dir(angle)*0;elapsed=t;for(int i=0;i<60;i++){elapsed+=.05;atualizar(.05);}pos=aqui;
   for(int i=0;i<6;i++)world(W,H,0,true,h,d);
   auto medir=[&]{vector<double> ms;for(int i=0;i<9;i++){auto a=chrono::steady_clock::now();elapsed+=.016;world(W,H,0,true,h,d);glFinish();ms.push_back(chrono::duration<double,milli>(chrono::steady_clock::now()-a).count());}sort(ms.begin(),ms.end());return ms[4];};
   capture(W,H,saida);for(int i=0;i<(getenv("AQUECER")?atoi(getenv("AQUECER")):0);i++){elapsed+=.13;world(W,H,0,true,h,d);}double com=medir();vector<Morador> guardados;swap(guardados,l.gente);double sem=medir();swap(guardados,l.gente);
   cout<<pos.x<<" "<<pos.y<<" "<<angle<<" "<<saida<<" "<<com<<" ms com moradores, "<<sem<<" ms sem"<<endl;
  }
  return 0;
 }
 if(!modo.empty()){ // Mapa do que está livre, no eixo do lugar: --teste-moradores SLUG. Um caractere por metro.
  auto &l=lugarDe(modo);assert(l.marco>=0);auto &q=marcos::tabela[l.marco];
  int R=int(min(l.raio,getenv("RAIO")?atof(getenv("RAIO")):40.));for(int y=R;y>=-R;y--){printf("%4d ",y);for(int x=-R;x<=R;x++)putchar(x==0&&y%5==0?'+':blocked(marcos::localDe(l.marco,P{double(x),double(y)}),.25)?'#':'.');puts("");}(void)q;return 0;
 }
 // Um dia curto em cada lugar: ninguém entra em parede e quem anda anda.
 int presos=0;double pior=0;
 for(auto &l:lugares){
  if(l.gente.empty())continue;
  pos=l.centro+P{60,0};vector<P> antes;for(auto &m:l.gente)antes.push_back(m.p);
  for(double t=0;t<14;t+=.05){elapsed+=.05;atualizar(.05);}
  for(size_t i=0;i<l.gente.size();i++){
   auto &m=l.gente[i];
   if(m.andando()&&(m.p-antes[i]).len()<.5&&m.pausa<=0)cerr<<l.slug<<" morador "<<i<<" não andou"<<endl;
   if(m.andando()&&!m.canoa)for(size_t k=1;k<m.rota.size();k++)for(double u=0;u<=1;u+=.02){P q=m.rota[k-1]+(m.rota[k]-m.rota[k-1])*u;if(blocked(q,.2)){presos++;cerr<<l.slug<<" trecho "<<k<<" do morador "<<i<<" ("<<trajes::de(m.look)->nome<<") bate em "<<m.local[k-1].x+(m.local[k].x-m.local[k-1].x)*u<<" "<<m.local[k-1].y+(m.local[k].y-m.local[k-1].y)*u<<endl;break;}}
   if(m.acao!=Voar&&!m.canoa&&!sentado(m.acao)&&!m.andando()&&!m.cotaFixa&&blocked(m.p,.15)){presos++;cerr<<l.slug<<" morador "<<i<<" ("<<(trajes::de(m.look)?trajes::de(m.look)->nome:"?")<<") dentro de algo em "<<m.local[0].x<<" "<<m.local[0].y;
    [&]{for(double r=.25;r<4;r+=.25)for(int k=0;k<16;k++){P d=dir(k*PI/8)*r;if(!blocked(m.p+d,.3)){double g=marcos::tabela[l.marco].giro;(void)g;cerr<<" livre a "<<r<<" m, rumo relativo "<<remainder(k*PI/8-m.frente,2*PI)*180/PI;return;}}}();cerr<<endl;}
  }
 }
 // Reações: conversa, tiro e volta.
 auto &l=lugarDe("ilha-diana");auto &m=l.gente[5];P d=dir(m.frente);
 pos=m.p+d*1.6;angle=camAngle=(m.p-pos).angle();until=0;l.silencio=0;for(int i=0;i<40;i++){elapsed+=.02;atualizar(.02);}
 assert(l.silencio>elapsed&&!notice.empty());cerr<<"Fala: "<<notice<<endl;
 pos=m.p+d*6;angle=camAngle=(m.p-pos).angle();pe={};weapon=1;roundsLeft=capacity;cooldown=reloadTime=0;size_t antes=people.size();pe.inclinacao=0;shoot();weapon=0;
 int fora=0;for(auto &x:l.gente)fora+=x.estado!=Morador::Normal;cerr<<"Tiro: "<<fora<<" fugiram, "<<people.size()-antes<<" viraram pedestres"<<endl;assert(fora>4&&people.size()>antes&&people.back().look>=pessoas::primeiroTraje);
 bool ferido=false;for(auto &w:people)ferido|=w.vida<100;assert(ferido);
 pos=l.centro+P{170+l.raio-1,0};pos=pos+P{-30,0};for(auto &x:l.gente)x.t=100;people.clear();for(int i=0;i<30;i++){elapsed+=.05;atualizar(.05);}
 fora=0;for(auto &x:l.gente)fora+=x.estado!=Morador::Normal;assert(!fora);
 (void)pior;cerr<<presos<<" posições ruins"<<endl;policia::encerrar(false);
 return presos?1:0;
}
