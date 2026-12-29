// Fotos de cada modelo y comparación de coste con y sin la flota.
#include <set>
void fotoFrota(const string &nome){
 for(int i=0;i<4;i++)world(960,540,0);
 gpu::enviar();glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
 png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
 assert(png_image_write_to_file(&im,("/tmp/frota-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));assert(glGetError()==GL_NO_ERROR);
}
void prepararFrota(){
 sessao();celular.fechar();reset();paused=false;zerarVeiculo();speed=0;driving=true;modelo=celta::tipo;
 pos=park=along(798,angle)+dir(angle).right()*2.48;camAngle=angle;
}
void fotosFrota(){
 prepararFrota();ajustes::transito=0;
 for(int i=0;i<frota::total;i++){
  condutores.fill({});traffic.clear();vagas.clear();people.clear();fleet.clear();
  modelo=frota::base+i;P f=dir(angle);
  vagas.push_back({pos+f*6.5-f.right()*3.2,angle+2.3,modelo});    // de cerca, tres cuartos
  vagas.push_back({pos+f*6.5+f.right()*3.4,angle+PI/2,modelo});   // de lado
  vagas.push_back({pos+f*30,angle+PI/2,modelo});                  // versión lejana
  update(.01,0,0,false,false);fotoFrota(frota::fichas[i].arquivo);
 }
}
struct CusteFrota{double mediana,p95,maximo;int triangulos,chamadas;};
CusteFrota resumir(vector<double> ms,double tri,double cha){
 sort(ms.begin(),ms.end());size_t n=ms.size();return {ms[n/2],ms[n*95/100],ms.back(),int(tri/n),int(cha/n)};
}
// Tráfico real o persecución de 3 estrellas por la misma ruta. Solo cambia la flota.
CusteFrota medirFrota(int nivel,bool fuga){
 frota::ligada=nivel;prepararFrota();viario::sorteio.seed(1978);dev::executar("frota "+to_string(nivel));iniciarTransito();
 P destino{2600,3300};auto caminho=rota::calcular(pos,destino,false,nullptr);assert(caminho.size()>4);
 pos=caminho[0];size_t k=1;if(fuga)policia::definirEstrelas(3);
 vector<double> ms;double tri=0,cha=0;const double v=fuga?22:11;
 for(int q=0;q<560&&k<caminho.size();q++){
  for(int i=0;i<5;i++){
   double anda=v*.01;
   while(k<caminho.size()&&anda>0){P d=caminho[k]-pos;double l=d.len();if(l<=anda){pos=caminho[k++];anda-=l;}else{pos=pos+d*(anda/l);angle=d.angle();anda=0;}}
   speed=v;elapsed+=.01;myHP=100;if(fuga)policia::caso.retido=0;
   moverTransito(.01,{pos},true);if(fuga)policia::atualizar(.01);
  }
  camAngle=angle;gpu::triangulos=gpu::chamadas=0;
  auto t=chrono::steady_clock::now();world(960,540,0);gpu::enviar();glFinish();
  double d=chrono::duration<double,milli>(chrono::steady_clock::now()-t).count();
  if(q>=60){ms.push_back(d);tri+=gpu::triangulos;cha+=gpu::chamadas;}
 }
 if(fuga)policia::definirEstrelas(0);
 return resumir(ms,tri,cha);
}
void compararFrota(bool fuga){
 cerr<<"GPU "<<glGetString(GL_RENDERER)<<endl;
 // Una vuelta de calentamiento y después alternado, para no favorecer a ninguno.
 medirFrota(1,fuga);
 for(int n:{0,1,1,0,0,1}){auto c=medirFrota(n,fuga);
  cerr<<(fuga?"fuga":"trafico")<<" frota "<<n<<": mediana "<<c.mediana<<" ms, p95 "<<c.p95<<", max "<<c.maximo<<", triangulos "<<c.triangulos<<", llamadas "<<c.chamadas<<endl;}
}

// Doce coches cerca de la cámara: los habituales y los nuevos, alternados cuadro a cuadro.
void lotarFrota(){
 prepararFrota();ajustes::transito=0;condutores.fill({});traffic.clear();people.clear();fleet.clear();vagas.clear();
 const int comuns[]={1,2,gol::tipo,celta::tipo,0x1d86ae,0xf7f1e0,0xf1ae26,0x41526b,0x8f4541,0x235954,gol::tipo,celta::tipo};
 P f=dir(angle);vector<Estacionado> grupos[2];
 for(int g=0;g<2;g++)for(int i=0;i<9;i++)grupos[g].push_back({pos+f*(5+4.6*(i/3))+f.right()*((i%3-1)*3.2),angle+.3*i,g?frota::base+i:comuns[i]});
 vector<double> ms[2];double tri[2]{},cha[2]{},primero=0;
 for(int q=0;q<1200;q++){int g=q%2;vagas=grupos[g];gpu::triangulos=gpu::chamadas=0;glFinish();
  auto t=chrono::steady_clock::now();world(960,540,0);gpu::enviar();glFinish();
  double d=chrono::duration<double,milli>(chrono::steady_clock::now()-t).count();if(q==1)primero=d;
  if(q>=80){ms[g].push_back(d);tri[g]+=gpu::triangulos;cha[g]+=gpu::chamadas;}}
 for(int g=0;g<2;g++){auto c=resumir(ms[g],tri[g],cha[g]);cerr<<(g?"nuevos":"comunes")<<": mediana "<<c.mediana<<" ms, p95 "<<c.p95<<", triangulos "<<c.triangulos<<", llamadas "<<c.chamadas<<endl;}
 cerr<<"primer cuadro cargando los 12 a la vez: "<<primero<<" ms"<<endl;vagas=grupos[1];fotoFrota("lotado");
 // Coste de cada modelo: doce iguales frente a doce Gol.
 for(int i=0;i<frota::total;i++){vector<double> m[2];double tr=0;for(int q=0;q<160;q++){int g=q%2;vagas=grupos[1];for(auto &c:vagas)c.tipo=g?frota::base+i:gol::tipo;gpu::triangulos=0;glFinish();
  auto t=chrono::steady_clock::now();world(960,540,0);gpu::enviar();glFinish();if(q>=20){m[g].push_back(chrono::duration<double,milli>(chrono::steady_clock::now()-t).count());tr+=g?gpu::triangulos:-gpu::triangulos;}}
  for(auto &v:m)sort(v.begin(),v.end());cerr<<frota::fichas[i].nome<<": "<<showpos<<(m[1][35]-m[0][35])/12<<" ms por coche frente al Gol, "<<int(tr/70/12)<<" triangulos"<<noshowpos<<endl;}
}
