// Percurso, embarque e desembarque do VLT, da prévia em vlt/teste.h, e obstáculos sobre a via.
#define conferir(x) do{if(!(x)){cerr<<"VLT: "<<#x<<" linha "<<__LINE__<<endl;return 1;}}while(0)
int obstaculosVLT(){
 map<string,int> total;
 auto ver=[&](P q,double r,const string &onde,string &antes){
  string o;
  if(abrigos::colisao(q,r))o+=" abrigo";
  if(marcos::colisao(q,r))o+=" lugar";
  if(cine::colisao(q,r)||jardim::colisao(q,r)||orla::colisao(q,r)||museu_pesca::colisao(q,r)||quebra_mar::colisao(q,r)||bandeiras::colisao(q,r)||mapa::colisao(q,r))o+=" cenario";
  if(canalCollision(q,r))o+=" canal";
  if(muretas::colisao(q,r))o+=" mureta";
  for(int i=int(floor(q.x/64))-1;i<=int(floor(q.x/64))+1;i++)for(int j=int(floor(q.y/64))-1;j<=int(floor(q.y/64))+1;j++){
   auto &c=edificacoes::setor(i,j);
   for(auto &s:c.houses){bool d=s.inside(q);P a=s.pts.back();for(P b:s.pts){if((closest(q,a,b)-q).len()<r)d=true;a=b;}if(d){o+=" predio";break;}}
   for(auto &t:c.trees)if((t.pts[0]-q).len()<r+.35){o+=" arvore";break;}
   for(auto &t:c.lamps)if((t.pts[0]-q).len()<r+.15){o+=" poste";break;}
  }
  if(o!=antes&&!o.empty()){cerr<<onde<<" "<<int(q.x)<<" "<<int(q.y)<<o<<endl;total[o]++;}
  antes=o;
 };
 for(int j=0;j<5;j++){
  string antes;auto &l=vlt::vias[j];
  for(double s=0;s<l.length();s+=1)ver(l.sample(s),1.45,"via"+to_string(j),antes);
  double pior=0,alto=0;P onde;
  for(double s=0;s+6<l.length();s+=3){double g=abs(vlt::piso(l.sample(s+6))-vlt::piso(l.sample(s)))/6;alto=max(alto,relevo::altura(l.sample(s)));if(g>pior){pior=g;onde=l.sample(s);}}
  cerr<<"via"<<j<<" rampa "<<pior<<" em "<<int(onde.x)<<" "<<int(onde.y)<<" altura "<<alto<<" comprimento "<<int(l.length())<<endl;
 }
 for(auto e:vlt::estacoes)for(int lado:{1,-1}){if(lado<0&&vlt::viaDaEstacao(e)!=4)continue;e.lado=lado;string antes;P f=vlt::rumo(e);P c=vlt::plataforma(e);for(double x=-18;x<=18;x+=1)ver(c+f*x,1.6,"estacao "+to_string(lado)+" "+e.nome,antes);}
 for(auto &[k,n]:total)cerr<<"TOTAL"<<k<<" "<<n<<endl;
 return 0;
}
int testarVLT(){
 driving=pedalando=false;fotoComGente=false;
 vlt::iniciar();
 for(int id:{0,16}){
  auto &t=vlt::trens[id];P anterior;
  for(int k=0;k<=24000;k++){
   t.mover(k*.1);
   if(k)conferir((t.p-anterior).len()<2.8);
   anterior=t.p;
  }
 }
 for(int id:{0,16}){
  auto &t=vlt::trens[id];
  for(auto a:vlt::linhas[t.linha].paradas){
   elapsed=a.t-t.fase+1+(t.linha?2400:1920);vlt::atualizar();
   conferir((t.p-vlt::estacoes[a.id].centro).len()<12);pos=t.p+t.f.right()*2.9;usarTransporte();conferir(vlt::viajando());
   usarTransporte();conferir(!vlt::viajando());
   limparMovimento();
   if(a.id==11||a.id==17||a.id==21){
    elapsed=10;pos=t.p+t.f*26+t.f.right()*(a.id==11?8.:0.);angle=camAngle=(t.p-pos).angle();
    world(W,H,0,true,5,.12);capture(W,H,"/tmp/vlt"+to_string(a.id)+".png");
   }
  }
 }
 elapsed=1;vlt::visitar();usarTransporte();conferir(vlt::viajando());elapsed=20;vlt::atualizar();usarTransporte();conferir(pediuParada);elapsed=99;vlt::atualizar();vlt::viajar();conferir(!vlt::viajando());
 cerr<<"VLT ok"<<endl;return 0;
}
#undef conferir
