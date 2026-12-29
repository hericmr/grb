struct Stop {double at;string name;};
struct Leg{
 vector<P> path;vector<double> distances;vector<Stop> stops;
 double length()const{return distances.back();}
 P sample(double s)const{
  s=clamp(s,0.,length());
  int i=clamp(int(upper_bound(distances.begin(),distances.end(),s)-distances.begin()),1,int(path.size()-1));
  return path[i-1]+(path[i]-path[i-1])*((s-distances[i-1])/(distances[i]-distances[i-1]));
 }
};
struct Bus{
 static constexpr double traseira=-4.11,dianteira=4.81;
 string number;int side=0,index=0,next=0;
 vector<Leg> parts;double at=0,velocity=0,wait=0,a=0;P p;
 struct Passageiro{int look,destino;};
 vector<Passageiro> passageiros;
 int paradas=0;double alvoRede=0,idadeRede=-1;
 P entrada()const{return p+dir(a)*dianteira+dir(a).right()*1.37;}
 GLuint sign=0;
 Leg &leg(){return parts[index];}
 void place(){
  auto &l=leg();p=l.sample(at);a=(l.sample(at+3)-l.sample(at-3)).angle();
 }
 void start(double distance){
  index=0;
  while(index+1<int(parts.size())&&distance>=leg().length()){distance-=leg().length();index++;}
  at=distance;next=0;while(next<int(leg().stops.size())&&leg().stops[next].at<at)next++;
  place();
 }
 void advance(double dt,bool hold){
  if(wait>0){wait=max(0.,wait-dt);return;}
  auto &l=leg();
  double end=next<int(l.stops.size())?clamp(l.stops[next].at-4.85,0.,l.length()):l.length();
  double desired=hold?0:min(11.,sqrt(max(0.,6*(end-at))));
  velocity+=clamp(desired-velocity,-5*dt,2.35*dt);
  at+=velocity*dt;
  if(at>=end-.025){
   at=end;velocity=0;wait=3.4;
   if(next<int(l.stops.size())){next++;paradas++;}
   else {index=(index+1)%parts.size();next=0;at=0;wait=0;}
  }
  place();
 }
};
vector<Bus> fleet;int selected=0;
GLuint makeSign(const string &number){
#ifdef SANTOS_WEB
 return texturaWeb("linha-"+number,false);
#else
 auto s=cairo_image_surface_create(CAIRO_FORMAT_RGB24,384,64);auto c=cairo_create(s);
 cairo_set_source_rgb(c,.042,.059,.065);cairo_paint(c);
 cairo_select_font_face(c,"DejaVu Sans",CAIRO_FONT_SLANT_NORMAL,CAIRO_FONT_WEIGHT_BOLD);
 cairo_set_font_size(c,46);cairo_set_source_rgb(c,1,.73,.16);
 cairo_move_to(c,18,49);cairo_show_text(c,(number+"  SANTOS").c_str());cairo_destroy(c);return texture(s);
#endif
}
void loadBuses(bool graphics=true){
 ifstream in("dados/linhas.txt");string n;int side,k,m;
 while(in>>n>>side>>k>>m){
  if(fleet.empty()||fleet.back().number!=n||fleet.back().side!=side){
   fleet.emplace_back();auto &b=fleet.back();b.number=n;b.side=side;if(graphics)b.sign=makeSign(n);
  }
  auto &l=fleet.back().parts.emplace_back();
  for(int j=0;j<k;j++){
   P q;in>>q.x>>q.y;
   l.distances.push_back(j?l.length()+(q-l.path.back()).len():0.);
   l.path.push_back(q);
  }
  for(int j=0;j<m;j++){Stop stop;in>>stop.at;getline(in>>ws,stop.name);l.stops.push_back(stop);}
 }
 if(fleet.empty())throw runtime_error("Sem linhas de ônibus");
 mt19937 gen(923);
 for(auto &b:fleet){
  double length=0,best=1e6,origin=0;
  for(auto &l:b.parts){
   if(b.number=="005"&&b.side==1){
    for(size_t i=0;i<l.path.size();i++){
     double d=(l.path[i]-P{830,4325}).len();
     if(d<best){origin=length+l.distances[i];best=d;}
    }
   }
   length+=l.length();
  }
  b.start(best<20?origin:uniform_real_distribution<double>(0,length)(gen));
  if(best<20)selected=int(&b-fleet.data());
 }
}
bool overlaps(P p,const Bus &b,double pad){
 P d=p-b.p,f=dir(b.a);
 return abs(d.dot(f))<5.62+pad&&abs(d.dot(f.right()))<1.33+pad;
}
// Encosta em algum ônibus?
bool tocaOnibus(P q,double pad){
 return setores::algum(setores::Frota,fleet,q,6.2+pad,[&](const Bus &b){return overlaps(q,b,pad);});
}
void moveBuses(double dt){
 setores::atualizar(setores::Frota,fleet);
 for(auto &b:fleet){
  bool hold=false;P f=dir(b.a);
  auto ahead=[&](P q,double radius){
   P d=q-b.p;double x=d.dot(f);
   return x>0&&x<6+radius+b.velocity*b.velocity*.102&&abs(d.dot(f.right()))<2;
  };
  if((b.p-pos).len()<60){
   hold=(aBordo<0&&ahead(pos,driving?2.:.42))||(!driving&&ahead(park,2));
   setores::adiante(setores::Frota,fleet,b.p,f,12+b.velocity*b.velocity*.102,2.,[&](const Bus &other){
    if(&b!=&other&&ahead(other.p,5.7)&&f.dot(dir(other.a))>.6)hold=true;
   });
  }
  b.advance(dt,hold);
 }
}
// Atlas 1024 x 1024. Coordenadas em pixels, origem no canto superior esquerdo.
void busModel(const Bus &b){
 static GLuint atlas4402=material("onibus4402");
 glPushMatrix();relevo::apoiar(b.p,b.a);
 static constexpr double base=.36,topo=3.08,meia=1.26,ponta=5.46;
 auto ponto=[](double x,double y,double z,double u,double v){
  glTexCoord2d(u/1024,v/1024);glVertex3d(x,y,z);
 };
 box(0,0,.34,10.98,1.87,.81,0x171b1c);
 box(0,0,1.15,10.9,2.32,1.9,0x20292c);
 for(int s:{-1,1}){
  box(5.36,s*1.39,2.55,.08,.36,.065,0x202324);
  box(5.43,s*1.54,2.09,.13,.18,.49,0x16191c);
  box(5.36,s*1.54,2.13,.025,.15,.41,0x81979f);
  // Os recortes das duas vistas têm posições ligeiramente diferentes.
  glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,atlas4402);
  color(0xffffff,s>0?.96:.88);
  glBegin(GL_QUADS);
  auto lateral=[&](double x,double z,double u,double afastamento=0.){
   double t=(topo-z)/(topo-base);
   ponto(x,s*(meia+afastamento),z,u,s>0?407+231*t:88+231*t);
  };
  auto faixa=[&](double x,double u,double X,double U,double z=.36,double Z=.36){
   lateral(x,z,u);lateral(X,Z,U);lateral(X,topo,U);lateral(x,topo,u);
  };
  auto arco=[&](double x,double u){
   for(int i=0;i<20;i++){
    auto borda=[&](int j){
     double a=PI*(1-j/20.),dx=.61*cos(a);
     double z=(j==0||j==20)?base:.50+.61*sin(a);
     return array<double,3>{x+dx,u+s*54*cos(a),z};
    };
    auto [a,c,h]=borda(i);auto [d,e,k]=borda(i+1);
    faixa(a,c,d,e,h,k);
   }
  };
  arco(-2.20,s>0?330:691);arco(3.23,s>0?790:234);
  if(s<0){
   faixa(-ponta,982,-2.81,745);faixa(-1.59,637,2.62,288);faixa(3.84,180,ponta,59);
  }else{
   auto porta=[&](double x,double u){
    double abertura=.41*clamp(min(b.wait,3.4-b.wait)*4.,0.,1.);
    constexpr double h=2.67;
    faixa(x-.55,u-48,x+.55,u+48,h,h);
    for(int j:{-1,1}){
     // As folhas dobram junto aos batentes sem ultrapassar a frente.
     double a=x+j*abertura,batente=x+j*.55;
     lateral(a,base,u,.025);lateral(batente,base,u+j*48,.025);
     lateral(batente,h,u+j*48,.025);lateral(a,h,u,.025);
    }
   };
   faixa(-ponta,40,-4.66,129);porta(Bus::traseira,177);faixa(-3.56,225,-2.81,276);
   faixa(-1.59,384,-.55,472);porta(0,520);faixa(.55,568,2.62,736);
   faixa(3.84,844,4.26,863);porta(Bus::dianteira,911);faixa(5.36,959,ponta,966);
  }
  glEnd();glDisable(GL_TEXTURE_2D);
  for(double x:{-2.20,3.23}){
   glPushMatrix();glTranslated(x,s*1.075,.52);glRotated(b.at*180/(PI*.52),0,1,0);
   // Pneu e face externa da roda, com o cubo girando junto.
   glBegin(GL_QUADS);
   for(int i=0;i<32;i++){
    color(0x232527,.78+.2*cos(i*PI/16));
    for(int k:{0,1,2,3}){
     P p=dir((i+(k==1||k==2))*PI/16)*.52;
     glVertex3d(p.x,k<2?-.17:.17,p.y);
    }
   }
   glEnd();glEnable(GL_TEXTURE_2D);color(0xffffff);
   glBegin(GL_POLYGON);
   for(int i=0;i<32;i++){
    P p=dir(i*PI/16);
    ponto(.52*p.x,s*.17,.52*p.y,(x>0?790:330)+s*41*p.x,628-41*p.y);
   }
   glEnd();glDisable(GL_TEXTURE_2D);glPopMatrix();
  }
 }
 for(double x:{Bus::traseira,0.,Bus::dianteira}){
  box(x,1.21,base,1.099,.09,2.32,0x20292c);
  if(b.wait>0)for(int i=0;i<3;i++)box(x,1.265,.46+i*.13,1.07,.014,.054,0x727876);
  box(x,1.17,.34,1.09,.29,.06,0xdbaa35);
  box(x,1.26,.41,.035,.03,1.91,0xe1ad36);
 }
 color(0x232728);glBegin(GL_QUADS);
 for(auto [a,d]:array<P,3>{{{-ponta,-2.81},{-1.59,2.62},{3.84,ponta}}}){
  v({a,-meia},base);v({d,-meia},base);v({d,meia},base);v({a,meia},base);
 }
 glEnd();
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,atlas4402);
 glBegin(GL_QUADS);
 for(int s:{1,-1}){
  // Cantos chanfrados e para-brisa inclinado acima da cintura.
  for(int i=0;i<2;i++){
   auto extremidade=[&](int nivel,int j){
    double z=nivel==0?base:nivel==1?1.35:topo;
    double t=(topo-z)/(topo-base);
    double x=5.62-(nivel==2?.105:0);
    double y=abs(j)==2?meia:1.13;
    double u=abs(j)==2?1:.92;
    ponto(s*(abs(j)==2?ponta:x),-s*copysign(y,j),z,
          (s>0?134:380)+copysign(u,j)*(s>0?96+8*t:97+7*t),
          s>0?730+239*t:730+238*t);
   };
   for(int j:{-2,-1,1}){
    color(0xffffff,j==-1?1:.84);
    int k=j==-1?1:2;
    extremidade(i,j);extremidade(i,k);extremidade(i+1,k);extremidade(i+1,j);
   }
  }
 }
 color(0xffffff);
 auto teto=[&](double x,double y,double z){
  ponto(x,y,z,756-42*x,788-48*y);
 };
 for(int j:{-1,1}){
  teto(j*5.515,-1.13,topo);teto(j*ponta,-meia,topo);
  teto(j*ponta,meia,topo);teto(j*5.515,1.13,topo);
 }
 teto(-ponta,-meia,topo);teto(ponta,-meia,topo);teto(ponta,meia,topo);teto(-ponta,meia,topo);
 glEnd();glDisable(GL_TEXTURE_2D);
 box(-.43,0,topo,3.82,1.93,.16,0xd5d6cd);
 glEnable(GL_TEXTURE_2D);color(0xffffff);
 glBegin(GL_QUADS);
 teto(-2.34,-.965,3.245);teto(1.48,-.965,3.245);teto(1.48,.965,3.245);teto(-2.34,.965,3.245);
 glEnd();
 glBindTexture(GL_TEXTURE_2D,b.sign);
 glBegin(GL_QUADS);
 for(int s:{1,-1})for(P q:array<P,4>{{{0,0},{1,0},{1,1},{0,1}}}){
  double z=(s>0?3.035:2.91)-q.y*(s>0?.335:.28);
  glTexCoord2d(q.x,q.y);v({s*(5.63-.105*(z-1.35)/(topo-1.35)),s*(1-2*q.x)*(s>0?1.03:.82)},z);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 glPopMatrix();
}
void visitBus(){
 // Calcula o próximo ponto sem avançar o ônibus real.
 Bus b=fleet[selected];
 if(b.wait<=0){
  size_t i=0;
  while(i<b.parts.size()&&b.next>=int(b.leg().stops.size())){
   b.index=(b.index+1)%b.parts.size();b.next=0;i++;
  }
  if(b.next>=int(b.leg().stops.size())){tell("Linha sem ponto");return;}
  b.at=clamp(b.leg().stops[b.next].at-4.85,0.,b.leg().length());b.place();
 }
 P f=dir(b.a);
 for(double lateral:{3.3,2.6,3.9})for(double x:{0.,-1.,1.}){
  P q=b.p+f* (Bus::dianteira+x)+f.right()*lateral;
  if(blocked(q,.35))continue;
  if(driving){park=pos;parkAngle=angle;}
  limparMovimento();zerarVeiculo();
  driving=observing=paused=showMap=false;pos=q;angle=camAngle=(b.p-q).angle();speed=walk=0;
  tell("Aguarde a linha "+b.number);return;
 }
 showMap=false;tell("Ponto sem espaço livre");
}
