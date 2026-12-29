// Desenho e efeitos dos ajustes do mapa. A leitura fica em mapa_ajustes.h.
namespace mapa {
double cotaPiso(P p){return relevo::altura(p)+terreno::alturaSolo(p);}
bool pronto(const Area &a){
 for(int i=int(floor(a.minimo.x/256));i<=int(floor(a.maximo.x/256));i++)
  for(int j=int(floor(a.minimo.y/256));j<=int(floor(a.maximo.y/256));j++)
   if(!terreno::setores.count({i,j})&&i>=terreno::minI&&i<terreno::maxI&&j>=terreno::minJ&&j<terreno::maxJ)return false;
 return true;
}
void compilar(Area &a,int ordem){
 a.lista=glGenLists(1);glNewList(a.lista,GL_COMPILE);
 struct Material{GLuint textura;int cor;double brilho,escala;};
 const Material m[]={{gramado::textura,0xfff9e9,.97,6.5},{calcada::textura,0xffffff,1,0},{lajotaTex,0xdedacf,1,2.4},{lajotaTex,0xcdbda7,1,4.8},
  {grain,0x626166,1.88,6.5},{0,0xb85f42,1,1},{areiaTex,0xfff0dc,.96,5.2},{grain,0x8a5f3f,1.7,6.5}};
 auto &t=m[a.piso];double sobe=.036+min(ordem,40)*.0004;
 if(t.textura){glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,t.textura);}
 color(t.cor,t.brilho);glBegin(GL_TRIANGLES);
 int feitos=0;
 auto ponto=[&](P p,double z){
  if(a.piso==Calcadao)calcada::coordenadas(p);
  else if(t.textura)glTexCoord2d((p.x+.31*p.y)/t.escala,(p.y-.31*p.x)/t.escala);
  v(p,z+sobe);
 };
 // Divide só onde o chão muda de altura, como em guias, areia e morros.
 auto dividir=[&](auto &&eu,P p,P q,P r,int nivel)->void{
  P meio=(p+q+r)*(1./3);double zp=cotaPiso(p),zq=cotaPiso(q),zr=cotaPiso(r);
  double maior=max({(p-q).len(),(q-r).len(),(r-p).len()});
  double desvio=abs(cotaPiso(meio)-(zp+zq+zr)/3);
  for(auto [x,y,zx,zy]:{tuple{p,q,zp,zq},tuple{q,r,zq,zr},tuple{r,p,zr,zp}})desvio=max({desvio,abs(cotaPiso((x+y)*.5)-(zx+zy)/2),abs(zx-zy)});
  if(nivel<12&&feitos<24000&&(maior>14||(desvio>.02&&maior>.45))){
   if((p-q).len()>=maior-1e-9){P k=(p+q)*.5;eu(eu,p,k,r,nivel+1);eu(eu,k,q,r,nivel+1);}
   else if((q-r).len()>=maior-1e-9){P k=(q+r)*.5;eu(eu,p,q,k,nivel+1);eu(eu,p,k,r,nivel+1);}
   else{P k=(r+p)*.5;eu(eu,p,q,k,nivel+1);eu(eu,k,q,r,nivel+1);}
   return;
  }
  feitos++;ponto(p,zp);ponto(q,zq);ponto(r,zr);
 };
 for(auto &tri:a.tris)dividir(dividir,tri[0],tri[1],tri[2],0);
 glEnd();if(t.textura)glDisable(GL_TEXTURE_2D);
 glEndList();
}
void pisos(P eye){
 if(dados.areas.empty())return;
 glEnable(GL_POLYGON_OFFSET_FILL);glPolygonOffset(-1,-2);int novas=2;
 for(size_t i=0;i<dados.areas.size();i++){
  auto &a=dados.areas[i];
  P perto{clamp(eye.x,a.minimo.x,a.maximo.x),clamp(eye.y,a.minimo.y,a.maximo.y)};
  if((perto-eye).len()>330)continue;
  if(!a.lista){if(!novas||!pronto(a))continue;novas--;compilar(a,int(i));}
  glCallList(a.lista);
 }
 glPolygonOffset(0,0);glDisable(GL_POLYGON_OFFSET_FILL);
}
void objetos(P eye){
 for(auto &o:dados.objetos){
  if(o.tipo==Viatura||o.tipo==Carro||(o.p-eye).len()>150||!campo.visivel(o.p,3.5))continue;
  if(o.tipo==Policial){
   Postura g;g.braco[0]=g.braco[1]=-30;g.cotovelo[0]=g.cotovelo[1]=-72;
   person(o.p,o.a,0,8,0,false,&g,0,false,-1,false,0,false,false,true);continue;
  }
  glPushMatrix();glTranslated(o.p.x,o.p.y,cotaPiso(o.p));glRotated(o.a*180/PI,0,0,1);
  if(o.tipo==Cavalete){
   for(int k:{-1,1}){for(int s:{-1,1})ramo({s*.26,k*.82},0,{0,k*.82},.98,.03,.03,0x3c4248,6);}
   for(int fila:{0,1})for(int k=0;k<8;k++)box(0,-.875+k*.25,.42+fila*.34,.045,.25,.2,k%2?0xf2f0e8:0xe5641e);
  }else if(o.tipo==Cone){
   box(0,0,0,.36,.36,.035,0x26292e);cylinder({},.035,.24,.145,.105,0xec5a1c,12);cylinder({},.24,.38,.105,.075,0xf4f2ea,12);cylinder({},.38,.66,.075,.022,0xec5a1c,12);
  }else if(o.tipo==Tenda){
   for(int i:{-1,1})for(int j:{-1,1})cylinder({i*1.45,j*1.45},0,2.25,.035,.035,0xc9ced1,8);
   P c[]={{-1.55,-1.55},{1.55,-1.55},{1.55,1.55},{-1.55,1.55}};
   for(int k=0;k<4;k++){P a=c[k],b=c[(k+1)%4];
    color(0x59636b,.78+.07*k);quad(a,b,2.02,2.28);
    color(0x6c7780,.84+.08*(k%3));glBegin(GL_TRIANGLES);v(a,2.28);v(b,2.28);v({},3.05);glEnd();}
   box(.55,0,0,.6,1.5,.74,0x3d454c);
  }
  glPopMatrix();
 }
}
// Viatura parada pelo editor que enxerga o jogador. Funciona como uma ronda parada.
const Objeto *viaturaPerto(double raio){
 for(auto &o:dados.objetos)if((o.tipo==Viatura||o.tipo==Policial)&&(o.p-pos).len()<raio){
  if(o.tipo==Viatura&&none_of(vagas.begin(),vagas.end(),[&](const Estacionado &v){return v.tipo==tatica::tipo&&(v.p-o.p).len()<1;}))continue;
  if(policia::livre(o.p+dir((pos-o.p).angle())*(o.tipo==Viatura?0:.4),pos))return &o;
 }
 return nullptr;
}
}
