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

Os dados são imagens geradas pela própria equipe, e não extraídas da literatura.
- **Cena 1 (CHK1 e CHK2):** uma caixa de Cornell com:
  - piso xadrez, uma textura de alta frequência;
  - parede de tijolos, com bordas finas;
  - esfera de vidro, com cáustica e *fireflies*;
  - esfera metálica;
  - uma luz de área pequena, que gera iluminação indireta.
- **Cena 2 (CHK3):** gerada pelo mesmo script, com `--cena 2`. Mudam:
  - **posições:** esferas e um cubo em outros lugares;
  - **materiais:** vidro levemente fosco, cobre rugoso e plástico brilhante;
  - **texturas:** xadrez mais fino e listras no lugar dos tijolos;
  - **luz:** duas luzes de área menores, coloridas e fora do centro.

Todas as imagens de uma cena compartilham câmera, iluminação, materiais e resolução.

| Imagem | Amostras por pixel (SPP) | Seed | Uso |
| --- | --- | --- | --- |
| Testes | 1, 4, 16 e 64 | 0 | condições avaliadas e imagens do formulário |
| Repetições | 1, 4, 16 e 64 | 3, 4, 5 e 6 | variação entre seeds |
| Ponto extra | 256 | 0, 3, 4, 5 e 6 | completa a curva sem filtro |
| Calibração | 16 | 2 | escolha dos parâmetros dos filtros (CHK2, não repetida) |
| Referência | 4096 | 1 | "verdade aproximada" para as métricas (path tracing, uma por cena) |
| Tempo igual | N + extras e N + extras + margem | 0, 3, 4, 5 e 6 | comparação em tempo igual |

**Configuração fixa do Cycles** (`chk3/ambiente.md`):
- 960 × 540, PNG RGB de 16 bits, transformação de cor *Standard*;
- denoiser e amostragem adaptativa desligados; seed não animada;
- *pixel filter* Blackman-Harris de 1,5 px; até 12 quiques;
- *clamp* direto desligado (0) e *clamp* indireto em **10**.

A referência tem 64 vezes mais amostras que o maior nível avaliado, acima das 10 vezes recomendadas por Whittle, Jones e Mantiuk (2017).

**Máquina e versões.** Todos os renders, tempos e métricas do CHK3 foram refeitos nesta máquina. Eles não se misturam com os do CHK2, medidos num Apple M5.

| Item | CHK3 |
| --- | --- |
| Sistema | Windows 11 Pro |
| GPU (render) | 2 × NVIDIA GeForce RTX 5070 Ti, Cycles com OptiX, o mesmo dispositivo em todas as condições |
| CPU (filtros e métricas) | Intel Core Ultra 5 245KF |
| Software | Blender 5.3.0, Python 3.14.7, NumPy 2.5.5, SciPy 1.18.1, OpenCV 5.1.0, scikit-image 0.26.0 |

**Modelos**

| Componente | Tecnologia |
| --- | --- |
| Renderização | Blender (motor Cycles), executado por script Python que registra amostras, seed e tempo |
| Filtros | Python: SciPy (gaussiano e mediana) e OpenCV (bilateral), todos na CPU |
| Métricas | MSE, PSNR e SSIM (scikit-image), sobre imagens PNG de 16 bits convertidas para [0, 1] |
| Versionamento | GitHub: cena, scripts, parâmetros congelados, tabelas de resultados e figuras |

**Calibração e grade testada.** Os parâmetros foram escolhidos no CHK2 na imagem de calibração (16 SPP, seed 2), pelo maior SSIM contra a referência, e congelados antes de qualquer avaliação. O CHK3 não os recalibrou, nem para a segunda cena. A grade realmente testada teve 32 combinações:
- **gaussiano:** σ ∈ {0,5; 0,75; 1; 1,25; 1,5; 2; 2,5; 3};
- **mediana:** janela ∈ {3, 5, 7, 9};
- **bilateral:** σ_espacial ∈ {1, 2, 3, 5} × σ_cor ∈ {0,05; 0,1; 0,2; 0,3; 0,5}.

Os valores congelados foram: gaussiano σ = 0,75 px; mediana 3 × 3; bilateral σ_espacial = 3 px e σ_cor = 0,3.

**Medição de tempo.**
- **Render:** tempo de parede do render, mediana de 3 execuções, depois de 1 render de aquecimento descartado.
- **Filtros:** mediana de 5 execuções.
- **Custo total:** render + filtro.
- **Tempo de render:** foi ajustado por t(N) = a + b·N, por cena, com N = 1 a 1024.

**Tempo igual.**
- **Amostras extras:** cada filtro equivale a `ceil(t_filtro / b)` amostras. Arredondar para cima favorece a imagem sem filtro.
- **Comparação:** a imagem "N SPP + filtro" é comparada com a imagem "N + extras SPP sem filtro", renderizada de fato na mesma sessão que o N.
- **Margem:** o tempo medido das duas não sai idêntico. Convertemos a maior diferença, na média das seeds, em amostras e as demos a mais à imagem sem filtro: +7 na cena 1 e +12 na cena 2.
- **Critério de vitória:** o filtro vence quando vence nas 5 seeds contra essa imagem com margem.
- **Teste mais pessimista:** também informamos o resultado com a maior diferença numa seed só, +21 na cena 1 e +17 na cena 2.

**Formulário.** Seguiu a sugestão do professor de coletar a percepção visual da turma.
- **Perguntas:** uma por SPP (1, 4, 16 e 64), com as imagens da seed 0 da cena 1.
- **Cada pergunta mostra:**
  - a referência no topo;
  - quatro opções A–D, que são a imagem sem filtro e os três filtros;
  - a imagem inteira e o mesmo recorte ampliado 4× por vizinho mais próximo.
- **Controle de viés:** as letras foram embaralhadas com semente registrada (20261203), e o gabarito fica em `chk3/forms/gabarito.csv`. Nenhum nome de filtro ou métrica aparece.
- **Respostas:** "Qual imagem está mais próxima da referência?", com as opções A, B, C, D ou "não vejo diferença", mais o dispositivo usado.
- **Privacidade:** o formulário foi anônimo, sem nome nem e-mail.
- **Palpite:** a expectativa da equipe foi registrada antes do envio, em `chk3/forms/expectativa.md`.
- **Coleta:** o formulário ficou aberto de 03/12/2026, 19h14, até o fechamento manual em 03/12/2026, às 23h43 (horário de Brasília).
- **Análise:** `chk3/scripts/08_votos.py` decodifica as respostas com o gabarito. Chamamos de empate quando o primeiro e o segundo mais votados ficam a até 2 votos de diferença.

**Métricas**

- **Quantitativas:**
  - MSE e PSNR, que medem o erro numérico pixel a pixel;
  - SSIM, que mede a similaridade estrutural, com SSIM local em três regiões (xadrez, tijolos e cáustica com sombra);
  - custo total, em segundos.
- **Comparação:** todas as imagens são comparadas com a referência da própria cena, e a imagem sem filtro é a linha de base.
- **Qualitativas:** recortes lado a lado das regiões difíceis e o voto da turma, mostrado ao lado das métricas.
- **Frequência:** o espectro radial do resíduo (imagem − referência) em 4 SPP, com a resposta teórica do gaussiano, |H(f)|² = exp(−4π²σ²f²).

**Fluxograma**

![Fluxograma do projeto](chk3/figuras/fluxograma.png)

**Reprodução.** `bash chk3/scripts/refaz_tudo.sh` refaz renders, filtros, métricas, tempos e figuras do zero, e `node chk3/slides/gerar_slides.js` gera os slides. Os renders do CHK3 (cerca de 1 GB) não estão no git; o script os recria.

## Resultados

### Resultados parciais (CHK2, medidos no Apple M5)

No CHK2, medimos as 16 condições com uma seed, numa GPU Metal de um Apple M5. Os detalhes estão em `chk2/RESULTADOS-CHK2.md`.

Os tempos daquela máquina não se comparam com os do CHK3:
- **render:** cerca de 0,30 s fixos e 17 ms por amostra;
- **custo dos filtros em amostras:** o gaussiano e o bilateral equivaliam a cerca de 0,3 amostra; a mediana, a 5,4.

Conclusão parcial do CHK2: filtrar compensa com poucas amostras; com muitas, só o bilateral.

### Resultados finais (CHK3, máquina nova)

Todos os números abaixo saem de arquivos em `chk3/`. O relatório completo da fase de experimentos, com todas as tabelas, está em `chk3/fase2_experimentos.md`.

**Teste de sanidade.** As 16 condições com a seed 0 deram o mesmo PSNR e SSIM do CHK2, com diferença menor que 0,001 dB: com a mesma seed, o Cycles gerou a mesma imagem (`chk3/resultados/sanidade.csv`). O que mudou foram os tempos.

**As 16 condições, média ± desvio-padrão de 5 seeds, PSNR (dB) / SSIM** (`chk3/resultados/resumo_seeds.csv`)

Cena 1:

| SPP | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| 1 | 19,25 ± 0,01 / 0,457 ± 0,001 | 24,85 ± 0,03 / 0,742 ± 0,001 | 22,48 ± 0,02 / 0,773 ± 0,000 | 21,16 ± 0,02 / 0,673 ± 0,001 |
| 4 | 24,40 ± 0,02 / 0,616 ± 0,001 | 29,52 ± 0,02 / 0,863 ± 0,000 | 28,47 ± 0,02 / 0,855 ± 0,001 | 27,71 ± 0,03 / 0,891 ± 0,001 |
| 16 | 29,71 ± 0,03 / 0,786 ± 0,001 | 32,09 ± 0,01 / 0,933 ± 0,000 | 32,92 ± 0,03 / 0,939 ± 0,000 | 32,58 ± 0,06 / 0,959 ± 0,000 |
| 64 | 35,20 ± 0,03 / 0,908 ± 0,000 | 32,98 ± 0,01 / 0,962 ± 0,000 | 34,87 ± 0,02 / 0,971 ± 0,000 | 35,56 ± 0,02 / 0,978 ± 0,000 |

Cena 2:

| SPP | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| 1 | 18,54 ± 0,01 / 0,392 ± 0,001 | 25,09 ± 0,01 / 0,727 ± 0,001 | 23,02 ± 0,02 / 0,731 ± 0,001 | 20,73 ± 0,01 / 0,583 ± 0,001 |
| 4 | 24,31 ± 0,02 / 0,588 ± 0,000 | 31,47 ± 0,03 / 0,868 ± 0,000 | 30,19 ± 0,03 / 0,867 ± 0,000 | 29,08 ± 0,04 / 0,876 ± 0,000 |
| 16 | 29,78 ± 0,03 / 0,780 ± 0,000 | 36,04 ± 0,04 / 0,945 ± 0,000 | 35,35 ± 0,06 / 0,943 ± 0,000 | 33,78 ± 0,05 / 0,954 ± 0,000 |
| 64 | 35,66 ± 0,01 / 0,914 ± 0,000 | 38,72 ± 0,01 / 0,976 ± 0,000 | 39,24 ± 0,03 / 0,976 ± 0,000 | 35,94 ± 0,01 / 0,969 ± 0,000 |

Com 256 SPP sem filtro: 40,84 dB / 0,968 na cena 1 e 41,53 dB / 0,972 na cena 2.

**Variação entre seeds.** O maior desvio-padrão foi 0,06 dB em PSNR e 0,0012 em SSIM. A menor diferença entre dois filtros vizinhos na ordem, na cena 1, foi 0,33 dB e 0,0067. Nenhum par de filtros ficou a menos de 2 desvios-padrão um do outro (`chk3/resultados/analise.json`). A ordem dos filtros não depende da seed.

**Custo.**
- **Tempo de render:**
  - cena 1: t(N) = 0,661 s + 1,912 ms · N, com R² = 0,999;
  - cena 2: t(N) = 0,637 s + 1,995 ms · N, com R² = 0,9996.
- **Filtros nesta CPU:** o gaussiano levou cerca de 9 ms, o bilateral cerca de 5 ms e a mediana cerca de 115 ms.
- **Custo em amostras:** o gaussiano vale +5 ou +6 amostras, o bilateral +3, e a mediana de +53 a +63, conforme a cena e o SPP.
- **Comparação com o CHK2:** no M5, os mesmos filtros valiam 0,3, 0,3 e 5,4 amostras. Aqui a GPU fica muito mais rápida por amostra, enquanto os filtros continuam na CPU.
- **Custo fixo:** o custo fixo de cerca de 0,65 s domina. De 1 a 64 SPP, o custo total fica entre 0,6 e 0,9 s.

**Sessões descartadas.** A primeira sessão de ajuste de tempo e a primeira de tempo igual da cena 2 saíram de 1,6 a 2,1 vezes mais lentas que a sessão base da mesma cena, por um motivo que não identificamos. Com b inflado, as amostras extras ficariam menores, o que favorece o filtro. Refizemos as duas sessões com a GPU ociosa e guardamos as antigas em `chk3/resultados/descartado_cena2_lenta/`.

**Reprodução conferida.** Em 03/12/2026, rodamos o `refaz_tudo.sh` do zero numa cópia do repositório.
- **Imagens:** saíram iguais. Nas 300 linhas de métricas em comum, a maior diferença foi 0,00001 dB de PSNR e 0 de SSIM. O gabarito do formulário também saiu igual.
- **Tempos:** variam de uma execução para outra. As amostras extras mudaram em até 2. A margem saiu +9 na cena 1 e +10 na cena 2 (aqui, +7 e +12); o teste pessimista, +29 e +18 (aqui, +21 e +17).
- **Vitórias pelo critério:** com a margem da cópia, foram as mesmas nas 24 condições.
- **O que mudou fora do critério:** no teste pessimista da cena 1, o gaussiano em 4 SPP deixou de vencer em SSIM (com +29). No tempo igual exato da cena 2, o bilateral em 1 SPP passou a vencer em SSIM (com 3 amostras extras em vez de 4), mas continua perdendo com a margem.

Os números deste README são os da execução registrada em `chk3/resultados/`.

**Tempo igual com margem** (`chk3/resultados/tempo_igual_resumo.csv`)
- **ΔPSNR e ΔSSIM:** são "filtrado − sem filtro" no tempo igual exato, na média das 5 seeds.
- **Colunas "vence":** contam em quantas seeds o filtro vence no tempo igual exato, com a margem de tempo (o critério de vitória) e com o teste mais pessimista.

Cena 1 (margem de tempo +7; teste pessimista +21):

| N | filtro | sem filtro | ΔPSNR (dB) | vence PSNR | +7 | +21 | ΔSSIM | vence SSIM | +7 | +21 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gaussiano | 6 | −0,94 | 0/5 | 0/5 | 0/5 | +0,0794 | 5/5 | 0/5 | 0/5 |
| 1 | mediana | 61 | −12,40 | 0/5 | 0/5 | 0/5 | −0,1291 | 0/5 | 0/5 | 0/5 |
| 1 | bilateral | 4 | −3,23 | 0/5 | 0/5 | 0/5 | +0,0571 | 5/5 | 0/5 | 0/5 |
| 4 | gaussiano | 9 | +2,22 | 5/5 | 0/5 | 0/5 | +0,1495 | 5/5 | 5/5 | 5/5 |
| 4 | mediana | 67 | −6,79 | 0/5 | 0/5 | 0/5 | −0,0536 | 0/5 | 0/5 | 0/5 |
| 4 | bilateral | 7 | +1,37 | 5/5 | 0/5 | 0/5 | +0,2099 | 5/5 | 5/5 | 5/5 |
| 16 | gaussiano | 22 | +1,31 | 5/5 | 5/5 | 0/5 | +0,1166 | 5/5 | 5/5 | 5/5 |
| 16 | mediana | 78 | −2,98 | 0/5 | 0/5 | 0/5 | +0,0217 | 5/5 | 5/5 | 5/5 |
| 16 | bilateral | 19 | +2,41 | 5/5 | 5/5 | 0/5 | +0,1590 | 5/5 | 5/5 | 5/5 |
| 64 | gaussiano | 69 | −2,41 | 0/5 | 0/5 | 0/5 | +0,0515 | 5/5 | 5/5 | 5/5 |
| 64 | mediana | 125 | −2,97 | 0/5 | 0/5 | 0/5 | +0,0291 | 5/5 | 5/5 | 5/5 |
| 64 | bilateral | 67 | +0,30 | 5/5 | 0/5 | 0/5 | +0,0699 | 5/5 | 5/5 | 5/5 |

Cena 2 (margem de tempo +12; teste pessimista +17):

| N | filtro | sem filtro | ΔPSNR (dB) | vence PSNR | +12 | +17 | ΔSSIM | vence SSIM | +12 | +17 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gaussiano | 6 | −0,59 | 0/5 | 0/5 | 0/5 | +0,0884 | 5/5 | 0/5 | 0/5 |
| 1 | mediana | 60 | −12,20 | 0/5 | 0/5 | 0/5 | −0,1752 | 0/5 | 0/5 | 0/5 |
| 1 | bilateral | 4 | −3,58 | 0/5 | 0/5 | 0/5 | −0,0054 | 0/5 | 0/5 | 0/5 |
| 4 | gaussiano | 9 | +4,26 | 5/5 | 5/5 | 0/5 | +0,1743 | 5/5 | 5/5 | 5/5 |
| 4 | mediana | 64 | −5,46 | 0/5 | 0/5 | 0/5 | −0,0467 | 0/5 | 0/5 | 0/5 |
| 4 | bilateral | 7 | +2,85 | 5/5 | 0/5 | 0/5 | +0,2176 | 5/5 | 5/5 | 5/5 |
| 16 | gaussiano | 21 | +5,32 | 5/5 | 5/5 | 5/5 | +0,1382 | 5/5 | 5/5 | 5/5 |
| 16 | mediana | 73 | −0,70 | 0/5 | 0/5 | 0/5 | +0,0237 | 5/5 | 5/5 | 5/5 |
| 16 | bilateral | 19 | +3,49 | 5/5 | 5/5 | 5/5 | +0,1588 | 5/5 | 5/5 | 5/5 |
| 64 | gaussiano | 69 | +2,90 | 5/5 | 5/5 | 5/5 | +0,0596 | 5/5 | 5/5 | 5/5 |
| 64 | mediana | 117 | +1,18 | 5/5 | 5/5 | 5/5 | +0,0316 | 5/5 | 5/5 | 5/5 |
| 64 | bilateral | 67 | +0,27 | 5/5 | 0/5 | 0/5 | +0,0550 | 5/5 | 5/5 | 5/5 |

![Tempo igual com margem](chk3/figuras/tempo_igual.png)

**Qualidade × custo.** O mapa mostra PSNR e SSIM contra o custo total, com:
- a média e o desvio-padrão de 5 seeds;
- os pontos de tempo igual;
- o ponto de 256 SPP sem filtro.

Na cena 1, as curvas do gaussiano e do bilateral em PSNR ficam pouco acima da curva sem filtro. Na cena 2, o gaussiano fica bem acima. Por isso a resposta em PSNR não se repete de uma cena para a outra.

![Mapa de qualidade por custo](chk3/figuras/mapa_qualidade_custo.png)

**Segunda cena.**
- **A ordem dos filtros se mantém em 1 e 4 SPP, nas duas métricas.**
- **Em 16 e 64 SPP, a ordem muda:**
  - na cena 2, o gaussiano lidera em PSNR em 16 SPP;
  - a mediana lidera nas duas métricas em 64 SPP.
- **Em 64 SPP, no mesmo N, os três filtros melhoram o PSNR na cena 2** (o gaussiano em +3,1 dB). Na cena 1, o gaussiano e a mediana pioravam o PSNR.

**Relação teórica 1/N.** O MSE sem filtro caiu, na média das seeds, com inclinação log-log de:
- −0,86 de 1 a 4 SPP;
- −0,88 de 4 a 16;
- −0,91 de 16 a 64;
- −0,94 de 64 a 256.

O ajuste total dá −0,90, contra −1 da teoria. A curva é menos inclinada no começo e se aproxima de −1 no fim. Os números do M5 dão os mesmos trechos. Saturação e curva sRGB continuam como hipóteses de causa não testadas.

![MSE em log-log](chk3/figuras/loglog_mse.png)

**Frequência** (`chk3/resultados/espectro_4spp.json`, 4 SPP, seed 0). A tabela mostra a razão "potência do resíduo com filtro ÷ sem filtro", em média por faixa.

| Faixa (ciclos/pixel) | \|H(f)\|² | Gaussiano | Gaussiano, só o ruído | Mediana | Bilateral |
|---|---|---|---|---|---|
| 0 a 0,1 | 0,93 | 1,06 | 0,93 | 1,27 | 1,00 |
| 0,1 a 0,25 | 0,51 | 0,89 | 0,51 | 0,78 | 0,66 |
| 0,25 a 0,4 | 0,11 | 0,29 | 0,11 | 0,24 | 0,45 |
| 0,4 a 0,5 | 0,01 | 0,07 | 0,02 | 0,13 | 0,42 |

**Gaussiano.** É linear, então separamos o resíduo filtrado em duas partes: o ruído filtrado, G∗ruído, e a cena borrada, G∗referência − referência.
- A parte do ruído segue |H(f)|² em todas as faixas.
- O excesso é a cena borrada, com picos nas frequências do xadrez e dos tijolos.

**Mediana e bilateral.** Não são lineares nem têm resposta em frequência. A razão descreve o efeito medido nesta imagem:
- os três filtros reduzem o resíduo de alta frequência;
- nenhum reduz o de baixa frequência.

![Espectro do resíduo](chk3/figuras/espectro_4spp.png)

**Regiões difíceis** (SSIM local, 4 SPP, seed 0)

| Região | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| Xadrez | 0,742 | 0,893 | **0,896** | 0,877 |
| Tijolos | 0,718 | 0,894 | 0,904 | **0,944** |
| Cáustica e sombra | 0,545 | **0,777** | 0,729 | 0,653 |

Nos recortes, a mediana remove os pontos brilhantes isolados. O bilateral mantém as bordas dos tijolos, mas deixa passar esses pontos. Na cáustica, os pontos agrupados resistem aos três filtros.

![Recortes com 4 SPP](chk3/figuras/recortes_04spp.png)

**Formulário da turma** (`chk3/resultados/votos.json` e `votos.csv`)
- **Respostas:** 27, entre 19h21 e 22h51 de 03/12/2026. O formulário foi fechado à mão às 23h43.
- **Aparelhos:** 22 no celular, 4 no computador e 1 no tablet.
- **Privacidade:** o CSV não tem nome nem e-mail.

Votos por SPP (votos e % de 27; em negrito, o mais votado):

| SPP | Sem filtro | Gaussiano | Mediana | Bilateral | Não vejo diferença |
|---|---|---|---|---|---|
| 1 | 5 (18,5%) | 6 (22,2%) | **9 (33,3%)** | 7 (25,9%) | 0 (0,0%) |
| 4 | 2 (7,4%) | 9 (33,3%) | **11 (40,7%)** | 5 (18,5%) | 0 (0,0%) |
| 16 | 5 (18,5%) | 6 (22,2%) | **11 (40,7%)** | 4 (14,8%) | 1 (3,7%) |
| 64 | 5 (18,5%) | 6 (22,2%) | 6 (22,2%) | **8 (29,6%)** | 2 (7,4%) |

Voto e métricas das mesmas imagens (seed 0, cena 1):

| SPP | Melhor PSNR | Melhor SSIM | Mais votado | Voto concordou com | Palpite da equipe |
|---|---|---|---|---|---|
| 1 | gaussiano | mediana | empate: mediana 9 e bilateral 7 | empate, que inclui o melhor SSIM | gaussiano: não confirmado |
| 4 | gaussiano | bilateral | empate: mediana 11 e gaussiano 9 | empate, que inclui o melhor PSNR | bilateral: não confirmado |
| 16 | mediana | bilateral | mediana (11 votos, 40,7%) | PSNR | bilateral: não confirmado |
| 64 | bilateral | bilateral | empate: bilateral 8, gaussiano 6 e mediana 6 | empate, que inclui o melhor PSNR e SSIM | não vejo diferença: não confirmado (2 votos) |

Por aparelho:

| SPP | Celular (22) | Computador (4) | Tablet (1) |
|---|---|---|---|
| 1 | mediana 9, gaussiano 5, sem filtro 4, bilateral 4 | bilateral 3, gaussiano 1 | sem filtro 1 |
| 4 | mediana 9, gaussiano 7, bilateral 4, sem filtro 2 | gaussiano 2, mediana 1, bilateral 1 | mediana 1 |
| 16 | mediana 9, sem filtro 5, gaussiano 4, bilateral 3, não vejo diferença 1 | gaussiano 2, mediana 1, bilateral 1 | mediana 1 |
| 64 | bilateral 7, sem filtro 5, gaussiano 4, mediana 4, não vejo diferença 2 | mediana 2, gaussiano 1, bilateral 1 | gaussiano 1 |

Os grupos do computador e do tablet são pequenos demais para comparar com o do celular.

O que os votos mostram:
- **Mais votado claro:** só em 16 SPP, a mediana, que coincide com o melhor PSNR. Nos outros três SPP houve empate.
- **Mediana:** esteve entre os mais votados em 1, 4 e 16 SPP.
- **Bilateral:** o SSIM o preferiu de 4 a 64 SPP, mas ele só ficou entre os mais votados em 64 SPP.
- **Sem filtro:** recebeu de 7,4% a 18,5% dos votos.
- **64 SPP:** só 2 de 27 marcaram "não vejo diferença".
- **Palpite da equipe:** não se confirmou em nenhum SPP.

**Revisão das afirmações do CHK2**
1. **PSNR e SSIM discordaram no melhor filtro em 1, 4 e 16 SPP, não só em 1 e 4.** Em 64 SPP, concordaram no melhor filtro (bilateral), mas não na ordem.
2. **A curva do erro sem filtro foi menos inclinada no começo, e não no final.** Veja a relação teórica acima.
3. **Em 64 SPP, na cena 1, os três filtros melhoraram o SSIM, e só o bilateral melhorou as duas métricas** (+0,36 dB). Na cena 2, os três melhoraram as duas.
4. **Só o gaussiano é linear e passa-baixa em sentido estrito.** Para a mediana e o bilateral, o efeito medido está em "Frequência".
5. **"A mediana é mais lenta" vale para a implementação usada:** `scipy.ndimage.median_filter`, na CPU, com um núcleo. Outra implementação, como o `medianBlur` do OpenCV ou uma em GPU, não foi testada.
6. **A grade de calibração realmente testada tinha 32 combinações.** Ela está na Metodologia.

## Discussão

**Qual filtro se destaca em cada SPP?** No mesmo N:
- **Pelo PSNR:** o gaussiano lidera com 1 e 4 SPP nas duas cenas. Em 16 SPP, lidera a mediana na cena 1 e o gaussiano na cena 2. Em 64 SPP, o bilateral na cena 1 e a mediana na cena 2.
- **Pelo SSIM:** a mediana lidera com 1 SPP, e o bilateral de 4 a 64 SPP na cena 1.
- **No custo:** em tempo igual, a mediana paga caro. Nesta implementação, ela custa o tempo de cerca de 60 amostras e só compensa em SSIM a partir de 16 SPP, e em PSNR só em 64 SPP na cena 2.

**A vantagem diminui com mais amostras?** Na cena 1, sim. O ganho de PSNR do gaussiano no mesmo N foi:

| SPP | Cena 1 | Cena 2 |
|---|---|---|
| 1 | +5,6 dB | +6,6 dB |
| 4 | +5,1 dB | +7,2 dB |
| 16 | +2,4 dB | +6,3 dB |
| 64 | −2,2 dB | +3,1 dB |

Na cena 2, a vantagem só cai em 64 SPP. Na cena 1, o xadrez e os tijolos têm detalhes finos de alto contraste, que o borrão penaliza; o espectro mostra esse erro de borrar nas frequências dessas texturas.

**Poucas amostras filtradas alcançam mais amostras sem filtro? A que custo?**
- **Pelo SSIM, sim:**
  - o bilateral em 4 SPP (SSIM 0,891, 0,66 s) chega perto de 64 SPP sem filtro (0,908, 0,77 s), na cena 1;
  - em tempo igual com margem, o gaussiano e o bilateral vencem de 4 a 64 SPP nas duas cenas.
- **Pelo PSNR, a vantagem é pequena e frágil.** Na cena 1, só a vitória em 16 SPP resiste à margem de 7 amostras, e ela some com 21. Como o custo fixo de render, de cerca de 0,65 s, domina até 64 SPP, poucas amostras a mais custam quase nada nesta máquina. Isso reduz o espaço para o filtro.
- **Em 1 SPP, nenhuma vitória resiste à margem.**

**Onde métricas e turma discordam?** Nestas imagens e nesta turma, o voto não acompanhou uma métrica só.
- **16 SPP:** o único mais votado claro coincidiu com o PSNR.
- **1, 4 e 64 SPP:** houve empate. O grupo empatado incluiu o melhor SSIM em 1 SPP, o melhor PSNR em 4 SPP e os dois em 64 SPP.
- **SSIM:** preferiu o bilateral de 4 a 64 SPP; a turma, não.
- **Mediana:** a turma a escolheu com frequência. Uma leitura possível, que não testamos: no recorte mostrado, a mediana é o filtro que mais limpa os pontos brilhantes isolados.

Cuidados:
- foram 27 respostas, 22 delas no celular, em telas diferentes;
- vários resultados ficaram a poucos votos de diferença;
- o voto compara os filtros entre si, no mesmo SPP, e não responde "filtro ou mais amostras".

**Relação com Li, Wu e Chuang (2012).** Assim como no artigo-espelho, erro baixo não garantiu imagem nítida:
- o gaussiano teve o melhor PSNR em 1 e 4 SPP, mas o SSIM preferiu a mediana e o bilateral;
- em 64 SPP, na cena 1, o gaussiano piorou o PSNR em 2,2 dB, porque borrou mais do que limpou.

O inverso também apareceu. Nestas imagens, em 64 SPP, o bilateral teve SSIM 0,978, maior que o da imagem de 256 SPP sem filtro (0,968), embora o PSNR dela seja 5 dB maior. Aqui, o SSIM ficou mais alto na imagem suavizada que na imagem com mais amostras. Não testamos se isso vale para outras cenas. Por isso as duas métricas, e o voto da turma, aparecem juntas.

## Conclusão

**Resposta à pergunta: depende da métrica e da cena.** Render na GPU e filtros na CPU. A vitória do filtro conta quando ele vence nas 5 seeds contra a imagem sem filtro com a margem de tempo: +7 amostras na cena 1 e +12 na cena 2.

**Na cena 1:**
- pelo SSIM, filtrar com gaussiano ou bilateral compensa de 4 a 64 SPP; em 1 SPP, a vantagem não resiste a 7 amostras a mais;
- pelo PSNR, só compensa em 16 SPP, com o gaussiano ou o bilateral, e essa vitória resiste a 7 amostras a mais, mas não a 21;
- a mediana só compensa em SSIM, a partir de 16 SPP.

**Na cena 2:**
- pelo SSIM, o gaussiano e o bilateral também compensam de 4 a 64 SPP, e a mediana em 16 e 64 SPP;
- pelo PSNR, os filtros ganham em mais casos: o gaussiano em 4, 16 e 64 SPP, o bilateral em 16 e a mediana em 64;
- com 17 amostras a mais, só a vitória do gaussiano em 4 SPP some;
- em 1 SPP, nenhum filtro compensa.

**Voto da turma, só para estas imagens e esta turma.**
- O voto não acompanhou uma métrica só.
- O único mais votado claro, a mediana em 16 SPP, coincidiu com o melhor PSNR. Nos outros SPP houve empate.
- O voto compara os filtros entre si e não entra na resposta "filtro ou mais amostras".

**Limitações.**
- Duas cenas, uma resolução e uma máquina, com o render na GPU e os filtros na CPU. A conclusão depende da razão entre o custo do filtro e o custo de uma amostra.
- Parâmetros fixos calibrados em 16 SPP, conservadores para 1 SPP.
- A métrica perceptual é o voto de uma turma: 27 respostas, 22 no celular, em telas diferentes, numa só cena e num só recorte.
- As duas sessões da cena 2 descartadas por lentidão não tiveram a causa identificada.

**Próximos passos.**
- Testar filtros na GPU ou outra implementação da mediana.
- Testar uma cena mais pesada por amostra.
- Comparar com um filtro guiado por dados da cena, como o de Dammertz et al. (2010).
- Medir em EXR, para testar a saturação e a curva sRGB como causa da inclinação menor que −1.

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

Seguindo o Guia de Integridade Acadêmica da UFG, declaramos o uso de IA neste trabalho.

- **Ferramenta:** Claude (Anthropic), no Claude Code, modelo Claude Opus 5.5.
- **Para que usamos, no CHK3:**
  - scripts de render, filtros, métricas, tempos e figuras (`chk3/scripts/`), a partir do código do CHK2;
  - execução dos experimentos nesta máquina;
  - imagens, gabarito e script do formulário;
  - fechamento do formulário, download das respostas e decodificação dos votos com o gabarito (`chk3/scripts/08_votos.py`);
  - rascunho deste README, do relatório da fase 2, dos slides e do roteiro de falas.
- **O que a IA não fez:** a pergunta de pesquisa, os filtros, as métricas e os parâmetros congelados vieram dos checkpoints anteriores e não foram alterados pela IA. As decisões de aprovar a resposta e o critério de vitória foram da equipe.
- **Expectativa:** o palpite em `chk3/forms/expectativa.md` foi elaborado com a IA a pedido da equipe, antes do envio do formulário e sem acesso às respostas.
- **O que a equipe conferiu:** a preencher pela equipe.
