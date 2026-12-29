// Movimento macio: câmera, giro do personagem, contato com paredes e quadros
// intermediários. Os valores de "ajuste" podem ser mexidos à vontade.
namespace suave {
namespace ajuste {
constexpr double distanciaPe=3.5,alturaPe=2.05;      // metros, câmera a pé
constexpr double distanciaBike=4.5,alturaBike=2.45;  // metros, bicicleta e moto
constexpr double distanciaCarro=7.0,alturaCarro=2.9; // metros, câmera do carro
constexpr double recuoVelocidade=1.6;                // metros a mais em velocidade alta
constexpr double campoVelocidade=17;                  // graus a mais no campo de visão em velocidade alta
constexpr double velocidadeAlta=30;                  // m/s em que o recuo chega ao máximo
constexpr double tempoRecuo=.35;                     // segundos para acompanhar a velocidade
constexpr double giroCarro=5.5;                        // rapidez com que a câmera acompanha as curvas
constexpr double cameraDerrapagem=.45;               // parte del ángulo del derrape que la cámara sigue
constexpr double esperaMouse=1.5;                    // segundos até voltar para trás do carro
constexpr double tempoVolta=.6;                      // segundos da volta depois do mouse
constexpr double tempoTecla=.12;                     // segundos para Q e E girarem a câmera
constexpr double atrasoPe=.07;                       // segundos de atraso da câmera a pé
constexpr double tempoAltura=.25;                    // segundos para mudar de altura
constexpr double giroPessoa=11;                      // rapidez com que o personagem se vira
constexpr double aproxima=.05,afasta=.35;            // segundos ao desviar e ao sair da parede
}
// Mola com amortecimento crítico: chega ao alvo sem passar dele nem tremer, com
// o mesmo resultado em qualquer taxa de quadros.
struct Mola{
 double valor=0,ritmo=0;bool pronta=false;
 void fixar(double v){valor=v;ritmo=0;pronta=true;}
 double seguir(double alvo,double tempo,double dt){
  if(!pronta)fixar(alvo);
  if(dt<=0)return valor;
  double w=2/tempo,e=exp(-w*dt),d=valor-alvo,k=(ritmo+w*d)*dt;
  valor=alvo+(d+k)*e;ritmo=(ritmo-w*k)*e;
  return valor;
 }
};
inline double volta(double a){return remainder(a,2*PI);}
// Vira pelo lado mais curto.
inline double virar(double de,double para,double rapidez,double dt){
 return de+volta(para-de)*(1-exp(-rapidez*dt));
}
inline double afastamento(double v){
 double t=min(1.,abs(v)/ajuste::velocidadeAlta);
 return ajuste::recuoVelocidade*t*t*(3-2*t);
}
// Deslocamento a usar junto a um obstáculo. Procura a direção livre mais próxima
// da pedida e perde velocidade conforme o ângulo. De frente, para.
template<class Livre> P deslizar(P de,P passo,Livre livre){
 if(livre(de+passo))return passo;
 auto girado=[&](double a){return (passo*cos(a)+passo.right()*sin(a))*cos(a);};
 for(int graus=15;graus<=75;graus+=15)for(int lado:{1,-1}){
  double bom=graus*PI/180*lado,ruim=bom-lado*PI/12;
  if(!livre(de+girado(bom)))continue;
  for(int i=0;i<3;i++){double m=(bom+ruim)*.5;(livre(de+girado(m))?bom:ruim)=m;}
  return girado(bom);
 }
 return {};
}
// Maior recuo livre atrás do personagem. "cheio(t)" informa se há algo a t metros.
template<class Cheio> double recuoLivre(double inicio,double desejado,Cheio cheio){
 double bom=min(inicio,desejado);
 while(bom<desejado){
  double t=min(desejado,bom+.3);
  if(cheio(t)){
   for(int i=0;i<5;i++){double m=(bom+t)*.5;(cheio(m)?t:bom)=m;}
   return bom;
  }
  bom=t;
 }
 return desejado;
}
// Posição desenhada entre dois passos da física. Em teletransporte, não mistura.
struct Quadro{
 P antes,agora;double anguloAntes=0,anguloAgora=0;bool pronto=false;
 void gravar(P p,double a){
  if(!pronto||(p-agora).len()>3){antes=p;anguloAntes=a;}
  else{antes=agora;anguloAntes=anguloAgora;}
  agora=p;anguloAgora=a;pronto=true;
 }
 P ponto(double parte)const{return antes+(agora-antes)*clamp(parte,0.,1.);}
 double angulo(double parte)const{return anguloAntes+volta(anguloAgora-anguloAntes)*clamp(parte,0.,1.);}
};
}
