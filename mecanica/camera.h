// Câmera em terceira pessoa. Depende de suavidade.h, onde ficam os ajustes.
namespace camera {
struct Estado{
 suave::Mola recuo,altura,rapidez,x,y,teclas,desvio;
 double antes=-1,semMouse=0;bool noCarro=false;
} estado;
bool veiculo(){return driving||carona>=0;}
bool embarcado(){return veiculo()||aBordo>=0;}
// Mouse ou toque dentro do veículo: gira em volta dele, sem mudar o rumo.
void girar(double radianos){
 if(paused||showMap)return;
 estado.desvio.fixar(suave::volta(estado.desvio.valor+radianos));
 estado.semMouse=0;
}
void girarMouse(double pixels){girar(pixels*sensibilidade*.00004);}
// Ângulo somado ao rumo da câmera. "lado" vem das teclas Q e E.
double orbita(double dt,int lado){
 auto &e=estado;
 if(!embarcado()){
  // Ao descer, a vista continua para onde estava virada.
  if(e.desvio.valor&&!pedalando)camAngle=suave::volta(camAngle+e.desvio.valor);
  e.desvio.fixar(0);
 }else{
  // Com o carro parado, a câmera fica onde o jogador deixou.
  if(abs(speed)>1||aBordo>=0)e.semMouse+=dt;
  if(e.semMouse>suave::ajuste::esperaMouse)e.desvio.seguir(0,suave::ajuste::tempoVolta,dt);
 }
 return e.teclas.seguir(lado*1.4,suave::ajuste::tempoTecla,dt)+e.desvio.valor;
}
struct Enquadre{P foco,olho;double z;};
// "parede(p)" e "lataria(p)" informam se a câmera não cabe em p.
template<class Parede,class Lataria>
Enquadre enquadrar(P f,Parede parede,Lataria lataria){
 using namespace suave;
 auto &e=estado;bool carro=veiculo(),onibus=aBordo>=0;
 double dt=elapsed-e.antes;e.antes=elapsed;
 // Sem continuidade no tempo ou no espaço, começa já no lugar certo.
 if(dt<=0||dt>.4||hypot(pos.x-e.x.valor,pos.y-e.y.valor)>(carro||onibus?1e9:3)){
  e.recuo.pronta=e.altura.pronta=e.rapidez.pronta=e.x.pronta=e.y.pronta=false;dt=0;
 }
 P foco=pos;
 if(carro||onibus||e.noCarro){e.x.fixar(pos.x);e.y.fixar(pos.y);}
 else foco={e.x.seguir(pos.x,ajuste::atrasoPe,dt),e.y.seguir(pos.y,ajuste::atrasoPe,dt)};
 e.noCarro=carro||onibus;
 double v=e.rapidez.seguir(carro||pedalando?speed:0,ajuste::tempoRecuo,dt),extra=carro||pedalando?afastamento(v):0;
 double desejado=onibus?13:carro?(view==0?ajuste::distanciaCarro:view==1?12:4)+(view==2?0:extra):pedalando?ajuste::distanciaBike+extra:ajuste::distanciaPe;
 double alto=onibus?5.8:carro?(view==0?ajuste::alturaCarro:view==1?7:1.92):pedalando?ajuste::alturaBike:ajuste::alturaPe;
 double inicio=carro?2.8:onibus?6.5:1;
 double livre=recuoLivre(.7,desejado,[&](double t){
  P q=foco-f*t;return parede(q)||(t>=inicio&&lataria(q));
 });
 double r=e.recuo.seguir(livre,!e.recuo.pronta||livre<e.recuo.valor?ajuste::aproxima:ajuste::afasta,dt);
 r=clamp(r,.6,desejado+6);
 // Perto demais, sobe para ver por cima do carro. A pé, desce para a altura do ombro.
 double falta=max(0.,1-r/desejado);
 P abalo=efeitos::tremida(dt);
 return {foco,foco-f*r+f.right()*abalo.x,abalo.y+e.altura.seguir(alto,ajuste::tempoAltura,dt)+(carro||onibus?1.4:-.35)*falta};
}
}
