# Roteiro de falas · CHK3 (6:40 + 3 min de perguntas)

**Ordem invertida.** A apresentação vai do resultado para trás: Ato 4 → Ato 1. Cada transição responde "como sabemos disso?".

**Apresentadores.** A equipe define. Se forem dois: um fala os slides 1 a 5 (3:40) e o outro, os slides 6 a 10 (3:00).

**De onde vêm os números.** Todo número abaixo sai de um arquivo em `chk3/`:
- `resultados/tempo_igual_resumo.csv`, `resumo_seeds.csv`, `margem_plano.json`, `analise.json` e `espectro_4spp.json`;
- `resultados.csv`.

**Votos.** Os números dos votos ficam pendentes até a análise de `chk3/forms/respostas.csv`.

---

## 1 · Ato 4: a resposta (0:40)

"Nossa pergunta desde o CHK1: filtrar uma imagem renderizada com poucas amostras compensa mais do que renderizar com mais amostras? A resposta é: depende da métrica e da cena.

Pelo SSIM, que mede estrutura, o gaussiano e o bilateral compensam de 4 a 64 amostras, nas duas cenas.

Pelo PSNR, que mede o erro pixel a pixel, na cena 1 só compensa em 16 amostras; na cena 2, em mais casos.

E com 1 amostra, a vantagem não resiste à margem de tempo.

Tudo isso em tempo igual: a imagem sem filtro ganha as amostras que o filtro custa e mais uma margem."

**Transição:** "Mas dá para ver essa diferença?"

## 2 · Dá para ver (0:40)

"Esta é a cena 1 com 4 amostras por pixel. À esquerda, a referência com 4096 amostras; depois, a imagem sem filtro e os três filtros. Embaixo, o mesmo recorte ampliado, sem suavizar.

O gaussiano borra tudo por igual. A mediana limpa os pontos soltos. O bilateral deixa a parede de tijolos nítida, mas alguns pontos brilhantes passam.

Embaixo de cada imagem estão o PSNR e o SSIM. O gaussiano tem o maior PSNR, e o bilateral, o maior SSIM."

**Transição:** "Só que filtrar custa tempo. E se a gente gastasse esse tempo em mais amostras?"

## 3 · Em tempo igual (0:40)

"Medimos quanto cada filtro custa em amostras nesta máquina. O gaussiano custa cerca de 5 amostras; o bilateral, 3; e a mediana, cerca de 60, porque roda na CPU.

Renderizamos de verdade a imagem sem filtro com essas amostras a mais. O tempo medido ainda variou um pouco, então demos à imagem sem filtro mais 7 amostras na cena 1 e 12 na cena 2.

A barra acima de zero significa que o filtro vence. O sinal de confere marca as vitórias que aparecem nas 5 seeds.

No PSNR, a cena 1 só tem vitória em 16 amostras. A cena 2 tem vitórias em 4, 16 e 64."

**Transição:** "E como isso aparece quando olhamos qualidade contra custo?"

## 4 · Qualidade × custo (0:40)

"Aqui está o PSNR contra o custo total, ou seja, render mais filtro, com a média de 5 seeds.

Na cena 1, as curvas do gaussiano e do bilateral ficam só um pouco acima da curva cinza, que é a imagem sem filtro.

Na cena 2, mudamos as posições, os materiais, as texturas e a luz. Lá, o gaussiano fica bem acima. Então a resposta em PSNR não se repete de uma cena para a outra.

O custo fixo do render, de cerca de 0,65 segundo, domina o tempo até 64 amostras."

**Transição:** "Se depende da métrica, qual delas se aproxima mais do que as pessoas enxergam? Perguntamos à turma."

## 5 · Turma e métricas (1:00)

"O formulário foi sugestão do professor: as mesmas imagens, letras embaralhadas, sem nome de filtro. Qual está mais perto da referência?

Tivemos 27 respostas, 22 no celular. Até 2 votos de diferença, chamamos de empate.

Só em 16 amostras houve um mais votado claro: a mediana, que também tem o melhor PSNR. Em 1, 4 e 64 houve empate. A mediana ficou entre as mais votadas em 1, 4 e 16. Já o bilateral, que o SSIM prefere de 4 a 64, só apareceu entre os mais votados em 64.

Nosso palpite, registrado antes, não se confirmou em nenhuma pergunta.

Um cuidado: o voto compara os filtros entre si. Ele não responde se vale mais filtrar ou renderizar mais amostras. E vale só para estas imagens e esta turma."

**Transição:** "Como chegamos a esses números?"

## 6 · Ato 3: como testamos (0:50)

"Este é o fluxo do CHK1, atualizado.

Fizemos duas cenas no Blender, em 960 por 540, com o denoiser desligado. Renderizamos com 1, 4, 16 e 64 amostras, cada uma com 5 seeds, e geramos uma referência de 4096 amostras com outra seed.

Aplicamos os três filtros com os parâmetros que congelamos no CHK2, sem recalibrar. Medimos MSE, PSNR, SSIM e o custo em tempo.

Na comparação em tempo igual, renderizamos de fato a imagem com as amostras extras e conferimos o tempo medido.

Por fim, o formulário da turma: quatro perguntas, uma por número de amostras."

**Transição:** "E quais ferramentas de PDSI usamos?"

## 7 · O que usamos (0:40)

"Usamos três filtros clássicos:
- o gaussiano, com sigma 0,75;
- a mediana, com janela 3 por 3;
- o bilateral, que suaviza só onde a cor muda pouco.

O custo de cada um aparece em milissegundos e em amostras equivalentes.

No espectro, a curva tracejada é a resposta teórica do gaussiano. A parte do ruído segue exatamente essa curva. O que sobra acima dela é a cena borrada.

A mediana e o bilateral não são lineares. Para eles, mostramos o efeito medido. Os três cortam as altas frequências. Nenhum reduz o erro de baixa frequência: manchas largas de luz errada só saem com mais amostras."

**Transição:** "Isso era o que esperávamos?"

## 8 · Ato 2: o que esperávamos (0:40)

"Nosso artigo-espelho é o de Li, Wu e Chuang, de 2012. Nele, o filtro gaussiano tinha erro baixo e, mesmo assim, deixava a imagem borrada. Por isso medimos erro e estrutura.

Das cinco hipóteses do CHK1:
- três se confirmaram: o gaussiano borra texturas, a mediana remove pontos isolados e o bilateral preserva bordas;
- duas se confirmaram em parte.

A primeira dizia que os filtros reduzem o erro principalmente com poucas amostras. No mesmo número de amostras, sim. Em tempo igual, com 1 amostra, mais amostras ganham.

A segunda dizia que a vantagem diminui com mais amostras. Isso vale na cena 1, mas não na cena 2."

**Transição:** "E por que filtrar, para começo de conversa?"

## 9 · Ato 1: o problema (0:35)

"O problema é este: com 1 amostra por pixel, a imagem sai assim, em 0,66 segundo. A referência, com 4096 amostras, levou 8,9 segundos.

O erro cai com 1 sobre a raiz de N. Para cortar o ruído pela metade, é preciso quatro vezes mais amostras. Nas nossas medidas, o MSE caiu com N elevado a −0,90; a teoria prevê −1.

Por isso testamos se filtrar sai mais barato."

**Transição:** "Voltando à pergunta..."

## 10 · Encerramento (0:15)

"Filtrar compensa mais do que renderizar com mais amostras? Depende da métrica e da cena. Obrigado. Perguntas?"

---

## Perguntas prováveis

**Os resultados mudam com outra seed?**
Não mudam a ordem dos filtros. Usamos 5 seeds: o maior desvio-padrão foi 0,06 dB em PSNR e 0,0012 em SSIM. A menor diferença entre filtros vizinhos na cena 1 foi 0,33 dB. Em tempo igual, só contamos uma vitória quando ela aparece nas 5 seeds.

**Por que os números mudaram desde o CHK2?**
PSNR e SSIM não mudaram: com a mesma seed, o Cycles gera a mesma imagem, com diferença menor que 0,001 dB. O que mudou foi a máquina e, com ela, os tempos.
- No M5, o gaussiano e o bilateral valiam cerca de 0,3 amostra.
- Aqui, com duas RTX 5070 Ti, uma amostra custa cerca de 2 ms, e os filtros continuam na CPU. Por isso valem 5 e 3 amostras, e a mediana, cerca de 60.
- Também passamos a comparar em tempo igual, renderizando de fato, e acrescentamos a margem de tempo e a segunda cena.

**Por que a turma escolheu tanto a mediana?**
Não testamos o motivo. Uma leitura possível: no recorte do formulário, a mediana é o filtro que mais limpa os pontos brilhantes isolados. Com 27 respostas e empates de poucos votos, não dá para afirmar mais que isso.

**27 respostas bastam?**
Bastam para descrever esta turma, não para generalizar. Por isso tratamos diferenças de até 2 votos como empate e escrevemos a conclusão do voto só para estas imagens e esta turma.

**O resultado se reproduz?**
Rodamos o `refaz_tudo.sh` do zero numa cópia do repositório. As imagens saíram iguais, com diferença de no máximo 0,00001 dB. Os tempos variam um pouco: a margem saiu +9 e +10 em vez de +7 e +12. Mesmo assim, as vitórias pelo critério foram as mesmas nas 24 condições.

**O formulário é imparcial?**
É mais justo, mas não é perfeito. As letras foram embaralhadas com semente registrada, nenhum nome de filtro aparecia e não coletamos nome nem e-mail. Isso reduz o viés, mas não o elimina:
- as telas são diferentes;
- não controlamos o tempo de cada resposta;
- é uma turma, numa cena.

**PSNR e SSIM discordam: qual imagem é melhor?**
Depende do que importa. O PSNR mede o erro pixel a pixel e prefere a imagem de menor erro médio. O SSIM mede a estrutura local e prefere a imagem suavizada com bordas preservadas. Nestas imagens, em 64 SPP, o bilateral teve SSIM maior que a imagem de 256 amostras sem filtro, embora o PSNR dela seja 5 dB maior. Foi por isso que perguntamos à turma.

**Mediana e bilateral são passa-baixa?**
Não em sentido estrito. Só o gaussiano é linear e tem resposta em frequência; a parte do ruído dele segue |H(f)|². A mediana e o bilateral não são lineares. Nesta imagem, eles também reduziram o resíduo de alta frequência: entre 0,4 e 0,5 ciclo por pixel sobraram 13% e 42%. Mas isso é o efeito medido, não uma resposta em frequência.

**Por que não um sigma para cada SPP?**
O protocolo do artigo-espelho fixa os parâmetros, calibrados numa imagem separada (seed 2, 16 SPP, maior SSIM), para a comparação ser justa. Ajustar o sigma para cada SPP com as próprias imagens avaliadas favoreceria os filtros. O custo é que σ = 0,75 é fraco para 1 SPP.

**Por que não o denoiser do Blender?**
Porque a pergunta é sobre filtros clássicos de PDSI aplicados só à imagem final. O denoiser do Blender usa dados extras da cena, como normais e albedo, e uma rede treinada. Ele está fora do escopo e ficou desligado em todos os renders.

**O ganho vale numa cena mais pesada?**
Não testamos uma cena mais pesada. O que medimos é isto:
- o custo do filtro, em amostras, é o tempo do filtro dividido pelo tempo de uma amostra;
- numa cena em que cada amostra custa mais, o mesmo filtro vale menos amostras, o que tende a favorecer filtrar;
- mesmo assim, a segunda cena já mudou a resposta em PSNR.

Então isso é uma expectativa, não um resultado.

**Por que a margem de tempo?**
O tempo de "N + filtro" e o de "N + extras" não saíram idênticos. A diferença chegou a 13 ms na média das seeds na cena 1 e a 23 ms na cena 2, o que equivale a 7 e 12 amostras. Demos essas amostras a mais à imagem sem filtro. No teste mais pessimista, com +21 e +17 amostras, a vitória em PSNR na cena 1 desaparece.

**Por que descartaram duas sessões da cena 2?**
Elas saíram de 1,6 a 2,1 vezes mais lentas que a sessão base da mesma cena, por um motivo que não identificamos. Com o tempo por amostra inflado, as amostras extras ficariam menores, o que favorece o filtro. Refizemos as duas sessões com a GPU ociosa e guardamos os arquivos antigos em `chk3/resultados/descartado_cena2_lenta/`.
