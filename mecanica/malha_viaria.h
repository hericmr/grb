// Dados compactos gerados por gerar_fluxo.py. Índice por região de 128 m.
namespace viario {
struct Trecho {int de,ate;short ritmo,faixa;};
struct No {P p;vector<int> saidas;};
struct Faixa {
 P a,b;
 bool sinal;
 vector<double> pintura;
 P meio()const{return (a+b)*.5;}
 double fase()const{return fmod(elapsed+abs(int(a.x/40)+int(a.y/40))*7,42.);}
 bool vermelho()const{return sinal&&fase()>=24;}
 bool podeCruzar()const{return !sinal||(fase()>=26&&fase()<30);}
};
vector<No> nos;
vector<Trecho> ruas;
vector<Faixa> faixas;
// A Ponte Pênsil tem uma pista só. O trânsito automático não entra nela nem nas
// ruas que só levam a ela. O jogador e a polícia passam.
vector<char> fechadas;
void fecharPonte();
map<pair<int,int>,vector<int>> setores;
vector<int> proximas;
void carregar(){
 if(!nos.empty())return;
 ifstream arq("dados/fluxo.bin",ios::binary);
 auto ler=[&](auto &valor){
  if(!arq.read(reinterpret_cast<char*>(&valor),sizeof(valor)))throw runtime_error("Falha lendo dados/fluxo.bin");
 };
 unsigned n,e,m;ler(n);ler(e);ler(m);
 if(n>200000||e>500000||m>10000)throw runtime_error("Grafo viário inválido");
 nos.resize(n);ruas.resize(e);
 auto ponto=[&](){float x,y;ler(x);ler(y);return P{x,y};};
 for(auto &no:nos)no.p=ponto();
 static_assert(sizeof(Trecho)==12);
 for(unsigned i=0;i<e;i++){
  auto &r=ruas[i];ler(r);
  auto &a=nos.at(r.de);P b=nos.at(r.ate).p;
  a.saidas.push_back(i);
  double len=(b-a.p).len();
  if(len<8)continue;
  int k=1+int(len/80);
  for(int j=0;j<k;j++){
   P p=a.p+(b-a.p)*((j+.5)/k);
   setores[{int(floor(p.x/128)),int(floor(p.y/128))}].push_back(i);
  }
 }
 for(unsigned i=0;i<m;i++){
  P a=ponto(),b=ponto();int sinal;ler(sinal);
  Faixa faixa{a,b,sinal!=0,{}};
  // A travessia inclui as rampas. Pinte só onde há pista sob a faixa.
  P meio=faixa.meio(),f=dir((b-a).angle());
  for(double x=-(b-a).len()*.5+.9;x<(b-a).len()*.5-.5;x+=.86){
   P q=meio+f*x;
   if(canalCollision(q,1.35))continue;
   bool pista=false;
   for(int u=int(q.x/64)-2;u<=int(q.x/64)+2&&!pista;u++)
    for(int v=int(q.y/64)-2;v<=int(q.y/64)+2&&!pista;v++){
     auto it=city.find({u,v});if(it==city.end())continue;
     for(auto &linha:it->second.lines){
      P inicio=linha.pts.front(),fim=linha.pts.back(),d=fim-inicio;
      if(abs(d.dot(f))<d.len()*.72&&(closest(q,inicio,fim)-q).len()<linha.h*.5-.45){pista=true;break;}
     }
    }
   if(pista)faixa.pintura.push_back(x);
  }
  faixas.push_back(std::move(faixa));
 }
 fecharPonte();
}
void fecharPonte(){
 fechadas.assign(ruas.size(),0);
 auto direcao=[](const Trecho &r){return dir((nos[r.ate].p-nos[r.de].p).angle());};
 vector<int> fila;
 for(size_t i=0;i<ruas.size();i++){
  auto &r=ruas[i];
  if(!ponte_pensil::vao((nos[r.de].p+nos[r.ate].p)*.5))continue;
  r.faixa=0;fechadas[i]=1;fila.push_back(int(i));
 }
 // Volta pelas ruas que ficaram sem saída por causa do bloqueio.
 while(!fila.empty()){
  int no=ruas[fila.back()].de;fila.pop_back();
  for(size_t i=0;i<ruas.size();i++){
   auto &r=ruas[i];if(r.ate!=no||fechadas[i])continue;
   bool livre=false;
   for(int j:nos[no].saidas)if(!fechadas[j]&&ruas[j].ate!=r.de&&direcao(r).dot(direcao(ruas[j]))>=-.7)livre=true;
   if(!livre){fechadas[i]=1;fila.push_back(int(i));}
  }
 }
}
void atualizarFaixas(){
 proximas.clear();
 for(size_t i=0;i<faixas.size();i++){
  P d=faixas[i].meio()-pos;
  if(d.dot(d)<160*160)proximas.push_back(int(i));
 }
}
void desenharFaixas(){
 if(online())return;
 for(int id:proximas){
  auto &s=faixas[id];P p=s.meio(),d=s.b-s.a;
  if(!campo.dentro(p,85)||!campo.visivel(p,d.len()*.5+3))continue;
  P f=dir(d.angle()),r=f.right();
  glPushMatrix();relevo::apoiar(p,f.angle());
  for(double x:s.pintura)
   box(x,0,.026,.42,2.6,.014,0xf1efe4);
  glPopMatrix();
  if(!s.sinal)continue;
  for(int lado:{-1,1}){
   P poste=p+f*(lado*d.len()*.5)+r*(lado*1.7);
   glPushMatrix();glTranslated(poste.x,poste.y,relevo::altura(poste));
   box(0,0,0,.085,.085,2.9,0x505864);box(0,0,2.35,.32,.32,.87,0x212735);
   int ligada=s.vermelho()?0:s.fase()>=21?1:2;
   int cores[]={0xff2424,0xffba16,0x35ef69};
   for(int j=0;j<3;j++)box(0,0,2.97-j*.26,.34,.34,.17,ligada==j?cores[j]:0x383b41);
   glPopMatrix();
  }
 }
}
}
