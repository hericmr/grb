// PMs de bicicleta. Rondam a ciclovia em dupla e entram na perseguição pedalando.
// Incluído dentro de namespace policia. Usam as posições 4 e 5 da equipe.
constexpr int primeiraBike=4,primeiroBloqueio=6,primeiraGuarda=8;
constexpr double vistaBike=46,radioBike=74,velocidadeBike=9.3;
Unidade *recrutarBike(size_t i){
 for(int k=primeiraBike;k<primeiroBloqueio;k++){
  auto &u=caso.equipe[k];if(u.ativa)continue;
  Ciclista c=ciclistas[i];ciclistas.erase(ciclistas.begin()+i);
  u={};u.ativa=u.semViatura=u.bike=true;
  u.p=c.p;u.a=c.f.angle();u.v=abs(c.vel);u.pedalada=c.fase;u.via=int(c.via);u.capacete=capacetePM;
  return &u;
 }
 return nullptr;
}
void descerDaBike(Unidade &u){
 if(!u.bike)return;
 u.bike=false;u.aPe=true;u.agente=u.p;u.rumoAgente=u.a;u.movimento={};u.ritmo=0;u.v=0;
 // Solta a bicicleta no chão da rua. O jogador pode pegar.
 Ciclista b{0,0,0,u.pedalada,0,u.p,dir(u.a)};b.policial=true;
 P r=dir(u.a).right();
 for(int s:{1,-1})if(passagem(u.p+r*(s*.8),u)){u.agente=u.p+r*(s*.8);break;}
 if(montariasParadas.size()>=24)montariasParadas.erase(montariasParadas.begin());
 EstiloMontaria e;e.roubada=true;montariasParadas.push_back({b,e});
}
// Quem viu o jogador ou ouviu o rádio por perto larga a ronda.
void chamarBikes(){
 auto &c=caso;
 for(size_t i=0;i<ciclistas.size();i++){
  auto &b=ciclistas[i];if(!b.policial||b.queda>0)continue;
  double d=(b.p-pos).len();
  bool viu=d<vistaBike&&(d<8||(pos-b.p).dot(b.f)>d*.1)&&livre(b.p,pos);
  bool radio=c.semContato<2.5&&(b.p-c.ultimo).len()<radioBike;
  if(!viu&&!radio)continue;
  if(!recrutarBike(i))return;
  i--;
 }
}
void pedalarPM(Unidade &u,P alvo,double dt,bool varrer){
 double dist=(alvo-u.p).len();
 bool rapido=(driving||pedalando||aBordo>=0)&&abs(speed)>2.5;
 if(!varrer&&u.vendo&&!rapido&&dist<6.5){descerDaBike(u);return;}
 double curvaMax;P mira=guiar(u,alvo,dt,curvaMax);
 double curva=remainder((mira-u.p).angle()-u.a,2*PI);
 double alvoV=varrer?5.2:min(velocidadeBike,2.+sqrt(max(0.,dist-1.6)*7));
 if(abs(curva)>.7)alvoV=min(alvoV,3.4);
 u.v+=clamp(alvoV-u.v,-dt*7,dt*3.4);
 double giro=dt*clamp(9./max(1.,u.v),.9,3.);
 double a=u.a+clamp(curva,-giro,giro),passo=u.v*dt;
 for(double g:{0.,.4,-.4,.85,-.85,1.4,-1.4}){
  P f=dir(a+g),q=u.p+f*passo;
  if(blocked(q+f*.7,.3)||!passagem(q+f*.6,u))continue;
  u.p=q;u.pedalada+=passo;u.parada=max(0.,u.parada-dt);
  u.inclinacao+=(clamp(remainder(a+g-u.a,2*PI)/max(dt,.001)*u.v*.09,-.4,.4)-u.inclinacao)*min(1.,dt*6);
  u.a=g?u.a+clamp(remainder(a+g-u.a,2*PI),-dt*4,dt*4):a;
  return;
 }
 u.v=0;u.parada+=dt;u.a+=(curva>0?1:-1)*dt*1.8;
 if(u.parada>1.2)descerDaBike(u); // Segue a pé onde a bicicleta não passa.
}
void desenharBikePM(const Unidade &u){
 Ciclista c{0,0,0,u.pedalada,0,u.p,dir(u.a)};
 c.policial=true;c.inclinacao=u.inclinacao;c.pedal=remainder(u.pedalada*1.35,2*PI);
 desenharBike(c,false,true);
}
// Quem sobrou volta a rondar a mesma ciclovia.
void devolverBike(Unidade &u){
 if(!u.ativa||!u.vida||u.via<0||u.via>=int(vias.size()))return;
 auto &via=vias[u.via];P q=u.origem();double melhor=1e9,s=0;
 for(size_t i=1;i<via.pontos.size();i++){
  P c=closest(q,via.pontos[i-1],via.pontos[i]);
  if((c-q).len()<melhor){melhor=(c-q).len();s=via.metros[i-1]+(c-via.pontos[i-1]).len();}
 }
 Ciclista c{size_t(u.via),s,4.6,0,0,{},{}};c.policial=true;
 posicionarCiclista(c);ciclistas.push_back(c);u.ativa=false;
}
void devolverBikes(){for(auto &u:caso.equipe)devolverBike(u);}
// Repõe, longe do jogador, as duplas que saíram de serviço.
void reporRonda(){
 if(proximaRonda>elapsed+60)proximaRonda=elapsed;
 if(elapsed<proximaRonda||caso.nivel)return;
 proximaRonda=elapsed+45;
 map<size_t,int> faltam;
 for(auto &c:rondasPM)faltam[c.via]++;
 for(auto &c:ciclistas)if(c.policial)faltam[c.via]--;
 for(auto &c:rondasPM){
  if(faltam[c.via]<=0||(c.p-pos).len()<160)continue;
  ciclistas.push_back(c);faltam[c.via]--;
 }
}
// O PM derrubado da própria bicicleta continua a pé.
void tomarBike(P agente,double rumo,int via){
 delito(AgredirPolicial);
 for(int k=primeiraBike;k<primeiroBloqueio;k++){
  auto &u=caso.equipe[k];if(u.ativa)continue;
  u={};u.ativa=u.aPe=u.semViatura=true;u.p=u.agente=agente;u.rumoAgente=rumo;u.via=via;u.capacete=capacetePM;u.espera=1.2;return;
 }
}
