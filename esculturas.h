// Estatuária da Cartografia Social. O observador está em +Y local.
namespace esculturas {
struct Secao{double z,x,y,rx,ry;};
// Perfis com eixos deslocados para acompanhar o movimento da figura.
void perfil(initializer_list<Secao> secoes,int cor,int n=16){
 auto a=secoes.begin();
 for(auto b=a+1;b!=secoes.end();a=b++){
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=n;i++){
   P d=dir(i*2*PI/n);
   double incl=((a->rx-b->rx)+(a->ry-b->ry))*.5;
   color(cor,.86-.21*d.x+.14*d.y+.24*incl/hypot(b->z-a->z,incl));
   for(auto s:{a,b})v({s->x+s->rx*d.x,s->y+s->ry*d.y},s->z);
  }
  glEnd();
 }
}
void rosto(int c,int sombra,bool perto){
 perfil({{-.124,0,.035,.034,.04},{-.075,0,.015,.085,.088},{.012,0,0,.108,.105},
         {.078,0,-.012,.098,.096},{.134,0,-.02,.045,.055},{.14,0,-.02,0,0}},c);
 if(!perto)return;
 for(int s:{-1,1}){
  oval(s*.044,.098,.024,.033,.012,.009,c);
  oval(s*.043,.099,.006,.022,.007,.005,sombra);
  oval(s*.104,-.008,-.015,.016,.015,.032,c);
  oval(s*.045,.086,-.032,.04,.013,.024,c);
 }
 perfil({{-.047,0,.11,.019,.012},{-.034,0,.12,.022,.02},{.032,0,.094,.008,.008}},c,8);
 oval(0,.104,-.072,.032,.01,.008,sombra);
 oval(0,.104,-.079,.026,.011,.007,c);
}
void iemanja(bool perto){
 constexpr int cobre=0x845a43,bronze=0x604439,patina=0x42635a,brilho=0xc59b60;
 // Rocha, cauda sinuosa com escamas e nadadeira erguida.
 glPushMatrix();glTranslated(0,0,1.48);
 for(int i=0;i<9;i++){
  P q=dir(i*2.4)*(.14+.03*(i%4));
  double h=.22+.05*(i%3);
  perfil({{0,q.x,q.y,.175,.18},{h*.67,q.x,q.y,.162,.135},
          {h,q.x+.042,q.y,.07,.061},{h+.015,q.x+.04,q.y,0,0}},i%2?0x685747:0x536761,7);
 }
 perfil({{.12,.04,0,.13,.13},{.31,-.14,0,.09,.085},{.56,-.18,0,.12,.125},
         {.88,-.12,0,.185,.16},{1.02,-.055,0,.202,.16},{1.14,0,0,.164,.133}},patina);
 for(int s:{-1,1}){
  perfil({{.15,.02,0,.06,.05},{.30,.19,.055*s,.1,.049},{.43,.31,.105*s,.12,.041},
          {.56,.425,.17*s,.06,.024},{.63,.54,.22*s,0,0}},s>0?0x547469:patina,10);
 }
 if(perto)for(int j=0;j<14;j++){
  double t=j/14.,x=-.18+.145*t*t;
  for(int k=0;k<13;k++){
   P d=dir((k+.5*(j%2))*2*PI/13);
   oval(x+d.x*(.115+.089*t),d.y*(.12+.05*t),.55+t*.53,.029,.023,.029,
        (j+k)%3?0x577366:0x718271);
  }
 }
 perfil({{1.06,-.035,0,.18,.14},{1.21,.015,0,.13,.1},{1.42,.052,0,.178,.124},
         {1.51,.055,0,.209,.108},{1.56,.055,0,.074,.082},{1.65,.05,0,.06,.061}},cobre);
 // Cabelos longos fundidos à parte posterior do torso.
 for(int i=-4;i<=4;i++){
  double x=i*.041;
  perfil({{1.01+abs(i)*.046,.13+x,-.16,.008,.012},{1.35,.09+x,-.14,.056,.07},
          {1.68,.05+x*.84,-.08,.052,.075},{1.85,.05+x*.61,-.039,.043,.066}},bronze,8);
 }
 glPushMatrix();glTranslated(.05,.034,1.72);rosto(cobre,0x402f28,perto);
 oval(0,-.029,.099,.149,.14,.096,bronze);
 if(perto)for(int j=0;j<18;j++){
  double t=j*2*PI/18;
  oval(.128*cos(t),.122*sin(t)-.035,.091+.018*cos(t*5),.044,.042,.055,bronze);
 }
 for(int i=-4;i<=4;i++){
  double x=i*.031;
  ramo({x,.074},.105,{1.27*x,.067},.255-.025*abs(i),.028,.003,brilho);
  if(perto)oval(x,.104,.109,.017,.015,.019,0xbfa673);
 }
 glPopMatrix();
 // Abebé erguido e palma aberta na direção do mar.
 ramo({-.12,0},1.49,{-.38,.045},1.29,.077,.054,cobre,10);
 ramo({-.38,.045},1.29,{-.38,.115},1.63,.057,.035,cobre,10);
 oval(-.38,.115,1.64,.055,.049,.071,cobre);
 ramo({-.38,.118},1.57,{-.40,.118},1.89,.017,.016,brilho);
 oval(-.4,.11,1.96,.146,.029,.176,brilho);
 oval(-.4,.135,1.96,.119,.016,.149,0x97b2a9);
 ramo({.236,0},1.49,{.454,.04},1.40,.074,.05,cobre,10);
 ramo({.454,.04},1.40,{.71,.1},1.6,.054,.031,cobre,10);
 oval(.77,.1,1.615,.095,.064,.027,cobre);
 if(perto)for(int i=0;i<4;i++)ramo({.79,.067+i*.021},1.62,{.90,.066+i*.022},1.64,.011,.008,cobre);
 glPopMatrix();
}
void zito(bool perto){
 constexpr int metal=0x544e46,camisa=0x686155;
 glPushMatrix();glTranslated(0,0,1.84);
 for(int s:{-1,1}){
  double x=s*.112;
  oval(x,.05,.07,.085,.163,.066,metal);
  ramo({x,0},.09,{x,-.026},.49,.049,.074,metal,10);
  ramo({x,-.026},.49,{x,0},.8,.072,.097,metal,10);
  ramo({x,0},.65,{x*.78,0},.99,.11,.122,0x403c36,12);
 }
 perfil({{.92,0,0,.195,.128},{1.03,0,0,.183,.124},{1.14,-.017,0,.167,.128},
         {1.43,-.04,0,.236,.15},{1.51,-.06,0,.226,.118},{1.56,-.06,0,.09,.079}},camisa);
 ramo({-.06,0},1.53,{-.063,0},1.655,.079,.073,metal);
 glPushMatrix();glTranslated(-.063,.018,1.72);glRotated(-15,0,0,1);
 rosto(metal,0x292722,perto);oval(0,-.019,.083,.116,.117,.08,0x393732);glPopMatrix();
 ramo({-.24,0},1.46,{-.43,0},1.61,.103,.082,camisa);
 ramo({-.43,0},1.61,{-.56,.045},1.71,.075,.055,metal);
 ramo({-.56,.045},1.71,{-.68,.14},1.97,.063,.038,metal);
 oval(-.7,.14,1.99,.05,.042,.063,metal);
 ramo({-.7,.14},2.02,{-.824,.16},2.10,.021,.012,metal);
 ramo({.137,0},1.45,{.30,0},1.27,.113,.09,camisa);
 ramo({.30,0},1.27,{.45,.03},1.02,.074,.04,metal);
 oval(.45,.04,.96,.043,.043,.081,metal);
 oval(-.36,.095,.127,.128,.128,.128,0x484339);
 if(perto)for(int i=0;i<6;i++){
  P a=dir(i*PI/3)*.126;oval(a.x-.36,a.y+.095,.127,.024,.024,.025,0x292823);
 }
 glPopMatrix();
}
void portuario(bool perto){
 constexpr int metal=0x63584c;
 glPushMatrix();glTranslated(0,0,4.2);
 perfil({{0,0,0,1.14,.84},{1.22,0,.1,1.69,1},{3.5,0,0,2.16,1.25},
         {4.14,0,0,2.1,.92},{4.48,0,0,.56,.51}},metal,8);
 ramo({0,0},4.05,{0,.38},4.97,.56,.5,metal,8);
 glPushMatrix();glTranslated(0,.56,5.04);glRotated(24,1,0,0);glScaled(7,7,7);
 rosto(metal,0x302e2b,perto);glPopMatrix();
 for(int s:{-1,1}){
  // Planos salientes do peitoral e nervuras da escultura em metal.
  if(perto){
   perfil({{2.7,s*.78,1.01,.51,.14},{3.13,s*.83,1.11,.87,.29},
           {3.87,s*.82,.86,.89,.31},{4.09,s*.8,.72,.34,.09}},0x796952,6);
   for(int k=0;k<3;k++){
    double z=1.14+k*.47;
    ramo({s*.08,1.12},z,{s*1.25,.77},z+.32,.093,.16,0x51473d,5);
   }
  }
  ramo({s*1.72,0},3.6,{s*2.65,.09},5.87,.77,.59,metal,7);
  ramo({s*2.65,.09},5.87,{s*1.39,.21},7.09,.59,.37,metal,7);
  oval(s*1.2,.26,7.15,.63,.4,.36,metal);
  if(perto)for(int i=0;i<4;i++)ramo({s*1.44,.42},7.02+i*.134,{s*.72,.5},7.06+i*.12,.091,.069,metal);
 }
 perfil({{5.93,0,-.72,1.68,.69},{6.6,-.17,-.61,2.45,1.1},{7.42,0,-.62,1.74,.87},
         {7.8,-.22,-.6,.58,.38},{7.84,0,-.61,0,0}},0x766656,9);
 glPopMatrix();
}
}
