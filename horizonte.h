// Prédios altos além do alcance do desenho detalhado: só paredes com janelas e laje.
// Sem eles a cidade termina perto do jogador e a orla fica sem a parede de prédios.
namespace horizonte {
constexpr double limite=560,alturaMinima=12; // O plano distante da câmera fica em 600 m.
double troca(){return economia?110:190;}
// De longe a bruma vai de 85% a 200 m até 95% a 560 m, em vez de cobrir tudo.
void bruma(bool longe,double nevoa){
#ifdef SANTOS_WEB
 gpu::enviar();glUniform1f(gpu::distante,longe&&nevoa<.2?1:0);(void)nevoa;
#else
 longe=longe&&nevoa<.2;
 glFogf(GL_FOG_START,longe?-2860:14);glFogf(GL_FOG_END,longe?740:295-220*nevoa);
#endif
}
vector<pair<int,int>> prontos;
void montar(Cell &cell){
 cell.longePronto=true;
 bool algum=false;for(auto &s:cell.houses)algum|=s.h>=alturaMinima&&s.pts.size()>2;
 if(!algum)return;
 // Uma só textura por setor. A esta distância a bruma esconde a diferença entre os estilos.
 cell.longe=glGenLists(1);glNewList(cell.longe,GL_COMPILE);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,construcoes::modulos[fachadas::Simples]);
 for(auto &s:cell.houses){
  if(s.h<alturaMinima||s.pts.size()<3)continue;
  // Mesma cor do desenho detalhado, em paisagem.h.
  P c;for(P p:s.pts)c=c+p;c=c*(1./s.pts.size());
  P q=s.name=="regional"?c:s.pts.back();int tinta=construcoes::tinta(abs(int(q.x*13+q.y*71)));if(estuario::eh(s))tinta=0xc5bbae;
  double base=relevo::altura(c);for(P p:s.pts)base=max(base,relevo::altura(p));
  glBegin(GL_QUADS);P a=s.pts.back();
  for(P b:s.pts){
   P n=(b-a).right();n=n*(1/max(.001,n.len()));if(n.dot(a-c)<0)n=n*(-1);
   construcoes::parede(a,b,base,s.h,tinta,.87-.14*n.x-.16*n.y);a=b;
  }
  glEnd();
  color(tinta,.95);glTexCoord2d(0,0);glBegin(GL_POLYGON);for(P p:s.pts)v(p,base+s.h);glEnd();
 }
 glDisable(GL_TEXTURE_2D);glEndList();
}
// Libera os setores que ficaram para trás.
void soltar(int ci,int cj){
 if(prontos.size()<700)return;
 prontos.erase(remove_if(prontos.begin(),prontos.end(),[&](auto k){
  if(abs(k.first-ci)<=11&&abs(k.second-cj)<=11)return false;
  Cell &c=city[k];
  if(c.longe){
#ifdef SANTOS_WEB
   gpu::apagar(c.longe);
#else
   glDeleteLists(c.longe,1);
#endif
  }
  c.longe=0;c.longePronto=false;return true;
 }),prontos.end());
}
// detalhado(i,j,delta) diz se o quadro também desenha aquele setor por inteiro.
template<class F> void desenhar(P olho,P frente,double nevoa,F detalhado){
 if(nevoa>=.2)return;
 bruma(true,nevoa);
 int ci=int(floor(olho.x/64)),cj=int(floor(olho.y/64));constexpr int raio=int(limite/64)+1;
 soltar(ci,cj);
 for(int i=ci-raio;i<=ci+raio;i++)for(int j=cj-raio;j<=cj+raio;j++){
  P delta=P{i*64.+32,j*64.+32}-olho;double fundo=delta.dot(frente);
  if(delta.len()>(economia?400:limite)||fundo<-45||abs(delta.dot(frente.right()))>fundo*1.1+85||detalhado(i,j,delta))continue;
  auto it=city.find({i,j});if(it==city.end())continue;
  if(!it->second.longePronto){
   if(!streaming::cabe())continue;
   streaming::Trabalho trabalho;montar(edificacoes::setor(i,j));prontos.push_back({i,j});
  }
  if(it->second.longe)glCallList(it->second.longe);
 }
 bruma(false,nevoa);
}
}
