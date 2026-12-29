// Cenários repetíveis. O cronômetro inclui o término da renderização, sem VSync.
void medirCiclovia(){
 iniciarEntregador();locate();moverTransito(.05,{pos,park},true);populate();
 auto normal=people;
 cerr<<"GPU "<<glGetString(GL_RENDERER)<<" | 960x540"<<endl;
 for(int cena=0;cena<3;cena++){
  int n=cena==0?0:cena==1?int(normal.size()):48;
  people.clear();
  if(cena==2){
   P f=dir(camAngle);
   for(int i=0;i<n;i++)
    people.push_back({pos+f*(7+9*(i/6))+f.right()*((i%6-2.5)*2),f,1.,i*.3,1.,0,0,0,i+1});
  }else if(n)people=normal;
  vector<double> ms;
  for(int k=-8;k<60;k++){
   for(auto &p:people)p.phase+=.12;
   gpu::triangulos=0;
   auto inicio=chrono::steady_clock::now();
   world(960,540,0);gpu::enviar();glFinish();
   auto fim=chrono::steady_clock::now();
   assert(glGetError()==GL_NO_ERROR);
   if(k>=0)ms.push_back(chrono::duration<double,milli>(fim-inicio).count());
  }
  sort(ms.begin(),ms.end());
  cerr<<n<<" pedestres | "<<gpu::triangulos<<" triângulos | mediana "<<ms[30]<<" ms | p95 "<<ms[56]<<" ms"<<endl;
 }
}
