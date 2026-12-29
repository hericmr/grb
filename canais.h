// Geometria local de cada vão. X segue a corrente, Y atravessa o leito.
struct Canal{
 P a,b,f,r;
 double length;
 int num,id;
 bool first,last;
 bool jardim()const{
  // Vãos entre a avenida e o calçadão da praia, nos canais 2 a 6.
  return id==23||id==15||id==71||id==70||id==72;
 }
 // Os eixos costeiros de dados/canais.txt terminam em b, voltados ao mar.
 bool foz()const{
  if(!last)return false;
  static constexpr double fimY[]={0,0,4436.41,4650.10,4957.87,5358.93,6003.61,6560.98};
  return num>=2&&num<=7&&abs(b.y-fimY[num])<.05;
 }
 // Vãos sobre a areia, entre o calçadão e o mar, com mureta de granito.
 bool areia()const{return foz()||id==21||id==16||id==18||id==12||id==14;}
 double pertoDoMar(double x)const{
  return foz()?clamp(1.-(length-x)/min(18.,length),0.,1.):0.;
 }
 double distance(P p)const{return (closest(p,a,b)-p).len();}
};
vector<Canal> canals;
// Seção em trapézio, como a de Saturnino de Brito: talude alto, quebra com drenos, talude baixo e fundo plano.
// meiaAgua e meiaNado são meias larguras na linha da água.
constexpr double larguraMargem=.30,alturaMargem=.42,meiaAgua=1.84,meiaNado=1.42;
const double bank=3.5,level=-1.78,bed=-2.62;
// Nos canais 4 e 5 a borda é de concreto cru, com corrimão de ferro. Nos outros é uma mureta baixa caiada.
bool corrimao(const Canal &c){return (c.num==4||c.num==5)&&!c.jardim()&&!c.areia();}
void arborizarMargens();
bool observing=false;
int spot=0,canalView=0;
void initCanals(){
 ifstream in("dados/canais.txt");Canal c;
 while(in>>c.num>>c.id>>c.a.x>>c.a.y>>c.b.x>>c.b.y>>c.first>>c.last){
  c.length=(c.b-c.a).len();c.f=(c.b-c.a)*(1/c.length);c.r=c.f.right();
  // O recorte das ruas pode eliminar o segmento adjacente. Só abra junções reais.
  c.first=c.last=true;
  canals.push_back(c);
 }
 if(canals.empty())throw runtime_error("Arquivo de canais ausente");
 // Nos canais 4 e 6 o recorte viário omitiu o vão inteiro no jardim.
 // Deixe a pista e as passarelas nas duas extremidades livres.
 auto vaoJardim=[](int num,int id,P inicio,P fim){
  P f=dir((fim-inicio).angle());
  P a=inicio+f*39,b=fim-f*6;
  canals.push_back({a,b,f,f.right(),(b-a).len(),num,id,true,true});
 };
 vaoJardim(4,71,{1942.6,4773},{1892.13,4839.27});
 vaoJardim(6,72,{3171.46,5857.06},{3117.89,5900.99});
 for(auto &a:canals)for(auto &b:canals)
  if(a.num==b.num&&(a.b-b.a).len()<.05)a.last=b.first=false;
 arborizarMargens();
}
bool canalCollision(P p,double radius){
 for(auto &c:canals){
  P d=p-c.a;
  if(abs(d.dot(c.r))<bank+(c.jardim()?.36:larguraMargem)+radius&&d.dot(c.f)>-radius&&d.dot(c.f)<c.length+radius)return true;
 }return false;
}
const Canal *nearestCanal(P p){
 const Canal *hit=nullptr;double best=9;
 for(auto &c:canals)if(c.distance(p)<best){hit=&c;best=c.distance(p);}
 return hit;
}

// Faixa de nado entre os dois taludes, livre nas emendas e na foz.
const Canal *leito(P p){
 auto c=nearestCanal(p);
 if(!c)return nullptr;
 P d=p-c->a;
 double x=d.dot(c->f);
 if(abs(d.dot(c->r))>meiaNado||x<(c->first?.55:-.1))return nullptr;
 if(x>c->length+(c->foz()?1.2:c->last?-.55:.1))return nullptr;
 return c;
}
