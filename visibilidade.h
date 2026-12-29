// Teste conservador de uma esfera contra os planos da câmera.
// Só afeta o desenho. Veículos e personagens continuam sendo simulados.
struct CampoVisual {
 // Alcance horizontal em metros, medido a partir da câmera.
 static constexpr double carro=80, onibus=100, moto=65;
 bool dentro(P p,double alcance)const{
  P d=p-olho;
  return d.dot(d)<=alcance*alcance;
 }
 P olho,frente;
 double altura,cosPitch,senPitch,tx,ty,mx,my;
 void definir(P eye,double z,P alvo,double alvoZ,double fov,double aspecto){
  olho=eye;altura=z;
  P d=alvo-eye;
  double h=d.len(),l=hypot(h,alvoZ-z);
  frente=dir(d.angle());
  cosPitch=h/l;senPitch=(alvoZ-z)/l;
  ty=tan(fov*PI/360);tx=ty*aspecto;
  mx=hypot(1.,tx);my=hypot(1.,ty);
 }
 bool visivel(P p,double raio,double elev=1.)const{
  P d=p-olho;
  double x=d.dot(frente),z=relevo::altura(p)+elev-altura;
  double fundo=x*cosPitch+z*senPitch;
  return fundo>=-raio && abs(d.dot(frente.right()))<=fundo*tx+raio*mx
      && abs(z*cosPitch-x*senPitch)<=fundo*ty+raio*my;
 }
} campo;
