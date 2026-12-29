// Lojas com o tipo de comércio de cada endereço. As posições vêm de dados_reais.py.
// Cada linha de dados/comercio.txt traz o meio da vitrine, sobre a parede, e o tipo.
// As lojas de um tipo recebem os nomes dele em rodízio, e vizinhas não se repetem.
namespace comercio {
struct Loja{P p;int placa;};
map<pair<int,int>,vector<Loja>> quadras;
constexpr double meia=1.7,altura=3;
pair<int,int> quadra(P p){return {int(floor(p.x/64)),int(floor(p.y/64))};}
void carregar(){
 fachadas::carregarPlacas();
 ifstream in("dados/comercio.txt");Loja l;int tipo;vector<int> vez(fachadas::tipos.size());
 while(in>>l.p.x>>l.p.y>>tipo){
  if(tipo<0||tipo>=int(vez.size())||!fachadas::tipos[tipo].quantas)continue;
  auto &t=fachadas::tipos[tipo];l.placa=t.primeira+vez[tipo]++%t.quantas;
  quadras[quadra(l.p)].push_back(l);
 }
}
// Lojas na parede entre a e b, com a distância do meio da vitrine até a.
vector<pair<double,int>> naParede(P a,P b){
 vector<pair<double,int>> saida;P ab=b-a;double l=ab.len();if(quadras.empty()||l<2*meia)return saida;
 auto [i0,j0]=quadra({min(a.x,b.x)-.2,min(a.y,b.y)-.2});auto [i1,j1]=quadra({max(a.x,b.x)+.2,max(a.y,b.y)+.2});
 P f=ab*(1/l);
 for(int i=i0;i<=i1;i++)for(int j=j0;j<=j1;j++){
  auto it=quadras.find({i,j});if(it==quadras.end())continue;
  for(auto &q:it->second){
   P d=q.p-a;double x=d.dot(f);
   if(abs(d.dot(f.right()))<.06&&x>meia-.05&&x<l-meia+.05)saida.push_back({x,q.placa});
  }
 }
 return saida;
}
struct Vitrine{P a,b,n;double z,luz;int placa,tom;};
void juntar(const Shape &s,P centro,double base,int tom,vector<Vitrine> &lista){
 if(s.h<3.5)return;
 P a=s.pts.back();
 for(P b:s.pts){
  double l=max(.001,(b-a).len());P f=(b-a)*(1/l),n=f.right();if(n.dot(a-centro)<0)n=n*(-1);
  for(auto [x,placa]:naParede(a,b))lista.push_back({a+f*(x-meia),a+f*(x+meia),n,base,.85-.17*n.x-.17*n.y,placa,tom+placa});
  a=b;
 }
}
void desenhar(const vector<Vitrine> &lista){
 if(lista.empty())return;
 glEnable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,fachadas::loja);glBegin(GL_QUADS);
 for(auto &q:lista){
  constexpr double vidro[]={0,.5,.75}; // O quadro da porta de aço fechada fica de fora.
  double u=vidro[q.tom%3];P A=q.a+q.n*.08,B=q.b+q.n*.08;
  color(0xffffff,min(1.15,q.luz*1.12));
  glTexCoord2d(u,0);v(A,q.z);glTexCoord2d(u+.25,0);v(B,q.z);glTexCoord2d(u+.25,1);v(B,q.z+altura);glTexCoord2d(u,1);v(A,q.z+altura);
 }
 glEnd();
 // O letreiro ocupa a testa da marquise.
 glBindTexture(GL_TEXTURE_2D,fachadas::letreiros);glBegin(GL_QUADS);
 for(auto &q:lista){
  P e=q.a+q.n*.92,f=q.b+q.n*.92;if((f-e).right().dot(q.n)<0)swap(e,f);
  color(0xffffff,min(1.1,q.luz*1.1));
  fachadas::coordPlaca(q.placa,0,0);v(e,q.z+2.70);fachadas::coordPlaca(q.placa,1,0);v(f,q.z+2.70);
  fachadas::coordPlaca(q.placa,1,1);v(f,q.z+3.36);fachadas::coordPlaca(q.placa,0,1);v(e,q.z+3.36);
 }
 glEnd();glDisable(GL_TEXTURE_2D);
 constexpr int toldos[]={0x2f6660,0x984a33,0x344965,0x92552b,0x646154,0x445451,0xb9893b,0xd8d0c0};
 for(auto &q:lista){
  P A=q.a+q.n*.08,B=q.b+q.n*.08,C=B+q.n*.8,D=A+q.n*.8;int cor=toldos[q.tom%8];
  color(cor,q.luz);quad(D,C,q.z+2.7,q.z+3.12);
  quad(A,D,q.z+2.7,q.z+3.17);quad(B,C,q.z+2.7,q.z+3.17);
  glBegin(GL_QUADS);v(A,q.z+3.22);v(B,q.z+3.22);v(C,q.z+3.12);v(D,q.z+3.12);
  color(cor,q.luz*.55);v(A,q.z+2.72);v(B,q.z+2.72);v(C,q.z+2.70);v(D,q.z+2.70);glEnd();
 }
}
void quadraInteira(const Cell &cell){
 vector<Vitrine> lista;
 for(auto &s:cell.houses){
  if(s.pts.size()<3||construcoes::tipoAna(s.name)>=0||estuario::eh(s))continue;
  P centro;double base=-1e9;
  for(P p:s.pts){centro=centro+p;base=max(base,relevo::altura(p));}
  centro=centro*(1./s.pts.size());base=max(base,relevo::altura(centro));
  juntar(s,centro,base,abs(int(centro.x*13+centro.y*71)),lista);
 }
 desenhar(lista);
}
}
