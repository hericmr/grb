// A arte original tem 1672 × 941. Texto e áreas de clique usam a mesma escala.
namespace abertura {
// Continuar aparece em primeiro lugar quando existe uma partida salva.
int linhas=5;
bool salva=false,confirmar=false;
enum {Novo,Multi,Controles,Creditos,Sair,Continuar};
const char *nomes[]={"NOVO JOGO","MULTIPLAYER","CONTROLES","CRÉDITOS","SAIR","CONTINUAR"};
int acao(int i){return salva?(i?i-1:int(Continuar)):i;}
struct Menu {
 cairo_surface_t *arte=cairo_image_surface_create_from_png("dados/capa-grb.png");
 ~Menu(){cairo_surface_destroy(arte);}
 int item=0,pagina=0;
 int alvo(double x,double y)const{
  if(pagina)return x>=390&&x<=890&&y>=466&&y<525?0:-1;
  int i=int((y-295)/56);
  return y>=295&&i<linhas&&x>=27&&x<388-i*14?i:-1;
 }
 void pintar(){
  cairo_save(ctx);
  cairo_scale(ctx,W/1672.,H/941.);
  cairo_set_source_surface(ctx,arte,0,0);cairo_paint(ctx);
  cairo_restore(ctx);
  ink(0x160e14);
  cairo_move_to(ctx,0,285);cairo_line_to(ctx,412,285);cairo_line_to(ctx,346,478);
  cairo_line_to(ctx,320,478);cairo_line_to(ctx,320,519);if(!salva)cairo_line_to(ctx,168,580);else cairo_line_to(ctx,330,640);
  cairo_line_to(ctx,0,salva?640:580);cairo_close_path(ctx);cairo_fill(ctx);
  for(int i=0;i<linhas;i++){
   int y=298+i*56;
   if(item==i){
    ink(0xffc414);cairo_move_to(ctx,46,y);cairo_line_to(ctx,388-14*i,y);
    cairo_line_to(ctx,348-14*i,y+51);cairo_line_to(ctx,29,y+51);cairo_close_path(ctx);cairo_fill(ctx);
   }
   cairo_save(ctx);cairo_translate(ctx,60,y+39);
   cairo_matrix_t inclinacao{.74,0,-.16,1,0,0};cairo_transform(ctx,&inclinacao);
   label(confirmar&&acao(i)==Novo?"APAGAR A SALVA?":nomes[acao(i)],0,0,confirmar&&acao(i)==Novo?27:36,item==i?0x100b09:0xfff6df);
   cairo_restore(ctx);
  }
  if(pagina){
   panel(0,0,W,H,0,0x08040a,.68);panel(310,155,660,402,10,0x170d14);
   label(nomes[pagina],640,222,36,0xffc414,true);
   const char *controles[]={"W A S D    Mover ou dirigir       Shift    Correr","Enter    Entrar ou sair       Espaço    Pular ou frear       G    Buzina","Tab    Celular        M    Mapa        L    Pedido","1 / 2 / 7    Armas        0    Guardar        R    Recarregar","Esc    Pausa        V    Som        F11    Tela cheia"};
   const char *creditos[]={"Grande Roubo na Baixada","Operação Verão — Guerra aos Pobres","Mapa © OpenStreetMap contributors","Edifícios • Google Open Buildings V3 e 2.5D Temporal","Contém dados Copernicus Sentinel modificados","Árvores • Meta e WRI, CHM v2, imagens © 2016 Vantor","Comércio e contornos • Overture Maps, Microsoft, © 2024 Foursquare Labs, Inc.","Personagens • Kayque Rotondo","Ponte Pênsil • nf_newton, com permissão do autor"};
   for(int i=0;i<(pagina==2?5:9);i++)label((pagina==2?controles:creditos)[i],640,pagina==2?271+40*i:262+26*i,pagina==2?18:16,white,true);
   label("VOLTAR",640,507,24,0xffc414,true);
  }
  if(netMenu)multiplayerHUD();
  apresentarHUD();
 }
};
bool abrir(SDL_Window *win,bool teste){
 Menu m;
 salva=!teste&&existePartida();linhas=salva?6:5;confirmar=false;
 if(cairo_surface_status(m.arte)){cerr<<"Capa indisponível"<<endl;return true;}
 bool redes=false,redesenhar=true;
 double ultimo=SDL_GetTicks64()*.001;
 while(true){
  int w,h;SDL_GetWindowSize(win,&w,&h);
  if(redes){
   double agora=SDL_GetTicks64()*.001;networkStep(agora-ultimo);ultimo=agora;
   if(online())return true;
   redes=netMenu;redesenhar=true;
  }
  if(redesenhar&&w>0&&h>0){
   glViewport(0,0,w,h);m.pintar();
   if(teste){
    capture(w,h,"/tmp/grb-menu.png");
    assert(m.alvo(80,320)==0&&m.alvo(80,540)==4&&m.alvo(600,320)<0);
    m.item=2;m.pagina=2;m.pintar();capture(w,h,"/tmp/grb-controles.png");
    m.pagina=0;m.item=1;
    showNetwork(true);m.pintar();capture(w,h,"/tmp/grb-multi.png");
    SDL_Event voltar{};voltar.type=SDL_KEYDOWN;voltar.key.keysym.sym=SDLK_ESCAPE;
    netEvent(voltar);assert(!netMenu);
    return false;
   }
   SDL_GL_SwapWindow(win);redesenhar=false;
  }
  SDL_Event e;
  if(!SDL_WaitEventTimeout(&e,redes?25:500))continue;
  controle::traduzir(e,true);
  if(e.type==SDL_QUIT)return false;
  if(e.type==SDL_WINDOWEVENT){redesenhar=true;continue;}
  if(redes){netEvent(e);continue;}
  bool selecionar=false;
  if(e.type==SDL_KEYDOWN&&!e.key.repeat){
   auto k=e.key.keysym.sym;
   if(k==SDLK_ESCAPE){if(m.pagina)m.pagina=0;else m.item=linhas-1;}
   if(!m.pagina&&(k==SDLK_DOWN||k==SDLK_UP))m.item=(m.item+(k==SDLK_DOWN?1:linhas-1))%linhas;
   selecionar=k==SDLK_RETURN||k==SDLK_KP_ENTER||k==SDLK_SPACE;
   redesenhar=true;
  }else if(e.type==SDL_MOUSEMOTION||(e.type==SDL_MOUSEBUTTONUP&&e.button.button==SDL_BUTTON_LEFT)){
   bool clique=e.type==SDL_MOUSEBUTTONUP;
   int i=m.alvo((clique?e.button.x:e.motion.x)*double(W)/max(w,1),(clique?e.button.y:e.motion.y)*double(H)/max(h,1));
   if(i<0)continue;
   if(!m.pagina&&m.item!=i){m.item=i;redesenhar=true;}
   selecionar=clique;
  }
  if(!selecionar)continue;
  redesenhar=true;
  if(m.pagina){m.pagina=0;continue;}
  int acaoAtual=acao(m.item);
  if(acaoAtual==Continuar){
   if(continuarPartida())return true;
   salva=false;linhas=5;m.item=0;continue;
  }
  if(acaoAtual==Novo){
   if(salva&&!confirmar){confirmar=true;continue;}
   return true;
  }
  if(acaoAtual==Sair)return false;
  if(acaoAtual==Multi){showNetwork(true);redes=true;ultimo=SDL_GetTicks64()*.001;}
  else m.pagina=acaoAtual;
 }
}
}
