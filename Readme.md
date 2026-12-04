# INF0413 - Seminário

## Título do Seminário
**Ray tracing: do ruído à imagem limpa**<br>
Filtragem espacial clássica como alternativa ao aumento de amostras na renderização por Monte Carlo

## Equipe:
202503998 - Felipe Brito Albernaz<br>
202504011 - João Vítor Fernandes Ferreira<br>
202504002 - Gustavo de Almeida Leite<br>
202504020 - Mateus Nery Bailao

## Apresentações
1. Prévia da proposta (06/11/2026): [link]<br>
2. Checkpoint 1 — Introdução e metodologia preliminar (13/11/2026): [link]<br>
3. Checkpoint 2 — Resultados parciais e avaliação (27/11/2026): [link]<br>
4. Checkpoint 3 — Projeto com resultados alcançados (04/12/2026): [link]

## Resumo
O ray tracing estima a luz de cada pixel pela média de amostras aleatórias, no método de Monte Carlo, e com poucas amostras por pixel a imagem fica ruidosa. Reduzir o ruído pela metade exige quatro vezes mais amostras, o que torna a qualidade cara em tempo de renderização. Investigamos se filtros espaciais clássicos de Processamento Digital de Imagens, aplicados a renders com poucas amostras, compensam mais do que renderizar com mais amostras. Inspirados no protocolo de Li, Wu e Chuang (2012), renderizamos duas cenas no Blender Cycles com 1, 4, 16 e 64 amostras por pixel, cinco seeds cada, e geramos referências de 4096 amostras. Aplicamos os filtros gaussiano, mediana e bilateral com parâmetros calibrados numa imagem separada e congelados, e medimos MSE, PSNR, SSIM e o custo de renderização e filtragem. Comparamos cada imagem filtrada com uma imagem sem filtro renderizada de fato no mesmo tempo, com uma margem para a diferença de tempo medida, e coletamos a percepção da turma por um formulário, com 27 respostas. Pelo SSIM, o gaussiano e o bilateral compensaram de 4 a 64 amostras nas duas cenas, mas com 1 amostra a vantagem não resistiu à margem de tempo. Pelo PSNR, filtrar compensou na primeira cena só com 16 amostras e na segunda cena em mais casos, e a mediana, que nesta implementação custou o tempo de cerca de 60 amostras, compensou em menos casos que os outros dois filtros. Na turma, o único mais votado sem empate, a mediana em 16 amostras, coincidiu com o melhor PSNR; nas outras perguntas houve empate. Concluímos que filtrar compensa ou não conforme a métrica e a cena: a vantagem é robusta para a estrutura da imagem a partir de 4 amostras, mas frágil para o erro pixel a pixel.

## Introdução

**Motivação**

Imagens sintéticas realistas estão presentes no cinema, nos jogos, na arquitetura e no design de produtos. Para produzi-las, o ray tracing simula o caminho da luz: para cada pixel, a câmera lança raios na cena, e cada raio sorteia um caminho pelas superfícies para estimar quanta luz chega até ali. A cor do pixel é a média dessas estimativas, o que torna a renderização um processo de integração por Monte Carlo (KAJIYA, 1986; PHARR; JAKOB; HUMPHREYS, 2023).

Com poucas amostras por pixel, a média varia muito de um pixel para o vizinho, e a imagem fica coberta de ruído. O erro típico cai com 1/√N, em que N é o número de amostras: cortar o ruído pela metade exige quatro vezes mais amostras e, portanto, muito mais tempo. Por isso, mesmo com hardware mais potente, renderizar sem ruído continua caro.

Do ponto de vista de Processamento Digital de Sinais e Imagens, cada pixel é uma amostra de um sinal contínuo, e o ruído de Monte Carlo é um sinal indesejado somado à imagem. Como cada pixel é sorteado de forma independente, o ruído se espalha pelas frequências espaciais e tende a predominar nas altas, onde também estão as bordas e os detalhes finos. Isso abre uma alternativa ao aumento de amostras: renderizar com poucas amostras e reduzir o ruído depois, com filtragem espacial, aceitando o risco de borrar detalhes reais.

**Revisão bibliográfica**

*Fundamentos da renderização.* Kajiya (1986) formulou a equação de renderização e mostrou que sua solução por Monte Carlo produz imagens corretas em média, mas com variância que aparece como ruído. Pharr, Jakob e Humphreys (2023) detalham a implementação do ray tracing baseado em física, incluindo a amostragem dos pixels e a reconstrução da imagem.

*Filtragem espacial.* Marques Filho e Vieira Neto (1999) e Gonzalez e Woods (2008) apresentam os filtros espaciais clássicos de suavização, como o gaussiano (média ponderada) e a mediana (filtro de ordem, eficaz contra ruído impulsivo), além das métricas de erro MSE e PSNR. Tomasi e Manduchi (1998) propuseram o filtro bilateral, que pondera os vizinhos pela distância espacial e pela diferença de cor, suavizando regiões homogêneas sem atravessar bordas.

*Redução de ruído em Monte Carlo.* Zwicker et al. (2015) revisam os métodos de amostragem adaptativa e reconstrução usados para reduzir o ruído da renderização. Dammertz et al. (2010) usam um filtro guiado por informações extras da cena (normais e profundidade) para preservar bordas em tempo interativo. Li, Wu e Chuang (2012), trabalho que tomamos como espelho metodológico, avaliam filtros gaussianos e bilaterais sobre renders com poucas amostras, comparando-os com uma imagem sem filtro e com uma referência de 4096 amostras, com parâmetros fixos e em análise de qualidade por custo. Um de seus resultados motivou este trabalho: o método com filtros gaussianos apresentou erro baixo e, mesmo assim, produziu imagens borradas.

*Avaliação da qualidade.* Wang et al. (2004) propuseram o SSIM, que compara a estrutura local das imagens em vez do erro pixel a pixel. Whittle, Jones e Mantiuk (2017) analisam como medir o erro em imagens de Monte Carlo e recomendam referências com, pelo menos, dez vezes mais amostras do que as imagens avaliadas, além de relatar como a referência foi gerada.

**Objetivos**

*Objetivo geral:* avaliar se filtros espaciais clássicos de Processamento Digital de Imagens permitem obter, com poucas amostras por pixel, imagens próximas de uma renderização de alto custo, e a que custo computacional.

*Objetivos específicos:*
- Reproduzir, em escala de disciplina, o protocolo de avaliação de Li, Wu e Chuang (2012) com o Blender Cycles.
- Medir como o erro da imagem sem filtro diminuiu com o número de amostras e comparar com a relação teórica de 1/√N.
- Comparar os filtros gaussiano, mediana e bilateral em cada nível de amostragem, por métricas numéricas (MSE e PSNR) e estruturais (SSIM).
- Relacionar a qualidade obtida ao custo total de renderização e filtragem, inclusive em tempo igual.
- Comparar as métricas com a percepção visual da turma.
- Identificar em quais condições filtrar compensa mais do que aumentar as amostras.

## Metodologia

**Conjunto de dados (*Dataset*)**

As imagens foram geradas pela própria equipe no Blender (motor Cycles), em 960 × 540 e PNG de 16 bits.
- **Cena 1:** caixa de Cornell com piso xadrez, parede de tijolos, esfera de vidro, esfera metálica e uma luz de área pequena.
- **Cena 2:** mesma estrutura, com outras posições, materiais, texturas e duas luzes coloridas.

| Imagem | Amostras por pixel (SPP) | Seed | Uso |
| --- | --- | --- | --- |
| Testes | 1, 4, 16 e 64 | 0 | imagens avaliadas e formulário |
| Repetições | 1, 4, 16 e 64 | 3 a 6 | variação entre seeds |
| Ponto extra | 256 | 0 e 3 a 6 | completa a curva sem filtro |
| Calibração | 16 | 2 | escolha dos parâmetros dos filtros |
| Referência | 4096 | 1 | comparação das métricas |

Denoiser e amostragem adaptativa ficaram desligados. A análise exploratória (histogramas e mapas de erro) foi feita no Checkpoint 2.

**Modelos**

| Componente | Tecnologia |
| --- | --- |
| Renderização | Blender 5.3 (Cycles, OptiX), 2 × NVIDIA RTX 5070 Ti |
| Filtros (CPU Intel Core Ultra 5 245KF) | gaussiano σ = 0,75 e mediana 3 × 3 (SciPy); bilateral σ espacial = 3 e σ cor = 0,3 (OpenCV) |
| Métricas | scikit-image, em Python |

Os parâmetros foram escolhidos no Checkpoint 2, pelo maior SSIM na imagem de calibração (32 combinações testadas), e congelados.

**Métricas**

- **Quantitativas:** MSE, PSNR e SSIM contra a referência, e custo total (render + filtro).
- **Tempo igual:** cada imagem filtrada é comparada com uma imagem sem filtro renderizada com as amostras que o filtro custa, mais uma margem pela variação do tempo medido (+7 amostras na cena 1 e +12 na cena 2). O filtro vence quando vence nas 5 seeds. Duas sessões de tempo da cena 2 saíram lentas, sem causa identificada, e foram refeitas.
- **Qualitativas:** recortes das regiões difíceis e voto da turma, em formulário anônimo, com letras embaralhadas e sem nomes de filtros. Até 2 votos de diferença contam como empate.

**Fluxograma**

![Fluxograma do projeto](chk3/figuras/fluxograma.png)

## Resultados

Os resultados parciais do Checkpoint 2, medidos num Apple M5, estão em [`chk2/`](chk2/). Os resultados abaixo são os finais.

**As 16 condições: PSNR (dB) / SSIM, média de 5 seeds**

| Cena 1 | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| 1 SPP | 19,25 / 0,457 | 24,85 / 0,742 | 22,48 / 0,773 | 21,16 / 0,673 |
| 4 SPP | 24,40 / 0,616 | 29,52 / 0,863 | 28,47 / 0,855 | 27,71 / 0,891 |
| 16 SPP | 29,71 / 0,786 | 32,09 / 0,933 | 32,92 / 0,939 | 32,58 / 0,959 |
| 64 SPP | 35,20 / 0,908 | 32,98 / 0,962 | 34,87 / 0,971 | 35,56 / 0,978 |

| Cena 2 | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| 1 SPP | 18,54 / 0,392 | 25,09 / 0,727 | 23,02 / 0,731 | 20,73 / 0,583 |
| 4 SPP | 24,31 / 0,588 | 31,47 / 0,868 | 30,19 / 0,867 | 29,08 / 0,876 |
| 16 SPP | 29,78 / 0,780 | 36,04 / 0,945 | 35,35 / 0,943 | 33,78 / 0,954 |
| 64 SPP | 35,66 / 0,914 | 38,72 / 0,976 | 39,24 / 0,976 | 35,94 / 0,969 |

**Comparação visual (4 SPP)**

![Recortes com 4 SPP](chk3/figuras/recortes_04spp.png)

A mediana remove os pontos brilhantes isolados e o bilateral mantém as bordas dos tijolos (SSIM local 0,944, contra 0,894 do gaussiano).

**Erro sem filtro**

![MSE em log-log](chk3/figuras/loglog_mse.png)

O MSE caiu com inclinação de −0,90 em escala log-log; a teoria prevê −1.

**Tempo igual**

![Tempo igual com margem](chk3/figuras/tempo_igual.png)

O gaussiano custa o tempo de 5 a 6 amostras, o bilateral de 3 e a mediana de 53 a 63.

| Vence com margem | Cena 1 | Cena 2 |
|---|---|---|
| SSIM: gaussiano e bilateral | 4 a 64 SPP | 4 a 64 SPP |
| SSIM: mediana | 16 e 64 SPP | 16 e 64 SPP |
| PSNR: gaussiano | 16 SPP | 4, 16 e 64 SPP |
| PSNR: bilateral | 16 SPP | 16 SPP |
| PSNR: mediana | nenhum | 64 SPP |

**Qualidade × custo**

![Qualidade por custo](chk3/figuras/mapa_qualidade_custo.png)

Na cena 1, o bilateral com 4 SPP (SSIM 0,891 em 0,66 s) chega perto da imagem de 64 SPP sem filtro (0,908 em 0,77 s).

**Frequência (4 SPP)**

![Espectro do resíduo](chk3/figuras/espectro_4spp.png)

A parte do ruído no gaussiano segue a resposta teórica do filtro. Os três filtros reduzem o resíduo de alta frequência, e nenhum reduz o de baixa.

**Voto da turma (cena 1, 27 respostas, 22 no celular)**

| SPP | Melhor PSNR | Melhor SSIM | Sem filtro | Gaussiano | Mediana | Bilateral | Não vejo diferença |
|---|---|---|---|---|---|---|---|
| 1 | gaussiano | mediana | 5 | 6 | **9** | **7** | 0 |
| 4 | gaussiano | bilateral | 2 | **9** | **11** | 5 | 0 |
| 16 | mediana | bilateral | 5 | 6 | **11** | 4 | 1 |
| 64 | bilateral | bilateral | 5 | **6** | **6** | **8** | 2 |

Em negrito, os mais votados (empate quando há mais de um).

## Discussão

- **Erro baixo não garante nitidez.** Como em Li, Wu e Chuang (2012), o gaussiano teve o melhor PSNR em 1 e 4 SPP, mas o SSIM preferiu a mediana e o bilateral. Na cena 1, com 64 SPP, o gaussiano piorou o PSNR em 2,2 dB, porque borrou mais do que limpou.
- **Cada filtro se comportou como a literatura descreve.** A mediana tratou os pontos isolados (GONZALEZ; WOODS, 2008), mas não os pontos agrupados da cáustica. O bilateral preservou bordas (TOMASI; MANDUCHI, 1998) e, por isso, deixou passar parte dos pontos brilhantes.
- **As métricas medem coisas diferentes.** O SSIM (WANG et al., 2004) deu ao bilateral com 64 SPP valor maior que o da imagem de 256 SPP sem filtro (0,978 contra 0,968), com PSNR cerca de 5 dB menor.
- **A turma não acompanhou uma métrica só.** Houve um mais votado claro apenas em 16 SPP, a mediana, que também teve o melhor PSNR. A mediana ficou entre os mais votados nos quatro SPP; o bilateral, preferido pelo SSIM em 4 e 16 SPP, não ficou nesses dois.
- **A cena e a máquina pesam na resposta.** Na cena 1, os detalhes finos de alto contraste penalizam o borrão. Com o render na GPU e o filtro na CPU, cada filtro custa várias amostras, e a mediana custa dezenas.
- **Confiabilidade e alcance.** A referência tem 64 vezes mais amostras que o maior nível avaliado, acima do recomendado por Whittle, Jones e Mantiuk (2017). Filtros guiados por dados da cena (DAMMERTZ et al., 2010; ZWICKER et al., 2015) ficaram fora do escopo.

## Conclusão

| Objetivo | Alcançado? |
|---|---|
| Reproduzir o protocolo de Li, Wu e Chuang (2012) | Sim, em escala de disciplina |
| Medir a queda do erro e comparar com 1/√N | Sim; a causa da diferença para a teoria não foi testada |
| Comparar os três filtros em cada nível de amostragem | Sim |
| Relacionar qualidade e custo, inclusive em tempo igual | Sim |
| Comparar as métricas com a percepção da turma | Em parte: houve empate em 3 das 4 perguntas |
| Identificar quando filtrar compensa mais que amostrar | Sim, para estas cenas e esta máquina |

**Resposta: depende da métrica e da cena.** Pelo SSIM, o gaussiano e o bilateral compensaram de 4 a 64 SPP nas duas cenas. Pelo PSNR, a vantagem foi frágil na cena 1 e maior na cena 2. Com 1 SPP, nenhuma vitória resistiu à margem de tempo.

**Limitações:** duas cenas, uma resolução, uma máquina, parâmetros calibrados em 16 SPP e voto de uma única turma, sobre um único recorte.

## Referências
DAMMERTZ, Holger; SEWTZ, Daniel; HANIKA, Johannes; LENSCH, Hendrik P. A. Edge-avoiding À-Trous wavelet transform for fast global illumination filtering. In: HIGH PERFORMANCE GRAPHICS, 2010, Saarbrücken. **Proceedings** [...]. Aire-la-Ville: Eurographics Association, 2010. p. 67-75.

GONZALEZ, Rafael C.; WOODS, Richard E. **Digital image processing**. 3. ed. Upper Saddle River: Pearson Prentice Hall, 2008.

KAJIYA, James T. The rendering equation. **ACM SIGGRAPH Computer Graphics**, v. 20, n. 4, p. 143-150, 1986.

LI, Tzu-Mao; WU, Yu-Ting; CHUANG, Yung-Yu. SURE-based optimization for adaptive sampling and reconstruction. **ACM Transactions on Graphics**, v. 31, n. 6, art. 194, 2012.

MARQUES FILHO, Ogê; VIEIRA NETO, Hugo. **Processamento digital de imagens**. Rio de Janeiro: Brasport, 1999.

PHARR, Matt; JAKOB, Wenzel; HUMPHREYS, Greg. **Physically based rendering**: from theory to implementation. 4. ed. Cambridge, MA: MIT Press, 2023.

TOMASI, Carlo; MANDUCHI, Roberto. Bilateral filtering for gray and color images. In: INTERNATIONAL CONFERENCE ON COMPUTER VISION, 6., 1998, Bombay. **Proceedings** [...]. Piscataway: IEEE, 1998. p. 839-846.

WANG, Zhou; BOVIK, Alan C.; SHEIKH, Hamid R.; SIMONCELLI, Eero P. Image quality assessment: from error visibility to structural similarity. **IEEE Transactions on Image Processing**, v. 13, n. 4, p. 600-612, 2004.

WHITTLE, Joss; JONES, Mark W.; MANTIUK, Rafał. Analysis of reported error in Monte Carlo rendered images. **The Visual Computer**, v. 33, n. 6, p. 705-713, 2017.

ZWICKER, Matthias *et al*. Recent advances in adaptive sampling and reconstruction for Monte Carlo rendering. **Computer Graphics Forum**, v. 34, n. 2, p. 667-681, 2015.

## Uso de IA
Usamos Claude (Anthropic), no Claude Code e no chat, no código, na execução dos experimentos, nas figuras, no formulário, nos slides, na redação e na revisão deste README, conforme o Guia de Integridade Acadêmica da UFG.<br>
Conferência da equipe: [preencher o que foi conferido e por quem]
