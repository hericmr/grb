// EDI1: célula de 64 m, altura em meios metros e vértices locais em oitavos de metro.
namespace edificacoes {
void carregar(){
 ifstream f("dados/edificacoes.bin",ios::binary);
 uint32_t cab[2];
 if(!f.read((char*)cab,sizeof cab)||cab[0]!=0x31494445||!cab[1]||cab[1]>1000000)
  throw runtime_error("Base de edificações ausente ou inválida");
 for(unsigned i=0;i<cab[1];i++){
  int16_t chave[2];uint8_t h,n;
  if(!f.read((char*)chave,4)||!f.read((char*)&h,1)||!f.read((char*)&n,1)||!h||n<3||n>12)
   throw runtime_error("Registro de edificação inválido");
  auto &dados=city[{chave[0],chave[1]}].contornos;
  auto inicio=dados.size();dados.resize(inicio+2+2*n);
  dados[inicio]=h;dados[inicio+1]=n;
  if(!f.read((char*)&dados[inicio+2],4*n))throw runtime_error("Edificação incompleta");
 }
}

// Apenas setores visitados precisam de polígonos em precisão dupla.
Cell &setor(int x,int y){
 auto &c=city[{x,y}];
 auto &dados=c.contornos;
 if(dados.empty())return c;
 vector<Shape> novas;
 for(size_t i=0;i<dados.size();){
  double h=dados[i++]*.5;
  int n=dados[i++];
  Shape s{h,{},"regional"};
  s.pts.reserve(n);
  for(int j=0;j<n;j++,i+=2)s.pts.push_back({64.*x+dados[i]*.125,64.*y+dados[i+1]*.125});
  if(volumeMarco(s)||estuario::ocupa(s))continue;
  novas.push_back(std::move(s));
 }
 mapa::mudarPredios(novas);
 for(auto &s:novas)c.houses.push_back(std::move(s));
 vector<int16_t>().swap(dados);
 return c;
}
}
