namespace cidade {
struct Ocorrencia{
 double inicio=-100,proxima=42;
 P ponto{},f{};
 bool ativa()const{return !online()&&elapsed>=inicio&&elapsed-inicio<38;}
 P equipe(int i)const{
  double t=elapsed-inicio-i*2;
  return ponto-f*(7+i*6+16*(1-suave(t/6))+16*suave((t-30)/6));
 }
 bool sirene()const{return ativa()&&(elapsed-inicio<9||elapsed-inicio>30)&&(pos-ponto).len()<75;}
 void atualizar(vector<P>& alvos){
  if(ativa()){
   alvos.push_back(ponto+f*4.1);alvos.push_back(ponto);alvos.push_back(equipe(0));alvos.push_back(equipe(1));return;
  }
  if(elapsed<proxima)return;
  proxima=elapsed+2;
  for(auto &c:condutores){
   if(c.via<0||c.removido||oficial(c.cor))continue;
   double d=(c.p-pos).len();
   if(d<29||d>95||c.s<31||viario::comprimento(c.via)-c.s<7)continue;
   bool livre=true;
   for(int k=-30;k<=5;k+=2){
    P p=c.p+c.f*k;
    if(blocked(p,1.05)||(p-pos).len()<6){livre=false;break;}
   }
   for(auto &outro:condutores)if(&outro!=&c&&outro.via>=0&&!outro.removido&&
     (closest(outro.p,c.p-c.f*30,c.p+c.f*5)-outro.p).len()<2.1)livre=false;
   if(!livre)continue;
   ponto=c.p;f=c.f;inicio=elapsed;proxima=elapsed+185;
   c.via=-1;
   tell("Acidente de trânsito • Socorro a caminho");break;
  }
 }
 bool obstaculo(P p)const{
  return ativa()&&(pertoDaLataria(p,ponto,f.angle(),.35)||pertoDaLataria(p,ponto+f*4.1,f.angle()+.48,.35)
   ||pertoDaLataria(p,equipe(0),f.angle(),.5)||pertoDaLataria(p,equipe(1),f.angle(),.5));
 }
 void viatura(P p,bool fogo)const{
  glPushMatrix();glTranslated(p.x,p.y,relevo::altura(p)+terreno::alturaSolo(p));glRotated(f.angle()*180/PI,0,0,1);
  int tinta=fogo?0xba2324:0xfff7e3;
  box(0,0,.34,5,2,.77,tinta);box(-.77,0,1,3.44,2,1.43,tinta);
  box(1.34,0,1,1.63,1.92,1.14,tinta);box(2.17,0,1.23,.05,1.8,.78,0x294051);
  for(int s:{-1,1}){
   box(1.36,s*.97,1.24,1.25,.045,.75,0x2a434e);
   box(-.77,s*1.01,.79,3.45,.04,.17,fogo?0xffcb57:0xe83828);
   if(fogo){
    for(int j=0;j<9;j++)box(-.8,s*1.02,1.12+j*.12,2.98,.04,.102,0xb4babc);
    box(-.77,s*.38,2.44,3.7,.08,.09,0xe2e3dc);
   }else{
    box(-.85,s*1.02,1.64,.87,.04,.27,0xe32728);box(-.85,s*1.02,1.64-.3,.26,.04,.87,0xe32728);
   }
   box(1.36,s*.42,2.15,.34,.71,.18,sin(14*elapsed)*s>0?0xfff2cb:0xeb171a);
   for(double x:{-1.61,1.63}){
    P a{x,s*.87},b{x,s*1.08};
    ramo(a,.41,b,.41,.41,.41,0x20232b,12);ramo(b,.41,b+P{0,s*.03},.41,.21,.21,0xb8bcc0,10);
   }
  }
  if(fogo)for(int k=0;k<10;k++)box(-2.4+k*.36,0,2.43,.06,.83,.06,0xd5d9db);
  glPopMatrix();
 }
 void desenhar()const{
  if(!ativa()||!campo.dentro(ponto,122))return;
  double t=elapsed-inicio;
  car(ponto,f.angle(),0x7c96ad,0,true);car(ponto+f*4.1,f.angle()+.48,0x9c4131,0,true);
  for(int i=0;i<2;i++){
   viatura(equipe(i),i);
   if(t>8&&t<30){
    double u=suave((t-8)/5)*suave((30-t)/5);
    P p=equipe(i)+(ponto-equipe(i))*u+f.right()*(i?1.58:-1.58);
    visitante(p,f.angle()+(i?-1:1)*u,3+i,u<1?25*sin(7*t):0);
   }
  }
 }
} acidente;
template<class F> void obstaculos(F incluir){
 auto &a=acidente;if(!a.ativa())return;
 incluir(a.ponto,a.f.angle(),0,4.5,1.92);
 incluir(a.ponto+a.f*4.1,a.f.angle()+.48,0,4.5,1.92);
 for(int i=0;i<2;i++)incluir(a.equipe(i),a.f.angle(),0,5.,2.);
}
}
