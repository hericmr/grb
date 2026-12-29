# GRB: Grande Roubo na Baixada

Jogo de mundo aberto em Santos e São Vicente. Você é Nathan, entregador de bicicleta, durante a Operação Verão. Roda no Linux e no navegador.

O motor é próprio, em C++17. A mesma base gera o jogo nativo (SDL2 e OpenGL) e o jogo web (WebAssembly e WebGL 2). O mapa vem do OpenStreetMap.

**Jogar agora:** https://hericmr.github.io/gta-santos/ (a versão publicada pode estar atrás deste código)

## Rodar no Linux

No Debian ou Ubuntu, instale o que falta:

```bash
sudo apt install build-essential cmake pkg-config libsdl2-dev libgl-dev libglu1-mesa-dev libegl-dev libgles-dev libcairo2-dev libjpeg-dev libpng-dev libxi-dev libx11-dev
```

Compile e abra:

```bash
make -j4 jogar
```

A primeira compilação leva alguns minutos, porque inclui a biblioteca de física. As seguintes são mais rápidas. O executável `santos` precisa ficar ao lado da pasta `dados`.

## Rodar no navegador

Instale o [Emscripten](https://emscripten.org/docs/getting_started/downloads.html) (testado com a versão 7.0.5), o CMake e o Ninja, com `em++` e `emcmake` no PATH. Depois:

```bash
make servir
```

Abra http://127.0.0.1:8080/. `make pages` gera `dist/GRB-web.zip`, o site para hospedagem estática. O pacote sai sem o editor de mapa; com `python3 web/arquivos.py --com-editor` ele entra.

Para editar o mapa no seu computador, rode `python3 web/editor.py` depois de `make webgl`.

## Onde fica cada coisa

| Caminho | O que tem |
|---|---|
| `main.cpp` | Janela, laço principal, desenho da cena e testes do jogo nativo |
| `*.h` na raiz | Cidade: ruas, prédios, água, morros, monumentos, árvores |
| `mecanica/` | Regras do jogo: carros, pedestres, polícia, missões, clima, celular |
| `wasm/` | Camada gráfica do navegador e os testes `santos-gles` |
| `web/` | Página, controles, salas online, editor de mapa e testes de navegador |
| `dados/` | Malhas, texturas, sons e mapa, já prontos para usar |
| `marcos_3d/` | Descrição dos monumentos e lugares, em JSON |
| `*.py` na raiz | Programas que geram os arquivos de `dados/` e `marcos_3d/` |
| `deps/` | Jolt Physics e ozz-animation, licença MIT |

Detalhes de cada sistema estão em [LEIA-ME.md](LEIA-ME.md). Para modelar um lugar, veja [PIPELINE_3D.md](PIPELINE_3D.md).

## Participar

Leia [CONTRIBUTING.md](CONTRIBUTING.md). A regra principal: nenhuma mudança pode deixar o jogo mais lento.

## Licença e créditos

- **Código:** [MIT](LICENSE).
- **Arte do projeto** (imagens, texturas, modelos e vozes feitos para o jogo): [CC BY 4.0](LICENSE-ARTE). Credite "GRB, hericmr e colaboradores".
- **Material de terceiros:** cada item mantém a própria licença, listada em [CREDITOS.md](CREDITOS.md). O mapa segue a ODbL 1.0, e o modelo do Gol só permite uso não comercial. Para uso comercial, troque esse carro.
