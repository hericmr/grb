// Ilha Urubuqueçaba, digitalizada por drone por Emilio Cid (CC BY 4.0) e
// reduzida por gerar_ilha.py. A posição segue o contorno do OpenStreetMap.
namespace urubuquecaba {
constexpr P centro{-1246,4784};
const P eixo=dir(-.74);
// Costão raso em volta, no contorno do mapa.
const vector<P> costao{{-1357.5,4839.6},{-1347.6,4848.7},{-1340.5,4862.3},{-1336.9,4864.5},{-1316.4,4867.2},{-1309.6,4874.8},{-1289.4,4876.8},{-1285.5,4882.5},{-1283.3,4893.9},{-1271.8,4895.2},{-1254.9,4890.0},{-1245.4,4884.4},{-1242.4,4877.2},{-1243.4,4872.2},{-1250.6,4863.3},{-1238.4,4866.9},{-1234.9,4862.3},{-1235.0,4851.3},{-1230.7,4846.3},{-1231.1,4837.2},{-1227.8,4827.8},{-1232.3,4825.2},{-1227.1,4817.2},{-1194.1,4784.8},{-1171.0,4777.0},{-1157.9,4768.8},{-1142.1,4753.1},{-1138.8,4742.9},{-1145.3,4738.4},{-1144.6,4731.6},{-1134.9,4702.4},{-1134.7,4691.4},{-1138.9,4682.8},{-1164.3,4673.8},{-1191.6,4674.9},{-1231.8,4687.9},{-1255.3,4704.4},{-1300.3,4747.5},{-1312.9,4752.9},{-1322.9,4760.8},{-1329.8,4771.2},{-1328.4,4795.5},{-1336.6,4816.1},{-1350.1,4824.2},{-1356.4,4833.7}};
// A mata é fechada, o costão é íngreme e o acesso à ilha é restrito. Dá para nadar em volta.
bool colisao(P p,double r){
 P d=p-centro;if(abs(d.x)>140||abs(d.y)>140)return false;
 static const Shape margem{0,costao,""};if(margem.inside(p))return true;
 return hypot(d.dot(eixo)/(112+r),d.dot(eixo.right())/(56+r))<1;
}
void malha(double d){
 // Um pacote web antigo, sem dados/ilha.bin, abre normalmente, só que sem a ilha.
 static const bool existe=ifstream("dados/ilha.bin").good();if(!existe)return;
 static tatica::Malha<2> ilha("ilha");static GLuint rocha=0;
 if(!rocha){rocha=glGenLists(1);glNewList(rocha,GL_COMPILE);color(0x74685a);glBegin(GL_TRIANGLES);quebra_mar::triangular(costao,[](P p){v(p,.05);});glEnd();
  P a=costao.back();for(P b:costao){color(0x5b5146);quad(a,b,-.6,.05);a=b;}glEndList();}
 // A malha foi feita para a água a 0,25 m do zero. Ela acompanha o nível do mar.
 glPushMatrix();glTranslated(0,0,terreno::cotaMar+.25);glCallList(rocha);
 glTranslated(centro.x,centro.y,0);glCallList(ilha.partes[d>330].lista);glPopMatrix();
}
// Perto, usa a cena comum. Longe, entra no segundo plano, junto com as serras.
constexpr double troca=440;
void fundo(P olho){double d=(olho-centro).len();if(d>troca&&d<5200)malha(d);}
void desenhar(P olho){
 double d=(olho-centro).len();if(usarPng||d>troca||!campo.visivel(centro,125,20))return;
 glDisable(GL_FOG);malha(d);glEnable(GL_FOG);
}
}
