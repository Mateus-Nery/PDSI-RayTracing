"""Gera as figuras do Checkpoint 2 a partir de renders/ e resultados/.

Uso (a partir da pasta chk2):
    .venv/bin/python scripts/03_figuras.py
"""
import csv
import json
import os

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.path.join(RAIZ, "renders")
RES = os.path.join(RAIZ, "resultados")
FIG = os.path.join(RAIZ, "figuras")
os.makedirs(FIG, exist_ok=True)

COR = {"sem_filtro": "#666666", "gaussiano": "#257de0", "mediana": "#f47230", "bilateral": "#00b894"}
ROTULO = {"sem_filtro": "Sem filtro", "gaussiano": "Gaussiano", "mediana": "Mediana", "bilateral": "Bilateral"}
ESTILO = {"sem_filtro": "--", "gaussiano": "-", "mediana": "-", "bilateral": "-"}
FILTROS = ["sem_filtro", "gaussiano", "mediana", "bilateral"]
SPP = [1, 4, 16, 64]
TXT, TXT2, GRADE = "#191919", "#666666", "#e5e5e5"

plt.rcParams.update({
    "axes.formatter.use_locale": False,
    "font.family": "Helvetica Neue", "font.size": 11, "axes.edgecolor": "#bdbdbd",
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2, "axes.titleweight": "bold",
    "axes.titlesize": 13, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8, "legend.frameon": False,
    "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def ler(caminho):
    img = cv2.imread(caminho, cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 65535.0


def render(spp, filtro):
    if filtro == "sem_filtro":
        return ler(os.path.join(RENDERS, f"teste_{spp:04d}spp.png"))
    return ler(os.path.join(RENDERS, "filtrados", f"teste_{spp:04d}spp_{filtro}.png"))


def lum(img):
    return 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]


linhas = list(csv.DictReader(open(os.path.join(RES, "metricas_16_condicoes.csv"), encoding="utf-8")))
for l in linhas:
    for k in ("spp",):
        l[k] = int(l[k])
    for k in ("mse", "psnr_db", "ssim", "custo_total_s", "tempo_render_s", "tempo_filtro_s"):
        l[k] = float(l[k])
resumo = json.load(open(os.path.join(RES, "resumo.json"), encoding="utf-8"))
tempos = json.load(open(os.path.join(RES, "tempos_render.json"), encoding="utf-8"))
REGIOES = resumo["regioes"]
ref = ler(os.path.join(RENDERS, "ref_4096spp.png"))


def serie(filtro, chave):
    sel = sorted([l for l in linhas if l["filtro"] == filtro], key=lambda l: l["spp"])
    return [l["spp"] for l in sel], [l[chave] for l in sel], [l["custo_total_s"] for l in sel]


# ---------------------------------------------------------------- 1. sequência
def fig_sequencia():
    t = {r["spp"]: r["tempo_mediano_s"] for r in tempos["renders"] if r["papel"] in ("teste", "referencia")}
    fig, eixos = plt.subplots(1, 5, figsize=(16, 2.4))
    for ax, spp in zip(eixos, SPP + [4096]):
        img = render(spp, "sem_filtro") if spp != 4096 else ref
        ax.imshow(np.clip(img, 0, 1))
        ax.set_axis_off()
        nome = "Referência · 4096 SPP" if spp == 4096 else f"{spp} SPP"
        ax.set_title(f"{nome}\n{t[spp]:.2f} s".replace(".", ","), fontsize=11, color=TXT)
    fig.savefig(os.path.join(FIG, "fig1_sequencia_renders.png"))
    plt.close(fig)


# ------------------------------------------------------------- 2. log-log MSE
def fig_loglog():
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ex = resumo["extra_256spp_sem_filtro"]
    aj = resumo["ajuste_loglog_mse"]
    x = np.array([1, 256])
    ax.plot(x, 2 ** aj["intercepto_log2"] * x ** aj["inclinacao"], color="#bdbdbd", lw=1.2, zorder=1)
    mse1 = [l for l in linhas if l["filtro"] == "sem_filtro" and l["spp"] == 1][0]["mse"]
    ax.plot(x, mse1 / x, color="#bdbdbd", lw=1.2, ls=":", zorder=1)
    ax.text(200, mse1 / 200 * 0.62, "teoria: inclinação −1", color=TXT2, fontsize=9, ha="right")
    ax.text(200, 2 ** aj["intercepto_log2"] * 200 ** aj["inclinacao"] * 1.35,
            f"ajuste: inclinação {aj['inclinacao']:.2f}".replace(".", ",").replace("-", "−"), color=TXT2, fontsize=9, ha="right")
    for f in FILTROS:
        s, y, _ = serie(f, "mse")
        ax.plot(s, y, ESTILO[f], color=COR[f], lw=2, marker="o", ms=7, mec="white", mew=1.5, label=ROTULO[f], zorder=3)
    ax.plot([256], [ex["mse"]], "o", ms=7, mfc="white", mec=COR["sem_filtro"], mew=1.8, zorder=3)
    ax.annotate("256 SPP (ponto extra)", (256, ex["mse"]), xytext=(-8, -12), textcoords="offset points",
                ha="right", fontsize=9, color=TXT2)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xticks([1, 4, 16, 64, 256], ["1", "4", "16", "64", "256"])
    ax.set_xlabel("Amostras por pixel (SPP)")
    ax.set_ylabel("MSE contra a referência (log)")
    ax.set_title("O erro sem filtro cai quase como 1/N; os filtros ganham mais com poucas amostras", loc="left", fontsize=11.5)
    ax.legend(loc="lower left", fontsize=9.5)
    ax.set_xlim(0.8, 400)
    fig.savefig(os.path.join(FIG, "fig2_loglog_mse.png"))
    plt.close(fig)


# ----------------------------------------------------------- 3. qualidade x custo
def fig_qualidade_custo():
    fig, eixos = plt.subplots(1, 2, figsize=(13, 4.8))
    for ax, chave, nome in ((eixos[0], "psnr_db", "PSNR (dB), maior é melhor"), (eixos[1], "ssim", "SSIM, maior é melhor")):
        for f in FILTROS:
            s, y, c = serie(f, chave)
            ax.plot(c, y, ESTILO[f], color=COR[f], lw=2, marker="o", ms=7, mec="white", mew=1.5, label=ROTULO[f], zorder=3)
            if f == "sem_filtro":
                for si, yi, ci in zip(s, y, c):
                    ax.annotate(f"{si} SPP", (ci, yi), xytext=(0, -15), textcoords="offset points",
                                ha="center", fontsize=8.5, color=TXT2)
        ax.set_xscale("log")
        ax.set_xticks([0.35, 0.5, 0.7, 1.0, 1.4], ["0,35", "0,5", "0,7", "1,0", "1,4"])
        ax.minorticks_off()
        ax.set_xlabel("Custo total: render + filtro (s, log)")
        ax.set_ylabel(nome)
    eixos[0].set_title("PSNR: o gaussiano lidera com 1–4 SPP e piora com 64", loc="left", fontsize=11.5)
    eixos[1].set_title("SSIM: com 4 SPP, filtrar já se aproxima de 64 SPP", loc="left", fontsize=11.5)
    eixos[1].legend(loc="lower right", fontsize=9.5)
    fig.savefig(os.path.join(FIG, "fig3_qualidade_custo.png"))
    plt.close(fig)


# ---------------------------------------------------------------- 4. recortes
def fig_recortes(spp):
    regs = ["piso_xadrez", "tijolos", "caustica_sombra"]
    nomes_reg = {"piso_xadrez": "Piso xadrez (textura)", "tijolos": "Tijolos (bordas finas)",
                 "caustica_sombra": "Cáustica e sombra"}
    m = {(l["spp"], l["filtro"]): l for l in linhas}
    fig, eixos = plt.subplots(len(regs), 5, figsize=(16, 7.2))
    for i, r in enumerate(regs):
        y0, y1, x0, x1 = REGIOES[r]
        for j, f in enumerate(FILTROS + ["ref"]):
            ax = eixos[i, j]
            img = ref if f == "ref" else render(spp, f)
            ax.imshow(np.clip(img[y0:y1, x0:x1], 0, 1), interpolation="nearest")
            ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
            for s in ax.spines.values():
                s.set_visible(False)
            if f == "ref":
                rot = "Referência 4096"
            else:
                rot = f"SSIM local {float(m[(spp, f)]['ssim_' + r]):.3f}".replace(".", ",")
            ax.set_xlabel(rot, fontsize=9.5, color=TXT2)
            if i == 0:
                ax.set_title(ROTULO.get(f, "Referência"), fontsize=12)
            if j == 0:
                ax.set_ylabel(nomes_reg[r], fontsize=10.5, color=TXT)
    fig.suptitle(f"Recortes com {spp} SPP (parâmetros congelados na calibração)", x=0.01, ha="left",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, f"fig4_recortes_{spp:02d}spp.png"))
    plt.close(fig)


# -------------------------------------------------------------- 5. mapas de erro
def fig_mapas_erro(spp):
    fig, eixos = plt.subplots(1, 4, figsize=(16, 2.6))
    lref = lum(ref)
    for ax, f in zip(eixos, FILTROS):
        err = np.abs(lum(render(spp, f)) - lref)
        im = ax.imshow(err, cmap="Blues", vmin=0, vmax=0.15)
        ax.set_axis_off()
        ax.set_title(f"{ROTULO[f]} · erro médio {err.mean():.4f}".replace(".", ","), fontsize=10.5)
    cb = fig.colorbar(im, ax=eixos, fraction=0.015, pad=0.01)
    cb.set_label("|erro de luminância|", fontsize=9)
    fig.suptitle(f"Onde está o erro ({spp} SPP vs. referência)", x=0.01, ha="left", y=1.08, fontsize=13, fontweight="bold")
    fig.savefig(os.path.join(FIG, f"fig5_mapas_erro_{spp:02d}spp.png"))
    plt.close(fig)


# ---------------------------------------------------------- 6. espectro do ruído
def espectro_radial(residuo):
    F = np.fft.fftshift(np.fft.fft2(residuo - residuo.mean()))
    P = np.abs(F) ** 2 / residuo.size
    h, w = residuo.shape
    fy = np.fft.fftshift(np.fft.fftfreq(h))
    fx = np.fft.fftshift(np.fft.fftfreq(w))
    R = np.sqrt(fx[None, :] ** 2 + fy[:, None] ** 2)
    bordas = np.linspace(0, 0.5, 41)
    idx = np.digitize(R.ravel(), bordas)
    p = np.array([P.ravel()[idx == k].mean() for k in range(1, len(bordas))])
    return 0.5 * (bordas[1:] + bordas[:-1]), p


def fig_espectro():
    lref = lum(ref)
    fig, eixos = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
    tons = ["#c6dbef", "#6baed6", "#2171b5", "#08306b"]  # sequencial de um só matiz
    for spp, cor in zip(SPP, tons):
        f, p = espectro_radial(lum(render(spp, "sem_filtro")) - lref)
        eixos[0].plot(f, p, color=cor, lw=2, label=f"{spp} SPP")
        eixos[0].annotate(f"{spp} SPP", (f[-1], p[-1]), xytext=(6, 0), textcoords="offset points",
                          va="center", fontsize=9, color=TXT)
    for flt in FILTROS:
        f, p = espectro_radial(lum(render(4, flt)) - lref)
        eixos[1].plot(f, p, ESTILO[flt], color=COR[flt], lw=2, label=ROTULO[flt])
        eixos[1].annotate(ROTULO[flt], (f[-1], p[-1]), xytext=(6, 0), textcoords="offset points",
                          va="center", fontsize=9, color=TXT)
    for ax in eixos:
        ax.set_yscale("log")
        ax.set_xlabel("Frequência espacial (ciclos/pixel)")
        ax.set_xlim(0, 0.58)
    eixos[0].set_ylabel("Potência do resíduo (render − referência)")
    eixos[0].set_title("Sem filtro: ruído quase plano (branco), cai ~3× a cada 4× SPP", loc="left", fontsize=11.5)
    eixos[1].set_title("4 SPP: os filtros cortam as altas frequências", loc="left", fontsize=11.5)
    eixos[0].legend(loc="upper right", fontsize=9)
    eixos[1].legend(loc="upper right", fontsize=9)
    fig.savefig(os.path.join(FIG, "fig6_espectro_ruido.png"))
    plt.close(fig)


# ---------------------------------------------------------------- 7. calibração
def fig_calibracao():
    grade = json.load(open(os.path.join(RES, "calibracao_grade.json"), encoding="utf-8"))
    cong = json.load(open(os.path.join(RES, "parametros_congelados.json"), encoding="utf-8"))
    base = cong["ssim_calibracao_sem_filtro"]
    fig, eixos = plt.subplots(1, 3, figsize=(15, 3.8), gridspec_kw={"width_ratios": [1.2, 1, 1.3]})
    g = [r for r in grade if r["filtro"] == "gaussiano"]
    eixos[0].plot([r["sigma"] for r in g], [r["ssim_calibracao"] for r in g], color=COR["gaussiano"], lw=2, marker="o", mec="white")
    eixos[0].set_xlabel("σ do gaussiano (px)")
    m = [r for r in grade if r["filtro"] == "mediana"]
    eixos[1].plot([r["janela"] for r in m], [r["ssim_calibracao"] for r in m], color=COR["mediana"], lw=2, marker="o", mec="white")
    eixos[1].set_xlabel("Janela da mediana (px)")
    eixos[1].set_xticks([3, 5, 7, 9])
    for ax in eixos[:2]:
        ax.axhline(base, color=COR["sem_filtro"], ls="--", lw=1.2)
        ax.text(ax.get_xlim()[1], base, " sem filtro", va="bottom", ha="right", fontsize=8.5, color=TXT2)
        ax.set_ylabel("SSIM na calibração")
    b = [r for r in grade if r["filtro"] == "bilateral"]
    ss = sorted({r["sigma_espacial"] for r in b}); sc = sorted({r["sigma_cor"] for r in b})
    M = np.array([[next(r["ssim_calibracao"] for r in b if r["sigma_espacial"] == s and r["sigma_cor"] == c) for c in sc] for s in ss])
    im = eixos[2].imshow(M, cmap="Greens", aspect="auto", origin="lower")
    eixos[2].set_xticks(range(len(sc)), [str(c).replace(".", ",") for c in sc])
    eixos[2].set_yticks(range(len(ss)), [str(s).replace(".", ",") for s in ss])
    eixos[2].set_xlabel("σ de cor"); eixos[2].set_ylabel("σ espacial (px)"); eixos[2].grid(False)
    for i in range(len(ss)):
        for j in range(len(sc)):
            eixos[2].text(j, i, f"{M[i, j]:.3f}".replace(".", ","), ha="center", va="center", fontsize=8,
                          color="white" if M[i, j] > M.min() + 0.6 * (M.max() - M.min()) else TXT)
    eixos[0].set_title("Gaussiano", loc="left"); eixos[1].set_title("Mediana", loc="left")
    eixos[2].set_title("Bilateral (SSIM)", loc="left")
    fig.suptitle("Calibração em imagem separada (16 SPP, seed 2): parâmetros escolhidos pelo maior SSIM",
                 x=0.01, ha="left", y=1.04, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig7_calibracao.png"))
    plt.close(fig)


# --------------------------------------------------------------- 8. histogramas
def fig_histogramas():
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    tons = {1: "#c6dbef", 4: "#6baed6", 16: "#2171b5", 64: "#08306b"}
    bins = np.linspace(0, 1, 101)
    for spp in SPP:
        h, _ = np.histogram(lum(render(spp, "sem_filtro")), bins=bins)
        ax.plot(0.5 * (bins[1:] + bins[:-1]), h, color=tons[spp], lw=1.8, label=f"{spp} SPP")
    h, _ = np.histogram(lum(ref), bins=bins)
    ax.plot(0.5 * (bins[1:] + bins[:-1]), h, color=TXT, lw=1.4, ls="--", label="Referência")
    ax.set_yscale("log")
    ax.set_xlabel("Luminância (0–1)"); ax.set_ylabel("Pixels (log)")
    ax.set_title("Com poucas amostras a distribuição se espalha (ruído e picos)", loc="left", fontsize=11.5)
    ax.legend(fontsize=9)
    fig.savefig(os.path.join(FIG, "fig8_histogramas.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig_sequencia()
    fig_loglog()
    fig_qualidade_custo()
    for s in (1, 4):
        fig_recortes(s)
    fig_mapas_erro(16)
    fig_mapas_erro(4)
    fig_espectro()
    fig_calibracao()
    fig_histogramas()
    print("figuras:", sorted(os.listdir(FIG)))
