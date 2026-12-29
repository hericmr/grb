# GRB: manual dos sistemas

Para compilar e contribuir, comece pelo [README.md](README.md). Este arquivo descreve cada sistema em detalhe. Alguns trechos citam pastas de originais (`referencias/`, `versoes/`, `vlt/`) que não vêm no repositório.

Santos3D é o nome técnico do projeto e da pasta. O jogo se chama GRB.

## Versão 20

### Partida salva

O modo solo guarda uma partida por vez. Ela é gravada ao concluir uma entrega, ao mudar o saldo ou a missão e a cada 30 segundos fora de perseguições. No navegador, também ao trocar de aba ou sair da página. O menu mostra **Continuar** quando há uma partida salva, e **Novo jogo** pede confirmação antes de apagá-la. O pedido em andamento não é guardado. Na web os dados ficam no navegador usado; no Linux, em `partida.txt` na pasta de preferências do jogo.

### Dinheiro

Os valores ficam em `mecanica/carteira.h` e partem de relatos de entregadores de Santos.

| Regra | Valor |
|---|---:|
| Entrega de até 600 m | R$ 6,00, mais R$ 0,10 a cada 100 m adicionais |
| Duas entregas agrupadas | R$ 9,50 no total |
| Gorjeta por chegar cedo | R$ 3,00 |
| Aluguel, comida e bicicleta | R$ 30,00 a cada 24 minutos de jogo |
| Prisão / hospital | R$ 25,00 / R$ 20,00, e o pedido é perdido |
| Lanche no MacLixo, +50 de vida | R$ 8,00 |
| Moto elétrica própria | R$ 150,00 |

O celular mostra quanto o cliente pagou e quanto fica com o entregador. Em parte das retiradas o pedido ainda não está pronto, e a espera não é paga. A dívida para em R$ 150,00, e quem deve espera mais por pedidos. Despistar a polícia não recupera mais a vida.

### Missões e abordagens

São cinco missões em sequência: Primeiro dia; Mocambinho, o Filme; Documento; Conta bloqueada; e Breque, com o ato na Praça da Independência. Uma falha reinicia só a missão atual. Depois do breque, a entrega mínima passa a R$ 10,00 e a dupla paga o dobro.

A partir da quarta missão, exceto durante o breque, uma viatura próxima pode abordar o entregador mesmo sem crime, com intervalo mínimo de cinco minutos. A chance é maior na orla e à noite. Parar leva cerca de 15 segundos, fugir gera uma estrela e estar com um veículo roubado leva à prisão.

Use `make .build/santos-gles` e depois `EGL_PLATFORM=surfaceless .build/santos-gles --operacao` para jogar todas essas regras sem janela. Para testar um trecho na web, abra o console do navegador e execute `jogo.cwrap('comandoDev','string',['string'])('missao 5')`. O comando `saldo 100` muda o dinheiro.

### Cópia de segurança

`versoes/v17-codigo-fonte.zip` guarda os arquivos alterados nesta versão como estavam na v.17.

## Editor de mapa

No computador, rode `python3 web/editor.py` na pasta do jogo. O navegador abre no editor, e **Salvar no jogo** grava em `dados/mapa-ajustes.txt`. Também dá para abrir pelo menu **Editor de mapa** do jogo publicado. Ele mostra o mapa real visto de cima e grava os ajustes neste navegador a cada mudança.

| Ferramenta | O que faz |
|---|---|
| Monumentos | Mostra onde fica cada monumento e guarda versões dele |
| Trocar piso | Muda o trecho tocado, como grama que devia ser concreto |
| Desenhar piso | Cria uma área com os cantos que você marcar |
| Posto da PM | Coloca viatura, dois policiais, cavaletes e cones alinhados com a rua |
| Viatura, Policial, Cavalete, Cone, Tenda, Carro | Coloca um item por toque |
| Árvore, Prédio, Apagar | Planta, muda a altura, apaga prédio, árvore ou poste |
| Anotação | Recado no mapa. O jogo ignora |

**Testar no jogo** abre uma partida no centro do mapa, com os ajustes, sem mexer na partida salva. Para todos verem, use **Baixar** e troque o arquivo `dados/mapa-ajustes.txt`. O jogo nativo lê o mesmo arquivo. Viatura e policial do editor abordam e testemunham crimes como uma ronda.

### Monumentos e versões

**Monumentos** lista os 27 modelos com versões e mais 7 lugares em que só dá para ver a localização. **Nova versão** copia a que está aberta. Na versão, arraste para mudar de lugar, use a bolinha amarela para girar e ajuste tamanho, modelo e peças (bloco, coluna, telhados, pirâmide, esfera, porta e janela). O original nunca muda. Só a versão marcada com **no jogo** aparece na partida.

**Comparar no jogo** abre uma partida em frente ao monumento, com um botão para cada versão. As teclas `,` e `.` também trocam. Com as duas abas abertas, o que muda no editor aparece no jogo. As versões ficam no mesmo `dados/mapa-ajustes.txt`, nas linhas `versao`, `obs` e `peca`.

Para um modelo refeito por inteiro, crie `marcos_3d/versoes/<slug_asset>/<nome>.json` com `titulo`, `pecas` e `colisao`, no formato do `PIPELINE_3D.md`, e rode `make santos webgl`. Ele aparece no campo **Modelo**. O jogo desenha as versões em `marcos_versoes.h`. Testes: `./santos --teste-monumentos` e `python3 web/teste-monumentos.py`.

A leitura fica em `mapa_ajustes.h`, o desenho em `mecanica/mapa_editado.h`. Testes: `./santos --teste-mapa` e `python3 web/teste-editor.py`. `./santos --cintilacao` e `./santos --varredura` procuram superfícies que piscam.

## Cidade, clima e visitas

A partida começa sábado às 10h. O valor fica em `cidade::inicioRelogio`, usado pelo céu, pelo sol e pelos painéis nativo e web. Cada segundo de jogo avança um minuto. O relógio mostra o dia da semana. Na areia, sábado e domingo têm mais grupos de banhistas e guarda-sóis. Chuva forte e noite esvaziam a praia.

A iluminação muda ao amanhecer e ao anoitecer. À noite, parte das janelas e vitrines acende, os veículos ligam os faróis e os postes iluminam uma área maior. Os faróis também acendem na chuva forte. A primeira chuva começa depois de 6 minutos e 20 segundos de simulação. O asfalto continua molhado durante parte da neblina. O ciclo meteorológico se repete em 15 minutos.

O céu acompanha o relógio e o clima. Duas camadas de nuvens se movem com o vento e filtram a luz do sol, da Lua e das estrelas. O renderizador usa a imagem panorâmica antiga se o dispositivo não conseguir compilar o céu dinâmico. Para gerar oito vistas da praia, execute `SDL_VIDEODRIVER=offscreen ./santos --foto-ceu`. As imagens ficam em `/tmp/ceu-*.png`.

O sol percorre o céu conforme o relógio. As sombras de árvores, postes e prédios são projetadas sobre a parte plana da cidade. Em veículos e pessoas, o desenho da sombra é simplificado. Desde a v.22, `mecanica/penumbra.h` desenha as silhuetas em um mapa visto de cima e desfoca as bordas antes de aplicá-las no chão. A chuva e a neblina reduzem a incidência de luz direta.

No modo solo, aproxime-se a pé e desarmado do balcão do MacLixo, na Othon Feliciano com a Ana Costa, ou da fachada do Cine Arte, no Posto 4. Sem perseguição, use **Enter** ou **Entrar** para visitar. Caminhe com WASD ou o controle de toque e olhe ao redor com o mouse ou arrastando a tela. Use **Enter** ou **Sair** para voltar ao ponto de entrada. A tecla **L** continua atendendo pedidos no balcão.

Acidentes simulados no trânsito solo ocupam uma faixa durante 38 segundos. A primeira ocorrência procura um trecho livre a partir de 42 segundos. Ambulância e bombeiros se aproximam com sirene. Os sons sintetizados combinam mar, tráfego, aves, buzina de navio, chuva e interiores conforme o bairro e a distância da água. **V** alterna o som.

Use `make teste-cidade` para testar os dois renderizadores. As capturas nativas ficam em `/tmp/cidade-*.png`.

## Praça das Bandeiras

Na orla do Gonzaga há a fonte, o bonde verde estacionado e os 27 mastros em arco, com 40 coqueiros na areia. O passeio usa a mesma textura e projeção da calçada da orla. Para testar as colisões e gerar as vistas em `/tmp/bandeiras-*.png`, execute `SDL_VIDEODRIVER=offscreen ./santos --foto-bandeiras`.

## Modelos de armas

As seis armas são formas simples feitas para o jogo. Edite os perfis em `gerar_armas.py` e rode-o para refazer `dados/armas.bin`. Os modelos e atributos são compartilhados entre as câmeras e as salas.

## Policial a pé

O [policial](referencias/pm/Policial.glb) é uma variante do personagem de boné e camisa vermelha de Kayque Rotondo. Mantém a geometria de 1.154 triângulos, o rosto, os ossos e as animações do modelo civil. A [prancha do uniforme](referencias/pm/prancha.png) fornece as texturas do boné, da farda, dos emblemas, do colete e dos coturnos. O jogo carrega o uniforme separadamente, sem trocar a roupa dos civis.

Execute `python3 gerar_pm.py` para recriar o GLB, `dados/pm.png` e `dados/pm.bin`. O comando `make teste-pm` renderiza [corpo inteiro](referencias/pm/uniforme.png), [detalhes](referencias/pm/detalhes.png), [abordagem](referencias/pm/abordagem.png) e [comparação com os civis](referencias/pm/comparacao.png) em `/tmp/pm-0.png` a `/tmp/pm-3.png`.

## Controles e interface no estilo GTA Vice City

A tela do jogo organiza as informações seguindo a referência visual do **GTA Vice City**:
- **Canto superior direito**: quadro da arma equipada (com munição atual), relógio, dinheiro acumulado, vida (`♥`) e as seis estrelas de procurado.
- **Canto inferior esquerdo**: radar circular com indicação do Norte (`N`), veículos, ônibus, policiais e marcador de entrega.
- **Canto inferior direito**: exibição temporária do nome do veículo ao embarcar e do bairro ao entrar em uma nova região.
- **Canto superior esquerdo**: caixa discreta de avisos e interações contextuais próximas.

A câmera funciona em **terceira pessoa** durante toda a exploração a pé e em veículos, e alterna **automaticamente para primeira pessoa** assim que qualquer arma é selecionada (**1**, **2** ou **7**), voltando à terceira pessoa ao guardar a arma (**0**). Se uma parede, um veículo parado ou uma vaga fica entre a câmera e o personagem, a câmera se aproxima aos poucos. As folhas entre os dois somem.

A câmera fica a 3,5 m a pé, 4,5 m na bicicleta ou moto e 7 m no carro, e recua até 1,6 m a mais em alta velocidade. Desarmado, o personagem vira para onde anda e a câmera gira em volta dele. Armado, ele encara a mira. Ao encostar em um obstáculo, ele desliza ao longo dele. **Para ajustar distâncias, alturas e tempos, edite o bloco `ajuste` no início de `mecanica/suavidade.h` e recompile.** A câmera fica em `mecanica/camera.h`. Os sons de passos, batida e freada e a tremida da câmera ficam em `mecanica/efeitos.h`.

A física do carro anda a cada 10 ms. O desenho usa uma posição entre os dois últimos passos (`CarroNoQuadro`, em `mecanica/conducao.h`), para o avanço não variar de um quadro para o outro. O teste próprio é `EGL_PLATFORM=surfaceless .build/santos-gles --jogabilidade`, depois de `make teste-grafico`.

Os carros civis mantêm a carroceria arredondada original. A viatura da PM patrulha as ruas mesmo sem estrelas, segue o trânsito e aparece em azul no radar. Se estiver a até 78 m, pode assumir uma ocorrência.

A pé e desarmado, use **5** ou clique esquerdo para socar e **6** para chutar. No navegador, o primeiro clique captura o mouse. No celular, use **Soco** e **Chute**. O golpe atinge um pedestre à frente se houver passagem livre no instante do contato. Ele recua, pode fugir e cai ao esgotar a vida. Acertos aumentam a procura. Os pedestres em pé também se separam ao encostar.

## Perseguição policial no modo solo

| Estrelas | Resposta no solo |
|---|---|
| 1 | Uma equipe se aproxima e usa o cassetete a pé. Cada golpe tira 12 de vida. |
| 2 | A primeira equipe usa o cassetete. O reforço pode disparar de até 24 m. |
| 3 | Três equipes. As que usam pistola disparam de até 27 m, e a PM pode fechar a rua com um bloqueio. |
| 4 e 5 | Até três equipes armadas, com alcance de 30 e 33 m. Também atiram de dentro da viatura. |
| 6 | Até quatro equipes armadas, com alcance de 36 m. |

**Viaturas.** As viaturas chegam pelas ruas, freiam antes das curvas e desviam do trânsito. A partir de duas estrelas, uma delas pode bater de propósito no carro do jogador. Uma batida forte empurra a viatura. A velocidade máxima cresce com as estrelas (`direcao::topo`, em `mecanica/perseguicao.h`).

**Bloqueios.** A partir de três estrelas, duas viaturas podem atravessar a rua à frente do carro, com os agentes ao lado. Quando o jogador passa, elas entram na perseguição. Os agentes tentam saltar para fora do caminho do carro, mas nem sempre conseguem.

**Ronda de bicicleta.** Duplas de PMs pedalam nas ciclovias de capacete branco, em bicicletas brancas, e aparecem em azul no radar. Se virem o jogador procurado a até 46 m, ou forem chamadas pelo rádio a até 74 m, até duas bicicletas entram na perseguição. O PM desce para abordar a pé. A bicicleta dele pode ser roubada. O código fica em `mecanica/ronda_bike.h`.

**Guarda municipal.** Duplas de farda azul fazem ronda a pé, e um carro branco com faixa azul circula no trânsito. Em `mecanica/guarda.h`, a dupla procura pessoas em situação de rua, manda sair e leva os cobertores. As pessoas vão para mais adiante e depois voltam. Abrir o celular a até 14 m filma a abordagem e faz a guarda ir embora. Atacar um guarda conta como atacar um policial, e a dupla entra na perseguição. Quem está em situação de rua corre do perigo e não pode ser ferido. O uniforme e o brasão são genéricos e vêm de `gerar_guarda.py`, que grava `dados/gm.png`. O teste é `.build/santos-gles --guarda`. Nada disso aparece nas salas.

Durante a perseguição a pé, a distância até a viatura não limita a corrida. Os agentes ajustam o passo para contornar obstáculos e se separam na aproximação. Os que usam pistola podem se deslocar de lado enquanto miram. Ao perder o contato visual, eles procuram nas ruas próximas ao último local confirmado.

Use **1** ou **2** e mire nos agentes a pé. Os tiros podem derrubá-los e aumentam a procura. Prédios, ônibus e carros podem bloquear os disparos. A barra de vida aparece abaixo das estrelas. Se a vida chegar a zero, o jogador volta à orla. Os ferimentos continuam depois da fuga.

A primeira estrela por crimes contra civis exige **duas mortes em menos de 60 segundos** de jogo. Se passar um minuto, a próxima morte inicia outra contagem. Tiros sem vítima, ferimentos, brigas e roubos de veículos civis não iniciam a perseguição. Durante uma busca, novos delitos podem revelar sua posição ou aumentar o nível.

A PM reage imediatamente a ataques contra policiais. Roubar uma viatura dá pelo menos **duas estrelas**. Para testar a perseguição, execute `jogo.cwrap('comandoDev','string',['string'])('estrelas 1')` no console do navegador.

**Perseguição.** Com visão do jogador, as equipes compartilham a última posição e o sentido do movimento. Uma viatura segue o carro e os reforços podem antecipar o trajeto. Os agentes podem desembarcar e voltam a pé até a viatura se o alvo se afastar. Ficar quase parado ao alcance da polícia por dois segundos resulta em prisão e encerra o pedido em andamento.

**Busca.** Quando ninguém estiver vendo você, as estrelas piscam. O círculo amarelo do minimapa indica onde as equipes procuram. Os cones azuis mostram a direção e o alcance teórico da visão. Prédios podem bloquear a visão mesmo dentro do cone. A menos de cinco metros, os agentes também percebem movimento atrás deles se não houver obstáculos. A busca usa pontos das ruas ao redor da última posição conhecida e se amplia com as estrelas.

**Fuga.** Fique fora de vista por 13 a 28 segundos, conforme o nível. É possível se esconder dentro do círculo. Mudar para um modelo de carro diferente fora de vista atrasa o reconhecimento à distância, mas não apaga as estrelas. Um novo crime ou contato confirmado reinicia a contagem.

As referências de jogabilidade foram a [área de busca em GTA IV](https://thegta.wiki/wiki/wanted-level-in-gta-iv/) e os [cones de visão em GTA V](https://thegta.wiki/wiki/wanted-level-in-gta-v/). Tempos, regras de reconhecimento e escolhas de rota são próprios do Santos3D.

O sistema usa até quatro viaturas em perseguição, duas em bloqueio e duas bicicletas, move os veículos e os policiais a cada passo da simulação e verifica a linha de visão a cada 100 ms. Não há perseguições nas salas multiplayer.

Use `make teste-policia` para simular o despacho, a abordagem, os reforços, a fuga, o bloqueio, a ronda de bicicleta e a decapitação. Depois de `make teste-grafico`, `EGL_PLATFORM=surfaceless .build/santos-gles --perseguicao` mede quanto tempo a PM mantém o carro à vista em três velocidades. O comando `SDL_VIDEODRIVER=offscreen ./santos --teste-policia` salva as capturas em `/tmp/santos-perseguicao.png` e `/tmp/santos-busca.png`.

## Viatura da Força Tática M-16021

Ao tomar uma viatura de ronda ou perseguição com **Enter**, use **4** (ou o botão contextual na tela de toque) para ligar o giroflex, acionar a sirene ou desligar a sinalização. Sair da viatura desliga a sinalização.

A viatura usa a física do carro pesado. A malha tem 3.332 triângulos, quatro rodas independentes e duas portas dianteiras móveis. Para editar no Blender, importe [o modelo GLB](referencias/viatura/Forca-Tatica-M16021.glb). O jogo lê a malha binária gerada pelo mesmo script. Execute `python3 gerar_viatura.py` para recriar ambos a partir da geometria do script e da prancha em `dados/forca-tatica.png`. O comando `make teste-viatura` grava nove vistas em `/tmp/viatura-0.png` a `/tmp/viatura-8.png`.

## Parque do quebra-mar

O Parque Roberto Mario Santini, no José Menino, foi refeito na v.22 em `quebra_mar.h`. O traçado segue a planta e as perspectivas do projeto de reforma, ajustadas aos contornos do OpenStreetMap. Há caminho central, rua com ciclofaixa, Museu do Surfe, base de esportes, restaurante, arquibancada, parquinho, praça da água, quadras e pista ondulada. As pedras das bordas bloqueiam a passagem.

A pista de skate tem relevo. Dá para subir nas rampas, na ilha central e no bowl a pé ou de bicicleta. A função `quebra_mar::pista::altura` define a altura do chão e também gera a malha. Os skatistas, em `mecanica/skatistas.h`, são decorativos e saem quando chove. A escultura da ponta é a mesma de antes.

As vistas de conferência saem em `/tmp/qm-*.png` com `EGL_PLATFORM=surfaceless .build/santos-gles --quebra-mar`.

## Ilha Urubuqueçaba

O modelo [“Ilha de Urubuqueçaba”](https://sketchfab.com/3d-models/ilha-de-urubuquecaba-4aec6c8b87bf4f7c9416c913fa1e1e66), de [Emilio Cid](https://sketchfab.com/cid.emilio), é usado sob [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). `gerar_ilha.py` encaixa a malha no contorno do OpenStreetMap, com 84% de sobreposição, reduz 500 mil triângulos para 9.000 de perto e 2.400 de longe e transfere as fotos para `dados/ilha.png`. A altura, de cerca de 50 m com as copas, vem da proporção do modelo. A ilha bloqueia a passagem, mas dá para nadar em volta.

O `Makefile` já inclui `dados/ilha.bin` na versão web. Sem esse arquivo o jogo abre, mas sem a ilha.

## Ilha Porchat

O modelo [“Ilha Porchat”](https://sketchfab.com/3d-models/ilha-porchat-089a373347694c648e1449c077e2d446), de [Emilio Cid](https://sketchfab.com/cid.emilio), é usado sob [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Para gerar a ilha de novo, copie o original para `referencias/ilha/Ilha_Porchat.usdz`. `gerar_porchat.py` encaixa a malha nas ruas e na costa do OpenStreetMap, reduz 1 milhão de triângulos para cerca de 120 mil de perto, divididos em blocos, e 19 mil de longe. O resultado vai para `dados/porchat.bin` e três texturas, `dados/porchat-a.png` (ruas e prédios), `-b.png` (mata) e `-c.png` (longe).

- O relevo do modelo substitui o do jogo dentro da ilha. As ruas chegam a cerca de 80 m de altitude.
- As ruas e calçadas continuam sendo as do jogo. O gerador abre a malha ao longo delas e fecha os cortes com paredes.
- Casas, árvores e a mata dos morros gerados pelo jogo saem de dentro da ilha.
- O memorial que veio no modelo foi retirado. O Memorial dos 500 Anos do jogo mudou cerca de 85 m, para a posição dele no modelo.
- As texturas vêm de fotos aéreas, por isso ficam borradas bem de perto.

`porchat.h` cuida do relevo, da colisão e do desenho. `make teste-porchat` confere as ruas e grava imagens em `/tmp/porchat-*.png`. As regras do Makefile estão em `referencias/ilha/makefile-porchat.patch`, para aplicar depois de `referencias/ponte/makefile-ponte.patch`. Sem elas a versão web abre com a ilha antiga. Os arquivos anteriores à mudança estão em `versoes/antes-da-porchat/`.

## Ponte Pênsil

A ponte entre São Vicente e Praia Grande vem de `referencias/ponte/Ponte_Pencil_com_cabos_NOVO11111.skp`, um modelo do SketchUp. O arquivo traz a localização geográfica, que coincide com a ponte do OpenStreetMap usada no mapa. O campo de colaborador do arquivo traz o nome `nf_newton`. Crédito: modelo de `nf_newton`, usado com permissão do autor. O arquivo não traz licença, e a permissão foi confirmada pelo responsável pelo jogo em 25/12/2026.

`gerar_ponte.py` lê o `.skp` sem o SketchUp e grava `dados/ponte-pensil.bin` e `dados/ponte-pensil.png`. Ele precisa de NumPy, Pillow e Shapely 2.1 ou mais novo. Rode `make dados/ponte-pensil.bin` depois de trocar o modelo.

- A pista é plana e fica em `terreno::cotaCabeceira`, 5,1 m acima da água do jogo. A altura real vai de 4 m (maré máxima) a 6,5 m (maré mínima). Para mudá-la, ajuste também `COTA` em `gerar_ponte.py` e gere a malha de novo.
- Tábuas substituem a foto de satélite do tabuleiro. O terreno do Google Earth, os parafusos e a tela miúda do guarda-corpo ficaram de fora.
- As braçadeiras dos cabos aparecem completas só de perto. De longe, cada uma é um bloco.
- Jogador, polícia, bicicletas e pedestres atravessam. O trânsito automático não entra, porque a ponte tem uma pista só.

`ponte_tracado.h` guarda posição, altura e colisão. `ponte_pensil.h` abre o vão na água, segura a câmera e desenha. `make teste-ponte` atravessa a ponte de carro e a pé nos dois sentidos e grava imagens em `/tmp/ponte-*.png`.

## Volkswagen Gol

O Gol aparece no trânsito e em vagas estacionadas, pode ser dirigido e usa um perfil de compacto. O modelo convertido e a textura estão em `dados/volkswagen-gol.bin` e `dados/volkswagen-gol.png`. Desde a v.21, `reduzir_gol.py` retira as faces internas e gera uma malha de perto com 6.704 triângulos e outra de longe com 1.659. A malha anterior tinha 179.459; o GLB fica em `referencias/veiculos/Volkswagen_Gol.glb`.

O modelo **“Volkswagen Gol”**, de [marcianozx](https://skfb.ly/p8wyD), é usado sob [Creative Commons Attribution-NonCommercial 4.0](https://creativecommons.org/licenses/by-nc/4.0/). O arquivo-fonte USDZ está em `referencias/veiculos/Volkswagen_Gol.usdz`. Esta inclusão é somente para uso não comercial; uso comercial requer autorização do autor.

Para regenerar os arquivos a partir do USDZ, instale `usd-core` e Pillow em um ambiente Python e execute:

```bash
python3 -m venv .venv-gol
.venv-gol/bin/pip install usd-core pillow numpy fast-simplification
make PYTHON=.venv-gol/bin/python dados/volkswagen-gol.bin
```

## Celta low-poly

O Celta aparece no trânsito e em vagas estacionadas, pode ser dirigido e usa um perfil de compacto. Escolhi o USDZ por trazer a carroceria low-poly, a textura UV e as peças de roda separadas para o jogo. O ZIP adicional contém os arquivos de edição Blender/FBX.

O modelo [“low poly celta”](https://skfb.ly/pFRp8), de RATODDY, é usado sob [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). O USDZ original está em `referencias/veiculos/low_poly_celta.usdz`.

Para regenerar a malha, a textura e o GLB, use o mesmo ambiente Python com `usd-core` e Pillow descrito acima:

```bash
make PYTHON=.venv-gol/bin/python dados/celta.bin
```

## Figueira-sagrada (Bodhi)

Desde a v.21, o mapa tem nove tipos de árvore, em três níveis de detalhe. A escolha segue a página [Árvores de Santos](https://www.santos.sp.gov.br/), da Prefeitura:

| Local | Espécies principais |
|---|---|
| Orla | Chapéu-de-sol e palmeiras |
| Avenida Ana Costa | Palmeiras imperiais |
| Avenida Washington Luiz | Jambolão |
| Avenida Pinheiro Machado, no canal 1 | Ingá e jambolão |
| Avenida Doutor Cláudio Luiz da Costa | Flamboyant |
| Avenida Francisco Glicério | Copas densas no lugar das mangueiras, ipê e flamboyant |
| Outras ruas | Ingá, chapéu-de-sol, ipê, palmeira e jambolão, com poucas cássias, flamboyants, paineiras e figueiras |

A página cita as espécies e os lugares, mas não a quantidade por rua. As proporções são estimadas. O jogo se passa em dezembro: pelo catálogo de floração, flamboyant, cássia e paineira aparecem floridos, e os ipês só com folhas. Os modelos e as proporções estão em `arvores.h`. Para refazer as copas floridas, execute `python3 copas.py`, que grava `dados/copas.png`.

As figueiras usam o modelo de figueira-sagrada de [iGauravRajput](https://sketchfab.com/iGauravRajput), “Peepal tree (Ficus religiosa), fig or Bodhi tree”, publicado no [Sketchfab](https://sketchfab.com/3d-models/peepal-tree-ficus-religiosa-fig-or-bodhi-tree-5efc6feafea145a0bbf7604d49cc0d37) sob [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). O USDZ original está em `referencias/arvores/Peepal_Tree.usdz`. A conversão mantém as posições e alturas do mapa, cria dois níveis de detalhe e reduz a malha densa do tronco e dos galhos.

Para recriar as malhas, a textura e os GLBs de referência, use o ambiente com `usd-core` e Pillow:

```bash
make PYTHON=.venv-gol/bin/python dados/bodhi.bin
```

## Carros e controles no navegador

Os carros têm dez perfis de direção. A aderência aumentou e o volante volta ao centro ao soltar a tecla. O compacto azul e o esportivo amarelo fazem curvas mais fechadas. Espaço continua acionando o freio de mão.

**Condução:** cada veículo tem o próprio esterço, tração, suspensão, câmbio e aderência na tabela de `mecanica/carro.cpp`. Em `fisica::Ajustes`, 0 (ou -1 em `frente` e `centro`) quer dizer "perfil do carro". A tecla K passa de um carro a outro. `./medir.sh` mostra as medições e `./medir.sh teste` as confere.

**Derrapar:** em uma curva, vire e segure Espaço por cerca de meio segundo. A traseira solta. Troque o freio de mão pelo acelerador, ainda virando, para manter a derrapagem. Solte o volante para o carro se alinhar. Os pneus deixam marcas e fumaça (`mecanica/pneus.h`).

De 0 a 100 km/h, os carros levam de 3 a 6 segundos, conforme o modelo. De 100 km/h a zero, param em 23 a 30 metros. Potência, freio e soltura da traseira de cada modelo ficam na tabela de perfis de `mecanica/carro.cpp`. `mecanica/teste.cpp` confere a velocidade, a freada e a derrapagem de todos.

| Carro | Máxima em pista plana |
|---|---:|
| Inicial | 195 km/h |
| Esportivo amarelo | 225 km/h |
| Pesado verde-azulado | 165 km/h |
| Compacto azul | 172 km/h |
| Branco | 180 km/h |
| Dourado do trânsito | 208 km/h |
| Azul-escuro | 186 km/h |
| Vinho | 164 km/h |
| Gol | 218 km/h |
| Celta | 178 km/h |

A orla ganhou um novo piso de mosaico, a Fonte do Sapo com jatos animados e o Deck do Pescador.

No celular, toque no lado esquerdo para andar: o direcional aparece sob o polegar. Empurre além da borda para correr e solte no ícone de corrida para continuar correndo. À direita, o botão grande soca ou atira, e os outros ficam em arco em volta dele. Com arma, há um segundo botão de atirar à esquerda. No carro, na bicicleta e nas motos, deslize a barra da esquerda para virar, ou toque nas pontas, e use os pedais **Acelerar** e **Frear** (que também dá ré) à direita. **Abaixar** e **Sprint** ligam e desligam a cada toque. Arraste o cenário, ou o próprio botão de atirar, para olhar. Use Arma, Trocar e Guardar para percorrer as seis armas e voltar às mãos livres.

O carro desloca pedestres e ciclistas no sentido da batida. A partir de 2,5 m/s há queda, a partir de 6 m/s há sangue e a partir de 25 m/s há decapitação. A sala também transmite os impactos nos pedestres. No combate, o último golpe também pode arrancar a cabeça, de civis e de PMs: tiros na cabeça, com chance maior nas armas mais fortes, chutes (50%) e socos (15%). O corpo fica em pé por um instante e cai. A sala também mostra a cabeça arrancada por tiro. A partir de 14 m/s o atropelamento de civis é fatal. NPCs mortos são retirados da cena ao final da queda. Sobreviventes de impactos leves podem se levantar.

Quando o agente morre, a viatura fica estacionada e pode ser usada mesmo após o fim da busca. Além das vagas originais, o jogo mantém até 16 carros deixados pelo jogador e pela polícia. Ao atingir o limite, o próximo carro substitui o mais distante entre os extras.

O build web usa Pillow e web/dividir.py para separar a área inicial, quadrantes de 1.024 m e imagens de 512 px do minimapa. Publique dados/partes junto do motor. Teste com python3 web/teste-mobile.py usando Playwright e Chromium.

A camada regional acrescenta 192.335 construções aos 12.165 registros anteriores em Santos, São Vicente e municípios vizinhos dentro da área jogável. São 192.174 detecções do [Google Open Buildings V3](https://sites.research.google/gr/open-buildings/) e 161 contornos adicionais do OpenStreetMap. Estes números contam volumes do cenário, não imóveis cadastrados. As alturas vêm de medidas de satélite quando existem (veja [Alturas, árvores e comércio reais](#alturas-árvores-e-comércio-reais)); as demais são estimativas do jogo. As fachadas são estilizadas. Podem faltar casas ou aparecer construções deslocadas, especialmente onde há sombras, vegetação ou telhados unidos.

A carga inicial lê os contornos compactados. O jogo converte cada setor de 64 m em polígonos de colisão e desenho quando necessário. O mapa de navegação mantém a cartografia anterior.

### Controle de videogame

Conecte o controle a qualquer momento, no Linux ou no navegador. Os nomes seguem o controle de Xbox (`mecanica/controle.h` e `web/jogo.js`).

| Botão | No carro | A pé |
|---|---|---|
| Alavanca esquerda | Virar, aos poucos | Andar, devagar ou correndo |
| Alavanca direita | Olhar em volta | Olhar em volta |
| RT / LT | Acelerar / frear e dar ré | RT atira ou bate |
| A | Freio de mão | Correr |
| RB | Freio de mão | Chutar |
| X | | Pular |
| Y | Sair | Entrar |
| B | | Bater ou recarregar |
| LB | | Trocar de arma |
| L3 | Sirene na viatura | Agachar |
| Direcional | Celular, ordem, câmera e guardar arma | O mesmo |
| Start / Back | Pausar / mapa | Pausar / mapa |

No celular, o direcional de toque também é gradual: quanto mais longe do centro, mais rápido o personagem anda.

### Calçadas da orla

A textura `dados/calcada-orla.png` usa a referência original de 1024 × 1024 pixels. O arquivo `calcada_orla.h` define o eixo da orla e a repetição de 4,8 m. No terreno vetorial, `terreno.h` aplica o mosaico às camadas de pedestres e preenche trechos sem calçada mapeada junto à avenida e à mureta. As calçadas elevadas do Gonzaga usam o mesmo padrão na orla e mantêm o desenho de ondas no interior do bairro. O comando `make teste` grava as capturas em `/tmp/calcada-*.png`.

### Atualizar as edificações

O arquivo `dados/edificacoes.bin` já está pronto. Para refazê-lo, use Python com Pillow, NumPy, Shapely 2.1+ e curl. Depois de atualizar o terreno, as ruas e o gramado, rode `python3 edificacoes.py --baixar /tmp/santos-ob` na pasta Santos3D e depois `make santos pages`. O gerador baixa os dois setores ausentes (cerca de 1 GB), recorta a região e guarda o CSV no diretório indicado. Para reutilizar o CSV, omita `--baixar`.

O gerador prioriza a base anterior, seguida do OpenStreetMap e das detecções do Google com confiança a partir de 0,72, em ordem decrescente. Simplifica os contornos, aplica recuo e descarta conflitos com as construções anteriores, vias, canais, áreas verdes, praias e água mapeados. Fontes, licença ODbL e formato estão em `dados/osm/LEIA-ME.txt`.

### Multiplayer

No multiplayer, a sala busca manter 6 pedestres por área, com limite de 48 na sala. Circulam 8 carros automáticos. No solo, a quantidade de pedestres varia com as calçadas próximas, com limite de 32. Quando um motorista sai de um veículo com a rua cheia, ele ocupa o lugar do pedestre mais distante.

Se o touchpad parar ao segurar W, desmarque a opção de desativar o touchpad ao digitar nas configurações do sistema. No XFCE, procure em Mouse e touchpad. Essa preferência vale para todos os aplicativos.

A página usa WebAssembly para executar a simulação e WebGL 2 para desenhar a cidade no aparelho de cada jogador. As texturas são solicitadas conforme a posição. Na capa, escolha **Novo jogo** para começar na orla do Gonzaga. Use as setas e Enter, clique ou toque. **Ajustes** altera a sensibilidade do mouse. Para entrar em uma sala, clique em **Multiplayer**. O som começa com a primeira tecla ou toque. No modo multiplayer, a sala sincroniza os jogadores, os ônibus, os pedestres, os disparos e as eliminações. Os controles básicos de toque aparecem em telas com ponteiro de toque.

Na versão web solo, Nathan começa na bicicleta com o app iFoda aberto. Clique em **Aceitar pedido**. Use Tab para mostrar ou guardar o celular, L para confirmar cada etapa e Enter para montar, descer ou embarcar. Clique no cenário para capturar o mouse ou arraste com o botão direito. Use + e − para ajustar a sensibilidade. O navegador pode consumir o primeiro Esc para soltar o cursor. No celular, use a tela horizontal, os botões virtuais e arraste no cenário para olhar. O botão Pedido equivale a L. Durante a conversa, toque na cena ou use Espaço para pular.

### Jogar online pelo GitHub Pages

1. Abra **Multiplayer**, escolha um apelido e clique em **Criar sala online**. O anfitrião (★) já entra na partida.
2. Use **Copiar convite** e compartilhe o link em privado. Quem abrir o link só precisa escolher outro apelido e clicar em **Entrar na sala**. Também dá para digitar o código exibido no botão, respeitando maiúsculas e minúsculas.
3. Escolha uma aparência antes de entrar. O microfone começa desligado. Use **Ativar voz** ou pressione **T** e conceda a permissão do navegador. Você só ouvirá jogadores a até 10 metros de distância. O rodapé mostra **mic** para quem ativou a captura e **● falando** quando o nível de áudio ultrapassa o limiar. Ruído ambiente pode acionar o indicador. **Silenciar vozes** altera só a reprodução local. **Desligar voz** encerra a captura. A aba pode continuar transmitindo em segundo plano.
4. **Sair da sala** libera a vaga. Para reconectar, entre de novo com o mesmo código enquanto o anfitrião estiver presente. A pontuação do jogador que saiu é descartada. Se o anfitrião sair, todos precisam de uma nova sala. **Explorar sozinho** reinicia o modo solo.

A aba do anfitrião executa uma segunda instância de motor.wasm sem renderização, com o servidor de servidor.h a 20 passos por segundo. Cada cliente envia sua posição e disparos. O anfitrião distribui os jogadores, carros dos jogadores, ônibus, pedestres próximos, danos, eliminações e reaparecimentos. A movimentação é informada pelos clientes, sem proteção contra trapaças. As entregas e a bicicleta inicial continuam exclusivas do solo. O convite dá acesso à sala e às vozes. Use com pessoas de confiança.

**Conectividade e custo.** O Pages serve arquivos estáticos por HTTPS. Ao criar ou entrar em uma sala P2P, o navegador carrega a cópia local do Trystero 0.27.0. A descoberta usa relays públicos Nostr por WSS e servidores STUN do Google e da Cloudflare. A sinalização depende da disponibilidade desses serviços gratuitos. Para escolher outros relays, defina `window.SANTOS_RELAYS = {urls:['wss://seu-relay']}` em web/config.js nas duas pontas. O jogo e a voz usam WebRTC direto, que pode expor o IP aos participantes. Não há TURN nem retransmissão de áudio na sala P2P. NAT restritivo, bloqueio de UDP ou de WebSockets pode impedir a entrada ou a voz entre alguns pares. Tente outra rede. Após 20 segundos sem estado do anfitrião, o jogo volta ao menu.

São até oito vagas. Cada microfone ativo envia áudio aos demais participantes. O custo de upload aumenta com o grupo. Mantenha a aba do anfitrião em primeiro plano, pois economia de energia, suspensão da aba e máquinas lentas afetam todos. Use HTTPS ou localhost e navegador recente com WebRTC, Web Audio, WebGL 2 e WebAssembly.

O pacote inclui web/TRYSTERO.txt com licenças. Para refazer web/trystero.js, use Node 22 ou posterior em uma pasta temporária, instale `npm install trystero@0.27.0 @noble/secp256k1@3.3.0 esbuild@0.28.2`, crie lib.js com `export {joinRoom,createUserIdentity} from 'trystero'` e rode `npx esbuild lib.js --bundle --format=esm --minify --outfile=trystero.js`. Copie o resultado para web/.

### Sala alternativa por WebSocket com código de seis dígitos

No computador que hospeda o jogo, use Linux, Python 3.11 ou superior e o pacote Python `websockets` 15. A compilação exige também os arquivos de desenvolvimento de libjpeg-turbo. Os demais jogadores só precisam de um navegador com WebGL 2, WebAssembly e Web Audio.

- Para jogar no próprio computador, use `make web` e abra [a sala local](http://127.0.0.1:8787/).
- Para jogar na mesma rede, use `make && python3 web/sala.py --rede 192.168.0.56`. Substitua o IP se a rede mudar. O terminal mostra os dois endereços e um código de seis dígitos novo a cada execução. Compartilhe o endereço HTTPS e o código somente com os convidados. Use apelidos diferentes. Ctrl+C encerra a sala no terminal do servidor.
- O comando de rede gera com OpenSSL um certificado autoassinado em `.santos-tls`. Ele não instala confiança nos dispositivos. Se o navegador não reconhecer o certificado, o acesso ou o microfone poderão ser bloqueados. Para usar um certificado confiável para esse IP, acrescente `--cert caminho/certificado.pem --chave caminho/chave.pem`. Nunca compartilhe a chave privada. A opção `--ip` com certificado e chave permite usar um nome DNS que aponte para esse IP, com certificado emitido para esse nome.
- Use **Ativar voz** para permitir o microfone. Todos na sala recebem a voz enquanto ela estiver ligada. **Desligar voz** para a captura. **Silenciar vozes** afeta só o que você ouve. A voz tenta usar WebRTC diretamente entre os participantes. Quando uma conexão direta não está disponível, a sala retransmite o áudio em memória pelo WebSocket, sem gravá-lo. A aba pode manter o microfone ligado em segundo plano. O botão **Sair** encerra a transmissão.
- Use o teclado ou os botões de toque básicos. No celular, prefira a tela horizontal. A sala aceita até oito jogadores. O servidor nativo da sala escuta apenas em 127.0.0.1 na porta 27841. A interface pública da sala é o WebSocket em /jogar.

### Pacote para o GitHub Pages

O comando `make pages` produz `dist/GRB-web.zip` com o site, o motor e as texturas. Extraia o conteúdo na raiz de publicação do Pages, com `index.html` ao lado de `motor.wasm` e da pasta `dados`. O site usa caminhos relativos e pode ficar em um subdiretório. Para testar os arquivos extraídos localmente, execute `python3 -m http.server 8090 --bind 127.0.0.1` nessa pasta e abra http://127.0.0.1:8090/. O solo e as salas P2P funcionam em hospedagem estática.

Somente para oferecer também o modo antigo de seis dígitos pelo Pages, hospede o servidor da sala separadamente, com HTTPS e suporte a WebSocket. Configure `window.SANTOS_SERVIDOR` em `web/config.js` com o endereço completo, por exemplo `wss://jogo.exemplo.com/jogar`, antes de gerar o ZIP. Inicie a sala com `python3 web/sala.py --origem https://usuario.github.io`, substituindo pela origem real da página, sem caminho nem barra final. Nesse exemplo um proxy HTTPS encaminha /jogar para 127.0.0.1:8787. Se servir o site pela própria sala, deixe a configuração vazia. O código da sala é temporário. Não publique certificados privados nem a pasta .santos-tls.

### Compilação e testes

O módulo compilado está em `web/motor.js`, `web/motor.wasm` e `web/motor.data`. O servidor local e `web/arquivos.py` criam `web/motor.data.gz`, dividido em três partes (`motor.data.gz.1` a `.3`), que o navegador baixa e junta no lugar de `motor.data`: cerca de 10 MB em vez de 22 MB. Navegadores sem suporte usam o arquivo original. Para reconstruir após mudar o C++, instale CMake, Ninja e Node.js, ative o Emscripten 7.0.5 com `em++` e `emcmake` no PATH e rode `make webgl`. Para executar diretamente com os binários existentes, use `python3 web/sala.py`.

- `python3 web/teste-p2p.py` usa Playwright com Chromium instalado, websockets 15 e um relay local de teste. Verifica convite, dois clientes WebRTC, voz sintética bidirecional, saída, reconexão e solo. Não mede a disponibilidade dos relays públicos.
- `make teste-web` valida a comunicação com dois clientes pelas portas 18787 e 28741, incluindo sinalização e áudio sintético.
- `node web/teste-wasm.cjs` executa o WebAssembly com uma interface gráfica simulada. `node web/teste-mic.cjs` testa a conversão de áudio.
- `make teste-grafico` usa EGL, OpenGL ES 3 e libpng para renderizar cinco pontos do cenário em /tmp/gl-*.png sem abrir uma janela.
- `make teste` verifica o jogo nativo.

## Trânsito no modo solo

Carros, viaturas, bicicletas e motos têm esterço máximo de **80°** em manobras lentas. O limite diminui com a velocidade.

A pé, use **Enter** perto de uma bicicleta, moto elétrica ou moto comum para tomar o veículo. A personagem afasta o piloto e sobe no banco. Nas três, segure **S** para frear e dar ré. Use **Espaço** para parar.

Aproxime-se da lateral de uma viatura de ronda ou perseguição a até 7,2 km/h e pressione **Enter** quando aparecer **Roubar viatura**. O agente pode perseguir você a pé.

A pé, aproxime-se da lateral de um carro parado ou a até 7,2 km/h. Quando aparecer **Enter · Tomar carro**, pressione Enter. É preciso espaço livre nas duas laterais. O motorista foge e o carro anterior fica onde você o deixou. Também é possível trocar de carro perto de uma vaga ocupada.

Os ciclistas pedalam nas ciclovias mapeadas e retornam nas pontas dos trechos. A partir de 9 km/h, o carro do jogador derruba pedestres e ciclistas por 1,5 a 8 segundos, inclusive de ré. Os ciclistas automáticos usam as ciclovias. O jogador pode explorar livremente com a própria bicicleta.

### Referências de código no GitHub

- [Jolt Physics](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/Architecture.md) já fornece a simulação veicular. A verificação de contato com pessoas usa o passo de 10 ms e a velocidade do veículo em `mecanica/conducao.h`.
- [OpenSteer, steerToFollowPath](https://github.com/meshula/OpenSteer/blob/master/include/OpenSteer/SteerLibrary.h) orientou o uso de distância ao longo do caminho. Em `mecanica/ciclistas.h` a posição vem diretamente da polilinha local.
- [Sketchbook, EnteringVehicle](https://github.com/swift502/Sketchbook/blob/master/src/ts/characters/character_states/vehicles/EnteringVehicle.ts) exemplifica a transição entre entrar e dirigir. A retirada do motorista e a transferência do carro são regras locais de `mecanica/pessoa.h`.

As novas rotinas foram escritas em C++ para o Santos3D, sem copiar trechos dos projetos de referência.

## Jogo nativo

Abra o executável **santos** no Linux x86-64. Pelo terminal, use `./santos` dentro da pasta extraída. Mantenha a pasta dados ao lado do executável. O jogo funciona offline.

No modo solo você começa na ciclovia como entregador do iFoda. W pedala, Shift acelera, A/D e o mouse viram, Espaço freia. Segure S para frear e depois dar ré. Solte W para aproveitar o embalo. O mouse indica o rumo, e a bicicleta acompanha a direção com curvas mais abertas em alta velocidade. Pare e pressione Enter para descer. Use Enter perto da bicicleta para voltar a pedalar. R reinicia na bicicleta.

O celular abre com o app **iFoda** no início do modo solo e é guardado ao começar a andar ou pedalar. A pé ou na bicicleta, pressione **Tab** para abrir ou guardar. O mouse controla o cursor enquanto o app está aberto. Use **Esc** ou o × para voltar à câmera. Clique no mapa para ampliar. A linha do celular indica a direção em linha reta. No radar e no mapa da tecla M, a linha colorida segue as ruas até a entrega ou a etapa da missão (`mecanica/rota.h`). De carro, ela respeita a mão das ruas. Se as ruas do mapa não ligam os dois lugares, aparece só o marcador.

Os dois primeiros pedidos da partida começam no **MacLixo**, na Rua Othon Feliciano com a Avenida Anna Costa. Aceite o pedido, siga o marcador, freie e desça com Enter. Aproxime-se a pé do balcão e use L ou **Receber pacote** no app. A atendente conversa com Nathan e entrega o pacote. Espaço pula a cena e mantém a retirada. O próximo marcador indica o cliente.

As duas conversas têm legendas e dez falas pré-geradas em português brasileiro em `dados/mac-0.wav` a `dados/mac-9.wav`. V alterna o som. O roteiro usa humor adulto e linguagem informal. Para recriar os áudios use `mecanica/vozes_mac.py` com os modelos Faber pt_BR medium para Nathan e Kokoro multilíngue v1.0 int8 (pf_dora) para a atendente. Na v.23 o convite ficou com cinco falas: `mac-6.wav` e `mac-8.wav` são recortes das gravações anteriores. Defina FABER_MODEL_DIR e DORA_MODEL_DIR com as pastas dos modelos. Use Sherpa-ONNX 2.0.4, NumPy, eSpeak NG e FFmpeg. Esses geradores são dispensáveis para jogar.

Clique no botão vermelho do app ou pressione **L** para aceitar um pedido. Vá ao marcador vermelho, pare e use **L** para retirar. No segundo marcador, procure o cliente acenando. Desça com **Enter**, chegue a até dois metros dele e pressione **L** ou **Confirmar entrega** no app. O contador aumenta quando o cliente recebe o pacote.

Para participar do circuito, entre em um carro. Siga os arcos verdes na orla para completar o percurso cronometrado ou explore livremente. A linha verde mostra o circuito. O mapa mantém o norte para cima.

| Tecla | Ação |
|---|---|
| W A S D ou setas | Acelerar, virar, frear e dar ré. A pé, andar em relação à câmera |
| Espaço | Freio de mão no carro/bike ou pular a pé |
| 1 / 2 / 7 / 0 | Pistola, P90, alternar as seis armas (entra automaticamente em 1ª pessoa) ou guardar arma (volta à 3ª pessoa) |
| 5 / 6 | Soco e chute a pé desarmado |
| − / + | Diminuir ou aumentar a sensibilidade em 5 pontos, de 5% a 150%. O padrão é 50%. |
| Mover o mouse a pé | Girar e inclinar a câmera em volta do personagem |
| Mover o mouse no carro ou ônibus | Olhar em volta. Andando, a câmera volta sozinha para trás do veículo |
| Botão esquerdo | Disparar com arma equipada ou socar desarmado |
| R ou X | Recarregar arma (na tela de pausa, R reinicia a partida) |
| Tab / L | Abrir ou guardar o celular iFoda / confirmar etapas de pedido |
| B / N no mapa | Próxima linha de ônibus ou trocar sentido |
| Enter | Montar ou desmontar da bicicleta/moto, entrar, sair ou tomar um carro, embarcar ou pedir parada no ônibus |
| Shift | Correr |
| Z no navegador, Ctrl no Linux | Agachar |
| B com o celular aberto | Comprar a moto elétrica |
| C | Alternar as distâncias de câmera do carro ou ângulos de observação do canal |
| Q ou E | Olhar para os lados no veículo ou canal |
| 4 | Alternar giroflex e sirene ao dirigir uma viatura tomada |
| M | Abrir ou fechar o mapa |
| F | A pé junto à mureta de um canal, entrar ou sair do modo de observação |
| H | Ocultar ou mostrar o painel |
| V | Ligar ou desligar o som |
| F11 | Tela cheia |
| Esc | Pausar ou continuar. Na pausa, Q fecha o jogo |

## Projeto

O jogo é escrito em C++17 com SDL2, OpenGL de compatibilidade, GLU e Cairo. Para recompilar com as bibliotecas de desenvolvimento instaladas, rode `make`. Para o teste sem janela, use `make teste`. O teste gera capturas temporárias em /tmp.

Os dados já estão convertidos. Para refazer a conversão, coloque o gta-main.zip original na pasta acima desta e execute `python3 gerar.py` com Pillow instalado. A conversão substitui os arquivos em dados.

Na base original de Santos, o traçado, os bairros e os contornos vieram do projeto inicial. Foram usados 1.956 registros de prédios e volumes adicionais gerados nas lacunas. Alturas, fachadas, vegetação e relevo são estilizados. O tráfego percorre a orla. Árvores e postes são decorativos. O modo a pé e as colisões são simplificados. Esta versão não inclui o rádio nem as imagens de satélite do projeto 2D.

Dados cartográficos © colaboradores do OpenStreetMap, sob a licença ODbL 1.0.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/

## Estudo visual da orla

As fotos foram usadas como referência. A fonte, os mastros, as bandeiras, os jardins, os edifícios e as placas são interpretações estilizadas. Os materiais são gerados com `python3 materiais.py` (Pillow e DejaVu Sans). As fotos externas não fazem parte da distribuição.

- [Vista do Gonzaga](https://www.quintoandar.com.br/condominios/santos-sp-brasil/gonzaga)
- [Jardins da Orla](https://www.buser.com.br/destinos/pontos-turisticos/SP/santos-sp/jardins-da-orla-de-santos)
- [Praça das Bandeiras](https://portaltriptips.com.br/destino/brasil/sao-paulo/santos/praca-das-bandeiras)

## Vegetação

Para esconder o painel, use H. As espécies atuais estão descritas acima, e o texto a seguir registra o estudo anterior. As sete-copas (Terminalia catappa) têm galhos horizontais escalonados e folhas com diferentes tons de verde e algumas folhas avermelhadas. Há palmeiras altas, de folhas em leque e de copa plumosa. O posicionamento é uma aproximação baseada nos jardins e nas vias do mapa. Os modelos estão em arvores.h, as texturas em materiais.py e as posições e sombras em gerar.py.

- [Arborização da orla, Prefeitura de Santos](https://www.santos.sp.gov.br/?q=noticia/equipes-fazem-poda-de-arvores-no-jardim-da-orla-de-santos)
- [Tipos de palmeiras na orla, Prefeitura de Santos](https://www.santos.sp.gov.br/?q=noticia/palmeiras-da-orla-tem-galhos-secos-removidos)
- [Sete-copas, SEMMA de Pimenta Bueno](https://pimentabueno.sedam.ro.gov.br/sete-copas-terminalia-catappa-l/)
- [Fotografias do Jardim da Orla, Áreas Verdes das Cidades](https://www.areasverdesdascidades.com.br/2014/08/jardim-da-orla-da-cidade-de-santos.html)

## Natação na orla

Entre no mar a pé pela areia. O personagem caminha pelo fundo raso por cerca de 42 m a partir da linha de água. As braçadas entram aos poucos até atingir o nado completo a 55 m. Essas distâncias são ajustes de jogabilidade e não representam medições de profundidade da praia. Use os controles de movimento para nadar, segure Shift esquerdo (ou Correr no celular) para acelerar e solte a direção para boiar. Volte à areia para caminhar. As armas ficam guardadas na água.

A profundidade é aproximada a partir da distância à praia na malha vetorial. Para testar a entrada, a flutuação e o retorno, execute `SDL_VIDEODRIVER=offscreen ./santos --teste-mar`.

## Canais

Nos sete canais, aproxime-se a pé de uma lateral, longe das pontes, e pressione **Espaço** (ou **Pular** no celular) para entrar. Use a direção para nadar e Shift ou Correr para acelerar. Para sair, nade até uma das laterais e pressione o mesmo botão. Se a saída estiver ocupada, avance um pouco ao longo da margem. Os veículos continuam bloqueados. Execute `SDL_VIDEODRIVER=offscreen ./santos --teste-nado-canais` para testar as entradas e saídas.

Junto à mureta de um canal, F abre a observação dos peixes. C alterna a vista da água, a perspectiva longitudinal e a aproximação dos peixes. Q e E deslocam o olhar. F volta à margem e H oculta o painel.

O arquivo canais.py lê os eixos do ZIP original, separa os vãos nas travessias e gera dados/canais.txt e os materiais de pedra e sedimento. Rode python3 canais.py na pasta do jogo se quiser reconstruir esses dados. A geometria está em canais.h e agua.h e requer um buffer de estêncil OpenGL.

Para o jogo, adotei uma seção típica de 7 m de abertura, nível médio da água a 1,78 m abaixo da rua e fundo a 2,62 m. O mar usa o mesmo nível. São escolhas visuais. A posição dos peixes e as travessias são aproximadas. O jogo não simula vazão nem marés, e as comportas são só visuais. De perto a água deixa ver as tilápias; de longe espelha o céu.

Referências de Santos

- [Prefeitura de Santos, passarelas e muretas de granito](https://www.santos.sp.gov.br/?q=node/162222)
- [A Tribuna, tilápias no Canal 6](https://www.atribuna.com.br/cidades/santos/aumento-de-tilapias-nos-canais-de-santos-preocupa-especialistas-por-impactos-ambientais-1.518075)
- [Diário do Litoral, peixes nos canais](https://www.diariodolitoral.com.br/cotidiano/especie-exotica-da-africa-se-adapta-aos-canais-e-adota-santos-mas/212108/)

### Seção dos canais

A seção é um trapézio, como nos canais de Saturnino de Brito: talude alto, quebra com uma fiada de drenos, talude baixo mais íngreme, fundo plano e pouca água. A boca tem 7 m e a linha da água, 3,7 m. As proporções vêm de fotos dos canais 1, 2, 4, 5 e 6 e do canal da Barão de Penedo. A única medida publicada que achamos é a das passarelas do canal 5, com 9,70 m de comprimento, então as cotas são aproximadas.

| Trecho | Borda |
| --- | --- |
| Canais 1, 2, 3, 6 e 7 | Mureta baixa caiada e talude de pedra com limo |
| Canais 4 e 5 | Concreto cru e corrimão de ferro, azul no 4 e verde no 5 |
| Jardim da orla, canais 2 a 6 | Mureta de anéis, faixa de pedra e comporta junto ao calçadão |
| Areia | Mureta de granito |

`python3 texturas_canais.py` desenha as texturas `dados/talude.png` e `dados/talude-concreto.png`. O perfil fica em `talude()`, em `agua.h`, e as cotas em `canais.h`. Árvores cuja copa tem o centro sobre o canal nascem na calçada ao lado, em `arborizarMargens()`.

## Ônibus e pedestres

Pressione M para abrir o mapa. A linha selecionada aparece em amarelo, os pontos em branco. Use B para avançar uma linha, N para alternar ida e volta. Aguarde a abertura das portas e pressione Enter perto da porta da frente para embarcar. Em movimento, Enter solicita a próxima parada. Com as portas abertas, Enter desembarca imediatamente se houver espaço livre. Ao retomar o jogo, o ônibus continua o trajeto. No minimapa, os círculos amarelos indicam ônibus. Fora do mapa V controla o som. Para sair do carro, pare e use Enter.

Os dados vêm de newdata/linhas_onibus.json do jogo original. Há um veículo por sentido em 40 linhas. A Circular 198 não possui pontos no recorte. O programa transporte.py ajusta as coordenadas às vias próximas e separa trechos desconectados. A geração utilizou também a base todas_as_linhas.json que o conversor original referencia, conferindo as coordenadas para identificar saídas do mapa. Sem essa base, ao regenerar, a separação de trechos usa um limite de distância. Os arquivos já gerados funcionam offline.

Os ônibus percorrem os trechos disponíveis. Nas lacunas, reaparecem no início do próximo trecho. O arquivo inclui 1.684 registros de parada associados aos percursos, entre 1.765 do ZIP. Os pontos físicos próximos são agrupados. Os horários, aceleração, intervalos e embarques são simulados. Em cruzamentos pode haver sobreposição de veículos. Os pedestres são simulados perto do jogador e podem embarcar ao lado da porta. Os passageiros automáticos descem após uma a três paradas. O embarque do jogador está disponível no modo solo.

### Abrigos

| Onde | Abrigo |
| --- | --- |
| Avenidas da praia e Praça da Independência | Vidro com pernas de aço em X, banco e teto fumê |
| Praça Mauá | Três abrigos de pilares verdes |
| Demais ruas | Tubo galvanizado com cobertura fumê curva |
| Calçada estreita | Estaca com placa |

O desenho e a colisão ficam em `pontos_onibus.h`. `make gerar-pontos` acha a guia de cada parada em `dados/linhas.txt` e grava os lugares livres em `dados/pontos-onibus.txt`, uma linha por ponto: tipo, x, y, ângulo e lixeira. `make teste-pontos` confere todos e grava `/tmp/ponto-*.png`. O modelo de vidro e o da Praça Mauá seguem fotos da Prefeitura. O metálico segue só a descrição escrita.

## A pé

A pé, mova o mouse para olhar ao redor. W, A, S e D andam em relação à câmera, com o personagem virado para onde vai, e Shift permite correr. Com arma, S recua e A e D andam de lado. Esc ou M libera o cursor. Se a captura automática falhar, arraste com o botão direito. Selecione uma arma para usar a câmera sobre o ombro. A mira em cruz segue o mouse nos dois eixos e fica vermelha ao acertar. No solo e nas salas, os pedestres caem com três tiros de pistola ou seis de submetralhadora no corpo. Um tiro na cabeça derruba de imediato e tem 35% de chance de decapitação. Há jatos de sangue e manchas temporárias. O clique esquerdo ou Espaço dispara. A recarga acontece automaticamente quando o pente acaba ou com X. Sem limite de reserva nesta versão. Ao ouvir disparos, pedestres próximos correm. Após nove segundos, os pedestres caídos voltam com a vida cheia. As armas não causam danos a veículos.

## Ana Costa e Praça da Independência

A praça mantém a elipse de 44 × 66 m do jogo. O mosaico, os quatro espelhos
d’água curvos, os jardins e as palmeiras seguem a vista de satélite fornecida,
com dimensões aproximadas. A geometria e a textura são geradas em `ana_costa.h`.
Veja a [vista aérea](referencias/ana/independencia.png) e a [vista da rua](referencias/ana/independencia-rua.png).
Para conferir o cenário após compilar, execute
`SDL_VIDEODRIVER=offscreen ./santos --foto-independencia`.
As duas capturas ficam em `/tmp/independencia.png` e `/tmp/independencia-rua.png`.

Abra [as 15 comparações](referencias/ana/index.html) para ver cada foto do [Mapillary](https://www.mapillary.com/) junto da vista correspondente no jogo. As fotos de março de 2020 têm créditos individuais e links para as originais. Servem de referência e ficam fora dos materiais carregados pelo jogo.

O conversor usa a posição e o azimute corrigidos do Mapillary. O norte aponta para y decrescente. A altura de câmera e o campo de visão são estimados. As vistas 8, 10 e 15 incluem correções laterais indicadas na página para compensar diferenças em relação à malha viária. O monumento, as fachadas e o paisagismo são aproximações. Consulte também o [histórico da praça publicado pela Prefeitura](https://www.santos.sp.gov.br/?q=node%2F151858).

Para atualizar as vistas após alterações no cenário, rode `make referencias-ana` com Python 3 e ImageMagick instalados. As fotos e os metadados já estão salvos localmente.

## Terreno vetorial do OpenStreetMap

A versão 0.6 usa `dados/terreno.bin` no jogo nativo e no WebAssembly. A cobertura vetorial foi ampliada para oeste e inclui São Vicente; setores de 256 m com índices negativos preservam a posição atual de Santos. Os setores próximos ao jogador ficam em buffers gráficos. Ruas e edifícios de São Vicente são carregados de `dados/ruas-sv.txt`, permitindo dirigir pela nova área e encontrá-la pelo mapa. O mapa regional usa `dados/regiao.png`. O celular e o minimapa usam `dados/mapa.png`, cobrindo as duas cidades. Trânsito, canais 3D e outros elementos urbanos mantêm a geometria anterior de Santos. As sombras de árvores e prédios pintadas nos PNGs antigos não aparecem no chão vetorial.

- Para comparar com o terreno antigo no Linux, execute `./santos --terreno-png`. Os PNGs numerados ficam disponíveis localmente e são excluídos do ZIP web.
- Para reconstruir a malha offline, instale Shapely 2.1 ou superior com GEOS 3.10 ou superior e rode `python3 terreno.py`. O gerador usa os arquivos em `dados/osm` e fecha a costa `natural=coastline` do OpenStreetMap, desconta as ilhas e exporta `dados/osm/mar.geojson` em WGS84. Consulta `dados/cidade.txt` para águas interiores e larguras das ruas. O gerador também recria `dados/mapa.png` e `dados/ruas-sv.txt`, incluindo os edifícios OSM da área ampliada.
- Para atualizar os dados de Santos e São Vicente, use `python3 terreno.py --baixar` com curl instalado. Depois rode `python3 regiao.py` para atualizar o mapa da tecla M e `make webgl` para incorporar a nova malha à versão web. A consulta usa a API Overpass e grava o resultado compactado. Mudanças recentes na malha viária podem divergir das rotas e colisões originais. Confira com `make teste-grafico` e refaça o pacote com `make pages`.

Dados © [colaboradores do OpenStreetMap](https://www.openstreetmap.org/copyright), sob a [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). A data de cada extração está no campo `osm3s.timestamp_osm_base` do JSON correspondente.

### Relevo de Santos e da Baixada

O jogo usa uma grade de 32 m no terreno próximo e amostras de 64 m no horizonte. O mapa da tecla M mostra as encostas em verde. A filtragem reduz picos de prédios e nivela as áreas baixas e os canais. As altitudes são aproximadas.

As alturas são em metros, com a rua da planície em -0,135:

| Lugar | Cota | Onde muda |
|---|---|---|
| Mar, canais e estuário | -1,78 | `cotaMar` em `main.cpp` |
| Asfalto da planície | -0,135 | `cotaRua` em `main.cpp` |
| Pista da Ponte Pênsil nas torres | 3,30 | `cotaCabeceira` em `main.cpp` |
| Topo do Monte Serrat | 149 | `relevo.py` |

O mar fica parado no nível médio, porque o jogo não simula marés. A areia desce do jardim até a água em uma rampa de até 110 m. Cais e margens têm parede até a água.

`relevo.py` separa a encosta da planície: na cidade plana a altitude do satélite marca o telhado dos prédios e é descartada, e no morro ela é mantida. O script também assenta os lagos internos no terreno em volta, limita a rampa das ruas nas encostas a cerca de 18% onde o corte permite e levanta as duas cabeceiras da ponte. Ele grava `dados/relevo.bin`, `dados/mata.png` e `lagos.h`, com os lagos e as faixas de mar do horizonte.

Para conferir a descida da praia e a altura das ruas sobre o mar, compile `.build/santos-gles` e execute `EGL_PLATFORM=surfaceless .build/santos-gles --topografia`. As vistas saem em `/tmp/topo-*.png`.

A inclinação afeta o desenho do chão, a câmera e os veículos. A dinâmica de aceleração e frenagem continua no plano.

Para refazer a grade e o mapa com NumPy e Pillow, execute `python3 relevo.py` e `python3 regiao.py`. As 24 imagens Terrarium ficam em `dados/altitude`. Para atualizar a fonte, use `python3 relevo.py --baixar`. Execute `make santos webgl` para atualizar as duas versões locais.

Correções locais provisórias ficam em `dados/relevo-correcoes.json`. O contorno da Ilha Urubuqueçaba vem do way 195773474 já armazenado no cache OSM. Enquanto não houver levantamento real, o arquivo define uma cota provisória suavizada de até 12 m; ele não substitui dados LiDAR, curva de nível ou levantamento RTK.

Fonte de altitude [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/). Dados globais GMTED2010 e SRTM do U.S. Geological Survey, ETOPO1 da NOAA. [Créditos dos dados](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

### Mata dos morros

Os morros seguem o padrão da Ilha Urubuqueçaba. `gerar_morros.py` monta `dados/copa-morro.png`, uma textura sem emendas, com as fotos da mata da ilha (modelo de Emilio Cid, CC BY 4.0). `morros.h` desenha as copas como uma malha irregular sobre o relevo, com triângulos de cerca de 2 m junto ao jogador, 4 m a média distância e 8 m mais longe. A mata começa acima de 5 m de altitude e se afasta de ruas, calçadas, trilhas, quadras, casas e marcos. As copas e os troncos não têm colisão. Os morros do horizonte usam a mesma textura e clareiam com a distância. A Ilha Porchat fica fora desse padrão, no raio definido em `morros::verde`.

As vistas de conferência saem em `/tmp/morro-*.png` com `EGL_PLATFORM=surfaceless .build/santos-gles --morros`.

### Muretas de Santos

As laterais compridas dos canais têm paredes brancas maciças de 50 cm de altura e 24 cm de largura. Nas travessias e nas laterais que cruzam os jardins da orla (canais 2 a 6), as muretas têm base escalonada, até quatro anéis vazados por painel, travessa superior e pilares com moldura e chapéu. Os vãos dos jardins dos canais 4 e 6 foram aproximados em `canais.h` para completar os eixos recortados. As seis saídas para o mar presentes no mapa (canais 2 a 7) ficam abertas. Para conferir as imagens, rode `SDL_VIDEODRIVER=offscreen ./santos --foto-canais` e veja `/tmp/foz-2.png` a `/tmp/foz-7.png`, `/tmp/travessia-3.png`, `/tmp/mureta-jardim-*.png` e `/tmp/canal-jardim-*.png`.

Na Ponta da Praia a mureta segue aproximadamente 1,8 km do fim da areia até a região da balsa, com aberturas nos acessos. A geometria e a colisão compartilham os mesmos segmentos em `muretas.h`.

Há 12 instalações artísticas com cores próprias do jogo. As posições são estimativas pela frente das quadras da Presidente Wilson, Vicente de Carvalho e Bartolomeu de Gusmão, pela Fonte do Sapo e pelo Emissário. Os dois letreiros coloridos ficam no Emissário e perto do número 124 da Bartolomeu de Gusmão.

### Gramados da orla

A malha dos jardins usa os polígonos verdes do terreno e, nas lacunas, uma faixa estimada a partir da avenida no sentido da praia. O gerador desconta a areia, as vias, os passeios, as ciclovias, os canais e os edifícios. Rode `python3 grama.py` com Shapely 2.1+, NumPy e Pillow para reconstruir a malha e a textura repetível de 512 × 512. A malha é compilada junto com os setores. Os tufos são gerados em blocos de 8 m e armazenados em até 25 blocos próximos à câmera.

### Cine Arte Posto 4

O modelo externo está no ponto X 1021,38 e Y 4418,30, com frente para 18,7° a partir do norte. Os dois cartazes à esquerda da entrada são inventados e gerados por `gerar_cartazes.py`.

O bloco do prédio segue 3,9 m para trás da fachada (`fundo`, em `cine_arte.h`), com a torre na ponta voltada para a praia.

O jardim em volta fica em `jardim_cine.h`: gramado, passeios, canteiros, bancos e o pedestal da roda ao lado do cinema. Os contornos foram traçados sobre uma vista aérea, a 5,95 px por metro. As árvores estão em `dados/cidade.txt`, com a espécie marcada como `fixa:nome`, que o sorteio de espécies não troca.

### Basílica do Embaré

`python3 embare.py` pinta as texturas `dados/marco-embare-*.png` e grava `marcos_3d/basilica-de-santo-antonio-do-embare.json`. Depois rode `python3 compilar_marcos.py`. A fachada segue uma foto de frente. As laterais e os fundos são aproximados. O modelo anterior continua disponível no editor de monumentos como "Antiga".

### Jardim da orla

Do José Menino ao canal 6, o chão, as árvores e os canteiros do jardim saem de `jardim_orla.py`:

- `eixo_orla.py`: coordenadas ao longo da praia (metros desde o José Menino, metros em direção ao mar).
- `copas_orla.py`: lê o satélite CBERS-4A/WPM e grava em `referencias/orla/` as copas, os pisos claros e as áreas avermelhadas.
- `jardim_orla.py`: refaz `dados/terreno.bin`, `dados/grama.bin`, as árvores do jardim em `dados/cidade.txt` e `dados/jardim-orla.txt` (guias, canteiros, bancos e coberturas).
- `jardim_orla.h`: desenha esse arquivo e responde pelas colisões.

- `jardim_aquario.py`: rode depois do anterior. Refaz o jardim do Aquário e completa as árvores do calçadão até a balsa. O contorno do jardim fica em `referencias/orla/jardim-aquario.json`.

Os caminhos são os do OpenStreetMap. As copas e os pisos vêm do satélite, que tem 2 m por ponto: a posição, a forma e a planta
de cada canteiro, os bancos, a espécie de cada árvore e o aspecto dos quiosques são aproximados. O total de canteiros (930)
e as plantas seguem o que a Prefeitura publica. O jardim do Cine Arte e o da Fonte do Sapo ficam como estavam.
`referencias/orla/ocupado.json` guarda onde havia construções e monumentos. Ao mover um monumento do jardim, atualize esse arquivo
e rode `jardim_orla.py` de novo.

### Ciclovia da orla

`python3 ciclovia_orla.py`, depois dos dois scripts do jardim e de gerar `dados/pontos-onibus.txt`, refaz os 7 km de ciclovia do José
Menino à Ponta da Praia. Grava `dados/ciclovia-orla.txt` (guias, faixa de jardim, pintura, bancos e postes, desenhados por `jardim_orla.h`),
uma linha `cycle ... orla` em `dados/cidade.txt` e tira de `dados/jardim-orla.txt` as guias que ficariam sobre a pista. Pode rodar de novo:
o que saiu de `cidade.txt` fica anotado no arquivo de saída. Antes de repetir, gere de novo `dados/jardim-orla.txt`.

O traçado é o do OpenStreetMap; entre 508 e 1.694 m do José Menino vem da cor do chão. A pista se afasta até 5,4 m do traço onde ele
invadia o asfalto, e contorna as muretas dos canais 4 e 6. O aspecto segue fotos do local. São estimados a posição de arbustos, bancos,
postes, setas e passagens, e as medidas. Na maior parte da Ponta da Praia não há faixa de jardim, porque a pista encosta na avenida.
`referencias/orla/ocupado-ciclovia.json` guarda as construções junto da pista: atualize-o ao mover um lugar.


## Personagens low poly

O entregador, os demais jogadores, os pedestres, os ciclistas e os motociclistas usam 13 modelos do [pacote de Kayque Rotondo](https://github.com/kayquer/low-poly-characters-rigged-animated), sob [CC0 1.0](referencias/personagens/LICENSE). O primeiro modelo usa a jaqueta verde com o cabelo, o boné e a mochila do entregador. O jogo distribui os outros 12 pelo identificador de aparência. A atendente mantém o rosto animado original.

Veja [o entregador na ciclovia](referencias/personagens/bike-lado.png) e a galeria [1](referencias/personagens/pessoas-0.png), [2](referencias/personagens/pessoas-1.png), [3](referencias/personagens/pessoas-2.png) e [4](referencias/personagens/pessoas-3.png).

Os GLB originais ficam em `referencias/personagens/models`. Para trocar uma roupa, edite a textura embutida de 256 × 512 pixels e preserve os nomes dos ossos e a pose de repouso. O conversor foi feito para a estrutura desses GLB. Ele adapta os eixos e a escala, reúne as texturas e associa os pesos da malha às articulações de `Postura`. O jogo mantém suas animações de movimento e de pilotagem.

Para gerar os arquivos novamente com Python, NumPy e Pillow, execute na raiz do projeto

```sh
python3 personagens.py referencias/personagens/models
make santos webgl
```

O executável lê `dados/pessoas.bin` e `dados/pessoas.png`. Na web, as malhas ficam em `web/motor.data` e o navegador carrega a textura em `dados/pessoas.png`. Para conferir os modelos, execute `make teste-grafico` e depois `EGL_PLATFORM=surfaceless .build/santos-gles --pessoas`. As quatro capturas ficam em `/tmp/pessoas-0.png` a `/tmp/pessoas-3.png`.

## Moradores dos lugares

Cada lugar modelado tem moradores próprios, com roupa, gesto, rotina e falas. Eles usam os mesmos 13 modelos do pacote de Kayque Rotondo (CC0). `gerar_moradores.py` pinta as roupas em `dados/moradores.png` e grava os acessórios em `dados/trajes.txt`. O desenho dos acessórios fica em `trajes.h`; os movimentos, objetos e reações, em `mecanica/moradores.h`.

Para mudar quem vive em um lugar, edite `dados/moradores.txt`. O cabeçalho do arquivo explica cada comando. As posições que já estavam no modelo do lugar vêm de `dados/gente.txt`, gerado por `compilar_marcos.py`, e a linha `elenco` escolhe quem ocupa cada uma.

Quem está perto vira a cabeça para o jogador, acena e fala. Tiro, briga ou carro faz os moradores fugirem como pedestres, e eles voltam depois. Nas salas online eles não reagem. No modo econômico, só os 40 mais próximos aparecem.

Para conferir, execute `SDL_VIDEODRIVER=offscreen ./santos --teste-moradores`. O teste acusa quem está dentro de parede ou anda por um caminho bloqueado. Com o nome de um lugar no fim, mostra o mapa do que está livre em volta. Com `acoes`, grava todos os movimentos em `/tmp/acao-*.png`.

## Medir travamentos e tempo de quadro

Execute `make desempenho` para medir a renderização GLES da ciclovia em 960 × 540. O teste usa a mesma câmera em três cenas, primeiro sem pedestres, depois com a população normal e por fim com 48 pessoas à frente. Cada rodada descarta oito quadros de aquecimento e mede 60 quadros com a renderização concluída. O tempo mediano representa um quadro típico. O p95 mostra o tempo abaixo do qual terminam 95% dos quadros. Compare rodadas na mesma máquina, sem compilações ou outros testes em paralelo. Esse teste isola o desenho da cena e não mede latência de rede.

No navegador, acrescente `?desempenho` ao endereço do jogo. O console mostra FPS, tempo p95 entre quadros, resolução, triângulos e memória linear do WebAssembly. Para comparar com a resolução fixa, use `?desempenho&resolucaoFixa` e repita o mesmo trajeto. A 60 FPS cada quadro dispõe de 16,7 ms. A 30 FPS dispõe de 33,3 ms.

O navegador reduz a resolução interna da cena após dois segundos abaixo de 40 FPS, em etapas de 10 pontos percentuais (25 abaixo de 22 FPS), até 50% da escala inicial, respeitando o mínimo de largura. Se ainda assim ficar lento, ou se o navegador estiver sem aceleração gráfica, o modo de economia reduz o alcance dos prédios e das árvores e usa sombras simples. Após cinco segundos acima de 55 FPS, a resolução volta a aumentar gradualmente. Os controles e o painel continuam na escala original. Execute `node web/teste-desempenho.cjs` para verificar o ajuste.

O motor descarta veículos fora da câmera, agrupa as sombras dos pedestres até 30 m da câmera e usa uma malha mais leve para pedestres e policiais além de 20 m. O conversor gera as duas versões a partir dos mesmos arquivos. Entre elas, as roupas e os movimentos são compartilhados.

### Alcance visual dos veículos

O jogo desenha carros em movimento, estacionados e de outros jogadores até 80 m da câmera, ônibus até 100 m e motos convencionais e elétricas até 65 m. Os limites em `visibilidade.h` usam a distância horizontal. Fora desse raio, o desenho é descartado antes de calcular rodas, carroceria e sombras. A simulação e as colisões mantêm seus alcances anteriores. O teste `make teste-grafico` confere a contagem de triângulos de um carro a 79, 81 e 250 m.

## Trânsito dos bairros e vida nas calçadas

No solo, entre 8 e 16 vagas de simulação ficam disponíveis ao redor do jogador. O número de carros presentes depende das vias livres. Novos carros surgem além do alcance de desenho após o primeiro carregamento. Motoristas têm ritmos diferentes, sinalizam conversões, freiam ao se aproximar de obstáculos e procuram saída no próximo cruzamento. Os mais cautelosos hesitam ao ouvir disparos. Outros aceleram se o caminho estiver livre. Os carros continuam visíveis até 80 m.

O mapa viário usa os dados de [colaboradores do OpenStreetMap](https://www.openstreetmap.org/copyright) sob ODbL, armazenados em `dados/osm/camadas.json.gz`. O programa `gerar_fluxo.py` converte os sentidos das ruas e as travessias em `dados/fluxo.bin`. O arquivo contém 40.652 nós, 76.240 trechos orientados e 257 travessias na extração atual. Os semáforos das travessias sinalizadas usam um ciclo simulado de 42 segundos. A pintura é limitada às partes sobre a pista detectadas pelo jogo. Os tempos, as velocidades e as preferências de conversão são decisões de jogo. A malha não cobre todas as restrições de trânsito reais.

Pedestres procuram a continuação da calçada, desviam uns dos outros, param para conversar e reagem a perigos. No solo, alguns esperam para atravessar em pontos mapeados. A quantidade de pedestres varia com a oferta de passeios. Ônibus mantêm seus itinerários próprios. Nas salas, o servidor calcula o movimento dos pedestres e os clientes mantêm os oito carros da orla no relógio compartilhado. O tráfego dinâmico dos bairros, as travessias sinalizadas e os gestos de conversa são do modo solo.

Para verificar o comportamento, execute `make teste-fluxo`. O teste simula uma fila na orla por quase dois minutos e mede decisões de veículos e pedestres em três áreas por 30 segundos cada. As contagens de conversa e travessia incluem todos os passos em que a ação está ativa. Use `make desempenho` para medir o desenho da cena com veículos.

As referências para o desenho do sistema foram a [variação regional de população em San Andreas](https://github.com/wg1337/omp-gta-popcycle), os [dados de vias, faixas e limites de velocidade](https://www.scribd.com/document/397161208/GTA-SA-Modding-Book-1-0) e as [conversas espontâneas de pedestres](https://www.youtube.com/watch?v=yHMu9YGSvV4). A implementação usa código próprio e a cartografia do Santos3D.

Veja as capturas de teste da [travessia](referencias/transito/travessia.png) e do [trânsito na orla](referencias/transito/orla.png) feitas com o renderizador GLES sem janela.

## OSM2World no Gonzaga

O jogo lê `dados/gonzaga.bin`, com vãos e
coberturas extraídos da prévia ampliada. O renderizador usa as plantas do
jogo, simplifica os caixilhos e mantém as cores do cenário. O filtro de
marcos continua ativo. A altura e cada vértice da planta precisam coincidir
com o registro. As demais construções comuns usam a mesma família de janelas,
com distribuição calculada pela largura e altura das paredes. Nenhum
contorno de colisão é gerado a partir do GLB.

Em separado, abra `referencias/osm2world/gonzaga.glb` no Blender via
Arquivo → Importar → glTF 2.0. São 48 edifícios do recorte OSM local,
selecionados pelo primeiro vértice em uma janela de 800 × 800 m.
O arquivo é uma referência independente com texturas incorporadas.
Dados © colaboradores do OpenStreetMap, ODbL 1.0
(https://www.openstreetmap.org/copyright). O recorte contém apenas
contornos fechados com a etiqueta building. Os IDs dos nós são locais.
Não enviar os arquivos .osm gerados para o OpenStreetMap.

Para regenerar, use Java 21 e extraia
[OSM2World 0.4.0](https://osm2world.org/download/files/0.4.0/OSM2World-0.4.0-bin.zip)
em `deps/osm2world/`, com OSM2World.jar e standard.properties nessa pasta.
Execute `make osm2world` e depois `make santos`. O primeiro comando gera
o GLB e converte casas.obj em coberturas_geradas.h, aceitando até 6 cm de
desvio nos cantos. O cabeçalho pronto dispensa Java durante o jogo.
Para registrar a vista aérea, execute
`SDL_VIDEODRIVER=offscreen ./santos --foto-osm2world`.
A imagem fica em `referencias/osm2world/Gonzaga.png`.

### Prévia ampliada no Blender

Execute `python3 gonzaga_ampliado.py` para gerar
`referencias/osm2world/gonzaga-ampliado.glb`. A prévia mantém os 48 contornos
do primeiro recorte, depois acrescenta construções de cidade.txt (Cenario)
e edificacoes.bin (Regional). Uma máscara com resolução de 25 cm descarta
contornos adicionais que se sobrepõem aos anteriores. Os nomes Cenario e
Regional no Blender identificam as fontes. A prévia inclui volumes fictícios,
alturas estimadas e telhados gerados. Não é um levantamento cadastral.
Créditos e licenças das bases em dados/osm/LEIA-ME.txt.

Para atualizar a camada jogável após gerar a prévia, execute
`python3 integrar_gonzaga.py`, depois `make santos` e `make webgl`.
O conversor lê o par gonzaga-ampliado.osm e gonzaga-ampliado.glb.
O recorte atual fornece 571 modelos compatíveis. Os 48 contornos do OSM
divergem da base de colisões e 9 modelos regionais têm vãos incompatíveis.
Essas 57 entradas não substituem as plantas do cenário.
O teste `./santos --foto-osm2world` informa quantos modelos foram aplicados.

### Estabilidade das janelas

As janelas e os caixilhos são desenhados na própria superfície de cada
fachada. O jogo lê a quantidade de fileiras e colunas da malha do Gonzaga
e usa texturas com mipmaps para filtrar os detalhes à distância.
`make teste-gonzaga` move a câmera lateralmente em 25 quadros a cada
distância (65, 150 e 215 m). Na área interna da fachada, menos de 0,05%
das amostras podem variar mais de 50 níveis no canal verde entre quadros.

### Demais bairros e fachadas da Ana Costa

Em Santos e São Vicente, `construcoes.h` aplica os módulos de fachada
filtrados sobre as plantas existentes. Os quadriláteros convexos baixos
recebem telhados de quatro águas adaptados à largura e ao comprimento.
Os telhados do OSM2World têm prioridade quando há correspondência.
Os volumes personalizados da Ana Costa usam acabamento próprio para os
losangos, o vidro verde e a torre ocre. O teste de movimento também mede
cada uma dessas fachadas. As posições ficam em `marcacoes.txt`.

### Estilos de fachada, lojas e coberturas

`fachadas.h` gera as texturas dos prédios na carga, sem arquivos de imagem.
Há oito estilos: simples, sacada, faixa de vidro, pilastra, cobogó, pastilha,
veneziana e grade. Casas usam os estilos simples, veneziana e grade. O estilo e
a cor saem da posição do edifício, então não mudam entre partidas.

Cada textura cobre 2 x 2 janelas, com cortinas e aparelhos de ar diferentes.
Toda abertura contém o retângulo das janelas acesas de `noturno.h`. Mantenha
essa regra ao criar um estilo, ou a luz da noite cairá sobre a parede.

As lojas ficam onde a base de comércio indica, com 32 tipos e nomes inventados
em `dados/placas.txt` (veja a seção seguinte). Casas ganham portas e, nas paredes mais largas, garagem.
Prédios têm platibanda, casa de máquinas, caixa d'água e antena. As portas e
coberturas são decorativas e não mudam as colisões.

Para comparar as vistas de rua, praia e pista de skate, use
`.build/santos-gles --aparencia`. As imagens ficam em `/tmp/aparencia-*.png`, e a
variável `VISTAS=praia,skate` limita a captura.

As vistas de [Boqueirão](referencias/osm2world/Boqueirao.png),
[Ponta da Praia](referencias/osm2world/Ponta-da-Praia.png),
[São Vicente](referencias/osm2world/Sao-Vicente.png),
[Ana Costa](referencias/osm2world/Ana-Costa.png) e
[Losangos](referencias/osm2world/Losangos.png) são geradas junto com a do Gonzaga.

### Alturas, árvores e comércio reais

`dados_reais.py` troca valores inventados por dados abertos. Ele altera as
alturas de `dados/cidade.txt`, `dados/ruas-sv.txt` e `dados/edificacoes.bin`, as
árvores de `dados/cidade.txt` e cria `dados/comercio.txt`.

- Alturas: Google Open Buildings 2.5D Temporal (2023), mediana dentro de cada
  contorno, calibrada com os prédios que têm altura ou andares no OpenStreetMap.
  O erro médio nos prédios separados para conferência foi de 4,5 m. Alturas já
  medidas no OpenStreetMap e volumes ajustados à mão não mudam. Onde não há
  medida, fica a altura anterior.
- Árvores: picos de copa a partir de 3 m no mapa de copas da Meta e do WRI. O
  tronco vai para o ponto livre mais próximo. As árvores da orla e as palmeiras
  da Ana Costa foram mantidas. A espécie continua sendo escolha do jogo.
- Comércio: tipo e lugar da base Overture Places. `comercio.h` põe a vitrine na
  parede voltada para a rua. Os nomes são inventados e ficam em
  `dados/placas.txt`: edite o arquivo e reabra o jogo para trocá-los.
  A base pode ter lojas fechadas ou fora de lugar.

- Prédios que faltavam: `completar_predios.py` acrescenta cerca de 104 mil, em
  135 mil peças convexas. Os contornos vêm da Overture Maps e, onde nenhuma base
  tem contorno (11 mil casos, muitos na orla), da própria imagem de altura, como
  blocos simples. Ruas, canais, praças, entradas dos monumentos e itens do editor
  de mapa ficam livres.
- Prédios distantes: `horizonte.h` desenha até 560 m os que têm 12 m ou mais, só
  com paredes e janelas.

Para refazer, use Python com NumPy, SciPy, Shapely, Rasterio e PyArrow:
`python3 dados_reais.py /tmp/dados-reais --baixar`. Rode depois de `gerar.py`,
`mapa.py` ou `edificacoes.py`, que gravam os arquivos com os valores antigos.
Não rode duas vezes seguidas sem refazer `edificacoes.bin`. A ordem dos tipos em
`PLACAS`, no script, e em `dados/placas.txt` precisa ser a mesma.
Licenças e créditos estão em `dados/osm/LEIA-ME.txt`.

### Asfalto, calçadas e faixas de pedestres

`pisos.h` gera as texturas do chão na carga, sem arquivos de imagem: asfalto,
cimento, ladrilho hidráulico, pedra e um conjunto de tampas, remendos, selagens
e manchas de óleo. A calçada muda de acabamento por trecho, pela posição, então
não muda entre partidas.

`asfalto.h` desenha o desgaste das rodas, os detalhes e a pintura das ruas. As
faixas de pedestres e as linhas de retenção ficam nos cruzamentos de três ou
mais trechos, quando a rua tem largura e comprimento para elas. São só visuais:
não mudam o trânsito nem as colisões.

As listas de desenho não guardam a mistura de cores na versão web. Por isso os
detalhes usam recorte por transparência, e o desgaste volta ao tom da pista nas
bordas. Mantenha isso ao criar novas marcas.

## Números dos canais

`numeros_canais.py` faz as sete esculturas que marcam os canais no jardim da orla (rode depois `compilar_marcos.py`).
Medidas (1,5 m por 1,1 m) e artistas vêm da Prefeitura: 1 Daniel Drosh; 2 Ivy Gabrielli e Afonsoul; 3 Camila Bernardo;
4 Arzerra; 5 Nane Anders; 6 Igana Grellet; 7 Renato Tija. A pintura é redesenhada e simplificada, sem usar foto como textura.
O lado de cada canal segue as fotos. O ponto exato, a espessura e o verso são estimados.

## VLT

O VLT vem da prévia em `vlt/` da pasta Santos3D: `mecanica/vlt.h` e `mecanica/vlt_vias.h` (trajetos do OpenStreetMap, ODbL 1.0). Ao juntar ao jogo do navegador, mudou o seguinte:

* F8, a linha no minimapa e no mapa da tecla M (`desenharVLT` em `web/jogo.js`) também funcionam no navegador.
* `liberarVia` tira árvores e postes do gabarito, e `ocupaVia` tira prédios. Universidades I e Valongo têm a plataforma à esquerda da via.
* O trem parado é sólido.
* Os trilhos e o gramado da Praça dos Expedicionários saíram, porque ficavam no mesmo lugar.

`./santos --teste-vlt` percorre as linhas e testa embarque e desembarque. `./santos --obstaculos-vlt` lista o que está sobre a via ou as plataformas. As plataformas com `estacao -1` só valem para as duas estações acima.

### Aves, papéis e chuva no chão

Versão de teste GRB-efeitos. O código é próprio e fica em `mecanica/natureza.h`, sem texturas nem arquivos novos. A ideia de dar vida à rua veio dos jogos GTA; nenhum código, valor ou arquivo deles foi usado. É só visual e não altera a simulação.

- **Gaivotas:** voam em círculos baixos perto do mar, alternando batidas de asa e planeio. Vão embora com chuva forte ou à noite.
- **Pombos:** bandos de sete ciscam nas calçadas. Fogem voando de quem chega perto, de carros e de tiros. Outro bando pousa em outro lugar depois de alguns segundos.
- **Papéis e folhas:** ficam no chão até um carro passar ao lado ou uma rajada de vento. Sobem, balançam e pousam. No chão molhado, grudam.
- **Chuva:** poças em lugares fixos do asfalto, com anéis das gotas, respingos no chão, gotas próximas da câmera que caem com o vento e borrifo atrás das rodas. As poças somem aos poucos enquanto o asfalto seca.

Em **Ajustes** há uma opção para aves e papéis e outra para a chuva. No console: `chuva 1` faz chover já, `chuva -1` volta ao ciclo, e `aves 0`, `papeis 0` e `efeitoschuva 0` desligam cada grupo. A quantidade diminui nos perfis Equilibrado e Econômico. `santos-gles --natureza` tira as fotos e confere as reações, e `--natureza medir` compara o custo de cada grupo.

## Praça das Bandeiras
