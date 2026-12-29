// Sombras com borda suave. As silhuetas são desenhadas vistas de cima em uma
// textura, desfocadas em duas passagens e aplicadas sobre o chão.
namespace cidade {
struct Penumbra {
 static constexpr double meia=36,avanco=26;
 GLuint programa=0,quadro=0,mapas[2]{};
 GLint passo=-1,ultima=-1,anterior=0,tela[4]{};
 P centro;int lado=1024;bool tentou=false;
#ifdef SANTOS_WEB
 Mat guardadas[3];
#endif
 bool preparar(){
  if(tentou)return programa;
  tentou=true;
#ifndef SANTOS_WEB
  if(atoi((const char*)glGetString(GL_VERSION))<3)return false;
#endif
  const char *vertice=R"GLSL(
out vec2 ponto;
void main(){
 vec2 p=gl_VertexID==0?vec2(-1.,-1.):gl_VertexID==1?vec2(3.,-1.):vec2(-1.,3.);
 ponto=p;gl_Position=vec4(p,0.,1.);
}
)GLSL";
  const char *fragmento=R"GLSL(
in vec2 ponto;
out vec4 cor;
uniform sampler2D mapa;
uniform vec2 passo;
uniform float ultima;
float m(vec2 d){return texture(mapa,ponto*.5+.5+d).a;}
void main(){
 float a=.227*m(vec2(0.))+.316*(m(passo*1.385)+m(-passo*1.385))+.0705*(m(passo*3.231)+m(-passo*3.231));
 vec2 b=smoothstep(vec2(1.),vec2(.86),abs(ponto));
 cor=vec4(1.,1.,1.,a*mix(1.,b.x*b.y,ultima));
}
)GLSL";
#ifdef SANTOS_WEB
  const char *versao="#version 300 es\nprecision highp float;\n";
#else
  const char *versao="#version 130\n";
#endif
  GLuint id=glCreateProgram();
  for(auto tipo:{GL_VERTEX_SHADER,GL_FRAGMENT_SHADER}){
   GLuint etapa=glCreateShader(tipo);const char *linhas[]={versao,tipo==GL_VERTEX_SHADER?vertice:fragmento};
   glShaderSource(etapa,2,linhas,nullptr);glCompileShader(etapa);glAttachShader(id,etapa);glDeleteShader(etapa);
  }
  glLinkProgram(id);GLint ok=0;glGetProgramiv(id,GL_LINK_STATUS,&ok);
  if(!ok){cerr<<"Sombras suaves indisponíveis"<<endl;glDeleteProgram(id);return false;}
  passo=glGetUniformLocation(id,"passo");ultima=glGetUniformLocation(id,"ultima");
  glGenTextures(2,mapas);
  for(GLuint t:mapas){
   (glBindTexture)(GL_TEXTURE_2D,t);
   glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,lado,lado,0,GL_RGBA,GL_UNSIGNED_BYTE,nullptr);
   for(auto f:{GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER})glTexParameteri(GL_TEXTURE_2D,f,GL_LINEAR);
   for(auto e:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,e,GL_CLAMP_TO_EDGE);
  }
  glGenFramebuffers(1,&quadro);
  programa=id;return true;
 }
 void destino(int i){glFramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,mapas[i],0);}
 // Passa a desenhar no mapa. Só o canal alfa é gravado, e vidros não abrem buracos.
 void comecar(){
  double texel=2*meia/lado;centro=campo.olho+campo.frente*avanco;
  centro={floor(centro.x/texel)*texel,floor(centro.y/texel)*texel};
  glDisable(GL_DEPTH_TEST);glDisable(GL_STENCIL_TEST);glEnable(GL_BLEND);glBlendEquation(GL_MAX);
  glGetIntegerv(GL_FRAMEBUFFER_BINDING,&anterior);glGetIntegerv(GL_VIEWPORT,tela);
  glBindFramebuffer(GL_FRAMEBUFFER,quadro);destino(0);glViewport(0,0,lado,lado);
  glColorMask(1,1,1,1);glClearColor(1,1,1,0);glClear(GL_COLOR_BUFFER_BIT);glColorMask(0,0,0,1);
  GLdouble m[]={1/meia,0,0,0, 0,1/meia,0,0, 0,0,0,0, -centro.x/meia,-centro.y/meia,0,1};
#ifdef SANTOS_WEB
  guardadas[0]=proje;guardadas[1]=cam;guardadas[2]=obj;
  copy(m,m+16,proje.m);cam=obj=Mat{};
#else
  glMatrixMode(GL_PROJECTION);glPushMatrix();glLoadMatrixd(m);
  glMatrixMode(GL_MODELVIEW);glPushMatrix();glLoadIdentity();
#endif
 }
 void terminar(){
  glColorMask(1,1,1,1);glBlendEquation(GL_FUNC_ADD);glDisable(GL_BLEND);glDisable(GL_DEPTH_TEST);
#ifdef SANTOS_WEB
  proje=guardadas[0];cam=guardadas[1];obj=guardadas[2];
  for(int i=0;i<3;i++)glDisableVertexAttribArray(i);
#else
  glMatrixMode(GL_PROJECTION);glPopMatrix();glMatrixMode(GL_MODELVIEW);glPopMatrix();
  glDisable(GL_TEXTURE_2D);glDisable(GL_ALPHA_TEST);
#endif
  glUseProgram(programa);
  for(int i=0;i<2;i++){
   destino(1-i);(glBindTexture)(GL_TEXTURE_2D,mapas[i]);
   double p=.55/lado;glUniform2f(passo,i?0:p,i?p:0);glUniform1f(ultima,i);
   glDrawArrays(GL_TRIANGLES,0,3);
  }
#ifdef SANTOS_WEB
  for(int i=0;i<3;i++)glEnableVertexAttribArray(i);
  glUseProgram(gpu::programa);
#else
  glUseProgram(0);
#endif
  glBindFramebuffer(GL_FRAMEBUFFER,anterior);glViewport(tela[0],tela[1],tela[2],tela[3]);
  glEnable(GL_DEPTH_TEST);glEnable(GL_STENCIL_TEST);
 }
 // Uma malha rente ao piso recebe o mapa. O teste de profundidade preserva o que está acima dela.
 void aplicar(double forca){
  constexpr int N=16;double alturas[N+1][N+1];
  auto canto=[&](int i,int j){return centro+P{(2.*i/N-1)*meia,(2.*j/N-1)*meia};};
  // Perto da praia o piso fica abaixo de zero. Na cidade basta o relevo.
  bool praia=terreno::alturaSolo(centro)< -.2;
  for(int i=0;i<=N;i++)for(int j=0;j<=N;j++){
   P p=canto(i,j);alturas[i][j]=min(.35,relevo::altura(p))+(praia?min(0.,terreno::alturaSolo(p)):0.)+.06;
  }
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,mapas[0]);
  glColor4d(.058,.113,.19,.46*forca);glBegin(GL_QUADS);
  for(int i=0;i<N;i++)for(int j=0;j<N;j++)for(auto [a,b]:{pair<int,int>{i,j},{i+1,j},{i+1,j+1},{i,j+1}}){
   glTexCoord2d(double(a)/N,double(b)/N);v(canto(a,b),alturas[a][b]);
  }
  glEnd();glDisable(GL_TEXTURE_2D);
 }
} penumbra;
}
