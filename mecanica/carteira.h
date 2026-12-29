// Dinheiro do entregador, em centavos. As salas online usam apenas a pontuação.
namespace operacao {
void aoRetirar(bool convite);
void aoEntregar(bool noPrazo);
void aoPerder(const char *motivo);
void aoDespistar();
bool contaSuspensa();
bool conversar();
}
namespace carteira {
// Valores de partida inspirados em entrevistas com entregadores de Santos:
// cerca de R$ 6 por corrida, quase sem diferença por distância, e R$ 9,50 na dupla.
constexpr int minimaAntes=600,minimaDepois=1000,duplaAntes=950,gorjeta=300,avulsa=1000,diaria=3000,multa=2500,hospital=2000;
constexpr int precoMoto=15000,precoLanche=800,dividaMaxima=15000;
constexpr double diaDoJogo=1440,esperaDevedor=40;
int saldo=0,diarias=0,minima=minimaAntes;
bool moto=false;
double proximaOferta=0;
struct Pedido{
 int valor=0,cobrado=0,paradas=1;
 bool avulso=false,atrasou=false;
 double inicio=0,limite=0,pronto=0;
 P segundo;
} pedido,oferecido;
struct Cartaz{string titulo,texto;double ate=0;} cartaz;
void anunciar(string titulo,string texto,double duracao=5){cartaz={titulo,texto,elapsed+duracao};}
string reais(int c){
 ostringstream out;out<<(c<0?"-":"")<<"R$ "<<abs(c)/100<<","<<setw(2)<<setfill('0')<<abs(c)%100;
 return out.str();
}
// Só depois de 600 metros entram alguns centavos: 10 a cada 100 metros.
int valorCorrida(double distancia){return minima+int(max(0.,distancia-600)/100)*10;}
int valorDupla(double distancia){return minima==minimaAntes?duplaAntes:2*valorCorrida(distancia);}
int cobradoDoCliente(double distancia){return 900+int(round(distancia/100))*100;}
double tempoPara(double distancia){return 45+distancia*.34;}
void iniciarPrazo(double distancia){pedido.inicio=elapsed;pedido.limite=elapsed+tempoPara(distancia);}
double restante(){return pedido.limite-elapsed;}
bool gorjetaPossivel(){return restante()>.35*(pedido.limite-pedido.inicio);}
void debitar(int valor){saldo=max(-dividaMaxima,saldo-valor);}
void reiniciar(){
 saldo=diarias=0;minima=minimaAntes;moto=false;proximaOferta=0;pedido=oferecido={};cartaz={};
}
void receber(){
 bool noPrazo=restante()>=0&&!pedido.atrasou,extra=noPrazo&&!pedido.avulso&&gorjetaPossivel();
 int valor=pedido.valor;
 saldo+=valor+(extra?gorjeta:0);
 tell("Entrega concluída • +"+reais(valor)+(extra?" • Gorjeta +"+reais(gorjeta):noPrazo?"":" • Atrasada"));
 proximaOferta=saldo<0?elapsed+esperaDevedor:0;
 pedido={};
 operacao::aoEntregar(noPrazo);
}
void atualizar(){
 if(online())return;
 // Aluguel, comida, internet e manutenção vencem a cada 24 horas do relógio do jogo.
 while(int(elapsed/diaDoJogo)>diarias){
  diarias++;debitar(diaria);
  anunciar("ALUGUEL, COMIDA E BICICLETA","-"+reais(diaria)+(saldo<0?" • Você está devendo":" • Saldo "+reais(saldo)));
 }
}
bool lanchar(){
 if(myHP>=100){tell("Você não está com fome");return false;}
 if(saldo<precoLanche){tell("Lanche custa "+reais(precoLanche)+" • Saldo insuficiente");return false;}
 debitar(precoLanche);myHP=min(100,myHP+50);tell("Lanche • Vida +50");return true;
}
}
