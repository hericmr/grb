// Partida solo em uma linha de texto. O segundo campo é a versão do formato.
namespace partida {
constexpr int versao=1;
bool permitida(){
 return !online()&&myHP&&!policia::caso.nivel&&!emCena()&&!interior&&!operacao::abordagem.fase&&aBordo<0&&!porta.tempo&&elapsed>2
  &&pe.agua<.05&&!leito(pos); // Na água fica valendo o último ponto salvo em terra.
}
string exportar(){
 if(!permitida())return "";
 ostringstream out;out<<fixed<<setprecision(3)<<"GRB "<<versao<<" "<<entregas<<" "<<carteira::saldo<<" "<<carteira::diarias<<" "
  <<carteira::minima<<" "<<carteira::moto<<" "<<operacao::missao.atual<<" "<<elapsed<<" "<<pos.x<<" "<<pos.y<<" "<<angle<<" "<<myHP;
 return out.str();
}
// Chame depois de iniciar uma partida nova. Dados inválidos não alteram nada.
bool restaurar(const string &texto){
 istringstream in(texto);string marca,sobra;int v,feitas,saldo,dias,taxa,moto,missao,vida;double tempo,rumo;P q;
 if(!(in>>marca>>v>>feitas>>saldo>>dias>>taxa>>moto>>missao>>tempo>>q.x>>q.y>>rumo>>vida)||in>>sobra)return false;
 if(marca!="GRB"||v!=versao||feitas<0||feitas>1000000||abs(saldo)>100000000||dias<0||(taxa!=carteira::minimaAntes&&taxa!=carteira::minimaDepois)||(moto!=0&&moto!=1)
  ||missao<0||missao>operacao::Livre||!isfinite(tempo)||tempo<0||tempo>1e8||!isfinite(rumo)||abs(rumo)>1e6||vida<1||vida>100
  ||!isfinite(q.x)||!isfinite(q.y)||dias>int(tempo/carteira::diaDoJogo))return false;
 entregas=feitas;elapsed=tempo;until=0;
 carteira::reiniciar();carteira::saldo=saldo;carteira::diarias=dias;carteira::minima=taxa;carteira::moto=moto;
 iniciarEntregador();
 operacao::reiniciar();operacao::missao.atual=missao;operacao::preparar();
 myHP=vida;
 // Quem salvou a pé, junto a uma parede, precisa de espaço para a bicicleta ali perto.
 P f=dir(rumo),perto=q;bool livre=false;
 for(double raio:{0.,1.,2.,3.5,5.,7.})for(int i=0;i<(raio?12:1)&&!livre;i++){
  perto=q+dir(rumo+i*PI/6)*raio;
  livre=perto.x>terreno::minX+4&&perto.x<terreno::maxX-4&&perto.y>terreno::minY+4&&perto.y<terreno::maxY-4
   &&!blocked(perto,.6)&&!blocked(perto+f*.7,.42)&&!blocked(perto-f*.6,.42);
 }
 q=perto;
 if(livre&&temBicicleta){
  pos=bicicleta.p=q;angle=camAngle=rumo;bicicleta.f=dir(rumo);
  iniciarTransito();people.clear();refreshPeople=0;
 }
 locate();return true;
}
}
