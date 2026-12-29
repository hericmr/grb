// Desenho dos marcos sob demanda. Incluído dentro de `namespace marcos` por marcos_gerados.h, que traz `modelar`, `lodDe` e `fixo`.
// Só os lugares próximos ocupam a placa de vídeo. As listas nascem um pouco antes de aparecer e somem longe.
struct Lugar{GLuint lista[4]={0,0,0,0};int modelo=-1;double borda=0;int triangulos=0;};
Lugar vivos[size(tabela)];
int carregados(){int n=0;for(auto &l:vivos)for(auto id:l.lista)n+=id!=0;return n;}
constexpr double folga=60,larga=250; // Metros para preparar antes e para soltar depois.
void soltar(GLuint &id){
 if(!id)return;
#ifdef SANTOS_WEB
 gpu::apagar(id);
#else
 glDeleteLists(id,1);
#endif
 id=0;
}
// Níveis: 0 completo, 1 completo sem miudezas, 2 simples, 3 simples de muito longe. No OpenGL comum só existem 0 e 2.
void preparar(int i,int nivel){
 auto &l=vivos[i];l.lista[nivel]=glGenLists(1);
 glNewList(l.lista[nivel],GL_COMPILE);modelar(i,l.modelo,nivel<2);
#ifdef SANTOS_WEB
 if(!nivel){
  double b=0;for(auto &p:gpu::vertices)b=max(b,double(p.x)*p.x+double(p.y)*p.y);
  l.borda=sqrt(b);l.triangulos=int(gpu::vertices.size()/3);
 }
 // Detalhes menores que um pixel naquela distância.
 double pixel=.0011*lodDe[i];
 gpu::agrupar=nivel>1;gpu::simplificar=nivel==1?.035:nivel==2?min(.3,pixel):nivel==3?min(.7,2.2*pixel):0;
#endif
 glEndList();
#ifdef SANTOS_WEB
 for(auto &p:gpu::listas[l.lista[nivel]].partes)if(p.tex<gpu::sobDemanda.size()&&gpu::sobDemanda[p.tex])gpu::usarTextura(p.tex);
#endif
}
void desenhar(P olho,double tempo){
 static P anterior{1e9,1e9};
 bool salto=!carregado||(olho-anterior).len()>40;anterior=olho;
 if(!carregado){
  carregarTexturas();
  for(int i=0;i<total();i++)if(fixo[i]&&estado[i].modelo>=0){vivos[i].modelo=estado[i].modelo;preparar(i,0);preparar(i,2);}
 }
 // Depois de um salto, tudo de uma vez. Andando, só o que cabe no tempo reservado por quadro.
 // Em velocidade, prepara também o que vai aparecer nos próximos segundos.
 constexpr double antecipar=2.5;
 const P avanco=deslocamentoPrevisto(antecipar),adiante=olho+avanco;const bool rapido=avanco.len()>1;
 for(int i=0;i<total();i++){
  auto &e=estado[i];auto &l=vivos[i];double dist=(olho-tabela[i].centro).len(),raio=tabela[i].raio,lod=lodDe[i]*e.escala*qualidade::perfil().detalhe;
  if(l.modelo!=e.modelo||(dist>raio+larga&&!fixo[i])){for(auto &id:l.lista)soltar(id);l.modelo=e.modelo;l.triangulos=0;}
  if(dist>raio+folga){
   double depois=(adiante-tabela[i].centro).len();
   if(e.modelo>=0&&rapido&&depois<raio&&streaming::cabe()){
    int nivel=depois>2.2*lod&&navegador&&!fixo[i]?3:2;
    if(!l.lista[nivel]&&!l.lista[2]){streaming::Trabalho trabalho;preparar(i,nivel);}
   }
   continue;
  }
  if(e.modelo>=0){
   if(!fixo[i]&&dist>lod+larga){soltar(l.lista[0]);soltar(l.lista[1]);}
   int nivel=dist>lod?2:0;
#ifdef SANTOS_WEB
   if(!fixo[i]&&!nivel&&l.triangulos>5000&&dist>l.borda*e.escala+28)nivel=1;
   if(!fixo[i]&&nivel==2&&dist>2.2*lod)nivel=3;
#endif
   auto pedir=[&](int k){if(!l.lista[k]&&(salto||streaming::cabe())){streaming::Trabalho trabalho;preparar(i,k);}};
   pedir(nivel);
   if(nivel>=2&&dist<lod+folga)pedir(0);
   if(nivel==3&&dist<2.2*lod+folga)pedir(2);
   if(!l.lista[nivel])for(int k:{2,1,0,3})if(l.lista[k]){nivel=k;break;}
   if(dist<raio&&l.lista[nivel]){
    glPushMatrix();glTranslated(tabela[i].centro.x,tabela[i].centro.y,relevo::altura(tabela[i].centro));
    glRotated(tabela[i].giro*180/PI,0,0,1);if(e.escala!=1)glScaled(e.escala,e.escala,e.escala);
    glCallList(l.lista[nivel]);desenharPecas(e);
    if(i==comJatos&&!e.modelo&&dist<lodDe[i])sapo::jatos(tempo);
    glPopMatrix();
   }
  }else if(dist<raio&&!e.pecas.empty()){
   glPushMatrix();glTranslated(tabela[i].centro.x,tabela[i].centro.y,relevo::altura(tabela[i].centro));
   glRotated(tabela[i].giro*180/PI,0,0,1);if(e.escala!=1)glScaled(e.escala,e.escala,e.escala);
   desenharPecas(e);glPopMatrix();
  }
 }
#ifdef SANTOS_WEB
 gpu::descansarTexturas();
#endif
}
