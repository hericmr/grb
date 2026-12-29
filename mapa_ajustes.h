// Ajustes feitos no editor de mapa (web/editor.html), um por linha de texto.
namespace mapa {
enum Piso{Grama,Calcadao,Calcada,Concreto,Asfalto,Ciclovia,Areia,Terra,TotalPisos};
const char *const nomesPiso[]={"grama","calcadao","calcada","concreto","asfalto","ciclovia","areia","terra"};
enum Tipo{Viatura,Policial,Cavalete,Cone,Tenda,Carro,TotalTipos};
const char *const nomesTipo[]={"viatura","policial","cavalete","cone","tenda","carro"};
struct Area{int piso;vector<array<P,3>> tris;P minimo{1e9,1e9},maximo{-1e9,-1e9};GLuint lista=0;};
struct Objeto{int tipo;P p;double a;};
struct Predio{P p;double altura;};
struct Planta{int que;P p;double h;string nome;};
// Versões dos monumentos. O desenho e a colisão ficam em marcos_versoes.h.
enum Forma{Bloco,Cilindro,Telhado4,Telhado2,Piramide,Esfera,Porta,Janela,TotalFormas};
const char *const nomesForma[]={"bloco","cilindro","telhado4","telhado2","piramide","esfera","porta","janela"};
struct Peca{int forma;P p;double z,l,w,h,giro;int cor;string material;};
struct Versao{string slug;int numero;bool uso;P p;double giro,escala;string modelo;vector<Peca> pecas;};
struct Dados{vector<Area> areas;vector<Objeto> objetos;vector<Predio> predios;vector<Planta> plantas;vector<Versao> versoes;} dados;
double cruz(P a,P b,P c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
bool contem(const array<P,3> &t,P p){
 double a=cruz(t[0],t[1],p),b=cruz(t[1],t[2],p),c=cruz(t[2],t[0],p);
 return (a>=0&&b>=0&&c>=0)||(a<=0&&b<=0&&c<=0);
}
// Piso pintado neste ponto. A última área desenhada fica por cima.
int pisoEm(P p){
 for(size_t i=dados.areas.size();i--;){
  auto &a=dados.areas[i];
  if(p.x<a.minimo.x||p.y<a.minimo.y||p.x>a.maximo.x||p.y>a.maximo.y)continue;
  for(auto &t:a.tris)if(contem(t,p))return a.piso;
 }
 return -1;
}
void incluir(Area &a,P p,P q,P r){
 a.tris.push_back({p,q,r});
 for(P k:{p,q,r}){a.minimo={min(a.minimo.x,k.x),min(a.minimo.y,k.y)};a.maximo={max(a.maximo.x,k.x),max(a.maximo.y,k.y)};}
}
// Recorta o polígono em triângulos, uma orelha por vez.
bool triangular(Area &area,vector<P> v){
 double soma=0;for(size_t i=0;i<v.size();i++){P a=v[i],b=v[(i+1)%v.size()];soma+=a.x*b.y-a.y*b.x;}
 if(abs(soma)<.02)return false;
 if(soma<0)reverse(v.begin(),v.end());
 while(v.size()>3){
  bool achou=false;size_t n=v.size();
  for(size_t i=0;i<n;i++){
   P a=v[(i+n-1)%n],b=v[i],c=v[(i+1)%n];
   if(cruz(a,b,c)<=1e-9)continue;
   bool livre=true;
   for(size_t j=0;j<n&&livre;j++)if(j!=i&&j!=(i+1)%n&&j!=(i+n-1)%n&&
     cruz(a,b,v[j])>1e-9&&cruz(b,c,v[j])>1e-9&&cruz(c,a,v[j])>1e-9)livre=false;
   if(!livre)continue;
   incluir(area,a,b,c);v.erase(v.begin()+i);achou=true;break;
  }
  if(!achou){// Pontos alinhados ou contorno cruzado.
   size_t pior=0;double menor=1e30;
   for(size_t i=0;i<v.size();i++){double k=abs(cruz(v[(i+v.size()-1)%v.size()],v[i],v[(i+1)%v.size()]));if(k<menor){menor=k;pior=i;}}
   v.erase(v.begin()+pior);
  }
 }
 if(v.size()==3)incluir(area,v[0],v[1],v[2]);
 return !area.tris.empty();
}
// Lê o arquivo inteiro. Uma linha errada cancela tudo e devolve o número dela.
int ler(const string &texto,Dados &novo){
 istringstream in(texto);string linha;int n=0;
 auto indice=[](const string &s,const char *const *nomes,int total){for(int i=0;i<total;i++)if(s==nomes[i])return i;return -1;};
 auto bom=[](P p){return isfinite(p.x)&&isfinite(p.y)&&abs(p.x)<30000&&abs(p.y)<30000;};
 while(getline(in,linha)){
  n++;if(!linha.empty()&&linha.back()=='\r')linha.pop_back();
  istringstream l(linha);string que,tipo;P p;double a=0;
  if(!(l>>que)||que[0]=='#'||que=="nota"||que=="obs")continue;
  if(que=="GRBMAPA"){int v;if(!(l>>v)||v!=1)return n;continue;}
  if(que=="piso"||que=="malha"){
   int total;if(!(l>>tipo>>total)||total<(que=="piso"?3:1)||total>6000||novo.areas.size()>=1500)return n;
   Area area;area.piso=indice(tipo,nomesPiso,TotalPisos);if(area.piso<0)return n;
   vector<P> v(que=="piso"?total:total*3);
   for(P &q:v)if(!(l>>q.x>>q.y)||!bom(q))return n;
   if(que=="malha")for(size_t i=0;i<v.size();i+=3)incluir(area,v[i],v[i+1],v[i+2]);
   else if(v.size()>800||!triangular(area,v))return n;
   novo.areas.push_back(std::move(area));continue;
  }
  if(que=="predio"){if(!(l>>p.x>>p.y>>a)||!bom(p)||!(a>=0&&a<=200)||novo.predios.size()>=3000)return n;novo.predios.push_back({p,a});continue;}
  if(que=="arvore"){double h;if(!(l>>tipo>>p.x>>p.y>>h)||!bom(p)||!(h>=2&&h<=30)||novo.plantas.size()>=6000)return n;novo.plantas.push_back({1,p,h,tipo});continue;}
  if(que=="semarvore"||que=="semposte"){if(!(l>>p.x>>p.y)||!bom(p)||novo.plantas.size()>=6000)return n;novo.plantas.push_back({que=="semposte"?2:0,p,0,""});continue;}
  if(que=="versao"){
   Versao v;int uso;if(!(l>>v.slug>>v.numero>>uso>>v.p.x>>v.p.y>>v.giro>>v.escala>>v.modelo)||!bom(v.p)||abs(v.giro)>3600||!isfinite(v.giro)||!(v.escala>=.1&&v.escala<=10)
    ||v.numero<2||v.numero>9999||(uso!=0&&uso!=1)||novo.versoes.size()>=500)return n;
   v.uso=uso;for(auto &o:novo.versoes)if(o.slug==v.slug&&(o.numero==v.numero||(o.uso&&v.uso)))return n;
   novo.versoes.push_back(std::move(v));continue;
  }
  if(que=="peca"){
   Peca q;string cor;if(novo.versoes.empty()||novo.versoes.back().pecas.size()>=400||!(l>>tipo>>q.p.x>>q.p.y>>q.z>>q.l>>q.w>>q.h>>q.giro>>cor>>q.material))return n;
   q.forma=indice(tipo,nomesForma,TotalFormas);
   auto entre=[](double v,double a,double b){return v>=a&&v<=b;};
   if(q.forma<0||!entre(q.p.x,-500,500)||!entre(q.p.y,-500,500)||!entre(q.z,-20,300)||!entre(q.l,.02,300)||!entre(q.w,0,300)||!entre(q.h,.02,300)||!entre(q.giro,-3600,3600)
    ||cor.size()!=6||cor.find_first_not_of("0123456789abcdefABCDEF")!=string::npos)return n;
   q.cor=stoi(cor,nullptr,16);novo.versoes.back().pecas.push_back(std::move(q));continue;
  }
  int t=indice(que,nomesTipo,TotalTipos);
  if(t<0||!(l>>p.x>>p.y>>a)||!bom(p)||!isfinite(a)||novo.objetos.size()>=1500)return n;
  novo.objetos.push_back({t,p,a});
 }
 return 0;
}
// Prédio apagado ou com outra altura. Vale também para os que só abrem quando alguém chega perto.
void mudarPredios(vector<Shape> &casas){
 if(dados.predios.empty())return;
 for(auto it=casas.begin();it!=casas.end();){
  bool apagar=false;
  for(auto &m:dados.predios)if(abs(m.p.x-it->pts[0].x)<400&&abs(m.p.y-it->pts[0].y)<400&&it->inside(m.p)){apagar=m.altura<=0;if(!apagar)it->h=m.altura;}
  if(apagar)it=casas.erase(it);else ++it;
 }
}
bool colisao(P p,double r){
 for(auto &o:dados.objetos){
  P d=p-o.p;if(abs(d.x)>4||abs(d.y)>4)continue;
  P f=dir(o.a);double x=d.dot(f),y=d.dot(f.right());
  if(o.tipo==Cavalete&&abs(x)<.16+r&&abs(y)<1.05+r)return true;
  if(o.tipo==Policial&&d.len()<.24+r)return true;
  if(o.tipo==Tenda)for(int i:{-1,1})for(int j:{-1,1})if(hypot(x-i*1.45,y-j*1.45)<.06+r)return true;
 }
 return false;
}
}
