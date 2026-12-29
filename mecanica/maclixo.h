// Fachada leste do prédio de esquina da Othon Feliciano, no Gonzaga.
const P frenteMac=dir(atan2(2.95,28.10));
const P fachadaMac=P{729.87,4126.73}+frenteMac.right()*4.8;
const P pontoMac=fachadaMac+frenteMac*1.98;
bool balcaoMac(P p,double raio){
 P d=p-fachadaMac;
 double x=d.dot(frenteMac);
 return x>-.1-raio&&x<1.32+raio&&abs(d.dot(frenteMac.right()))<1.53+raio;
}
struct RetiradaMac{
 double tempo=0;
 P cliente;
 int cena=0;
 static constexpr double inicio[][5]={{.1,5.,6.4,11.55,13.6},{.1,3.3,7.25,11.,17.2}};
 static constexpr double duracao[]={16.25,20.7};
 double decorrido()const{return duracao[cena]-tempo;}
 int fala()const{
  int i=0;
  while(i+1<int(size(inicio[cena]))&&decorrido()>=inicio[cena][i+1])++i;
  return i;
 }
 bool margull()const{return cena?fala()%2==0:fala()%2==1;}
 bool ativa()const{return tempo>0;}
 double trecho(double inicio,double fim)const{
  double t=clamp((2.45-tempo-inicio)/(fim-inicio),0.,1.);
  return t*t*(3-2*t);
 }
} retiradaMac;
