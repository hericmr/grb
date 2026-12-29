void galeriaViatura(){
 int k=0;
 auto capturar=[&](){

  vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/viatura-"+to_string(k++)+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);
 };
 for(double a:{-.72,2.43,-PI/2,0.,PI,-2.4,1.57}){
  glViewport(0,0,960,540);glClearColor(.68,.76,.8,1);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
  glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(28,960./540,.12,50);
  glMatrixMode(GL_MODELVIEW);glLoadIdentity();
  double d=k==3||k==4?5.7:7.1;
  gluLookAt(d*cos(a),-d*sin(a),k==5?6.8:k==2?1.3:2.45,0,0,1.,0,0,1);
  glScaled(1,-1,1);glEnable(GL_DEPTH_TEST);
  box(0,0,-.11,18,18,.11,0x949da4);
  tatica::desenhar(0,k==1,nullptr,k==6?1:0,0,k==1?.48:k==2?-1:0.);
  gpu::enviar();capturar();
 }
 sessao();usarViatura();
 assert(modoViatura()==1&&driving);
 for(int i=0;i<4;i++)quadro(.016,960,540);
 world(960,540,2.46);gpu::enviar();capturar();
 world(960,540,0);gpu::enviar();capturar();
}
