// Ponte Pênsil de São Vicente, convertida do SketchUp por gerar_ponte.py.
// Traçado, altura e colisão ficam em ponte_tracado.h.
namespace terreno {
// Recorta as ruas e calçadas que cruzavam o canal rentes à água.
void abrirVao(Chave k,vector<Camada> &camadas){
 using namespace ponte_pensil;
 P canto{k.first*256.,k.second*256.};
 if(!perto(canto+P{128,128},300))return;
 vector<Triangulo> agua;
 for(auto &c:camadas){
  if(c.cor==0x418c93)continue;
  vector<Triangulo> fora;
  auto guardar=[&](const vector<P> &pol,vector<Triangulo> &onde){
   for(size_t i=2;i<pol.size();i++){
    Triangulo t;int n=0;
    for(P p:{pol[0],pol[i-1],pol[i]}){
     P q=mundo(p.x,p.y)-canto;
     t.xy[n++]=uint16_t(clamp(lround(q.x*128),0l,32768l));t.xy[n++]=uint16_t(clamp(lround(q.y*128),0l,32768l));
    }
    if((t.xy[0]==t.xy[2]&&t.xy[1]==t.xy[3])||(t.xy[2]==t.xy[4]&&t.xy[3]==t.xy[5])||(t.xy[0]==t.xy[4]&&t.xy[1]==t.xy[5]))continue;
    onde.push_back(t);
   }
  };
  for(auto &t:c.malha){
   vector<P> pol;
   for(int i=0;i<6;i+=2)pol.push_back(local(canto+P{t.xy[i]/128.,t.xy[i+1]/128.}));
   auto fica=[&](auto medida){return all_of(pol.begin(),pol.end(),[&](P p){return medida(p)<=0;});};
   if(fica([](P p){return p.x-vaoIni;})||fica([](P p){return vaoFim-p.x;})||
      fica([](P p){return p.y+meioCorte;})||fica([](P p){return meioCorte-p.y;})){fora.push_back(t);continue;}
   // Cada lado do retângulo separa um pedaço de fora. O que resta vira água.
   auto dividir=[&](auto medida){
    vector<P> a,b;P p=pol.back();double u=medida(p);
    for(P q:pol){
     double w=medida(q);
     if(u*w<0){P m=p+(q-p)*(u/(u-w));a.push_back(m);b.push_back(m);}
     if(w<=0)a.push_back(q);
     if(w>=0)b.push_back(q);
     p=q;u=w;
    }
    guardar(a,fora);pol=b;
   };
   dividir([](P p){return p.x-vaoIni;});if(pol.size()<3)continue;
   dividir([](P p){return vaoFim-p.x;});if(pol.size()<3)continue;
   dividir([](P p){return p.y+meioCorte;});if(pol.size()<3)continue;
   dividir([](P p){return meioCorte-p.y;});if(pol.size()<3)continue;
   guardar(pol,agua);
  }
  c.malha=std::move(fora);
 }
 if(agua.empty())return;
 camadas.erase(remove_if(camadas.begin(),camadas.end(),[](const Camada &c){return c.malha.empty();}),camadas.end());
 for(auto &c:camadas)if(c.cor==0x418c93){c.malha.insert(c.malha.end(),agua.begin(),agua.end());return;}
 camadas.push_back({0x418c93,std::move(agua)});
}
}
extern P pos;
namespace ponte_pensil {
// Plana e no nível das ruas das cabeceiras.
double cota(P){return terreno::cotaCabeceira;}
// Com o personagem na ponte, a câmera acompanha a pista mesmo quando passa sobre a água.
// Soma-se a relevo::altura(p), como terreno::alturaSolo.
double cotaCamera(P p){
 double solo=terreno::alturaSolo(p)*.5;
 if(!perto(pos,130))return solo;
 P q=local(pos);double fora=max(0.,abs(q.x-vaoLivre*.5)-vaoLivre*.5);
 if(abs(q.y)>4.5||fora>12)return solo;
 return solo+(cota(p)-relevo::altura(p)-solo)*(1-fora/12);
}
// Sobre a ponte, a câmera desliza por dentro da treliça em vez de sair por ela.
// Devolve quanto ela sobe quando fica perto demais do personagem.
double segurarCamera(P quem,P &olho){
 if(!sobre(quem)||!vao(olho))return 0;
 P q=local(olho);double l=clamp(q.y,-2.95,2.95);if(l==q.y)return 0;
 double antes=(olho-quem).len();olho=mundo(q.x,l);
 return .3*max(0.,antes-(olho-quem).len());
}
constexpr int trechos=8;
void malha(P olho,bool longe){
 if(!existe())return;
 static tatica::Malha<3+trechos> ponte("ponte-pensil");
 glPushMatrix();glTranslated(inicio.x,inicio.y,0);glRotated(eixo.angle()*180/PI,0,0,1);
 glEnable(GL_ALPHA_TEST);glAlphaFunc(GL_GREATER,.4f);
 for(int i=0;i<(longe?2:3);i++)glCallList(ponte.partes[i].lista);
 glDisable(GL_ALPHA_TEST);
 // As braçadeiras completas dos cabos só entram no trecho próximo.
 if(!longe){
  P q=local(olho);constexpr double passo=vaoLivre/trechos;
  for(int i=0;i<trechos;i++)
   if(hypot(max(0.,abs(q.x-(i+.5)*passo)-passo*.5),q.y)<34)glCallList(ponte.partes[3+i].lista);
 }
 glPopMatrix();
}
// Perto, usa a cena comum. Longe, entra no segundo plano, junto com as serras.
constexpr double troca=440;
double distancia(P olho){return (olho-mundo(vaoLivre*.5,0)).len();}
void fundo(P olho){double d=distancia(olho);if(d>troca&&d<4200)malha(olho,true);}
void desenhar(P olho){
 double d=distancia(olho);if(usarPng||d>troca||!campo.visivel(mundo(vaoLivre*.5,0),125,12))return;
 glDisable(GL_FOG);malha(olho,d>230);glEnable(GL_FOG);
}
}
