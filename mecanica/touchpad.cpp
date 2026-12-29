// X11/libinput filtra o movimento antes de ele chegar ao SDL.
// Altera apenas a propriedade em memória enquanto a câmera captura o mouse.
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/extensions/XInput2.h>
#include <map>
#include <string>
#include <cstring>
#include <SDL2/SDL.h>

namespace {
int lerBloqueio(Display *d, int id, Atom prop){
 Atom tipo=None;
 int formato=0;
 unsigned long n=0,resto=0;
 unsigned char *dados=nullptr;
 int status=XIGetProperty(d,id,prop,0,1,False,AnyPropertyType,
                          &tipo,&formato,&n,&resto,&dados);
 int valor=-1;
 if(status==Success&&dados&&formato==8&&n==1&&!resto)valor=dados[0];
 if(dados)XFree(dados);
 return valor;
}
}
void ajustarTouchpad(bool capturar){
 static bool ativo=false;
 static std::map<int,std::string> suspensos;
 if(capturar==ativo)return;
 ativo=capturar;
 auto driver=SDL_GetCurrentVideoDriver();
 if(!driver||std::strcmp(driver,"x11"))return;
 Display *d=XOpenDisplay(nullptr);
 if(!d)return;
 Atom prop=XInternAtom(d,"libinput Disable While Typing Enabled",True);
 int n=0;
 auto lista=prop==None?nullptr:XIQueryDevice(d,XIAllDevices,&n);
 for(int i=0;i<n;i++){
  auto &dev=lista[i];
  if(dev.use!=XISlavePointer||!dev.enabled)continue;
  int id=dev.deviceid;
  auto salvo=suspensos.find(id);
  if(!capturar&&(salvo==suspensos.end()||salvo->second!=dev.name))continue;
  if(lerBloqueio(d,id,prop)!=(capturar?1:0))continue;
  unsigned char valor=capturar?0:1;
  if(capturar)suspensos[id]=dev.name;
  XIChangeProperty(d,id,prop,XA_INTEGER,8,PropModeReplace,&valor,1);
 }
 if(lista)XIFreeDeviceInfo(lista);
 if(!capturar)suspensos.clear();
 XCloseDisplay(d);
}
