"""Calibra os filtros, aplica nas 16 condições e mede MSE, PSNR, SSIM e custo.

Uso (a partir da pasta chk2):
    .venv/bin/python scripts/02_filtros_e_metricas.py

Etapas (protocolo do README da equipe, inspirado em Li, Wu e Chuang, 2012):
  1. Calibração: grade de parâmetros de cada filtro na imagem de calibração
     (16 SPP, seed 2), escolhendo o maior SSIM contra a referência (4096 SPP, seed 1).
     Os parâmetros são gravados em resultados/parametros_congelados.json ANTES da avaliação.
  2. Avaliação: 4 níveis (1, 4, 16, 64 SPP, seed 0) x 4 condições (sem filtro,
     gaussiano, mediana, bilateral) = 16 condições.
  3. Custo total = tempo de render (mediana de 3) + tempo de filtragem (mediana de 5).
Saídas em resultados/ (CSV/JSON) e imagens filtradas em renders/filtrados/.
"""
import itertools
import json
import os
import statistics
import time

import cv2
import numpy as np
from scipy import ndimage
from skimage.metrics import mean_squared_error, peak_signal_noise_ratio, structural_similarity

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.path.join(RAIZ, "renders")
FILTRADOS = os.path.join(RENDERS, "filtrados")
RESULTADOS = os.path.join(RAIZ, "resultados")
os.makedirs(FILTRADOS, exist_ok=True)

SPP_TESTE = [1, 4, 16, 64]
FILTROS = ["sem_filtro", "gaussiano", "mediana", "bilateral"]

# Regiões para a análise qualitativa e o SSIM local (y0, y1, x0, x1) em 960x540.
REGIOES = {
    "piso_xadrez": (430, 540, 120, 330),   # textura de alta frequência
    "tijolos": (60, 200, 300, 520),        # bordas finas (argamassa)
    "caustica_sombra": (380, 480, 260, 470),  # cáustica do vidro, sombras, fireflies
    "parede_lisa": (100, 300, 760, 880),   # região homogênea, só ruído
}


def ler(nome):
    # OpenCV preserva os 16 bits (o imageio/Pillow rebaixa PNG RGB de 16 bits para 8 bits).
    img = cv2.imread(os.path.join(RENDERS, nome), cv2.IMREAD_UNCHANGED)
    assert img.dtype == np.uint16, f"{nome}: esperado PNG de 16 bits, veio {img.dtype}"
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 65535.0


def salvar(img, caminho):
    img16 = (np.clip(img, 0, 1) * 65535 + 0.5).astype(np.uint16)
    cv2.imwrite(caminho, cv2.cvtColor(img16, cv2.COLOR_RGB2BGR))


# ------------------------------------------------------------------- filtros
def f_gaussiano(img, sigma):
    return ndimage.gaussian_filter(img, sigma=(sigma, sigma, 0), mode="reflect")


def f_mediana(img, janela):
    return ndimage.median_filter(img, size=(janela, janela, 1), mode="reflect")


def f_bilateral(img, sigma_espacial, sigma_cor):
    # d = -1: o OpenCV deriva o diâmetro da janela de sigma_espacial.
    return cv2.bilateralFilter(img, d=-1, sigmaColor=sigma_cor, sigmaSpace=sigma_espacial)


GRADES = {
    "gaussiano": [{"sigma": s} for s in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0)],
    "mediana": [{"janela": k} for k in (3, 5, 7, 9)],
    "bilateral": [{"sigma_espacial": ss, "sigma_cor": sc}
                  for ss, sc in itertools.product((1.0, 2.0, 3.0, 5.0), (0.05, 0.1, 0.2, 0.3, 0.5))],
}
FUNCOES = {"gaussiano": f_gaussiano, "mediana": f_mediana, "bilateral": f_bilateral}


def aplicar(nome, img, params):
    if nome == "sem_filtro":
        return img
    return FUNCOES[nome](img, **params)


# ------------------------------------------------------------------- métricas
def ssim(a, b):
    # Configuração de Wang et al. (2004): janela gaussiana sigma 1,5, covariância populacional.
    return float(structural_similarity(a, b, channel_axis=2, data_range=1.0,
                                       gaussian_weights=True, sigma=1.5, use_sample_covariance=False))


def luminancia(img):
    return 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]


def fireflies(img, limiar=0.25):
    """Pixels cuja luminância passa a mediana 5x5 da vizinhança em mais de `limiar`."""
    L = luminancia(img)
    return int(np.sum(L - ndimage.median_filter(L, size=5) > limiar))


def metricas(img, ref):
    m = {
        "mse": float(mean_squared_error(ref, img)),
        "psnr_db": float(peak_signal_noise_ratio(ref, img, data_range=1.0)),
        "ssim": float(ssim(img, ref)),
        "fireflies": fireflies(img),
    }
    for nome, (y0, y1, x0, x1) in REGIOES.items():
        m[f"ssim_{nome}"] = float(ssim(img[y0:y1, x0:x1], ref[y0:y1, x0:x1]))
    return m


def cronometrar(nome, img, params, n=5):
    tempos = []
    for _ in range(n):
        t0 = time.perf_counter()
        aplicar(nome, img, params)
        tempos.append(time.perf_counter() - t0)
    return statistics.median(tempos)


def main():
    ref = ler("ref_4096spp.png")
    calib = ler("calib_0016spp.png")
    with open(os.path.join(RESULTADOS, "tempos_render.json"), encoding="utf-8") as f:
        info_render = json.load(f)
    t_render = {r["nome"]: r["tempo_mediano_s"] for r in info_render["renders"]}

    # 1) calibração --------------------------------------------------------
    linhas_calib, congelados = [], {}
    ssim_calib_sem_filtro = ssim(calib, ref)
    for nome, grade in GRADES.items():
        melhor = None
        for params in grade:
            s = ssim(aplicar(nome, calib, params), ref)
            linhas_calib.append({"filtro": nome, **params, "ssim_calibracao": s})
            if melhor is None or s > melhor[1]:
                melhor = (params, s)
        congelados[nome] = {"parametros": melhor[0], "ssim_calibracao": melhor[1]}
        print(f"[calibração] {nome}: {melhor[0]} -> SSIM {melhor[1]:.4f}")
    with open(os.path.join(RESULTADOS, "parametros_congelados.json"), "w", encoding="utf-8") as f:
        json.dump({
            "criterio": "maior SSIM contra a referência 4096 SPP (seed 1), na imagem de calibração 16 SPP (seed 2)",
            "ssim_calibracao_sem_filtro": ssim_calib_sem_filtro,
            "filtros": congelados,
        }, f, ensure_ascii=False, indent=2)
    with open(os.path.join(RESULTADOS, "calibracao_grade.json"), "w", encoding="utf-8") as f:
        json.dump(linhas_calib, f, ensure_ascii=False, indent=2)

    # 2) avaliação das 16 condições -------------------------------------------
    linhas = []
    for spp in SPP_TESTE:
        nome_render = f"teste_{spp:04d}spp"
        img = ler(nome_render + ".png")
        for filtro in FILTROS:
            params = congelados[filtro]["parametros"] if filtro != "sem_filtro" else {}
            saida = aplicar(filtro, img, params)
            t_filtro = cronometrar(filtro, img, params) if filtro != "sem_filtro" else 0.0
            if filtro != "sem_filtro":
                salvar(saida, os.path.join(FILTRADOS, f"{nome_render}_{filtro}.png"))
            linha = {
                "spp": spp, "filtro": filtro, "parametros": json.dumps(params, ensure_ascii=False),
                "tempo_render_s": t_render[nome_render], "tempo_filtro_s": t_filtro,
                "custo_total_s": t_render[nome_render] + t_filtro, **metricas(saida, ref),
            }
            linhas.append(linha)
            print(f"[avaliação] {spp:>2} SPP {filtro:<10} PSNR {linha['psnr_db']:6.2f} dB  "
                  f"SSIM {linha['ssim']:.4f}  custo {linha['custo_total_s']:.3f} s")

    # ponto extra da curva sem filtro (fora das 16 condições)
    extra = ler("extra_0256spp.png")
    linha_extra = {"spp": 256, "filtro": "sem_filtro", "parametros": "{}",
                   "tempo_render_s": t_render["extra_0256spp"], "tempo_filtro_s": 0.0,
                   "custo_total_s": t_render["extra_0256spp"], **metricas(extra, ref)}

    # 3) SPP equivalente: quantas amostras SEM filtro dariam o mesmo MSE / SSIM ----
    base = sorted([l for l in linhas if l["filtro"] == "sem_filtro"] + [linha_extra], key=lambda l: l["spp"])
    log_spp = np.log2([b["spp"] for b in base])

    def spp_equivalente(valor, chave, decrescente):
        ys = np.array([b[chave] for b in base])
        if chave == "mse":
            ys, valor = np.log2(ys), np.log2(valor)
        if decrescente:
            ys, valor = -ys, -valor
        if valor < ys[0]:
            return "<1"
        if valor > ys[-1]:
            return ">256"
        return f"{2 ** np.interp(valor, ys, log_spp):.0f}"

    for l in linhas:
        l["spp_equiv_mse"] = spp_equivalente(l["mse"], "mse", decrescente=True)
        l["spp_equiv_ssim"] = spp_equivalente(l["ssim"], "ssim", decrescente=False)

    # ajuste log-log do MSE sem filtro: teoria prevê inclinação -1 (MSE ∝ 1/N)
    inclinacao, intercepto = np.polyfit(log_spp, np.log2([b["mse"] for b in base]), 1)

    # 4) gravar -------------------------------------------------------------
    import csv
    campos = list(linhas[0].keys())
    with open(os.path.join(RESULTADOS, "metricas_16_condicoes.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    with open(os.path.join(RESULTADOS, "resumo.json"), "w", encoding="utf-8") as f:
        json.dump({
            "linhas": linhas, "extra_256spp_sem_filtro": linha_extra,
            "ajuste_loglog_mse": {"inclinacao": float(inclinacao), "intercepto_log2": float(intercepto),
                                  "pontos_spp": [b["spp"] for b in base], "teoria": -1.0},
            "fireflies_referencia": fireflies(ref),
            "regioes": REGIOES,
        }, f, ensure_ascii=False, indent=2)
    print(f"[ajuste] inclinação log-log do MSE sem filtro: {inclinacao:.3f} (teoria: -1)")


if __name__ == "__main__":
    main()
