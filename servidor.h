// A sala controla os ônibus, os pedestres, os danos e o retorno dos jogadores.
struct Client:Remote{
 Link wire;double joined=0,ready=0,respawn=0,shield=0;
 int generation=0,appearance=0;bool placed=false;
};
array<Client,MAX_PLAYERS> clients;
vector<P> centers;
bool nearPlayers(P p,double r){
 for(P q:centers)if((p-q).len()<r)return true;
 return false;
}
void broadcast(const string &line){
 for(auto &c:clients)if(!c.name.empty())c.wire.output+=line;
}
void spawnAtBeach(Client &c){
 c.motorista=-1;
 c.hp=100;c.wheel=true;c.gun=0;c.v=0;c.generation++;
 c.p=along(798-c.id*7.5,c.a);c.p=c.p+dir(c.a).right()*2.48;
 c.carPos=c.p;c.carAngle=c.a;c.shield=elapsed+2;
 ostringstream out;out<<fixed<<setprecision(4)<<"SPAWN "<<c.generation<<" ";c.write(out);
 c.wire.output+=out.str()+"\n";
}
void serverFire(Client &c,double reach,double inc,double elev,bool fp=false){
 Mira m(c.p,c.a,inc,elev,fp);
 if(!c.hp||c.wheel||!c.gun||elapsed<c.ready)return;
 c.ready=elapsed+max(.075,armas::modelos[c.gun].intervalo-.04);c.shield=0;
 reach=min(reach,armas::modelos[c.gun].alcance);
 P f=dir(c.a);
 for(double t=.55;t<reach;t+=.38){
  P q=m.ponto(t);
  bool solid=blocked(q,.07)&&!canalCollision(q,.08);
  for(auto &bus:fleet)if(overlaps(q,bus,0)){solid=true;break;}
  for(auto &other:clients)if(!other.name.empty()&&!other.wheel&&(q-other.carPos).len()<1.5)solid=true;
  if(solid){reach=t;break;}
 }
 Client *hit=nullptr;Walker *ped=nullptr;Acerto golpe=Errou;
 for(auto &o:clients)if(!o.name.empty()&&o.id!=c.id&&o.hp){
  P d=o.p-c.p;double t=d.dot(f);
  if(t>.25&&t<reach&&m.altura(t)>=0&&m.altura(t)<=1.95&&abs((o.p-m.ponto(t)).dot(f.right()))<(o.wheel?1.27:.47)+.009*t){hit=&o;reach=t;}
 }
 for(auto &w:people)if(!w.boarded&&w.fallen<=0){
  P d=w.p-c.p;double t=d.dot(f);
  if(t>.5&&t<reach)if(auto acerto=localizar(w,m,t)){ped=&w;reach=t;hit=nullptr;golpe=acerto;}
  if(d.len()<32)calcadas::fugir(w,d,4.6);
 }
 if(ped){
  golpe=ferir(*ped,golpe,c.gun);
  c.wire.output+="HIT\n";
 }
 Client *ferido=nullptr;
 if(hit&&elapsed>=hit->shield){
  hit->hp=max(0,hit->hp-armas::modelos[c.gun].dano);
  c.wire.output+="HIT\n";
  double t=(hit->p-c.p).dot(f),k=escalaPessoa(hit->id*7),z=m.altura(t)/k;
  golpe=!hit->wheel?Corpo:Errou;
  // O tiro que derruba, na altura da cabeça, pode arrancá-la também em jogadores.
  if(golpe&&!hit->hp&&z>=1.5&&z<=1.85&&abs((hit->p-m.ponto(t)).dot(f.right()))<=.16*k)golpe=arrancaNoTiro(c.gun)?Decapitado:Cabeca;
  if(golpe)ferido=hit;
  if(!hit->hp){c.score++;hit->v=0;hit->respawn=elapsed+3;broadcast("KO "+c.name+" "+hit->name+"\n");}
 }
 P target=m.ponto(reach);
 ostringstream msg;msg<<fixed<<setprecision(4)<<"SHOT "<<c.id<<" "<<c.p.x<<" "<<c.p.y<<" "<<target.x<<" "<<target.y<<" "<<m.altura(reach)<<" "<<golpe;
 if(ped)msg<<" "<<ped->look<<" "<<ped->p.x<<" "<<ped->p.y;
 if(ferido)msg<<" "<<(ferido->id?ferido->id*7:lookJogadorZero)<<" "<<ferido->p.x<<" "<<ferido->p.y;
 msg<<"\n";
 broadcast(msg.str());
}
bool request(Client &c,const string &line,const string &pin){
 istringstream in(line);string cmd;in>>cmd;
 if(c.name.empty()){
  string key,n;int appearance=0;
  if(cmd!="SANTOS1"||!(in>>key>>n)||key!=pin||!goodName(n))return false;
  if(in>>appearance)if(appearance<0||appearance>=8)return false;
  for(auto &other:clients)if(other.name==n)return false;
  c.name=n;c.appearance=appearance;c.wire.output+="WELCOME "+to_string(c.id)+"\n";spawnAtBeach(c);
  broadcast("JOIN "+n+"\n");return true;
 }
 int generation;
 if(!(in>>generation))return false;
 if(!c.hp||generation!=c.generation)return true;
 if(cmd=="RIDE"){
  int id;if(!(in>>id)||id< -1||id>=MAX_PLAYERS)return false;
  if(c.motorista>=0){
   if(id==-1&&c.motorista<MAX_PLAYERS&&abs(clients[c.motorista].v)<=1.5)c.motorista=-1;
   else c.wire.output+="BUSY\n";
   return true;
  }
  bool livre=id>=0&&id!=c.id&&!c.wheel&&id<MAX_PLAYERS;
  for(auto &outro:clients)if(!outro.name.empty()&&outro.motorista==id)livre=false;
  if(livre){
   auto &d=clients[id];
   if(!d.name.empty()&&d.hp&&d.wheel&&abs(d.v)<=1.5&&(c.p-d.p).len()<4){
    c.motorista=id;c.gun=0;return true;
   }
  }
  c.wire.output+="BUSY\n";return true;
 }
 if(c.motorista>=0)return true;
 if(cmd=="POSE"){
  Pose next;if(!next.read(in))return false;
  static_cast<Pose&>(c)=next;
 }else if(cmd=="FIRE"){
  double range;if(!(in>>range)||!(range>=0&&range<=100))return false;
  double inc=0,elev=0;
  in>>ws;
  int fp=0;
  if(!in.eof()){
   if(!(in>>inc>>elev))return false;
   in>>ws;if(!in.eof()&&(!(in>>fp)||fp!=1))return false;
   if(!(inc>=(fp?-1.35:-.46)&&inc<=(fp?1.35:.62)&&elev>=(fp?-.4:-.28)&&elev<=1.5))return false;
  }
  serverFire(c,range,inc,elev,fp);
 }else return false;
 return true;
}
string sharedSnapshot(bool buses){
 ostringstream out;out<<fixed<<setprecision(4)<<"FRAME "<<elapsed<<"\n";
 for(auto &c:clients)if(!c.name.empty()){
  out<<"PLAYER "<<c.id<<" "<<c.name<<" "<<c.hp<<" "<<c.score<<" "<<c.appearance<<" ";c.write(out);out<<" "<<c.motorista<<"\n";
 }
 if(buses){
  out<<setprecision(2)<<"BUS";
  for(auto &b:fleet)out<<" "<<b.index<<" "<<b.at<<" "<<b.velocity<<" "<<b.wait<<" "<<b.next;
  out<<"\n";
 }
 return out.str();
}
string walkersFor(P at){
 ostringstream out;out<<fixed<<setprecision(2)<<"WALK";
 for(auto &w:people)if(!w.boarded&&(w.p-at).len()<100)
  out<<" "<<w.p.x<<" "<<w.p.y<<" "<<w.f.angle()<<" "<<fmod(w.phase,6.28318)<<" "<<w.look<<" "<<(w.pause>0)<<" "<<(w.panic>0)<<" "<<((w.semCabeca?2:int(w.fallen>0))+10*int(round(w.impulso.z*100)));
 return out.str()+"\n";
}
void simulateRoom(int &cycle){
  if(centers.empty()){people.clear();return;}
  for(auto &c:clients)if(!c.name.empty()&&c.motorista>=0){
   auto &d=clients[c.motorista];
   if(!c.hp||!d.hp||d.name.empty()||!d.wheel){c.motorista=-1;continue;}
   c.p=d.p;c.a=d.a;c.v=d.v;
  }
  pos=centers.front();
  moveBuses(.05);
  // Veículos controlados pelos jogadores também derrubam pedestres na sala.
  for(auto &c:clients)if(!c.name.empty()&&c.hp&&c.wheel&&abs(c.v)>2.5)
   for(auto &w:people)if(!w.boarded&&!w.fallen&&pertoDaLataria(w.p,c.p,c.a,.22)){
    atropelar(w,c.p,c.a,c.v);
    if(auto golpe=gravidadeImpacto(c.v)){
     ostringstream msg;
     msg<<"IMPACT "<<w.p.x<<" "<<w.p.y<<" "<<w.f.angle()<<" "<<w.look<<" "<<golpe<<"\n";
     broadcast(msg.str());
    }
   }
  if(cycle%14==0)for(P p:centers){pos=p;populate();}
  vector<Traffic> jogadores;
  for(auto &c:clients)if(!c.name.empty()&&c.hp&&c.wheel&&abs(c.v)>=2)
   jogadores.push_back({c.p,c.a,0,c.v,c.id});
  refreshPeople=elapsed+1;updatePeople(.05,jogadores);
  string frame=sharedSnapshot(cycle%4==0);
  for(auto &c:clients)if(!c.name.empty()&&c.wire.output.size()<16384){
   c.wire.output+=frame;
   if(cycle%2==0)c.wire.output+=walkersFor(c.p);
#ifndef SANTOS_WEB
   c.wire.flush();
#endif
  }
  cycle++;
}
#ifdef SANTOS_WEB
// Instância separada do módulo, sem contexto WebGL nem sockets.
extern "C" {
EMSCRIPTEN_KEEPALIVE void abrirSala(){
 load();initCanals();prepararAnaCosta();reset();loadBuses(false);loadStreets();
}
EMSCRIPTEN_KEEPALIVE int adicionar(const char *nome,int appearance){
 for(int i=0;i<MAX_PLAYERS;i++)if(clients[i].name.empty()){
  auto &c=clients[i];c=Client{};c.id=i;
  return appearance>=0&&appearance<8&&goodName(nome)&&request(c,string("SANTOS1 local ")+nome+" "+to_string(appearance),"local")?i:-1;
 }
 return -1;
}
EMSCRIPTEN_KEEPALIVE void remover(int i){
 if(i<0||i>=MAX_PLAYERS||clients[i].name.empty())return;
 string name=clients[i].name;clients[i]=Client{};
 broadcast("LEFT "+name+" "+to_string(i)+"\n");
}
EMSCRIPTEN_KEEPALIVE int comando(int i,const char *dados){
 if(i<0||i>=MAX_PLAYERS||clients[i].name.empty())return 0;
 istringstream in(dados);string line;int count=0;
 while(getline(in,line))
  if(++count>120||line.size()>220||!request(clients[i],line,""))return 0;
 return 1;
}
EMSCRIPTEN_KEEPALIVE void simular(){
 static int cycle=0;
 elapsed+=.05;centers.clear();
 for(auto &c:clients)if(!c.name.empty()){
  if(!c.hp&&elapsed>=c.respawn)spawnAtBeach(c);
  centers.push_back(c.p);
 }
 simulateRoom(cycle);
}
EMSCRIPTEN_KEEPALIVE const char *mensagens(int i){
 static string out;
 if(i<0||i>=MAX_PLAYERS)return "";
 out.clear();out.swap(clients[i].wire.output);return out.c_str();
}
}
#else
int runServer(const string &ip,int port,const string &pin){
 if(!goodPin(pin)||port<1||port>65535)return 2;
 int listener=socket(AF_INET,SOCK_STREAM|SOCK_NONBLOCK|SOCK_CLOEXEC,0);int yes=1;
 setsockopt(listener,SOL_SOCKET,SO_REUSEADDR,&yes,sizeof yes);
 sockaddr_in a{};a.sin_family=AF_INET;a.sin_port=htons(port);
 if(inet_pton(AF_INET,ip.c_str(),&a.sin_addr)!=1||::bind(listener,(sockaddr*)&a,sizeof a)||listen(listener,12)){
  perror("Servidor Santos");return 2;
 }
 loadBuses(false);loadStreets();
 cerr<<"Santos 3D • sala em "<<ip<<":"<<port<<" • até 8 jogadores"<<endl;
 double nextFrame=tickTime();int cycle=0;
 for(;;){
  double now=tickTime();
  if(now<nextFrame){this_thread::sleep_for(chrono::duration<double>(nextFrame-now));continue;}
  nextFrame=max(nextFrame+.05,now);elapsed+=.05;
  for(int i=0;i<8;i++){
   int fd=accept4(listener,nullptr,nullptr,SOCK_NONBLOCK|SOCK_CLOEXEC);if(fd<0)break;
   int j=0;while(j<MAX_PLAYERS&&clients[j].wire.fd!=-1)j++;
   if(j==MAX_PLAYERS){::close(fd);continue;}
   auto &c=clients[j];c=Client{};c.id=j;c.wire.attach(fd);c.joined=now;
  }
  centers.clear();
  for(auto &c:clients)if(c.wire.fd>=0){
   int count=0;
   if(now-c.wire.lastRead>12||(c.name.empty()&&now-c.joined>4)||
      !c.wire.pump([&](string line){return ++count<=120&&request(c,line,pin);},220,1)||!c.wire.flush()){
    string n=c.name;c.wire.drop();c.name.clear();
    if(!n.empty())broadcast("LEFT "+n+" "+to_string(c.id)+"\n");
    continue;
   }
   if(c.name.empty())continue;
   if(!c.hp&&elapsed>=c.respawn)spawnAtBeach(c);
   centers.push_back(c.p);
  }
  simulateRoom(cycle);
 }
}

#endif
