// Coordenadas em metros da pista do lado da praia, de José Menino à Ponta.
// O eixo de referência acompanha as curvas, sem depender dos limites das quadras.
namespace calcada {
GLuint textura;
constexpr double modulo=4.8;
const vector<P> eixo={
 {-1669,4180},{-1590,4204},{-1510,4198},{-1130,4152},{-878,4118},
 {-765,4095},{-670,4099},{-330,4120},{-63,4134},{20,4151},
 {196,4164},{416,4206},{590,4260},{742,4295},{1141,4430},
 {1212,4446},{1500,4565},{1638,4640},{1760,4686},{1939,4805},
 {2011,4870},{2222,4982},{2511,5218},{2693,5381},{2885,5577},
 {3022,5726},{3144,5864},{3169,5926},{3181,6017},{3221,6179},
 {3273,6393},{3294,6450},{3353,6541},{3411,6591},{3512,6657},
 {3597,6687},{3755,6711},{3831,6705},{3897,6683},{4117,6571},{4635,6248}
};
struct Trecho{P a,f;double inicio,len;};
const vector<Trecho> trechos=[](){
 vector<Trecho> resultado;
 double inicio=0;
 for(size_t i=1;i<eixo.size();i++){
  P d=eixo[i]-eixo[i-1];double l=d.len();
  resultado.push_back({eixo[i-1],d*(1/l),inicio,l});
  inicio+=l;
 }
 return resultado;
}();
P projetar(P p){
 double menor=1e30;P uv;
 for(const auto &t:trechos){
  P d=p-t.a;
  double u=d.dot(t.f),v=d.dot(t.f.right());
  double extra=u-clamp(u,0.,t.len),d2=v*v+extra*extra;
  if(d2<menor){
   menor=d2;
   uv={t.inicio+u,v};
  }
 }
 return uv;
}
bool naOrla(P p){
 if(p.y<4020||p.y>6820||p.x< -1670||p.x>4635)return false;
 P q=projetar(p);
 return q.x>=0&&q.x<=trechos.back().inicio+trechos.back().len&&q.y>=-43&&q.y<=105;
}
void coordenadas(P p){
 P uv=projetar(p);
 glTexCoord2d(uv.x/modulo,uv.y/modulo);
}
void vertice(P p,double z){
 coordenadas(p);v(p,z);
}
}
