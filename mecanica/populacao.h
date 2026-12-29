// Quem aparece em cada região, a que horas e com que tempo.
// Só muda a mistura e reduz a quantidade: o teto de pessoas e de carros continua o mesmo de antes.
namespace cidade {double horaAgora();double chuvaCaindo();bool fimDeSemana();}
namespace populacao {
int ligada=1; // desligada, tudo volta à mistura única para comparar
enum Regiao {Residencial,Gonzaga,Boqueirao,PontaDaPraia,Orla,Centro,Porto,Morros,SaoVicente,IlhaPorchat,totalRegioes};
enum Gesto {Nenhum,Celular,Conversa,Olhando,Foto,Beber,Vender,Alongar,Varrer,Sentado,SentadoFala,Lendo,Vigiar,Reclamar,totalGestos};
enum Carga {MaosLivres,Sacola,GuardaChuva,Prancha,Cafe,Livro,Vassoura,Isopor,Carrinho,totalCargas};
enum Curva {Comercio,Lazer,Moradia,Trabalho,totalCurvas};
// Movimento de três em três horas, a partir da meia-noite.
constexpr double curvas[totalCurvas][8]={
 {.14,.10,.42,.95,1.,.98,.92,.42}, // comércio
 {.26,.16,.88,.92,.80,.96,1.,.66}, // praia e passeio
 {.20,.14,.74,.80,.78,.88,1.,.54}, // moradia
 {.34,.32,.92,1.,.98,.94,.62,.42}, // porto e escritórios
};
// Um tipo de gente: traje de dados/trajes.txt ou nulo para a roupa comum.
struct Tipo{const char *traje;int peso;double ritmo;Gesto gesto;Carga carga;};
struct Ficha{
 const char *nome;Curva curva;double gente,carros;
 int casais,rodas; // em cada cem: quem anda acompanhado e quem está parado conversando
 int motoristas[motoristas::totalPerfis];
 vector<Tipo> tipos;vector<int> veiculos;
};
using frota::base;
const Ficha &ficha(int r){
 using namespace frota;
 auto f=[](Modelo m){return base+int(m);};
 static const Ficha fichas[totalRegioes]={
  {"Residencial",Moradia,.86,.86,18,8,{30,45,18,7},
   {{nullptr,62,1.3,Nenhum,MaosLivres},{nullptr,12,1.2,Nenhum,Sacola},{"morador",7,1.3,Nenhum,MaosLivres},{"senhora-lilas",5,.95,Nenhum,MaosLivres},{"senhor-polo",5,.95,Nenhum,MaosLivres},{"porteiro",3,0,Vigiar,MaosLivres},{nullptr,6,0,Celular,MaosLivres}},
   {f(Uno),f(Palio),celta::tipo,gol::tipo}},
  {"Gonzaga",Comercio,1.,1.,24,12,{18,42,28,12},
   {{nullptr,40,1.35,Nenhum,MaosLivres},{nullptr,26,1.15,Nenhum,Sacola},{"visitante",7,1.2,Nenhum,Sacola},{"professora",4,1.4,Nenhum,MaosLivres},{"senhora-azul",4,.95,Nenhum,Sacola},{nullptr,10,0,Celular,MaosLivres},{nullptr,6,0,Olhando,Sacola},{"garcom",3,0,Vigiar,MaosLivres}},
   {f(Corolla),f(Civic),f(BMW),f(Palio)}},
  {"Boqueirão",Moradia,.96,.94,24,10,{26,44,21,9},
   {{nullptr,48,1.35,Nenhum,MaosLivres},{"mochileiro",14,1.45,Nenhum,MaosLivres},{"professora",6,1.35,Nenhum,Livro},{nullptr,12,1.15,Nenhum,Sacola},{"skatista",3,1.4,Nenhum,MaosLivres},{nullptr,9,0,Celular,MaosLivres},{"senhora-lilas",4,.95,Nenhum,MaosLivres},{nullptr,4,0,Beber,Cafe}},
   {f(Civic),f(Palio),celta::tipo,gol::tipo}},
  {"Ponta da Praia",Lazer,.90,.88,30,10,{34,44,15,7},
   {{nullptr,48,1.2,Nenhum,MaosLivres},{"turista",13,1.05,Nenhum,MaosLivres},{"turista",5,0,Foto,MaosLivres},{"pescador",7,1.1,Nenhum,MaosLivres},{"pescador-velho",5,.95,Nenhum,MaosLivres},{"corredora",7,2.7,Nenhum,MaosLivres},{"barqueiro",4,1.1,Nenhum,MaosLivres},{"senhor-polo",5,.95,Nenhum,MaosLivres}},
   {f(Corolla),f(Hilux),f(Palio)}},
  {"Orla",Lazer,1.,.96,28,9,{26,44,20,10},
   {{nullptr,36,1.2,Nenhum,MaosLivres},{"corredora",15,2.8,Nenhum,MaosLivres},{nullptr,7,2.6,Nenhum,MaosLivres},{"banhista",10,1.1,Nenhum,MaosLivres},{"surfista",6,1.3,Nenhum,Prancha},{"turista",8,1.,Nenhum,MaosLivres},{"turista",4,0,Foto,MaosLivres},{"corredora",4,0,Alongar,MaosLivres},{"skatista-3",3,1.4,Nenhum,MaosLivres},{nullptr,6,0,Celular,MaosLivres}},
   {f(Camaro),f(BMW),f(Porsche),f(Kombi)}},
  {"Centro",Trabalho,.94,.96,14,12,{17,44,29,10},
   {{nullptr,50,1.5,Nenhum,MaosLivres},{"professora",8,1.5,Nenhum,MaosLivres},{"funcionario",9,1.4,Nenhum,MaosLivres},{"senhor-polo",6,1.1,Nenhum,MaosLivres},{nullptr,10,1.2,Nenhum,Sacola},{nullptr,9,0,Celular,MaosLivres},{nullptr,4,0,Beber,Cafe},{"funcionario",4,0,Varrer,Vassoura}},
   {f(Corolla),f(Kombi),f(Uno),gol::tipo}},
  {"Porto",Trabalho,.62,.92,10,12,{12,46,30,12},
   {{"funcionario",50,1.35,Nenhum,MaosLivres},{"condutor",16,1.25,Nenhum,MaosLivres},{nullptr,18,1.3,Nenhum,MaosLivres},{"porteiro",8,0,Vigiar,MaosLivres},{"condutor",8,0,Beber,Cafe}},
   {f(Hilux),f(Kombi),f(Hilux),f(Uno)}},
  {"Morros",Moradia,.84,.62,22,18,{16,46,28,10},
   {{nullptr,58,1.2,Nenhum,MaosLivres},{"morador",12,1.2,Nenhum,MaosLivres},{nullptr,12,1.1,Nenhum,Sacola},{"batuqueiro",6,1.2,Nenhum,MaosLivres},{"torcedor",6,1.2,Nenhum,MaosLivres},{nullptr,6,0,Olhando,MaosLivres}},
   {f(Uno),f(Kombi),f(Palio),gol::tipo}},
  {"São Vicente",Comercio,.92,.92,22,12,{20,44,25,11},
   {{nullptr,48,1.3,Nenhum,MaosLivres},{nullptr,20,1.15,Nenhum,Sacola},{"turista",7,1.,Nenhum,MaosLivres},{"morador",7,1.2,Nenhum,MaosLivres},{"torcedor",5,1.25,Nenhum,MaosLivres},{nullptr,9,0,Celular,MaosLivres},{"banhista",4,1.1,Nenhum,MaosLivres}},
   {f(Palio),f(Uno),celta::tipo,gol::tipo}},
  {"Ilha Porchat",Lazer,.72,.66,34,8,{40,42,12,6},
   {{nullptr,42,1.1,Nenhum,MaosLivres},{"turista",30,.95,Nenhum,MaosLivres},{"turista",16,0,Foto,MaosLivres},{"corredora",12,2.6,Nenhum,MaosLivres}},
   {f(BMW),f(Porsche),f(Civic),f(Corolla)}},
 };
 return fichas[clamp(r,0,totalRegioes-1)];
}
Regiao descobrir(P p){
 string bairro;for(auto &s:districts)if(s.inside(p)){bairro=s.name;break;}
 auto comeca=[&](const char *t){return bairro.rfind(t,0)==0;};
 for(auto &b:porchat::blocos)if((b.centro-p).len()<b.raio)return IlhaPorchat;
 if(comeca("Porto")||bairro=="Alemoa"||bairro=="Outeirinhos"||bairro=="Estuário")return Porto;
 if(comeca("Morro")||bairro=="Monte Serrat")return Morros;
 if(bairro.empty()&&p.x<-1200&&p.y>2200)return SaoVicente;
 if(p.y>3900){
  if(terreno::distanciaMar(p)<150)return Orla;
  for(size_t i=1;i<route.size();i++)if((closest(p,route[i-1],route[i])-p).len()<42)return Orla;
 }
 if(bairro=="Gonzaga")return Gonzaga;
 if(bairro=="Boqueirão"||bairro=="Embaré"||bairro=="Encruzilhada")return Boqueirao;
 if(bairro=="Ponta da Praia"||bairro=="Aparecida")return PontaDaPraia;
 if(bairro=="Centro"||bairro=="Valongo"||bairro=="Paquetá"||bairro=="Vila Nova"||bairro=="Vila Mathias")return Centro;
 return Residencial;
}
// A região só é calculada uma vez a cada quadrado de 32 m.
Regiao regiao(P p){
 static unordered_map<long long,char> lembradas;
 auto k=setores::chave(setores::setor(p.x),setores::setor(p.y));
 auto it=lembradas.find(k);
 if(it==lembradas.end()){if(lembradas.size()>4000)lembradas.clear();it=lembradas.emplace(k,char(descobrir({(setores::setor(p.x)+.5)*32,(setores::setor(p.y)+.5)*32}))).first;}
 return Regiao(it->second);
}
double movimento(Curva c,double hora){
 double u=fmod(hora+24,24.)/3;int i=int(u)%8;double t=u-int(u);
 return curvas[c][i]*(1-t)+curvas[c][(i+1)%8]*t;
}
double horario(const Ficha &f){
 double k=movimento(f.curva,cidade::horaAgora());
 if(cidade::fimDeSemana()&&f.curva==Trabalho)k*=.62;
 return k;
}
double pedestres(P p){
 if(!ligada)return 1;
 auto &f=ficha(regiao(p));return f.gente*horario(f)*(1-.45*cidade::chuvaCaindo());
}
// De madrugada ainda passa carro; a rua nunca fica vazia.
double transito(P p){
 if(!ligada)return 1;
 auto &f=ficha(regiao(p));return f.carros*(.36+.64*horario(f));
}
const int tintas[]={0x1d86ae,0xf7f1e0,0xf1ae26,0x41526b,0x8f4541,0x235954,0xcac7c3,0x282637,gol::tipo,celta::tipo};
int veiculo(P p,mt19937 &g){
 // Caminhões de entrega: muitos no porto, alguns no centro, raros na orla e nos morros.
 static constexpr int entregas[totalRegioes]={5,6,5,4,2,11,26,3,7,1};
 if(ligada&&int(g()%100)<entregas[regiao(p)])return caminhao::base+int(g()%caminhao::total);
 auto &v=ficha(regiao(p)).veiculos;
 if(ligada&&g()%100<45){int t=v[g()%v.size()];if(!frota::eh(t)||frota::ligada)return t;}
 size_t n=g()%(size(tintas)+frota::quantos());
 return n<size(tintas)?tintas[n]:frota::enesimo(int(n-size(tintas)));
}
int motorista(P p,mt19937 &g){
 if(!ligada)return int(g()%3);
 auto &m=ficha(regiao(p)).motoristas;int s=int(g()%100);
 for(int i=0;i<motoristas::totalPerfis;i++)if((s-=m[i])<0)return i;
 return motoristas::Normal;
}
const Tipo &sortear(P p,mt19937 &g){
 auto &t=ficha(regiao(p)).tipos;int soma=0;for(auto &x:t)soma+=x.peso;
 int s=int(g()%soma);for(auto &x:t)if((s-=x.peso)<0)return x;
 return t.front();
}
int aparencia(const Tipo &t,mt19937 &g){
 if(t.traje){int n=trajes::achar(t.traje);if(n>=0)return n;}
 return 1+int(g()%99);
}
}
