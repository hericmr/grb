// A praça é distinta da Praça das Bandeiras, junto à praia.
const P andradas{759.3,4043.8};
void prepararAnaCosta(){
 // Volume aproximado da torre amarela a nordeste, entre a alça e a praça.
 city[{12,62}].houses.push_back({36,{{792,4004},{811,4006},{809,4024},{794,4022}},"ocre"});
 for(auto &[key,c]:city){
  c.trees.erase(remove_if(c.trees.begin(),c.trees.end(),[](const Shape &t){
   P d=t.pts[0]-andradas;
   return hypot(d.x/24,d.y/34)<1;
  }),c.trees.end());
  for(auto &s:c.houses){
   P a=s.pts.front();

   if((a-P{736.2,4100.93}).len()<.2)s.name="losangos";
   if((a-P{734.57,3988.8}).len()<.2)s.name="vidro";
  }
 }
 auto palmeira=[](P p,double h){
  arvoresFixas.insert({p.x,p.y});  // plantadas de propósito sobre a praça
  city[{int(p.x/64),int(p.y/64)}].trees.push_back({h,{p},"palmeira"});
 };
 // Duas palmeiras altas na chegada do norte, duas por canteiro e uma em cada ilha redonda.
 for(int x:{-1,1}){
  palmeira(andradas+P{x*5.6,-29.6},10.5);
  for(int y:{-1,1}){
   for(double a:{.42,1.12})palmeira(andradas+P{x*15.2*cos(a),y*26*sin(a)},5.6+a);
   for(int k:{1,2})palmeira(andradas+P{x*19*cos(k*PI/6),y*29.95*sin(k*PI/6)},7.4-k*.6);
  }
 }
 // Interseção horizontal das duas pistas. Interromper a ilha nas transversais.
 const string via="Avenida Anna Costa";
 vector<const Shape*> pistas,outras;
 for(auto &s:roads)if(s.name==via)pistas.push_back(&s);else outras.push_back(&s);
 vector<vector<pair<P,double>>> faixas(1460);
 for(auto s:pistas)for(size_t k=1;k<s->pts.size();k++){
  P a=s->pts[k-1],b=s->pts[k];if(a.y>b.y)swap(a,b);
  for(int j=max(0,int(ceil((a.y-1360)/2)));j<int(faixas.size())&&1360+2*j<b.y;j++){
   double y=1360+2*j;
   faixas[j].push_back({a+(b-a)*((y-a.y)/(b.y-a.y)),s->h*.5});
  }
 }
 vector<bool> livre(faixas.size(),true);
 for(auto s:outras)for(size_t k=1;k<s->pts.size();k++){
  P a=s->pts[k-1],b=s->pts[k];double r=s->h*.5+1.6;
  for(int j=max(0,int((min(a.y,b.y)-r-1360)/2));j<int(faixas.size())&&1360+2*j<=max(a.y,b.y)+r;j++){
   auto &par=faixas[j];if(par.size()!=2)continue;
   P p=(par[0].first+par[1].first)*.5;
   if((p-closest(p,a,b)).len()<r)livre[j]=false;
  }
 }
 P prev,esq,dirAnterior,ultima;
 for(size_t j=0;j<faixas.size();j++){
  auto &par=faixas[j];if(par.size()!=2||!livre[j])continue;
  auto [a,r]=par[0];auto [b,t]=par[1];
  if(a.x>b.x){swap(a,b);swap(r,t);}
  if(a.y>3984&&a.y<4098)continue;
  a.x+=r+.12;b.x-=t+.12;if(b.x-a.x<.7||b.x-a.x>7)continue;
  P p=(a+b)*.5;
  if(canalCollision(p,1))continue;
  if((prev-p).len()<2.5){
   auto &c=city[{int(p.x/64),int(p.y/64)}];
   for(auto &arvore:c.trees){
    if((arvore.pts[0]-p).len()<2.8&&arvore.name=="catappa"){
     arvore.name="imperial";arvore.h=13;ultima=p;
    }
   }
   c.ilhas.push_back({0,{esq,dirAnterior,b,a},""});
   if((ultima-p).len()>16&&j+2<livre.size()&&livre[j+1]&&livre[j+2]){
    palmeira(p,11.5+(j%5)*.78);ultima=p;
   }
  }
  prev=p;esq=a;dirAnterior=b;
 }
}
void ilhaAna(const Shape &s){
 auto &p=s.pts;
 color(0x789755);glBegin(GL_QUADS);for(P a:p)v(a,.014);glEnd();
 color(0xdedbcf);quad(p[0],p[3],terreno::cotaRua,.035);quad(p[1],p[2],terreno::cotaRua,.035);
}
// Coordenadas em metros, com a origem no monumento. A textura com mipmaps
// mantém as faixas do mosaico no mesmo plano das pedras claras.
GLuint mosaicoAndradas(){
 constexpr int n=1024;
 vector<unsigned char> pixels(n*n*4);
 unsigned seed=739;
 auto ruido=[&](){seed=seed*1664525u+1013904223u;return int(seed>>27)-16;};
 for(int y=0;y<n;y++)for(int x=0;x<n;x++){
  int i=(y*n+x)*4;
  int tom=ruido()+((x%4==0||y%3==0)?-18:0);
  pixels[i]=236+tom;pixels[i+1]=218+tom;pixels[i+2]=197+tom;pixels[i+3]=255;
 }
 auto linha=[&](P a,P b,double largura){
  double r=largura*.5;
  for(int y=max(0,int((min(a.y,b.y)-r+33)*n/66));y<n&&y<(max(a.y,b.y)+r+33)*n/66;y++)
  for(int x=max(0,int((min(a.x,b.x)-r+22)*n/44));x<n&&x<(max(a.x,b.x)+r+22)*n/44;x++){
   P p{(x+.5)*44/n-22,(y+.5)*66/n-33};
   if((p-closest(p,a,b)).len()>r)continue;
   int i=(y*n+x)*4,t=ruido();
   pixels[i]=112+t;pixels[i+1]=91+t;pixels[i+2]=78+t;
  }
 };
 auto oval=[&](P c,double rx,double ry,double l=.14){
  P a=c+P{rx,0};
  for(int i=1;i<=128;i++){
   P b=c+P{rx*cos(i*PI/64),ry*sin(i*PI/64)};
   linha(a,b,l);a=b;
  }
 };
 for(double d:{.35,.85,5.1,8.95,12.6,13.05}){
  oval({},22-d,33-d,d==.85?.24:.15);
 }
 for(int i=0;i<12;i++){
  double a=i*PI/6;
  P c{19*cos(a),29.95*sin(a)};
  oval(c,1.95,1.95);oval(c,1.52,1.52);
 }
 for(int i=0;i<20;i++){
  double a=(i+.5)*PI/10;
  P c{10.77*cos(a),22.2*sin(a)};
  double r=1.14+.5*abs(cos(a));
  oval(c,r,r);
 }
 oval({},8.55,15.8);
 P estrela{0,-12.3};
 oval(estrela,2.3,2.3);
 for(int i=0;i<5;i++)linha(estrela+dir(-PI/2+i*2*PI/5)*1.84,
   estrela+dir(-PI/2+(i+2)*2*PI/5)*1.84,.21);
 for(int s:{-1,1}){
  double y=s*7.6;
  linha({-3,y},{3,y},.19);
  for(int lado:{-1,1}){
   linha({3.*lado,y},{3.*lado,s*4.},.19);
   linha({0,y},{2.*lado,s*5.},.14);
  }
 }
 oval({0,11.8},2.5,3.2);
 linha({0,8.6},{0,14.2},.18);
 return gonzaga_osm::enviarTextura(pixels.data(),n);
}

void independencia(){
 static GLuint mosaico=mosaicoAndradas();
 static GLuint lista=0;
 if(lista){glCallList(lista);return;}
 lista=glGenLists(1);glNewList(lista,GL_COMPILE_AND_EXECUTE);
 glPushMatrix();glTranslated(andradas.x,andradas.y,0);
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,mosaico);color(0xffffff);
 glBegin(GL_TRIANGLE_FAN);glTexCoord2d(.5,.5);v({},.11);
 for(int i=0;i<=128;i++){
  P p{22*cos(i*PI/64),33*sin(i*PI/64)};
  glTexCoord2d(.5+p.x/44,.5+p.y/66);v(p,.11);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 // O monumento, o patamar e os canteiros são um dos marcos de marcos_3d (lugares_lote14.py).
 glPopMatrix();glEndList();
}
