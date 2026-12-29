// Interface do celular, em coordenadas do HUD (1280 x 720).
struct Celular{
 bool aberto=false,inicial=false,clique=false;
 double anim=0;
 double topo()const{return 45+690*pow(1-anim,3);}
 bool disponivel()const{
  return emServico()&&!observing&&!porta.tempo&&!paused&&!showMap&&!netMenu&&myHP;
 }
 void abrir(bool inicio=false){
  if(!disponivel())return;
  aberto=true;inicial=inicio;trigger=false;
  if(!pedidoAtivo)prepararOferta();
 }
 void fechar(){aberto=inicial=false;oferta.reset();clienteOferta.reset();}
 void atualizar(double dt){
  if(!disponivel()){fechar();anim=0;return;}
  anim=clamp(anim+dt*(aberto?4.5:-6.),0.,1.);
 }
 void acao(){
  bool antes=pedidoAtivo,retirado=comPedido;
  atenderPedido();
  if(emCena()||antes!=pedidoAtivo||retirado!=comPedido)fechar();
 }
 void tocar(double x,double y){
  x-=948;y-=topo();
  if(x>=24&&x<=280&&y>=515&&y<=569)acao();
  else if(x>=24&&x<=280&&y>=472&&y<=508)comprarMoto();
  else if(x>=228&&x<=292&&y>=39&&y<=95)fechar();
  else if(x>=10&&x<=294&&y>=112&&y<=316){fechar();showMap=true;}
  else if(x<0||x>304||y<0||y>630)fechar();
 }
#ifndef SANTOS_WEB
 bool evento(const SDL_Event &e,int w,int h){
  if(e.type==SDL_MOUSEBUTTONUP&&e.button.button==SDL_BUTTON_LEFT)clique=false;
  if(!disponivel())return false;
  if(e.type==SDL_KEYDOWN&&!e.key.repeat){
   auto tecla=e.key.keysym.sym;
   if(tecla==SDLK_TAB){if(aberto)fechar();else abrir();return true;}
   if(!aberto)return false;
   if(tecla==SDLK_ESCAPE){fechar();return true;}
   if(tecla==SDLK_l||tecla==SDLK_RETURN){acao();return true;}
   if(tecla==SDLK_b){comprarMoto();return true;}
   if(tecla==SDLK_m){fechar();return false;}
  }
  if(!aberto)return false;
  if(e.type==SDL_MOUSEBUTTONDOWN&&e.button.button==SDL_BUTTON_LEFT&&w>0&&h>0){
   clique=true;
   tocar(e.button.x*double(W)/w,e.button.y*double(H)/h);
  }
  return e.type==SDL_MOUSEBUTTONDOWN||e.type==SDL_MOUSEBUTTONUP||e.type==SDL_MOUSEMOTION;
 }
 void desenhar()const;
#endif
} celular;
void fecharCelular(){if(celular.aberto)celular.fechar();}
#ifndef SANTOS_WEB

void Celular::desenhar()const{
 if(anim<=0||!disponivel())return;
 constexpr int vermelho=0xe41439,preto=0x181923,cinza=0x646576;
 cairo_save(ctx);cairo_translate(ctx,948,topo());
 // Aro, botões laterais e tela.
 for(int i=4;i>0;i--)panel(-i*2,5-i,304+4*i,630+3*i,43+i,0x080c18,.13);
 panel(-3,107,8,58,3,0x363843,1);panel(-3,179,8,58,3,0x363843,1);
 panel(299,154,8,84,3,0x363843,1);
 panel(0,0,304,630,43,0x686b73,1);panel(2,2,300,626,41,0x101018,1);
 panel(10,10,284,610,34,0xfffafa,1);
 panel(10,10,284,150,34,vermelho,1);
 panel(107,17,90,23,12,0x111018,1);point({183,28},4,0x242639);
 time_t agora=time(nullptr);char hora[8];
 strftime(hora,sizeof hora,"%H:%M",localtime(&agora));
 label(hora,37,34,13);
 for(int i=0;i<4;i++)panel(222+5*i,31-2*i,3,4+2*i,1,white,1);
 panel(249,25,19,10,3,white,1);panel(269,28,2,4,1,white,1);
 cairo_save(ctx);cairo_translate(ctx,30,85);cairo_matrix_t slant;
 cairo_matrix_init(&slant,1,0,-.16,1,0,0);cairo_transform(ctx,&slant);
 label("iFoda",0,0,31);cairo_restore(ctx);
 ink(white);cairo_set_line_width(ctx,2.8);cairo_move_to(ctx,44,90);
 cairo_curve_to(ctx,52,98,68,98,76,90);cairo_stroke(ctx);
 label("ENTREGADOR",136,82,11);
 point({260,70},16,0xb31130);label("×",260,77,21,white,true);
 auto destino=pedidoAtivo?optional<P>(destinoPedido):oferta;
 P d=destino.value_or(pos)-pos;
 double distancia=d.len(),escala=min(1.65,145./max(1.,distancia));
 P meio={152,212},origem=meio-d*(escala*.5),fim=meio+d*(escala*.5);
 cairo_save(ctx);cairo_rectangle(ctx,10,112,284,207);cairo_clip(ctx);
 cairo_save(ctx);cairo_translate(ctx,origem.x-(pos.x-terreno::minX)*escala,origem.y-(pos.y-terreno::minY)*escala);
 cairo_scale(ctx,terreno::mundoPorPixelMapa*escala,terreno::mundoPorPixelMapa*escala);cairo_set_source_surface(ctx,atlas,0,0);
 cairo_paint(ctx);cairo_restore(ctx);
 panel(10,112,284,207,0,0xffffff,.19);
 if(destino){
  double tracejado[]={5,4};cairo_set_dash(ctx,tracejado,2,0);
  ink(vermelho);cairo_set_line_width(ctx,3);cairo_move_to(ctx,origem.x,origem.y);
  cairo_line_to(ctx,fim.x,fim.y);cairo_stroke(ctx);cairo_set_dash(ctx,nullptr,0,0);
  point(fim-P{0,15},13,vermelho);point(fim-P{0,15},5,white);
  ink(vermelho);cairo_move_to(ctx,fim.x-9,fim.y-6);cairo_line_to(ctx,fim.x,fim.y+3);
  cairo_line_to(ctx,fim.x+9,fim.y-6);cairo_fill(ctx);
 }
 point(origem,11,white);point(origem,8,0x1c6bff);
 panel(20,122,97,26,13,preto,.9);label("Ver mapa",68,140,12,white,true);
 label("© OpenStreetMap",284-99,309,10,preto);
 cairo_restore(ctx);
 panel(10,316,284,290,27,0xfffafa,1);
 bool suspensa=operacao::contaSuspensa()&&!pedidoAtivo,procurando=!suspensa&&!pedidoAtivo&&!oferta;
 int valorAtual=pedidoAtivo?carteira::pedido.valor:oferta?carteira::oferecido.valor:0;
 label(suspensa?"CONTA SUSPENSA":pedidoAtivo?(comPedido?"EM ENTREGA":"EM RETIRADA"):"NOVO PEDIDO",29,349,12,vermelho);
 if(valorAtual)label(carteira::reais(valorAtual),238,349,14,0x13835f,true);
 bool mac=suspensa||(entregas<=1&&(!pedidoAtivo||!comPedido));
 label(procurando?"Procurando…":mac?"MacLixo":pedidoAtivo&&comPedido?"Até o cliente":"Até a retirada",29,383,20,preto);
 label(destino?to_string(int(ceil(distancia)))+" m":"—",246,382,17,preto,true);
 string detalhe=suspensa?"Pegue entregas por fora no balcão":procurando?(carteira::saldo<0?"Devendo, você recebe menos pedidos":"Nenhum pedido por perto"):
  !pedidoAtivo&&clienteOferta?(carteira::oferecido.paradas>1?string("2 entregas"):"Cliente a "+to_string(int((*clienteOferta-*oferta).len()))+" m")+" • pagam "+carteira::reais(carteira::oferecido.cobrado):
  mac?"Othon Feliciano × Av. Anna Costa":pedidoAtivo&&comPedido?"Entregue a pé ao cliente":
  distancia>4?"Siga o marcador vermelho":speed>1.5?"Pare para confirmar":"Você chegou ao destino";
 label(detalhe,29,409,13,cinza,false,false);
 panel(29,432,246,1,0,0xe4dde1,1);
 label("Saldo",29,459,15,preto);
 label(carteira::reais(carteira::saldo),226,459,16,carteira::saldo<0?vermelho:0x13835f,true);
 panel(24,472,256,36,9,carteira::moto?0xe3f3ec:0xf0e9ec,1);
 label(carteira::moto?"✓  Moto elétrica própria":"B   Moto elétrica • "+carteira::reais(carteira::precoMoto),152,495,13,
  carteira::moto||carteira::saldo>=carteira::precoMoto?0x13835f:cinza,true);
 panel(24,515,256,54,17,suspensa||procurando?0x8c8791:vermelho,1);
 label(suspensa?"Sem acesso ao app":procurando?"Aguarde":mac&&pedidoAtivo?"Receber pacote":pedidoAtivo?(comPedido?"Confirmar entrega":"Confirmar retirada"):"Aceitar pedido",152,548,17,white,true);
 label("L   Confirmar      Tab   Guardar",152,593,12,cinza,true);
 panel(106,606,92,5,3,preto,1);
 cairo_restore(ctx);
}

#endif
bool filmando(){return celular.aberto&&!celular.inicial;}
