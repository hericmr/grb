// Edifício Estuário: sustituye al contorno del mapa, choca y se ve de cerca, de lejos y de noche.
void testarEstuario(){
 sessao();celular.fechar();reset();paused=false;driving=false;pedalando=false;
 int torres=0,viejos=0;
 for(int i=49;i<=54;i++)for(int j=96;j<=101;j++)for(auto &s:edificacoes::setor(i,j).houses){torres+=estuario::eh(s);viejos+=estuario::ocupa(s);}
 cerr<<torres<<" bloques, "<<viejos<<" contornos viejos"<<endl;assert(torres==2&&!viejos);
 assert(blocked({3326,6312},.2)&&blocked({3333,6285},.2)&&!blocked({3331,6327},.4));
 auto foto=[&](P p,double z,double alvo,const string &nome){
  pos=p;angle=camAngle=(P{3335,6302}-pos).angle();locate();gpu::triangulos=0;
  for(int i=0;i<60;i++)world(960,540,0,true,z,(z-alvo)/(P{3335,6302}-pos).len());
  gpu::triangulos=gpu::chamadas=0;world(960,540,0,true,z,(z-alvo)/(P{3335,6302}-pos).len());gpu::enviar();glFinish();
  cerr<<nome<<": "<<gpu::triangulos<<" triangulos, "<<gpu::chamadas<<" llamadas"<<endl;
  vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/estuario-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));assert(glGetError()==GL_NO_ERROR);
 };
 elapsed=12;foto({3360,6330},58,22,"alto");foto({3327,6332},10,14,"rua");foto({3310,6284},64,22,"fundos");foto({3140,6420},30,20,"longe");
 for(double t=0;t<1440;t+=10)if(cidade::tempo(t).noite>.95&&cidade::tempo(t).chuva<.05){elapsed=t;break;}
 foto({3368,6338},30,22,"noite");
 GLuint l=glGenLists(1);gpu::triangulos=0;glNewList(l,GL_COMPILE);estuario::desenhar(estuario::bloco0);estuario::desenhar(estuario::bloco1);glEndList();glCallList(l);
 cerr<<"edificio completo: "<<gpu::triangulos<<" triangulos"<<endl;cerr<<"Estuário OK"<<endl;
}
