void galeriaPM(){
 for(int k=0;k<5;k++){
  glViewport(0,0,960,540);glClearColor(.63,.69,.73,1);
  glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
  glMatrixMode(GL_PROJECTION);glLoadIdentity();gluPerspective(28,960./540,.12,50);
  glMatrixMode(GL_MODELVIEW);glLoadIdentity();
  gluLookAt(k==1?1.32:k==2?7.4:4.1,0,k==1?1.61:1.2,0,0,k==1?1.55:.94,0,0,1);
  glScaled(1,-1,1);glEnable(GL_DEPTH_TEST);
  box(0,0,-.1,18,18,.1,0x77868c);
  if(k==2){
   glPushMatrix();glTranslated(0,-.78,0);glRotated(54,0,0,1);
   tatica::desenhar(0,false,nullptr,0,0,.4);glPopMatrix();
   glTranslated(.68,1.9,-basePessoa({},false,-1));uniformePM::agente({},28*PI/180,.7,0);
  }else if(k==4){
   for(int i=-1;i<=1;i++){
    P p{0,i*1.1};
    glPushMatrix();glTranslated(0,0,-basePessoa(p,false,-1));
    uniformePM::agente(p,-.93,0,0,false,false,i==0?.08:0,i==1?.22:0);glPopMatrix();
   }
  }else if(k==3){
   for(int i=-1;i<=1;i++){
    glPushMatrix();glTranslated(0,i*.94,0);glRotated(-22,0,0,1);
    Postura pose=misturar(1.1,.8,.3,0,0);
    pessoas::desenhar(i==1?8:1,0,&pose,0,false,false,false,i==0);
    glPopMatrix();
   }
  }else for(int i=-1;i<=1;i++){
   glPushMatrix();glTranslated(0,i*(k?.33:1.06),0);
   glRotated(i>0?0:i==0?85:180,0,0,1);pessoas::desenhar(0,0,nullptr,0,false,false,false,true);glPopMatrix();
  }
  gpu::enviar();
  vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/pm-"+to_string(k)+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);
 }
}
