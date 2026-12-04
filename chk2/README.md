# CHK2 · Métricas e resultados parciais (27/11/2026)

Experimento completo do protocolo da equipe Turing (PDSI): renders no Blender Cycles, calibração, três filtros e métricas das 16 condições.

## O que está aqui

| Caminho | Conteúdo |
| --- | --- |
| `slides/CHK2-Turing-resultados-parciais.pdf` | slides da apresentação (11 páginas, 16:9) |
| `slides/chk2-slides.html` | fonte dos slides (editar e reimprimir com o Chrome) |
| `slides/ROTEIRO-FALA.md` | falas por slide e respostas para perguntas |
| `RESULTADOS-CHK2.md` | texto das seções Resultados e Discussão para o README do repositório |
| `resultados/metricas_16_condicoes.csv` | tabela completa (PSNR, SSIM, MSE, custo, SSIM por região, SPP equivalente) |
| `resultados/parametros_congelados.json` | parâmetros dos filtros escolhidos na calibração |
| `resultados/tempos_render.json` | tempos de render e configuração fixa do Cycles |
| `figuras/` | 10 figuras (PNG, 200 dpi) |
| `renders/` | renders PNG de 16 bits, filtrados e a cena `cena_teste.blend` |
| `scripts/` | `01_cena_e_renders.py` (Blender), `02_filtros_e_metricas.py`, `03_figuras.py` |

## Reproduzir

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # uma vez
blender -b --factory-startup -P scripts/01_cena_e_renders.py -- --repeticoes 3
.venv/bin/python scripts/02_filtros_e_metricas.py
.venv/bin/python scripts/03_figuras.py
# slides em PDF:
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer \
  --print-to-pdf=slides/CHK2-Turing-resultados-parciais.pdf "file://$PWD/slides/chk2-slides.html"
```

Ambiente: Blender 5.3.0 (Homebrew), Python 3.14 com numpy, scipy, scikit-image 0.26, opencv-python-headless 5.1 e matplotlib (`.venv`). Atenção: ler os PNG com OpenCV; o imageio/Pillow rebaixa PNG RGB de 16 bits para 8 bits.

Repositório da equipe: github.com/Mateus-Nery/PDSI-RayTracing.
