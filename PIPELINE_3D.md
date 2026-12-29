# Pipeline 3D — Cartografia Social → Nano Banana → Santos3D

Este documento descreve a pipeline reproduzível para transformar locais da **Cartografia Social de Santos** (`cartografiasocial/conteudo/pontos.csv`) em edifícios e monumentos 3D integrados ao jogo **Santos3D** (nativo SDL2/OpenGL e WebGL 2 / GLES3), **sem precisar editar `main.cpp` para cada novo marco**.

## Visão geral

```mermaid
flowchart LR
    A["cartografiasocial/conteudo/pontos.csv"] --> B["gerar_csv_cartografia.py"]
    B --> C["locais_cartografia_3d.csv"]
    C --> D["gerar_planta_local.py"]
    D --> E["referencias/nano_banana/<slug>-planta.png"]
    E --> F["Nano Banana (3 refs: foto + planta + estilo)"]
    A -. "fotos reais" .-> F
    G["Cine-Arte-Posto-4.png (estilo)"] --> F
    F --> H["referencias/nano_banana/<slug>.png (4 vistas)"]
    H --> I["marcos_3d/<slug>.json"]
    I --> J["compilar_marcos.py"]
    J --> K["dados/marco-*.png + marcos_gerados.h"]
    K --> L["make santos / teste / teste-grafico"]
    J -. "atualiza status" .-> C
```

## Convenções de coordenadas do Santos3D

- **Eixos do mundo**: `X` cresce para **Leste**, `Y` cresce para **Sul**, `Z` cresce para **Cima** (em metros).
- **Projeção WGS84 → Jogo** (mesma de `mapa.py` e `marcador.h`):
  - `ORIGEM_LON = -46.340332`, `ORIGEM_LAT = -23.931034`
  - `x = (lon - ORIGEM_LON) * (8960 * 0.545 / 0.048065)`
  - `y = (ORIGEM_LAT - lat) * (11520 * 0.545 / 0.056473)`
- **Referencial local de cada marco**:
  - `centro = [x, y]`, `giro_graus` (ângulo de `eixo` no plano XY do jogo)
  - `eixo = (cos(giro), sin(giro))` → `+X` local ao longo da fachada
  - `frente = eixo.right() = (-sin(giro), cos(giro))` → `+Y` local apontando para a **frente** (rua/mar)
- **Orientação de faces (`d.right()`)**: ao declarar `fachada`, `painel` ou `parede_escotilhas` de `a` para `b`, a face externa sai no sentido `d.right()`. Para percorrer o perímetro de um prédio mantendo todas as normais para fora, use sentido horário na tela (`area < 0` no plano XY onde `+Y` é sul):
  - Frente (`+Y`): esquerda → direita (`+X`)
  - Direita (`+X`): frente → fundo (`-Y`)
  - Fundo (`-Y`): direita → esquerda (`-X`)
  - Esquerda (`-X`): fundo → frente (`+Y`)

## Fila de lugares

`fila_locais.json` guarda o estado de cada lugar: `falta foto`, `na fila`, `para aprovar`, `refazer` ou `pronto`. A lista vem dos marcos e lugares de cultura do CSV. Serviços sensíveis ficam de fora, porque o site é público. O CSV tem telefones e e-mails e não deve ser publicado.

```bash
python3 pipeline_3d.py fila                       # o que falta fazer e aprovar (--tudo mostra o resto)
python3 pipeline_3d.py aprovar cemiterio-do-paqueta
python3 pipeline_3d.py refazer cemiterio-do-paqueta "a capela fica mais ao fundo"
python3 pipeline_3d.py guardar cemiterio-do-paqueta   # antes de refazer: a versão atual vai para o editor
python3 pipeline_3d.py entregar cemiterio-do-paqueta  # depois de compilar e testar
```

Só a pessoa aprova. Para o antes e depois, `./santos --fotos ARQUIVO` tira fotos nos mesmos pontos nas duas versões. Cada linha do arquivo traz X, Y, direção em radianos, altura, declive e o PNG de saída.

**Antes de modelar, junte várias fotos do lugar.** Uma foto só não basta: o primeiro lote foi recusado por isso. Procure a frente, os fundos, uma vista de cima e os detalhes, compare com o modelo e liste o que está errado antes de mexer. As fotos de terceiros servem só para consulta e não entram nas texturas. Não use imagens do Google Earth ou do Google Maps.

O primeiro lote (Santa Casa, Ponte dos Práticos, Cemitério do Paquetá e Fortaleza da Barra Grande) é escrito por `lugares_lote1.py`, que pinta as texturas, monta as malhas em `marcos_3d/malhas/` e gera os quatro JSON. Edite o script, não os JSON. `malha_util.py` tem as ferramentas de malha. `esculpir.py` faz as estátuas e só precisa rodar de novo se uma delas mudar (pede numpy, scipy, scikit-image e fast-simplification).

Peças e campos novos: `malha` (arquivo de `marcos_3d/malhas/`, com `tex`, `escala_uv` e `sem_bruma` opcionais) e `somente_longe`, o par de `somente_perto`.

Ainda aproximados: as medidas em altura dos quatro lugares; os fundos da Santa Casa; o interior do prédio da Ponte dos Práticos; a posição do portão, a capela e a disposição dos túmulos do Paquetá; o relevo do morro da Fortaleza.

Fotos consultadas: as da cartografia social, novomilenio.inf.br, refugiosurbanos.com.br, juicysantos.com.br, costanorte.com.br, santosturismo.wordpress.com e portal.unisantos.br/fortaleza.

Peças novas: `prisma` (base convexa com paredes e tampo), `piso` (plano texturizado) e `oval`.

## Passo a passo (CLI `pipeline_3d.py`)

### 1. Inspecionar status e escolher os próximos locais
```bash
python3 pipeline_3d.py status
python3 pipeline_3d.py selecionar --prioridade 1_marco_iconico --com-foto --limite 15
```

### 2. Gerar a planta técnica e o contexto no mapa
```bash
python3 pipeline_3d.py plantas 25 220 226 242
```
Cada saída em `referencias/nano_banana/<slug>-planta.png` combina:
- **Painel esquerdo**: recorte `180×180 m` dos tiles `dados/{i}_{j}.png` com o polígono principal destacado, anexos realmente colados (`dist <= 0,6 m`), vizinhos separados em tracejado e seta **FRENTE** apontando para a via pública mais próxima (ignorando `highway=service`).
- **Painel direito**: planta técnica ampliada com dimensões projetadas no eixo da fachada, tags de telhado do OSM (`roof:colour`, `roof:shape`, `height`) e escala.

### 3. Gerar a folha 4 vistas no Nano Banana (3 referências)
```bash
python3 pipeline_3d.py brief 220
```
Sempre forneça **as 3 imagens juntas** ao Nano Banana (`image-generator`):
1. **Foto real** do local (`fotos_ref` em `cartografiasocial/public/media/...`)
2. **Planta/entorno** (`referencias/nano_banana/<slug>-planta.png`) — evita que o modelo invente pátios ou formatos errados
3. **Estilo do jogo** (`Cine-Arte-Posto-4.png`)

Salve o resultado em `referencias/nano_banana/<slug>.png` (grade `2×2`: frente, fundo, lateral e isométrica 3/4, luz diurna neutra, fundo `#e8e8e8`, sem árvores/carros/pessoas/texto).

### 4. Descrever o marco em `marcos_3d/<slug>.json`
A geometria usa escala real em metros no referencial local do prédio:

```json
{
  "id_cartografia": "220",
  "slug_asset": "cadeia-velha-casa-de-camara-e-cadeia",
  "titulo": "Cadeia Velha",
  "centro": [802.01, 506.22],
  "giro_graus": -72.92,
  "raio_visivel": 460,
  "raio_colisao": 38,
  "distancia_lod": 140,
  "excluir_pontos": [[802.01, 506.22]],
  "spawn": {
    "pos_local": [0, 29],
    "park_local": [-18, 36],
    "foto_frente_local": [0, 34],
    "foto_frente_altura": 4.5,
    "foto_iso_local": [42, 34],
    "foto_iso_altura": 22
  },
  "colisao": [
    {"tipo": "ret", "x": 0, "y": 0, "l": 49.5, "w": 35.9}
  ],
  "pecas": [ ... ]
}
```

#### Primitivas suportadas em `pecas`
| `tipo` | Principais campos | Uso típico |
|---|---|---|
| `bloco` | `x, y, z, l, w, h, cor, luz_frente?, rot_z?` | Volumes, degraus, torres, base, frontões retos |
| `cilindro` | `x, y, z0, z1, r0, r1, cor?, tex?, u_rep?, v_rep?, lados?` | Tambores (Aquário), pináculos (`r1=0`), colunas, esculturas |
| `anel` | `x, y, z0, z1, r_in, r_out, cor, lados?` | Bacias circulares, molduras |
| `ramo` | `a:[x,y,z], b:[x,y,z], r0, r1?, cor, lados?` | Cruzes, cumeeiras, jatos d'água, mastros |
| `telhado` | `forma: "hipped"|"gable"|"piramide", x0, x1, y0, y1, z0, z1, recuo?, tex?, cor?` | Telhados cerâmicos em 4 águas, 2 águas ou piramidais |
| `fachada` | `a, b, z0, z1, tex_parede?, cor_parede?, embasamento?, friso?, cimalha?, platibanda?, pilastras?, janelas?` | Paredes completas com molduras, ameias, janelas e sacadas |
| `painel` | `a, b, z0, z1, tex, off?, u0..v1?, luz?` | Portais, rosáceas, placas planas |
| `painel_curvo` | `x, y, r, z0, z1, ang0, ang1, tex, segs?` | Letreiro curvo em cilindro (ex.: Aquário de Santos) |
| `parede_escotilhas` | `a, b, z0, z1, esp, cor, qtd, raio` | Parede com vazados circulares reais |
| `frontao` | `forma: "triangular"|"ogival", x, y, z0, z1, largura, esp, cor, cor_borda?` | Frontões clássicos ou neogóticos |
| `agua` | `x0, x1, y0, y1, z, cor?, alfa?` | Espelho d'água translúcido (fontes) |

Qualquer peça aceita `"somente_perto": true` para nível de detalhe (LOD).

### Vegetação e terrenos irregulares

Ao carregar o mapa, o jogo descarta árvores cujo tronco (raio de 0,40 m) intercepta uma colisão dos marcos. Inclua anexos e escadas em `colisao`. Para liberar a vista de um acesso sem bloquear o jogador, use `"sem_arvores": [[0, 20, 3]]`. Cada tripla define X e Y locais e raio em metros. A filtragem preserva os arquivos originais da cidade.

Em plantas em U, coloque um ponto de `excluir_pontos` dentro da construção original. O centro geométrico pode ficar no pátio. A Frontaria usa o segmento de 22,6 m entre os vértices da rua como referência para a largura.

### 5. Compilar os marcos para o jogo
```bash
python3 pipeline_3d.py compilar
```
Isso gera:
- Texturas procedurais em `dados/marco-*.png`
- Código C++ em `marcos_gerados.h` (com 2 display lists/LOD por marco, colisão e filtro `excluir_pontos` para substituir volumes genéricos de `cidade.txt`)
- Atualização automática de `status_3d=ja_no_jogo` e `arquivo_modelo_3d=marcos_3d/<slug>.json` no `locais_cartografia_3d.csv`. O compilador só marca `status_nano_banana=concluido` quando a folha PNG existe.

### 6. Compilar, testar e inspecionar visualmente
```bash
python3 pipeline_3d.py validar
```
Executa em sequência:
- `make santos` (nativo SDL2/OpenGL, `-Wall -Wextra`)
- `make teste` (testa colisão, spawn livre e gera `/tmp/marco-<slug>-frente.png` e `/tmp/marco-<slug>-iso.png` para **todos** os marcos)
- `make teste-grafico` (valida compatibilidade GLES3 / WebGL 2)

Sempre abra as capturas `/tmp/marco-*-frente.png` e `/tmp/marco-*-iso.png` para conferir alinhamento com ruas, ausência de z-fighting e silhueta fiel à folha do Nano Banana.

## Desempenho

`make teste-grafico` visita todos os marcos JSON pelo atalho Z em GLES 3 a 960 × 540. Após um quadro de aquecimento, mede 12 quadros por local e informa os FPS e os triângulos enviados no último quadro da cena inteira. O resultado depende do renderizador.

Na versão WebGL, abra a página com `?desempenho` para registrar no console do navegador, a cada segundo, FPS, triângulos do quadro e tamanho da memória linear WASM. Esse tamanho indica a capacidade alocada e exclui a memória da GPU e do JavaScript.

## Atalhos no jogo

| Tecla | Ação |
|---|---|
| `O` | Cine Arte Posto 4 (`cine_arte.h`) |
| `Y` | Museu de Pesca (`museu_pesca.h`) |
| `Z` | Percorre em sequência todos os marcos gerados pela pipeline (`marcos_gerados.h`) |

## Marcos incluídos pela pipeline atual

1. **`#25` Fonte do Sapo** — `marcos_3d/fonte-do-sapo.json` (Aparecida)
2. **`#220` Cadeia Velha** — `marcos_3d/cadeia-velha-casa-de-camara-e-cadeia.json` (Centro Histórico)
3. **`#226` Aquário Municipal** — `marcos_3d/aquario-municipal.json` (Ponta da Praia)
4. **`#242` Basílica de Santo Antônio do Embaré** — `marcos_3d/basilica-de-santo-antonio-do-embare.json` (Embaré)
5. **`#107` Casa da Frontaria Azulejada** — `marcos_3d/casa-da-frontaria-azulejada.json` (Centro)
6. **`#234` Casa do Trem Bélico** — `marcos_3d/casa-do-trem-belico.json` (Centro)
7. **`#51` Biblioteca Municipal Mário Faria** — Aparecida
8. **`#108` Estação do Bonde Histórico de Santos** — Valongo
9. **`#230` Deck do Pescador** — Ponta da Praia
10. **`#231` Catedral de Santos** — Centro
11. **`#238` Teatro Coliseu** — Centro
12. **`#77` Estátua de Iemanjá** — Praça Luiz La Scala, Ponta da Praia
13. **`#79` Estátua de Zito** — Vila Belmiro
14. **`#245` O Portuário** — Outeirinhos
15. **`#223` Escultura 100 Anos da Imigração Japonesa** — Novo Quebra-Mar
16. **`#224` Memorial dos 500 Anos** — Ilha Porchat
17. **`#243` Monumento Mães de Maio** — Praça Domingos Aulicino

*(Além de `#83` Cine Arte Posto 4 e `#222` Museu de Pesca, integrados anteriormente em headers dedicados.)*

> **Nota sobre folhas do Nano Banana (`referencias/nano_banana/<slug>.png`)**: na execução atual do lote (`#25`, `#220`, `#226`, `#242`), as 4 plantas reais foram geradas normalmente, mas as 4 chamadas ao `image-generator` retornaram `HTTP 429 RESOURCE_EXHAUSTED` (cota temporariamente esgotada). Por isso os modelos declarativos foram construídos diretamente a partir das fotos reais + plantas de `dados/cidade.txt` e o CSV mantém `status_nano_banana=pendente` nesses 4 itens. Quando a cota restabelecer, basta rodar `python3 pipeline_3d.py brief <id>` para gerar as folhas 4 vistas correspondentes.

## Telhados côncavos
A função `telhadoPoligono()` em `paisagem.h` usa **ear-clipping 2D** em vez de `GL_POLYGON`, evitando que prédios côncavos vizinhos (ex.: formato em U) preencham o pátio interno com uma laje reta.

## Jardim do Museu de Pesca e Deck do Pescador

O atalho Y leva ao jardim. De costas para o museu, atravesse a Avenida Rei Pelé e siga um pouco à direita até a abertura da mureta. O atalho Z também inclui o acesso ao deck.

O jardim fica em `museu_pesca.h`. A captura `/tmp/museu-jardim.png` mostra os canteiros e os caminhos. A abertura da orla fica em `muretas.h`. O modelo do deck usa a posição do CSV e proporções aproximadas da foto. Cada entrada de `pisos_sobre_agua` contém centro X, centro Y, largura e profundidade em metros locais. Esses retângulos liberam apenas a travessia da água. Os guarda-corpos usam colisões próprias. Ao mover o acesso, ajuste também a abertura na mureta.

## Fonte do Sapo (#25)

O JSON define implantação, câmeras e colisões. A peça `fonte_sapo` usa `fonte_sapo.h` para a geometria da bacia, a estatuária e os jatos. A parte fixa usa listas de desenho. A animação recebe o tempo do jogo e funciona dentro da distância de detalhe. O teste gera também `/tmp/fonte-esculturas.png`.

A [Prefeitura de Santos](https://www.santos.sp.gov.br/?q=node/147216) descreve a revitalização de 2022, os quatro sapos, os peixes entrelaçados e os 128 bicos. A [vista aérea](https://www.santos.sp.gov.br/static/files_www/styles/x-large/public/field/image/galeria/img-20220127-wa0112.jpg?itok=fvPgeb52) orientou o contorno e o passeio. A [vista lateral](https://www.santos.sp.gov.br/static/files_www/styles/newspagemodal/public/field/image/fonte1.jpg) orientou as cores e a peça central. As medidas e a distribuição de 24 bicos por anel e 16 por fileira são estimativas visuais. O jorro da taça é um efeito separado.

## Marcos de marcação local

O modelo `marcos_3d/maclixo-praia.json` corresponde à segunda marcação em `marcacoes.txt` (X 2926,43 e Y 5537,33). O rumo de 210,6° do marcador equivale a giro local de 30,6° para a frente +Y. A fachada e o quiosque foram aproximados a partir das duas fotos fornecidas. As retiradas de pedidos continuam na unidade do Gonzaga.

Modelos locais sem `id_cartografia` entram no fim da sequência de Z em ordem de arquivo. Eles não acrescentam nem modificam registros no CSV.

## Esculturas

As peças `iemanja`, `zito` e `portuario` usam perfis e volumes de `esculturas.h` e `volume_oval.h`. As placas têm inscrições resumidas para leitura em jogo. O formato, as poses e as cores são interpretações das fotos do acervo. A [Prefeitura de Santos](https://www.santos.sp.gov.br/?q=noticia%2Femocao-marca-entrega-de-estatua-e-carreata-no-dia-de-iemanja-em-santos) descreve Iemanjá como uma sereia de cerca de dois metros com pintura em tons de cobre.

Os três modelos conservam `excluir_pontos` vazio para preservar imóveis próximos. Na Vila Belmiro, as medidas automáticas da edificação não servem como dimensões da estátua de Zito.

## Monumentos de Santos e São Vicente

As peças de `monumentos.h` usam as coordenadas locais dos respectivos arquivos JSON.

- `imigracao` desenha a escultura de Tomie Ohtake em curvas cúbicas. A [Prefeitura de Santos](https://www.santos.sp.gov.br/?q=node/169789) informa 20 m de comprimento e 15 m de altura. A profundidade da fita foi estimada pelas fotos.
- `maes` reúne as 11 silhuetas e os seis buquês descritos pela [Prefeitura de Santos](https://www.santos.sp.gov.br/?q=noticia%2Fmonumento-em-homenagem-as-maes-de-maio-e-inaugurado-na-zona-noroeste-de-santos). A abertura voltada para a rampa permite entrar na roda.
- `memorial` representa o [mirante de Oscar Niemeyer na Ilha Porchat](https://www.turismo.sp.gov.br/sec_turismo/noticias/memorial%2B500%2Banos%2Boscar%2Bniemeyer%2Brevitalizado). O centro do modelo fica cerca de 10 m à frente da coordenada do CSV para acomodar o piso na malha de relevo de 32 m. A altitude e a vista são aproximações do mapa do jogo. O teste cobre a passagem sob a casca, a colisão do parapeito e a vista da entrada em `/tmp/memorial-entrada.png`.

## Lote 2: lugares da cartografia

`lugares_lote2.py` gera os 13 modelos deste lote (`python3 lugares_lote2.py <slug>...`, depois `python3 compilar_marcos.py`). Cada função reúne as malhas, as colisões e os pontos de visita de um lugar. Funções comuns: `casa`, `galpao`, `quadra`, `piscina`, `carro`, `sentado`, `prisma_poli` e `plantar`, que troca as árvores de `dados/cidade.txt` dentro de um polígono.

- **Árvores `fixa:especie`:** ficam no lugar mesmo dentro de um círculo `sem_arvores`, que também abre clareira na mata dos morros.
- **`escala_uv` negativa:** projeta a textura vista de cima, em metros. Use em pisos.
- **`pisos_sobre_agua`:** retângulos `[x, y, comprimento, largura]` onde se anda sobre a água.
- **Chão afundado:** `pista_palmares.py` grava as malhas do bowl e `pistas_geradas.h`. `pistas.h` recorta o chão e dá a cota por onde se anda.

### Vista de cima

Lugares abertos são conferidos com o satélite CBERS-4A/WPM (INPE, CC BY 4.0), cenas de 2024-05-29 e 2026-01-08, com 2 m por ponto. As imagens servem só de consulta e não entram no jogo.

### O que é aproximado

As alturas, os fundos e os interiores são estimados quando nenhuma foto os mostra. As piscinas do Complexo Rebouças estão em posição provisória. A Praça Palmares reúne os registros 84, 215 e 235 da cartografia.

## Lote 3: comércio, terreiro, Arte no Dique, postos da orla e Pinacoteca

`lugares_lote3.py` gera os modelos deste lote (`python3 lugares_lote3.py <slug>...`, depois `python3 compilar_marcos.py`).

- **Postos de salvamento:** a função `posto` desenha os Postos 1, 2, 3 e 5 a partir do comprimento, da largura do bloco da frente e do fundo, da placa e dos sanitários. O Posto 7 tem desenho próprio. Do Posto 1 não há foto: ele repete o desenho dos outros no contorno do mapa.
- **Pinacoteca:** `guarda_anel` faz a balaustrada vazada de argolas e `banco_curvo` faz os bancos do jardim. O modelo anterior está em `marcos_3d/versoes/pinacoteca-benedicto-calixto/antiga-1.json`.
- **Fachadas supostas:** Clube do Choro, andar de cima do Infinity Brechó, fundos do Arte no Dique e da Pinacoteca.

## Lote 4: monumentos do Gonzaga e da orla

`lugares_lote4.py` faz o Monumento aos Andradas, o leão e a onça do Gonzaga, Vicente de Carvalho, o relógio de sol, Saturnino de Brito, Martins Fontes, Cristóvão Colombo e os Imigrantes Japoneses. Nenhum deles está no CSV da cartografia.

As esculturas usam `esculpir.py`, que junta cápsulas, elipsoides e blocos com emenda macia e tira a malha por marching cubes. Precisa de scikit-image. O parâmetro `passo` é o tamanho do detalhe em metros: metade do passo dá quatro vezes mais triângulos.

O Monumento aos Andradas antigo, que ficava em `ana_costa.h`, saiu para não aparecer em dobro.

`jardim_jose_menino.py` completa o gramado da orla entre o Emissário e o canal 1 em `dados/grama.bin`. Rode depois de `grama.py`, se ele for usado de novo.

### O que é aproximado

As posições de Martins Fontes, Colombo, da onça e dos Imigrantes Japoneses. As de Saturnino de Brito, Vicente de Carvalho e do relógio de sol vêm do OpenStreetMap. Os rostos são simplificados, e as alturas de Vicente de Carvalho e de Saturnino foram estimadas pelas fotos.

Referências: fotos do Novo Milênio e da Prefeitura de Santos, só para consulta; posições do OpenStreetMap e do Overture Maps.

## Lote 5: monumentos da orla da Aparecida e do canal 6

Tamandaré, Os Imigrantes, Santos Dumont, João Otávio dos Santos e O Pneu Furou, em `lugares_lote5.py` (usa `esculpir.py`).
Medalhas, lapelas e galões são esculpidos à parte, em malha mais fina, e assentados no corpo com `pousa`.

São aproximados: os rostos, o texto das placas e a posição de Os Imigrantes, Santos Dumont e João Otávio, estimada pela rua em frente. O Pneu Furou ficou ao lado da ciclovia do jogo, não no meio dela.

## Lote 6: Quilombo do Pai Felipe, jardim do Aquário e Expedicionários

Em `lugares_lote6.py`: Quilombo do Pai Felipe (111), Duque de Caxias, Fábio Montenegro e Monumento aos Expedicionários.
O CSV punha o Pai Felipe num ponto arredondado do Gonzaga. O lugar foi para o sopé do Monte Serrat, nos fundos da garagem da CET, como descreve a Prefeitura.

São aproximados: os rostos, o ponto exato do Pai Felipe e dos Expedicionários, o galpão do pátio e o medalhão da FEB.

## Lote 7: Quilombo do Jabaquara e Morro do Voturuá

`lugares_lote7.py` faz os dois lugares; `lugares_lote6.py` também mudou (gramado inteiro dos Expedicionários e sem a árvore que cobria o Duque de Caxias).

- **Quilombo do Jabaquara:** muro, calçada, escada e pedra seguem as fotos, mas os desenhos são próprios. A escada e a pedra ficaram na ponta oeste do muro, porque um prédio do mapa ocupa o outro lado.
- **Morro do Voturuá:** a clareira segue o satélite CBERS-4A e a estação fica no ponto do OpenStreetMap. São aproximados a fachada da estação, as torres e a posição das pessoas e das velas. Os cabos cobrem só os primeiros 200 m da descida.

## Lote 8: Praça Olímpio Lima e pisos dos marcos

`lugares_lote8.py` faz a Praça Olímpio Lima a partir de onze fotos da Prefeitura. O contorno é o do mapa; o desenho dos canteiros e a posição de cada equipamento são aproximados.

**Pisos:** um marco cujo piso fica acima do chão da cidade declara `"pisos": [{"borda": [[x, y], ...], "z": 0.12}]` no JSON, no eixo local e com contorno convexo. `compilar_marcos.py` grava `pisos_gerados.h`, e `terreno::alturaSolo` usa essa cota, para os pés não afundarem. Vale o primeiro contorno que contém o ponto. O Quilombo do Jabaquara, o Morro do Voturuá e a Praça Olímpio Lima usam.

## Lote 9: escolas e Aquário

`lugares_lote9.py` faz cinco escolas e `lugares_lote10.py` refaz o Aquário.

- **Escolas:** a frente segue as fotos e os volumes seguem o contorno do mapa. Pátios, fundos, árvores e o ponto exato do Lamec são estimados.
- **Aquário:** o contorno é o do OpenStreetMap. A posição de cada volume, os telhados, os murais e o pórtico seguem fotos aéreas e de quatro lados, anteriores à reabertura de dezembro de 2026. São aproximados as alturas, o miolo técnico entre os prédios e o jardim. Os murais são desenhos próprios. O modelo anterior está em `marcos_3d/versoes/aquario-municipal/antiga-1.json`.
- **Grama:** os tufos não nascem mais dentro dos `pisos` declarados pelos marcos (`gramado.h`).

## Lote 10: Colégio Canadá, Lourdes Ortiz e malhas como dados

`lugares_lote11.py` faz as duas escolas.

- **Colégio Canadá:** a frente segue a foto do inventário de estilos do Condepasa e três fotos do Novo Milênio. A planta em E segue o telhado visto no satélite CBERS-4A. Laterais, fundos e pátio são supostos.
- **Lourdes Ortiz:** a frente segue duas fotos do Novo Milênio, de 2007, anteriores à reforma de 2011. Telhado, laterais e fundos são supostos.
- **Malhas:** `compilar_marcos.py` grava as malhas em `dados/marcos.bin`, e `marcos_malhas.h` guarda só os nomes. O jogo lê o arquivo no primeiro desenho e confere a soma de verificação. Recompile o jogo sempre que rodar `compilar_marcos.py`. O arquivo está em `WEB_DADOS`.
- **Emília Maria Reis:** falta confirmar o ponto. O CSV a põe no mesmo quarteirão da Primo Ferreira.

## Gente dos lugares

Os modelos não levam mais pessoas nem cães parados. `em_pe`, `sentado` e `cachorro` só anotam quem fica no lugar, na lista
`gente` de `marcos_3d/<slug>.json`, e `compilar_marcos.py` junta tudo em `dados/gente.txt`, uma linha por pessoa:

    slug x y z giro pose objeto camisa calca pele

Posição e giro são do eixo local do lugar (giro 0 olha para +Y) e `z` é o piso sob a pessoa. `pose` é `em_pe`, `sentado`, `tocando`
ou `cao`; `-` deixa o jogo escolher. Cadeira, mesa, estante e caixa de som ficam no modelo. O que a pessoa segura fica por conta do jogo.
Em lugar novo, anote a gente com essas funções e não crie figura na malha.

## Lugar em rua inclinada

Quando o relevo varia mais de meio metro no terreno, monte o lugar num platô: some a altura às malhas e aos painéis, desça a base até
o chão mais baixo e marque os `pisos` com `"plano": true`, para a cota valer a partir do centro. Exemplo: `paulo_gomes`, em `lugares_lote12.py`.

## Lote 11

`lugares_lote12.py`: Escola Paulo Gomes Barbosa (Av. Waldemar Leão, Jabaquara). O elenco fica em `dados/moradores.txt`.

## Lote 12: Escola Verde e entorno conferido de cima

- **Escola Verde** (`lugares_lote13.py`): duas fotos e duas isométricas do projeto, enviadas pela pessoa. Medidas tiradas das isométricas; o fundo do lote foi encurtado cerca de 15% para caber na quadra. Interior dos andares não modelado.
- **Praça da Independência** (`lugares_lote14.py`, chamada por `lugares_lote4.py`): canteiros, patamar com degraus, ilhas e postes por foto aérea da Prefeitura. As quatro piscinas que `ana_costa.h` desenhava não existem lá e saíram.
- **Praça dos Expedicionários:** caminhos, árvores, banca e bicicletário por foto da Prefeitura; gramado e trilhos do VLT na faixa verde do CBERS-4A, só no trecho ao lado da praça.
- **Pai Felipe, Jabaquara e Olímpio Lima:** cobertura do pátio maior, copas de árvores onde o satélite mostra mata, um prédio estimado retirado no Jabaquara.
- **Postos 2, 3, 5 e 7:** a posição confere com o satélite, com folga de uns 5 m entre cenas. No Posto 1 a imagem não permite confirmar.
- Regra: todo lugar externo é conferido no satélite, no mapa aberto e em fotos antes de ser entregue, e a imagem de entrega leva a vista de cima.

## Lote 13: Hospital dos Estivadores e UPAs

`lugares_lote15.py` faz o Hospital dos Estivadores, a UPA Zona Leste (com a praça redonda dos fundos), a UPA Central e a UPA Zona Noroeste, pelas fotos da pessoa e da Prefeitura.

- **Posição:** os pontos do CSV desses quatro lugares ficam a cerca de 1 km dos prédios. A posição veio do endereço da Prefeitura, do OpenStreetMap (hospital) e do Overture Places (UPAs). Conferir o endereço das outras unidades de saúde antes de modelar.
- **Aproximado:** alturas, fundos e laterais sem foto. A quadra coberta da praça da UPA Zona Leste é suposição a partir do telhado branco do satélite.
- **Mapa:** um prédio de 45 m ao norte do hospital, que não aparece nas fotos aéreas, passou a ter 7 m em `dados/cidade.txt`.
- **Texturas repetidas:** painel com `u` ou `v` maior que 1 exige a textura marcada como `True` em `compilar_marcos.py`.

## Lote 14: policlínicas

`lugares_lote16.py` faz as policlínicas da Ponta da Praia (com a Praça 1º de Maio), Embaré (com a Praça Coronel Fernando Prestes), Conselheiro Nébias, Gonzaga e Vila Mathias, pelas fotos da pessoa.

- **Posição:** OpenStreetMap (Ponta da Praia e Embaré) e número da rua no Overture Places. O lote exato da Conselheiro Nébias, 457, foi escolhido pelo pátio claro e pelo prédio alto ao sul, vistos no satélite.
- **Aproximado:** alturas, fundos e laterais. Piscina, quadras e coberta das praças são lidas do satélite de 2 m.
- **Cubo sem fundo:** `cubo` não desenha a face de baixo. Em peça suspensa vista de baixo, use `sob`.

## Lote 15: morros, Jabaquara e Instituto da Mulher

`lugares_lote17.py` faz as policlínicas Monte Serrat, Nova Cintra e Jabaquara e o Instituto da Mulher e Gestante, vizinho da Policlínica Conselheiro Nébias.

- **Morro:** a camada de mata sobe até 5 m sobre o chão e cobre o modelo. Os círculos de `sem_arvores` abrem a clareira; as árvores `fixa:` continuam. O piso do pátio segue a rampa do terreno com `manto`.
- **Degraus:** cada degrau da Jabaquara é um item de `pisos`, para o personagem subir andando.
- **Acesso:** as portas entram em `passeios`, no `--teste` de `main.cpp`, que confere se dá para chegar a pé.
- **Posição do CSV:** as unidades de saúde da lista 285 a 344 costumam estar cerca de 1.040 m a oeste do lugar certo. Os outros lugares já feitos conferem com o endereço.
