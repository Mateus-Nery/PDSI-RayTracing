"""CHK3 · Tempos: filtros, renders, ajuste t(N) = a + b·N e plano do tempo igual (cenas 1 e 2).

Uso:
    python 04_tempos.py                    # cronometra os filtros, ajusta t(N) e planeja o tempo igual
    python 04_tempos.py --sem-cronometrar  # idem, reaproveitando chk3/tempos_filtro.csv
    python 04_tempos.py margem             # depois dos renders do tempo igual: planeja os renders de margem

1. Tempo de cada filtro (mediana de 5 execuções, função `cronometrar` do CHK2) em todas as
   imagens avaliadas: cenas 1 e 2, seeds 0 e 3 a 6, 1/4/16/64 SPP.
2. Lê os tempos de render das sessões já feitas (a tabela completa é gravada depois por
   05_metricas.py em chk3/tempos_render.csv).
3. Ajusta t(N) = a + b·N por mínimos quadrados, uma vez por cena, com os pontos das sessões
   "ajuste" (cena 1) e "ajuste_cena2" (seed 0, N = 1 ... 1024, mediana de 3 renders por ponto),
   todos medidos nesta máquina.
4. Tempo igual: para cada cena, N e filtro, extras = ceil(t_filtro / b_cena), com t_filtro = mediana
   das seeds naquela cena. Arredondar para cima favorece a imagem sem filtro.
   Escreve a lista de renders "N + extras" (e de novo N, na mesma sessão, para comparar
   o tempo medido) em chk3/resultados/tempo_igual[_cena2]_trabalhos.txt.
5. Margem (modo `margem`): a diferença entre o tempo medido de "N + filtro" e de "N + extras"
   não é zero. Converte essa diferença em amostras, k = ceil(|diferença| / b_cena), de dois jeitos:
   k_media (maior diferença na média das seeds) e k_seed (maior diferença numa seed).
   Planeja renders sem filtro com N + extras + k, para ver se a vitória do filtro se mantém
   quando a imagem sem filtro ganha essas amostras a mais.

Saídas: chk3/tempos_filtro.csv, chk3/tempos_ajuste.csv,
        chk3/resultados/ajuste_tempo.json, chk3/resultados/tempo_igual_plano.json,
        chk3/resultados/tempo_igual_trabalhos.txt, chk3/resultados/tempo_igual_cena2_trabalhos.txt,
        (modo margem) chk3/resultados/margem_plano.json, margem_trabalhos.txt, margem_cena2_trabalhos.txt
"""
import csv
import glob
import json
import math
import os
import statistics
import sys

import numpy as np

from comum import CHK3, CONGELADOS, RESULTADOS, SPP_TESTE, cronometrar, ler

SEEDS = [0, 3, 4, 5, 6]
FILTROS_COM = ["gaussiano", "mediana", "bilateral"]
CENAS = {1: {"pre": "", "ajuste": "ajuste", "igual": "tempo_igual", "margem": "margem"},
         2: {"pre": "cena2_", "ajuste": "ajuste_cena2", "igual": "tempo_igual_cena2", "margem": "margem_cena2"}}


def gravar_csv(caminho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)


def ler_tempos_filtro():
    with open(os.path.join(CHK3, "tempos_filtro.csv"), encoding="utf-8") as f:
        return [{**r, "cena": int(r["cena"]), "seed": int(r["seed"]), "spp": int(r["spp"]),
                 "tempo_filtro_s": float(r["tempo_filtro_s"])} for r in csv.DictReader(f)]


def ler_tempos_render():
    tr = []
    for caminho in sorted(glob.glob(os.path.join(RESULTADOS, "tempos_render_*.json"))):
        sessao = os.path.basename(caminho)[len("tempos_render_"):-len(".json")]
        info = json.load(open(caminho, encoding="utf-8"))
        for r in info["renders"]:
            tr.append({"sessao": sessao, "cena": info.get("cena", 1), "nome": r["nome"], "spp": r["spp"],
                       "seed": r["seed"], "tempo_mediano_s": r["tempo_mediano_s"]})
    return tr


def plano_tempo_igual(sem_cronometrar):
    # 1) filtros ---------------------------------------------------------------
    if sem_cronometrar:
        tf = ler_tempos_filtro()
        print("[filtros] tempos reaproveitados de chk3/tempos_filtro.csv")
    else:
        tf = []
        for cena, c in CENAS.items():
            for seed in SEEDS:
                for spp in SPP_TESTE:
                    img = ler(f"{c['pre']}teste_{spp:04d}spp_s{seed}.png")
                    for filtro in FILTROS_COM:
                        t = cronometrar(filtro, img, CONGELADOS[filtro], n=5)
                        tf.append({"cena": cena, "seed": seed, "spp": spp, "filtro": filtro,
                                   "tempo_filtro_s": t, "execucoes": 5})
            print(f"[filtros] cena {cena} cronometrada")
        gravar_csv(os.path.join(CHK3, "tempos_filtro.csv"), tf)

    # 2) renders e 3) ajuste t(N) = a + b·N, por cena ------------------------------
    tr = ler_tempos_render()
    ajustes, linhas_aj = {}, []
    for cena, c in CENAS.items():
        pts = sorted((r["spp"], r["tempo_mediano_s"]) for r in tr if r["sessao"] == c["ajuste"])
        assert pts, f"faltam os renders da sessão {c['ajuste']}"
        n = np.array([p[0] for p in pts], float)
        t = np.array([p[1] for p in pts], float)
        b, a = np.polyfit(n, t, 1)
        pred = a + b * n
        r2 = 1 - np.sum((t - pred) ** 2) / np.sum((t - t.mean()) ** 2)
        linhas_aj += [{"cena": cena, "spp": int(ni), "tempo_mediano_s": ti, "tempo_ajustado_s": pi,
                       "residuo_s": ti - pi} for ni, ti, pi in zip(n, t, pred)]
        ajustes[cena] = {"modelo": "t(N) = a + b*N", "a_s": float(a), "b_s_por_amostra": float(b), "r2": float(r2),
                         "pontos": [{"spp": int(ni), "t_s": float(ti)} for ni, ti in zip(n, t)],
                         "maior_residuo_abs_s": float(np.max(np.abs(t - pred))),
                         "origem": f"sessão '{c['ajuste']}' (seed 0), mediana de 3 renders por ponto, "
                                   "1 aquecimento descartado"}
        print(f"[ajuste] cena {cena}: a = {a:.4f} s, b = {b * 1000:.4f} ms/amostra, R² = {r2:.4f}, "
              f"maior resíduo {ajustes[cena]['maior_residuo_abs_s'] * 1000:.1f} ms")
    gravar_csv(os.path.join(CHK3, "tempos_ajuste.csv"), linhas_aj)
    # chaves "a_s", "b_s_por_amostra" etc. no topo continuam sendo as da cena 1 (compatível com a fase 2)
    json.dump({**ajustes[1], "por_cena": {str(k): v for k, v in ajustes.items()}},
              open(os.path.join(RESULTADOS, "ajuste_tempo.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # 4) plano do tempo igual, por cena --------------------------------------------
    plano = []
    for cena, c in CENAS.items():
        b = ajustes[cena]["b_s_por_amostra"]
        for spp in SPP_TESTE:
            for filtro in FILTROS_COM:
                tempos = [x["tempo_filtro_s"] for x in tf
                          if x["cena"] == cena and x["spp"] == spp and x["filtro"] == filtro]
                t_f = statistics.median(tempos)
                extras = math.ceil(t_f / b)
                plano.append({"cena": cena, "spp": spp, "filtro": filtro, "tempo_filtro_mediano_s": t_f,
                              "extras": extras, "spp_sem_filtro": spp + extras})
                print(f"[tempo igual] cena {cena}: {spp:>2} SPP + {filtro:<9} ({t_f * 1000:6.2f} ms) ~ "
                      f"{spp + extras} SPP sem filtro (+{extras})")
        alvos = sorted({p["spp_sem_filtro"] for p in plano if p["cena"] == cena} | set(SPP_TESTE))
        trabalhos = [f"{c['pre']}igual_{m:04d}spp_s{s}:{m}:{s}" for s in SEEDS for m in alvos]
        arq = "tempo_igual_trabalhos.txt" if cena == 1 else "tempo_igual_cena2_trabalhos.txt"
        open(os.path.join(RESULTADOS, arq), "w", encoding="utf-8").write(",".join(trabalhos))
        print(f"[tempo igual] cena {cena}: {len(trabalhos)} renders na sessão '{c['igual']}': SPP {alvos}")
    json.dump({"b_s_por_amostra": {str(k): v["b_s_por_amostra"] for k, v in ajustes.items()},
               "regra": "extras = ceil(t_filtro / b_cena), t_filtro = mediana das seeds na cena",
               "seeds": SEEDS, "plano": plano},
              open(os.path.join(RESULTADOS, "tempo_igual_plano.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)


def diferencas_de_tempo(plano, tf, tr):
    """Diferença medida (render N + extras) - (render N + filtro), por cena, condição e seed."""
    t_f = {(x["cena"], x["seed"], x["spp"], x["filtro"]): x["tempo_filtro_s"] for x in tf}
    t_r = {(r["sessao"], r["nome"]): r["tempo_mediano_s"] for r in tr}
    out = []
    for p in plano:
        c = CENAS[p["cena"]]
        for seed in SEEDS:
            t_n = t_r[(c["igual"], f"{c['pre']}igual_{p['spp']:04d}spp_s{seed}")]
            t_m = t_r[(c["igual"], f"{c['pre']}igual_{p['spp_sem_filtro']:04d}spp_s{seed}")]
            out.append({**p, "seed": seed, "dif_s": t_m - (t_n + t_f[(p["cena"], seed, p["spp"], p["filtro"])])})
    return out


def plano_margem():
    info = json.load(open(os.path.join(RESULTADOS, "tempo_igual_plano.json"), encoding="utf-8"))
    plano, bs = info["plano"], {int(k): v for k, v in info["b_s_por_amostra"].items()}
    difs = diferencas_de_tempo(plano, ler_tempos_filtro(), ler_tempos_render())
    saida = {"regra": "k = ceil(|diferença de tempo| / b_cena); render sem filtro com N + extras + k",
             "cenas": {}}
    for cena, c in CENAS.items():
        d = [x for x in difs if x["cena"] == cena]
        medias = [statistics.mean(x["dif_s"] for x in d if (x["spp"], x["filtro"]) == (p["spp"], p["filtro"]))
                  for p in plano if p["cena"] == cena]
        max_media = max(abs(v) for v in medias)
        max_seed = max(abs(x["dif_s"]) for x in d)
        b = bs[cena]
        ks = {"k_media": math.ceil(max_media / b), "k_seed": math.ceil(max_seed / b)}
        saida["cenas"][str(cena)] = {"b_s_por_amostra": b, "maior_dif_media_s": max_media,
                                     "maior_dif_seed_s": max_seed, **ks}
        alvos = sorted({p["spp_sem_filtro"] + k for p in plano if p["cena"] == cena for k in ks.values()})
        trabalhos = [f"{c['pre']}margem_{m:04d}spp_s{s}:{m}:{s}" for s in SEEDS for m in alvos]
        arq = "margem_trabalhos.txt" if cena == 1 else "margem_cena2_trabalhos.txt"
        open(os.path.join(RESULTADOS, arq), "w", encoding="utf-8").write(",".join(trabalhos))
        print(f"[margem] cena {cena}: maior diferença {max_media * 1000:.1f} ms (média das seeds), "
              f"{max_seed * 1000:.1f} ms (uma seed) -> k_media = {ks['k_media']}, k_seed = {ks['k_seed']}; "
              f"{len(trabalhos)} renders")
    json.dump(saida, open(os.path.join(RESULTADOS, "margem_plano.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)


if __name__ == "__main__":
    if "margem" in sys.argv[1:]:
        plano_margem()
    else:
        plano_tempo_igual("--sem-cronometrar" in sys.argv[1:])
