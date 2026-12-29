// Elementos estáticos compilados junto com as quadras do bairro.
GLuint ondas;
const Shape* gonzaga=nullptr;
bool noGonzaga(P p){return gonzaga && gonzaga->inside(p);}
void prepararGonzaga(){
 for(auto &s:districts)if(s.name=="Gonzaga")gonzaga=&s;
 if(!gonzaga)return;
#ifdef SANTOS_WEB
 ondas=texturaWeb("ondas",true);
#else
 auto imagem=cairo_image_surface_create(CAIRO_FORMAT_RGB24,512,512);
 auto cr=cairo_create(imagem);
 cairo_set_source_rgb(cr,.47,.46,.42);cairo_paint(cr);
 mt19937 rng(231);
 for(int j=0;j<40;j++)for(int i=-1;i<60;i++){
  double x=(i+.5*(j%2))/60.,y=j/40.;
  double tom=(cos(4*PI*y+1.55*sin(2*PI*x))>.38?.16:.88)+int(rng()%12)*.008-.05;
  cairo_set_source_rgb(cr,tom,tom*.99,tom*.93);
  cairo_rectangle(cr,x*512,y*512,8,12);cairo_fill(cr);
 }
 cairo_destroy(cr);ondas=texture(imagem,true);
#endif
 ifstream in("dados/passeios.txt");P a,b;
 while(in>>a.x>>a.y>>b.x>>b.y){
  P m=(a+b)*.5;
  if(!noGonzaga(m)||canalCollision(m,1))continue;
  city[{int(m.x/64),int(m.y/64)}].passeios.push_back({0,{a,b},""});
 }
 // Ilha entre o retorno e a pista da praia, junto à Marcílio Dias.
 for(auto &[key,c]:city)for(auto &s:c.trees){
  P p=s.pts[0];
  if((p-P{621.56,4258.53}).len()<.1){s.name="leque";s.h=6.7;}
  if((p-P{637.14,4261.74}).len()<.1){s.name="imperial";s.h=10.8;}
 }
}
void passeioGonzaga(const Shape &s){
 P a=s.pts[0],b=s.pts[1],f=dir((b-a).angle()),r=f.right()*1.09;
 double l=(b-a).len();
 bool orla=calcada::naOrla((a+b)*.5);
 double topo=orla?.009:.014;
 if(!orla){
  color(0xc2baaa);
  quad(a-r,b-r,0,topo);quad(a+r,b+r,0,topo);
  quad(a-r,a+r,0,topo);quad(b-r,b+r,0,topo);
 }
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,orla?calcada::textura:ondas);color(0xffffff);
 glBegin(GL_QUADS);
 if(orla){
  for(P p:{a-r,b-r,b+r,a+r})calcada::vertice(p,topo);
 }else{
  glTexCoord2d(0,0);v(a-r,topo);glTexCoord2d(l/3,0);v(b-r,topo);
  glTexCoord2d(l/3,1);v(b+r,topo);glTexCoord2d(0,1);v(a+r,topo);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
}
void wilson(){
 static GLuint lista=0;
 if(lista){glCallList(lista);return;}
 lista=glGenLists(1);glNewList(lista,GL_COMPILE_AND_EXECUTE);
 // Bordas interpoladas entre as guias das duas pistas.
 vector<pair<P,P>> ilha={{{594,4253},{594,4254}},{{597,4251},{597,4255}},
  {{602,4251.3},{602,4257}},{{611,4254},{611,4259.7}},
  {{628,4258},{628,4264}},{{643,4261},{643,4265.8}},{{658,4263.2},{658,4267.7}},
  {{670,4265.7},{670,4269.8}},{{678,4268.4},{678,4271.2}},{{686,4271.1},{686,4272.6}}};
 mt19937 grama(422);
 for(size_t i=1;i<ilha.size();i++){
  auto [a,b]=ilha[i-1];auto [c,d]=ilha[i];
  color(0x729745,.94+.02*(i%4));glBegin(GL_QUADS);v(a,.02);v(b,.02);v(d,.02);v(c,.02);glEnd();
  glBegin(GL_TRIANGLES);
  for(int k=0;k<140*(c-a).len();k++){
   double t=(grama()%1000)*.001,u=(grama()%1000)*.001;
   P base=(a*(1-u)+b*u)*(1-t)+(c*(1-u)+d*u)*t;
   color(k%2?0x547935:0x9cb354);
   v(base,.02);v(base+P{.05,0},.02);v(base+P{.04,.018},.06+.01*(k%5));
  }
  glEnd();
  color(0xe6dfcb);quad(a,c,terreno::cotaRua,.038);quad(b,d,terreno::cotaRua,.038);
  for(auto [u,w]:{make_pair(a,c),make_pair(b,d)})ramo(u,.026,w,.026,.094,.094,0xdedac7);
 }
 vector<P> postes={{690,4259.2},{660,4250},{632,4241.2},{603,4232.7},{574,4225.7},{542,4218.4},{510,4210.6}};
 for(size_t i=0;i<postes.size();i++){
  P p=postes[i];cylinder(p,0,10.6,.18,.105,0x868580,9);
  for(double z:{8.7,10.1})box(p.x,p.y,z,.13,1.7,.105,0x575752);
  if(!i)continue;
  for(int j=0;j<7;j++){
   auto fio=[&](double t){
    P q=postes[i-1]*(1-t)+p*t+P{0,(j%3-1)*.68};
    double h=(j<3?10.24:j<6?8.79:6.75)-(.38+.08*j)*4*t*(1-t);
    return make_pair(q,h);
   };
   for(int k=0;k<8;k++){
    auto [a,h]=fio(k/8.);auto [b,z]=fio((k+1)/8.);
    double r=j==6?.044:.019;ramo(a,h,b,z,r,r,0x29282b,4);
   }
  }
 }
 // Semáforo voltado ao tráfego no sentido oeste.
 P p{602,4232.5},q{600,4239};
 cylinder(p,0,6.4,.095,.08,0x536261);
 ramo(p,6.25,q,6.25,.085,.075,0x495352);
 box(q.x,q.y,5,.32,.58,1.43,0x222b30);
 for(int i=0;i<3;i++){
  ramo(q+P{.16,0},5.31+i*.4,q+P{.19,0},5.31+i*.4,.144,.144,i==0?0x41ef96:i==1?0x68512b:0x682e25,12);
  color(i==0?0x43ff98:i==1?0x68512b:0x682e25);
  glBegin(GL_POLYGON);
  for(int j=0;j<16;j++)v(q+P{.19,.14*cos(j*PI/8)},5.31+i*.4+.14*sin(j*PI/8));
  glEnd();
 }
 glEndList();
}
