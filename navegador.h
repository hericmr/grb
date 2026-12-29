// Um cliente SDL por navegador. O processo da sala só escuta em loopback.
#include <jpeglib.h>
struct Navegador{
 Uint8 teclas[SDL_NUM_SCANCODES]={};
 string buffer;
 bool ler(){
  char dados[4096];
  for(int n=0;n<8;n++){
   ssize_t l=read(STDIN_FILENO,dados,sizeof dados);
   if(l==0)return false;
   if(l<0)break;
   buffer.append(dados,l);
  }
  size_t fim;
  while((fim=buffer.find('\n'))!=string::npos){
   istringstream in(buffer.substr(0,fim));buffer.erase(0,fim+1);
   char tipo;int x,y;
   if(!(in>>tipo>>x>>y))continue;
   SDL_Event e{};
   if(tipo=='k'&&x>0&&x<SDL_NUM_SCANCODES){
    if(teclas[x]==y)continue;
    teclas[x]=y;e.type=y?SDL_KEYDOWN:SDL_KEYUP;e.key.keysym.sym=SDL_GetKeyFromScancode(SDL_Scancode(x));
   }else if(tipo=='m'){
    e.type=SDL_MOUSEBUTTONDOWN;e.button.button=SDL_BUTTON_LEFT;e.button.x=x;e.button.y=y;
   }else if(tipo=='r'){
    e.type=SDL_MOUSEMOTION;e.motion.state=SDL_BUTTON_RMASK;e.motion.xrel=x;
   }else continue;
   SDL_PushEvent(&e);
  }
  return buffer.size()<4096;
 }
 bool enviar(int w,int h){
  static vector<unsigned char> pixels(w*h*4);
  glReadPixels(0,0,w,h,GL_BGRA,GL_UNSIGNED_BYTE,pixels.data());
  jpeg_compress_struct jpg{};jpeg_error_mgr erro;
  jpg.err=jpeg_std_error(&erro);jpeg_create_compress(&jpg);
  unsigned char *data=nullptr;unsigned long size=0;
  jpeg_mem_dest(&jpg,&data,&size);jpg.image_width=w;jpg.image_height=h;
  jpg.input_components=4;jpg.in_color_space=JCS_EXT_BGRA;
  jpeg_set_defaults(&jpg);jpeg_set_quality(&jpg,77,TRUE);jpeg_start_compress(&jpg,TRUE);
  while(jpg.next_scanline<jpg.image_height){
   JSAMPROW linha=pixels.data()+(h-1-jpg.next_scanline)*w*4;
   jpeg_write_scanlines(&jpg,&linha,1);
  }
  jpeg_finish_compress(&jpg);jpeg_destroy_compress(&jpg);
  uint32_t cabecalho[]={htonl(size),htonl(uint32_t(motor.load())),htonl(shotSound.exchange(0)),htonl(others.size())};
  bool ok=fwrite(cabecalho,sizeof cabecalho,1,stdout)&&fwrite(data,size,1,stdout)&&!fflush(stdout);
  free(data);return ok;
 }
};
