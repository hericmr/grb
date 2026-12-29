// Versões dos monumentos feitas no editor. Incluído dentro de `namespace marcos` por marcos_gerados.h.
// Cada versão muda lugar, giro, tamanho e modelo, e pode somar peças. O original nunca é alterado.
struct Estado{double escala=1;int modelo=0;vector<mapa::Peca> pecas;double alcance=0;GLuint lista=0;bool pronta=false,mudou=false;};
Estado estado[size(tabela)];
const vector<InfoMarco> originais(begin(tabela),end(tabela));
inline bool mudou(int i){return estado[i].mudou;}
inline double alcance(int i){return max(60.,estado[i].alcance)*estado[i].escala;}
int mudancas=0; // Sobe quando algum marco sai do lugar ou muda de tamanho.
void usarVersoes(const vector<mapa::Versao> &versoes){
 mudancas++;
 for(size_t i=0;i<originais.size();i++){
  auto &t=tabela[i];auto &e=estado[i];
  t.centro=originais[i].centro;t.giro=originais[i].giro;t.raio=originais[i].raio;
  e.escala=1;e.modelo=0;e.pecas.clear();e.alcance=0;e.pronta=e.mudou=false;
  for(auto &v:versoes){
   if(!v.uso||v.slug!=t.slug)continue;
   t.centro=v.p;t.giro=v.giro*PI/180;t.raio*=max(1.,v.escala);e.escala=v.escala;e.pecas=v.pecas;e.mudou=true;
   auto m=find(modelos[i].begin(),modelos[i].end(),v.modelo);
   e.modelo=v.modelo=="nenhum"?-1:m==modelos[i].end()?0:int(m-modelos[i].begin());
   for(auto &q:e.pecas)e.alcance=max(e.alcance,q.p.len()+hypot(q.l,q.w)*.5);
  }
 }
}
GLuint texturaDe(const string &nome){
 static const map<string,GLuint*> t={{"reboco",&tex_reboco_branco},{"concreto",&tex_concreto_bruto},{"pedra",&tex_pedra_gotica},{"pedra-clara",&tex_pedra_clara},
  {"telha",&tex_telha},{"azulejo",&tex_azulejo},{"madeira",&tex_concha_painel},{"granito",&tex_bolsa_granito},
  {"porta-colonial",&tex_porta_colonial},{"porta-gotica",&tex_porta_gotica},{"porta-vinho",&tex_porta_vinho},
  {"janela-colonial",&tex_janela_colonial},{"janela-gotica",&tex_janela_gotica},{"vitral",&tex_pinacoteca_vitral},{"rosacea",&tex_rosacea}};
 auto it=t.find(nome);return it==t.end()?0:*it->second;
}
// Parede com a textura repetida a cada `lado` metros. Lado zero estica uma vez só.
void paredePeca(P a,P b,double z0,double z1,GLuint id,int cor,double luz,double lado){
 double u=lado?(b-a).len()/lado:1,k=lado?(z1-z0)/lado:1;
 if(id){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);}
 color(cor,luz);glBegin(GL_QUADS);
 glTexCoord2d(0,k);v(a,z0);glTexCoord2d(u,k);v(b,z0);glTexCoord2d(u,0);v(b,z1);glTexCoord2d(0,0);v(a,z1);glEnd();
 if(id)glDisable(GL_TEXTURE_2D);
}
void desenharPeca(const mapa::Peca &q){
 GLuint id=texturaDe(q.material);double x=q.l/2,y=q.w/2;
 glPushMatrix();glTranslated(q.p.x,q.p.y,q.z);glRotated(q.giro,0,0,1);
 double lado=q.material=="azulejo"?.8:q.material=="telha"?3:4;
 switch(q.forma){
 case mapa::Bloco:{
  P a{-x,-y},b{x,-y},c{x,y},d{-x,y};
  paredePeca(a,b,0,q.h,id,q.cor,.86,lado);paredePeca(d,c,0,q.h,id,q.cor,.94,lado);paredePeca(a,d,0,q.h,id,q.cor,.80,lado);paredePeca(b,c,0,q.h,id,q.cor,.97,lado);
  color(q.cor,1.03);glBegin(GL_QUADS);v(a,q.h);v(b,q.h);v(c,q.h);v(d,q.h);glEnd();
  color(q.cor,.6);glBegin(GL_QUADS);v(a,0);v(b,0);v(c,0);v(d,0);glEnd();break;}
 case mapa::Cilindro:{// Comprimento é o diâmetro da base e largura, o do topo.
  constexpr int n=28;double voltas=max(1.,round(PI*q.l/lado));
  if(id){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,id);}
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=n;i++){P d=dir(i*2*PI/n);color(q.cor,.88+.14*d.y+.06*d.x);glTexCoord2d(voltas*i/n,q.h/lado);v(d*x,0);glTexCoord2d(voltas*i/n,0);v(d*y,q.h);}
  glEnd();if(id)glDisable(GL_TEXTURE_2D);
  if(y>.01){color(q.cor,1.04);glBegin(GL_POLYGON);for(int i=0;i<n;i++)v(dir(i*2*PI/n)*y,q.h);glEnd();}
  break;}
 case mapa::Telhado4:telhadoHipped(-x,x,-y,y,0,q.h,min(x,y),id,q.cor,1);break;
 case mapa::Telhado2:telhadoGable(-x,x,-y,y,0,q.h,id,q.cor,1);break;
 case mapa::Piramide:telhadoPiramide(-x,x,-y,y,0,q.h,id,q.cor,1);break;
 case mapa::Esfera:oval(0,0,q.h/2,x,y,q.h/2,q.cor);break;
 default:paredePeca({-x,0},{x,0},0,q.h,id,q.cor,1,0);
 }
 glPopMatrix();
}
void desenharPecas(Estado &e){
 if(e.pecas.empty())return;
 if(!e.pronta){
  // O mesmo número de lista é reaproveitado quando a versão muda.
  if(!e.lista)e.lista=glGenLists(1);
#ifdef SANTOS_WEB
  else gpu::apagar(e.lista);
#endif
  glNewList(e.lista,GL_COMPILE);for(auto &q:e.pecas)desenharPeca(q);glEndList();e.pronta=true;
 }
 glCallList(e.lista);
}
// Peças no alto, pisos baixos, telhados, portas e janelas não barram ninguém.
bool colisaoPecas(P p,double r){
 for(size_t i=0;i<size(estado);i++){
  auto &e=estado[i];if(e.pecas.empty())continue;
  P d=p-tabela[i].centro;if(d.len()>e.alcance*e.escala+r)continue;
  P u=dir(tabela[i].giro);P o{d.dot(u)/e.escala,d.dot(u.right())/e.escala};double k=r/e.escala;
  for(auto &q:e.pecas){
   if((q.forma>mapa::Cilindro&&q.forma!=mapa::Esfera)||q.z*e.escala>2.1||(q.z+q.h)*e.escala<.4)continue;
   P c=o-q.p,f=dir(q.giro*PI/180);double x=abs(c.dot(f)),y=abs(c.dot(f.right()));
   if(q.forma==mapa::Bloco?hypot(max(0.,x-q.l/2),max(0.,y-q.w/2))<=k:hypot(x,y)<=max(q.l,q.w)/2+k)return true;
  }
 }
 return false;
}
