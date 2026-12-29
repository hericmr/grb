// Posição e medidas da Ponte Pênsil. O eixo segue o OpenStreetMap, de Praia Grande
// para São Vicente. A malha vem de gerar_ponte.py, que usa as mesmas medidas.
namespace ponte_pensil {
constexpr P inicio{-4935.904,5032.467};   // entre as torres de Praia Grande
constexpr double vaoLivre=186.584,meiaPista=3.46;
const P eixo=dir(atan2(-188.69,18.39)),lado=eixo.right();
P local(P p){P d=p-inicio;return {d.dot(eixo),d.dot(lado)};}
P mundo(double s,double l){return inicio+eixo*s+lado*l;}
// Sem a malha, como num pacote web antigo, o jogo mantém a rua que havia no lugar.
bool existe(){static const bool ha=ifstream("dados/ponte-pensil.bin").good();return ha;}
bool perto(P p,double r){if(!existe())return false;P d=p-mundo(vaoLivre*.5,0);return abs(d.x)<r&&abs(d.y)<r;}
// Trecho em que a água passa por baixo.
constexpr double vaoIni=2,vaoFim=184.4,meioCorte=12;
bool vao(P p){
 if(!perto(p,110))return false;
 P q=local(p);return q.x>vaoIni&&q.x<vaoFim&&abs(q.y)<meioCorte;
}
bool sobre(P p){
 if(!perto(p,110))return false;
 P q=local(p);return q.x>.6&&q.x<vaoLivre-.6&&abs(q.y)<=meiaPista+.3;
}
bool semArvore(P p){
 if(!perto(p,150))return false;
 P q=local(p);return q.x>-34&&q.x<vaoLivre+34&&abs(q.y)<18;
}
double cota(P p); // Altura absoluta da pista. Definida em ponte_pensil.h.
// Calçadas de madeira, uma de cada lado da pista.
vector<pair<P,P>> passeios(){
 vector<pair<P,P>> r;if(!existe())return r;
 for(int j:{-1,1})for(double s=4;s<vaoLivre-8;s+=12)
  r.push_back({mundo(s,j*2.75),mundo(min(s+12,vaoLivre-4),j*2.75)});
 return r;
}
bool colisao(P p,double r){
 if(!perto(p,150))return false;
 P q=local(p);double y=abs(q.y);
 auto caixa=[&](double s,double l,double ms,double ml){
  double dx=max(0.,abs(q.x-s)-ms),dy=max(0.,abs(y-l)-ml);return dx*dx+dy*dy<r*r;
 };
 // Bases das torres, blocos de ancoragem e treliças que servem de guarda-corpo.
 for(double s:{0.,vaoLivre})if(caixa(s,3.55,1.45,1.42))return true;
 for(double s:{-27.4,vaoLivre+27.4})if(caixa(s,3.12,2.5,1.18))return true;
 if(caixa(vaoLivre*.5,3.62,vaoLivre*.5-1.,.08))return true;
 // Muro do cais nas duas cabeceiras.
 static const vector<P> muros[]={
  {{-14.3,-16.8},{-9.9,-16.9},{-5.2,-15.2},{-2.3,-13.1},{-.6,-9.8},{-.3,-6.3},{3.7,-6.1}},
  {{-14.8,15},{-9.2,14.4},{-4.7,12.5},{-.6,9.4},{-.5,6.1},{2.4,6.1}},
  {{182.6,-5.6},{187.2,-6.3}},{{182.2,5.4},{187.4,6}}};
 for(auto &m:muros)for(size_t i=1;i<m.size();i++)if((closest(q,m[i-1],m[i])-q).len()<r+.18)return true;
 return false;
}
}
