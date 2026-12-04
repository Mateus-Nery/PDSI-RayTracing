# Roteiro de fala · CHK2 (cerca de 8 min + perguntas)

A divisão entre os quatro integrantes fica a critério da equipe; uma sugestão é por blocos: 1–3, 4–5, 6–8, 9–10.

| Slide | Tempo | Fala (essencial) |
| --- | --- | --- |
| 1 · Capa | 15 s | "No CHK1 apresentamos a pergunta e a metodologia. Hoje trazemos as métricas das 16 condições." |
| 2 · Turing | 50 s | "Nosso nome vem da arquitetura Turing, de 2018, a primeira GPU com ray tracing em hardware: 10 GigaRays por segundo. Parece muito, mas em 1080p a 60 quadros dá uns 80 raios por pixel por quadro, e cada amostra gasta vários raios. A resposta da própria NVIDIA foi um denoiser. Nós testamos a versão clássica de PDSI dessa ideia." |
| 3 · Execução | 50 s | "O protocolo rodou por inteiro no Blender Cycles: 1, 4, 16 e 64 amostras com seed 0, calibração com seed 2, referência de 4096 com seed 1. Um achado de custo: o tempo tem uma parte fixa de 0,3 s, então 64 amostras custaram 4 vezes o tempo de 1, e não 64." |
| 4 · Calibração | 40 s | "Os parâmetros foram escolhidos numa imagem separada, pelo maior SSIM, e congelados antes da avaliação: gaussiano σ 0,75; mediana 3 × 3; bilateral σ espacial 3 e σ de cor 0,3." |
| 5 · Tabela | 60 s | "Em negrito, o melhor de cada nível. PSNR e SSIM discordam em 1 e 4 amostras. Só o bilateral melhorou as duas métricas em todos os níveis. Filtrar custa pouco: gaussiano e bilateral equivalem a 0,3 amostra; a mediana, a 5." |
| 6 · Qualidade × custo | 60 s | "4 amostras com bilateral dão SSIM 0,891 em 0,42 s; 64 sem filtro dão 0,908 em 1,40 s. Mas o ganho depende da métrica: pelo SSIM, 4 filtrado vale de 35 a 53 amostras; pelo MSE, só de 9 a 15." |
| 7 · Teoria | 50 s | "O erro sem filtro caiu com inclinação −0,90, perto do −1 da teoria. O ganho do gaussiano encolhe: +5,6 dB com 1 amostra, −2,2 dB com 64. Ali o borramento pesa mais que o ruído." |
| 8 · Espectro | 60 s | "A leitura de PDSI: o resíduo é quase plano no espectro, ruído branco. Os filtros são passa-baixas e cortam as altas frequências. Mas nenhum mexe nas baixas: manchas largas de luz errada só saem com mais amostras." |
| 9 · Recortes | 50 s | "É por isso que uma métrica só não basta. O gaussiano borra a argamassa; a mediana limpa os pontos brilhantes; o bilateral preserva bordas, mas deixa passar pontos isolados. A cáustica é difícil para todos." |
| 10 · Fechamento | 40 s | "Resposta parcial: filtrar compensa com poucas amostras; com muitas, só o bilateral. Para o CHK3: mais seeds, comparação em tempo igual, uma segunda cena e o mapa final." |

## Perguntas prováveis

- **Por que a inclinação não deu exatamente −1?** A referência de 4096 amostras ainda tem ruído, que se soma ao erro medido, e o *clamp* indireto introduz um pequeno viés. Os dois pesam mais quando o erro fica pequeno, o que achata a curva no fim.
- **Por que o SSIM dá ganhos tão maiores que o MSE?** O SSIM compara estrutura local e premia muito a suavização de regiões lisas (paredes). O MSE pune qualquer desvio, inclusive o borramento de bordas. Por isso reportamos os dois.
- **Os parâmetros não deveriam mudar por nível de amostragem?** O protocolo do artigo-espelho fixa os parâmetros para que a comparação seja justa. O custo disso é que σ 0,75 é fraco para 1 amostra. Podemos mostrar a variação por nível no CHK3, separada da avaliação principal.
- **Por que a mediana é tão mais lenta?** Ela ordena os valores da janela em cada pixel; gaussiano e bilateral são somas ponderadas, bem otimizadas no SciPy e no OpenCV.
- **O tempo de render é justo?** Sim: mesma máquina, mediana de três execuções e um render de aquecimento descartado. A parte fixa (0,3 s) está incluída porque faz parte do custo real de gerar a imagem.
- **E as fireflies?** A contagem automática que testamos confunde fireflies com bordas reais de alto contraste (a própria referência tem 742 pixels marcados), então ela não entrou nas conclusões. A análise das fireflies ficou qualitativa, nos recortes.
- **Como a NVIDIA resolve hoje?** Com denoisers guiados por IA e por dados extras da cena (normais, profundidade), o que vai além do nosso escopo de filtros clássicos. Dammertz et al. (2010) é o exemplo clássico de filtro guiado.
