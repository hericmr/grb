// Marcos arquitetônicos sob medida — Lote 1 (Bolsa Oficial de Café, Pinacoteca Benedicto Calixto,
// Estádio Urbano Caldeira - Vila Belmiro, Concha Acústica Vicente de Carvalho).
// Incluído dentro de `namespace marcos` por `marcos_gerados.h`.
// Compatível com OpenGL nativo e WebGL2/GLES3 (wasm/grafico.h): usa apenas GL_QUADS, GL_QUAD_STRIP,
// GL_POLYGON, GL_TRIANGLES e GL_LINES.
namespace lote1 {

// Auxiliar para desenhar caixa com leve sombreamento nas faces sem textura.
inline void caixaS(double x,double y,double z,double l,double w,double h,int c,double lf=.96){
 blocoM(x,y,z,l,w,h,c,lf);
}

// Auxiliar para desenhar esfera/elipsoide simples (urnas, ornatos, estátuas, globos).
inline void ornato(double x,double y,double z,double rx,double ry,double rz,int c){
 marcos::oval(x,y,z,rx,ry,rz,c);
}

// Pequena estátua alegórica estilizada sobre plinto (usada na Bolsa do Café).
inline void estatuaAlegorica(double x,double y,double z,double esc,int cor){
 caixaS(x,y,z,.96*esc,.96*esc,.62*esc,0xc9c2b2,.98);
 caixaS(x,y,z+.62*esc,.82*esc,.82*esc,.16*esc,0xb8b09e,.94);
 double zb=z+.78*esc;
 cilindroCor({x,y},zb,zb+1.35*esc,.36*esc,.42*esc,10,cor,.94);
 cilindroCor({x,y},zb+1.35*esc,zb+2.45*esc,.44*esc,.34*esc,10,cor,1.0);
 ornato(x,y,zb+2.20*esc,.42*esc,.30*esc,.36*esc,cor);
 ornato(x,y,zb+2.88*esc,.23*esc,.23*esc,.30*esc,cor);
 ramo({x-.34*esc,y},zb+2.1*esc,{x-.48*esc,y+.22*esc},zb+2.95*esc,.09*esc,.065*esc,cor,6);
 ramo({x+.34*esc,y},zb+2.1*esc,{x+.46*esc,y+.12*esc},zb+1.50*esc,.09*esc,.065*esc,cor,6);
}

// Balaustrada linear com pilaretes e corrimão.
inline void balaustrada(P a,P b,double z0,double h,int c,bool perto){
 P d=b-a;double l=d.len();if(l<.3)return;
 P u=d*(1/l),n=u.right();
 // Base e corrimão
 double esp=.14;
 auto barra=[&](double zb,double hb,int cc){
  P a0=a-n*esp,a1=a+n*esp,b0=b-n*esp,b1=b+n*esp;
  color(cc,.96);quad(a1,b1,zb,zb+hb);color(cc,.84);quad(b0,a0,zb,zb+hb);
  color(cc,1.04);glBegin(GL_QUADS);v(a0,zb+hb);v(b0,zb+hb);v(b1,zb+hb);v(a1,zb+hb);glEnd();
 };
 barra(z0,.16,c);
 barra(z0+h-.14,.14,c);
 int passo=perto?max(2,int(l/.55)):max(1,int(l/1.4));
 if(perto){
  for(int i=1;i<passo;i++){
   P q=a+u*(i*l/passo);
   cilindroCor(q,z0+.16,z0+h-.14,.055,.045,6,c,.95);
  }
 }else{
  color(c,.90);quad(a+n*.06,b+n*.06,z0+.16,z0+h-.14);
  quad(b-n*.06,a-n*.06,z0+.16,z0+h-.14);
 }
}

// Pilastra coríntia simplificada (base, fuste e capitel) aplicada perpendicular a uma face.
inline void colunaCorintia(P p,P normal,double z0,double z1,double r,int c,bool perto){
 P q=p+normal*r;
 cilindroCor(q,z0,z0+.38,r*1.38,r*1.12,perto?10:8,c,.94);
 cilindroCor(q,z0+.38,z1-.48,r*.98,r*.86,perto?10:8,c,.98);
 cilindroCor(q,z1-.48,z1,r*.92,r*1.42,perto?10:8,0xdcd4c2,1.02);
}

// =========================================================================
// #236 BOLSA OFICIAL DE CAFÉ (Palácio eclético neobaroque, 1922)
// Referência OSM: corpo principal 25.6 × 73.3 m centrado em (0, 0),
// frente voltada para +Y (Rua XV de Novembro), torre do relógio SW em (-7.15, 35.25),
// cúpula dos fundos NW em (-9.6, -33.5).
// =========================================================================
void bolsa_cafe(bool perto){
 constexpr int granito=0x6e3a34;
 constexpr int creme=0xe5dfd2;
 constexpr int cremeEsc=0xd4ccbc;
 constexpr int pedraClaro=0xcfc6b5;
 constexpr int ardosia=0x373e47;
 constexpr int cobreVerde=0x4a8b74;
 constexpr int bronze=0x4d3c2c;
 constexpr int ouro=0xcba44e;

 const double hx=12.8,hy=36.65;
 // 1) Calçada/embasamento de granito vermelho
 caixaS(0,0,0,26.8,74.4,.35,0x59322d,.94);

 // 2) Térreo rusticado em granito vermelho (z=0.35..5.20)
 P A{-hx,-hy},B{hx,-hy},C{hx,hy},D{-hx,hy};
 // Sentido horário em +Y para baixo: D->C (+Y), C->B (+X), B->A (-Y), A->D (-X)
 paredeTex(tex_bolsa_granito,D,C,.35,5.20,5.2,1.02);
 paredeTex(tex_bolsa_granito,C,B,.35,5.20,5.2,.96);
 paredeTex(tex_bolsa_granito,B,A,.35,5.20,5.2,.86);
 paredeTex(tex_bolsa_granito,A,D,.35,5.20,5.2,.88);

 // Cimalha pesada do embasamento (z=5.0..5.48)
 faixaM(D,C,5.0,5.48,.30,pedraClaro,1.02);
 faixaM(C,B,5.0,5.48,.30,pedraClaro,.96);
 faixaM(B,A,5.0,5.48,.30,pedraClaro,.86);
 faixaM(A,D,5.0,5.48,.30,pedraClaro,.88);

 // Vãos arqueados no térreo
 serieVaos(tex_bolsa_janela,C,B,12,2.1,1.15,4.25,.08,-1,.96,perto);
 serieVaos(tex_bolsa_janela,A,D,12,2.1,1.15,4.25,.08,-1,.88,perto);
 serieVaos(tex_bolsa_janela,B,A,4,2.1,1.15,4.25,.08,-1,.86,perto);
 // Janelas frontais à direita da torre (x=-1.2..12.8)
 serieVaos(tex_bolsa_janela,{-1.0,hy},{hx,hy},3,1.9,1.35,4.25,.08,-1,1.0,perto);

 // 3) Pavimentos superiores em estuque creme-claro (piano nobile + ático, z=5.48..15.6)
 color(creme,1.00);quad(D,C,5.48,15.6);
 color(creme,.95);quad(C,B,5.48,15.6);
 color(creme,.84);quad(B,A,5.48,15.6);
 color(creme,.88);quad(A,D,5.48,15.6);
 color(cremeEsc,1.02);glBegin(GL_QUADS);v(A,15.6);v(B,15.6);v(C,15.6);v(D,15.6);glEnd();

 // Faixa intermediária (piano nobile / ático) e grande entablamento de coroamento
 faixaM(D,C,10.55,10.95,.22,pedraClaro,1.02);
 faixaM(C,B,10.55,10.95,.22,pedraClaro,.96);
 faixaM(B,A,10.55,10.95,.22,pedraClaro,.86);
 faixaM(A,D,10.55,10.95,.22,pedraClaro,.88);

 faixaM(D,C,14.95,15.75,.48,cremeEsc,1.05);
 faixaM(C,B,14.95,15.75,.48,cremeEsc,.98);
 faixaM(B,A,14.95,15.75,.48,cremeEsc,.88);
 faixaM(A,D,14.95,15.75,.48,cremeEsc,.90);

 // Balaustrada clássica no topo do entablamento
 balaustrada({-1.1,hy+.32},{hx+.32,hy+.32},15.75,1.15,creme,perto);
 balaustrada({hx+.32,hy+.32},{hx+.32,-hy-.32},15.75,1.15,creme,perto);
 balaustrada({hx+.32,-hy-.32},{-5.0,-hy-.32},15.75,1.15,creme,perto);
 balaustrada({-hx-.32,-28.5},{-hx-.32,29.5},15.75,1.15,creme,perto);

 // Janelas ecléticas em arco + sacadas no piano nobile + ático
 serieVaos(tex_bolsa_janela,C,B,12,2.15,6.0,9.9,.08,0x49443c,.96,perto);
 serieVaos(tex_bolsa_janela,C,B,12,2.05,11.35,14.45,.08,-1,.96,perto);
 serieVaos(tex_bolsa_janela,A,D,12,2.15,6.0,9.9,.08,0x49443c,.88,perto);
 serieVaos(tex_bolsa_janela,A,D,12,2.05,11.35,14.45,.08,-1,.88,perto);
 serieVaos(tex_bolsa_janela,B,A,4,2.15,6.0,9.9,.08,0x49443c,.86,perto);
 serieVaos(tex_bolsa_janela,B,A,4,2.05,11.35,14.45,.08,-1,.86,perto);
 // Frente (Rua XV de Novembro, trecho à direita da torre)
 serieVaos(tex_bolsa_janela,{-1.0,hy},{hx,hy},3,2.15,6.25,10.05,.08,0x49443c,1.02,perto);
 serieVaos(tex_bolsa_janela,{-1.0,hy},{hx,hy},3,2.05,11.35,14.45,.08,-1,1.02,perto);

 // Pilastras coríntias emparelhadas nas fachadas
 pilastrasM(C,B,12,5.48,14.95,.22,.56,cremeEsc,.98);
 pilastrasM(A,D,12,5.48,14.95,.22,.56,cremeEsc,.88);
 pilastrasM(B,A,4,5.48,14.95,.22,.56,cremeEsc,.86);
 pilastrasM({-1.0,hy},{hx,hy},3,5.48,14.95,.24,.58,cremeEsc,1.02);

 // 4) Portal Monumental da Rua XV de Novembro (x=+5.2, y=hy)
 double px=5.4;
 // Escadaria em granito escuro
 caixaS(px,hy+.75,.02,6.2,1.5,.34,0x4c2925,.95);
 caixaS(px,hy+.42,.36,5.4,.84,.28,0x59312d,.98);
 // Porta arqueada de bronze com bandeira de vitral dourado/esmeralda (enquadrada no embasamento de granito)
 painelOff(tex_bolsa_vitral,{px-2.25,hy},{px+2.25,hy},.64,5.02,.22,0,1,1,0,1.08);
 // Colunas coríntias monumentais emparelhadas flanqueando o portal
 for(double ox:{-2.95,-2.35,2.35,2.95}){
  colunaCorintia({px+ox,hy+.30},{0,1},.36,10.6,.24,creme,perto);
 }
 // Balcão e frontão barroco partido acima do portal
 caixaS(px,hy+.68,10.55,7.2,1.4,.42,pedraClaro,1.03);
 balaustrada({px-3.4,hy+1.22},{px+3.4,hy+1.22},10.97,1.0,creme,perto);
 // Frontão partido (duas asas curvas + medalhão dourado central discreto)
 frontaoM(0,px-1.85,hy+.48,10.95,12.85,2.5,.46,cremeEsc,pedraClaro);
 frontaoM(0,px+1.85,hy+.48,10.95,12.85,2.5,.46,cremeEsc,pedraClaro);
 ornato(px,hy+.58,12.55,.46,.16,.54,ouro);
 ornato(px,hy+.64,12.55,.26,.12,.34,0x3d7d52);
 // Estátuas alegóricas de Ceres e Mercúrio flanqueando a entrada
 estatuaAlegorica(px-3.85,hy+.55,5.48,.78,0xc9b998);
 estatuaAlegorica(px+3.85,hy+.55,5.48,.78,0xc9b998);
 // Frontão central de coroamento sobre o ático
 caixaS(px,hy+.28,15.75,8.2,.85,1.65,cremeEsc,1.02);
 frontaoM(1,px,hy+.32,17.2,19.9,7.6,.68,creme,pedraClaro);
 ornato(px,hy+.60,18.15,.52,.14,.56,ouro);
 ornato(px,hy+.66,18.15,.30,.12,.34,0x3d7d52);

 // 5) Cobertura mansarda em ardósia escura (z=15.75..19.75) com lucarnas
 double mx0=-hx+.35,mx1=hx-.35,my0=-hy+.35,my1=hy-.35;
 double ix0=-hx+2.9,ix1=hx-2.9,iy0=-hy+2.9,iy1=hy-2.9;
 auto mansardaFace=[&](P o0,P o1,P i1,P i0,double luz){
  color(ardosia,luz);glBegin(GL_QUADS);v(o0,15.75);v(o1,15.75);v(i1,19.65);v(i0,19.65);glEnd();
 };
 mansardaFace({mx0,my1},{mx1,my1},{ix1,iy1},{ix0,iy1},1.02);
 mansardaFace({mx1,my1},{mx1,my0},{ix1,iy0},{ix1,iy1},.96);
 mansardaFace({mx1,my0},{mx0,my0},{ix0,iy0},{ix1,iy0},.86);
 mansardaFace({mx0,my0},{mx0,my1},{ix0,iy1},{ix0,iy0},.88);
 color(0x454d58,.98);glBegin(GL_QUADS);v({ix0,iy0},19.65);v({ix1,iy0},19.65);v({ix1,iy1},19.65);v({ix0,iy1},19.65);glEnd();
 // Lucarnas ao longo das laterais Leste/Oeste
 if(perto){
  for(int i=0;i<9;i++){
   double ly=-26.0+i*6.5;
   for(double sx:{-1.0,1.0}){
    caixaS(sx*(hx-1.65),ly,16.6,2.1,1.7,1.95,cremeEsc,.96);
    telhadoGable(sx*(hx-2.8),sx*(hx-.5),ly-.95,ly+.95,18.55,19.45,0,ardosia,.98);
    painelOff(tex_bolsa_janela,{sx*(hx-.62),ly-.55},{sx*(hx-.62),ly+.55},16.9,18.25,sx>.0?.04:-.04,0,1,1,0,.95);
   }
  }
 }
 // Claraboia abobadada de vitral do Salão do Pregão no centro do telhado
 caixaS(.6,2.5,19.65,12.5,24.0,1.15,cremeEsc,.98);
 for(int i=0;i<12;i++){
  double a0=i*PI/12,a1=(i+1)*PI/12;
  color(i%2?0xd7b76a:0xc49c48,1.04);
  glBegin(GL_QUADS);
  v({.6-5.4*cos(a0),-8.2},20.8+2.6*sin(a0));
  v({.6-5.4*cos(a1),-8.2},20.8+2.6*sin(a1));
  v({.6-5.4*cos(a1),13.2},20.8+2.6*sin(a1));
  v({.6-5.4*cos(a0),13.2},20.8+2.6*sin(a0));
  glEnd();
 }
 for(int i=0;i<2;i++){
  double ey=i==0?-8.2:13.2;
  color(cremeEsc,.98);glBegin(GL_POLYGON);
  for(int k=0;k<=12;k++){double a=k*PI/12;v({.6-5.4*cos(a),ey},20.8+2.6*sin(a));}
  glEnd();
 }

 // 6) Cúpula dos fundos NW (alinhada ao polígono OSM 524166695 em (-9.6, -33.5))
 double dx=-9.55,dy=-33.45;
 cilindroCor({dx,dy},.35,15.6,4.55,4.55,16,creme,.92);
 cilindroCor({dx,dy},.35,5.2,4.72,4.72,16,granito,.94);
 cilindroCor({dx,dy},15.6,18.4,4.45,4.45,16,cremeEsc,.98);
 anelM({dx,dy},18.2,18.85,4.15,4.85,16,pedraClaro,1.02);
 // Cúpula bulbosa de cobre verde oxidado com nervuras de bronze
 const int nd=16,nr=8;
 for(int j=0;j<nr;j++){
  double t0=double(j)/nr,t1=double(j+1)/nr;
  double r0=4.35*cos(t0*PI*.49),r1=4.35*cos(t1*PI*.49);
  double z0=18.85+4.35*sin(t0*PI*.49),z1=18.85+4.35*sin(t1*PI*.49);
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=nd;i++){
   double a=i*2*PI/nd;P d=dir(a);
   color(cobreVerde,.88+.14*d.y+.06*d.x);
   v(P{dx,dy}+d*r0,z0);v(P{dx,dy}+d*r1,z1);
  }
  glEnd();
 }
 for(int i=0;i<8;i++){
  P d=dir(i*PI/4);
  for(int j=0;j<5;j++){
   double t0=j/5.,t1=(j+1)/5.;
   ramo(P{dx,dy}+d*(4.40*cos(t0*PI*.49)),18.85+4.35*sin(t0*PI*.49),
        P{dx,dy}+d*(4.40*cos(t1*PI*.49)),18.85+4.35*sin(t1*PI*.49),.08,.07,bronze,5);
  }
 }
 cilindroCor({dx,dy},23.0,24.7,1.05,1.05,10,cremeEsc,1.02);
 cilindroCor({dx,dy},24.7,25.7,1.15,.08,10,cobreVerde,1.06);
 ramo({dx,dy},25.6,{dx,dy},26.8,.05,.02,ouro,6);

 // 7) Torre do Relógio Sudoeste (~40 m, alinhada ao polígono OSM 524166696 em (-7.15, 35.25))
 double tx=-7.15,ty=35.25;
 double th=5.65;
 // Embasamento de granito vermelho (z=0.35..5.65) sem sobreposição z-fighting
 P tA{tx-th,ty-th},tB{tx+th,ty-th},tC{tx+th,ty+th},tD{tx-th,ty+th};
 paredeTex(tex_bolsa_granito,tD,tC,.35,5.65,4.2,1.04);
 paredeTex(tex_bolsa_granito,tC,tB,.35,5.65,4.2,.98);
 paredeTex(tex_bolsa_granito,tB,tA,.35,5.65,4.2,.88);
 paredeTex(tex_bolsa_granito,tA,tD,.35,5.65,4.2,.92);
 color(granito,.98);glBegin(GL_QUADS);v(tA,5.65);v(tB,5.65);v(tC,5.65);v(tD,5.65);glEnd();
 faixaM(tD,tC,5.35,5.90,.34,pedraClaro,1.04);
 faixaM(tA,tD,5.35,5.90,.34,pedraClaro,.92);
 faixaM(tC,tB,5.35,5.90,.34,pedraClaro,.98);
 faixaM(tB,tA,5.35,5.90,.34,pedraClaro,.88);

 // Fuste intermediário em creme (z=5.9..17.6)
 caixaS(tx,ty,5.9,10.3,10.3,11.7,creme,1.02);
 double mh=5.15;
 P mA{tx-mh,ty-mh},mB{tx+mh,ty-mh},mC{tx+mh,ty+mh},mD{tx-mh,ty+mh};
 faixaM(mD,mC,10.55,11.0,.28,pedraClaro,1.04);
 faixaM(mA,mD,10.55,11.0,.28,pedraClaro,.92);
 faixaM(mC,mB,10.55,11.0,.28,pedraClaro,.98);
 faixaM(mB,mA,10.55,11.0,.28,pedraClaro,.88);
 // Janelas da torre
 painelOff(tex_bolsa_janela,{tx-1.3,ty+mh},{tx+1.3,ty+mh},6.5,10.1,.10,0,1,1,0,1.02);
 painelOff(tex_bolsa_janela,{tx-1.3,ty+mh},{tx+1.3,ty+mh},11.6,15.6,.10,0,1,1,0,1.02);
 painelOff(tex_bolsa_janela,{tx-mh,ty-1.3},{tx-mh,ty+1.3},6.5,10.1,.10,0,1,1,0,.92);
 painelOff(tex_bolsa_janela,{tx-mh,ty-1.3},{tx-mh,ty+1.3},11.6,15.6,.10,0,1,1,0,.92);
 painelOff(tex_bolsa_janela,{tx+mh,ty+1.3},{tx+mh,ty-1.3},11.6,15.6,.10,0,1,1,0,.98);
 // Cimalha e galeria do meio (z=17.4..18.55)
 caixaS(tx,ty,17.4,11.5,11.5,.75,pedraClaro,1.04);
 balaustrada({tx-5.5,ty+5.5},{tx+5.5,ty+5.5},18.15,1.0,creme,perto);
 balaustrada({tx+5.5,ty+5.5},{tx+5.5,ty-5.5},18.15,1.0,creme,perto);
 balaustrada({tx+5.5,ty-5.5},{tx-5.5,ty-5.5},18.15,1.0,creme,perto);
 balaustrada({tx-5.5,ty-5.5},{tx-5.5,ty+5.5},18.15,1.0,creme,perto);

 // Câmara dos 4 relógios suíços (z=18.15..26.8, 8.9 × 8.9 m)
 caixaS(tx,ty,18.15,8.9,8.9,8.65,creme,1.04);
 double rh=4.45;
 // Colunas de canto emparelhadas na câmara do relógio
 for(double sx:{-1.0,1.0})for(double sy:{-1.0,1.0}){
  colunaCorintia({tx+sx*(rh-.15),ty+sy*(rh-.15)},{sx*.707,sy*.707},18.15,26.5,.38,cremeEsc,perto);
 }
 // 4 mostradores do relógio suíço emoldurados com aro circular de bronze
 auto aroRelogio=[&](double cx,double cy,double cz,bool eixoX,double sinal){
  int seg=16;double rr=2.08;
  for(int i=0;i<seg;i++){
   double a0=i*2*PI/seg,a1=(i+1)*2*PI/seg;
   P p0,p1;double z0=cz+rr*sin(a0),z1=cz+rr*sin(a1);
   if(eixoX){p0={cx+sinal*.20,cy+rr*cos(a0)};p1={cx+sinal*.20,cy+rr*cos(a1)};}
   else{p0={cx+rr*cos(a0),cy+sinal*.20};p1={cx+rr*cos(a1),cy+sinal*.20};}
   ramo(p0,z0,p1,z1,.13,.13,bronze,5);
  }
 };
 painelOff(tex_relogio,{tx-1.95,ty+rh},{tx+1.95,ty+rh},20.95,24.85,.16,0,1,1,0,1.06);
 painelOff(tex_relogio,{tx+1.95,ty-rh},{tx-1.95,ty-rh},20.95,24.85,.16,0,1,1,0,.92);
 painelOff(tex_relogio,{tx-rh,ty-1.95},{tx-rh,ty+1.95},20.95,24.85,.16,0,1,1,0,.96);
 painelOff(tex_relogio,{tx+rh,ty+1.95},{tx+rh,ty-1.95},20.95,24.85,.16,0,1,1,0,1.0);
 aroRelogio(tx,ty+rh,22.9,false,1);
 aroRelogio(tx,ty-rh,22.9,false,-1);
 aroRelogio(tx-rh,ty,22.9,true,-1);
 aroRelogio(tx+rh,ty,22.9,true,1);
 // Frontões barrocos pequenos sobre cada mostrador
 frontaoM(1,tx,ty+rh+.18,25.5,27.3,5.2,.44,cremeEsc,pedraClaro);
 frontaoM(1,tx,ty-rh-.18,25.5,27.3,5.2,.44,cremeEsc,pedraClaro);
 glPushMatrix();glTranslated(tx,ty,0);glRotated(90,0,0,1);
 frontaoM(1,0,rh+.18,25.5,27.3,5.2,.44,cremeEsc,pedraClaro);
 frontaoM(1,0,-rh-.18,25.5,27.3,5.2,.44,cremeEsc,pedraClaro);
 glPopMatrix();

 // Mirante / terraço das 4 estátuas alegóricas (Agricultura, Indústria, Comércio, Navegação)
 caixaS(tx,ty,26.5,10.2,10.2,.85,pedraClaro,1.05);
 balaustrada({tx-4.9,ty+4.9},{tx+4.9,ty+4.9},27.35,.95,creme,perto);
 balaustrada({tx+4.9,ty+4.9},{tx+4.9,ty-4.9},27.35,.95,creme,perto);
 balaustrada({tx+4.9,ty-4.9},{tx-4.9,ty-4.9},27.35,.95,creme,perto);
 balaustrada({tx-4.9,ty-4.9},{tx-4.9,ty+4.9},27.35,.95,creme,perto);
 for(double sx:{-1.0,1.0})for(double sy:{-1.0,1.0}){
  estatuaAlegorica(tx+sx*3.95,ty+sy*3.95,27.35,1.12,0xd3c4a4);
 }

 // Tambor octogonal + cúpula de cobre verde oxidado nervurada + lanternim dourado
 cilindroCor({tx,ty},27.35,30.65,3.75,3.62,16,creme,.98);
 anelM({tx,ty},30.35,31.0,3.35,4.15,16,pedraClaro,1.04);
 for(int j=0;j<10;j++){
  double t0=double(j)/10,t1=double(j+1)/10;
  // Perfil ligeramente bojudo (neobarroco)
  double r0=3.70*cos(t0*PI*.49)*(1+.09*sin(t0*PI)),r1=3.70*cos(t1*PI*.49)*(1+.09*sin(t1*PI));
  double z0=31.0+5.75*sin(t0*PI*.49),z1=31.0+5.75*sin(t1*PI*.49);
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=16;i++){
   double a=i*2*PI/16;P d=dir(a);
   color(cobreVerde,.88+.14*d.y+.08*d.x);
   v(P{tx,ty}+d*r0,z0);v(P{tx,ty}+d*r1,z1);
  }
  glEnd();
 }
 for(int i=0;i<8;i++){
  P d=dir(i*PI/4);
  for(int j=0;j<6;j++){
   double t0=j/6.,t1=(j+1)/6.;
   double r0=3.75*cos(t0*PI*.49)*(1+.09*sin(t0*PI)),r1=3.75*cos(t1*PI*.49)*(1+.09*sin(t1*PI));
   ramo(P{tx,ty}+d*r0,31.0+5.75*sin(t0*PI*.49),P{tx,ty}+d*r1,31.0+5.75*sin(t1*PI*.49),.09,.08,bronze,5);
  }
 }
 // Lanternim e pináculo
 cilindroCor({tx,ty},36.5,38.8,1.12,1.08,12,cremeEsc,1.02);
 anelM({tx,ty},38.65,39.0,.92,1.35,12,pedraClaro,1.05);
 cilindroCor({tx,ty},39.0,40.4,1.16,.12,12,cobreVerde,1.06);
 ornato(tx,ty,40.6,.26,.26,.26,ouro);
 ramo({tx,ty},40.6,{tx,ty},43.2,.055,.018,ouro,6);
}

// =========================================================================
// #70 PINACOTECA BENEDICTO CALIXTO ("Casarão Branco", eclético/Art Nouveau)
// Frente voltada para +Y (Av. Bartolomeu de Gusmão / orla).
// =========================================================================
void pinacoteca(bool perto){
 constexpr int branco=0xf8f7f3;
 constexpr int brancoTrim=0xeae7de;
 constexpr int pedra=0xd6d1c6;
 constexpr int ferro=0x23272c;
 constexpr int grama=0x4c7f42;
 constexpr int arbusto=0x355f31;
 constexpr int ouro=0xcfa64c;

 // 1) Jardim frontal francês (x ∈ [-13.6, 13.6], y ∈ [7.1, 16.6])
 caixaS(0,11.8,.01,27.2,9.8,.08,grama,.96);
 // Passeio central em pedra clara e canteiros geométricos simétricos
 caixaS(0,12.2,.04,3.8,9.2,.08,0xded9cc,1.0);
 for(double sx:{-1.0,1.0}){
  caixaS(sx*7.6,12.0,.05,9.0,7.2,.08,0x45733c,.95);
  // Bordadura baixa de buxinho aparado
  caixaS(sx*7.6,8.5,.13,8.6,.55,.42,arbusto,.92);
  caixaS(sx*7.6,15.4,.13,8.6,.55,.42,arbusto,.92);
  caixaS(sx*3.4,12.0,.13,.55,6.8,.42,arbusto,.92);
  caixaS(sx*11.8,12.0,.13,.55,6.8,.42,arbusto,.92);
  ornato(sx*7.6,12.0,.62,1.15,1.15,.68,0x3f6e38);
  ornato(sx*4.8,10.2,.45,.62,.62,.48,0x4d7e42);
  ornato(sx*10.4,13.6,.45,.62,.62,.48,0x4d7e42);
 }

 // Mureta frontal branca moldurada + pilares com urnas + gradil de ferro forjado
 for(double sx:{-1.0,1.0}){
  caixaS(sx*8.0,16.6,0,11.0,.46,1.05,branco,1.02);
  caixaS(sx*8.0,16.6,1.05,11.2,.60,.16,pedra,1.04);
  // Gradil de ferro forjado acima da mureta
  ramo({sx*2.6,16.6},2.05,{sx*13.4,16.6},2.05,.04,.04,ferro,6);
  ramo({sx*2.6,16.6},1.35,{sx*13.4,16.6},1.35,.03,.03,ferro,6);
  if(perto){
   int nb=22;
   for(int i=1;i<nb;i++){
    double bx=sx*(2.6+i*10.8/nb);
    ramo({bx,16.6},1.20,{bx,16.6},2.12,.022,.022,ferro,5);
   }
  }
  // Muretas laterais do jardim + pilar de fundo
  caixaS(sx*13.6,4.0,0,.44,25.2,1.05,branco,.94);
  caixaS(sx*13.6,4.0,1.05,.56,25.2,.14,pedra,.96);
  caixaS(sx*13.55,-8.6,0,.78,.78,1.85,branco,.96);
  caixaS(sx*13.55,-8.6,1.85,.94,.94,.18,pedra,.98);
  ornato(sx*13.55,-8.6,2.28,.22,.22,.26,brancoTrim);
  // Pilares de entrada e de canto com urnas clássicas
  for(double px:{sx*2.55,sx*13.55}){
   caixaS(px,16.6,0,.92,.92,2.45,branco,1.02);
   caixaS(px,16.6,2.45,1.12,1.12,.22,pedra,1.04);
   ornato(px,16.6,2.95,.28,.28,.34,brancoTrim);
  }
 }
 // Placa discreta de bronze no muro direito do jardim (NÃO no telhado!)
 caixaS(5.2,16.82,.35,2.7,.22,1.45,brancoTrim,1.0);
 painelOff(tex_placa_pinacoteca,{3.95,16.92},{6.45,16.92},.46,1.68,.06,0,1,1,0,1.04);

 // 2) Embasamento elevado do Casarão Branco (z=0..1.18)
 caixaS(0,-.5,0,20.6,15.4,1.18,brancoTrim,.98);
 caixaS(0,-.5,1.08,21.0,15.8,.16,pedra,1.02);
 // Escadaria frontal monumental
 for(int i=0;i<6;i++){
  double sz=i*.195,sy=7.2+(5-i)*.48;
  caixaS(0,sy,0,6.2,.52,sz+.20,0xebe7df,1.02);
 }
 for(double sx:{-1.0,1.0}){
  caixaS(sx*3.28,8.45,0,.44,2.85,1.15,branco,1.02);
  ornato(sx*3.28,9.65,1.48,.24,.24,.30,pedra);
 }

 // 3) Térreo + varanda perimetral colunada (alpendre, z=1.18..5.65)
 // Núcleo principal recuado
 caixaS(0,-.5,1.18,15.4,10.6,4.47,branco,1.03);
 // Portais e janelas com vitrais Art Nouveau Casa Conrado
 serieVaos(tex_pinacoteca_vitral,{-7.7,4.8},{7.7,4.8},5,1.75,1.55,4.95,.08,-1,1.05,perto);
 serieVaos(tex_pinacoteca_vitral,{7.7,-5.8},{-7.7,-5.8},5,1.75,1.55,4.95,.08,-1,.90,perto);
 serieVaos(tex_pinacoteca_vitral,{7.7,4.8},{7.7,-5.8},3,1.8,1.55,4.95,.08,-1,.98,perto);
 serieVaos(tex_pinacoteca_vitral,{-7.7,-5.8},{-7.7,4.8},3,1.8,1.55,4.95,.08,-1,.92,perto);

 // Varanda / alpendre colunado envolvendo a frente e laterais
 double vx=10.1,vy0=-7.9,vy1=7.0;
 balaustrada({-vx,vy1},{-3.3,vy1},1.18,.88,branco,perto);
 balaustrada({3.3,vy1},{vx,vy1},1.18,.88,branco,perto);
 balaustrada({vx,vy1},{vx,vy0},1.18,.88,branco,perto);
 balaustrada({vx,vy0},{-vx,vy0},1.18,.88,branco,perto);
 balaustrada({-vx,vy0},{-vx,vy1},1.18,.88,branco,perto);
 // Colunas da varanda
 for(double cx:{-9.75,-6.4,-3.2,3.2,6.4,9.75})
  colunaCorintia({cx,6.68},{0,.1},1.18,5.42,.23,branco,perto);
 for(double cx:{-9.75,-5.0,0.0,5.0,9.75})
  colunaCorintia({cx,-7.55},{0,-.1},1.18,5.42,.23,branco,perto);
 for(double cy:{-3.8,0.0,3.4}){
  colunaCorintia({-9.75,cy},{-.1,0},1.18,5.42,.23,branco,perto);
  colunaCorintia({9.75,cy},{.1,0},1.18,5.42,.23,branco,perto);
 }
 // Pórtico central saliente sobre a escadaria
 caixaS(0,7.55,1.18,6.8,1.55,.04,pedra,1.0);
 for(double sx:{-1.0,1.0}){
  colunaCorintia({sx*2.95,8.05},{0,.1},1.18,5.42,.24,branco,perto);
  colunaCorintia({sx*2.35,8.05},{0,.1},1.18,5.42,.24,branco,perto);
 }
 // Laje / entablamento da varanda (vira terraço balaustrada do 2º pavimento)
 caixaS(0,-.45,5.42,20.8,15.6,.48,brancoTrim,1.04);
 caixaS(0,7.6,5.42,7.2,1.9,.48,brancoTrim,1.05);
 balaustrada({-10.2,7.25},{-3.4,7.25},5.90,.92,branco,perto);
 balaustrada({3.4,7.25},{10.2,7.25},5.90,.92,branco,perto);
 balaustrada({-3.4,8.45},{3.4,8.45},5.90,.92,branco,perto);
 balaustrada({10.2,7.25},{10.2,-8.15},5.90,.92,branco,perto);
 balaustrada({-10.2,-8.15},{-10.2,7.25},5.90,.92,branco,perto);
 balaustrada({10.2,-8.15},{-10.2,-8.15},5.90,.92,branco,perto);

 // 4) Segundo pavimento branco (z=5.90..9.85) + alas laterais em bow-window chanfrado
 caixaS(0,-.5,5.90,15.8,11.0,3.95,branco,1.04);
 // Alas laterais salientes chanfradas
 for(double sx:{-1.0,1.0}){
  caixaS(sx*8.35,-.6,5.90,2.5,5.8,3.95,branco,1.0);
  serieVaos(tex_pinacoteca_vitral,{sx*9.6,sx>0?2.1:-3.3},{sx*9.6,sx>0?-3.3:2.1},2,1.55,6.45,9.35,.08,-1,1.02,perto);
  // Peitoris e pilastrinhas brancas
  faixaM({sx*9.6,sx>0?2.3:-3.5},{sx*9.6,sx>0?-3.5:2.3},9.55,9.95,.22,brancoTrim,1.02);
 }
 serieVaos(tex_pinacoteca_vitral,{-7.9,5.0},{7.9,5.0},5,1.75,6.4,9.35,.08,-1,1.06,perto);
 serieVaos(tex_pinacoteca_vitral,{7.9,-6.0},{-7.9,-6.0},5,1.75,6.4,9.35,.08,-1,.92,perto);

 // Beiral generoso estilo chalé com cachorros brancos
 caixaS(0,-.5,9.72,18.2,13.4,.32,brancoTrim,1.05);
 if(perto){
  for(int i=0;i<=10;i++){
   double bx=-8.4+i*1.68;
   caixaS(bx,6.05,9.35,.18,.68,.40,brancoTrim,.96);
   caixaS(bx,-7.05,9.35,.18,.68,.40,brancoTrim,.90);
  }
 }

 // 5) Telhado cerâmico vermelho em várias águas (chalé)
 telhadoHipped(-9.2,9.2,-7.3,6.3,10.04,14.15,3.2,tex_telha,0xa84226,1.02);
 // Água transversal frontal + alas laterais
 telhadoGable(-3.9,3.9,1.8,7.45,10.04,13.65,tex_telha,0xa84226,1.05);
 for(double sx:{-1.0,1.0}){
  telhadoHipped(sx>0?7.2:-10.45,sx>0?10.45:-7.2,-4.0,2.8,10.04,12.75,.9,tex_telha,0xa84226,.98);
 }
 // Frontão central curvo Art Nouveau branco com medalhão dourado delicado
 frontaoM(1,0,7.25,9.95,13.85,7.4,.52,branco,brancoTrim);
 caixaS(0,7.42,9.85,7.8,.48,.22,brancoTrim,1.04);
 ornato(0,7.55,11.65,.62,.16,.72,ouro);
 ornato(0,7.61,11.65,.38,.14,.48,0xf6f3ea);

 // 6) Torreão octogonal de canto (Belvedere SE em x=+7.8, y=+5.0)
 double bx=7.8,by=5.0;
 cilindroCor({bx,by},5.90,11.2,2.15,2.15,8,branco,1.03);
 anelM({bx,by},5.90,6.32,1.98,2.28,8,brancoTrim,1.03);
 anelM({bx,by},7.45,7.72,2.04,2.26,8,brancoTrim,1.04);
 anelM({bx,by},11.0,11.45,1.95,2.48,8,brancoTrim,1.05);
 // Janelinhas no tambor do torreão
 for(int i=0;i<8;i++){
  double a=i*PI/4+PI/8;P d=dir(a),t=d.right();
  P p0=P{bx,by}+d*2.02-t*.48,p1=P{bx,by}+d*2.02+t*.48;
  painelOff(tex_pinacoteca_vitral,p1,p0,7.8,10.55,.06,0,1,1,0,1.04);
 }
 // Cobertura piramidal octogonal em telha cerâmica vermelha
 cilindroTex({bx,by},11.45,15.35,2.52,.12,8,tex_telha,4.0,1.8,1.06);
 ornato(bx,by,15.55,.22,.22,.22,ferro);
 ramo({bx,by},15.55,{bx,by},16.95,.04,.016,ferro,6);
}

// =========================================================================
// #40 ESTÁDIO URBANO CALDEIRA — VILA BELMIRO (Santos F.C.)
// Alinhado ao campo real OSM (giro=32.8°, 70×106.4 m).
// -X = Rua Princesa Isabel (Social / Secretaria / Escudo + marquise branca)
// +X = Rua Dom Pedro I (3 andares de camarotes brancos envidraçados)
// -Y = Rua Tiradentes (atrás do gol + placar eletrônico; Zito fica fora em -53.6, -73.6)
// +Y = Rua José de Alencar (atrás do gol)
// =========================================================================
void vila_belmiro(bool perto){
 constexpr int branco=0xf0efe9;
 constexpr int preto=0x191b1f;
 constexpr int cinzaConc=0x8e9196;
 constexpr int cinzaEsc=0x5f6369;
 constexpr int vidro=0x22323d;
 constexpr int acoGalv=0x90979e;

 // 1) Base geral e pista de acesso ao redor do gramado
 caixaS(0,0,0,100.0,133.0,.14,0x494c51,.96);

 // 2) Gramado listrado (70 × 106.4 m)
 int nListras=18;
 double gW=70.0,gL=106.4,sl=gL/nListras;
 for(int i=0;i<nListras;i++){
  double y0=-gL/2+i*sl;
  color(i%2?0x2e7535:0x398740,1.0);
  glBegin(GL_QUADS);v({-gW/2,y0},.16);v({gW/2,y0},.16);v({gW/2,y0+sl},.16);v({-gW/2,y0+sl},.16);glEnd();
 }

 // Marcações brancas oficiais (campo de 60 × 94 m dentro da área gramada)
 double fx=30.0,fy=47.0,lw=.20,lz=.19;
 auto linha=[&](double x0,double y0,double x1,double y1){
  P a{x0,y0},b{x1,y1},d=b-a;double l=d.len();if(l<.01)return;
  P n=d.right()*(lw*.5/l);
  color(0xf4f4f0,1.04);glBegin(GL_QUADS);v(a-n,lz);v(b-n,lz);v(b+n,lz);v(a+n,lz);glEnd();
 };
 linha(-fx,-fy,fx,-fy);linha(fx,-fy,fx,fy);linha(fx,fy,-fx,fy);linha(-fx,fy,-fx,-fy);
 linha(-fx,0,fx,0);
 // Círculo central
 int nc=36;
 for(int i=0;i<nc;i++){
  double a0=i*2*PI/nc,a1=(i+1)*2*PI/nc;
  linha(9.15*cos(a0),9.15*sin(a0),9.15*cos(a1),9.15*sin(a1));
 }
 // Áreas penais e pequenas áreas em ambos os gols
 for(double sy:{-1.0,1.0}){
  linha(-18.5,sy*fy,-18.5,sy*(fy-15.5));
  linha(18.5,sy*fy,18.5,sy*(fy-15.5));
  linha(-18.5,sy*(fy-15.5),18.5,sy*(fy-15.5));
  linha(-8.8,sy*fy,-8.8,sy*(fy-5.4));
  linha(8.8,sy*fy,8.8,sy*(fy-5.4));
  linha(-8.8,sy*(fy-5.4),8.8,sy*(fy-5.4));
  // Traves e rede do gol
  double gy=sy*fy,gz=2.48,gw=3.66,gd=2.2;
  ramo({-gw,gy},.16,{-gw,gy},gz,.075,.075,0xf7f7f4,8);
  ramo({gw,gy},.16,{gw,gy},gz,.075,.075,0xf7f7f4,8);
  ramo({-gw,gy},gz,{gw,gy},gz,.075,.075,0xf7f7f4,8);
  ramo({-gw,gy},gz,{-gw,gy+sy*gd},.16,.045,.045,0xd9dcd8,6);
  ramo({gw,gy},gz,{gw,gy+sy*gd},.16,.045,.045,0xd9dcd8,6);
  ramo({-gw,gy+sy*gd},.16,{gw,gy+sy*gd},.16,.045,.045,0xd9dcd8,6);
  // Bandeiras de escanteio
  for(double sx:{-1.0,1.0}){
   ramo({sx*fx,sy*fy},.16,{sx*fx,sy*fy},1.65,.025,.02,0xffffff,5);
   color(0xd8322c,1.0);glBegin(GL_TRIANGLES);
   v({sx*fx,sy*fy},1.65);v({sx*fx+.38,sy*fy},1.48);v({sx*fx,sy*fy},1.30);glEnd();
  }
 }
 // Placas de publicidade perimetrais alvinegras
 for(double sx:{-1.0,1.0}){
  caixaS(sx*33.6,0,.16,.38,98.0,.95,sx<0?preto:branco,.96);
  caixaS(sx*33.6,0,1.02,.40,98.0,.20,sx<0?branco:preto,.98);
 }
 for(double sy:{-1.0,1.0}){
  caixaS(0,sy*51.0,.16,67.6,.38,.95,preto,.96);
  caixaS(0,sy*51.0,1.02,67.6,.40,.20,branco,.98);
 }
 // Bancos de reservas no lado Social (-X)
 for(double by:{-13.0,13.0}){
  caixaS(-34.6,by,.16,1.6,7.8,2.05,preto,.92);
  caixaS(-34.0,by,2.05,2.2,8.0,.18,branco,1.0);
 }

 // 3) Arquibancadas atrás dos gols (-Y Tiradentes e +Y José de Alencar)
 // Degraus fechados alvinegros bem próximos do gramado ("alçapão")
 for(double sy:{-1.0,1.0}){
  int nDeg=14;
  for(int i=0;i<nDeg;i++){
   double yIn=52.2+i*1.02;
   double zh=.85+i*.74;
   int cDeg=(i==0||i==5||i==10||i==13)?preto:(i%2?0xd7d8d6:branco);
   caixaS(0,sy*yIn,.14,91.0,1.06,zh,cDeg,sy>0?1.0:.90);
  }
  // Escadas radiais brancas de circulação
  for(double ax:{-32.0,-16.0,0.0,16.0,32.0}){
   color(0xded9c5,.98);glBegin(GL_QUADS);
   v({ax-.95,sy*52.0},.98);v({ax+.95,sy*52.0},.98);
   v({ax+.95,sy*66.4},11.22);v({ax-.95,sy*66.4},11.22);glEnd();
  }
  // Parede externa branca com faixa preta no topo
  caixaS(0,sy*66.4,.14,99.6,.95,11.2,branco,sy>0?1.02:.88);
  caixaS(0,sy*66.4,9.85,100.0,1.15,1.25,preto,.96);
  caixaS(0,sy*66.4,11.1,100.0,1.15,.35,branco,1.02);
  if(perto){
   for(int k=-4;k<=4;k++){
    caixaS(k*10.5,sy*66.75,.14,.8,1.15,11.1,0xdadbd8,.95);
   }
  }
 }
 // Placar eletrônico icônico acima do gol Tiradentes (-Y)
 caixaS(-3.5,-63.8,11.2,.65,.65,3.2,preto,.92);
 caixaS(3.5,-63.8,11.2,.65,.65,3.2,preto,.92);
 caixaS(0,-63.8,13.6,15.5,.95,5.8,preto,.96);
 caixaS(0,-63.28,14.1,14.3,.16,4.8,0x101720,1.02);
 caixaS(0,-63.20,17.95,14.1,.14,.55,0xffffff,1.05);
 caixaS(-4.2,-63.20,15.7,1.9,.14,1.9,0xefebe0,1.02);
 caixaS(4.2,-63.20,15.7,1.9,.14,1.9,0xefebe0,1.02);

 // 4) Lado Social / Secretaria (-X = Rua Princesa Isabel)
 // Arquibancada inferior alvinegra
 for(int i=0;i<10;i++){
  double xIn=-35.8-i*.95;
  double zh=.90+i*.78;
  caixaS(xIn,0,.14,1.0,104.0,zh,(i%3==0)?preto:0xe5e6e2,.94);
 }
 // Fachada histórica branca de 2 andares com faixa preta e portal do escudo
 caixaS(-47.4,0,.14,5.2,132.4,12.8,branco,.96);
 caixaS(-50.0,0,6.2,.45,132.6,1.35,preto,.94);
 caixaS(-50.0,0,11.6,.52,132.6,1.35,preto,.94);
 // Pórtico central com escudo do Santos F.C. / Estádio Urbano Caldeira
 caixaS(-50.3,0,.14,1.8,24.0,14.2,branco,1.0);
 caixaS(-51.1,0,12.8,2.0,24.8,1.5,preto,.98);
 painelOff(tex_vila_escudo,{-51.25,-9.5},{-51.25,9.5},4.8,12.4,.08,0,1,1,0,1.06);
 // Janelas escuras rítmicas da sede social com moldura e mainel branco
 for(double sx:{-1.0,1.0}){
  for(int i=0;i<7;i++){
   double wy=sx*(16.5+i*6.8);
   for(double wz:{2.1,8.2}){
    double wh=(wz<5)?2.7:2.4;
    caixaS(-50.02,wy,wz-.14,.26,3.55,wh+.28,branco,1.02);
    caixaS(-50.08,wy,wz-.16,.38,3.72,.20,0xd4d5d0,1.04);
    caixaS(-50.06,wy,wz,.26,3.05,wh,vidro,.94);
    caixaS(-50.14,wy,wz,.12,.14,wh,branco,1.04);
    caixaS(-50.14,wy,wz+wh*.52,.12,3.05,.12,branco,1.04);
   }
  }
 }
 // Pilares de esquina fechando os encontros das paredes externas atras dos gols
 for(double sy:{-1.0,1.0}){
  caixaS(-49.2,sy*66.3,.14,2.8,2.2,12.8,branco,1.0);
  caixaS(49.2,sy*66.3,.14,2.8,2.2,12.8,branco,1.0);
  caixaS(-49.2,sy*66.3,11.6,3.0,2.4,1.35,preto,.98);
  caixaS(49.2,sy*66.3,11.6,3.0,2.4,1.35,preto,.98);
 }
 // Marquise / cobertura branca em balanço sobre a Social
 caixaS(-42.0,0,13.6,16.4,110.0,.72,branco,1.04);
 caixaS(-33.9,0,13.2,.45,110.4,1.18,preto,.98);
 // Vigas / pilares de aço sustentando a marquise
 for(int i=-5;i<=5;i++){
  double cy=i*10.2;
  ramo({-46.0,cy},12.8,{-34.6,cy},14.2,.18,.14,acoGalv,6);
  ramo({-46.0,cy},8.5,{-46.0,cy},13.6,.22,.22,cinzaEsc,6);
 }

 // 5) Lado Dom Pedro I (+X): 3 níveis de Camarotes brancos envidraçados
 for(int i=0;i<6;i++){
  double xIn=35.8+i*.95;
  caixaS(xIn,0,.14,1.0,104.0,.85+i*.72,(i%2==0)?cinzaConc:0xe7e8e4,.98);
 }
 // Bloco de base + 3 andares de camarotes com vidro escuro reflexivo
 caixaS(45.5,0,.14,9.0,116.0,4.8,branco,1.0);
 for(int nv=0;nv<3;nv++){
  double zb=4.8+nv*3.8;
  // Laje e parapeito branco contínuo
  caixaS(45.2,0,zb,9.6,116.6,.48,branco,1.04);
  caixaS(40.6,0,zb+.48,.35,116.4,.95,branco,1.05);
  caixaS(40.48,0,zb+1.18,.22,116.4,.18,preto,.98);
  // Pano contínuo de vidro escuro voltado para o gramado
  caixaS(41.8,0,zb+.48,2.2,114.6,3.32,vidro,.94);
  // Corpo traseiro branco dos camarotes
  caixaS(46.2,0,zb+.48,7.6,116.0,3.32,branco,1.0);
  // Montantes brancos entre camarotes
  if(perto){
   for(int m=-14;m<=14;m++){
    caixaS(40.75,m*3.9,zb+.48,.48,.22,3.32,branco,1.02);
   }
  }
 }
 // Cobertura dos camarotes com faixa preta emblemática
 caixaS(45.0,0,16.2,10.6,117.4,.85,branco,1.05);
 caixaS(39.85,0,16.1,.42,117.6,.95,preto,.98);
 // Fachada externa Rua Dom Pedro I com ritmo vertical
 caixaS(50.0,0,6.2,.45,116.2,1.15,preto,.95);
 caixaS(50.0,0,11.6,.45,116.2,1.15,preto,.95);

 // 6) 4 Torres altas de refletores em treliça de aço galvanizado
 for(double sx:{-1.0,1.0})for(double sy:{-1.0,1.0}){
  double fxT=sx*46.5,fyT=sy*61.0;
  caixaS(fxT,fyT,0,3.8,3.8,1.2,cinzaEsc,.94);
  // 4 montantes inclinados convergindo levemente
  double bR=1.45,tR=.78,zt=32.5;
  for(double cx:{-1.0,1.0})for(double cy:{-1.0,1.0}){
   ramo({fxT+cx*bR,fyT+cy*bR},1.2,{fxT+cx*tR,fyT+cy*tR},zt,.14,.10,acoGalv,6);
  }
  // Travamentos horizontais e diagonais em X
  int segs=perto?7:4;
  for(int s=0;s<segs;s++){
   double f0=double(s)/segs,f1=double(s+1)/segs;
   double z0=1.2+f0*(zt-1.2),z1=1.2+f1*(zt-1.2);
   double r0=bR+(tR-bR)*f0,r1=bR+(tR-bR)*f1;
   ramo({fxT-r1,fyT-r1},z1,{fxT+r1,fyT-r1},z1,.06,.06,acoGalv,5);
   ramo({fxT-r1,fyT+r1},z1,{fxT+r1,fyT+r1},z1,.06,.06,acoGalv,5);
   ramo({fxT-r1,fyT-r1},z1,{fxT-r1,fyT+r1},z1,.06,.06,acoGalv,5);
   ramo({fxT+r1,fyT-r1},z1,{fxT+r1,fyT+r1},z1,.06,.06,acoGalv,5);
   if(perto){
    ramo({fxT-r0,fyT+r0},z0,{fxT+r1,fyT+r1},z1,.045,.045,acoGalv,4);
    ramo({fxT+r0,fyT+r0},z0,{fxT-r1,fyT+r1},z1,.045,.045,acoGalv,4);
   }
  }
  // Cabeçote com bateria de refletores voltada para o centro do campo (e verso estruturado)
  glPushMatrix();
  glTranslated(fxT,fyT,zt+1.8);
  double angCentro=atan2(-fyT,-fxT)*180/PI;
  glRotated(angCentro,0,0,1);
  caixaS(0,0,-2.0,.75,7.2,4.4,0x7c838b,.98);
  for(double gy:{-2.6,0.0,2.6})caixaS(-.42,gy,-2.0,.22,.26,4.2,0x5a6168,.92);
  for(double gz:{-1.6,-.3,1.0,2.2})caixaS(-.42,0,gz,.22,7.1,.22,0x5a6168,.92);
  caixaS(.46,0,-1.8,.22,6.6,3.9,0xfff7dd,1.12);
  for(int r=0;r<4;r++)for(int c=-2;c<=2;c++){
   caixaS(.58,c*1.25,-1.5+r*.92,.14,.85,.56,0xffffff,1.18);
  }
  glPopMatrix();
 }
}

// =========================================================================
// #58 CONCHA ACÚSTICA VICENTE DE CARVALHO (Anfiteatro modernista em concreto
// e vidro azulado, projeto Carlos Prates, revitalização 2015).
// Alinhada ao OSM com giro=137°: concha/palco em -Y (~y=-9), arquibancada
// semicircular em +Y (r=5.2..12.4 m, aberta para o palco).
// =========================================================================
void concha_acustica(bool perto){
 constexpr int concreto=0xb8b9b3;
 constexpr int concEsc=0x8f928d;
 constexpr int concClaro=0xcacbc4;
 constexpr int fulget=0xcbc4b6;
 constexpr int ipe=0x915f38;
 constexpr int assento=0x3b5d7a;
 constexpr int acoEsc=0x262d34;
 constexpr int vidroAzul=0x6db3d2;

 // 1) Esplanada circular em piso fulget
 cilindroCor({},0,.14,14.8,14.8,48,fulget,.98);
 anelM({},.12,.16,13.1,14.85,48,0xb3ac9d,.96);

 // 2) Fosso central circular entre palco e primeira fileira
 cilindroCor({},.14,.22,5.35,5.35,40,0x767a75,.92);

 // 3) 6 degraus curvos concêntricos de arquibancada (arco ~156° em +Y: 12°..168°)
 const int nSeg=perto?32:18;
 const double aMin=12.0*PI/180.,aMax=168.0*PI/180.;
 const int nDeg=6;
 for(int d=0;d<nDeg;d++){
  double r0=5.35+d*1.20,r1=r0+1.20;
  double z0=.22+d*.40,z1=z0+.40;
  // Espelho vertical (concreto aparente mais escuro)
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=nSeg;i++){
   double a=aMin+(aMax-aMin)*i/nSeg;P u=dir(a);
   color(concEsc,.88+.10*u.y);
   v(u*r0,z0);v(u*r0,z1);
  }
  glEnd();
  // Pisada horizontal (concreto mais claro)
  glBegin(GL_QUAD_STRIP);
  for(int i=0;i<=nSeg;i++){
   double a=aMin+(aMax-aMin)*i/nSeg;P u=dir(a);
   color(concClaro,.96+.06*u.y);
   v(u*r0,z1);v(u*r1,z1);
  }
  glEnd();
  // Fileira curva de assentos azul-ardósia em PVC
  double rAss=r0+.64;
  if(perto){
   int nAss=14+d*3;
   for(int k=1;k<nAss;k++){
    double a=aMin+(aMax-aMin)*k/nAss;
    // Deixa livre os 3 corredores radiais de escada
    if(abs(a-48*PI/180.)<.055||abs(a-90*PI/180.)<.055||abs(a-132*PI/180.)<.055)continue;
    P c=dir(a)*rAss;
    glPushMatrix();glTranslated(c.x,c.y,z1);glRotated(a*180/PI-90,0,0,1);
    caixaS(0,0,0,.44,.38,.28,assento,1.02);
    caixaS(0,.16,.28,.44,.08,.34,0x456b8b,1.04);
    glPopMatrix();
   }
  }else{
   glBegin(GL_QUAD_STRIP);
   for(int i=0;i<=nSeg;i++){
    double a=aMin+(aMax-aMin)*i/nSeg;P u=dir(a);
    color(assento,.96+.06*u.y);
    v(u*(rAss-.18),z1+.26);v(u*(rAss+.18),z1+.26);
   }
   glEnd();
  }
 }
 // Parede externa circular de contenção das arquibancadas (r=12.55)
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=nSeg;i++){
  double a=aMin+(aMax-aMin)*i/nSeg;P u=dir(a);
  color(concreto,.86+.14*u.y);
  v(u*12.55,.14);v(u*12.55,2.62);
 }
 glEnd();

 // 3 escadas radiais com corrimão metálico central
 for(double angG:{48.0,90.0,132.0}){
  double a=angG*PI/180.;P u=dir(a);
  ramo(u*5.45,1.05,u*12.45,3.45,.04,.04,0xb8c0c6,6);
  for(int d=0;d<nDeg;d++){
   P q=u*(5.65+d*1.20);
   ramo(q,.62+d*.40,q,1.05+d*.40,.03,.03,0x8b949c,5);
  }
 }
 // Muretas laterais curvas nas extremidades da arquibancada
 for(double aLim:{aMin,aMax}){
  P u=dir(aLim),t=u.right();
  double s=(aLim==aMin)?-1.0:1.0;
  color(concreto,.94);
  glBegin(GL_QUADS);
  v(u*5.35,.14);v(u*12.55,.14);v(u*12.55,2.72);v(u*5.35,1.05);
  v(u*5.35+t*(s*.38),.14);v(u*12.55+t*(s*.38),.14);v(u*12.55+t*(s*.38),2.72);v(u*5.35+t*(s*.38),1.05);
  glEnd();
 }

 // 4) Palco semicircular elevado em madeira ipê (-Y), limpo e sem aba cinza exposta
 glPushMatrix();glTranslated(0,-2.0,0);
 // Saia curva traseira em concreto aparente (apenas o semicírculo -Y até a frente reta y=1.2)
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=24;i++){
  double a=PI+i*PI/24;P d{cos(a)*6.80,sin(a)*6.80};
  color(0x767874,.90+.08*sin(a));
  v(d,.14);v(d,1.02);
 }
 glEnd();
 // Laterais retas fechando entre a borda do semicírculo (y=0) e a boca de cena (y=1.2)
 for(double sx:{-1.0,1.0}){
  color(0x767874,.92);quad({sx*6.80,0},{sx*6.80,1.2},.14,1.02);
 }
 // Deck de ipê cobrindo TODO o palco (semicírculo + boca reta)
 color(ipe,1.02);glBegin(GL_POLYGON);
 v({-6.80,1.2},1.05);
 for(int i=0;i<=24;i++){
  double a=PI+i*PI/24;
  v({cos(a)*6.80,sin(a)*6.80},1.05);
 }
 v({6.80,1.2},1.05);
 glEnd();
 // Tablado frontal reto em concreto escuro com friso de ipê
 caixaS(0,1.2,.14,13.6,.55,.91,0x767874,.94);
 caixaS(0,1.35,1.00,13.7,.35,.08,0xaa7344,1.04);
 // Escadinhas laterais de acesso ao palco
 for(double sx:{-1.0,1.0}){
  for(int s=0;s<4;s++)caixaS(sx*(7.2+s*.36),-.3,.14,.42,1.9,.22+s*.22,concreto,.96);
 }
 glPopMatrix();

 // 5) Concha acústica modernista baixa e curva (perfil parabólico suave, NÃO pontuda!)
 const int nC=perto?32:18;
 const double cMin=194.0*PI/180.,cMax=346.0*PI/180.;
 auto altConcha=[&](double t){
  // t ∈ [0,1]: suave parábola de 2.2 m nas pontas até 5.95 m no centro
  double u=(t-.5)*2.0;
  return 2.35+3.60*max(0.,1.-u*u);
 };
 // Parede externa curva em concreto aparente
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=nC;i++){
  double t=double(i)/nC,a=cMin+(cMax-cMin)*t;P u=dir(a);
  color(concreto,.86+.12*(1-abs(t-.5)*2));
  v(P{0,-1.8}+u*8.95,.14);v(P{0,-1.8}+u*8.95,altConcha(t));
 }
 glEnd();
 // Forro interno revestido com ripas acústicas em madeira ipê (tex_concha_painel)
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,tex_concha_painel);color(0xffffff,1.02);
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=nC;i++){
  double t=double(i)/nC,a=cMin+(cMax-cMin)*t;P u=dir(a);
  glTexCoord2d(t*4.0,1.0);v(P{0,-1.8}+u*8.42,1.05);
  glTexCoord2d(t*4.0,0.0);v(P{0,-1.8}+u*8.42,altConcha(t)-.22);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 // Marquise / pala acústica superior curva em balanço sobre o palco
 for(int i=0;i<nC;i++){
  double t0=double(i)/nC,t1=double(i+1)/nC;
  double a0=cMin+(cMax-cMin)*t0,a1=cMin+(cMax-cMin)*t1;
  P u0=dir(a0),u1=dir(a1);
  double zB0=altConcha(t0),zB1=altConcha(t1);
  double zF0=zB0+.52*sin(t0*PI),zF1=zB1+.52*sin(t1*PI);
  double rF0=8.95-5.65*pow(sin(t0*PI),.75),rF1=8.95-5.65*pow(sin(t1*PI),.75);
  P b0=P{0,-1.8}+u0*9.15,b1=P{0,-1.8}+u1*9.15;
  P f0=P{0,-1.8}+u0*rF0,f1=P{0,-1.8}+u1*rF1;
  // Topo em concreto claro
  color(concClaro,1.04);glBegin(GL_QUADS);
  v(b0,zB0+.34);v(b1,zB1+.34);v(f1,zF1+.34);v(f0,zF0+.34);glEnd();
  // Face inferior (teto refletor acústico quente)
  color(0x8e6039,.92);glBegin(GL_QUADS);
  v(f0,zF0);v(f1,zF1);v(b1,zB1);v(b0,zB0);glEnd();
  // Borda frontal espessa em concreto
  color(concreto,1.02);glBegin(GL_QUADS);
  v(f0,zF0);v(f1,zF1);v(f1,zF1+.34);v(f0,zF0+.34);glEnd();
 }
 // Arco de treliça preta de iluminação cênica + refletores coloridos sutis sob a marquise
 const int nL=perto?10:6;
 for(int i=0;i<nL;i++){
  double t0=.18+.64*i/nL,t1=.18+.64*(i+1)/nL;
  double a0=cMin+(cMax-cMin)*t0,a1=cMin+(cMax-cMin)*t1;
  double r0=8.6-4.4*pow(sin(t0*PI),.75),r1=8.6-4.4*pow(sin(t1*PI),.75);
  P p0=P{0,-1.8}+dir(a0)*r0,p1=P{0,-1.8}+dir(a1)*r1;
  double z0=altConcha(t0)-.20,z1=altConcha(t1)-.20;
  ramo(p0,z0,p1,z1,.055,.055,acoEsc,6);
  if(perto){
   int corCan=(i%3==0)?0xffe19c:(i%3==1?0x72d4ff:0xff98c4);
   ornato((p0.x+p1.x)*.5,(p0.y+p1.y)*.5,(z0+z1)*.5-.16,.11,.11,.14,corCan);
  }
 }

 // 6) Revitalização 2015: barreira acústica curva esbelta em vidro temperado azulado (~3.28 m)
 const int nM=17;
 const double zV0=2.62,zV1=5.90,rV=12.66;
 constexpr int acoInox=0x606c77;
 for(int i=0;i<nM;i++){
  double a=aMin+(aMax-aMin)*i/(nM-1);P u=dir(a)*rV;
  ramo(u,zV0,u,zV1,.032,.032,acoInox,6);
 }
 // Trilhos esbeltos inferior e superior (sem barra pesada no meio!)
 for(double zr:{zV0+.04,zV1}){
  for(int i=0;i<nSeg;i++){
   double a0=aMin+(aMax-aMin)*i/nSeg,a1=aMin+(aMax-aMin)*(i+1)/nSeg;
   ramo(dir(a0)*rV,zr,dir(a1)*rV,zr,.030,.030,acoInox,5);
  }
 }
 // Por último, os painéis translúcidos de vidro azulado (depthMask false)
 glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(GL_FALSE);
 glColor4d((vidroAzul>>16)/255.,((vidroAzul>>8)&255)/255.,(vidroAzul&255)/255.,.28);
 glBegin(GL_QUAD_STRIP);
 for(int i=0;i<=nSeg;i++){
  double a=aMin+(aMax-aMin)*i/nSeg;P u=dir(a)*rV;
  v(u,zV0+.05);v(u,zV1-.03);
 }
 glEnd();
 glDepthMask(GL_TRUE);glDisable(GL_BLEND);
}

} // namespace lote1
