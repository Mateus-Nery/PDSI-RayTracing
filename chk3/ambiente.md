# CHK3 · Ambiente de execução

Todos os renders, tempos e métricas do CHK3 foram refeitos nesta máquina. Os números do CHK2 (Apple M5, GPU Metal) não são misturados com estes.

| Item | Valor |
| --- | --- |
| Sistema | Windows 11 Pro (build 26200), 64 bits |
| CPU | Intel Core Ultra 5 245KF (filtros e métricas rodam na CPU) |
| Memória | 64 GB |
| GPU | 2 × NVIDIA GeForce RTX 5070 Ti, 16 GB cada, driver 621.24 |
| Backend do Cycles | OptiX, com as duas GPUs (o mesmo em todas as condições) |
| Blender | 5.3.0, executado com `-b --factory-startup` |
| Python | 3.14.7 (ambiente `.venv` criado com `uv`) |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| OpenCV (opencv-python-headless) | 5.1.0 |
| scikit-image | 0.26.0 |
| matplotlib | 3.11.2 |

As versões das bibliotecas são as mesmas fixadas em `chk2/requirements.txt`.

## Configuração fixa do Cycles

Conferida em `chk3/resultados/tempos_render_base.json`, gerado pelo próprio script de render.

| Parâmetro | Valor |
| --- | --- |
| Resolução | 960 × 540 |
| Formato | PNG RGB, 16 bits |
| View Transform | Standard (look None, exposição 0, gama 1) |
| Denoiser | desligado |
| Amostragem adaptativa | desligada |
| Seed animada | desligada |
| Pixel filter | Blackman-Harris, 1,5 px |
| Bounces | máx. 12 (difuso 4, glossy 4, transmissão 12, transparente 8) |
| Clamp direto | 0 (desligado) |
| Clamp indireto | **10,0** |
| Cáusticas | refletiva e refrativa ligadas |

## Seeds

| Seed | Uso |
| --- | --- |
| 0 | imagens avaliadas (1, 4, 16, 64 e 256 SPP) |
| 1 | referência, 4096 SPP |
| 2 | calibração (feita no CHK2, não repetida) |
| 3 a 6 | repetições |

## Medição de tempo

- Render: 1 render de aquecimento descartado; mediana de 3 renders para cada condição até 256 SPP; a referência roda 1 vez. O tempo é de parede de `bpy.ops.render.render` e inclui a sincronização da cena e a escrita do PNG (mesma definição do CHK2).
- Filtros: mediana de 5 execuções, na CPU, com a função `cronometrar` do CHK2.
- Sessões de render, cada uma com seu aquecimento e todas no mesmo dispositivo (OptiX, as duas GPUs). Lista completa em `chk3/tempos_render.csv`.
  - `base`: seed 0 e referência da cena 1.
  - `seeds`: seeds 3 a 6 da cena 1.
  - `ajuste` e `ajuste_cena2`: N = 1 a 1024, seed 0, mediana de 3 em todos os pontos, uma sessão por cena.
  - `cena2`: seeds 0 e 3 a 6 e a referência da cena 2.
  - `tempo_igual` e `tempo_igual_cena2`: "N + extras" sem filtro e de novo N, na mesma sessão, uma por cena.
  - `margem` e `margem_cena2`: "N + extras + k" sem filtro, com 1 repetição, porque aqui só a imagem importa; o tempo não entra em nenhuma conta.
- Sessões descartadas: a primeira `ajuste_cena2` e a primeira `tempo_igual_cena2` saíram de 1,6 a 2,1 vezes mais lentas que a sessão `cena2`, por um motivo que não identificamos. Elas foram refeitas com a GPU ociosa. Os arquivos antigos estão em `chk3/resultados/descartado_cena2_lenta/` e não entram em nenhuma tabela.
- `chk3/scripts/refaz_tudo.sh` refaz todas essas sessões em ordem (`REP=1` só na margem).

## Mudanças no código em relação ao CHK2

`chk3/scripts/01_renders.py` é uma cópia de `chk2/scripts/01_cena_e_renders.py` com estas mudanças, sem tocar na cena 1 nem na configuração do Cycles:

1. backend da GPU: OptiX em vez de Metal (e aborta se não houver GPU, para não misturar dispositivos);
2. a lista de renders vem da linha de comando;
3. as saídas vão para `chk3/`;
4. acréscimo do CHK3: `--cena 2` monta a segunda cena (`montar_cena_2`); sem essa opção, a cena é a do CHK2, sem mudança.

Filtros e métricas são importados sem alteração de `chk2/scripts/02_filtros_e_metricas.py` (ver `chk3/scripts/comum.py`).

## Teste de sanidade

As 16 condições com seed 0 reproduzem a tabela do CHK2 com diferença abaixo de 0,001 dB de PSNR e de 0,0001 de SSIM, muito dentro da tolerância de 0,5 dB / 0,02 (`chk3/resultados/sanidade.csv`). O Cycles gerou praticamente a mesma imagem no M5 (Metal) e nas RTX (OptiX) com a mesma seed; o que muda entre as máquinas são os tempos.
