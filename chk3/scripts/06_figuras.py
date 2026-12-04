"""CHK3 · Figuras a partir de chk3/resultados.csv e dos renders.

Gera cada figura em dois temas: claro (README, chk3/figuras/) e escuro (slides, chk3/figuras/escuro/).
  mapa_qualidade_custo.png   PSNR e SSIM contra custo total, cenas 1 e 2, média ± dp das seeds,
                             pontos de tempo igual e 256 SPP sem filtro
  mapa_psnr_cenas.png        só PSNR × custo, cenas 1 e 2 lado a lado (versão para slide)
  tempo_igual.png            Δ "N + filtro" menos "N + extras + margem sem filtro", cenas 1 e 2
  espectro_4spp.png          espectro radial do resíduo em 4 SPP e |H(f)|² do gaussiano
  espectro_slide.png         razão com filtro ÷ sem filtro, parte do ruído do gaussiano e |H(f)|² (versão para slide)
  loglog_mse.png             MSE sem filtro contra SPP, com inclinação por trecho
  recortes_<N>spp.png        regiões difíceis lado a lado, com SSIM local (seed 0)
  cenas.png                  referências das cenas 1 e 2
Cores: sem filtro em cinza (base de comparação); filtros nas 3 primeiras cores da paleta
categórica validada (azul, laranja, verde-água), sempre com forma de marcador e rótulo direto.
"""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from comum import CHK2, CHK3, FIGURAS, REGIOES, RESULTADOS, chk2, ler

FILTROS = ["sem_filtro", "gaussiano", "mediana", "bilateral"]
NOMES = {"sem_filtro": "sem filtro", "gaussiano": "gaussiano", "mediana": "mediana", "bilateral": "bilateral"}
MARCA = {"sem_filtro": "o", "gaussiano": "s", "mediana": "^", "bilateral": "D"}
TEMAS = {
    "claro": {"fundo": "#ffffff", "texto": "#191919", "texto2": "#666666", "grade": "#e6e6e6",
              "cor": {"sem_filtro": "#7a7a7a", "gaussiano": "#257de0", "mediana": "#f47230", "bilateral": "#00b894"},
              "destaque": "#191919", "pasta": FIGURAS},
    "escuro": {"fundo": "#000000", "texto": "#efefef", "texto2": "#9c9c9c", "grade": "#2a2d31",
               "cor": {"sem_filtro": "#9c9c9c", "gaussiano": "#338ced", "mediana": "#e76624", "bilateral": "#00a888"},
               "destaque": "#C2F74B", "pasta": os.path.join(FIGURAS, "escuro")},
}
SPP = [1, 4, 16, 64]


def carregar():
    linhas = list(csv.DictReader(open(os.path.join(CHK3, "resultados.csv"), encoding="utf-8")))
    for l in linhas:
        for k in ("cena", "seed", "spp"):
            l[k] = int(l[k])
    res = list(csv.DictReader(open(os.path.join(RESULTADOS, "resumo_seeds.csv"), encoding="utf-8")))
    ti = list(csv.DictReader(open(os.path.join(RESULTADOS, "tempo_igual_resumo.csv"), encoding="utf-8")))
    margem = json.load(open(os.path.join(RESULTADOS, "margem_plano.json"), encoding="utf-8"))["cenas"]
    return linhas, res, ti, margem


def estilo(t):
    plt.rcParams.update({
        "figure.facecolor": t["fundo"], "axes.facecolor": t["fundo"], "savefig.facecolor": t["fundo"],
        "text.color": t["texto"], "axes.labelcolor": t["texto"], "axes.edgecolor": t["texto2"],
        "xtick.color": t["texto2"], "ytick.color": t["texto2"], "axes.grid": True, "grid.color": t["grade"],
        "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
        "font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 12, "axes.titleweight": "bold",
        "legend.frameon": False, "lines.linewidth": 2})


def r_(res, cena, spp, filtro):
    return next(x for x in res if (int(x["cena"]), int(x["spp"]), x["filtro"]) == (cena, spp, filtro))


def mapa(t, res, ti, linhas):
    fig, eixos = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    for i, cena in enumerate((1, 2)):
        for j, (met, rot) in enumerate((("psnr_db", "PSNR (dB)"), ("ssim", "SSIM"))):
            ax = eixos[i, j]
            for f in FILTROS:
                spps = SPP + ([256] if f == "sem_filtro" else [])
                g = [r_(res, cena, s, f) for s in spps]
                x = [float(v["custo_total_s_media"]) for v in g]
                y = [float(v[met + "_media"]) for v in g]
                xe = [float(v["custo_total_s_dp"]) for v in g]
                ye = [float(v[met + "_dp"]) for v in g]
                ax.errorbar(x, y, xerr=xe, yerr=ye, color=t["cor"][f], marker=MARCA[f], ms=8, lw=2,
                            capsize=3, label=NOMES[f], mec=t["fundo"], mew=1.2)
                ax.annotate(NOMES[f], (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                            color=t["texto"], fontsize=9, va="center")
                if f == "sem_filtro":
                    for s, xi, yi in zip(spps, x, y):
                        ax.annotate(f"{s}", (xi, yi), xytext=(-4, -14), textcoords="offset points",
                                    color=t["texto2"], fontsize=8)
            # pontos de tempo igual: N + extras, sem filtro
            pts = [(float(r["t_render_N_mais_extras_s_media"]),
                    float(r[("psnr_sem_filtro" if met == "psnr_db" else "ssim_sem_filtro") + "_media"]))
                   for r in ti if int(r["cena"]) == cena]
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=60, facecolors="none",
                       edgecolors=t["destaque"], linewidths=1.5, zorder=5,
                       label="sem filtro em tempo igual (N + extras)")
            ax.set_xlabel("custo total por imagem (s): render + filtro")
            ax.set_ylabel(rot)
            ax.set_title(f"Cena {cena} · {rot} × custo")
            ax.legend(loc="lower right", fontsize=9)
    fig.suptitle("Qualidade × custo (média ± desvio-padrão de 5 seeds; rótulos cinza = SPP)", fontsize=13)
    return fig


def mapa_psnr(t, res, ti):
    """Versão para slide: só PSNR, cenas 1 e 2 lado a lado."""
    fig, eixos = plt.subplots(1, 2, figsize=(13, 5.4), constrained_layout=True)
    for ax, cena in zip(eixos, (1, 2)):
        for f in FILTROS:
            spps = SPP + ([256] if f == "sem_filtro" else [])
            g = [r_(res, cena, s, f) for s in spps]
            x = [float(v["custo_total_s_media"]) for v in g]
            y = [float(v["psnr_db_media"]) for v in g]
            ax.errorbar(x, y, xerr=[float(v["custo_total_s_dp"]) for v in g],
                        yerr=[float(v["psnr_db_dp"]) for v in g], color=t["cor"][f], marker=MARCA[f], ms=8,
                        lw=2, capsize=3, label=NOMES[f], mec=t["fundo"], mew=1.2)
            if f == "sem_filtro":
                for s_, xi, yi in zip(spps, x, y):
                    ax.annotate(f"{s_}", (xi, yi), xytext=(-4, -15), textcoords="offset points",
                                color=t["texto2"], fontsize=10)
        ax.set_xlabel("custo total por imagem (s): render + filtro", fontsize=12)
        ax.set_ylabel("PSNR (dB)", fontsize=12)
        ax.set_title(f"Cena {cena}", fontsize=14)
        ax.legend(loc="lower right", fontsize=10)
    fig.suptitle("PSNR × custo (média de 5 seeds; números cinza = SPP sem filtro)", fontsize=13)
    return fig


def tempo_igual(t, ti, margem):
    """Δ = filtro − sem filtro, com a imagem sem filtro recebendo N + extras + k_media amostras
    (o critério de vitória). Marcador vazado = Δ no tempo igual exato (N + extras)."""
    fig, eixos = plt.subplots(2, 2, figsize=(13, 7.4), constrained_layout=True, sharey="row")
    largura = 0.26
    for j, cena in enumerate((1, 2)):
        k = margem[str(cena)]["k_media"]
        for i, (met, rot) in enumerate((("psnr_db", "Δ PSNR (dB)"), ("ssim", "Δ SSIM"))):
            ax = eixos[i, j]
            curto = "psnr" if met == "psnr_db" else "ssim"
            for n, f in enumerate(FILTROS[1:]):
                g = [next(r for r in ti if int(r["cena"]) == cena and int(r["spp"]) == s and r["filtro"] == f)
                     for s in SPP]
                d = [float(r[f"margem_{met}_k_media_media"]) for r in g]
                dp = [float(r[f"margem_{met}_k_media_dp"]) for r in g]
                d0 = [float(r[f"margem_{met}_media"]) for r in g]
                xs = np.arange(4) + (n - 1) * largura
                ax.bar(xs, d, largura * 0.92, yerr=dp, color=t["cor"][f], label=NOMES[f], capsize=2,
                       error_kw={"ecolor": t["texto2"], "lw": 1})
                ax.scatter(xs, d0, s=22, facecolors="none", edgecolors=t["texto"], linewidths=1, zorder=4,
                           label="tempo igual exato" if n == 0 else None)
                for x, v, r in zip(xs, d, g):
                    if int(r[f"seeds_filtro_vence_{curto}_k_media"]) == 5:
                        ax.annotate("✓", (x, max(v, 0)), xytext=(0, 3), textcoords="offset points",
                                    ha="center", fontsize=11, color=t["destaque"], fontweight="bold")
            ax.axhline(0, color=t["texto"], lw=1)
            ax.set_xticks(range(4), [f"{s} SPP" for s in SPP])
            ax.grid(axis="x", visible=False)
            if j == 0:
                ax.set_ylabel(rot + "\n(filtro − sem filtro)")
            ax.set_title(f"Cena {cena} · {rot.split()[1]} · sem filtro com N + extras + {k}")
            if i == 0 and j == 1:
                ax.legend(fontsize=9, loc="upper left")
    fig.suptitle("Tempo igual com margem: acima de 0 o filtro vence; ✓ = vence nas 5 seeds", fontsize=13)
    return fig


def espectro_radial(res2d):
    p = np.abs(np.fft.fftshift(np.fft.fft2(res2d - res2d.mean()))) ** 2 / res2d.size
    h, w = res2d.shape
    fy = np.fft.fftshift(np.fft.fftfreq(h))
    fx = np.fft.fftshift(np.fft.fftfreq(w))
    r = np.hypot(*np.meshgrid(fx, fy))
    bordas = np.linspace(0, 0.5, 51)
    centros = (bordas[:-1] + bordas[1:]) / 2
    idx = np.digitize(r.ravel(), bordas) - 1
    ok = (idx >= 0) & (idx < len(centros))
    soma = np.bincount(idx[ok], p.ravel()[ok], len(centros))
    cont = np.bincount(idx[ok], minlength=len(centros))
    return centros, soma / np.maximum(cont, 1)


def espectro(t):
    from comum import CONGELADOS, aplicar
    ref = chk2.luminancia(ler("ref_4096spp_s1.png"))
    img = ler("teste_0004spp_s0.png")
    sigma = CONGELADOS["gaussiano"]["sigma"]
    ref_rgb = ler("ref_4096spp_s1.png")
    curvas = {f: espectro_radial(chk2.luminancia(aplicar(f, img, CONGELADOS[f])) - ref) for f in FILTROS}
    f0, p0 = curvas["sem_filtro"]
    h2 = np.exp(-4 * np.pi ** 2 * sigma ** 2 * f0 ** 2)
    # o gaussiano é linear: resíduo filtrado = G*(ruído) + (G*ref − ref).
    # A primeira parcela deve seguir |H(f)|²; a segunda é a cena borrada.
    g_ref = chk2.luminancia(aplicar("gaussiano", ref_rgb, CONGELADOS["gaussiano"]))
    p_ruido = espectro_radial(chk2.luminancia(aplicar("gaussiano", img, CONGELADOS["gaussiano"])) - g_ref)[1]
    p_borrado = espectro_radial(g_ref - ref)[1]
    faixas = [(0.0, 0.1), (0.1, 0.25), (0.25, 0.4), (0.4, 0.5)]
    def por_faixa(v):
        return [float(np.mean(v[(f0 >= a) & (f0 < b)])) for a, b in faixas]
    fig, eixos = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    ax = eixos[0]
    for f in FILTROS:
        ax.semilogy(*curvas[f], color=t["cor"][f], marker=MARCA[f], ms=4, markevery=5, label=NOMES[f])
    ax.semilogy(f0, p0 * h2, ls="--", color=t["destaque"], lw=1.5, label="sem filtro × |H(f)|² (teoria)")
    ax.set_xlabel("frequência radial (ciclos/pixel)")
    ax.set_ylabel("potência do resíduo (luminância)")
    ax.set_title("Espectro radial do resíduo em 4 SPP (seed 0)")
    ax.legend(fontsize=9)
    ax = eixos[1]
    for f in FILTROS[1:]:
        ax.plot(f0, curvas[f][1] / p0, color=t["cor"][f], marker=MARCA[f], ms=4, markevery=5, label=NOMES[f])
    ax.plot(f0, p_ruido / p0, ls=":", color=t["cor"]["gaussiano"], lw=2, label="gaussiano, só a parte do ruído")
    ax.plot(f0, h2, ls="--", color=t["destaque"], lw=1.5, label=f"|H(f)|² = exp(−4π²σ²f²), σ = {sigma}")
    ax.set_xlabel("frequência radial (ciclos/pixel)")
    ax.set_ylabel("potência com filtro ÷ potência sem filtro")
    ax.set_title("Quanto de cada frequência do resíduo sobra")
    ax.set_ylim(0, 1.15)
    ax.legend(fontsize=9)
    for ax in eixos:
        ax.axvline(0.5, color=t["texto2"], lw=1, ls=":")
        ax.annotate("Nyquist", (0.5, 0.97), xycoords=("data", "axes fraction"), xytext=(-4, 0),
                    textcoords="offset points", ha="right", fontsize=9, color=t["texto2"])
        ax.set_xlim(0, 0.52)
    razao = {f: curvas[f][1] / p0 for f in FILTROS[1:]}
    return fig, {"sigma": sigma, "frequencias": f0.tolist(),
                 "razao": {f: v.tolist() for f, v in razao.items()}, "h2": h2.tolist(),
                 "gaussiano_parte_ruido": (p_ruido / p0).tolist(),
                 "faixas_ciclos_por_pixel": faixas,
                 "media_por_faixa": {"h2": por_faixa(h2), **{f: por_faixa(v) for f, v in razao.items()},
                                     "gaussiano_parte_ruido": por_faixa(p_ruido / p0),
                                     "gaussiano_cena_borrada": por_faixa(p_borrado / p0)},
                 "criterio": "razão = potência do resíduo com filtro ÷ sem filtro, por faixa de frequência. "
                             "Só o gaussiano é linear; para ele a parte do ruído deve seguir |H(f)|². "
                             "Para mediana e bilateral a razão descreve o efeito medido nesta imagem, "
                             "não uma resposta em frequência."}


def espectro_slide(t, d):
    """Versão pequena para slide: razão com filtro ÷ sem filtro, a parte do ruído do gaussiano e |H(f)|²."""
    f0 = np.array(d["frequencias"])
    fig, ax = plt.subplots(figsize=(7, 4.6), constrained_layout=True)
    ax.plot(f0, d["razao"]["gaussiano"], color=t["cor"]["gaussiano"], lw=1, alpha=0.45,
            label="gaussiano, total (ruído + cena borrada)")
    ax.plot(f0, d["gaussiano_parte_ruido"], color=t["cor"]["gaussiano"], lw=2.5, marker=MARCA["gaussiano"], ms=5,
            markevery=6, label="gaussiano, só a parte do ruído")
    for f in FILTROS[2:]:
        ax.plot(f0, d["razao"][f], color=t["cor"][f], marker=MARCA[f], ms=5, markevery=6, label=NOMES[f])
    ax.plot(f0, d["h2"], ls="--", color=t["destaque"], lw=2, label="|H(f)|² do gaussiano (teoria)")
    ax.set_xlabel("frequência (ciclos/pixel)", fontsize=12)
    ax.set_ylabel("resíduo com filtro ÷ sem filtro", fontsize=12)
    ax.set_ylim(0, 1.6)
    ax.set_xlim(0, 0.5)
    ax.legend(fontsize=10, loc="upper right")
    return fig


def loglog(t, res):
    spps = SPP + [256]
    g = [r_(res, 1, s, "sem_filtro") for s in spps]
    mse = np.array([float(v["mse_media"]) for v in g])
    fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
    ax.loglog(spps, mse, color=t["cor"]["sem_filtro"], marker="o", ms=8, label="sem filtro (média de 5 seeds)")
    ax.loglog(spps, mse[0] / np.array(spps, float), ls="--", color=t["destaque"], lw=1.5,
              label="teoria: MSE ∝ 1/N (inclinação −1)")
    for i in range(len(spps) - 1):
        k = np.log2(mse[i + 1] / mse[i]) / np.log2(spps[i + 1] / spps[i])
        xm = np.sqrt(spps[i] * spps[i + 1])
        ym = np.sqrt(mse[i] * mse[i + 1])
        ax.annotate(f"{k:.2f}", (xm, ym), xytext=(4, 6), textcoords="offset points", fontsize=10, color=t["texto"])
    ax.set_xscale("log", base=2)
    ax.set_xticks(spps, [str(s) for s in spps])
    ax.set_xlabel("amostras por pixel (N)")
    ax.set_ylabel("MSE contra a referência")
    ax.set_title("Erro sem filtro: inclinação por trecho (cena 1)")
    ax.legend(fontsize=9)
    return fig


def recortes(t, linhas, spp):
    from comum import CONGELADOS, aplicar
    regs = ["piso_xadrez", "tijolos", "caustica_sombra"]
    nomes_reg = {"piso_xadrez": "xadrez", "tijolos": "tijolos", "caustica_sombra": "cáustica e sombra"}
    ref = ler("ref_4096spp_s1.png")
    img = ler(f"teste_{spp:04d}spp_s0.png")
    saidas = {f: aplicar(f, img, CONGELADOS[f]) for f in FILTROS}
    fig, eixos = plt.subplots(3, 5, figsize=(15, 7.6), constrained_layout=True)
    for i, reg in enumerate(regs):
        y0, y1, x0, x1 = REGIOES[reg]
        for j, (rot, im) in enumerate([("referência", ref)] + [(NOMES[f], saidas[f]) for f in FILTROS]):
            ax = eixos[i, j]
            ax.imshow(np.clip(im[y0:y1, x0:x1], 0, 1), interpolation="nearest")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.grid(False)
            for s in ax.spines.values():
                s.set_visible(False)
            if i == 0:
                ax.set_title(rot)
            if j == 0:
                ax.set_ylabel(nomes_reg[reg], fontsize=12)
            else:
                f = FILTROS[j - 1]
                v = next(l for l in linhas if (l["cena"], l["seed"], l["spp"], l["filtro"], l["papel"])
                         == (1, 0, spp, f, "base"))
                ax.set_xlabel(f"SSIM local {float(v['ssim_' + reg]):.3f}", fontsize=11)
    fig.suptitle(f"Regiões difíceis em {spp} SPP (seed 0), sem suavização na ampliação", fontsize=13)
    return fig


def cenas(t):
    fig, eixos = plt.subplots(1, 2, figsize=(12, 3.8), constrained_layout=True)
    for ax, (rot, nome) in zip(eixos, (("Cena 1 (a do CHK2)", "ref_4096spp_s1.png"),
                                       ("Cena 2 (posições, materiais, textura e luz)", "cena2_ref_4096spp_s1.png"))):
        ax.imshow(np.clip(ler(nome), 0, 1))
        ax.set_title(rot + " · referência 4096 SPP")
        ax.axis("off")
    return fig


def main():
    linhas, res, ti, margem = carregar()
    for nome_tema, t in TEMAS.items():
        os.makedirs(t["pasta"], exist_ok=True)
        estilo(t)
        figs = {"mapa_qualidade_custo": mapa(t, res, ti, linhas), "tempo_igual": tempo_igual(t, ti, margem),
                "mapa_psnr_cenas": mapa_psnr(t, res, ti),
                "loglog_mse": loglog(t, res), "cenas": cenas(t)}
        fig_esp, dados_esp = espectro(t)
        figs["espectro_4spp"] = fig_esp
        figs["espectro_slide"] = espectro_slide(t, dados_esp)
        for spp in SPP:
            figs[f"recortes_{spp:02d}spp"] = recortes(t, linhas, spp)
        for nome, fig in figs.items():
            fig.savefig(os.path.join(t["pasta"], nome + ".png"), dpi=150)
            plt.close(fig)
        print(f"[figuras] tema {nome_tema}: {len(figs)} figuras em {t['pasta']}")
    json.dump(dados_esp, open(os.path.join(RESULTADOS, "espectro_4spp.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
