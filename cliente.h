void locate();
Link server;
int generation=0,formField=0;
bool netMenu=false,connecting=false;
#ifdef SANTOS_WEB

#else
pid_t hostPid=-1;
#endif
double lastSent=0,connectingSince=0,nextTry=0,respawnAt=0;
#ifdef SANTOS_WEB
string nick,netStatus;
#else
string nick="Jogador"+to_string(getpid()%10000),serverIP="127.0.0.1",roomPin,netStatus;
#endif
struct Trace{P a,b;double end,z;};
vector<Trace> traces;
#ifdef SANTOS_WEB
void showNetwork(bool){}
#else
string hostAddress(){
 ifaddrs *ifs=nullptr;string ip="127.0.0.1";
 if(getifaddrs(&ifs)==0){
  for(auto *i=ifs;i;i=i->ifa_next)if(i->ifa_addr&&i->ifa_addr->sa_family==AF_INET){
   string addr=inet_ntoa(((sockaddr_in*)i->ifa_addr)->sin_addr);
   if(addr.rfind("127.",0)!=0){ip=addr;break;}
  }
  freeifaddrs(ifs);
 }
 return ip;
}
void showNetwork(bool open){
 netMenu=open;trigger=false;paused=showMap=false;hideHUD=false;
 if(open)SDL_StartTextInput();else SDL_StopTextInput();
}
void disconnectRoom(string reason){
 server.drop();connecting=false;
 if(hostPid>0){kill(hostPid,SIGTERM);waitpid(hostPid,nullptr,0);hostPid=-1;}
 carona=-1;myID=-1;myHP=100;myScore=generation=0;others.clear();traces.clear();impactos.clear();people.clear();refreshPeople=0;
 netStatus=reason;trigger=false;speed=0;
}
#endif
int carroParaCarona(){
 if(!online()||driving||porta.tempo||carona>=0)return -1;
 int id=-1;double perto=min(4.,(pos-park).len());
 for(auto &[i,r]:others)if(r.wheel&&r.hp&&(r.shown-pos).len()<perto){
  id=i;perto=(r.shown-pos).len();
 }
 return id;
}
void sendPose(){
 if(carona>=0){lastSent=tickTime();return;}
 ostringstream out;out<<fixed<<setprecision(4)<<"POSE "<<generation<<" ";
 Pose state{pos,driving?pos:park,angle,driving?angle:parkAngle,speed,driving,armed()?weapon:0};
 state.write(out);server.output+=out.str()+"\n";lastSent=tickTime();
}
void sendShot(double range){
 if(!online())return;
 auto m=miraAtual();
 sendPose();server.output+="FIRE "+to_string(generation)+" "+to_string(range)+" "+to_string(m.inclinacao)+" "+to_string(m.elevacao)+(m.primeira?" 1\n":"\n");
}
// Avança a apresentação entre pacotes, inclusive em monitores acima de 60 Hz.
void animarSala(double dt){
 if(!online())return;
 idadeFrame=min(.12,idadeFrame+dt);
 double agora=roomTime+idadeFrame;
 if(tempoTransito<0||abs(agora-tempoTransito)>1)tempoTransito=agora;
 else tempoTransito+=dt*(1+clamp((agora-tempoTransito-dt)*2,-.15,.15));
 moverTransito(0,{},false);
 moverMotos(0,{},false);
 for(auto &[id,o]:others){
  double t=1-exp(-dt*19);
  P alvo=o.p+dir(o.a)*(o.wheel?o.v*idadeFrame:0);
  o.shown=o.shown+(alvo-o.shown)*t;o.yaw+=remainder(o.a-o.yaw,2*PI)*t;
 }
 if(carona>=0&&others.count(carona)){
  auto &d=others.at(carona);pos=d.shown;angle=camAngle=d.yaw;speed=d.v;
 }
 for(auto &w:people)if(w.restanteRede>0){
  double t=min(1.,dt/w.restanteRede);
  w.p=w.p+(w.destinoRede-w.p)*t;
  w.phase+=remainder(w.faseRede-w.phase,2*PI)*t;
  w.restanteRede-=dt;
 }
 for(auto &b:fleet)if(b.idadeRede>=0){
  b.idadeRede=min(.25,b.idadeRede+dt);
  double alvo=min(b.leg().length(),b.alvoRede+b.velocity*b.idadeRede);
  b.at+=(alvo-b.at)*(1-exp(-dt*18));b.place();
 }
}
void pedirCarona(int id){
 sendPose();server.output+="RIDE "+to_string(generation)+" "+to_string(id)+"\n";
}
void atualizarCarona(int id){
 if(id==carona)return;
 carona=id;limparMovimento();weapon=0;trigger=false;driving=observing=false;speed=0;
 if(id<0){
  for(double lado:{1.9,-1.9,2.6,-2.6}){
   P q=pos+dir(angle).right()*lado;
   if(!blocked(q,.36)&&livreDeCarros(q)){pos=q;break;}
  }
  sendPose();tell("Você saiu do carro");
 }else tell("Passageiro • Enter para sair");
}
bool response(string line){
 istringstream in(line);string cmd;in>>cmd;
 if(cmd=="WELCOME"){
  if(!(in>>myID)||myID<0||myID>=MAX_PLAYERS)return false;
  carona=-1;roomTime=idadeFrame=0;tempoTransito=-1;
  for(auto &b:fleet)b.idadeRede=-1;
  connecting=false;netStatus="";showNetwork(false);return true;
 }
 if(!online())return false;
 if(cmd=="SPAWN"){
  Pose spawn;
  if(!(in>>generation)||!spawn.read(in))return false;
#ifdef SANTOS_WEB
  pedalando=false;aBordo=-1;
#endif
  carona=-1;reset();weapon=0;cooldown=reloadTime=0;roundsLeft=capacity;
  myHP=100;pos=park=spawn.p;parkAngle=camAngle=angle=spawn.a;locate();sendPose();
 }else if(cmd=="FRAME"){
  idadeFrame=0;
  if(!(in>>roomTime)||!(roomTime>=0&&roomTime<1e9))return false;
 }else if(cmd=="PLAYER"){
  Remote r;
  if(!(in>>r.id>>r.name>>r.hp>>r.score>>r.appearance)||!r.read(in)||!goodName(r.name)||r.id<0||r.id>=MAX_PLAYERS||r.hp<0||r.hp>100||r.appearance<0||r.appearance>=8)return false;
  int motorista;
  if(in>>motorista){
   if(motorista< -1||motorista>=MAX_PLAYERS||motorista==r.id)return false;
   r.motorista=motorista;
  }
  if(r.id==myID){
   atualizarCarona(r.motorista);
   if(myHP>0&&r.hp==0){respawnAt=tickTime()+3;speed=0;trigger=false;}
   myHP=r.hp;myScore=r.score;
  }else{
   auto &o=others[r.id];bool snap=o.name!=r.name||o.wheel!=r.wheel||(o.shown-r.p).len()>11;
   r.shown=snap?r.p:o.shown;r.yaw=snap?r.a:o.yaw;o=r;
  }
 }else if(cmd=="BUS"){
  for(auto &b:fleet){
   int part,n;double s,v,w;
   if(!(in>>part>>s>>v>>w>>n)||part<0||part>=int(b.parts.size())||n<0||n>int(b.parts[part].stops.size())||
      !(s>=0&&s<b.parts[part].length()+1&&v>=0&&v<15&&w>=0&&w<5))return false;
   if(b.idadeRede<0||part!=b.index||abs(s-b.at)>5||w>0)b.at=s;
   b.alvoRede=s;b.idadeRede=0;
   b.index=part;b.velocity=v;b.wait=w;b.next=n;b.place();
  }
 }else if(cmd=="WALK"){
  vector<Walker> group;Walker w{};double a;
  while(in>>w.p.x>>w.p.y>>a>>w.phase>>w.look>>w.pause>>w.panic>>w.fallen){
   if(!inCity(w.p)||abs(a)>4||abs(w.phase)>7||w.look<1||w.look>100||group.size()>=420)return false;
   // Unidades preservam o estado da queda, os demais dígitos trazem a altura em cm.
   if(!(w.fallen>=0&&w.fallen<=2002))return false;
   w.impulso.z=int(w.fallen)/10*.01;w.fallen=int(w.fallen)%10;
   w.semCabeca=w.fallen==2;w.f=dir(a);w.destinoRede=w.p;w.faseRede=w.phase;w.restanteRede=0;
   // O protocolo não tem ID de pedestre. Associe uma única vez por roupa e proximidade.
   Walker *anterior=nullptr;double melhor=w.fallen?2.4:1.2;
   for(auto &old:people)if(!old.boarded&&old.look==w.look){
    double d=(old.p-w.p).len();
    if(d<melhor){melhor=d;anterior=&old;}
   }
   if(anterior&&bool(w.fallen)==bool(anterior->fallen)){
    anterior->boarded=true;
    w.p=anterior->p;w.phase=anterior->phase;w.restanteRede=.1;
   }
   group.push_back(w);
  }
  people.swap(group);
 }else if(cmd=="IMPACT"){
  P p;double a;int look,golpe;
  if(!(in>>p.x>>p.y>>a>>look>>golpe)||!inCity(p)||abs(a)>4||look<1||look>100||golpe<Corpo||golpe>Decapitado)return false;
  if((p-pos).len()<85)sangue(p,dir(a)*(-1),.95,look,Acerto(golpe));
 }else if(cmd=="SHOT"){
  int id;P a,b;if(!(in>>id>>a.x>>a.y>>b.x>>b.y)||!inCity(a)||(b-a).len()>100)return false;
  double z=1.28;int golpe=0;
  in>>ws;
  if(!in.eof()&&(!(in>>z>>golpe)||!(abs(z)<460)||golpe<0||golpe>Decapitado))return false;
  if(golpe){
   int look;P p;
   if(!(in>>look>>p.x>>p.y)||look<1||look>100||!inCity(p)||!(z>=0&&z<2))return false;
   if((pos-p).len()<85)sangue(p,dir((b-a).angle()),z,look==lookJogadorZero?0:look,Acerto(golpe),true);
  }
  if(id==myID){shotEnd=b;shotZ=z;}
  if(id!=myID&&(pos-a).len()<95){
   if(traces.size()<64)traces.push_back({a,b,tickTime()+.12,z});
   if(!muted)shotSound=1;
  }
 }else if(cmd=="BUSY")tell("Confira a vaga e pare o carro");
 else if(cmd=="HIT")hitFlash=.22;
 else if(cmd=="JOIN"||cmd=="LEFT"||cmd=="KO"){
  string n;if(!(in>>n)||!goodName(n))return false;
  if(cmd=="LEFT"){int id;if(!(in>>id))return false;others.erase(id);tell(n+" saiu da sala");}
  if(cmd=="JOIN")tell(n+" entrou na sala");
  if(cmd=="KO"){string other;if(!(in>>other)||!goodName(other))return false;tell(n+" eliminou "+other);}
 }else return false;
 return true;
}
#ifdef SANTOS_WEB

#else
int joinPort=PORT;
void connectRoom(bool host){
 if(!goodName(nick)){netStatus="Use um apelido de 1 a 14 letras ou números sem espaços.";return;}
 if(!host&&!goodPin(roomPin)){netStatus="Digite o código de seis números.";return;}
 in_addr tmp{};
 if(!host&&inet_pton(AF_INET,serverIP.c_str(),&tmp)!=1){netStatus="Digite o IPv4 do servidor.";return;}
 disconnectRoom("");connecting=true;connectingSince=tickTime();nextTry=0;
 netStatus="Conectando...";
 if(host){
  roomPin=to_string(uniform_int_distribution<int>(100000,999999)(randomStreet));
  serverIP=hostAddress();
  string path=filesystem::read_symlink("/proc/self/exe");
  char *args[]={path.data(),(char*)"--hospedar",roomPin.data(),nullptr};
  if(posix_spawn(&hostPid,path.c_str(),nullptr,nullptr,args,environ)){
   hostPid=-1;disconnectRoom("Erro ao iniciar servidor.");return;
  }
  nextTry=tickTime()+.3;
 }
}
void networkStep(double dt){
 double now=tickTime();
 auto fail=[](string msg){disconnectRoom(msg);showNetwork(true);};
 if(hostPid>0&&waitpid(hostPid,nullptr,WNOHANG)==hostPid){
  hostPid=-1;fail("Servidor encerrou. Confira se a porta está livre.");return;
 }
 if(connecting&&now-connectingSince>8){fail("Tempo esgotado. Confira o endereço e a conexão.");return;}
 if(connecting&&server.fd<0&&now>=nextTry){
  int fd=socket(AF_INET,SOCK_STREAM|SOCK_NONBLOCK|SOCK_CLOEXEC,0);
  if(fd<0){fail("Não foi possível abrir a conexão.");return;}
  sockaddr_in dest{};dest.sin_family=AF_INET;dest.sin_port=htons(joinPort);
  inet_pton(AF_INET,hostPid>0?"127.0.0.1":serverIP.c_str(),&dest.sin_addr);
  server.attach(fd);::connect(fd,(sockaddr*)&dest,sizeof dest);
  server.output="SANTOS1 "+roomPin+" "+nick+"\n";
 }
 if(server.fd<0)return;
 if(connecting){
  pollfd p{server.fd,POLLOUT,0};if(poll(&p,1,0)<=0)return;
  int err=0;socklen_t len=sizeof err;getsockopt(server.fd,SOL_SOCKET,SO_ERROR,&err,&len);
  if(err){
   if(hostPid>0){server.drop();nextTry=now+.2;return;}
   fail("Servidor indisponível. Confira o endereço.");return;
  }
 }
 if(!server.flush()||!server.pump(response,65536,16)||now-server.lastRead>10){
  fail(online()?"Conexão encerrada.":"Confira código, apelido e vagas da sala.");return;
 }
 if(online()&&generation&&now-lastSent>.042&&server.output.size()<4096)sendPose();
 animarSala(dt);
 traces.erase(remove_if(traces.begin(),traces.end(),[&](Trace t){return now>t.end;}),traces.end());
}
bool netEvent(const SDL_Event &e){
 if(e.type==SDL_KEYDOWN&&!e.key.repeat&&e.key.keysym.sym==SDLK_F2){
  if(connecting)disconnectRoom("");
  showNetwork(!netMenu);return true;
 }
 if(!netMenu)return false;
 string &field=formField==0?nick:formField==1?serverIP:roomPin;
 if(e.type==SDL_KEYDOWN&&!e.key.repeat){
  auto k=e.key.keysym.sym;
  if(k==SDLK_ESCAPE){if(connecting)disconnectRoom("");showNetwork(false);}
  else if(online()&&k==SDLK_d){disconnectRoom("Você saiu da sala.");}
  else if(!online()&&!connecting){
   if(k==SDLK_TAB||k==SDLK_DOWN)formField=(formField+1)%3;
   if(k==SDLK_UP)formField=(formField+2)%3;
   if(k==SDLK_BACKSPACE&&!field.empty())field.pop_back();
   if(k==SDLK_DELETE)field.clear();
   if(k==SDLK_F5)connectRoom(true);
   if(k==SDLK_RETURN)connectRoom(false);
  }
 }
 if(!online()&&!connecting&&e.type==SDL_TEXTINPUT){
  for(unsigned char c:string(e.text.text)){
   if(!formField&&goodName(field+char(c)))field+=c;
   if(formField==1&&field.size()<15&&(isdigit(c)||c=='.'))field+=c;
   if(formField==2&&field.size()<6&&isdigit(c))field+=c;
  }
 }
 return true;
}
#endif
struct Tag{int id;double x,y;};
vector<Tag> tags;
void renderPeers(){
 tags.clear();if(!online())return;
 GLdouble m[16],pr[16];GLint vp[4];
 glGetDoublev(GL_MODELVIEW_MATRIX,m);glGetDoublev(GL_PROJECTION_MATRIX,pr);glGetIntegerv(GL_VIEWPORT,vp);
 for(auto &[id,r]:others){
  P vehicle=r.wheel?r.shown:r.carPos;
  car(vehicle,r.wheel?r.yaw:r.carAngle,colors[r.appearance],(roomTime+idadeFrame)*r.v*155);
  if(r.motorista>=0){
   if(r.motorista==myID){tags.push_back({id,640,212});}
   continue;
  }
  if((r.shown-pos).len()>130||(r.wheel&&!campo.dentro(vehicle,campo.carro)))continue;
  if(!r.wheel){
   double agua=r.hp?natacao::profundidade(r.shown):0.;
   if(agua>.05){
    double ritmo=min(1.,abs(r.v)/2.5),fase=(roomTime+idadeFrame)*4+id;
    Postura pose{};
    natacao::animar(pose,agua,ritmo,fase);
    natacao::desenhar(r.shown,r.yaw,id*7,pose,agua,ritmo);
   }else if(!r.hp&&corpoDecapitado(r.shown,r.yaw,id*7)){}
   else person(r.shown,r.yaw,abs(r.v)>.2?sin((roomTime+idadeFrame)*9)*29:0,id*7,r.gun,!r.hp);
  }
  double x,y,z;
  if(gluProject(r.shown.x,r.shown.y,r.wheel?2.2:2.32,m,pr,vp,&x,&y,&z)&&z>0&&z<1)
   tags.push_back({id,x*1280/vp[2],720-y*720/vp[3]});
 }
 glBegin(GL_LINES);color(0xffce72);
 for(auto &t:traces){v(t.a,1.38);v(t.b,t.z);}glEnd();
}
