// Quadro próprio com suavização de bordas ajustável. A do navegador é fixa e pesa bem mais.
namespace gpu{
int amostras=2;                 // 0 desliga
struct Tela{
 GLuint quadro=0,cor=0,fundo=0;int w=0,h=0,n=0;GLenum formato=GL_RGB8;bool falhou=false,ligada=false;
 bool criar(int W,int H){
  if(!quadro){glGenFramebuffers(1,&quadro);glGenRenderbuffers(1,&cor);glGenRenderbuffers(1,&fundo);}
  // A cópia final só vale entre formatos iguais, com ou sem transparência.
  GLint alfa=0,cores=8;glGetIntegerv(GL_ALPHA_BITS,&alfa);glGetIntegerv(GL_RED_BITS,&cores);
  formato=cores<8?GL_RGB565:alfa?GL_RGBA8:GL_RGB8;
  w=W;h=H;n=amostras;GLint teto=0;glGetIntegerv(GL_MAX_SAMPLES,&teto);int k=min(n,int(teto));
  glBindFramebuffer(GL_FRAMEBUFFER,quadro);
  glBindRenderbuffer(GL_RENDERBUFFER,cor);glRenderbufferStorageMultisample(GL_RENDERBUFFER,k,formato,w,h);
  glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_RENDERBUFFER,cor);
  glBindRenderbuffer(GL_RENDERBUFFER,fundo);glRenderbufferStorageMultisample(GL_RENDERBUFFER,k,GL_DEPTH24_STENCIL8,w,h);
  glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_DEPTH_STENCIL_ATTACHMENT,GL_RENDERBUFFER,fundo);
  bool ok=glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE;
  glBindFramebuffer(GL_FRAMEBUFFER,0);return ok;
 }
 void comecar(int W,int H){
  ligada=false;if(!amostras||falhou)return;
  if((W!=w||H!=h||n!=amostras)&&!criar(W,H)){falhou=true;return;}
  glBindFramebuffer(GL_FRAMEBUFFER,quadro);ligada=true;
 }
 void terminar(){
  if(!ligada)return;
  ligada=false;glStencilMask(255);
  glBindFramebuffer(GL_READ_FRAMEBUFFER,quadro);glBindFramebuffer(GL_DRAW_FRAMEBUFFER,0);
  glBlitFramebuffer(0,0,w,h,0,0,w,h,GL_COLOR_BUFFER_BIT,GL_NEAREST);
  const GLenum sobras[]={GL_COLOR_ATTACHMENT0,GL_DEPTH_STENCIL_ATTACHMENT};glInvalidateFramebuffer(GL_READ_FRAMEBUFFER,2,sobras);
  glBindFramebuffer(GL_FRAMEBUFFER,0);
 }
} tela;
}
