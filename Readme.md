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
O ray tracing produz imagens realistas estimando a luz de cada pixel pela média de amostras aleatórias, no método de Monte Carlo. Com poucas amostras por pixel, essa estimativa varia muito e a imagem fica ruidosa. Reduzir o ruído pela metade exige quatro vezes mais amostras, o que torna a qualidade cara em tempo de renderização. Inspirados no protocolo de avaliação de Li, Wu e Chuang (2012), renderizamos uma mesma cena no Blender Cycles com 1, 4, 16 e 64 amostras por pixel e geramos uma referência com 4096 amostras. Sobre cada render aplicamos três filtros espaciais clássicos de Processamento Digital de Imagens (gaussiano, mediana e bilateral), com parâmetros calibrados em uma imagem separada e mantidos fixos. As 16 condições resultantes são comparadas com a referência por MSE, PSNR e SSIM e pelo custo total de renderização e filtragem. Esperamos que os filtros reduzam o erro principalmente com poucas amostras e que essa vantagem diminua conforme as amostras aumentam. Também esperamos diferenças entre os filtros: o gaussiano tende a borrar texturas, a mediana a remover pontos isolados muito brilhantes e o bilateral a preservar bordas. Com isso, buscamos identificar em quais condições uma imagem com poucas amostras e filtrada se aproxima de uma renderização mais cara. O resultado indicará quando filtrar compensa mais do que renderizar com mais amostras.

## Introdução

**Motivação**

Imagens sintéticas realistas estão presentes no cinema, nos jogos, na arquitetura e no design de produtos. Para produzi-las, o ray tracing simula o caminho da luz: para cada pixel, a câmera lança raios na cena, e cada raio sorteia um caminho pelas superfícies para estimar quanta luz chega até ali. A cor do pixel é a média dessas estimativas, o que torna a renderização um processo de integração por Monte Carlo (KAJIYA, 1986; PHARR; JAKOB; HUMPHREYS, 2023).

Com poucas amostras por pixel, a média varia muito de um pixel para o vizinho, e a imagem fica coberta de ruído. O erro típico cai com 1/√N, em que N é o número de amostras: cortar o ruído pela metade exige quatro vezes mais amostras e, portanto, muito mais tempo. Por isso, mesmo com hardware mais potente, renderizar sem ruído continua caro.

Do ponto de vista de Processamento Digital de Sinais e Imagens, cada pixel é uma amostra de um sinal contínuo, e o ruído de Monte Carlo é um sinal indesejado somado à imagem. Como cada pixel é sorteado de forma independente, o ruído se espalha pelas frequências espaciais e tende a predominar nas altas, onde também estão as bordas e os detalhes finos. Isso abre uma alternativa ao aumento de amostras: renderizar com poucas amostras e reduzir o ruído depois, com filtragem espacial, aceitando o risco de borrar detalhes reais.

**Revisão bibliográfica**

*Fundamentos da renderização.* Kajiya (1986) formulou a equação de renderização e mostrou que sua solução por Monte Carlo produz imagens corretas em média, mas com variância que aparece como ruído. Pharr, Jakob e Humphreys (2023) detalham a implementação do ray tracing baseado em física, incluindo a amostragem dos pixels e a reconstrução da imagem.

*Filtragem espacial.* Marques Filho e Vieira Neto (1999) e Gonzalez e Woods (2008) apresentam os filtros espaciais clássicos de suavização, como o gaussiano (média ponderada) e a mediana (filtro de ordem, eficaz contra ruído impulsivo), além das métricas de erro MSE e PSNR. Tomasi e Manduchi (1998) propuseram o filtro bilateral, que pondera os vizinhos pela distância espacial e pela diferença de cor, suavizando regiões homogêneas sem atravessar bordas.

*Redução de ruído em Monte Carlo.* Zwicker et al. (2015) revisam os métodos de amostragem adaptativa e reconstrução usados para reduzir o ruído da renderização. Dammertz et al. (2010) usam um filtro guiado por informações extras da cena (normais e profundidade) para preservar bordas em tempo interativo. Li, Wu e Chuang (2012), trabalho que tomamos como espelho metodológico, avaliam filtros gaussianos e bilaterais sobre renders com poucas amostras, comparando-os com uma imagem sem filtro e com uma referência de 4096 amostras, com parâmetros fixos e em análise de qualidade por custo. Um de seus resultados motiva este trabalho: o método com filtros gaussianos apresentou erro baixo e, mesmo assim, produziu imagens borradas.

*Avaliação da qualidade.* Wang et al. (2004) propuseram o SSIM, que compara a estrutura local das imagens em vez do erro pixel a pixel. Whittle, Jones e Mantiuk (2017) analisam como medir o erro em imagens de Monte Carlo e recomendam referências com, pelo menos, dez vezes mais amostras do que as imagens avaliadas, além de relatar como a referência foi gerada.

**Objetivos**

*Objetivo geral:* avaliar se filtros espaciais clássicos de Processamento Digital de Imagens permitem obter, com poucas amostras por pixel, imagens próximas de uma renderização de alto custo, e a que custo computacional.

*Objetivos específicos:*
- Reproduzir, em escala de disciplina, o protocolo de avaliação de Li, Wu e Chuang (2012) com o Blender Cycles.
- Medir como o erro da imagem sem filtro diminui com o número de amostras e comparar com a relação teórica de 1/√N.
- Comparar os filtros gaussiano, mediana e bilateral em cada nível de amostragem, por métricas numéricas (MSE e PSNR) e estruturais (SSIM).
- Relacionar a qualidade obtida ao custo total de renderização e filtragem.
- Identificar em quais condições filtrar compensa mais do que aumentar as amostras.

## Metodologia

**Conjunto de dados (*Dataset*)**

Os dados são imagens geradas pela própria equipe, e não extraídas da literatura. Uma única cena é modelada no Blender e renderizada com o motor Cycles (path tracing). A cena combina iluminação indireta, que gera ruído, com texturas e bordas finas, que revelam quando um filtro borra detalhes. Todas as imagens compartilham cena, câmera, iluminação, materiais e resolução.

| Imagem | Amostras por pixel | Seed | Uso |
| --- | --- | --- | --- |
| Testes | 1, 4, 16 e 64 | 0 | condições avaliadas |
| Calibração | 16 | 2 | escolha dos parâmetros dos filtros |
| Referência | 4096 | 1 | "verdade aproximada" para as métricas |

As seeds diferentes evitam que o ruído da referência e o da calibração fiquem correlacionados com o das imagens avaliadas. No Cycles, o denoiser e a amostragem adaptativa ficam desligados, e o clamping, o pixel filter e o mapeamento de cor são mantidos iguais em todos os renders.

*Análise exploratória prevista:* histogramas de intensidade de cada render; mapas de erro absoluto em relação à referência, para localizar onde o ruído se concentra; identificação de pixels muito acima da vizinhança (*fireflies*); e verificação da relação teórica, já que o MSE da imagem sem filtro deve cair aproximadamente com 1/N, formando uma reta de inclinação −1 em escala log-log.

**Modelos**

| Componente | Tecnologia |
| --- | --- |
| Renderização | Blender (motor Cycles), executado por script Python para registrar amostras, seed e tempo |
| Filtros | Python: SciPy (gaussiano e mediana) e OpenCV (bilateral) |
| Métricas | scikit-image (MSE, PSNR e SSIM) |
| Leitura e escrita | imageio, com imagens PNG de 16 bits convertidas para o intervalo [0, 1] |
| Versionamento | GitHub: cena, scripts, parâmetros congelados e tabelas de resultados |

Os parâmetros de cada filtro (desvio-padrão do gaussiano, tamanho da janela da mediana e sigmas espacial e de cor do bilateral) são escolhidos na imagem de calibração, pelo maior SSIM contra a referência, e congelados antes de qualquer avaliação. O mesmo conjunto é usado em todos os níveis de amostragem. Todos os tempos são medidos no mesmo hardware, e o tempo de filtragem é a mediana de cinco execuções.

**Métricas**

*Quantitativas:* MSE e PSNR, que medem o erro numérico pixel a pixel; SSIM, que mede a similaridade estrutural (luminância, contraste e estrutura em regiões locais); e o custo total, soma do tempo de renderização e do tempo de filtragem. Todas as imagens são comparadas com a mesma referência, e a imagem sem filtro serve de linha de base em cada nível de amostragem.

*Qualitativas:* recortes lado a lado de regiões difíceis da cena (texturas, sombras, reflexos) em cada condição e na referência.

Os objetivos serão considerados alcançados se for possível montar, para as 16 condições (4 níveis de amostragem × 4 condições de filtro), um mapa de qualidade por custo que indique em quais condições cada filtro se destaca.

**Fluxograma**

![Fluxograma do projeto](docs/fluxograma.png)

## Resultados
*Previstos para o Checkpoint 2 (27/11/2026).* Serão apresentados: os renders de teste e a referência, com seus tempos; a tabela de métricas das 16 condições; e o gráfico de qualidade por custo.

## Discussão
*Prevista para os Checkpoints 2 e 3.* Os resultados serão analisados à luz de Li, Wu e Chuang (2012), em especial a diferença entre erro numérico baixo e preservação de detalhes, e de Whittle, Jones e Mantiuk (2017), quanto à confiabilidade das métricas.

## Conclusão
*Prevista para o Checkpoint 3 (04/12/2026).*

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
