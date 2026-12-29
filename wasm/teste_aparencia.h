// Vistas de rua, orla e skate para comparar materiais. Grava /tmp/aparencia-*.png.
void galeriaAparencia(){
 sessao();celular.fechar();paused=false;reset();driving=false;celular.fechar();
 const char *so=getenv("VISTAS"); // Lista de nomes entre vírgulas. Vazia, grava todas.
 auto foto=[so](const string &nome,P p,double a,double z,double incl,double t=60){
  if(so&&(","+string(so)+",").find(","+nome+",")==string::npos)return;
  elapsed=t;pos=p;angle=camAngle=a;refreshPeople=0;pe.piso=terreno::alturaSolo(pos);
  // Os prédios distantes são preparados aos poucos, alguns setores por quadro.
  for(int i=0;i<80;i++){gpu::triangulos=0;world(960,540,0,z>0,z,incl);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,("/tmp/aparencia-"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
  assert(glGetError()==GL_NO_ERROR);cerr<<nome<<" "<<gpu::triangulos<<" triângulos"<<endl;
 };
 // Trecho reto mais próximo de um ponto, visto do meio da pista.
 auto naRua=[&](const string &nome,P perto,double t=60){
  double melhor=1e9;P a,b;
  for(auto &r:roads)if(r.h>5)for(size_t i=1;i<r.pts.size();i++){
   P u=r.pts[i-1],w=r.pts[i];double d=((u+w)*.5-perto).len();
   if((w-u).len()>45&&d<melhor){melhor=d;a=u;b=w;}
  }
  foto(nome,a+(b-a)*.25,(b-a).angle(),0,0,t);
 };
 // Quem vive nos lugares, também com o modo econômico das máquinas fracas.
 for(auto [slug,x,y]:initializer_list<tuple<const char*,double,double>>{{"chorinho-no-aquario",1,6},{"marco-oficial-do-quilombo-do-jabaquara",-2,13.5}}){
  moradores::preparar();int m=moradores::lugarDe(slug).marco;assert(m>=0);P p=marcos::localDe(m,{x,y});
  double a=(marcos::localDe(m,{x-1,0})-p).angle();bool antes=economia;fotoComGente=true;pos=p;moradores::atualizar(.02);foto(string("moradores-")+slug,p,a,1.7,.03,20);
  economia=true;foto(string("economia-")+slug,p,a,1.7,.03,20);economia=antes;fotoComGente=false;
 }
 naRua("bairro",{1150,3700});naRua("vila",{300,3300});naRua("macuco",{2100,3500});naRua("centro",{1500,1500});
 naRua("bairro-noite",{1150,3700},700);
 foto("anacosta",{737,4200},-1.5,0,0);
 // Vitrines de frente, nas quadras com mais lojas.
 vector<pair<size_t,pair<int,int>>> quadras;for(auto &[k,q]:comercio::quadras)if(k.first>=0&&k.first<45&&k.second>20)quadras.push_back({q.size(),k});
 sort(quadras.rbegin(),quadras.rend());
 for(int k=0;k<3&&k<int(quadras.size());k++){
  P loja=comercio::quadras[quadras[k].second][0].p,rua;double melhor=1e9;
  for(auto &r:roads)for(size_t i=1;i<r.pts.size();i++){P q=closest(loja,r.pts[i-1],r.pts[i]);if((q-loja).len()<melhor){melhor=(q-loja).len();rua=q;}}
  P d=(loja-rua)*(1/max(.1,melhor));foto("lojas-"+to_string(k),rua,(d+d.right()*.7).angle(),0,0);
 }
 double a;P p=along(798,a);foto("orla",p,a,0,0);foto("predios-orla",{700,4390},-1.2,0,0);
 foto("praia",{882,4418},1.08,0,0);foto("praia-longa",{600,4400},.35,0,0);foto("beira-mar",{640,4500},PI-.2,0,0);
 // Do meio da rua, olhando para a faixa de pedestres mais próxima do ponto.
 auto naFaixa=[&](const string &nome,P perto,double z,double incl){
  asfalto::preparar();double melhor=1e9;P o,f;
  for(auto &r:roads)if(r.h>6)for(size_t i=1;i<r.pts.size();i++)for(int s:{0,1}){
   P a=r.pts[i-s],b=r.pts[i-1+s],d=b-a;double l=d.len();if(l<50||(a-perto).len()>melhor)continue;
   double x=asfalto::recuo(a,d*(1/l));if(!x||l<x+asfalto::recuo(b,d*(-1/l))+14)continue;
   melhor=(a-perto).len();f=d*(-1/l);o=a-f*(x+(z?17:8));
  }
  foto(nome,o,f.angle(),z,incl);
 };
 naFaixa("faixa",{900,3900},0,0);naFaixa("faixa-alto",{900,3900},9,.45);naFaixa("faixa-centro",{1700,1700},0,0);naFaixa("faixa-vila",{2400,4300},9,.45);
 naRua("cruzamento",{800,3950});foto("cruzamento-alto",{1150,3700},-1.2,16,.5);foto("ciclovia",{745,4150},-1.5,0,0);
 foto("cidade-alto",{900,4300},-1.9,45,.25);
 foto("skate",quebra_mar::planta(1495,372),-PI/2-.32,8,.42);foto("skate-pe",quebra_mar::pista::centro+P{-9.5,12},-.6,0,0);
 foto("skate-bowl",quebra_mar::pista::centro+P{3,-6},-2.1,0,0);
}
