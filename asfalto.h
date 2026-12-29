// Pintura e desgaste das ruas. Compilados junto com as quadras, uma vez por trecho.
namespace asfalto {
// Cruzamentos: pontas de trecho no mesmo ponto, com a direção de saída e a largura da rua.
struct Saida{P f;double largura;};
map<pair<int,int>,vector<Saida>> nos;
pair<int,int> chave(P p){return {int(lround(p.x*2)),int(lround(p.y*2))};}
void preparar(){
 static bool pronto=false;if(pronto)return;pronto=true;
 for(auto &r:roads)if(r.h>=5)for(size_t i=1;i<r.pts.size();i++){
  P a=r.pts[i-1],b=r.pts[i],d=b-a;double l=d.len();if(l<.1)continue;
  P f=d*(1/l);nos[chave(a)].push_back({f,r.h});nos[chave(b)].push_back({f*-1,r.h});
 }
}
// Distância do centro do cruzamento até a faixa de pedestres. Zero quando a rua só continua.
double recuo(P p,P f){
 auto it=nos.find(chave(p));if(it==nos.end()||it->second.size()<3)return 0;
 double maior=0;for(auto &s:it->second)if(abs(s.f.dot(f.right()))>.5)maior=max(maior,s.largura*.5/abs(s.f.dot(f.right())));
 return maior?maior+2.1:0;
}
struct Trecho{P p,f,r;double len,h,inicio,fim;bool faixaA,faixaB;};
void desenhar(const vector<Shape> &linhas){
 if(linhas.empty())return;
 preparar();
 const double piso=usarPng?0.:terreno::cotaRua;
 vector<Trecho> trechos;
 for(auto &s:linhas){
  P p=s.pts.front(),d=s.pts.back()-p;double len=d.len();if(len<.1)continue;
  P f=d*(1/len);double a=recuo(p,f),b=recuo(s.pts.back(),f*-1);
  Trecho t{p,f,f.right(),len,s.h,a,len-b,false,false};
  // Faixas só em ruas com espaço para as duas pontas.
  t.faixaA=a>0&&len>a+b+14&&s.h>=5.5;t.faixaB=b>0&&len>a+b+14&&s.h>=5.5;
  if(t.inicio>t.fim){t.inicio=0;t.fim=len;}
  trechos.push_back(t);
 }
 auto face=[&](P a,P b,double meia,P r,double z){for(P p:{a-r*meia,b-r*meia,b+r*meia,a+r*meia})v(p,relevo::altura(p)+piso+z);};
 // Trilhas de roda: a mesma textura da pista, com o tom voltando ao original nas bordas.
 if(!usarPng){
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,pisos::asfalto);glBegin(GL_QUADS);
  for(auto &t:trechos){
   if(relevo::altura(t.p)+relevo::altura(t.p+t.f*t.len)>0)continue;
   int lados=t.h>8?2:1;double faixa=t.h>8?t.h*.5-.6:t.h*.5;
   for(int s:{-1,1})for(int k=0;k<lados;k++){
    double centro=t.h>8?s*(faixa*(k+.5)/lados+.1):s*t.h*.25;
    if(t.h>8&&faixa/lados<2.2&&k)continue;
    for(int roda:{-1,1}){
     double x=centro+roda*.78;
     auto borda=[&](double u,double w,double tom){P q=t.p+t.f*u+t.r*w;color(0x666568,1.88*tom);glTexCoord2d(q.x/6.5,q.y/6.5);v(q,piso+.007);};
     for(int m:{-1,1}){borda(0,x,.86);borda(t.len,x,.86);borda(t.len,x+m*.42,1);borda(0,x+m*.42,1);}
    }
   }
  }
  glEnd();
  // Tampas, remendos, selagem e óleo.
  glEnable(GL_ALPHA_TEST);glAlphaFunc(GL_GREATER,.4f);glBindTexture(GL_TEXTURE_2D,pisos::detalhes);glBegin(GL_QUADS);
  for(auto &t:trechos)for(double u=t.inicio+4;u<t.fim-4;u+=9){
   P q=t.p+t.f*u;unsigned n=pisos::sorte(q,3);if(n%100>=62)continue;
   constexpr int lista[]={0,2,4,3,5,1,4,0,6,2,5,7,6,3};int d=lista[n/100%14];
   double w=(double(n/1400%1000)/999-.5)*max(0.,t.h-3.4);
   double meia=d<2?(d?.46:.36):d==6?.55:d==4||d==5?1.5:.65+.5*(n/7000%100)/100,longo=d==2||d==3||d==7?meia*(1+n/9000%3*.8):meia;
   P c=q+t.r*w,e=t.f*longo,g=t.r*meia;
   double x=d%4*.25,y=d/4*.5;color(0xffffff,.96);
   auto canto=[&](P o,double a,double b){glTexCoord2d(x+.002+a*.246,y+.004+b*.492);v(o,relevo::altura(o)+piso+.011);};
   canto(c-e-g,0,0);canto(c-e+g,1,0);canto(c+e+g,1,1);canto(c+e-g,0,1);
  }
  glEnd();glDisable(GL_ALPHA_TEST);glDisable(GL_TEXTURE_2D);
 }
 glBegin(GL_QUADS);
 for(auto &t:trechos){
  if(t.h>8){
   color(0xe3dfcf);
   for(int s:{1,-1}){P a=t.p+t.r*(s*(t.h*.5-.52));face(a+t.f*t.inicio,a+t.f*t.fim,.087,t.r,.016);}
  }
  color(t.h>8?0xf3ecd6:0xeabd48);
  double de=t.faixaA?t.inicio+4:t.inicio,ate=t.faixaB?t.fim-4:t.fim;
  for(double u=de+.6;u<ate-.5;u+=6.5)face(t.p+t.f*u,t.p+t.f*min(u+3,ate),.105,t.r,.016);
  // Faixa de pedestres e linha de retenção na mão de quem chega ao cruzamento.
  for(int ponta:{0,1}){
   if(!(ponta?t.faixaB:t.faixaA))continue;
   P o=ponta?t.p+t.f*t.fim:t.p+t.f*t.inicio,f=ponta?t.f*-1:t.f;double livre=t.h*.5-.45;
   int n=int(livre*2/.9);
   for(int i=0;i<n;i++){
    double w=(i-(n-1)*.5)*.9;color(0xe9e5d8,.90+.10*(pisos::sorte(o,i)%8)/7.);face(o+t.r*w,o+t.r*w+f*2.6,.23,t.r,.018);
   }
   color(0xe9e5d8,.97);P lado=f.right()*-1;face(o+f*3.5+lado*(livre*.5),o+f*3.85+lado*(livre*.5),livre*.5,t.r,.018);
  }
 }
 glEnd();
}
}
