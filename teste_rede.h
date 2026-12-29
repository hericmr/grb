// Dois processos completos com janelas ocultas. O servidor fica no endereço de loopback.
int probe(string user,const string &pin,const string &file){
 nick=user;roomPin=pin;serverIP="127.0.0.1";connectRoom(false);
 auto waitUntil=[&](auto check,double timeout){
  double end=tickTime()+timeout;
  while(tickTime()<end){
   networkStep(.02);
   if(check())return true;
   if(!online()&&!connecting){cerr<<netStatus<<endl;return false;}
   SDL_Delay(18);
  }
  return false;
 };
 if(!waitUntil([]{return online()&&generation&&others.size()==1&&!people.empty();},10))return 3;
 bool first=user=="Ana";
 if(first){
  if(!waitUntil([]{return others.begin()->second.wheel;},4))return 4;
  world(W,H,0);hud();capture(W,H,file+"/Sala.png");
  ofstream(file+"/ready")<<"ok";
 }else if(!waitUntil([&]{return filesystem::exists(file+"/ready");},12))return 5;
 P start=along(798,angle);start=start+dir(angle).right()*1.55;
 driving=false;park=start-dir(angle)*10;parkAngle=angle;
 pos=start+dir(angle)*(first?0:3.6);if(!first)angle+=PI;
 camAngle=angle;weapon=first?1:0;sendPose();
 if(!waitUntil([]{return !others.begin()->second.wheel;},8))return 6;
 if(first){
  if(!waitUntil([&]{return filesystem::exists(file+"/target");},8))return 7;
  // Aguarde o fim da proteção de nascimento dos dois jogadores.
  const double liberado=roomTime+2.05;
  if(!waitUntil([&]{return roomTime>=liberado;},5))return 13;
  for(int i=0;i<3;i++){
   cooldown=0;shoot();
   if(!waitUntil([&]{return others.begin()->second.hp==max(0,100-(i+1)*34);},2))return 8;
   SDL_Delay(365);
  }
  if(!waitUntil([]{return myScore==1&&others.begin()->second.hp==100&&others.begin()->second.wheel;},6))return 9;
  if(!waitUntil([]{return others.empty();},8))return 10;
 }else{
  ofstream(file+"/target")<<"ok";
  if(!waitUntil([]{return myHP==0;},9))return 11;
  if(!waitUntil([]{return myHP==100&&generation==2&&driving;},7))return 12;
 }
 cerr<<nick<<" • jogador "<<myID<<" • vida "<<myHP<<" • pontos "<<myScore<<" • pedestres "<<people.size()<<endl;
 disconnectRoom("");return 0;
}
