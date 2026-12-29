namespace dev {
bool aberto=false;
string entrada,anterior;
struct Variavel {
 const char *nome;float *valor,minimo,maximo;const char *unidade;
};
Variavel lista[]={
 {"velocidade",&tuning.velocidade,10,350,"km/h"},
 {"aceleracao",&tuning.aceleracao,.1,5,"x torque"},
 {"esterco",&tuning.esterco,1,80,"graus"},
 {"derrapagem",&tuning.derrapagem,.4,6,"x deslizamento traseiro"},
 {"freio",&tuning.freio,0,5,"x"},
 {"mao",&tuning.mao,0,5,"x freio de mao"},
 {"gravidade",&tuning.gravidade,0,30,"m/s²"},
 {"massa",&tuning.massa,500,4500,"kg"},
 {"torque",&tuning.torque,50,2500,"Nm"},
 {"aderencia",&tuning.aderencia,.1,3,"x lateral"},
 {"tracao",&tuning.tracao,.1,3,"x longitudinal"},
 {"frente",&tuning.frente,0,1,"fracao da tracao dianteira"},
 {"resposta",&tuning.resposta,.5,20,"volante/s"},
 {"retorno",&tuning.retorno,.5,25,"volante/s"},
 {"reducao",&tuning.reducao,0,4,"x limite do esterco em velocidade"},
 {"re",&tuning.re,5,120,"km/h"},
 {"suspensao",&tuning.suspensao,.7,5,"Hz"},
 {"amortecimento",&tuning.amortecimento,.05,2,"razao"},
 {"arrasto",&tuning.arrasto,0,1,"1/s"},
 {"rebote",&tuning.rebote,0,1,"restituicao"},
 {"centro",&tuning.centro,0,.48,"m abaixo do centro"},
 {"troca",&tuning.troca,.01,2,"s por marcha"},
 {"soco",&luta::danoSoco,1,100,"dano"},
 {"chute",&luta::danoChute,1,100,"dano"},
 {"alcance",&luta::alcance,.6,1.5,"x alcance dos golpes"}
};
string ajuda="velocidade 180   •   esterco 35   •   freio 1.2   •   gravidade 9.81\n"
 "aceleracao   torque   massa   re   troca   mao   resposta   retorno   reducao\n"
 "derrapagem   aderencia   tracao   frente   suspensao   amortecimento\n"
 "arrasto   rebote   centro   esquiva   ronda   transito   ritmo   visao   estrelas   chuva   aves   papeis   efeitoschuva   populacao   frota   soco   chute   alcance   missao   saldo\n"
 "Digite o nome para consultar limites. Use padrao, drift ou telemetria.";
string resultado=ajuda;
string executar(string texto){
 if(online())return "Console disponível apenas no modo solo.";
 replace(texto.begin(),texto.end(),',','.');
 istringstream in(texto);string nome,valor,extra;in>>nome>>valor;
 if(in>>extra)return "Use nome e valor. Exemplo: velocidade 150";
 if(nome.empty()||nome=="ajuda")return ajuda;
 if(nome=="curvatura")nome="esterco";
 if(nome=="freagem")nome="freio";
 if(nome=="telemetria"){
  ostringstream out;out<<round(speed*3.6)<<" km/h   •   "<<round(dinamica.rpm)<<" rpm   •   marcha "<<dinamica.marcha
   <<"   •   rodas "<<round(dinamica.rodas[0].esterco*180/PI)<<" graus";
  return driving?out.str():"Entre em um carro.";
 }
 auto aplicar=[](){if(ativo&&driving)fisica::ajustar(modelo,tuning);};
 auto renovar=[](){
  for(auto &c:condutores)c.via=-1;
  traffic.clear();viario::primeira=true;viario::proximoLote=0;
 };
 if(nome=="padrao"&&valor.empty()){
  tuning={};calcadas::modoEsquiva=2;ajustes::ronda=1;ajustes::transito=16;ajustes::ritmo=100;ajustes::visao=60;
  luta::danoSoco=30;luta::danoChute=48;luta::alcance=1;
  aplicar();renovar();return "Padrões restaurados.";
 }
 if(nome=="drift"&&valor.empty()){
  tuning.derrapagem=2;tuning.frente=.15f;tuning.esterco=45;tuning.aceleracao=1.3f;
  aplicar();return "Drift ligado. Use padrao para restaurar.";
 }
 float v=0;
 if(!valor.empty()){
  istringstream num(valor);
  if(!(num>>v)||!isfinite(v)||num>>extra)return "Valor numérico inválido.";
 }
 for(auto &op:lista)if(nome==op.nome){
  ostringstream out;
  if(!valor.empty()&&v>=op.minimo&&v<=op.maximo){
   *op.valor=v;if(nome!="soco"&&nome!="chute"&&nome!="alcance")aplicar();
  }else if(!valor.empty())out<<"Fora dos limites. ";
  out<<nome<<" = ";
  if(*op.valor<op.minimo)out<<"perfil do carro";else out<<*op.valor;
  out<<"   ["<<op.minimo<<" a "<<op.maximo<<"] "<<op.unidade;
  return out.str();
 }
 if(nome=="missao"){
  if(!valor.empty()){
   if(v!=floor(v)||v<1||v>6)return "Use um inteiro de 1 a 6. O 6 encerra a história.";
   operacao::missao.atual=int(v)-1;operacao::preparar();
  }
  return "missao = "+to_string(operacao::missao.atual+1)+"   [1 a 6]";
 }
 if(nome=="frota"){
  if(!valor.empty()){
   if(v!=0&&v!=1)return "Use 0 ou 1";
   frota::ligada=int(v);
   for(auto &c:vagas)if(frota::eh(c.tipo)&&!frota::ligada)c.tipo=gol::tipo;
   renovar();
  }
  return "frota = "+to_string(frota::ligada)+"   [0 sem carros novos, 1 com eles]";
 }
 if(nome=="saldo"){
  if(!valor.empty()&&abs(v)<=10000)carteira::saldo=int(round(v*100));
  return "saldo = "+carteira::reais(carteira::saldo);
 }
 if(nome=="estrelas"){
  if(!valor.empty()){
   if(v!=floor(v)||v<0||v>6)return "Use um inteiro de 0 a 6";
   policia::definirEstrelas(int(v));
  }
  return "estrelas = "+to_string(policia::caso.nivel)+"   [0 a 6]";
 }
 if(nome=="chuva"){
  if(!valor.empty()){if(v>1||(v<0&&v!=-1))return "Use de 0 a 1, ou -1 para o ciclo normal.";cidade::chuvaTeste=v;}
  return "chuva = "+(cidade::chuvaTeste<0?string("ciclo normal"):to_string(cidade::chuvaTeste).substr(0,4))+"   [0 a 1, -1 volta ao ciclo]";
 }
 struct Inteiro{const char *nome;int *p,minimo,maximo;};
 Inteiro mundo[]={{"esquiva",&calcadas::modoEsquiva,0,2},{"ronda",&ajustes::ronda,0,1},{"transito",&ajustes::transito,0,16},
  {"ritmo",&ajustes::ritmo,10,200},{"visao",&ajustes::visao,5,80},{"populacao",&populacao::ligada,0,1},
  {"aves",&natureza::aves,0,1},{"papeis",&natureza::papeis,0,1},{"efeitoschuva",&natureza::chuva,0,1}};
 for(auto &op:mundo)if(nome==op.nome){
  if(!valor.empty()){
   if(v!=floor(v)||v<op.minimo||v>op.maximo)return "Use um inteiro de "+to_string(op.minimo)+" a "+to_string(op.maximo);
   *op.p=int(v);if(nome=="transito"||nome=="ronda")renovar();
  }
  if(nome=="esquiva")return "esquiva = "+to_string(*op.p)+"   [0 desligada, 1 só de frente, 2 todas as direções]";
  return nome+" = "+to_string(*op.p)+"   ["+to_string(op.minimo)+" a "+to_string(op.maximo)+"]";
 }
 return "Comando desconhecido. Digite ajuda.";
}
}
