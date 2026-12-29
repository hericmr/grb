// A lista de desenho da quadra é refeita no próximo quadro.
void refazerQuadra(Cell &c){
 if(!c.list)return;
#ifdef SANTOS_WEB
 gpu::apagar(c.list);
#else
 glDeleteLists(c.list,1);
#endif
 c.list=0;
}
// Troca os ajustes do mapa. Chame antes do primeiro quadro: a cidade já desenhada não é refeita.
namespace mapa {
string erro;
// O monumento que mudou de lugar não pode ficar com uma árvore dentro.
void limparArvoresDosMarcos(){
 for(int m=0;m<marcos::total();m++){
  if(!marcos::mudou(m))continue;
  P c=marcos::centroMarco(m);double r=marcos::alcance(m);
  for(int i=int(floor((c.x-r)/64))-1;i<=int((c.x+r)/64)+1;i++)for(int j=int(floor((c.y-r)/64))-1;j<=int((c.y+r)/64)+1;j++){
   auto it=city.find({i,j});if(it==city.end())continue;
   auto &l=it->second.trees;size_t antes=l.size();
   l.erase(remove_if(l.begin(),l.end(),[](const Shape &s){return marcos::colisao(s.pts[0],.4)||marcos::semArvores(s.pts[0]);}),l.end());
   if(l.size()!=antes)refazerQuadra(it->second);
  }
 }
}
// Troca só os monumentos, com o jogo aberto. O editor usa para comparar versões.
int trocarMonumentos(const string &texto){
 Dados novo;if(int linha=ler(texto,novo))return linha;
 dados.versoes=std::move(novo.versoes);marcos::usarVersoes(dados.versoes);limparArvoresDosMarcos();return 0;
}
// Quem ficou dentro do monumento que mudou vai para o ponto livre mais próximo.
void sairDeDentro(){
 if(driving||aBordo>=0||!blocked(pos,.6))return;
 for(double r=1;r<120;r+=1)for(int i=0;i<24;i++){
  P q=pos+dir(i*PI/12)*r;if(blocked(q,.9)||leito(q))continue;
  if(pedalando)bicicleta.p=q;
  pos=q;return;
 }
}
int aplicar(const string &texto){
 Dados novo;if(int linha=ler(texto,novo))return linha;
 dados=std::move(novo);marcos::usarVersoes(dados.versoes);limparArvoresDosMarcos();
 for(auto &p:dados.predios){
  int x=int(p.p.x/64),y=int(p.p.y/64);
  for(int i=x-5;i<=x+5;i++)for(int j=y-5;j<=y+5;j++){auto it=city.find({i,j});if(it!=city.end())mudarPredios(it->second.houses);}
 }
 for(auto &a:dados.plantas){
  int x=int(a.p.x/64),y=int(a.p.y/64);
  if(a.que==1){city[{x,y}].trees.push_back({a.h,{a.p},a.nome});continue;}
  for(int i=x-1;i<=x+1;i++)for(int j=y-1;j<=y+1;j++){
   auto it=city.find({i,j});if(it==city.end())continue;
   auto &lista=a.que?it->second.lamps:it->second.trees;
   lista.erase(remove_if(lista.begin(),lista.end(),[&](const Shape &s){return (s.pts[0]-a.p).len()<.3;}),lista.end());
  }
 }
 iniciarTransito();return 0;
}
void abrirArquivo(){
 ifstream in("dados/mapa-ajustes.txt");if(!in)return;
 string s((istreambuf_iterator<char>(in)),{});
 if(int linha=aplicar(s))cerr<<"dados/mapa-ajustes.txt: linha "<<linha<<" inválida"<<endl;
}
}
