// Marcos arquitetônicos sob medida — Lote 2 + Reforma fiel da Biblioteca Municipal Mário Faria (Posto 6).
// Inclui:
//   #51  Biblioteca Municipal "Mário Faria" (mesma estrutura de Posto de Salvamento e direção de entrada do Cine Arte Posto 4)
//   #218 Outeiro de Santa Catarina (rochas matrizes de granito + Casa Acastelada de João Éboli, 1884)
//   #225 Farol Quebrado do Canal 6 (ruína marítima octogonal de concreto armado com vergalhões expostos e baliza solar)
//   #233 Orquidário Municipal de Santos (pórtico da Praça Washington com buganvílias, Fonte Ninfa de Náiade 1940 e estufa ripada)
//   #244 Teatro Municipal de Santos (esplanada brutalista elevada, rampa monumental e foyer — Canal 1)
//   #48  Teatro Patrícia Galvão (caixa cênica brutalista, galeria de arte e marquise — Av. Francisco Manoel)
// Compatível com OpenGL nativo e WebGL2/GLES3 (wasm/grafico.h).
namespace lote2 {

inline void cx(double x,double y,double z,double l,double w,double h,int c,double lf=.96){
 blocoM(x,y,z,l,w,h,c,lf);
}

// =========================================================================
// #51 BIBLIOTECA MUNICIPAL "MÁRIO FARIA" (Posto 6 — Praia da Aparecida)
// Mesma estrutura arquitetônica de Posto de Salvamento e orientação da entrada (+Y voltado
// para a avenida da orla) do Cine Arte Posto 4 (`cine_arte.h`), acrescida da ala traseira
// de leitura (-Y voltada para a praia, conforme polígono real OSM).
// =========================================================================
inline void gradePosto(P a,P b,double z0,double z1,int vaos,double alt=.96,int cor=0xc13330){
 for(int k=0;k<=vaos;k++){
  double t=double(k)/vaos;P p=a+(b-a)*t;double zb=z0+(z1-z0)*t;
  ramo(p,zb,p,zb+alt,.032,.032,cor,8);
 }
 for(double k:{.27,.61,1.0}){
  double r=(k>.99)?.035:.020;
  ramo(a,z0+k*alt,b,z1+k*alt,r,r,cor,8);
 }
}

inline void venezianaPosto(double x,double y,double z,double w,double h){
 cx(x,y,z,w+.09,.095,h+.08,0xbab6a8);
 cx(x,y+.06,z+.035,w,.044,h,0x282d2b);
 for(double a=.09;a<h;a+=.12)cx(x,y+.10,z+a,w,.085,.032,0x9f9d8d);
}

void biblioteca_mario_faria(bool perto){
 constexpr int cal=0xfff8e8,vermelho=0xc13330,aco=0x767774,ferro=0x3e4242;

 // 1) Terraço pavimentado em placas moduladas (idêntico ao Cine Arte) + base da ala de leitura
 cx(0,0,.012,12.4,13.65,.079,0xaea697);
 for(int i=0;i<10;i++)for(int j=0;j<11;j++)
  cx((i-4.5)*1.24,(j-5)*1.24,.091,1.22,1.22,.023,(i+3*j)%5?0xdad0bc:0xd2c8b6);
 cx(.35,-9.1,.012,8.6,9.4,.095,0xc8bfac);
 // Caminho pavimentado frontal ligando a entrada (+Y) ao passeio/ciclovia da Av. Bartolomeu de Gusmão
 color(0xd6cbb6,1.0);glBegin(GL_QUADS);
 v({-1.66,6.8},.114);v({1.06,6.8},.114);v({1.85,12.8},.113);v({-.85,12.8},.113);
 glEnd();
 for(int s:{-1,1}){
  cx(s*6.13,5.76,.08,1.61,1.87,.13,0xc5bda8);
  cx(s*6.13,5.76,.21,1.48,1.74,.035,0x748345);
 }

 // 2) Pavilhão principal do Posto 6 (9.8 × 9.4 × 3.56 m) com reboco e pedra rústica
 cx(0,0,.05,9.8,9.4,3.56,cal);
 painelOff(tex_cine_reboco,{-4.9,4.706},{4.9,4.706},.11,3.61,0,0,1,1,0,1.0);
 painelOff(tex_cine_reboco,{4.9,-4.706},{-4.9,-4.706},.11,3.61,0,0,1,1,0,.88);
 painelOff(tex_cine_reboco,{-4.906,-4.7},{-4.906,4.7},.11,3.61,0,0,1,1,0,.94);
 painelOff(tex_cine_reboco,{4.906,4.7},{4.906,-4.7},.11,3.61,0,0,1,1,0,.92);
 painelOff(tex_cine_pedra,{1.28,4.724},{4.57,4.724},.11,3.61,0,0,1,1,0,1.0);
 painelOff(tex_cine_pedra,{4.915,4.42},{4.915,.12},.11,3.61,0,0,1,1,0,.90);
 // Anexo lateral de salvamento (+X)
 cx(5.38,-1.94,.10,1.08,3.5,2.03,cal);
 cx(5.38,-1.94,2.13,1.17,3.6,.093,0xf3ebdd);
 painelOff(tex_cine_salva,{5.93,-1.54},{5.93,-2.34},.92,1.77,.02,0,1,1,0,.98);

 // 3) Entrada principal na face +Y (mesma composição arquitetônica do Cine Arte Posto 4)
 cx(-.32,4.718,.17,2.61,.08,2.99,ferro);
 for(int s:{-1,1}){
  double x=-.32+s*.576;
  cx(x,4.78,.28,1.136,.028,2.48,0x263334);
  cx(x,4.802,1.33,1.15,.026,.128,0x246945);
  cx(x,4.801,.29,1.15,.028,.095,0x474944);
  cx(-.32+s*.102,4.86,1.14,.032,.062,.44,0xd8cfb5);
 }
 for(double x:{-1.55,.91})cx(x,4.88,.15,.113,.41,2.97,cal);
 // Marquise vermelha e placa oficial "Biblioteca Municipal Mário Faria • Posto 6"
 cx(-.32,5.19,3.05,3.03,1.20,.155,vermelho);
 cx(-.32,5.68,3.20,3.16,.184,1.04,cal);
 painelOff(tex_placa_biblioteca,{-1.88,5.78},{1.24,5.78},3.21,4.23,.01,0,1,1,0,1.02);
 cx(-.32,5.38,.112,2.78,1.24,.17,0xcebfa7);
 cx(-.32,5.99,.11,2.78,.072,.172,0xf3b635);
 // Cartazes culturais ao lado da rampa
 painelOff(tex_bib_cartaz,{-4.68,4.72},{-3.58,4.72},1.32,2.82,.01,0,1,1,0,1.0);
 painelOff(tex_bib_cartaz,{-3.40,4.72},{-2.30,4.72},1.32,2.82,.01,0,1,1,0,.98);

 if(perto){
  // Rampa de acessibilidade com guarda-corpo tubular vermelho (-X) e bicicletário de inox (+X)
  for(int s:{-1,1})gradePosto({-4.44,5.405+s*.58},{-1.71,5.405+s*.58},.12,.28,3,.80);
  glPushMatrix();glTranslated(-3.075,5.402,.12);glRotated(-3.35,0,1,0);
  cx(0,0,-.134,2.74,1.18,.134,0xe5dac5);glPopMatrix();
  gradePosto({1.01,4.87},{1.01,5.98},.28,.28,1,.79);
  for(int i=0;i<6;i++){
   double x=1.55+i*.523;
   P a{x,4.975},b{x,5.67};
   ramo(a,.12,a,.836,.031,.031,aco,8);ramo(b,.12,b,.836,.031,.031,aco,8);
   ramo(a,.836,b,.836,.031,.031,aco,8);
   for(P p:{a,b})cilindroCor(p,.12,.16,.08,.08,10,ferro);
  }
  // Venezianas laterais
  glPushMatrix();glRotated(90,0,0,1);
  venezianaPosto(-.12,4.95,1.92,1.08,.54);venezianaPosto(3.17,4.95,1.92,1.08,.54);
  gradePosto({-4.16,5.51},{1.55,5.51},.38,.12,4,.82);
  glPopMatrix();
 }

 // 4) Laje vermelha, guarda-corpo superior e Torre Central de Salvamento (POSTO 6)
 cx(0,0,3.61,10.12,9.68,.23,vermelho);
 cx(0,0,3.84,9.89,9.48,.052,0xe8ddc9);
 cx(0,0,3.892,1.26,1.44,3.68,cal);
 cx(0,0,7.572,1.42,1.56,.12,vermelho);
 for(int s:{-1,1}){
  glPushMatrix();glRotated(s<0?180:0,0,0,1);
  painelOff(tex_cine_salva,{-.55,.726},{.55,.726},6.09,7.45,.01,0,1,1,0,1.0);
  painelOff(tex_posto6,{-.73,.758},{.73,.758},7.692,7.99,.01,0,1,1,0,1.0);
  cx(0,.707,7.69,1.48,.085,.302,cal);
  glPopMatrix();
 }
 cx(0,0,5.08,2.86,1.64,.13,vermelho);
 cx(0,0,6.83,2.89,1.59,.103,vermelho);
 ramo({0,0},7.69,{0,0},9.52,.027,.027,aco,8);
 if(perto){
  for(int s:{-1,1}){
   gradePosto({-4.81,s*4.61},{4.81,s*4.61},3.89,3.89,6,1.03);
   gradePosto({s*4.81,-4.61},{s*4.81,4.61},3.89,3.89,6,1.03);
   gradePosto({s*1.37,-.79},{s*1.37,.78},5.2,5.2,2,.76);
   for(int j=0;j<8;j++)cx(s*1.02,-2.88+.274*j,3.945+j*.166,.79,.29,.093,vermelho);
   gradePosto({s*1.37,-2.88},{s*1.37,-.8},3.99,5.19,3,.78);
  }
  gradePosto({-1.38,.78},{1.38,.78},5.2,5.2,3,.76);
 }

 // 5) Ala traseira do salão de leitura voltada para o mar (-Y, polígono OSM 6.2 × 8.4 m)
 double rx=.35,ry=-8.85,rl=6.24,rw=8.36;
 cx(rx,ry,.10,rl,rw,3.38,cal);
 painelOff(tex_cine_reboco,{rx+rl/2,ry-rw/2},{rx-rl/2,ry-rw/2},.12,3.48,.01,0,1,1,0,.92);
 painelOff(tex_cine_reboco,{rx-rl/2,ry-rw/2},{rx-rl/2,ry+rw/2},.12,3.48,.01,0,1,1,0,.95);
 painelOff(tex_cine_reboco,{rx+rl/2,ry+rw/2},{rx+rl/2,ry-rw/2},.12,3.48,.01,0,1,1,0,.94);
 // Laje vermelha contínua cobrindo o salão de leitura
 cx(rx,ry-.15,3.48,rl+.48,rw+.48,.22,vermelho);
 cx(rx,ry-.15,3.70,rl+.22,rw+.22,.05,0xe8ddc9);
 // Amplas janelas envidraçadas do salão de leitura com vista para a Praia da Aparecida
 for(int k=0;k<3;k++){
  double wy=ry-2.6+k*2.45;
  for(double sx:{-1.0,1.0}){
   cx(rx+sx*(rl/2+.02),wy,1.05,.08,1.82,1.72,0x234247);
   cx(rx+sx*(rl/2+.05),wy,.98,.14,1.94,.10,0xd6cbb6);
  }
 }
 // Janelão panorâmico voltado para a areia/mar (-Y)
 cx(rx,ry-rw/2-.02,1.05,4.35,.08,1.75,0x234247);
 cx(rx,ry-rw/2-.05,.98,4.55,.14,.10,0xd6cbb6);
}

// =========================================================================
// #218 OUTEIRO DE SANTA CATARINA (Rochas matrizes + Casa Acastelada de João Éboli)
// =========================================================================
inline void rochaFacetada(double cx0,double cy0,double z0,double rx,double ry,double h,int cBase){
 const int n=9,cam=5;
 for(int j=0;j<cam;j++){
  double t0=double(j)/cam,t1=double(j+1)/cam;
  double f0=1.0-.16*t0-.26*t0*t0,f1=1.0-.16*t1-.26*t1*t1;
  double za=z0+h*t0,zb=z0+h*t1;
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=n;i++){
   int k=i%n;
   double a=k*2*PI/n+.22*sin(k*2.3+j);
   double wob=.86+.20*sin(k*1.9+j*1.4)+.08*cos(k*3.1);
   double wob1=.86+.20*sin(k*1.9+(j+1)*1.4)+.08*cos(k*3.1);
   P p0{cx0+cos(a)*rx*f0*wob,cy0+sin(a)*ry*f0*wob};
   P p1{cx0+cos(a)*rx*f1*wob1,cy0+sin(a)*ry*f1*wob1};
   color(cBase,(.76+.18*sin(a)+.08*cos(a))*(.90+.12*t0));
   v(p0,za);v(p1,zb);
  }
  glEnd();
 }
 // Topo irregular da rocha
 color(cBase,.98);glBegin(GL_POLYGON);
 for(int k=0;k<n;k++){
  double a=k*2*PI/n+.22*sin(k*2.3+cam);
  double wob=.86+.20*sin(k*1.9+cam*1.4)+.08*cos(k*3.1);
  v({cx0+cos(a)*rx*.58*wob,cy0+sin(a)*ry*.58*wob},z0+h);
 }
 glEnd();
}

void outeiro_santa_catarina(bool perto){
 constexpr int tijolo=0x9d4e33;
 constexpr int ocre=0xd8c39b;
 constexpr int pedra=0x8b8374;
 constexpr int ferro=0x26292c;

 // 1) Plataforma base de pedra na Rua Visconde do Rio Branco (16 × 16 m)
 cx(0,0,0,16.4,16.2,.24,0xbab19e,.96);

 // 2) Dois grandes blocos aflorados de rocha granítica (Outeiro histórico)
 rochaFacetada(-4.05,-.2,.24,3.85,5.15,5.25,0x64615a);
 rochaFacetada(-5.6,1.8,.24,2.15,2.55,3.20,0x58554f);
 rochaFacetada(4.15,.15,.24,3.75,4.95,5.45,0x5e5b54);
 rochaFacetada(5.5,-2.1,.24,2.20,2.70,3.60,0x6c6961);

 // Embasamentos de pedra rústica sobre as rochas nivelando o castelinho
 cx(-3.5,-.3,4.65,5.8,7.4,.95,pedra,.94);
 painelOff(tex_cine_pedra,{-6.4,3.41},{-.6,3.41},4.65,5.60,.02,0,1.6,.5,0,.98);
 painelOff(tex_cine_pedra,{-6.4,-4.0},{-6.4,3.4},4.65,5.60,.02,0,1.8,.5,0,.92);
 cx(4.1,.25,4.85,4.7,5.2,.95,pedra,.96);
 painelOff(tex_cine_pedra,{1.75,2.86},{6.45,2.86},4.85,5.80,.02,0,1.3,.5,0,1.0);
 painelOff(tex_cine_pedra,{6.46,2.85},{6.46,-2.35},4.85,5.80,.02,0,1.4,.5,0,.96);

 // 3) Arco de tijolos e abóbada unindo os dois matacões sobre a passagem/escadaria central
 // Escadaria central sob o arco (y=+4.8 -> +0.5)
 for(int i=0;i<8;i++){
  cx(0,4.8-i*.52,.24,2.55,.56,.20+i*.22,0xa9a08e,.96);
 }
 ramo({-1.28,4.9},.45,{-1.28,1.1},2.15,.035,.035,ferro,6);
 ramo({1.28,4.9},.45,{1.28,1.1},2.15,.035,.035,ferro,6);
 // Ponte em arco de tijolo aparente (x ∈ [-2.0, 2.0], z=2.8..5.6)
 const int na=12;
 for(int i=0;i<na;i++){
  double a0=PI*i/na,a1=PI*(i+1)/na;
  double x0=-1.95*cos(a0),x1=-1.95*cos(a1);
  double z0=3.15+1.65*sin(a0),z1=3.15+1.65*sin(a1);
  // Intradorso da abóbada
  color(tijolo,.82+.12*sin(a0));
  glBegin(GL_QUADS);v({x0,-3.2},z0);v({x1,-3.2},z1);v({x1,3.2},z1);v({x0,3.2},z0);glEnd();
  // Tímpanos frontal (+Y) e traseiro (-Y) preenchendo até z=5.6
  for(double yy:{3.2,-3.2}){
   color(tijolo,yy>0?1.0:.86);
   glBegin(GL_QUADS);v({x0,yy},z0);v({x1,yy},z1);v({x1,yy},5.6);v({x0,yy},5.6);glEnd();
  }
 }

 // Escadaria lateral de pedra contornando a rocha esquerda com guarda-corpo de ferro
 for(int i=0;i<10;i++){
  double sy=4.4-i*.44,sz=.24+i*.31;
  cx(-2.35-i*.28,sy,.24,1.35,.52,sz+.24,pedra,.94);
 }
 cx(-6.05,-.4,3.35,2.2,4.4,2.25,pedra,.92);
 for(int i=0;i<6;i++)cx(-6.05,-2.2+i*.52,3.35,1.8,.55,.36*(i+1),0xa89f8d,.96);
 ramo({-2.2,4.5},1.25,{-5.1,.4},4.35,.035,.035,ferro,6);
 ramo({-6.9,-2.4},4.35,{-6.9,.9},6.45,.035,.035,ferro,6);
 if(perto){
  for(int i=0;i<=8;i++){
   double t=i/8.;P p=P{-2.2,4.5}*(1-t)+P{-5.1,.4}*t;
   ramo(p,.45+t*3.1,p,1.25+t*3.1,.022,.022,ferro,5);
  }
 }

 // 4) Corpo central acastelado de 2 pavimentos (z=5.6..12.8, x=-0.6, y=-0.3, l=6.9, w=7.2)
 double cxM=-.65,cyM=-.30,hxM=3.45,hyM=3.60;
 P mA{cxM-hxM,cyM-hyM},mB{cxM+hxM,cyM-hyM},mC{cxM+hxM,cyM+hyM},mD{cxM-hxM,cyM+hyM};
 paredeTex(tex_outeiro_parede,mD,mC,5.6,12.7,4.2,1.02);
 paredeTex(tex_outeiro_parede,mB,mA,5.6,12.7,4.2,.88);
 paredeTex(tex_outeiro_parede,mA,mD,5.6,12.7,4.2,.92);
 paredeTex(tex_outeiro_parede,mC,mB,5.6,12.7,4.2,.95);
 color(0x8e432b,.96);glBegin(GL_QUADS);v(mA,12.7);v(mB,12.7);v(mC,12.7);v(mD,12.7);glEnd();
 // Cornija de tijolos + platibanda com ameias medievais
 faixaM(mD,mC,9.1,9.38,.16,tijolo,1.0);
 faixaM(mB,mA,9.1,9.38,.16,tijolo,.88);
 faixaM(mD,mC,12.35,12.85,.24,tijolo,1.02);
 faixaM(mB,mA,12.35,12.85,.24,tijolo,.88);
 faixaM(mA,mD,12.35,12.85,.24,tijolo,.92);
 ameiasM(mD,mC,12.85,.22,tijolo,perto);
 ameiasM(mB,mA,12.85,.22,tijolo,perto);
 ameiasM(mA,mD,12.85,.22,tijolo,perto);
 serieVaos(tex_outeiro_janela,mD,mC,2,1.45,6.15,8.75,.08,-1,1.02,perto);
 serieVaos(tex_outeiro_janela,mD,mC,2,1.35,9.65,11.95,.08,-1,1.02,perto);
 serieVaos(tex_outeiro_janela,mB,mA,2,1.45,6.15,8.75,.08,-1,.88,perto);
 serieVaos(tex_outeiro_janela,mB,mA,2,1.35,9.65,11.95,.08,-1,.88,perto);

 // 5) Ala menor esquerda com telhado cerâmico (x=-5.35, y=-0.35, l=2.5, w=5.6, z=5.6..9.3)
 double ax0=-6.6,ax1=-4.1,ay0=-3.1,ay1=2.5;
 P aA{ax0,ay0},aB{ax1,ay0},aC{ax1,ay1},aD{ax0,ay1};
 paredeTex(tex_outeiro_parede,aD,aC,5.6,9.2,3.8,1.0);
 paredeTex(tex_outeiro_parede,aB,aA,5.6,9.2,3.8,.86);
 paredeTex(tex_outeiro_parede,aA,aD,5.6,9.2,3.8,.90);
 painelOff(tex_outeiro_janela,{ax0+.45,ay1},{ax1-.45,ay1},6.15,8.55,.08,0,1,1,0,1.0);
 painelOff(tex_outeiro_janela,{ax0,ay0+1.9},{ax0,ay1-1.9},6.15,8.55,.08,0,1,1,0,.92);
 telhadoGable(ax0-.25,ax1+.1,ay0-.25,ay1+.25,9.2,10.55,tex_telha,0xa84226,1.0);

 // 6) Torre quadrada acastelada de canto (x=+4.1, y=+0.25, l=4.3, w=4.5, z=5.8..16.2)
 double tx=4.1,ty=.25,thx=2.15,thy=2.25;
 P tA{tx-thx,ty-thy},tB{tx+thx,ty-thy},tC{tx+thx,ty+thy},tD{tx-thx,ty+thy};
 paredeTex(tex_outeiro_parede,tD,tC,5.8,15.5,4.0,1.04);
 paredeTex(tex_outeiro_parede,tC,tB,5.8,15.5,4.0,.98);
 paredeTex(tex_outeiro_parede,tB,tA,5.8,15.5,4.0,.88);
 paredeTex(tex_outeiro_parede,tA,tD,5.8,15.5,4.0,.92);
 color(ocre,.96);glBegin(GL_QUADS);v(tA,15.5);v(tB,15.5);v(tC,15.5);v(tD,15.5);glEnd();
 // Porta arqueada de madeira e balcão de ferro na torre
 painelOff(tex_porta_colonial,{tx-.85,ty+thy},{tx+.85,ty+thy},5.8,8.7,.09,0,1,1,0,1.0);
 painelOff(tex_outeiro_janela,{tx-.82,ty+thy},{tx+.82,ty+thy},9.3,12.1,.09,0,1,1,0,1.02);
 // Pequena sacada de ferro no 2º nível da torre
 cx(tx,ty+thy+.32,9.2,2.1,.64,.12,pedra,1.0);
 ramo({tx-.98,ty+thy+.60},10.0,{tx+.98,ty+thy+.60},10.0,.03,.03,ferro,5);
 painelOff(tex_outeiro_janela,{tx-.68,ty+thy},{tx+.68,ty+thy},12.6,14.7,.09,0,1,1,0,1.02);
 painelOff(tex_outeiro_janela,{tx+thx,ty+.72},{tx+thx,ty-.72},10.2,13.2,.09,0,1,1,0,.98);
 painelOff(tex_outeiro_janela,{tx+.68,ty-thy},{tx-.68,ty-thy},11.8,14.4,.09,0,1,1,0,.88);
 // Matacães (mísulas de tijolo em balanço) e coroamento com ameias medievais
 faixaM(tD,tC,15.05,15.75,.32,tijolo,1.04);
 faixaM(tC,tB,15.05,15.75,.32,tijolo,.98);
 faixaM(tB,tA,15.05,15.75,.32,tijolo,.88);
 faixaM(tA,tD,15.05,15.75,.32,tijolo,.92);
 ameiasM(tD,tC,15.75,.30,ocre,perto);
 ameiasM(tC,tB,15.75,.30,ocre,perto);
 ameiasM(tB,tA,15.75,.30,ocre,perto);
 ameiasM(tA,tD,15.75,.30,ocre,perto);
}

// =========================================================================
// #225 FAROL QUEBRADO DO CANAL 6 (Ruína marítima de concreto armado no mar)
// =========================================================================
void farol_quebrado(bool perto){
 constexpr int craca=0x333a2d;
 constexpr int concTopo=0x9d9b91;
 constexpr int concInt=0x585751;
 constexpr int ferrugem=0x6b3520;
 constexpr int inox=0x9aa3ab;

 // 1) Sapata / patamar de atracação na cota da maré (+Y, coincide com pisos_sobre_agua [0, 7.2, 5.6, 3.8])
 cx(0,6.8,-2.6,5.8,4.2,2.75,craca,.90);
 cx(0,6.8,.15,5.6,4.0,.32,0x8b8a80,.98);
 // Cabeços de amarração enferrujados e escada marinheiro
 for(double sx:{-2.1,2.1}){
  cilindroCor({sx,8.3},.47,.88,.16,.14,10,ferrugem,.95);
  cilindroCor({sx,8.3},.85,.96,.22,.22,10,ferrugem,1.0);
 }

 // 2) Grande bloco octogonal de fundação (caixão marítimo r=5.3 m, z=-1.6..2.25)
 cilindroCor({},-2.6,.68,5.42,5.36,8,craca,.90);
 cilindroTex({},.68,2.18,5.36,5.28,8,tex_concreto_mar,4.0,1.0,1.0);
 cilindroCor({},2.18,2.42,5.28,4.85,8,concTopo,1.02);
 // Colar octogonal intermediário
 cilindroTex({},2.42,3.28,3.92,3.82,8,tex_concreto_mar,3.0,.6,1.0);
 cilindroCor({},3.28,3.44,3.82,3.46,8,concTopo,1.03);

 // 3) Fuste octogonal/16 faces troncado e fraturado (demolição interrompida em 2009)
 const int N=16;
 auto zFratura=[](int i){
  // Mordida dramática demolida voltada para SE/frente (+Y/+X, índices 1..7), parede alta preservada atrás
  static const double h[16]={7.55,6.45,5.48,5.15,5.38,5.05,5.72,6.65,7.85,8.35,8.58,8.45,8.62,8.40,8.12,7.82};
  return h[((i%16)+16)%16];
 };
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,tex_concreto_mar);
 for(int i=0;i<N;i++){
  double a0=i*2*PI/N,a1=(i+1)*2*PI/N;
  P d0=dir(a0),d1=dir(a1);
  double z0=zFratura(i),z1=zFratura(i+1);
  double t0=(z0-3.44)/5.4,t1=(z1-3.44)/5.4;
  double rB=3.36,rT0=3.36-.46*t0,rT1=3.36-.46*t1;
  color(0xffffff,.88+.12*d0.y+.06*d0.x);
  glBegin(GL_QUADS);
  glTexCoord2d(double(i)/N*3.,1.);v(d0*rB,3.44);
  glTexCoord2d(double(i+1)/N*3.,1.);v(d1*rB,3.44);
  glTexCoord2d(double(i+1)/N*3.,1.-t1);v(d1*rT1,z1);
  glTexCoord2d(double(i)/N*3.,1.-t0);v(d0*rT0,z0);
  glEnd();
 }
 glDisable(GL_TEXTURE_2D);

 // Parede interna oca escura + espessura fraturada do concreto no topo
 for(int i=0;i<N;i++){
  double a0=i*2*PI/N,a1=(i+1)*2*PI/N;
  P d0=dir(a0),d1=dir(a1);
  double z0=zFratura(i),z1=zFratura(i+1);
  double t0=(z0-3.44)/5.4,t1=(z1-3.44)/5.4;
  double rOut0=3.36-.46*t0,rOut1=3.36-.46*t1;
  double rIn0=rOut0-.54,rIn1=rOut1-.54;
  color(concInt,.74-.12*d0.y);
  glBegin(GL_QUADS);
  v(d1*rIn1,4.2);v(d0*rIn0,4.2);v(d0*rIn0,z0-.08);v(d1*rIn1,z1-.08);
  glEnd();
  color(0x88867d,.96);
  glBegin(GL_QUADS);
  v(d0*rOut0,z0);v(d1*rOut1,z1);v(d1*rIn1,z1-.08);v(d0*rIn0,z0-.08);
  glEnd();
 }
 cilindroCor({},3.44,4.25,2.75,2.75,16,0x454540,.85);

 // Gaiola de vergalhões de aço enferrujados retorcidos emergindo da fratura
 for(int i=0;i<N;i++){
  double a=(i+.35)*2*PI/N;P d=dir(a);
  double zB=zFratura(i)-.18;
  double rM=3.06-.42*((zB-3.44)/5.4);
  double hVar=.65+.48*sin(i*2.7);
  P dobra=d*(rM-.22*sin(i*1.9))+d.right()*(.14*cos(i*3.1));
  ramo(d*rM,zB,dobra,zB+hVar,.032,.024,ferrugem,5);
  if(perto&&i>=1&&i<=7){
   double aNext=(i+1.35)*2*PI/N;
   ramo(d*rM,zB+.34,dir(aNext)*rM,zFratura(i+1)+.16,.022,.022,0x582a18,4);
  }
 }
 // Blocos angulosos de entulho de concreto caídos sobre a sapata
 if(perto){
  for(int k=0;k<3;k++){
   double a=.55+k*.62;
   glPushMatrix();glTranslated(cos(a)*4.18,sin(a)*4.18,2.42);glRotated(k*37+18,0,0,1);
   cx(0,0,0,.62,.42,.26,0x8a887e,.96);
   glPopMatrix();
  }
 }

 // 4) Mastro moderno de sinalização náutica com painel solar e lanterna âmbar no topo preservado
 P bm{-.65,-2.58};
 cx(bm.x,bm.y,8.42,.55,.55,.24,0x7d8286,1.0);
 ramo(bm,8.66,bm,11.35,.075,.055,inox,8);
 // Caixa de bateria
 cx(bm.x+.16,bm.y,9.65,.28,.34,.44,0xb8bec4,1.0);
 // Painel solar inclinado voltado para o norte
 glPushMatrix();glTranslated(bm.x,bm.y-.22,10.55);glRotated(28,1,0,0);
 cx(0,0,0,.68,.48,.04,0xd5dce2,1.04);
 cx(0,.01,.03,.60,.40,.02,0x1d3f6e,1.06);
 glPopMatrix();
 // Lanterna marítima âmbar no topo
 cilindroCor(bm,11.35,11.52,.13,.13,10,0x3a3f44,1.0);
 cilindroCor(bm,11.52,11.82,.11,.09,10,0xffad24,1.18);
 marcos::oval(bm.x,bm.y,11.84,.09,.09,.07,0xffe08a);

 // Anel translúcido de espuma/rebentação ao nível d'água
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=24;i++){
  double a=i*2*PI/24;P d=dir(a);
  glColor4d(.82,.90,.92,.36);v(d*5.45,terreno::cotaMar+.04);
  glColor4d(.32,.62,.68,.0);v(d*8.40,terreno::cotaMar+.03);
 }
 glEnd();
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}

// =========================================================================
// #233 ORQUIDÁRIO MUNICIPAL DE SANTOS (Praça Washington, Fonte Ninfa de Náiade
// de 1940 e Estufa Ripada de Orquídeas)
// =========================================================================
void orquidario(bool perto){
 constexpr int verdeOrq=0x255b38;
 constexpr int branco=0xf4f1e8;
 constexpr int pedra=0xc7c0b0;
 constexpr int madeira=0x82532e;
 constexpr int ripa=0x9c683e;
 constexpr int ferro=0x202426;
 constexpr int granitoCinza=0x969590;

 // 1) Esplanada pavimentada de acesso na Praça Washington + pátio interno (25 × 28 m)
 cx(0,-.5,0,25.2,27.6,.16,pedra,.98);
 for(double sx:{-1.0,1.0}){
  cx(sx*9.8,-2.0,.16,4.6,18.0,.08,0x497c3f,.95);
 }

 // 2) Dois pavilhões simétricos de bilheteria/recepção em pedra, branco e verde (y=+8.4)
 for(double sx:{-1.0,1.0}){
  double px=sx*7.7,py=8.4;
  cx(px,py,.16,5.8,4.4,3.65,branco,1.0);
  // Panos de pedra natural estilo meados do séc. XX
  painelOff(tex_cine_pedra,{px-2.6,py+2.21},{px+2.6,py+2.21},.92,3.45,.01,0,1.4,1,0,1.0);
  painelOff(tex_cine_pedra,{px+2.6,py-2.21},{px-2.6,py-2.21},.92,3.45,.01,0,1.4,1,0,.90);
  // Barrado inferior e friso superior verde-floresta + pilastras brancas de canto
  cx(px,py,.16,5.92,4.52,.76,verdeOrq,.98);
  for(double cxp:{-2.65,2.65})for(double cyp:{-1.95,1.95}){
   cx(px+cxp,py+cyp,.16,.62,.62,3.68,branco,1.02);
  }
  // Janelas arqueadas da bilheteria
  painelOff(tex_janela_colonial,{px-.85,py+2.22},{px+.85,py+2.22},1.15,3.15,.04,0,1,1,0,1.02);
  // Beiral plano moderno em balanço com platibanda verde
  cx(px,py,3.81,6.9,5.5,.24,branco,1.04);
  cx(px,py,4.05,6.1,4.7,.22,verdeOrq,1.0);
 }

 // 3) Pórtico central com pérgola florida de buganvílias, placa e portões de ferro forjado
 for(double px:{-4.55,-2.05,2.05,4.55}){
  cx(px,8.4,.16,.78,.78,3.95,0x9d9482,.98);
  cx(px,8.4,1.05,.86,.86,.14,branco,1.02);
  cx(px,8.4,3.95,.94,.94,.20,branco,1.04);
 }
 // Vigas longitudinais e caibros da pérgola
 cx(0,7.55,4.15,10.2,.36,.28,0xdad4c6,1.02);
 cx(0,9.25,4.15,10.2,.36,.28,0xdad4c6,1.02);
 for(int i=-6;i<=6;i++){
  cx(i*.82,8.4,4.43,.18,3.1,.18,madeira,1.0);
 }
 // Placa arquitetônica "ORQUIDÁRIO MUNICIPAL DE SANTOS"
 cx(0,9.48,3.38,6.6,.18,.98,branco,1.02);
 painelOff(tex_placa_orquidario,{-3.2,9.58},{3.2,9.58},3.43,4.31,.02,0,1,1,0,1.04);
 // Trepadeiras floridas de buganvília (folhagem densa + pequenos cachos magenta/carmim) sobre a pérgola
 for(double sx:{-1.0,1.0}){
  for(int k=0;k<7;k++){
   double bx=sx*(2.75+k*.36),by=7.8+.48*sin(k*2.3);
   marcos::oval(bx,by,4.66,.46,.52,.18,0x34642f);
   marcos::oval(bx+.14*sx,by+.26,4.72,.30,.34,.15,(k%2)?0xa32e7e:0xc43a92);
   marcos::oval(bx-.10*sx,by-.18,4.70,.24,.28,.13,(k%3==0)?0x8e236c:0xb8368b);
  }
 }
 // Portões de ferro forjado entreabertos
 for(double sx:{-1.0,1.0}){
  // Grades fixas laterais (entre x=2.05 e 4.55)
  ramo({sx*2.1,8.4},2.95,{sx*4.5,8.4},2.95,.035,.035,ferro,5);
  ramo({sx*2.1,8.4},.45,{sx*4.5,8.4},.45,.035,.035,ferro,5);
  // Folha do portão central entreaberta para dentro
  P g0{sx*1.98,8.4},g1{sx*.52,7.35};
  ramo(g0,3.10,g1,2.95,.04,.04,ferro,5);
  ramo(g0,.35,g1,.35,.04,.04,ferro,5);
  ramo(g1,.35,g1,2.95,.04,.04,ferro,5);
  if(perto){
   for(int b=1;b<8;b++){
    double fx=sx*(2.1+b*2.4/8.);
    ramo({fx,8.4},.35,{fx,8.4},2.95,.02,.02,ferro,4);
    P gp=g0+(g1-g0)*(b/8.);
    ramo(gp,.35,gp,2.98,.02,.02,ferro,4);
   }
  }
 }

 // 4) Fonte histórica "Ninfa de Náiade" em granito cinza (João Batista Ferri, 1940) em (0, 1.4)
 P fn{0,1.4};
 cilindroCor(fn,.16,.34,3.05,3.05,32,0xa8a6a0,.98);
 anelM(fn,.34,.76,2.45,2.88,32,granitoCinza,1.0);
 cilindroCor(fn,.34,1.35,.88,.72,18,granitoCinza,.98);
 cilindroCor(fn,1.35,1.55,.92,.82,18,0xacab9f,1.02);
 // Escultura da Ninfa junto à ânfora vertendo água
 marcos::oval(0,1.32,1.88,.34,.38,.44,granitoCinza);
 marcos::oval(0,1.28,2.42,.28,.24,.38,0xa4a39d);
 marcos::oval(0,1.30,2.92,.17,.17,.21,0xa8a7a1);
 // Ânfora inclinada + jato translúcido de água + espelho d'água
 marcos::oval(.36,1.62,2.18,.22,.26,.18,0x85847f);
 ramo({.38,1.78},2.15,{.55,2.35},.62,.055,.095,0x7cd4dc,6);
 aguaM(-2.42,2.42,-1.02,3.82,.62,0x3ba6b0,.76);

 // 5) Estufa Ripada de Orquídeas (arco parabólico de madeira laminada e vidro, y=-8.2)
 double ey0=-14.2,ey1=-2.2,ew=6.6,ezB=.82,ezH=7.85;
 // Mureta perimetral baixa
 cx(0,(ey0+ey1)*.5,.16,ew*2+.3,ey1-ey0+.2,.66,0xb6afa0,.96);
 // Vegetação tropical exuberante visível dentro da estufa
 for(int i=-2;i<=2;i++)for(int j=-1;j<=1;j++){
  double vx=i*2.1,vy=-8.2+j*3.2;
  marcos::oval(vx,vy,1.55,1.15,1.15,1.05,(i+j)%2?0x2e6b34:0x3d803a);
  if((i+j)%2==0)marcos::oval(vx+.2,vy,2.45,.48,.48,.35,0xb53a8c);
 }
 // 7 arcos parabólicos de madeira + lanternim superior
 const int nArc=16;
 auto arcoPt=[&](double t){
  // t ∈ [-1, 1] -> x ∈ [-ew, ew], z parabólico
  return pair<double,double>{t*ew,ezB+(ezH-ezB)*(1.0-t*t)};
 };
 for(int k=0;k<=6;k++){
  double ay=ey0+k*(ey1-ey0)/6.0;
  for(int i=0;i<nArc;i++){
   double t0=-1.0+2.0*i/nArc,t1=-1.0+2.0*(i+1)/nArc;
   auto [x0,z0]=arcoPt(t0);auto [x1,z1]=arcoPt(t1);
   ramo({x0,ay},z0,{x1,ay},z1,.13,.13,madeira,6);
  }
 }
 // Ripado horizontal de sombreamento nas abas laterais curvas
 int passoRipa=perto?1:2;
 for(int i=0;i<nArc;i+=passoRipa){
  double t=-.96+1.92*(i+.5)/nArc;
  if(abs(t)<.28)continue; // topo central envidraçado + lanternim
  auto [rx0,rz0]=arcoPt(t);
  cx(rx0,(ey0+ey1)*.5,rz0,.16,ey1-ey0+.2,.07,ripa,1.0);
 }
 // Lanternim elevado no cume da estufa
 cx(0,(ey0+ey1)*.5,ezH-.05,2.5,ey1-ey0,.55,madeira,.98);
 telhadoGable(-1.45,1.45,ey0-.1,ey1+.1,ezH+.50,ezH+.95,0,0x6a8d96,1.04);
 // Portas duplas frontais e traseiras em madeira e vidro
 for(double py:{ey1,ey0}){
  cx(-1.25,py,.16,.18,.22,6.8,madeira,1.0);
  cx(1.25,py,.16,.18,.22,6.8,madeira,1.0);
  cx(0,py,3.2,.20,2.5,.18,madeira,1.0);
 }
 // Fechamento translúcido esverdeado da estufa (desenhado por último)
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glColor4d(.52,.76,.72,.26);
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=nArc;i++){
  double t=-1.0+2.0*i/nArc;auto [ax,az]=arcoPt(t);
  v({ax,ey0},az);v({ax,ey1},az);
 }
 glEnd();
 for(double py:{ey0,ey1}){
  glBegin(GL_POLYGON);
  v({-ew,py},ezB);
  for(int i=0;i<=nArc;i++){double t=-1.0+2.0*i/nArc;auto [ax,az]=arcoPt(t);v({ax,py},az);}
  v({ew,py},ezB);
  glEnd();
 }
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}

// =========================================================================
// #244 TEATRO MUNICIPAL DE SANTOS (Braz Cubas / Esplanada Brutalista do Canal 1)
// Arquitetura brutalista paulista (Gonçalves, Katinsky & Sanovicz, 1979).
// =========================================================================
void teatro_municipal(bool perto){
 constexpr int conc=0xa3a19a;
 constexpr int concClaro=0xb7b5ad;
 constexpr int concEsc=0x777670;
 constexpr int vidro=0x1e2b33;
 constexpr int vermelho=0xc4382b;

 // 1) Praça térrea e pilotis sob a grande esplanada elevada (56 × 40 m)
 cx(0,0,0,58.0,40.0,.18,0xc4bfb2,.98);
 // Galeria térrea recuada em sombra sob a laje da esplanada
 cx(-2.0,-4.0,.18,46.0,24.0,3.62,0x2a3136,.88);
 // Pilares monumentais de concreto aparente (pilotis)
 for(int i=-3;i<=3;i++)for(double py:{-16.5,-4.0,9.5}){
  cx(i*7.6,py,.18,1.15,1.45,3.65,concEsc,.95);
 }

 // 2) Grande Esplanada Elevada de Concreto Aparente (1º pavimento, z=3.80..4.45)
 double ex0=-27.5,ex1=24.5,ey0=-20.0,ey1=11.5;
 cx((ex0+ex1)*.5,(ey0+ey1)*.5,3.80,ex1-ex0,ey1-ey0,.65,concClaro,1.0);
 P eA{ex0,ey0},eB{ex1,ey0},eC{ex1,ey1},eD{ex0,ey1};
 paredeTex(tex_concreto_bruto,eD,eC,3.80,5.25,4.5,1.02);
 paredeTex(tex_concreto_bruto,eC,eB,3.80,5.25,4.5,.96);
 paredeTex(tex_concreto_bruto,eB,eA,3.80,5.25,4.5,.88);
 paredeTex(tex_concreto_bruto,eA,eD,3.80,5.25,4.5,.92);

 // 3) Rampa cerimonial externa de concreto aparente + escadaria monumental na frente (+Y, Canal 1)
 // Rampa subindo da esquerda (-X, z=0.18) até o patamar central (x=+2, z=4.45) em y=11.5..17.5
 P r0{-21.0,17.2},r1{-2.0,13.0},r2{-2.0,16.4},r3{-21.0,20.2};
 color(concClaro,1.02);glBegin(GL_QUADS);v(r0,.20);v(r1,4.45);v(r2,4.45);v(r3,.20);glEnd();
 // Guarda-corpos maciços inclinados da rampa em concreto aparente
 auto guardaRampa=[&](P a,P b,double za,double zb){
  color(conc,1.0);glBegin(GL_QUADS);
  v(a,za);v(b,zb);v(b,zb+1.05);v(a,za+1.05);
  v(b,0.18);v(a,0.18);v(a,za);v(b,zb);
  glEnd();
 };
 guardaRampa(r3,r2,.20,4.45);
 guardaRampa(r1,r0,4.45,.20);
 // Patamar de chegada da rampa ligando à esplanada
 cx(.5,13.8,0.18,5.6,4.8,4.27,conc,.98);
 // Escadaria monumental à direita (x=+7..+17, y=11.5..18.5)
 int nDeg=10;
 for(int i=0;i<nDeg;i++){
  double sy=18.2-i*.68,sz=.18+(i+1)*.425;
  cx(12.0,sy,.18,9.6,.72,sz,concClaro,1.0);
 }
 cx(7.0,15.0,.18,.65,7.2,5.2,conc,.96);
 cx(17.0,15.0,.18,.65,7.2,5.2,conc,.96);

 // 4) Foyer envidraçado recuado e cobertura brutalista em vigas/brises de concreto (z=4.45..11.2)
 cx(-1.5,-5.5,4.45,45.0,20.0,5.35,vidro,.94);
 // Iluminação interna quente do foyer visível através dos vidros + caixilhos verticais
 cx(-1.5,4.42,4.65,42.0,.12,.35,0xe6c47a,1.12);
 if(perto){
  for(int m=-10;m<=10;m++)cx(-1.5+m*2.1,4.52,4.45,.16,.18,5.30,0x374046,.96);
 }
 // Grande volume de coroamento em concreto bruto ripado com brises verticais em balanço
 double bx0=-25.5,bx1=22.5,by0=-18.5,by1=9.2;
 P bA{bx0,by0},bB{bx1,by0},bC{bx1,by1},bD{bx0,by1};
 paredeTex(tex_concreto_bruto,bD,bC,8.95,11.35,4.8,1.04);
 paredeTex(tex_concreto_bruto,bC,bB,4.45,11.35,4.8,.96);
 paredeTex(tex_concreto_bruto,bB,bA,4.45,11.35,4.8,.88);
 paredeTex(tex_concreto_bruto,bA,bD,4.45,11.35,4.8,.92);
 color(concClaro,1.03);glBegin(GL_QUADS);v(bA,11.35);v(bB,11.35);v(bC,11.35);v(bD,11.35);glEnd();
 // Brises verticais ritmados de concreto aparente na fachada frontal (+Y)
 for(int k=-7;k<=7;k++){
  cx(-1.5+k*3.1,7.0,4.45,.42,4.2,6.75,conc,1.0);
 }
 // Escultura modernista vermelha na esplanada + letreiro arquitetônico oficial
 cx(-20.5,8.2,4.45,1.4,1.4,3.2,vermelho,1.04);
 cx(-19.5,8.2,6.35,2.4,.55,1.3,vermelho,1.06);
 painelOff(tex_placa_teatro_mun,{-11.5,by1},{8.5,by1},9.18,11.08,.12,0,1,1,0,1.05);

 // Volume superior escalonado de transição da plateia (z=11.35..14.5)
 cx(-1.5,-9.5,11.35,34.0,15.0,3.15,conc,.96);
}

// =========================================================================
// #48 TEATRO PATRÍCIA GALVÃO (Caixa Cênica Brutalista e Galeria — Av. Francisco Manoel)
// =========================================================================
void teatro_patricia(bool perto){
 constexpr int conc=0xa19f98;
 constexpr int concClaro=0xb6b4ac;
 constexpr int concEsc=0x73726c;
 constexpr int vidro=0x1e2b33;
 constexpr int vermelho=0xc4382b;

 // 1) Embasamento e praça de acesso na Av. Francisco Manoel (54 × 54 m)
 cx(0,0,0,54.0,54.0,.20,0xc4bfb2,.98);

 // 2) Corpo horizontal inferior das galerias, administração e Teatro Rosinha Mastrângelo (z=0.20..9.2)
 double gx0=-24.0,gx1=24.0,gy0=-22.0,gy1=20.0;
 P gA{gx0,gy0},gB{gx1,gy0},gC{gx1,gy1},gD{gx0,gy1};
 paredeTex(tex_concreto_bruto,gD,gC,.20,9.2,5.0,1.02);
 paredeTex(tex_concreto_bruto,gC,gB,.20,9.2,5.0,.96);
 paredeTex(tex_concreto_bruto,gB,gA,.20,9.2,5.0,.88);
 paredeTex(tex_concreto_bruto,gA,gD,.20,9.2,5.0,.92);
 color(concClaro,1.02);glBegin(GL_QUADS);v(gA,9.2);v(gB,9.2);v(gC,9.2);v(gD,9.2);glEnd();

 // Faixas contínuas recuadas de vidro escuro e costelas estruturais de concreto aparente
 cx(0,gy1-.08,1.1,40.0,.45,3.2,vidro,.95);
 cx(0,gy1-.08,5.6,40.0,.45,2.2,vidro,.95);
 for(double sx:{-1.0,1.0}){
  cx(sx*(gx1-.08),0,5.6,.45,34.0,2.2,vidro,.94);
 }
 pilastrasM(gD,gC,10,.20,9.2,.48,.65,conc,1.02);
 pilastrasM(gC,gB,9,.20,9.2,.42,.65,conc,.96);
 pilastrasM(gA,gD,9,.20,9.2,.42,.65,conc,.92);

 // 3) Marquise brutalista em balanço na entrada da Av. Francisco Manoel (+Y)
 cx(0,22.8,4.15,22.0,6.2,.95,concClaro,1.04);
 cx(-8.6,23.2,.20,.85,1.4,3.95,concEsc,.95);
 cx(8.6,23.2,.20,.85,1.4,3.95,concEsc,.95);
 cx(0,25.80,4.15,12.4,.28,1.72,conc,1.02);
 cx(-6.05,25.85,4.15,.32,.32,1.72,vermelho,1.04);
 painelOff(tex_placa_patricia,{-5.8,25.95},{5.8,25.95},4.22,5.80,.04,0,1,1,0,1.06);
 // Escadaria larga de acesso sob a marquise
 for(int i=0;i<4;i++)cx(0,24.8-i*.65,0,15.5,.70,.16+i*.12,0xd6d1c4,1.0);

 // 4) Grande Caixa Cênica Brutalista Cega em Concreto Aparente (z=9.2..19.4, 28 × 23 m)
 double tx0=-14.0,tx1=14.0,ty0=-14.5,ty1=8.5;
 P tA{tx0,ty0},tB{tx1,ty0},tC{tx1,ty1},tD{tx0,ty1};
 paredeTex(tex_concreto_bruto,tD,tC,9.2,19.4,5.2,1.04);
 paredeTex(tex_concreto_bruto,tC,tB,9.2,19.4,5.2,.98);
 paredeTex(tex_concreto_bruto,tB,tA,9.2,19.4,5.2,.88);
 paredeTex(tex_concreto_bruto,tA,tD,9.2,19.4,5.2,.92);
 color(concClaro,1.05);glBegin(GL_QUADS);v(tA,19.4);v(tB,19.4);v(tC,19.4);v(tD,19.4);glEnd();
 // Nervuras verticais monumentais na caixa cênica + faixa técnica superior escura
 pilastrasM(tD,tC,7,9.2,19.0,.42,.58,concClaro,1.04);
 pilastrasM(tB,tA,7,9.2,19.0,.42,.58,conc,.90);
 pilastrasM(tC,tB,6,9.2,19.0,.42,.58,conc,.96);
 pilastrasM(tA,tD,6,9.2,19.0,.42,.58,conc,.92);
 faixaM(tD,tC,17.8,18.6,.18,concEsc,.95);
 faixaM(tB,tA,17.8,18.6,.18,concEsc,.86);
 if(perto){
  // Torre lateral externa de escada de emergência/serviço em concreto aparente (-X)
  cx(-16.2,-3.0,9.2,4.4,7.2,8.4,conc,.94);
 }
}

} // namespace lote2
