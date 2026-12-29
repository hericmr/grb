// Céu em coordenadas do mundo. A mesma passagem desenha a esfera celeste
// completa no OpenGL nativo e no WebGL 2 sem costura ao girar a câmera.
namespace ceu {
#ifdef SANTOS_WEB
constexpr auto versao="#version 300 es\nprecision highp float;\n";
#else
constexpr auto versao="#version 130\n";
#endif
const char *vertice=R"GLSL(
out vec2 tela;
void main(){
 tela=gl_VertexID==0?vec2(-1.,-1.):gl_VertexID==1?vec2(3.,-1.):vec2(-1.,3.);
 gl_Position=vec4(tela,0.,1.);
}
)GLSL";
const char *fragmento=R"GLSL(
in vec2 tela;
out vec4 cor;
uniform vec4 camera; // direção horizontal, cosseno e seno da elevação
uniform vec4 lente;  // tangentes dos meios-ângulos, tempo, altura solar
uniform vec4 tempo;  // noite, chuva, neblina e crepúsculo
uniform vec3 sol;
uniform sampler2D ruido;
float n(vec2 p){return texture(ruido,(p+.5)/256.).r;}
float campo(vec2 p){
 mat2 giro=mat2(1.65,1.21,-1.21,1.65);
 float f=.49*n(p); p=giro*p;
 f+=.255*n(p); p=giro*p;
 f+=.14*n(p); p=giro*p;
 f+=.075*n(p); p=giro*p;
 return f+.04*n(p);
}
void main(){
 vec2 q=tela*lente.xy;
 vec3 r=normalize(vec3(camera.xy*(camera.z-q.y*camera.w)+vec2(-camera.y,camera.x)*q.x,
                       camera.w+q.y*camera.z));
 float h=max(r.z,0.),noite=tempo.x,chuva=tempo.y,bruma=tempo.z;
 float umido=max(chuva,bruma*.86),t=lente.z;
 float luz=clamp(dot(r,sol),0.,1.);
 float ouro=(1.-smoothstep(.02,.48,lente.w))*(1.-.85*umido)*(1.-smoothstep(.52,1.,noite));
 float quente=ouro*(.28+.72*pow(luz,4.));
 vec3 horizonte=mix(vec3(.78,.87,.92),vec3(1.,.55,.29),quente);
 vec3 meio=mix(vec3(.31,.64,.88),vec3(.83,.40,.37),quente);
 vec3 azul=mix(horizonte,meio,1.-exp(-7.*h));
 azul=mix(azul,vec3(.055,.28,.59),smoothstep(.08,.95,h));
 azul=mix(azul,mix(vec3(.62,.70,.76),vec3(.23,.31,.42),sqrt(h)),umido*.92);
 vec3 escuro=mix(vec3(.115,.155,.26),vec3(.006,.014,.051),1.-exp(-6.*h));
 vec3 fundo=mix(azul,escuro,noite);
 if(r.z<-.035){cor=vec4(fundo,1.);return;}
 // Luz direta e halo, recobertos pelas nuvens quando passam diante do sol.
 float d=length(r-sol);
 vec3 calor=mix(vec3(1.,.95,.81),vec3(1.,.57,.25),ouro);
 fundo+=calor*(.22*exp(-5.*d)+.52*exp(-27.*d)+1.-smoothstep(.011,.014,d))
        *(1.-noite)*(1.-umido*.92);
 vec3 luar=vec3(0.);
 if(noite>.02){
  vec3 lua=normalize(vec3(.32,.89,.39));
  float dl=length(r-lua);
  vec2 estrelas=r.xy/(1.+h)*390.;
  vec2 id=floor(estrelas);
  float estrela=smoothstep(.993,1.,n(id))*(1.-smoothstep(.02,.27,length(fract(estrelas)-.5)));
  luar=vec3(.77,.87,1.)*noite*(1.-umido)*(.19*exp(-17.*dl)+
     1.-smoothstep(.015,.017,dl)+estrela*smoothstep(.02,.25,h));
 }
 // Duas camadas com velocidades de vento distintas. A segunda amostra
 // acompanha a direção do sol para separar o bordo claro da base em sombra.
 vec2 p=r.xy/(h+.105)*2.05+vec2(.023,-.008)*t;
 float f=campo(p);
 float alto=campo(p*.66+vec2(.009,.006)*t+46.);
 float dens=smoothstep(.465-.21*chuva,.635-.17*chuva,f);
 float veludo=smoothstep(.52,.74,alto)*.40;
 float cobertura=(1.-(1.-dens*.96)*(1.-veludo))*smoothstep(.008,.11,h);
 float relevo=clamp(.52+2.8*(f-campo(p+sol.xy*.43))-.58*dens,0.,1.);
 vec3 sombra=mix(vec3(.62,.73,.85),vec3(.25,.31,.41),chuva);
 vec3 branco=mix(vec3(.98,.99,1.),vec3(.57,.64,.70),chuva);
 vec3 nuvem=mix(sombra,branco,clamp(relevo+.44*(1.-dens)+.19,0.,1.));
 nuvem=mix(nuvem,vec3(1.,.58,.36),quente*.72);
 nuvem+=calor*pow(luz,12.)*(1.-dens)*.28;
 nuvem=mix(nuvem,vec3(.042,.065,.119)+relevo*.048,noite);
 fundo=mix(fundo,nuvem,cobertura)+luar*(1.-.64*cobertura);
 fundo=mix(fundo,vec3(.64,.72,.78),bruma*.5*(1.-noite));
 // Dithering discreto evita faixas de cor em gradientes de oito bits.
 float grao=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
 cor=vec4(fundo+(grao-.5)/255.,1.);
}
)GLSL";
struct Programa{
 GLuint id=0,mapa=0;
 GLint camera,lente,tempo,sol;
 bool tentou=false;
 bool preparar(){
  if(tentou)return id!=0;
  tentou=true;
#ifndef SANTOS_WEB
  if(atoi((const char*)glGetString(GL_VERSION))<3)return false;
#endif
  id=glCreateProgram();
  for(auto tipo:{GL_VERTEX_SHADER,GL_FRAGMENT_SHADER}){
   GLuint etapa=glCreateShader(tipo);
   const char *linhas[]={versao,tipo==GL_VERTEX_SHADER?vertice:fragmento};
   glShaderSource(etapa,2,linhas,nullptr);glCompileShader(etapa);
   GLint ok=0;glGetShaderiv(etapa,GL_COMPILE_STATUS,&ok);
   if(!ok){
    char log[1024]{};glGetShaderInfoLog(etapa,sizeof log,nullptr,log);cerr<<"Céu: "<<log<<endl;
    glDeleteShader(etapa);glDeleteProgram(id);id=0;return false;
   }
   glAttachShader(id,etapa);glDeleteShader(etapa);
  }
  glLinkProgram(id);
  GLint ok=0;glGetProgramiv(id,GL_LINK_STATUS,&ok);
  if(!ok){glDeleteProgram(id);id=0;return false;}
  camera=glGetUniformLocation(id,"camera");lente=glGetUniformLocation(id,"lente");
  tempo=glGetUniformLocation(id,"tempo");sol=glGetUniformLocation(id,"sol");
  vector<unsigned char> pixels(256*256);mt19937 rng(137);
  for(auto &v:pixels)v=rng()>>24;
  glGenTextures(1,&mapa);(glBindTexture)(GL_TEXTURE_2D,mapa);
  glTexImage2D(GL_TEXTURE_2D,0,GL_R8,256,256,0,GL_RED,GL_UNSIGNED_BYTE,pixels.data());
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
  return true;
 }
} programa;
void finalizar(cidade::Sol s,cidade::Tempo clima){
 // O céu já calcula sua própria exposição. Evita aplicar o filtro noturno duas vezes.
 glDepthMask(GL_TRUE);glStencilMask(255);glStencilOp(GL_KEEP,GL_KEEP,GL_KEEP);
 if(programa.id)glStencilFunc(GL_EQUAL,4,4);else glDisable(GL_STENCIL_TEST);
 cidade::exposicao(s);cidade::atmosfera(clima);
}
void desenhar(cidade::Tempo clima,cidade::Sol s){
 auto &p=programa;
 glDisable(GL_DEPTH_TEST);
 if(!p.preparar()){
  if(!skyTex)skyTex=material("ceu",true);
  glPushMatrix();glTranslated(0,0,campo.altura);sky(campo.olho);glPopMatrix();
  cidade::ceuSolar(campo.olho,campo.altura,s);
 }else{
  glUseProgram(p.id);(glBindTexture)(GL_TEXTURE_2D,p.mapa);
  glUniform4f(p.camera,campo.frente.x,campo.frente.y,campo.cosPitch,campo.senPitch);
  glUniform4f(p.lente,campo.tx,campo.ty,elapsed,s.elevacao);
  glUniform4f(p.tempo,clima.noite,clima.chuva,clima.neblina,clima.poente);
  glUniform3f(p.sol,s.rumo.x*cos(s.elevacao),s.rumo.y*cos(s.elevacao),sin(s.elevacao));
#ifdef SANTOS_WEB
  // Os atributos da cidade podem estar sem buffer no primeiro quadro.
  for(int i=0;i<3;i++)glDisableVertexAttribArray(i);
#endif
  glDrawArrays(GL_TRIANGLES,0,3);
#ifdef SANTOS_WEB
  for(int i=0;i<3;i++)glEnableVertexAttribArray(i);
  glUseProgram(gpu::programa);
#else
  glUseProgram(0);
#endif
 }
 glEnable(GL_DEPTH_TEST);
}
}
