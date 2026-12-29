#include <queue>
#include <set>
// Caminho pelas ruas até a entrega ou a etapa da missão, para o radar e o mapa.
// Usa o grafo de malha_viaria.h. A pé, vale andar na contramão.
namespace rota {
vector<P> pontos;
P destino;int cor=0,versao=0;
size_t indice=0;       // próximo ponto à frente do jogador
bool contramao=false;
double ultima=-9;
constexpr double minimo=45,desvio=28;
// O mesmo destino que aparece marcado no mapa.
bool alvoAtual(P &p,int &tinta){
 if(emServico()&&pedidoAtivo){p=destinoPedido;tinta=0xff3b7f;return true;}
 if(auto a=operacao::alvo()){p=*a;tinta=0xffc414;return true;}
 return false;
}
void limpar(){if(!pontos.empty()){pontos.clear();versao++;}indice=0;}
struct Encaixe{int via;P p;double d;};
vector<Encaixe> perto(P q){
 vector<Encaixe> todos;set<int> vistos;
 int x=int(floor(q.x/128)),y=int(floor(q.y/128));
 for(int raio=1;raio<=4&&todos.empty();raio++)
  for(int i=x-raio;i<=x+raio;i++)for(int j=y-raio;j<=y+raio;j++){
   auto it=viario::setores.find({i,j});if(it==viario::setores.end())continue;
   for(int id:it->second)if(vistos.insert(id).second){
    auto &r=viario::ruas[id];
    P c=closest(q,viario::nos[r.de].p,viario::nos[r.ate].p);
    todos.push_back({id,c,(c-q).len()});
   }
  }
 sort(todos.begin(),todos.end(),[](auto &a,auto &b){return a.d<b.d;});
 size_t n=0;while(n<todos.size()&&n<8&&todos[n].d<todos[0].d+12)n++;
 todos.resize(n);return todos;
}
// A* do ponto "a" ao "b". "rumo" evita sugerir meia-volta a quem dirige.
vector<P> calcular(P a,P b,bool livre,const double *rumo=nullptr){
 using namespace viario;
 if(nos.empty())return {};
 static vector<vector<int>> entradas;
 if(entradas.size()!=nos.size()){
  entradas.assign(nos.size(),{});
  for(size_t i=0;i<ruas.size();i++)entradas[ruas[i].ate].push_back(int(i));
 }
 auto inicio=perto(a),fim=perto(b);
 if(inicio.empty()||fim.empty())return {};
 static vector<double> custo;static vector<int> anterior;static vector<char> feito;
 custo.assign(nos.size(),1e18);anterior.assign(nos.size(),-1);feito.assign(nos.size(),0);
 using Item=pair<double,int>;priority_queue<Item,vector<Item>,greater<Item>> fila;
 vector<P> partida(8);map<int,P> origem,chegada;map<int,double> resto;
 auto abrir=[&](int n,double c,int de){
  if(c>=custo[n])return;
  custo[n]=c;anterior[n]=de;fila.push({c+(nos[n].p-b).len(),n});
 };
 double direto=1e18;P trechoA,trechoB;
 for(auto &e:inicio){
  auto &r=ruas[e.via];P f=dir((nos[r.ate].p-nos[r.de].p).angle());
  double contra=rumo&&dir(*rumo).dot(f)<-.3?60:0;
  auto semear=[&](int n,double extra){
   double c=e.d*1.5+(nos[n].p-e.p).len()+extra;
   if(c<custo[n]){origem[n]=e.p;abrir(n,c,-1);}
  };
  semear(r.ate,contra);if(livre)semear(r.de,0);
  for(auto &g:fim)if(g.via==e.via&&(livre||(g.p-e.p).dot(f)>=0)){
   double c=e.d*1.5+(g.p-e.p).len()+contra+g.d*1.5;
   if(c<direto){direto=c;trechoA=e.p;trechoB=g.p;}
  }
 }
 for(auto &g:fim){
  auto &r=ruas[g.via];
  auto chegar=[&](int n){
   double c=(nos[n].p-g.p).len()+g.d*1.5;
   if(!resto.count(n)||c<resto[n]){resto[n]=c;chegada[n]=g.p;}
  };
  chegar(r.de);if(livre)chegar(r.ate);
 }
 double melhor=direto;int ultimo=-1;
 while(!fila.empty()){
  auto [f,n]=fila.top();fila.pop();
  if(f>=melhor)break;
  if(feito[n])continue;
  feito[n]=1;
  if(auto it=resto.find(n);it!=resto.end()&&custo[n]+it->second<melhor){melhor=custo[n]+it->second;ultimo=n;}
  for(int i:nos[n].saidas)abrir(ruas[i].ate,custo[n]+(nos[ruas[i].ate].p-nos[n].p).len(),n);
  if(livre)for(int i:entradas[n])abrir(ruas[i].de,custo[n]+(nos[ruas[i].de].p-nos[n].p).len(),n);
 }
 if(melhor>=1e18)return {};
 vector<P> v;
 if(ultimo<0)v={trechoA,trechoB};
 else{
  v.push_back(chegada[ultimo]);
  int n=ultimo;for(;;n=anterior[n]){v.push_back(nos[n].p);if(anterior[n]<0)break;}
  v.push_back(origem[n]);reverse(v.begin(),v.end());
 }
 v.push_back(b);
 // Tira pontos repetidos e os que ficam na mesma reta.
 vector<P> curto;
 for(P p:v){
  if(!curto.empty()&&(p-curto.back()).len()<.5)continue;
  if(curto.size()>1){
   P x=curto[curto.size()-2];
   if((closest(curto.back(),x,p)-curto.back()).len()<.6&&(curto.back()-x).dot(p-curto.back())>0)curto.pop_back();
  }
  curto.push_back(p);
 }
 return curto;
}
// Avança pelos pontos já percorridos. Devolve a distância até a linha.
double aparar(){
 if(pontos.empty())return 0;
 if(pontos.size()==1)return (pos-pontos[0]).len();
 double melhor=1e18;size_t onde=indice;
 size_t de=max<size_t>(1,indice);
 double adiante=0;
 for(size_t i=de;i<pontos.size()&&adiante<220;i++){
  double d=(closest(pos,pontos[i-1],pontos[i])-pos).len();
  if(d<melhor-.01){melhor=d;onde=i;}
  adiante+=(pontos[i]-pontos[i-1]).len();
 }
 if(onde!=indice){indice=onde;versao++;}
 return melhor;
}
double distancia(){
 if(pontos.empty())return 0;
 double d=(pontos[indice]-pos).len();
 for(size_t i=indice+1;i<pontos.size();i++)d+=(pontos[i]-pontos[i-1]).len();
 return d;
}
void atualizar(){
 P alvo;int tinta=0;
 if(elapsed<ultima)ultima=-9;
 if(interior||!alvoAtual(alvo,tinta)||(alvo-pos).len()<minimo){limpar();return;}
 bool livre=!driving&&!pedalando&&aBordo<0;
 bool mudou=pontos.empty()||(alvo-destino).len()>1||cor!=tinta||livre!=contramao;
 double fora=mudou?0:aparar();
 if(!mudou&&fora<desvio)return;
 // Sem caminho ou fora da rota, tenta de novo no máximo uma vez por segundo.
 if(elapsed-ultima<1&&(alvo-destino).len()<1&&livre==contramao)return;
 ultima=elapsed;destino=alvo;cor=tinta;contramao=livre;
 pontos=calcular(pos,alvo,livre,driving||pedalando?&angle:nullptr);
 indice=pontos.size()>1?1:0;versao++;
}
}
