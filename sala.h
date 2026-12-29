void multiplayerHUD(){
 if(online()&&!showMap&&!netMenu){
  for(auto t:tags){
   auto &r=others.at(t.id);
   panel(t.x-78,t.y-23,156,30,8);
   label(r.name+"   "+to_string(r.hp),t.x,t.y-4,13,white,true);
   if(r.hp)panel(t.x-68,t.y+2,136*r.hp/100.,3,1,colors[t.id],1);
  }
  if(!myHP){
   panel(425,309,430,78);label("Voltando à orla em "+to_string(max(1,int(ceil(respawnAt-tickTime()))))+" s",640,356,24,white,true);
  }
 }
 if(!netMenu)return;
 panel(0,0,W,H,0,navy,.77);panel(285,78,710,564,24,navy,.98);
 label("SANTOS   /   MULTIPLAYER",640,132,25,mint,true);
 if(online()){
  label(serverIP+"     •     Código  "+roomPin,640,184,23,white,true);
  label("Jogadores",356,230,15,mint);label("Vida      Eliminações",750,230,15,mint);
  int y=272;
  for(int id=0;id<MAX_PLAYERS;id++){
   if(myID!=id&&!others.count(id))continue;
   bool self=myID==id;
   point({342,double(y-5)},7,colors[id]);
   label(self?nick+"   (você)":others.at(id).name,368,y,16);
   label(to_string(self?myHP:others.at(id).hp),767,y,16,white,true);
   label(to_string(self?myScore:others.at(id).score),880,y,16,white,true);
   y+=34;
  }
  label(hostPid>0?"D   Encerrar sala para todos":"D   Desconectar",640,559,18,0xffc06b,true);
  label("Esc   Voltar à partida",640,601,16,white,true);
 }else{
  label("F5   Criar sala neste computador",640,181,19,white,true);
  label("Ou preencha os dados abaixo para entrar na sala de um amigo.",640,221,15,white,true,false);
  for(int i=0;i<3;i++){
   int y=273+62*i;
   label(i==0?"Apelido":i==1?"IPv4 do servidor":"Código da sala",338,y,16,i==formField?mint:white);
   panel(543,y-28,385,43,8,i==formField?0x25535d:0x1c3043);
   label((i==0?nick:i==1?serverIP:roomPin)+string(i==formField?"|":""),560,y,18);
  }
  label("Tab   Trocar campo      Del   Limpar      Enter   Entrar",640,468,16,mint,true);
  label(netStatus,640,517,16,0xffc06b,true);
  label("TCP 27840   •   Até oito jogadores   •   Esc para voltar",640,591,15,white,true,false);
 }
}
