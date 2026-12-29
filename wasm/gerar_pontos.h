// Grava dados/pontos-onibus.txt: acha a guia de cada parada e um lugar livre na calçada.
void gerarPontos(){
 using namespace abrigos;
 todos.clear();quadras.clear(); // Os abrigos anteriores não podem barrar os novos.
 struct Parada{P p,f;string nome;};vector<Parada> paradas;
 for(auto &b:fleet)for(auto &l:b.parts)for(auto &stop:l.stops){
  P f=dir((l.sample(stop.at+2)-l.sample(stop.at-2)).angle()),p=l.sample(stop.at);
  bool existe=false;for(auto &q:paradas)if((q.p+q.f.right()*3.3-p-f.right()*3.3).len()<12)existe=true;
  if(!existe)paradas.push_back({p,f,stop.name});
 }
 auto rua=[](P p){return terreno::alturaSolo(p)<-.05;};
 auto guia=[&](P p,P r){
  double x=.6;while(x<11&&!rua(p+r*x))x+=.1; // A linha pode correr junto da guia.
  if(x>=11)x=.6;
  while(x<11&&rua(p+r*x))x+=.1;
  return x;
 };
 vector<P> obstaculos;
 for(auto &[k,c]:city){for(auto &s:c.trees)obstaculos.push_back(s.pts[0]);for(auto &s:c.lamps)obstaculos.push_back(s.pts[0]);}
 map<pair<int,int>,vector<P>> grade;for(P p:obstaculos)grade[chave(p)].push_back(p);
 auto livre=[&](const Abrigo &b,Medida m){
  double X=m.comprimento/2;
  for(double x=-X;;x+=.45){
   x=min(x,X);
   for(double y=-m.frente;;y+=.4){
    y=min(y,m.fundo);P q=b.mundo({x,y});
    if(rua(q)||blocked(q,.12))return false;
    for(auto &s:ciclovias)for(size_t i=1;i<s.pts.size();i++)if((closest(q,s.pts[i-1],s.pts[i])-q).len()<s.h/2+.1)return false;
    if(y>=m.fundo)break;
   }
   if(x>=X)break;
  }
  auto [i,j]=chave(b.p);
  for(int u=i-1;u<=i+1;u++)for(int w=j-1;w<=j+1;w++)for(P o:grade[{u,w}]){
   P q=b.local(o);if(abs(q.x)<X+.35&&q.y>-m.frente-.3&&q.y<m.fundo+.35)return false;
  }
  for(auto &s:viario::faixas)if((closest(b.p,s.a,s.b)-b.p).len()<X+1.6)return false;
  for(auto &o:todos)if((o.p-b.p).len()<X+medidas[o.tipo].comprimento/2+1)return false;
  return true;
 };
 auto colocarEm=[&](const Parada &s,int tipo,double desvio){
  Medida m=medidas[tipo];P r=s.f.right(),p=s.p+s.f*desvio;
  double x=guia(p,r),x0=guia(p-s.f*1.8,r),x1=guia(p+s.f*1.8,r);
  if(x>=11||abs(x1-x0)>1.4)return false;
  P f=dir((s.f*3.6+r*(x1-x0)).angle());
  for(double folga:{.45,.8,1.2}){
   Abrigo b{p+r*(max({x,x0,x1})+folga+m.frente),f.angle(),tipo,false};
   if(!livre(b,m))continue;
   // Calçada estreita fica só com a estaca, para sobrar passagem atrás do abrigo.
   if(tipo==Metal){bool passa=true;for(double u:{-1.5,-.5,.5,1.5})if(blocked(b.mundo({u,m.fundo+.55}),.4))passa=false;if(!passa)continue;}
   if(tipo==Vidro){b.lixeira=true;P q=b.mundo(lixo);if(rua(q)||blocked(q,.4))b.lixeira=false;for(P o:grade[chave(q)])if((o-q).len()<.7)b.lixeira=false;}
   todos.push_back(b);return true;
  }
  return false;
 };
 int n[4]={},semLugar=0;
 for(auto &s:paradas){
  auto tem=[&](initializer_list<const char*> v){return any_of(v.begin(),v.end(),[&](const char *t){return s.nome.find(t)!=string::npos;});};
  int tipo=Metal;
  // Avenidas da praia e Praça da Independência, como na notícia da Prefeitura.
  if(tem({"PRESIDENTE WILSON","VICENTE DE CARVALHO","BARTOLOMEU DE GUSM","SALDANHA DA GAMA","PRAÇA DA INDEPEND"}))tipo=Vidro;
  if(tem({"PRAÇA MAU"}))tipo=Maua;
  bool ok=false;
  for(double d:{-2.2,-3.2,-1.2,-4.4,-.2,1.2,-6.,2.8,-8.})if((ok=colocarEm(s,tipo,d)))break;
  if(ok&&tipo==Maua)for(double d:{-9.,-16.,6.,-23.,13.}){if(count_if(todos.begin(),todos.end(),[](auto &b){return b.tipo==Maua;})>=3)break;colocarEm(s,tipo,d);}
  if(!ok){
   for(double d:{0.,-1.5,1.5,-3.,3.,-5.,5.})if((ok=colocarEm(s,Estaca,d)))break;
   if(tipo==Vidro||tipo==Maua)cerr<<"Sem espaço para o abrigo: "<<s.nome<<" "<<s.p.x<<" "<<s.p.y<<endl;
  }
  if(!ok){semLugar++;cerr<<"Sem lugar: "<<s.nome<<" "<<s.p.x<<" "<<s.p.y<<endl;}
 }
 ofstream out("dados/pontos-onibus.txt");out<<fixed;
 for(auto &b:todos){n[b.tipo]++;out<<b.tipo<<setprecision(2)<<" "<<b.p.x<<" "<<b.p.y<<setprecision(4)<<" "<<b.a<<" "<<b.lixeira<<"\n";}
 cerr<<paradas.size()<<" paradas: "<<n[Vidro]<<" de vidro, "<<n[Maua]<<" verdes, "<<n[Metal]<<" metálicos, "<<n[Estaca]<<" estacas, "<<semLugar<<" sem lugar"<<endl;
}
