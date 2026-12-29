#pragma once
struct Postura{
 double coxa[2]{},joelho[2]{},braco[2]{},cotovelo[2]{},abaixar=0;
};
Postura misturar(double fase,double movimento,double corrida,double agachado,double salto);
