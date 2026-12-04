# Checkpoint 2: métricas e resultados parciais (27/11/2026)

*Texto pronto para as seções **Resultados** e **Discussão** do README da equipe. As figuras estão em `chk2/figuras/` e os números em `chk2/resultados/`.*

## Resultados

### Execução do protocolo

Todas as etapas previstas até o Checkpoint 2 foram executadas: cena, renders de teste, imagem de calibração, referência, calibração e congelamento dos parâmetros, aplicação dos três filtros e medição das 16 condições.

| Item | Configuração |
| --- | --- |
| Renderizador | Blender 5.3.0, motor Cycles (path tracing), executado por script Python |
| Hardware | Apple M5, GPU Metal de 8 núcleos (todos os tempos na mesma máquina) |
| Imagem | 960 × 540, PNG RGB de 16 bits, transformação de cor *Standard* |
| Fixos | cena, câmera, luz, materiais, até 12 quiques, *clamp* indireto 10, *pixel filter* de 1,5 px |
| Desligados | denoiser e amostragem adaptativa |
| Cena | caixa de Cornell com piso xadrez (textura de alta frequência), parede de tijolos (bordas finas), esfera de vidro (cáustica e *fireflies*), esfera metálica e luz de área pequena (iluminação indireta) |

| Imagem | SPP | Seed | Tempo de render (s) |
| --- | --- | --- | --- |
| Teste | 1 | 0 | 0,35 |
| Teste | 4 | 0 | 0,42 |
| Teste | 16 | 0 | 0,61 |
| Teste | 64 | 0 | 1,40 |
| Ponto extra (fora das 16 condições) | 256 | 0 | 4,55 |
| Calibração | 16 | 2 | 0,66 |
| Referência | 4096 | 1 | 70,24 |

Tempos de parede, mediana de três execuções (referência: uma execução), após um render de aquecimento descartado. A referência tem 64 vezes mais amostras que o maior nível avaliado, acima das 10 vezes recomendadas por Whittle, Jones e Mantiuk (2017).

![Sequência de renders](figuras/fig1_sequencia_renders.png)

### Calibração

Os parâmetros foram escolhidos na imagem de calibração (16 SPP, seed 2) pelo maior SSIM contra a referência e congelados em `resultados/parametros_congelados.json` antes da avaliação.

| Filtro | Grade testada | Parâmetro congelado | SSIM na calibração |
| --- | --- | --- | --- |
| Sem filtro | | | 0,786 |
| Gaussiano | σ de 0,5 a 3,0 px | σ = 0,75 px | 0,933 |
| Mediana | janela 3, 5, 7, 9 | janela 3 × 3 | 0,939 |
| Bilateral | σ espacial 1 a 5 px × σ de cor 0,05 a 0,5 | σ espacial = 3 px, σ de cor = 0,3 | 0,960 |

![Calibração](figuras/fig7_calibracao.png)

### Métricas das 16 condições

PSNR em dB e SSIM contra a referência de 4096 SPP; em negrito, o melhor de cada nível. O custo total é o tempo de render mais o tempo de filtragem (mediana de cinco execuções).

| SPP | Condição | PSNR (dB) | SSIM | Custo total (s) | SPP equivalente (MSE) | SPP equivalente (SSIM) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sem filtro | 19,26 | 0,458 | 0,354 | 1 | 1 |
| 1 | Gaussiano | **24,83** | 0,744 | 0,360 | 4 | 11 |
| 1 | Mediana | 22,46 | **0,774** | 0,448 | 2 | 14 |
| 1 | Bilateral | 21,19 | 0,674 | 0,358 | 2 | 6 |
| 4 | Sem filtro | 24,38 | 0,616 | 0,416 | 4 | 4 |
| 4 | Gaussiano | **29,49** | 0,863 | 0,422 | 15 | 38 |
| 4 | Mediana | 28,45 | 0,855 | 0,510 | 11 | 35 |
| 4 | Bilateral | 27,68 | **0,891** | 0,420 | 9 | 53 |
| 16 | Sem filtro | 29,72 | 0,786 | 0,606 | 16 | 16 |
| 16 | Gaussiano | 32,09 | 0,933 | 0,611 | 29 | 114 |
| 16 | Mediana | **32,92** | 0,940 | 0,698 | 36 | 133 |
| 16 | Bilateral | 32,62 | **0,959** | 0,610 | 33 | 208 |
| 64 | Sem filtro | 35,19 | 0,908 | 1,402 | 64 | 64 |
| 64 | Gaussiano | 32,99 | 0,962 | 1,408 | 37 | 222 |
| 64 | Mediana | 34,87 | 0,971 | 1,493 | 59 | > 256 |
| 64 | Bilateral | **35,56** | **0,979** | 1,407 | 70 | > 256 |

*SPP equivalente*: número de amostras que a imagem **sem filtro** precisaria para atingir o mesmo MSE (ou SSIM), por interpolação em escala log entre os pontos medidos de 1, 4, 16, 64 e 256 SPP. Tabela completa, com SSIM por região, em `resultados/metricas_16_condicoes.csv`.

![Qualidade por custo](figuras/fig3_qualidade_custo.png)

### Relação teórica 1/N

O MSE da imagem sem filtro caiu com inclinação de −0,90 em escala log-log (1 a 256 SPP), perto da previsão teórica de −1 (MSE ∝ 1/N). O desvio é esperado: a própria referência ainda tem ruído e o *clamp* indireto introduz um pequeno viés, ambos somados ao erro medido e mais visíveis quando o erro fica pequeno.

![MSE em log-log](figuras/fig2_loglog_mse.png)

### Espectro do ruído

O espectro radial do resíduo (render menos referência) confirma a leitura de PDSI da proposta. Sem filtro, o ruído de Monte Carlo é quase plano nas frequências médias e altas, ou seja, aproximadamente branco, e sua potência cai de 3,1 a 3,4 vezes a cada quadruplicação de amostras (a teoria prevê 4; a diferença é a mesma da inclinação −0,90). Com 4 SPP, os três filtros cortam as altas frequências: o gaussiano é o passa-baixa mais forte, a mediana fica no meio e o bilateral corta menos, porque preserva as variações grandes de cor. Nenhum filtro reduz o erro nas frequências mais baixas.

![Espectro do ruído](figuras/fig6_espectro_ruido.png)

### Custo

O tempo de render tem uma parte fixa de cerca de 0,30 s (sincronização da cena e escrita do arquivo) e um custo marginal de cerca de 17 ms por amostra por pixel nesta cena e resolução. Por isso, 64 SPP custou 4 vezes o tempo de 1 SPP, e não 64 vezes. Convertido para essa unidade, o custo de filtrar é pequeno:

| Filtro | Tempo de filtragem | Equivale a |
| --- | --- | --- |
| Gaussiano | 5,8 ms | 0,3 SPP |
| Bilateral | 4,4 ms | 0,3 SPP |
| Mediana | 92,9 ms | 5,4 SPP |

### Análise qualitativa

Recortes de três regiões difíceis (piso xadrez, tijolos e cáustica com sombra), com o SSIM de cada região, estão em `figuras/fig4_recortes_01spp.png` e `figuras/fig4_recortes_04spp.png`. Os mapas de erro absoluto estão em `figuras/fig5_mapas_erro_04spp.png` e `figuras/fig5_mapas_erro_16spp.png`.

![Recortes com 4 SPP](figuras/fig4_recortes_04spp.png)

## Discussão (parcial)

**1. Filtrar compensa mais com poucas amostras, como esperado.** O ganho de PSNR do gaussiano foi de +5,6 dB com 1 SPP, +5,1 dB com 4, +2,4 dB com 16 e −2,2 dB com 64. Com 4 SPP filtrado pelo bilateral, o SSIM (0,891) ficou perto do de 64 SPP sem filtro (0,908), com 30% do custo (0,42 s contra 1,40 s).

**2. Uma métrica só não basta, como no artigo-espelho.** As métricas discordam sobre o melhor filtro. Pelo PSNR, o gaussiano vence com 1 e 4 SPP; pelo SSIM, vencem a mediana (1 SPP) e o bilateral (4 a 64 SPP). A discordância também aparece no tamanho do ganho: pelo MSE, 4 SPP filtrado equivale a 9 a 15 SPP sem filtro; pelo SSIM, a 35 a 53. O SSIM premia muito a suavização de regiões lisas (na parede lisa, o bilateral com 16 SPP chega a 0,988), enquanto o MSE pune qualquer desvio, inclusive o borramento. Isso reproduz o achado de Li, Wu e Chuang (2012) de que erro baixo não garante imagem nítida, aqui também no sentido inverso.

**3. O gaussiano borra quando o ruído já é baixo.** Com 64 SPP, o gaussiano piorou o PSNR em 2,2 dB e ficou abaixo da imagem sem filtro no SSIM local dos tijolos (0,946 contra 0,948): o borramento das bordas passou a pesar mais que o ruído removido. O bilateral foi o único filtro que melhorou as duas métricas em todos os níveis.

**4. Cada filtro tem um ponto forte, como previsto na proposta.** O bilateral preserva as bordas finas dos tijolos (SSIM local 0,944 com 4 SPP, contra 0,894 do gaussiano), mas deixa passar pontos isolados muito brilhantes, porque eles diferem demais em cor dos vizinhos. A mediana remove esses pontos e foi a melhor em SSIM com 1 SPP, mas é de 16 a 21 vezes mais lenta que os outros dois. A região da cáustica continua difícil para todos os filtros (SSIM local entre 0,65 e 0,78 com 4 SPP).

**5. Nenhum filtro clássico substitui amostras nas baixas frequências.** O espectro mostra que o erro de baixa frequência (manchas largas de iluminação errada) fica intacto depois da filtragem. Esse é o limite de um pós-filtro aplicado só à imagem final e indica onde métodos guiados por informações da cena, como o de Dammertz et al. (2010), levam vantagem.

**Limitações até aqui.** Uma única cena e uma única seed por nível. Os parâmetros, congelados com 16 SPP, são conservadores para 1 SPP (σ = 0,75 px é fraco para esse nível de ruído), como exige o protocolo de parâmetros fixos. A contagem automática de *fireflies* (coluna `fireflies` do CSV) confunde pontos de ruído com bordas reais de alto contraste (a própria referência tem 742 pixels marcados) e não foi usada nas conclusões.

**Próximos passos (Checkpoint 3, 04/12).** Repetir as condições com mais seeds para ter barras de variação; comparar em tempo igual cada condição filtrada com a imagem sem filtro de custo mais próximo; testar uma segunda cena; e fechar a resposta à pergunta de pesquisa com o mapa de qualidade por custo.

## Reprodução

```bash
cd chk2
blender -b --factory-startup -P scripts/01_cena_e_renders.py -- --repeticoes 3   # cena e renders (~1,5 min no M5)
.venv/bin/python scripts/02_filtros_e_metricas.py                                  # calibração, filtros e métricas
.venv/bin/python scripts/03_figuras.py                                             # figuras
```
