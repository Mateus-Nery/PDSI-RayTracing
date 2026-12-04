# CHK3 · Fase 2: experimentos (Checkpoint 2)

Todos os números saem de arquivos em `chk3/` e foram medidos nesta máquina (2 × RTX 5070 Ti com OptiX; filtros na CPU Intel Core Ultra 5 245KF; ver `ambiente.md`). Os filtros usam os parâmetros congelados do CHK2 (gaussiano σ = 0,75; mediana 3×3; bilateral σ_espacial = 3 e σ_cor = 0,3), sem recalibrar. Cada imagem é comparada com a referência da própria cena (4096 SPP, seed 1).

Para refazer tudo do zero: `bash chk3/scripts/refaz_tudo.sh`.

## Resposta à pergunta (aprovada pela equipe em 03/12)

**Depende da métrica e da cena.** Render na GPU e filtros na CPU.

**Critério de vitória.** Uma vitória do filtro conta quando ele vence nas 5 seeds com a imagem sem filtro recebendo N + extras + a margem de tempo:
- **margem:** +7 amostras na cena 1 e +12 na cena 2 (seção 3);
- **teste mais pessimista:** também informamos o resultado com +21 amostras na cena 1 e +17 na cena 2.

**Cena 1.**
- **SSIM:** filtrar com gaussiano ou bilateral compensa de 4 a 64 SPP. Em 1 SPP, a vantagem não resiste a 7 amostras a mais.
- **PSNR:** só compensa em 16 SPP, com o gaussiano ou o bilateral. Essa vitória resiste a 7 amostras a mais, mas não a 21.
- **Mediana:** só compensa em SSIM, a partir de 16 SPP.

**Cena 2.**
- **SSIM:** o gaussiano e o bilateral também compensam de 4 a 64 SPP; a mediana, em 16 e 64 SPP.
- **PSNR:** os filtros ganham em mais casos:
  - o gaussiano, em 4, 16 e 64 SPP;
  - o bilateral, em 16 SPP;
  - a mediana, em 64 SPP.
- **Com +17 amostras:** a vitória do gaussiano em 4 SPP some; as outras se mantêm.
- **Em 1 SPP:** nenhum filtro compensa.

## 1. As 16 condições (cena 1, seed 0)

Fonte: `chk3/resultados.csv`.
- **Tempo de render:** mediana de 3 renders, depois de 1 aquecimento descartado.
- **Tempo de filtro:** mediana de 5 execuções.

| SPP | Filtro | MSE | PSNR (dB) | SSIM | Render (s) | Filtro (ms) | Custo total (s) |
|---|---|---|---|---|---|---|---|
| 1 | sem filtro | 0,01185 | 19,26 | 0,458 | 0,664 | 0,0 | 0,664 |
| 1 | gaussiano | 0,00329 | 24,83 | 0,744 | 0,664 | 9,9 | 0,673 |
| 1 | mediana | 0,00568 | 22,46 | 0,774 | 0,664 | 113,7 | 0,777 |
| 1 | bilateral | 0,00761 | 21,19 | 0,674 | 0,664 | 4,9 | 0,668 |
| 4 | sem filtro | 0,00364 | 24,38 | 0,616 | 0,652 | 0,0 | 0,652 |
| 4 | gaussiano | 0,00112 | 29,49 | 0,863 | 0,652 | 9,0 | 0,661 |
| 4 | mediana | 0,00143 | 28,45 | 0,855 | 0,652 | 117,7 | 0,769 |
| 4 | bilateral | 0,00171 | 27,68 | 0,891 | 0,652 | 4,8 | 0,657 |
| 16 | sem filtro | 0,00107 | 29,72 | 0,786 | 0,671 | 0,0 | 0,671 |
| 16 | gaussiano | 0,00062 | 32,09 | 0,933 | 0,671 | 9,6 | 0,681 |
| 16 | mediana | 0,00051 | 32,92 | 0,940 | 0,671 | 116,8 | 0,788 |
| 16 | bilateral | 0,00055 | 32,62 | 0,959 | 0,671 | 5,0 | 0,676 |
| 64 | sem filtro | 0,00030 | 35,19 | 0,908 | 0,742 | 0,0 | 0,742 |
| 64 | gaussiano | 0,00050 | 32,99 | 0,962 | 0,742 | 9,1 | 0,751 |
| 64 | mediana | 0,00033 | 34,87 | 0,971 | 0,742 | 114,9 | 0,857 |
| 64 | bilateral | 0,00028 | 35,56 | 0,978 | 0,742 | 5,0 | 0,747 |
| 256 | sem filtro | 0,00008 | 40,83 | 0,968 | 1,119 | 0,0 | 1,119 |

**PSNR e SSIM** são iguais aos do CHK2. A diferença é menor que 0,001 dB, porque o Cycles gera a mesma imagem com a mesma seed (`resultados/sanidade.csv`).

**Tempos.** O que muda são os tempos:
- **Render:** fica quase plano de 1 a 64 SPP, entre 0,65 e 0,74 s, porque o custo fixo domina.
- **Filtros nesta CPU:**
  - o gaussiano levou cerca de 9 ms, contra 6 ms no M5;
  - a mediana levou cerca de 115 ms, contra 94 ms;
  - o bilateral levou cerca de 5 ms, contra 4 ms.

## 2. Seeds 0, 3, 4, 5 e 6

Fonte: `resultados/resumo_seeds.csv`. Cada célula traz a média ± o desvio-padrão, no formato PSNR (dB) / SSIM.

**Cena 1**

| SPP | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| 1 | 19,25 ± 0,01 / 0,457 ± 0,001 | 24,85 ± 0,03 / 0,742 ± 0,001 | 22,48 ± 0,02 / 0,773 ± 0,000 | 21,16 ± 0,02 / 0,673 ± 0,001 |
| 4 | 24,40 ± 0,02 / 0,616 ± 0,001 | 29,52 ± 0,02 / 0,863 ± 0,000 | 28,47 ± 0,02 / 0,855 ± 0,001 | 27,71 ± 0,03 / 0,891 ± 0,001 |
| 16 | 29,71 ± 0,03 / 0,786 ± 0,001 | 32,09 ± 0,01 / 0,933 ± 0,000 | 32,92 ± 0,03 / 0,939 ± 0,000 | 32,58 ± 0,06 / 0,959 ± 0,000 |
| 64 | 35,20 ± 0,03 / 0,908 ± 0,000 | 32,98 ± 0,01 / 0,962 ± 0,000 | 34,87 ± 0,02 / 0,971 ± 0,000 | 35,56 ± 0,02 / 0,978 ± 0,000 |

Em 256 SPP sem filtro, a média é 40,84 ± 0,04 dB / 0,968, com custo de 1,126 s.

**A variação entre seeds é muito menor que a diferença entre os filtros.**
- **Seeds:** o maior desvio-padrão foi 0,06 dB em PSNR e 0,0012 em SSIM.
- **Filtros, na cena 1:** a menor diferença entre dois filtros vizinhos na ordem foi 0,33 dB em PSNR e 0,0067 em SSIM.
- **Nas 32 comparações das duas cenas:** nenhum par de filtros ficou a menos de 2 desvios-padrão um do outro (`resultados/analise.json`).
- **Por isso,** a ordem dos filtros não depende da seed.

## 3. Tempo igual

**Ajuste de tempo.** O ajuste foi feito nesta máquina, uma vez por cena, com N = 1, 2, 4, … 1024, na mesma sessão e com mediana de 3 renders por ponto (`tempos_ajuste.csv`, `resultados/ajuste_tempo.json`):
- **cena 1:** t(N) = 0,661 s + 1,912 ms · N, com R² = 0,999 e maior resíduo de 27 ms;
- **cena 2:** t(N) = 0,637 s + 1,995 ms · N, com R² = 0,9996 e maior resíduo de 23 ms.

**Sessões descartadas.** A primeira sessão de ajuste e a primeira de tempo igual da cena 2, ambas em 03/12 à tarde, saíram mais lentas:
- **o que se viu:** 1,03 s em 1 SPP e 4,5 ms por amostra. Na sessão base da mesma cena, 1 SPP levou 0,60 s;
- **a causa:** não foi identificada;
- **o risco:** com b inflado, as amostras extras ficariam menores, o que favorece o filtro;
- **o que foi feito:** as duas sessões foram refeitas com a GPU ociosa, e os arquivos antigos estão em `resultados/descartado_cena2_lenta/`.

**Amostras extras.** São `ceil(t_filtro / b)`, sendo `t_filtro` a mediana das seeds na cena:

| Filtro | Cena 1 | Cena 2 |
|---|---|---|
| Gaussiano | +5 ou +6 | +5 |
| Bilateral | +3 | +3 |
| Mediana | +60 a +63 | +53 a +60 |

No M5 eram cerca de 0,3, 0,3 e 5,4 amostras. Aqui a GPU fica muito mais rápida por amostra, enquanto os filtros continuam na CPU.

**Como foi medido.** As imagens "N + extras sem filtro" foram renderizadas de verdade, com as seeds 0, 3, 4, 5 e 6. O N foi renderizado de novo na mesma sessão para comparar os tempos.

**Tempo medido e margem.** A diferença entre "render N + filtro" e "render N + extras" não é zero:

| | Cena 1 | Cena 2 |
|---|---|---|
| Maior diferença, na média das seeds | 13,2 ms | 23,2 ms |
| Maior diferença, numa seed | 39,7 ms | 33,5 ms |

**Conversão em amostras.** Convertemos a diferença com k = ceil(|diferença| / b):
- **margem de tempo (k_media):** +7 amostras na cena 1 e +12 na cena 2;
- **teste mais pessimista (k_seed):** +21 na cena 1 e +17 na cena 2.

**Renders de margem.** Renderizamos a imagem sem filtro também com N + extras + k (`resultados/margem_plano.json`).

**Critério de vitória.** O filtro vence quando vence nas 5 seeds contra a imagem sem filtro com a margem de tempo.

### 3.1 Tempo igual exato

Fonte: `resultados/tempo_igual_resumo.csv`; os valores por seed estão em `resultados/tempo_igual.csv`.

**Cena 1**

| N | Filtro | Extras | Sem filtro com | Custo filtrado (s) | Render N+extras (s) | PSNR filtro × sem | SSIM filtro × sem | Filtro vence em PSNR | Filtro vence em SSIM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | gaussiano | +5 | 6 SPP | 0,642 | 0,651 | 24,85 × 25,79 | 0,742 × 0,663 | 0/5 | 5/5 |
| 1 | mediana | +60 | 61 SPP | 0,747 | 0,758 | 22,48 × 34,88 | 0,773 × 0,902 | 0/5 | 0/5 |
| 1 | bilateral | +3 | 4 SPP | 0,637 | 0,650 | 21,16 × 24,40 | 0,673 × 0,616 | 0/5 | 5/5 |
| 4 | gaussiano | +5 | 9 SPP | 0,659 | 0,655 | 29,52 × 27,30 | 0,863 × 0,713 | 5/5 | 5/5 |
| 4 | mediana | +63 | 67 SPP | 0,770 | 0,765 | 28,47 × 35,26 | 0,855 × 0,909 | 0/5 | 0/5 |
| 4 | bilateral | +3 | 7 SPP | 0,655 | 0,650 | 27,71 × 26,34 | 0,891 × 0,681 | 5/5 | 5/5 |
| 16 | gaussiano | +6 | 22 SPP | 0,675 | 0,677 | 32,09 × 30,78 | 0,933 × 0,816 | 5/5 | 5/5 |
| 16 | mediana | +62 | 78 SPP | 0,782 | 0,785 | 32,92 × 35,90 | 0,939 × 0,918 | 0/5 | 5/5 |
| 16 | bilateral | +3 | 19 SPP | 0,671 | 0,677 | 32,58 × 30,18 | 0,959 × 0,800 | 5/5 | 5/5 |
| 64 | gaussiano | +5 | 69 SPP | 0,783 | 0,779 | 32,98 × 35,40 | 0,962 × 0,910 | 0/5 | 5/5 |
| 64 | mediana | +61 | 125 SPP | 0,888 | 0,882 | 34,87 × 37,84 | 0,971 × 0,942 | 0/5 | 5/5 |
| 64 | bilateral | +3 | 67 SPP | 0,779 | 0,765 | 35,56 × 35,26 | 0,978 × 0,909 | 5/5 | 5/5 |

**Cena 2**

| N | Filtro | Extras | Sem filtro com | Custo filtrado (s) | Render N+extras (s) | PSNR filtro × sem | SSIM filtro × sem | Filtro vence em PSNR | Filtro vence em SSIM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | gaussiano | +5 | 6 SPP | 0,625 | 0,643 | 25,09 × 25,68 | 0,727 × 0,639 | 0/5 | 5/5 |
| 1 | mediana | +59 | 60 SPP | 0,732 | 0,755 | 23,02 × 35,22 | 0,731 × 0,907 | 0/5 | 0/5 |
| 1 | bilateral | +3 | 4 SPP | 0,620 | 0,633 | 20,73 × 24,31 | 0,583 × 0,588 | 0/5 | 0/5 |
| 4 | gaussiano | +5 | 9 SPP | 0,642 | 0,642 | 31,47 × 27,22 | 0,868 × 0,694 | 5/5 | 5/5 |
| 4 | mediana | +60 | 64 SPP | 0,751 | 0,756 | 30,19 × 35,66 | 0,867 × 0,914 | 0/5 | 0/5 |
| 4 | bilateral | +3 | 7 SPP | 0,638 | 0,644 | 29,08 × 26,23 | 0,876 × 0,658 | 5/5 | 5/5 |
| 16 | gaussiano | +5 | 21 SPP | 0,675 | 0,669 | 36,04 × 30,71 | 0,945 × 0,807 | 5/5 | 5/5 |
| 16 | mediana | +57 | 73 SPP | 0,777 | 0,769 | 35,35 × 36,05 | 0,943 × 0,919 | 0/5 | 5/5 |
| 16 | bilateral | +3 | 19 SPP | 0,670 | 0,669 | 33,78 × 30,29 | 0,954 × 0,795 | 5/5 | 5/5 |
| 64 | gaussiano | +5 | 69 SPP | 0,765 | 0,772 | 38,72 × 35,82 | 0,976 × 0,916 | 5/5 | 5/5 |
| 64 | mediana | +53 | 117 SPP | 0,861 | 0,863 | 39,24 × 38,06 | 0,976 × 0,944 | 5/5 | 5/5 |
| 64 | bilateral | +3 | 67 SPP | 0,761 | 0,762 | 35,94 × 35,67 | 0,969 × 0,914 | 5/5 | 5/5 |

### 3.2 Com a margem de tempo

ΔPSNR e ΔSSIM são "filtrado − sem filtro" no tempo igual exato, na média das 5 seeds. As colunas "+k" dizem em quantas seeds o filtro ainda vence quando a imagem sem filtro recebe k amostras a mais.

**Cena 1** (margem de tempo +7; teste pessimista +21)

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


**Cena 2** (margem de tempo +12; teste pessimista +17)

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

As figuras `figuras/tempo_igual.png` e `figuras/mapa_qualidade_custo.png` mostram esses dados.
- **Barras:** a diferença contra a imagem sem filtro com a margem de tempo.
- **Círculos:** o tempo igual exato.
- **✓:** marca as vitórias nas 5 seeds.

**Custo total.** No mapa, os pontos de 1 a 64 SPP ficam entre 0,6 e 0,9 s nas duas cenas, porque o custo fixo de render, de cerca de 0,65 s, domina o custo total.

**Observação sobre o SSIM nestas imagens.** Na cena 1, em 64 SPP, o bilateral tem SSIM 0,978. É mais que a imagem de 256 SPP sem filtro, com 0,968, embora o PSNR dela seja 5 dB maior. Nestas imagens, o SSIM ficou mais alto na imagem suavizada que na imagem com mais amostras. Não testamos se isso vale para outras cenas ou outros parâmetros do SSIM.

## 4. Segunda cena

**Como foi montada.** A segunda cena usa o mesmo script, com `--cena 2`. Os filtros mantêm os mesmos parâmetros. Mudam:
- **posições:** esferas e cubo em outros lugares;
- **materiais:** vidro levemente fosco, cobre rugoso e plástico brilhante;
- **texturas:** xadrez mais fino no piso e listras na parede no lugar dos tijolos;
- **luz:** duas luzes de área menores, fora do centro e coloridas.

Ela tem referência própria de 4096 SPP com seed 1. A figura `figuras/cenas.png` mostra as duas cenas.

**Cena 2: média ± desvio-padrão de 5 seeds, PSNR (dB) / SSIM**

| SPP | Sem filtro | Gaussiano | Mediana | Bilateral |
|---|---|---|---|---|
| 1 | 18,54 ± 0,01 / 0,392 ± 0,001 | 25,09 ± 0,01 / 0,727 ± 0,001 | 23,02 ± 0,02 / 0,731 ± 0,001 | 20,73 ± 0,01 / 0,583 ± 0,001 |
| 4 | 24,31 ± 0,02 / 0,588 ± 0,000 | 31,47 ± 0,03 / 0,868 ± 0,000 | 30,19 ± 0,03 / 0,867 ± 0,000 | 29,08 ± 0,04 / 0,876 ± 0,000 |
| 16 | 29,78 ± 0,03 / 0,780 ± 0,000 | 36,04 ± 0,04 / 0,945 ± 0,000 | 35,35 ± 0,06 / 0,943 ± 0,000 | 33,78 ± 0,05 / 0,954 ± 0,000 |
| 64 | 35,66 ± 0,01 / 0,914 ± 0,000 | 38,72 ± 0,01 / 0,976 ± 0,000 | 39,24 ± 0,03 / 0,976 ± 0,000 | 35,94 ± 0,01 / 0,969 ± 0,000 |

**A ordem dos filtros se mantém em 1 e 4 SPP, nas duas métricas.**
- **Em 1 SPP:** o gaussiano lidera em PSNR e a mediana em SSIM.
- **Em 4 SPP:** o gaussiano lidera em PSNR e o bilateral em SSIM.

**Em 16 e 64 SPP, a ordem muda.**
- **16 SPP:** na cena 2, o gaussiano passa a liderar em PSNR. Em SSIM, o bilateral continua em primeiro.
- **64 SPP:** a mediana lidera nas duas métricas.

**A maior diferença aparece em 64 SPP.**
- Na cena 2, os três filtros melhoram também o PSNR. O gaussiano ganha 3,1 dB.
- Na cena 1, o gaussiano e a mediana pioravam o PSNR.
- Portanto, "a vantagem some com mais amostras" depende da cena. Na cena 1, o xadrez e os tijolos têm detalhes finos de alto contraste, que o borrão penaliza.

**Em tempo igual, a resposta em PSNR não se repete.** Na cena 2, mais filtros vencem com a margem de tempo, como mostra a seção 3.2.

## 5. Frequência

A figura é `figuras/espectro_4spp.png`, com os dados em `resultados/espectro_4spp.json`. Ela mostra o espectro radial do resíduo (imagem − referência), em luminância, em 4 SPP com seed 0. Sobre ele está |H(f)|² = exp(−4π²σ²f²), com σ = 0,75 e o Nyquist em 0,5 ciclo/pixel.

**Critério.** Usamos a razão "potência do resíduo com filtro ÷ sem filtro", em média por faixa de frequência.
- **Gaussiano:** como ele é linear, a razão pode ser comparada com |H(f)|². Para separar o que é ruído, aplicamos o gaussiano também à referência:
  - o resíduo filtrado é G∗ruído + (G∗referência − referência);
  - a primeira parcela deve seguir |H(f)|²;
  - a segunda é o erro de borrar a própria cena.
- **Mediana e bilateral:** não são lineares e não têm resposta em frequência. Para eles, a razão descreve o efeito medido nesta imagem, com este nível de ruído, e não uma propriedade do filtro.

| Faixa (ciclos/pixel) | \|H(f)\|² | Gaussiano | Gaussiano, só o ruído | Gaussiano, cena borrada | Mediana | Bilateral |
|---|---|---|---|---|---|---|
| 0 a 0,1 | 0,93 | 1,06 | 0,93 | 0,12 | 1,27 | 1,00 |
| 0,1 a 0,25 | 0,51 | 0,89 | 0,51 | 0,41 | 0,78 | 0,66 |
| 0,25 a 0,4 | 0,11 | 0,29 | 0,11 | 0,21 | 0,24 | 0,45 |
| 0,4 a 0,5 | 0,01 | 0,07 | 0,02 | 0,05 | 0,13 | 0,42 |

**Sem filtro.** O resíduo é quase plano em alta frequência, como se espera de ruído branco.

**O gaussiano fecha com a teoria.**
- A parte do ruído segue |H(f)|² em todas as faixas, por exemplo 0,51 contra 0,51 entre 0,1 e 0,25 ciclo/pixel.
- O resíduo total fica acima da curva porque soma o erro de borrar a cena.
- Esse erro aparece como picos nas frequências do xadrez e dos tijolos, em torno de 0,12, 0,18, 0,25 e 0,30 ciclo/pixel.

**Mediana e bilateral: o efeito medido.**
- **Os três reduzem o resíduo de alta frequência.** Entre 0,4 e 0,5 ciclo/pixel sobram:
  - 7% no gaussiano;
  - 13% na mediana;
  - 42% no bilateral.
- **Por que o bilateral corta menos:** ele não suaviza onde a diferença de cor passa de σ_cor = 0,3.
- **Nenhum reduz o resíduo de baixa frequência (0 a 0,1).**
  - O bilateral fica em 1,00.
  - O gaussiano sobe para 1,06, por causa da cena borrada.
  - A mediana sobe para 1,27.

**Comparação com o CHK2.** O CHK2 dizia que os três filtros cortam as altas frequências, com o gaussiano como o passa-baixa mais forte, a mediana no meio e o bilateral cortando menos. Dizia também que nenhum reduz o erro nas frequências mais baixas.
- **O que se confirma:** a ordem e a observação sobre as baixas frequências.
- **O que muda:** só o gaussiano é passa-baixa em sentido estrito. Para a mediana e o bilateral, "cortar altas frequências" descreve o efeito medido nesta imagem, não uma resposta em frequência.
- **Uma afirmação retirada:** na versão do Checkpoint 2 deste relatório, escrevemos que a mediana e o bilateral "não se comportam como passa-baixa". Não havia um critério que sustentasse isso, então retiramos.

A figura pequena para o slide é `figuras/escuro/espectro_slide.png`.

## 6. Regiões difíceis

As figuras `figuras/recortes_01spp.png`, `_04spp`, `_16spp` e `_64spp` mostram, lado a lado, xadrez, tijolos e cáustica com sombra, com a seed 0. A ampliação é por vizinho mais próximo, e cada recorte traz o SSIM local.

Em 4 SPP:

| Região | Sem filtro | Gaussiano | Mediana | Bilateral | Melhor |
|---|---|---|---|---|---|
| Xadrez | 0,742 | 0,893 | 0,896 | 0,877 | mediana |
| Tijolos | 0,718 | 0,894 | 0,904 | 0,944 | bilateral |
| Cáustica e sombra | 0,545 | 0,777 | 0,729 | 0,653 | gaussiano |

O bilateral é o melhor nos tijolos e o pior dos três filtros na cáustica. Na cáustica, os pontos brilhantes passam o limiar de cor e continuam visíveis.

## 7. Revisão das afirmações do CHK2

Os dados estão em `resultados/analise.json`, na chave `revisao_chk2`.

1. **PSNR e SSIM discordam em 1, 4 e 16 SPP.** Confirmado, com a seed 0 e com a média das seeds. O melhor filtro por métrica é:

   | SPP | Pelo PSNR | Pelo SSIM |
   |---|---|---|
   | 1 | gaussiano | mediana |
   | 4 | gaussiano | bilateral |
   | 16 | mediana | bilateral |
   | 64 | bilateral | bilateral |

   Em 64 SPP, as duas métricas concordam no melhor filtro, mas não na ordem. O PSNR põe a imagem sem filtro em segundo lugar; o SSIM, em último.

2. **A curva do erro sem filtro é menos inclinada no começo.** Recalculado. A inclinação log-log do MSE por trecho, na média das seeds, foi:
   - −0,86 de 1 a 4 SPP;
   - −0,88 de 4 a 16 SPP;
   - −0,91 de 16 a 64 SPP;
   - −0,94 de 64 a 256 SPP.

   O ajuste total dá −0,90; a teoria prevê −1. Os números do M5 dão os mesmos trechos. Portanto, a curva é menos inclinada no começo e se aproxima de −1 no fim. Saturação e curva sRGB continuam como hipóteses de causa não testadas, e o teste em EXR não foi feito. A figura é `figuras/loglog_mse.png`.

3. **Em 64 SPP, os três filtros melhoram o SSIM e só o bilateral melhora as duas métricas.** Confirmado na cena 1, nas 5 seeds: o bilateral ganha 0,36 dB em PSNR. Na cena 2 isso não se repete, porque os três filtros melhoram as duas métricas.

4. **Linearidade.** Só o gaussiano é linear e passa-baixa em sentido estrito, e a parte do ruído dele segue |H(f)|². A mediana e o bilateral também reduzem o resíduo de alta frequência nesta imagem (13% e 42% sobram entre 0,4 e 0,5 ciclo/pixel), mas isso é efeito medido, não resposta em frequência (seção 5).

5. **"A mediana é mais lenta" vale para a implementação usada.**
   - A mediana usa `scipy.ndimage.median_filter`, na CPU, com um núcleo, e levou cerca de 115 ms.
   - O gaussiano usa `scipy.ndimage.gaussian_filter` e levou cerca de 9 ms.
   - O bilateral usa `cv2.bilateralFilter` e levou cerca de 5 ms.
   - Outra implementação, como o `medianBlur` do OpenCV ou uma em GPU, poderia mudar isso. Não foi testado.

6. **Grade de calibração realmente testada no CHK2.** O critério foi o maior SSIM em 16 SPP com a seed 2. Ao todo foram 32 combinações:
   - **gaussiano:** σ ∈ {0,5; 0,75; 1; 1,25; 1,5; 2; 2,5; 3}, ou seja, 8 valores;
   - **mediana:** janela ∈ {3, 5, 7, 9}, ou seja, 4 valores;
   - **bilateral:** σ_espacial ∈ {1, 2, 3, 5} × σ_cor ∈ {0,05; 0,1; 0,2; 0,3; 0,5}, ou seja, 20 combinações.

## Arquivos

- **Uma linha por cena, seed, SPP e filtro:** `chk3/resultados.csv`. São 505 linhas, com papel `base`, `extra_256`, `tempo_igual` ou `margem`.
- **Tempos:**
  - de render: `chk3/tempos_render.csv`, com todas as sessões e repetições;
  - dos filtros: `chk3/tempos_filtro.csv`;
  - do ajuste de t(N): `chk3/tempos_ajuste.csv`.
- **Resumos e análise:** `chk3/resultados/`, com:
  - `resumo_seeds.csv`;
  - `tempo_igual.csv` e `tempo_igual_resumo.csv` (com as colunas de margem);
  - `tempo_igual_plano.json` e `margem_plano.json`;
  - `descartado_cena2_lenta/`, com as duas sessões lentas da cena 2, descartadas;
  - `analise.json`;
  - `ajuste_tempo.json`;
  - `espectro_4spp.json`;
  - `sanidade.csv`;
  - os logs de cada sessão de render.
- **Figuras:**
  - para o README, em `chk3/figuras/`;
  - para os slides, em fundo preto, em `chk3/figuras/escuro/`.
- **Scripts:**
  - `chk3/scripts/01_renders.py` a `06_figuras.py`;
  - `refaz_tudo.sh`, que roda todos em ordem.

## Reprodução do zero (03/12/2026)

Rodamos `chk3/scripts/refaz_tudo.sh` do zero numa cópia do repositório.
- **Imagens:** saíram iguais. Nas 300 linhas de métricas em comum, a maior diferença foi 0,00001 dB de PSNR e 0 de SSIM.
- **Tempos:** variam de uma execução para outra. As amostras extras mudaram em até 2. A margem saiu +9 na cena 1 e +10 na cena 2 (aqui, +7 e +12); o teste pessimista, +29 e +18 (aqui, +21 e +17).
- **Vitórias pelo critério:** foram as mesmas nas 24 condições.
- **Fora do critério:** no teste pessimista da cena 1, o gaussiano em 4 SPP deixou de vencer em SSIM (+29). No tempo igual exato da cena 2, o bilateral em 1 SPP passou a vencer em SSIM (com 3 extras em vez de 4), mas continua perdendo com a margem.

As tabelas acima são as da execução registrada em `chk3/resultados/`.
