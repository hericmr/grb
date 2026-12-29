// Vistas e percurso da Ilha Porchat. Grava /tmp/porchat-*.png.
void testarPorchat(){
 assert(!porchat::blocos.empty());
 sessao();celular.fechar();paused=false;reset();driving=false;
 auto foto=[](const string &nome,P p,double a,double z,double incl,double t=60){
  elapsed=t;pos=p;angle=camAngle=a;refreshPeople=0;
  for(int i=0;i<4;i++){gpu::triangulos=0;world(960,540,0,z>0,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/porchat-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 int memorial=0;while(memorial<marcos::total()&&marcos::slug(memorial)!=string("memorial-dos-500-anos"))memorial++;
 auto m=[&](double x,double y){return marcos::localDe(memorial,{x,y});};
 P c{-3010,5360};
 auto olhar=[&](string n,P p,P alvo,double z,double incl,double t=60){foto(n,p,(alvo-p).angle(),z,incl,t);};
 olhar("longe",{-2100,4600},c,12,0);olhar("aerea",{-2700,4900},c,150,.25);olhar("sul",{-3250,5800},c,120,.2);olhar("costa",{-3240,5640},c,4,0);
 olhar("memorial",m(-1,26),m(0,0),2.2,0);olhar("memorial-alto",m(5,46),m(0,0),14,.25);
 olhar("entrada",{-3151,5030},{-3172,5100},0,0);olhar("ladeira",{-3228,5395},{-3228,5440},0,0);
 olhar("rotatoria",{-3012,5445},{-3040,5412},0,0);olhar("praca",{-2912,5420},{-2919,5330},0,0);olhar("noite",{-3012,5445},{-3040,5412},0,0,700);
 // Todas as ruas da ilha ficam livres e sem degraus.
 double maior=0,rampa=0;int pontos=0;
 for(auto &r:roads)for(size_t i=1;i<r.pts.size();i++){
  P a=r.pts[i-1],b=r.pts[i];double l=(b-a).len();
  for(double t=0;t<l;t+=1){
   P p=a+(b-a)*(t/l),q=a+(b-a)*(min(l,t+1)/l);
   if(!porchat::dentro(p)||p.y<5010)continue;
   if(blocked(p,1))cerr<<"bloqueada "<<r.name<<" "<<p.x<<" "<<p.y<<endl;
   assert(terreno::alturaSolo(p)==terreno::cotaRua);
   double d=abs(relevo::altura(q)-relevo::altura(p));if(d>.55)cerr<<"rampa "<<d<<" "<<p.x<<" "<<p.y<<endl;rampa=max(rampa,d);maior=max(maior,relevo::altura(p));pontos++;
  }
 }
 cerr<<pontos<<" m de ruas, até "<<maior<<" m, rampa máxima "<<rampa<<endl;assert(pontos>1500&&maior>70&&rampa<.55);
 // Do estacionamento ao parapeito do memorial.
 for(int k=0;k<=70;k++)if(blocked(m(0,-10+k*.5),.36))cerr<<"memorial bloqueado em "<<-10+k*.5<<endl;
}
