// Quais marcos podem barrar alguém em cada quadra de 64 m. Incluído dentro de `namespace marcos` por marcos_gerados.h.
constexpr double folgaQuadra=8;
const vector<int> &pertoDe(P p){
 static map<pair<int,int>,vector<int>> quadras;static int versao=-1;static const vector<int> nenhum;
 if(versao!=mudancas){
  versao=mudancas;quadras.clear();
  for(int i=0;i<total();i++){
   P c=tabela[i].centro;double r=alcanceColisao[i]*estado[i].escala+folgaQuadra;
   for(int x=floor((c.x-r)/64);x<=floor((c.x+r)/64);x++)for(int y=floor((c.y-r)/64);y<=floor((c.y+r)/64);y++)quadras[{x,y}].push_back(i);
  }
 }
 auto it=quadras.find({int(floor(p.x/64)),int(floor(p.y/64))});return it==quadras.end()?nenhum:it->second;
}
