// Divisão espacial: cada veículo ou pessoa fica registrado em um quadrado da cidade.
// Quem procura vizinhos olha só os quadrados próximos, sem percorrer a cidade inteira.
namespace setores {
constexpr double TAMANHO_SETOR=32.;
constexpr double RAIO_DETECCAO_CARRO=45.;
constexpr double RAIO_DETECCAO_PEDESTRE=20.;
constexpr double RAIO_DETECCAO_POLICIAL=120.;
// Quanto alguém pode andar entre dois registros sem escapar da busca.
constexpr double FOLGA=2.;
enum Tipo{Transito,Condutores,Vagas,Frota,Pessoas,Motos,Eletricas,Ciclistas,TOTAL};
// Par de coordenadas do setor em um só número. Vale também para valores negativos.
inline long long chave(int x,int y){return (long long)(((unsigned long long)(unsigned)x<<32)|(unsigned)y);}
inline int setor(double v){return int(floor(v/TAMANHO_SETOR));}
class Grade{
 static constexpr int BALDES=1024;
 struct Elo{int antes=-1,depois=-1;long long onde=0;bool dentro=false;};
 array<int,BALDES> inicio;
 vector<Elo> elos;            // A posição na lista original é o identificador.
 const void *origem=nullptr;
 static int balde(long long k){
  unsigned long long h=(unsigned long long)k*0x9E3779B97F4A7C15ull;return int(h>>54);
 }
 void tirar(int i){
  auto &e=elos[i];if(!e.dentro)return;
  if(e.antes>=0)elos[e.antes].depois=e.depois;else inicio[balde(e.onde)]=e.depois;
  if(e.depois>=0)elos[e.depois].antes=e.antes;
  e.dentro=false;
 }
 void por(int i,long long k){
  auto &e=elos[i];int b=balde(k);
  e.antes=-1;e.depois=inicio[b];e.onde=k;e.dentro=true;
  if(e.depois>=0)elos[e.depois].antes=i;
  inicio[b]=i;
 }
public:
 Grade(){inicio.fill(-1);}
 // Só muda de lugar quem trocou de setor. A memória é reaproveitada.
 template<class L> void sincronizar(const L &lista){
  int n=int(lista.size());origem=lista.data();
  while(int(elos.size())>n){tirar(int(elos.size())-1);elos.pop_back();}
  if(int(elos.size())<n)elos.resize(n);
  for(int i=0;i<n;i++){
   long long k=chave(setor(lista[i].p.x),setor(lista[i].p.y));
   auto &e=elos[i];if(e.dentro&&e.onde==k)continue;
   tirar(i);por(i,k);
  }
 }
 template<class L> bool emDia(const L &lista)const{return origem==lista.data()&&elos.size()==lista.size();}
 // Visita os índices dos setores que tocam o retângulo. f devolve true para parar.
 template<class F> bool percorrer(double x0,double y0,double x1,double y1,F f)const{
  int a=setor(x0-FOLGA),b=setor(x1+FOLGA),c=setor(y0-FOLGA),d=setor(y1+FOLGA);
  for(int x=a;x<=b;x++)for(int y=c;y<=d;y++){
   long long k=chave(x,y);
   for(int i=inicio[balde(k)];i>=0;i=elos[i].depois)if(elos[i].onde==k&&f(i))return true;
  }
  return false;
 }
 int ocupados()const{
  static vector<long long> vistos;vistos.clear();
  for(auto &e:elos)if(e.dentro)vistos.push_back(e.onde);
  sort(vistos.begin(),vistos.end());return int(unique(vistos.begin(),vistos.end())-vistos.begin());
 }
};
Grade grades[TOTAL];
long long verificacoes=0; // Pares comparados, para o painel e para os testes.
template<class L> void atualizar(Tipo t,const L &lista){grades[t].sincronizar(lista);}
template<class L,class F> bool percorrer(Tipo t,L &lista,double x0,double y0,double x1,double y1,F f){
 auto &g=grades[t];
 // Uma lista trocada ou que mudou de tamanho é registrada de novo antes da busca.
 if(!g.emDia(lista))g.sincronizar(lista);
 return g.percorrer(x0,y0,x1,y1,[&](int i){verificacoes++;return f(lista[i]);});
}
// Todos a até r metros de p, e possivelmente alguns além. Quem chama confere a distância exata.
template<class L,class F> void perto(Tipo t,L &lista,P p,double r,F f){
 percorrer(t,lista,p.x-r,p.y-r,p.x+r,p.y+r,[&](auto &o){f(o);return false;});
}
template<class L,class F> bool algum(Tipo t,L &lista,P p,double r,F f){
 return percorrer(t,lista,p.x-r,p.y-r,p.x+r,p.y+r,f);
}
// Quem está em um corredor à frente, com a largura dos dois lados.
template<class L,class F> void adiante(Tipo t,L &lista,P p,P f,double alcance,double largura,F faz){
 P q=p+f*alcance;
 percorrer(t,lista,min(p.x,q.x)-largura,min(p.y,q.y)-largura,max(p.x,q.x)+largura,max(p.y,q.y)+largura,
  [&](auto &o){faz(o);return false;});
}
// Índices na ordem da lista, para decisões em que a ordem importa.
template<class L> const vector<int> &emOrdem(Tipo t,L &lista,P p,double r){
 static vector<int> achados;achados.clear();
 percorrer(t,lista,p.x-r,p.y-r,p.x+r,p.y+r,[&](auto &o){achados.push_back(int(&o-lista.data()));return false;});
 sort(achados.begin(),achados.end());return achados;
}
}
