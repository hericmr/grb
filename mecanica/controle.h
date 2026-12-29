// Controle de videogame no Linux, pelo SDL. Os botões viram as teclas do jogo,
// e as alavancas e gatilhos dão direção e aceleração graduais.
// No navegador, web/jogo.js faz o mesmo papel.
namespace controle {
constexpr double folga=.18;            // parte morta das alavancas
constexpr double giroX=2.7,giroY=1.7;  // radianos por segundo com a alavanca no fim
SDL_GameController *pad=nullptr;
bool gatilho=false;
double abalo=0;
void ligar(){
 if(SDL_InitSubSystem(SDL_INIT_GAMECONTROLLER))cerr<<"Controle indisponível: "<<SDL_GetError()<<endl;
}
double eixo(SDL_GameControllerAxis a){return pad?max(-1.,SDL_GameControllerGetAxis(pad,a)/32767.):0;}
bool botao(SDL_GameControllerButton b){return pad&&SDL_GameControllerGetButton(pad,b);}
// Folga circular: sai do zero sem degrau e chega a 1 no fim do curso.
P alavanca(P v){
 double l=v.len();if(l<folga)return {};
 return v*(min(1.,(l-folga)/(.96-folga))/l);
}
bool semMenu(){return !paused&&!showMap&&!celular.aberto&&!netMenu;}
SDL_Keycode tecla(int b,bool menu){
 bool parado=menu||paused||showMap||celular.aberto;
 switch(b){
 case SDL_CONTROLLER_BUTTON_START:return menu?SDLK_RETURN:celular.aberto?SDLK_TAB:showMap?SDLK_m:SDLK_ESCAPE;
 case SDL_CONTROLLER_BUTTON_BACK:return menu?SDLK_ESCAPE:SDLK_m;
 case SDL_CONTROLLER_BUTTON_DPAD_UP:return menu?SDLK_UP:SDLK_TAB;
 case SDL_CONTROLLER_BUTTON_DPAD_DOWN:return menu?SDLK_DOWN:SDLK_c;
 case SDL_CONTROLLER_BUTTON_DPAD_RIGHT:return showMap?SDLK_b:SDLK_l;
 case SDL_CONTROLLER_BUTTON_DPAD_LEFT:return showMap?SDLK_n:SDLK_0;
 case SDL_CONTROLLER_BUTTON_A:
  if(menu||celular.aberto)return SDLK_RETURN;
  if(emCena())return SDLK_SPACE;
  return paused?SDLK_ESCAPE:showMap?SDLK_m:SDLK_UNKNOWN;
 case SDL_CONTROLLER_BUTTON_B:
  if(parado)return showMap?SDLK_m:SDLK_ESCAPE;
  return driving||pedalando?SDLK_UNKNOWN:armed()?SDLK_x:SDLK_5;
 case SDL_CONTROLLER_BUTTON_X:return parado||driving||pedalando?SDLK_UNKNOWN:SDLK_SPACE;
 case SDL_CONTROLLER_BUTTON_Y:return parado?SDLK_UNKNOWN:SDLK_RETURN;
 case SDL_CONTROLLER_BUTTON_LEFTSHOULDER:return parado||driving||pedalando?SDLK_UNKNOWN:SDLK_7;
 case SDL_CONTROLLER_BUTTON_RIGHTSHOULDER:return parado||driving||pedalando||armed()?SDLK_UNKNOWN:SDLK_6;
 case SDL_CONTROLLER_BUTTON_LEFTSTICK:return driving?SDLK_4:SDLK_UNKNOWN;
 case SDL_CONTROLLER_BUTTON_RIGHTSTICK:return SDLK_f;
 }
 return SDLK_UNKNOWN;
}
// Conecta, desconecta e troca o evento do botão pelo da tecla correspondente.
void traduzir(SDL_Event &e,bool menu=false){
 if(e.type==SDL_CONTROLLERDEVICEADDED&&!pad){
  pad=SDL_GameControllerOpen(e.cdevice.which);
  if(pad&&!menu)tell("Controle conectado");
 }else if(e.type==SDL_CONTROLLERDEVICEREMOVED&&pad&&
   e.cdevice.which==SDL_JoystickInstanceID(SDL_GameControllerGetJoystick(pad))){
  SDL_GameControllerClose(pad);pad=nullptr;gatilho=false;
  if(!menu){paused=!showMap&&!netMenu&&myHP;tell("Controle desconectado");}
 }else if(e.type==SDL_CONTROLLERBUTTONDOWN){
  auto k=tecla(e.cbutton.button,menu);
  e={};e.type=k==SDLK_UNKNOWN?SDL_USEREVENT:SDL_KEYDOWN;e.key.keysym.sym=k;
 }
}
struct Leitura{double gas=0,volante=0;bool mao=false,correr=false,agachar=false,atirar=false;};
Leitura ler(double dt){
 Leitura c;if(!pad)return c;
 P esq=alavanca({eixo(SDL_CONTROLLER_AXIS_LEFTX),eixo(SDL_CONTROLLER_AXIS_LEFTY)});
 P dir=alavanca({eixo(SDL_CONTROLLER_AXIS_RIGHTX),eixo(SDL_CONTROLLER_AXIS_RIGHTY)});
 double acelera=eixo(SDL_CONTROLLER_AXIS_TRIGGERRIGHT),freia=eixo(SDL_CONTROLLER_AXIS_TRIGGERLEFT);
 bool puxou=acelera>.4;
 c.volante=esq.x;
 if(driving||pedalando){
  c.gas=(acelera>.06?acelera:0)-(freia>.06?freia:0);
  // En el coche la curva progresiva está en carro.cpp.
  if(pedalando)c.volante=esq.x*abs(esq.x)*.45+esq.x*.55;
  c.mao=botao(SDL_CONTROLLER_BUTTON_RIGHTSHOULDER)||(driving&&botao(SDL_CONTROLLER_BUTTON_A));
  c.correr=pedalando&&botao(SDL_CONTROLLER_BUTTON_A);
 }else{
  c.gas=-esq.y;
  c.correr=botao(SDL_CONTROLLER_BUTTON_A);
  c.agachar=botao(SDL_CONTROLLER_BUTTON_LEFTSTICK);
  if(armed())c.atirar=puxou;
  if(puxou&&!gatilho&&semMenu()&&myHP&&!interior){if(armed())shoot();else luta::iniciar(false);}
 }
 gatilho=puxou;
 if(semMenu()&&dir.len()>0){
  // Movimento curto gira devagar, para mirar. O fim do curso gira rápido.
  P v=dir*dir.len();
  if(camera::embarcado())camera::girar(v.x*giroX*dt);
  else{double px=100./(.004*sensibilidade);olhar(v.x*giroX*dt*px,v.y*giroY*dt*px);}
 }
 // Vibra quando a batida treme a câmera.
 if(efeitos::tremor>abalo+.05){
  Uint16 f=Uint16(65535*min(1.,efeitos::tremor));
  SDL_GameControllerRumble(pad,f,f/2,Uint32(120+260*efeitos::tremor));
 }
 abalo=efeitos::tremor;
 return c;
}
}
