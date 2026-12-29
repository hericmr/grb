// Água, brilhos e peixes dos canais calculados na placa de vídeo. As contas são as de agua.h,
// que continua valendo para a versão de mesa.
namespace canal_gl{
enum{Nada,Superficie,Brilho,Peixe};
constexpr double passoPerto=.16,passoLonge=1.25;constexpr int colunas=276,colunasLonge=64,brilhos=1240;
gpu::Malha perto,longe,pontos;GLuint peixe=0;
void malha(gpu::Malha &m,const vector<gpu::Vert> &v){
 glGenBuffers(1,&m.buf);glBindBuffer(GL_ARRAY_BUFFER,m.buf);
 glBufferData(GL_ARRAY_BUFFER,v.size()*sizeof(gpu::Vert),v.data(),GL_STATIC_DRAW);
 m.partes.push_back({0,0,int(v.size()),false});
}
void grade(gpu::Malha &m,int n,double passo){
 vector<gpu::Vert> v;auto y=[](int i){return float((meiaAgua+.02)*(i/9.-1));};
 for(int c=0;c<n;c++)for(int i=0;i<18;i++){
  gpu::Vert q[4];int k=0;
  for(int l:{i,i+1})for(int d:{c,c+1})q[k++]={float(d*passo),y(l),0,0,0,{255,255,255,255}};
  for(int j:{0,1,2,1,2,3})v.push_back(q[j]);
 }
 malha(m,v);
}
void preparar(){
 if(perto.buf)return;
 grade(perto,colunas,passoPerto);grade(longe,colunasLonge,passoLonge);
 vector<gpu::Vert> v;
 for(int i=0;i<brilhos;i++)for(int j:{0,1,2,0,2,3})v.push_back({float(i),float(j),0,0,0,{255,255,255,255}});
 malha(pontos,v);
}
void modo(int qual,double clock){glUniform1i(gpu::agua,qual);glUniform1f(gpu::aguaTempo,float(clock));}
void faixa(double inicio,double de,double ate){glUniform3f(gpu::aguaFaixa,float(inicio),float(de),float(ate));}
void superficie(const Canal &c,P olho,double at,bool nearby,double clock){
 preparar();gpu::enviar();double L=c.length;
 modo(Superficie,clock);
 glUniform4f(gpu::aguaCanal,float(L),c.foz()?float(min(18.,L)):0.f,float(olho.x),float(olho.y));
 auto trecho=[&](double de,double ate){
  for(double s=de;s<ate;s+=colunasLonge*passoLonge){faixa(s,s,min(ate,s+colunasLonge*passoLonge));gpu::desenhar(longe,obj);}
 };
 if(nearby){
  double a=max(0.,floor((at-22)/passoLonge)*passoLonge),b=min(L,a+colunas*passoPerto);
  trecho(0,a);faixa(a,a,b);gpu::desenhar(perto,obj);trecho(b,L);
 }else trecho(0,L);
 int i0=int(max(0.,at-29)*21),n=0;while(i0+n<min(at+29,L)*21&&n<brilhos)n++;
 modo(Brilho,clock);faixa(i0,0,0);pontos.partes[0].n=n*6;if(n)gpu::desenhar(pontos,obj);
 modo(Nada,0);
}
// O corpo é gravado uma vez. A coordenada de textura guarda quanto cada ponto dobra e bate a nadadeira.
void nadar(double x,double y,double z,double heading,double t,double size){
 if(!peixe){
  auto ponto=[](double x,double y,double z,double dobra=0,double bate=0){glTexCoord2d(dobra,bate);glVertex3d(x,y,z);};
  peixe=glGenLists(1);glPushMatrix();glNewList(peixe,GL_COMPILE);
  for(int j=0;j<12;j++){
   glBegin(GL_QUAD_STRIP);
   for(int k=0;k<=10;k++)for(int l:{j,j+1}){
    double u=l/12.,a=k*PI/5,rad=sqrt(max(0.,1-pow(2*u-1,2)))*(1.12-.4*u);
    double light=.98-.65*cos(a)+.12*sin(a);
    color(l%2&&l>3?0x192926:0x727960,light);
    ponto(.32-.57*u,.099*rad*sin(a),.135*rad*cos(a),u);
   }glEnd();
  }
  color(0x152824);glBegin(GL_TRIANGLES);
  ponto(-.17,0,0,.86);ponto(-.40,.068,.119,1.34);ponto(-.40,-.068,-.12,1.34);
  ponto(.165,0,.093);ponto(-.13,0,.169,.78);ponto(-.16,0,.04,.82);
  for(int s:{-1,1}){
   ponto(.105,s*.047,.03);ponto(-.088,s*.127,.017,0,s*.027);ponto(0,s*.048,-.07);
  }glEnd();glTexCoord2d(0,0);
  for(int s:{-1,1}){
   cylinder({.208,.047*s},.047,.069,.021,.019,0xd7b566,7);
   cylinder({.208,.047*s},.07,.074,.014,.014,0x0f1618,7);
  }
  glEndList();glPopMatrix();
 }
 gpu::enviar();modo(Peixe,t);
 glPushMatrix();glTranslated(x,y,z);glRotated(heading*180/PI,0,0,1);glScaled(size,size,size);
 glCallList(peixe);glPopMatrix();modo(Nada,0);
}
}
