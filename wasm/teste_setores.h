// Mesma cidade, mesmos passos: confere a divisão espacial contra a busca completa.
void testarSetores(){
 using namespace setores;
 mt19937 g(5);auto r=[&](double a,double b){return uniform_real_distribution<double>(a,b)(g);};
 struct Ponto{P p;};vector<Ponto> lista(300);Grade grade;
 for(auto &o:lista)o.p={r(-200,200),r(-200,200)};
 for(int k=0;k<400;k++){
  // Alguns andam, um some e outro nasce. Inclui a origem e coordenadas negativas.
  for(auto &o:lista)o.p=o.p+P{r(-9,9),r(-9,9)};
  if(k%3==0)lista.erase(lista.begin()+g()%lista.size());
  if(k%4==0)lista.push_back({{r(-200,200),r(-200,200)}});
  grade.sincronizar(lista);
  P q{32.*int(r(-5,5)),r(-200,200)};double raio=r(1,60);
  vector<int> achados;
  grade.percorrer(q.x-raio,q.y-raio,q.x+raio,q.y+raio,[&](int i){achados.push_back(i);return false;});
  sort(achados.begin(),achados.end());
  assert(adjacent_find(achados.begin(),achados.end())==achados.end());
  for(int i=0;i<int(lista.size());i++)if((lista[i].p-q).len()<=raio)assert(binary_search(achados.begin(),achados.end(),i));
 }
 int n=0;for(double d:{0.,43.,47.,43.,41.,33.,120.,1000.}){n=nivel::escolher(n,d);cerr<<n<<" ";}
 assert(n==4);cerr<<"níveis"<<endl;
}
