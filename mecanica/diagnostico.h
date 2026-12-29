// Medidas do painel F3. Desligado, não consulta o relógio.
namespace diagnostico {
bool ligado=false;
double fisica=0,ia=0,simulacao=0,desenho=0; // ms acumulados desde a última leitura
int quadros=0;
long long comparacoes=0;
struct Medir{
 double *onde;chrono::steady_clock::time_point inicio;
 Medir(double &x):onde(ligado?&x:nullptr){if(onde)inicio=chrono::steady_clock::now();}
 ~Medir(){if(onde)*onde+=chrono::duration<double,milli>(chrono::steady_clock::now()-inicio).count();}
};
}
