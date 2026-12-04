"""CHK3 · Métricas de todas as condições, tempo igual e revisão das afirmações do CHK2.

Filtros e métricas são os do CHK2 (via comum.py), com os parâmetros congelados.
Cada imagem é comparada com a referência da própria cena (4096 SPP, seed 1).

Saídas:
  chk3/resultados.csv              uma linha por cena, seed, SPP e filtro (papel: base, extra_256, tempo_igual, margem)
  chk3/tempos_render.csv           todos os tempos de render, por sessão
  chk3/resultados/resumo_seeds.csv média e desvio-padrão (seeds 0, 3, 4, 5, 6)
  chk3/resultados/tempo_igual.csv  "N + filtro" contra "N + extras sem filtro", por seed
  chk3/resultados/tempo_igual_resumo.csv
  chk3/resultados/analise.json     seeds x filtros, ordem na cena 2, revisão do CHK2
"""
import csv
import glob
import json
import os
import statistics

import numpy as np

from comum import (CHK2, CHK3, CONGELADOS, FILTROS, REGIOES, RESULTADOS, SPP_TESTE, aplicar, ler,
                   metricas)

SEEDS = [0, 3, 4, 5, 6]
METRICAS = ["mse", "psnr_db", "ssim"]


def gravar_csv(caminho, linhas):
    campos = []
    for l in linhas:
        for k in l:
            if k not in campos:
                campos.append(k)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)


def tempos_render():
    linhas, idx = [], {}
    for caminho in sorted(glob.glob(os.path.join(RESULTADOS, "tempos_render_*.json"))):
        sessao = os.path.basename(caminho)[len("tempos_render_"):-len(".json")]
        info = json.load(open(caminho, encoding="utf-8"))
        for r in info["renders"]:
            linhas.append({"sessao": sessao, "cena": info.get("cena", 1), "nome": r["nome"], "spp": r["spp"],
                           "seed": r["seed"], "tempo_mediano_s": r["tempo_mediano_s"],
                           "repeticoes": len(r["tempos_s"]),
                           "tempos_s": " ".join(f"{t:.4f}" for t in r["tempos_s"]),
                           "dispositivo": info["dispositivo"]})
            idx[(sessao, r["nome"])] = r["tempo_mediano_s"]
    gravar_csv(os.path.join(CHK3, "tempos_render.csv"), linhas)
    return idx


def sessao_de(cena, seed):
    if cena == 2:
        return "cena2"
    return "base" if seed == 0 else "seeds"


def media_dp(vals):
    return statistics.mean(vals), (statistics.stdev(vals) if len(vals) > 1 else 0.0)


def main():
    t_render = tempos_render()
    t_filtro = {}
    with open(os.path.join(CHK3, "tempos_filtro.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t_filtro[(int(r["cena"]), int(r["seed"]), int(r["spp"]), r["filtro"])] = float(r["tempo_filtro_s"])

    refs = {1: ler("ref_4096spp_s1.png"), 2: ler("cena2_ref_4096spp_s1.png")}
    linhas = []

    def linha(cena, seed, spp, filtro, papel, img_saida, t_r, t_f):
        m = metricas(img_saida, refs[cena])
        if cena != 1:  # as regiões foram definidas para a cena 1
            m = {k: v for k, v in m.items() if not k.startswith("ssim_") or k == "ssim"}
        return {"cena": cena, "seed": seed, "spp": spp, "filtro": filtro, "papel": papel,
                "parametros": json.dumps(CONGELADOS[filtro], ensure_ascii=False),
                "tempo_render_s": t_r, "tempo_filtro_s": t_f, "custo_total_s": t_r + t_f, **m}

    # condições base e 256 SPP ---------------------------------------------------------
    for cena, pre in ((1, ""), (2, "cena2_")):
        for seed in SEEDS:
            sess = sessao_de(cena, seed)
            for spp in SPP_TESTE:
                nome = f"{pre}teste_{spp:04d}spp_s{seed}"
                img = ler(nome + ".png")
                for filtro in FILTROS:
                    tf = 0.0 if filtro == "sem_filtro" else t_filtro[(cena, seed, spp, filtro)]
                    linhas.append(linha(cena, seed, spp, filtro, "base",
                                        aplicar(filtro, img, CONGELADOS[filtro]), t_render[(sess, nome)], tf))
            nome = f"{pre}extra_0256spp_s{seed}"
            linhas.append(linha(cena, seed, 256, "sem_filtro", "extra_256", ler(nome + ".png"),
                                t_render[(sess, nome)], 0.0))
        print(f"[métricas] cena {cena} pronta")

    # tempo igual e margem (cenas 1 e 2) ---------------------------------------------------
    plano = json.load(open(os.path.join(RESULTADOS, "tempo_igual_plano.json"), encoding="utf-8"))
    margem = json.load(open(os.path.join(RESULTADOS, "margem_plano.json"), encoding="utf-8"))["cenas"]
    SESS = {1: ("", "tempo_igual", "margem"), 2: ("cena2_", "tempo_igual_cena2", "margem_cena2")}
    for cena, (pre, s_igual, s_margem) in SESS.items():
        pc = [p for p in plano["plano"] if p["cena"] == cena]
        ks = (margem[str(cena)]["k_media"], margem[str(cena)]["k_seed"])
        alvos = sorted({p["spp_sem_filtro"] for p in pc})
        alvos_m = sorted({p["spp_sem_filtro"] + k for p in pc for k in ks})
        for seed in SEEDS:
            for m in alvos:
                nome = f"{pre}igual_{m:04d}spp_s{seed}"
                linhas.append(linha(cena, seed, m, "sem_filtro", "tempo_igual", ler(nome + ".png"),
                                    t_render[(s_igual, nome)], 0.0))
            for m in alvos_m:
                nome = f"{pre}margem_{m:04d}spp_s{seed}"
                linhas.append(linha(cena, seed, m, "sem_filtro", "margem", ler(nome + ".png"),
                                    t_render[(s_margem, nome)], 0.0))
    gravar_csv(os.path.join(CHK3, "resultados.csv"), linhas)

    def busca(cena, seed, spp, filtro, papeis=("base", "extra_256")):
        for l in linhas:
            if (l["cena"], l["seed"], l["spp"], l["filtro"]) == (cena, seed, spp, filtro) and l["papel"] in papeis:
                return l
        raise KeyError((cena, seed, spp, filtro, papeis))

    # comparação em tempo igual: tempos da MESMA sessão para N e N + extras;
    # margem: a imagem sem filtro ganha k amostras a mais (k_media e k_seed, de margem_plano.json)
    ti = []
    for p in plano["plano"]:
        cena, spp, filtro, m = p["cena"], p["spp"], p["filtro"], p["spp_sem_filtro"]
        pre, s_igual, _ = SESS[cena]
        km, kse = margem[str(cena)]["k_media"], margem[str(cena)]["k_seed"]
        for seed in SEEDS:
            filt = busca(cena, seed, spp, filtro)
            sem = busca(cena, seed, m, "sem_filtro", ("tempo_igual",))
            sem_km = busca(cena, seed, m + km, "sem_filtro", ("margem",))
            sem_ks = busca(cena, seed, m + kse, "sem_filtro", ("margem",))
            t_n = t_render[(s_igual, f"{pre}igual_{spp:04d}spp_s{seed}")]
            t_f = t_filtro[(cena, seed, spp, filtro)]
            ti.append({"cena": cena, "seed": seed, "spp": spp, "filtro": filtro, "extras": p["extras"],
                       "spp_sem_filtro": m,
                       "t_render_N_s": t_n, "t_filtro_s": t_f, "custo_filtrado_s": t_n + t_f,
                       "t_render_N_mais_extras_s": sem["tempo_render_s"],
                       "dif_tempo_s": sem["tempo_render_s"] - (t_n + t_f),
                       "psnr_filtrado": filt["psnr_db"], "psnr_sem_filtro": sem["psnr_db"],
                       "ssim_filtrado": filt["ssim"], "ssim_sem_filtro": sem["ssim"],
                       "mse_filtrado": filt["mse"], "mse_sem_filtro": sem["mse"],
                       "k_media": km, "psnr_sem_filtro_k_media": sem_km["psnr_db"],
                       "ssim_sem_filtro_k_media": sem_km["ssim"],
                       "k_seed": kse, "psnr_sem_filtro_k_seed": sem_ks["psnr_db"],
                       "ssim_sem_filtro_k_seed": sem_ks["ssim"]})
    for x in ti:
        x["margem_psnr_db"] = x["psnr_filtrado"] - x["psnr_sem_filtro"]
        x["margem_ssim"] = x["ssim_filtrado"] - x["ssim_sem_filtro"]
        for k in ("k_media", "k_seed"):
            x[f"margem_psnr_db_{k}"] = x["psnr_filtrado"] - x[f"psnr_sem_filtro_{k}"]
            x[f"margem_ssim_{k}"] = x["ssim_filtrado"] - x[f"ssim_sem_filtro_{k}"]
    gravar_csv(os.path.join(RESULTADOS, "tempo_igual.csv"), ti)
    ti_res = []
    for p in plano["plano"]:
        g = [x for x in ti if (x["cena"], x["spp"], x["filtro"]) == (p["cena"], p["spp"], p["filtro"])]
        r = {"cena": p["cena"], "spp": p["spp"], "filtro": p["filtro"], "extras": p["extras"],
             "spp_sem_filtro": p["spp_sem_filtro"], "n_seeds": len(g)}
        for k in ("custo_filtrado_s", "t_render_N_mais_extras_s", "dif_tempo_s", "psnr_filtrado", "psnr_sem_filtro",
                  "ssim_filtrado", "ssim_sem_filtro", "margem_psnr_db", "margem_ssim",
                  "margem_psnr_db_k_media", "margem_ssim_k_media", "margem_psnr_db_k_seed", "margem_ssim_k_seed"):
            r[k + "_media"], r[k + "_dp"] = media_dp([x[k] for x in g])
        r["seeds_filtro_vence_psnr"] = sum(x["margem_psnr_db"] > 0 for x in g)
        r["seeds_filtro_vence_ssim"] = sum(x["margem_ssim"] > 0 for x in g)
        for k in ("k_media", "k_seed"):
            r[k] = g[0][k]
            r[f"seeds_filtro_vence_psnr_{k}"] = sum(x[f"margem_psnr_db_{k}"] > 0 for x in g)
            r[f"seeds_filtro_vence_ssim_{k}"] = sum(x[f"margem_ssim_{k}"] > 0 for x in g)
        ti_res.append(r)
    gravar_csv(os.path.join(RESULTADOS, "tempo_igual_resumo.csv"), ti_res)

    # resumo por seeds ---------------------------------------------------------------------
    res = []
    for cena in (1, 2):
        for spp in SPP_TESTE + [256]:
            for filtro in (FILTROS if spp != 256 else ["sem_filtro"]):
                g = [busca(cena, s, spp, filtro) for s in SEEDS]
                r = {"cena": cena, "spp": spp, "filtro": filtro, "n_seeds": len(g)}
                for k in METRICAS + ["tempo_render_s", "tempo_filtro_s", "custo_total_s"]:
                    r[k + "_media"], r[k + "_dp"] = media_dp([x[k] for x in g])
                if cena == 1:
                    for reg in REGIOES:
                        r[f"ssim_{reg}_media"], r[f"ssim_{reg}_dp"] = media_dp([x[f"ssim_{reg}"] for x in g])
                res.append(r)
    gravar_csv(os.path.join(RESULTADOS, "resumo_seeds.csv"), res)

    def r_(cena, spp, filtro):
        return next(x for x in res if (x["cena"], x["spp"], x["filtro"]) == (cena, spp, filtro))

    # análise ------------------------------------------------------------------------------
    analise = {"seeds": SEEDS, "seeds_vs_filtros": [], "ordem_filtros": [], "revisao_chk2": {}}

    # a) a variação entre seeds é menor que a diferença entre filtros?
    for cena in (1, 2):
        for spp in SPP_TESTE:
            for met in ("psnr_db", "ssim"):
                medias = sorted(((r_(cena, spp, f)[met + "_media"], f) for f in FILTROS), reverse=True)
                dp_max = max(r_(cena, spp, f)[met + "_dp"] for f in FILTROS)
                gaps = [medias[i][0] - medias[i + 1][0] for i in range(3)]
                # pares de filtros cuja diferença de média é menor que 2 desvios-padrão (o maior dos dois)
                proximos = []
                for i in range(4):
                    for j in range(i + 1, 4):
                        fi, fj = medias[i][1], medias[j][1]
                        d = medias[i][0] - medias[j][0]
                        lim = 2 * max(r_(cena, spp, fi)[met + "_dp"], r_(cena, spp, fj)[met + "_dp"])
                        if d < lim:
                            proximos.append(f"{fi} x {fj} ({d:.4f} < {lim:.4f})")
                analise["seeds_vs_filtros"].append({
                    "cena": cena, "spp": spp, "metrica": met, "ordem": [f for _, f in medias],
                    "maior_dp_entre_seeds": dp_max, "menor_diferenca_entre_filtros_vizinhos": min(gaps),
                    "pares_dentro_de_2dp": proximos})

    # b) a ordem dos filtros se mantém na cena 2?
    for spp in SPP_TESTE:
        for met in ("psnr_db", "ssim"):
            o1 = [f for _, f in sorted(((r_(1, spp, f)[met + "_media"], f) for f in FILTROS), reverse=True)]
            o2 = [f for _, f in sorted(((r_(2, spp, f)[met + "_media"], f) for f in FILTROS), reverse=True)]
            analise["ordem_filtros"].append({"spp": spp, "metrica": met, "cena1": o1, "cena2": o2,
                                             "igual": o1 == o2, "mesmo_primeiro": o1[0] == o2[0]})

    # c) revisão das afirmações do CHK2 (cena 1; seed 0 e média das seeds)
    rev = analise["revisao_chk2"]
    disc = []
    for spp in SPP_TESTE:
        for fonte, pega in (("seed0", lambda f, k: busca(1, 0, spp, f)[k]),
                            ("media", lambda f, k: r_(1, spp, f)[k + "_media"])):
            mp = max(FILTROS, key=lambda f: pega(f, "psnr_db"))
            ms = max(FILTROS, key=lambda f: pega(f, "ssim"))
            ordem_p = sorted(FILTROS, key=lambda f: -pega(f, "psnr_db"))
            ordem_s = sorted(FILTROS, key=lambda f: -pega(f, "ssim"))
            melhora = {f: {"psnr": pega(f, "psnr_db") > pega("sem_filtro", "psnr_db"),
                           "ssim": pega(f, "ssim") > pega("sem_filtro", "ssim")} for f in FILTROS[1:]}
            disc.append({"spp": spp, "fonte": fonte, "melhor_psnr": mp, "melhor_ssim": ms,
                         "discordam_no_melhor": mp != ms, "ordem_psnr": ordem_p, "ordem_ssim": ordem_s,
                         "discordam_na_ordem": ordem_p != ordem_s, "filtro_melhora_sobre_sem_filtro": melhora})
    rev["psnr_vs_ssim"] = disc

    spps = SPP_TESTE + [256]
    mse_med = [r_(1, s, "sem_filtro")["mse_media"] for s in spps]
    mse_s0 = [busca(1, 0, s, "sem_filtro")["mse"] for s in spps]
    def incl(ys):
        return [{"de": spps[i], "ate": spps[i + 1],
                 "inclinacao_log_log": float(np.log2(ys[i + 1] / ys[i]) / np.log2(spps[i + 1] / spps[i]))}
                for i in range(len(spps) - 1)]
    rev["inclinacao_mse_sem_filtro"] = {
        "teoria": -1.0,
        "ajuste_total_media_seeds": float(np.polyfit(np.log2(spps), np.log2(mse_med), 1)[0]),
        "ajuste_total_seed0": float(np.polyfit(np.log2(spps), np.log2(mse_s0), 1)[0]),
        "por_trecho_media_seeds": incl(mse_med), "por_trecho_seed0": incl(mse_s0)}
    # números do CHK2 (M5), para comparar com a observação das instruções
    chk2 = {}
    with open(os.path.join(CHK2, "resultados", "metricas_16_condicoes.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["filtro"] == "sem_filtro":
                chk2[int(r["spp"])] = float(r["mse"])
    chk2[256] = json.load(open(os.path.join(CHK2, "resultados", "resumo.json"), encoding="utf-8"))["extra_256spp_sem_filtro"]["mse"]
    rev["inclinacao_mse_sem_filtro"]["por_trecho_chk2_m5"] = incl([chk2[s] for s in spps])

    rev["custo_filtros_ms"] = {f: {"media": statistics.mean([v for k, v in t_filtro.items() if k[3] == f]) * 1000,
                                   "min": min(v for k, v in t_filtro.items() if k[3] == f) * 1000,
                                   "max": max(v for k, v in t_filtro.items() if k[3] == f) * 1000}
                               for f in FILTROS[1:]}
    rev["implementacoes"] = {"gaussiano": "scipy.ndimage.gaussian_filter (CPU)",
                             "mediana": "scipy.ndimage.median_filter (CPU, um núcleo)",
                             "bilateral": "cv2.bilateralFilter (CPU, OpenCV)"}
    grade = json.load(open(os.path.join(CHK2, "resultados", "calibracao_grade.json"), encoding="utf-8"))
    por_filtro = {}
    for g in grade:
        por_filtro.setdefault(g["filtro"], []).append({k: v for k, v in g.items() if k not in ("filtro", "ssim_calibracao")})
    rev["grade_calibracao_testada"] = {f: {"n": len(v), "valores": v} for f, v in por_filtro.items()}

    json.dump(analise, open(os.path.join(RESULTADOS, "analise.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # resumo no terminal ---------------------------------------------------------------------
    print("\ncena 1, média ± dp das seeds 0, 3, 4, 5, 6 (PSNR dB / SSIM / custo s):")
    for spp in SPP_TESTE + [256]:
        for filtro in (FILTROS if spp != 256 else ["sem_filtro"]):
            r = r_(1, spp, filtro)
            print(f"  {spp:>3} {filtro:<10} {r['psnr_db_media']:6.2f} ± {r['psnr_db_dp']:.2f}  "
                  f"{r['ssim_media']:.4f} ± {r['ssim_dp']:.4f}  {r['custo_total_s_media']:.3f}")
    print("\ntempo igual, média das seeds; vitórias do filtro em 5 seeds (tempo igual | +k_media | +k_seed):")
    for r in ti_res:
        print(f"  cena {r['cena']} {r['spp']:>2}+{r['filtro']:<9} vs {r['spp_sem_filtro']:>3} SPP: "
              f"dPSNR {r['margem_psnr_db_media']:+6.2f} ({r['seeds_filtro_vence_psnr']}|"
              f"{r['seeds_filtro_vence_psnr_k_media']}|{r['seeds_filtro_vence_psnr_k_seed']})  "
              f"dSSIM {r['margem_ssim_media']:+.4f} ({r['seeds_filtro_vence_ssim']}|"
              f"{r['seeds_filtro_vence_ssim_k_media']}|{r['seeds_filtro_vence_ssim_k_seed']})  "
              f"dt {r['dif_tempo_s_media'] * 1000:+.1f} ms")


if __name__ == "__main__":
    main()
