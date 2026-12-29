# Edifício Estuário • Rua Imperatriz Leopoldina, 7

Na edição Linux GRB Frota, F6 ao volante, fora de perseguição, posiciona o jogador na rua. A edição Frota contém o teste --teste-estuario. A implementação compartilhada está em estuario.h e estuario_dados.h.

## Referências e estimativas

O modelo local dossie_desperdicio_de_agua/coletor-3d.html inclui os contornos [234734952](https://www.openstreetmap.org/way/234734952) e [1560520330](https://www.openstreetmap.org/way/1560520330) de [OpenStreetMap e colaboradores](https://www.openstreetmap.org/copyright). Traz alturas de 38 e 21,71 m, 14 e 8 pisos e uma caixa de 10.000 litros na cobertura. A posição foi alinhada ao primeiro vértice original do GRB. O jogo representa o exterior. O volume do tanque é visual e não simula o sistema hidráulico.

[Referência com endereço](https://www.quintoandar.com.br/condominio/edificio-estuario-ponta-da-praia-santos-rp0gso36xk) e [foto analisada](https://www.quintoandar.com.br/img/xlg/894453075-090-389.824710248968820231213135047.jpg). Os percentis 78 e 18 dos pixels de tons quentes dão aproximações de luz e sombra usadas na parede e frisos. Não identificam tinta específica. As janelas não apresentaram periodicidade suficientemente consistente. O desenho estima um módulo a cada 3,05 m. A marquise, os aparelhos de ar, as esquadrias e os acabamentos são interpretações.

## Automação local

Com Python, NumPy e OpenCV, execute na pasta Santos3D

    python3 localizar_fachadas.py --alvo 3335 6302
    python3 gerar_estuario.py --foto fachada.jpg
    python3 gerar_estuario.py --saida /tmp/estuario_dados.h

A primeira linha pesquisa os vídeos importados pelo Santos3D-Coletor usando o GPS, direção e inclinação do aparelho. Aceita outra pasta de coletas como argumento. Uma câmera apontada para o ponto ainda pode estar obstruída. O algoritmo de tons quentes foi ajustado para este prédio. Um período em pixels indica repetição visual, não uma contagem de janelas. A segunda linha analisa uma foto local. A terceira reproduz os contornos com as cores salvas. Para testar novas cores sem substituir o jogo, combine --foto e --saida com um arquivo temporário. A geometria depende do HTML local ou do caminho fornecido com --modelo.
