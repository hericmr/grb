# Como contribuir

1. Abra uma issue antes de uma mudança grande, para combinar o caminho.
2. Crie um branch a partir de `main`, com um assunto só.
3. Rode os testes abaixo e abra um pull request dizendo o que mudou e como você testou. Em mudança visual, junte uma imagem de antes e outra de depois.

## Regras

**Desempenho.** Nenhuma versão pode ser mais lenta que a v.33, e um pull request não pode ser mais lento que o `main`. O jogo já é limitado pela placa de vídeo. Carro, efeito ou lugar novo que pesar não entra.

**Origem.** Só entram modelos, sons e texturas com licença que permita redistribuir. Acrescente autor, link e licença em `CREDITOS.md` no mesmo pull request. Não use:

- arquivos ou código dos jogos GTA, nem de projetos que os recriam;
- cartazes, logotipos e músicas de terceiros;
- imagens do Google Maps, do Google Earth ou do Street View;
- ortofotos do Estado como textura (servem só de consulta).

Ao contribuir, você aceita publicar o seu código sob a licença MIT e a sua arte sob a CC BY 4.0.

**Dados pessoais.** Nada de telefone, e-mail, placa de carro real ou rosto identificável, nem em textura. Senhas e chaves também não.

**Partida salva e salas.** Se mudar o formato da partida salva ou as mensagens entre jogadores, avise no pull request.

## Testes

| Comando | O que confere |
|---|---|
| `make teste` | Jogo nativo, sem abrir janela |
| `make teste-grafico` | Desenho em OpenGL ES |
| `make teste-carro` | Física dos veículos |
| `make teste-policia`, `teste-fluxo`, `teste-cidade` e outros | Um sistema por vez (lista no `Makefile`) |
| `make teste-js` | Ajuste de resolução do navegador |
| `python3 web/teste-menu.py` e outros `web/teste-*.py` | O jogo no Chromium, com Playwright, depois de `make webgl` |

Os testes de navegador pedem `pip install playwright` e `playwright install chromium`.

## Medir a velocidade

Gere um pacote do `main` e outro do seu branch com `make pages`, guardando cada `dist/GRB-web.zip` com outro nome. Depois:

```bash
python3 web/comparar.py antes.zip depois.zip 15
```

As versões se alternam na mesma janela. Rode em um computador com placa de vídeo, sem outros programas pesados, e cole o resultado no pull request. Diferenças menores que a variação entre as voltas não contam.

## Dados gerados

`dados/` já vem pronto. Mude o programa Python que gera o arquivo, não o arquivo. Para refazer um dado:

```bash
make REGERAR=1 dados/fluxo.bin
```

As regras estão em `dados.mk`. Alguns programas pedem originais que não vêm no repositório: modelos 3D (links em `CREDITOS.md`) ou bases de mapa grandes. Depois de mexer em `marcos_3d/`, rode `python3 compilar_marcos.py`.

## Estilo

Código, comentários e textos do jogo em português. Siga o estilo do arquivo que você está mudando.
