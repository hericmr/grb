// A textura é a prancha original de cinco vistas. Geometria em gerar_viatura.py.
namespace tatica {
constexpr int tipo=0x313945;
int modo=0; // 0 normal, 1 luzes, 2 luzes e sirene
struct Vertice {float x,y,z,u,v;unsigned char r,g,b,a;};
struct Peca {float x,y,z;GLuint lista;};
template<int N> struct Malha {
 Peca partes[N];
 Malha(string nome,bool texturizada=true){
  static_assert(sizeof(Vertice)==24);
  ifstream in("dados/"+nome+".bin",ios::binary);
  auto ler=[&](auto *p,size_t n){
   if(!in.read(reinterpret_cast<char*>(p),n*sizeof(*p)))throw runtime_error("Malha incompleta: "+nome);
  };
  GLuint atlas=texturizada?material(nome):0;
  for(auto &p:partes){
   unsigned qtd[2];ler(&p.x,1);ler(&p.y,1);ler(&p.z,1);ler(qtd,2);
   p.lista=glGenLists(1);glNewList(p.lista,GL_COMPILE);
   for(int t=0;t<2;t++){
    if(!qtd[t])continue;
    if(qtd[t]>30000||qtd[t]%3)throw runtime_error("Malha inválida: "+nome);
    vector<Vertice> pontos(qtd[t]);ler(pontos.data(),pontos.size());
    if(t){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,atlas);}
    glBegin(GL_TRIANGLES);
    for(auto &v:pontos){
     glColor4f(v.r/255.f,v.g/255.f,v.b/255.f,1);
     glTexCoord2d(v.u,v.v);glVertex3d(v.x,v.y,v.z);
    }
    glEnd();
    if(t)glDisable(GL_TEXTURE_2D);
   }
   glEndList();
  }
 }
};
void desenhar(double giro,bool freio,const fisica::Estado *chassi,double porta,int seta,double luz){
 static Malha<7> modelo3d("forca-tatica");
 for(int i=0;i<7;i++){
  auto &p=modelo3d.partes[i];
  glPushMatrix();glTranslated(p.x,p.y,p.z);
  if(i==1&&porta<0)glRotated(-porta*64,0,0,1);
  if(i==2&&porta>0)glRotated(-porta*64,0,0,1);
  if(i>=3){
   if(chassi){
    auto &roda=chassi->rodas[i-3];
    glTranslated(0,0,roda.altura);
    glRotated(roda.esterco*180/PI,0,0,1);
    glRotated(roda.giro*180/PI,0,1,0);
   }else glRotated(giro,0,1,0);
  }
  glCallList(p.lista);glPopMatrix();
 }
 if(freio)box(-2.16,0,1.727,.085,.39,.034,0xff301e);
 for(int s:{-1,1}){
  if(freio)box(-2.367,s*.736,1.131,.046,.206,.052,0xff2317);
  if(seta==s){
   box(2.344,s*.724,1.014,.06,.19,.058,0xffa91d);
   box(-2.367,s*.736,1.075,.065,.20,.04,0xffa91d);
  }
  if(luz>=0){
   double fase=fmod(luz+(s<0?.48:0),.96);
   if(fase<.14||(fase>.21&&fase<.34)){
    int cor=s<0?0xff2529:0x157cff;
    box(-.205,s*.282,1.878,.18,.545,.096,cor);
    for(int k=0;k<4;k++)box(-.205,s*(.07+.137*k),1.904,.185,.087,.043,s<0?0xffbfa6:0xc1eeff);
    box(2.395,s*.294,.82,.047,.162,.048,cor);
   }
  }
 }
}
}
