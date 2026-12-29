#pragma once

namespace gol {
constexpr int tipo = 0x474f4c;
}

namespace celta {
constexpr int tipo = 0x43454c;
}

// Carro da guarda municipal: a carroceria comum, com faixa azul e giroflex.
namespace guarda {
constexpr int tipo = 0x474d53;
}

// Flota de modelos importados. Créditos y licencias en FROTA.md.
namespace frota {
constexpr int base = 0x465200, total = 9;
enum Modelo { Uno, Civic, Corolla, Hilux, Kombi, BMW, Porsche, Palio, Camaro };
struct Ficha { const char *nome, *arquivo; bool textura; const char *aviso; double bitola; };
constexpr Ficha fichas[total] = {
 {"Uno", "uno", true, "Uno: leve e simples", 0.84},
 {"Civic", "civic", true, "Civic: firme e preciso", 0.83},
 {"Corolla", "corolla", true, "Corolla: estável e macio", 0.83},
 {"Hilux", "hilux", true, "Hilux: pesada e forte", 0.78},
 {"Kombi", "bus", true, "Kombi: lenta, alta e balançando", 0.84},
 {"BMW E30", "bmw", false, "BMW E30: tração traseira, solta fácil", 0.75},
 {"Porsche 911", "porsche", false, "Porsche 911: arranca forte, muito freio", 0.84},
 {"Palio", "palio", false, "Palio: compacto e obediente", 0.8},
 {"Camaro", "camaro", false, "Camaro: potência bruta, traseira solta", 0.82}
};
inline int ligada = 1;
constexpr bool eh(int tipo) { return tipo >= base && tipo < base + total; }
inline int quantos() { return ligada ? total : 0; }
inline int enesimo(int n) { return base + n; }
}
// Caminhão leve de entrega, feito para o jogo. Tem o comprimento dos carros, para caber nas mesmas distâncias do trânsito.
namespace caminhao {
constexpr int base = 0x434d00, total = 4;
constexpr bool eh(int tipo) { return tipo >= base && tipo < base + total; }
}
