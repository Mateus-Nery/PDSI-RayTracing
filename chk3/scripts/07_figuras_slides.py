"""CHK3 · Imagens dos slides (fundo preto), a partir dos renders e de chk3/resultados.csv.

  figuras/escuro/slide_da_para_ver_04spp.png   referência, sem filtro e os três filtros em 4 SPP
                                               (seed 0, cena 1), imagem inteira e o recorte do
                                               formulário ampliado 4x por vizinho mais próximo,
                                               com PSNR e SSIM da imagem inteira
  figuras/escuro/slide_1spp.png                render de 1 SPP sem filtro (seed 0, cena 1), 8 bits
  figuras/escuro/slide_referencia.png          referência de 4096 SPP (seed 1, cena 1), 8 bits
  figuras/fluxograma.png                       fluxograma do CHK3, para o README (fundo branco)
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from comum import CHK3, CONGELADOS, FIGURAS, aplicar, ler

PASTA = os.path.join(FIGURAS, "escuro")
FILTROS = ["sem_filtro", "gaussiano", "mediana", "bilateral"]
NOMES = {"sem_filtro": "sem filtro", "gaussiano": "gaussiano", "mediana": "mediana", "bilateral": "bilateral"}
RECORTE = (370, 505, 245, 485)  # o mesmo de 03_formulario.py (y0, y1, x0, x1)
ZOOM = 4


def oito_bits(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def da_para_ver(spp=4):
    linhas = list(csv.DictReader(open(os.path.join(CHK3, "resultados.csv"), encoding="utf-8")))
    met = {l["filtro"]: l for l in linhas
           if (l["cena"], l["seed"], l["spp"], l["papel"]) == ("1", "0", str(spp), "base")}
    ref = ler("ref_4096spp_s1.png")
    img = ler(f"teste_{spp:04d}spp_s0.png")
    col = [("referência (4096 SPP)", ref, None)] + [(NOMES[f], aplicar(f, img, CONGELADOS[f]), met[f])
                                                   for f in FILTROS]
    y0, y1, x0, x1 = RECORTE
    plt.rcParams.update({"figure.facecolor": "#000000", "savefig.facecolor": "#000000", "text.color": "#efefef",
                         "font.family": "DejaVu Sans"})
    fig, eixos = plt.subplots(2, 5, figsize=(13, 3.75), gridspec_kw={"height_ratios": [1, 1]},
                              constrained_layout=True)
    for j, (rot, im, m) in enumerate(col):
        a = eixos[0, j]
        a.imshow(oito_bits(im))
        a.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#C2F74B", lw=1.2))
        a.set_title(rot, fontsize=13, fontweight="bold", color="#C2F74B" if j == 0 else "#efefef")
        b = eixos[1, j]
        rec = oito_bits(im[y0:y1, x0:x1])
        b.imshow(np.repeat(np.repeat(rec, ZOOM, 0), ZOOM, 1), interpolation="nearest")
        if m is not None:
            b.set_xlabel(f"{float(m['psnr_db']):.2f} dB · SSIM {float(m['ssim']):.3f}".replace(".", ","),
                         fontsize=12, color="#efefef")
        for ax in (a, b):
            ax.set_xticks([])
            ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
    return fig


def fluxograma():
    etapas = [("Cena no Blender", "2 cenas, 960×540\ndenoiser e amostragem\nadaptativa desligados"),
              ("Render (Cycles)", "1, 4, 16, 64 SPP\nseeds 0, 3, 4, 5, 6\nreferência 4096 SPP, seed 1"),
              ("Filtros", "gaussiano, mediana,\nbilateral; parâmetros\ncongelados no CHK2"),
              ("Métricas", "MSE, PSNR, SSIM\ncontra a referência\n+ custo (render + filtro)"),
              ("Tempo igual", "N + extras sem filtro,\nrenderizado de fato\n+ margem de tempo")]
    plt.rcParams.update({"figure.facecolor": "#ffffff", "savefig.facecolor": "#ffffff", "text.color": "#191919",
                         "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(14, 4.2))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    for i, (t, d) in enumerate(etapas):
        x = 0.2 + i * 2.8
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x, 1.6), 2.3, 2.3, boxstyle="round,pad=0.02,rounding_size=0.12",
                                                       fc="#f1f3f5", ec="#191919", lw=1.2))
        ax.text(x + 1.15, 3.55, t, ha="center", va="center", fontsize=12, fontweight="bold")
        ax.text(x + 1.15, 2.45, d, ha="center", va="center", fontsize=10, color="#444444", linespacing=1.4)
        if i < len(etapas) - 1:
            ax.annotate("", (x + 2.75, 2.75), (x + 2.35, 2.75), arrowprops={"arrowstyle": "-|>", "color": "#191919", "lw": 1.5})
    ax.add_patch(matplotlib.patches.FancyBboxPatch((0.2, 0.15), 13.5, 1.0, boxstyle="round,pad=0.02,rounding_size=0.12",
                                                   fc="#ffffff", ec="#191919", lw=1.2, ls="--"))
    ax.text(6.95, 0.65, "Formulário da turma: 4 perguntas (1, 4, 16, 64 SPP, seed 0), letras A–D embaralhadas, "
            "voto comparado com o melhor PSNR e o melhor SSIM", ha="center", va="center", fontsize=11)
    fig.tight_layout()
    return fig


def main():
    os.makedirs(PASTA, exist_ok=True)
    fig = da_para_ver(4)
    fig.savefig(os.path.join(PASTA, "slide_da_para_ver_04spp.png"), dpi=150)
    plt.close(fig)
    Image.fromarray(oito_bits(ler("teste_0001spp_s0.png"))).save(os.path.join(PASTA, "slide_1spp.png"))
    Image.fromarray(oito_bits(ler("ref_4096spp_s1.png"))).save(os.path.join(PASTA, "slide_referencia.png"))
    fig = fluxograma()
    fig.savefig(os.path.join(FIGURAS, "fluxograma.png"), dpi=150)
    plt.close(fig)
    print(f"[slides] imagens em {PASTA} e fluxograma em {FIGURAS}")


if __name__ == "__main__":
    main()
