// Fase 3: trânsito com motoristas diferentes, gente por região e buzina. Uso: --cidade-viva
struct ContagemViva{double andando=0,carros=0,gente=0,parados=0;int buzinas=0,batidas=0,trancos=0,perto=0;double ms=0;};
ContagemViva rodarCidade(P onde,double inicio,double segundos,unsigned semente){
 ContagemViva r;pos=onde;park=pos;driving=false;elapsed=inicio;people.clear();refreshPeople=elapsed;randomStreet.seed(semente);
 iniciarTransito();viario::proximoLote=elapsed;viario::sorteio.seed(semente);buzina::fila.clear();buzina::ultima=-9;
 campo.definir(pos,2,pos+P{10,0},1,60,16./9);
 array<double,38> antes;antes.fill(-1);set<pair<int,int>> juntos;
 double dt=.02;int n=int(segundos/dt);auto t0=chrono::steady_clock::now();double gasto=0;
 for(int k=0;k<n;k++){
  elapsed+=dt;auto a=chrono::steady_clock::now();
  moveBuses(dt);moverTransito(dt,{pos,pos},true);moverMotos(dt,{pos},true);updatePeople(dt);
  gasto+=chrono::duration<double,milli>(chrono::steady_clock::now()-a).count();
  r.buzinas+=int(buzina::fila.size());buzina::fila.clear();
  assert(traffic.size()<=16&&int(people.size())<=limiteLocal);
  if(k<100)continue;
  r.carros+=traffic.size();r.gente+=people.size();
  for(auto &t:traffic){
   if(t.v>1)r.andando++;
   if(antes[t.id]>=0&&antes[t.id]-t.v>dt*12&&antes[t.id]>1)r.trancos++;
  }
  antes.fill(-1);for(auto &t:traffic)antes[t.id]=t.v;
  if(k%10==0)for(size_t i=0;i<traffic.size();i++)for(size_t j=0;j<i;j++){
   P d=traffic[i].p-traffic[j].p,f=dir(traffic[j].a),g=dir(traffic[i].a);
   if(d.len()>5)continue;
   bool toca=false;for(double x:{-1.5,0.,1.5})toca|=pertoDaLataria(traffic[i].p+g*x,traffic[j].p,traffic[j].a,.45);
   (void)f;if(toca&&juntos.insert({traffic[i].id,traffic[j].id}).second){r.batidas++;for(int q:{traffic[i].id,traffic[j].id}){auto &c=condutores[q];auto &w=viario::ruas[c.via];cerr<<"   toque t "<<k*dt<<" carro "<<q<<" cor "<<hex<<c.cor<<dec<<" em "<<c.p.x<<","<<c.p.y<<" rumo "<<c.f.angle()<<" v "<<c.v<<" motivo "<<c.motivo<<" livre "<<c.ritmo.livre<<" s "<<c.s<<"/"<<viario::comprimento(c.via)<<" via "<<c.via<<" de "<<w.de<<" ate "<<w.ate<<" prox "<<c.proxima<<" lado "<<c.lado<<" entrada "<<c.entrada.len()<<" parado "<<c.parado<<endl;}}
  }
 }
 for(auto &c:condutores)if(c.via>=0&&!c.removido&&c.parado>15)cerr<<"   parado "<<int(c.parado)<<" s, motivo "<<c.motivo<<", em "<<c.p.x<<","<<c.p.y<<endl;
 for(auto &c:condutores)if(c.via>=0&&!c.removido&&c.parado>15&&c.motivo==motoristas::Pessoa)for(auto &w:people){P d=w.p-c.p;double x=d.dot(c.f),y=d.dot(c.f.right());
  if(x>0&&x<14&&abs(y)<4)cerr<<"      id "<<w.id<<" look "<<w.look<<" gesto "<<w.gesto<<" carga "<<w.carga<<" pos "<<w.p.x<<","<<w.p.y<<" recuo "<<w.recuo<<" pessoa x "<<x<<" y "<<y<<" ficar "<<w.ficar<<" sentado "<<w.sentado<<" waiting "<<w.waiting<<" pause "<<w.pause<<" social "<<w.social<<" faixa "<<w.faixa<<" cruzando "<<w.cruzando<<" lider "<<w.lider<<" curioso "<<w.curioso<<" range "<<w.range<<" fallen "<<w.fallen<<" panic "<<w.panic<<" pista "<<rotina::naPista(w.p)<<endl;}
 (void)t0;n-=100;r.andando/=n;r.carros/=n;r.gente/=n;r.ms=gasto/(n+100);return r;
}
// Uma rua reta de verdade, com um carro só, para cada situação.
int prepararRua(double livre){
 people.clear();fleet.clear();vagas.clear();motosRua.clear();traffic.clear();condutores.fill({});viario::proximas.clear();
 viario::proximoLote=refreshPeople=1e9;
 for(size_t i=0;i<viario::ruas.size();i++){
  if(viario::comprimento(int(i))<livre||viario::fechadas[i])continue;
  Condutor c;c.via=int(i);c.s=6;c.perfil=motoristas::Normal;c.cor=0x1d86ae;viario::escolher(c);if(c.proxima<0)continue;
  viario::atualizarPosicao(c);bool ok=true;for(double k=0;k<60&&ok;k+=2)for(double y:{-3.,0.,1.6})ok&=!blocked(c.p+c.f*k+c.f.right()*y,1.);
  if(!ok)continue;
  condutores[0]=c;pos=c.p+c.f*30+c.f.right()*60;park=pos;driving=false;campo.definir(pos,2,c.p,1,60,16./9);return 0;
 }
 assert(!"sem rua reta");return -1;
}
void passar(double segundos,const vector<P> &alvos,function<void()> ver=[]{}){
 for(double t=0;t<segundos;t+=.02){elapsed+=.02;moverTransito(.02,alvos,true);updatePeople(.02);buzina::atualizar();ver();}
}
void testarSituacoes(){
 const P longe{1e6,1e6};elapsed=100;
 // Carro largado na faixa: contorna sem encostar e volta.
 prepararRua(90);auto *c=&condutores[0];P o=c->p+c->f*40;vagas.push_back({o,c->f.angle(),1});
 double maior=0;bool encostou=false;P f0=c->f;
 passar(16,{longe,longe},[&]{maior=max(maior,abs(c->lado));if(c->via>=0&&abs((c->p-o).dot(f0))<4.4&&abs((c->p-o).dot(f0.right()))<1.95)encostou=true;});
 cerr<<"desvio "<<maior<<" m, "<<(encostou?"encostou":"limpo")<<", passou "<<((c->p-o).dot(f0)>6||c->via<0)<<endl;
 assert(maior>1.9&&!encostou&&(c->p-o).dot(f0)>6);
 // Jogador no meio da rua: para, espera e buzina.
 prepararRua(90);c=&condutores[0];P eu=c->p+c->f*30;buzina::fila.clear();buzina::ultima=-9;elapsed=200;pos=eu;int toques=0;
 passar(16,{eu,longe},[&]{toques+=int(buzina::fila.size());buzina::fila.clear();});
 cerr<<"parou a "<<(eu-c->p).len()<<" m e buzinou "<<toques<<endl;assert(c->v<.1&&toques>0&&(eu-c->p).len()>4);
 // Buzina do jogador atrás: quem está na frente acelera.
 prepararRua(90);c=&condutores[0];passar(4,{longe,longe});
 pos=c->p-c->f*9;angle=c->f.angle();buzina::reagir(pos,c->f,true);assert(c->pressa>2.9);
 // Sirene atrás: abre para a direita e reduz.
 prepararRua(110);c=&condutores[0];passar(5,{longe,longe});double antes=c->v;
 pos=c->p-c->f*20;angle=c->f.angle();driving=true;modelo=tatica::tipo;tatica::modo=2;double abriu=0,menor=99;
 passar(2.5,{longe,longe},[&]{abriu=max(abriu,c->lado);menor=min(menor,c->v);});
 cerr<<"sirene: de "<<antes<<" a "<<menor<<" m/s, "<<abriu<<" m para o lado"<<endl;assert(menor<antes*.7);
 driving=false;modelo=0;tatica::modo=0;
 // Pedestre na frente do carro que buzina dá um passo para o lado; na faixa, aperta o passo.
 prepararRua(90);c=&condutores[0];people.assign(2,{});for(auto &w:people){w.f=c->f;w.range=w.behind=20;w.pace=1.2;w.look=5;}
 people[0].p=c->p+c->f*9+c->f.right()*.3;people[1].p=c->p+c->f*12;people[1].cruzando=true;
 buzina::reagir(c->p,c->f,false);assert(people[0].susto>0&&people[1].pressa>2);
 // Chuva: guarda-chuva ou corrida. Depois passa.
 pos={759,4010};park=pos;people.clear();elapsed=120;refreshPeople=0;campo.definir(pos,2,pos+P{10,0},1,60,16./9);populate();
 int grupos=0,rodas=0,sacolas=0,n0=int(people.size());for(auto &w:people){grupos+=w.lider>0;rodas+=w.ficar;sacolas+=w.carga==populacao::Sacola;}
 cidade::chuvaTeste=.9;refreshPeople=1e9;for(int k=0;k<300;k++){elapsed+=.02;updatePeople(.02);}
 int abrigados=0,correndo=0,parados=0;for(auto &w:people){abrigados+=w.carga==populacao::GuardaChuva;correndo+=w.pace>2.5;parados+=w.ficar;}
 cerr<<n0<<" pessoas: "<<grupos<<" acompanhadas, "<<rodas<<" paradas, "<<sacolas<<" com sacola | na chuva "<<abrigados<<" com guarda-chuva, "<<correndo<<" correndo, "<<parados<<" paradas"<<endl;
 assert(grupos+rodas>0&&abrigados+correndo>n0/2&&parados==0);
 cidade::chuvaTeste=-1;elapsed=400-380;for(int k=0;k<200;k++){elapsed+=.02;updatePeople(.02);}
 for(auto &w:people)assert(w.carga!=populacao::GuardaChuva);
 // Bancos da orla.
 int sentados=0;for(unsigned s:{1u,2u,3u}){randomStreet.seed(s);auto it=find_if(orla::quadras.begin(),orla::quadras.end(),[](auto &q){return q.second.bancos.size()>2;});
  pos=it->second.bancos[0].p+P{8,0};park=pos;people.clear();elapsed=120;refreshPeople=1e9;campo.definir(pos,2,pos+P{10,0},1,60,16./9);populate();for(auto &w:people)sentados+=w.sentado;}
 cerr<<sentados<<" sentados em três visitas à orla"<<endl;assert(sentados>0);
 for(auto &w:people)calcadas::fugir(w,{1,0},2);for(auto &w:people)assert(!w.sentado&&!w.ficar);
 // Ninguém surge à vista depois da chegada.
 pos={759,4010};park=pos;people.clear();populate();people.resize(4);int antesIds=rotina::proximoId;for(int k=0;k<20;k++){populate();}
 for(auto &w:people)if(w.id>=antesIds&&!w.lider&&!w.ficar)assert((w.p-pos).len()>=77||!campo.visivel(w.p,1));
 cerr<<"Situações OK"<<endl;
}
void testarCidadeViva(){
 using namespace populacao;
 struct Lugar{const char *nome;P p;int regiao;};
 const Lugar lugares[]={{"Gonzaga",{759,4010},Gonzaga},{"Boqueirão",{1470,4200},Boqueirao},{"Orla",{1129,4388},Orla},{"Ponta da Praia",{3560,6200},PontaDaPraia},
  {"Centro",{1500,450},Centro},{"Porto",{3900,3700},Porto},{"Morro",{183,698},Morros},{"Campo Grande",{85,3028},Residencial}};
 for(auto &l:lugares){int g=regiao(l.p);cerr<<l.nome<<" → "<<ficha(g).nome<<(g==l.regiao?"":"  <<<")<<endl;}
 for(int r=0;r<totalRegioes;r++){for(auto &t:ficha(r).tipos)if(t.traje)assert(trajes::achar(t.traje)>0);int s=0;for(int m:ficha(r).motoristas)s+=m;assert(s==100);}
 for(double h:{3.,8.,12.,18.,22.})cerr<<h<<"h comércio "<<movimento(Comercio,h)<<" praia "<<movimento(Lazer,h)<<" moradia "<<movimento(Moradia,h)<<" porto "<<movimento(Trabalho,h)<<endl;
 // O dia começa às 10h: 120 = meio-dia, 720 = 22h, 1020 = 3h.
 // PARTE=0..3 roda dois lugares, PARTE=4 só as situações. Sem PARTE, roda tudo.
 const char *parte=getenv("PARTE");int k=0;
 for(auto &l:lugares){if(parte&&k++/2!=atoi(parte))continue;for(double t:{120.,1020.}){
  auto r=rodarCidade(l.p,t,60,getenv("SEMENTE")?atoi(getenv("SEMENTE")):5);
  cerr<<l.nome<<(t<200?" 12h":" 3h ")<<" | carros "<<r.carros<<" andando "<<r.andando<<" | gente "<<r.gente<<" | buzinas "<<r.buzinas<<" encostadas "<<r.batidas<<" trancos "<<r.trancos<<" | "<<r.ms<<" ms/passo"<<endl;
 }}
 if(!parte||atoi(parte)==4)testarSituacoes();
 cerr<<"Cidade viva OK"<<endl;
}
// Fotos de perto dos gestos e objetos novos, em .build/fotos: --cidade-viva-fotos
void fotosCidadeViva(){
 using namespace populacao;sessao();celular.fechar();paused=false;reset();driving=false;celular.fechar();
 auto foto=[](const string &nome){
  for(int i=0;i<60;i++){gpu::triangulos=0;world(960,540,0,false,0,0);gpu::enviar();}
  glFinish();vector<unsigned char> px(960*540*4);glReadPixels(0,0,960,540,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
  png_image im{};im.version=PNG_IMAGE_VERSION;im.width=960;im.height=540;im.format=PNG_FORMAT_RGBA;
  assert(png_image_write_to_file(&im,(".build/fotos/"+nome+".png").c_str(),0,px.data(),-960*4,nullptr));
 };
 auto it=find_if(orla::quadras.begin(),orla::quadras.end(),[](auto &q){return q.second.bancos.size()>2;});auto b=it->second.bancos[0];
 P f=dir(b.frente);elapsed=60;refreshPeople=1e9;
 auto gente=[&](vector<array<int,2>> v){people.clear();int k=0;for(auto &x:v){Walker w{};w.f=f*(-1);w.p=pos+dir(angle)*4.5+dir(angle).right()*((k++-(int(v.size())-1)*.5)*1.1);w.f=dir(angle)*(-1);w.look=7+k*9;w.gesto=x[0];w.carga=x[1];w.ficar=x[0]!=0;w.pace=1.2;w.phase=k;w.id=9000+k;people.push_back(w);}};
 pos=b.p+f*9;angle=camAngle=f.angle()+PI;pe.piso=terreno::alturaSolo(pos);
 gente({{Nenhum,Sacola},{Nenhum,GuardaChuva},{Beber,Cafe},{populacao::Celular,MaosLivres},{Conversa,MaosLivres}});foto("gestos");
 for(unsigned s=1;s<9;s++){randomStreet.seed(s);people.clear();refreshPeople=1e9;populate();int n=0;for(auto &w:people)n+=w.sentado;if(n>1)break;}
 for(auto &w:people)if(w.sentado){pos=w.p+w.f*3.4+w.f.right()*.8;angle=camAngle=(w.p-pos).angle()+.32;break;}
 foto("banco");
 // Caminhões e ocupantes, com o sol da manhã.
 pos=along(798,angle)+dir(angle).right()*2.48;camAngle=angle;pe.piso=terreno::alturaSolo(pos);people.clear();fleet.clear();traffic.clear();condutores.fill({});vagas.clear();P g=dir(angle),d=g.right();
 traffic.push_back({pos+g*8-d*3.4,angle+2.4,caminhao::base+1,0,1,true,0,0});traffic.push_back({pos+g*9+d*2.6,angle+.35,caminhao::base+2,0,2,false,0,0});
 traffic.push_back({pos+g*15-d*2.5,angle+PI/2,caminhao::base+3,0,3,false,0,0});foto("caminhoes");
 traffic.clear();traffic.push_back({pos+g*6-d*2.7,angle+2.5,0x1d86ae,0,7,false,0,0});traffic.push_back({pos+g*6+d*2.6,angle+.4,0xf7f1e0,0,14,false,0,0});traffic.push_back({pos+g*11,angle+PI/2,0xf1ae26,0,4,false,0,0});foto("ocupantes");
 // Vendedores na areia mais próxima.
 traffic.clear();int vendem=0;for(unsigned s=1;s<9&&!vendem;s++){randomStreet.seed(s);pos={1129,4440};elapsed=120;people.clear();rotina::venderNaAreia(30,true);vendem=int(people.size());}
 if(!vendem)for(double y=4390;y<4640;y+=15){P q{1129,y};cerr<<y<<" mar "<<terreno::distanciaMar(q)<<" jardim "<<terreno::distanciaJardimAreia(q)<<" areia "<<terreno::areia(q)<<" bloqueado "<<blocked(q,.6)<<" cota "<<terreno::alturaSolo(q)<<endl;}
 cerr<<vendem<<" vendedores"<<endl;assert(vendem);int k=0;
 for(auto &w:people){assert(terreno::areia(w.p));w.ficar=true;w.gesto=Vender;w.carga=k?Carrinho:Isopor;w.p=people[0].p+people[0].f*(k*1.9);w.f=people[0].f.right();k++;}
 pos=people[0].p+people[0].f.right()*5.2+people[0].f*1.2;angle=camAngle=(people[0].p-pos).angle()+.25;pe.piso=terreno::alturaSolo(pos);foto("vendedores");
}
