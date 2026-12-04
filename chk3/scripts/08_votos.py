"""CHK3 · Votos da turma: decodifica chk3/forms/respostas.csv com chk3/forms/gabarito.csv.

Por pergunta (SPP): número de respostas, votos e % de cada filtro e de "não vejo diferença", divisão
por aparelho, o mais votado, o melhor PSNR e o melhor SSIM da mesma imagem (seed 0, cena 1, em
chk3/resultados.csv) e o palpite registrado antes do envio (chk3/forms/expectativa.md).

Critério de empate (declarado antes de olhar a conclusão): se o primeiro e o segundo mais votados
ficam a até EMPATE_VOTOS votos de diferença, a pergunta é um empate e não tem "mais votado".

  chk3/resultados/votos.json   tudo acima (lido por chk3/slides/gerar_slides.js)
  chk3/resultados/votos.csv    a tabela de votos por SPP e opção

O voto compara os filtros entre si, no mesmo SPP; ele não responde "filtro ou mais amostras".
"""
import csv
import json
import os
import re
from collections import Counter

from comum import CHK3

FORMS = os.path.join(CHK3, "forms")
RES = os.path.join(CHK3, "resultados")
FILTROS = ["sem_filtro", "gaussiano", "mediana", "bilateral"]
NAO_VEJO = "nao_vejo_diferenca"
OPCOES = FILTROS + [NAO_VEJO]
EMPATE_VOTOS = 2
ROTULO = {"sem_filtro": "sem filtro", "gaussiano": "gaussiano", "mediana": "mediana", "bilateral": "bilateral",
          NAO_VEJO: "não vejo diferença"}


def main():
    gab = {}
    for g in csv.DictReader(open(os.path.join(FORMS, "gabarito.csv"), encoding="utf-8")):
        gab[(int(g["pergunta"]), g["letra"])] = g["filtro"]
        gab[(int(g["pergunta"]), "spp")] = int(g["spp"])
    linhas = list(csv.reader(open(os.path.join(FORMS, "respostas.csv"), encoding="utf-8")))
    cab, resp = linhas[0], linhas[1:]
    proibidas = [c for c in cab if re.search(r"e-?mail|nome|name", c, re.I)]
    assert not proibidas, f"respostas.csv tem coluna de identificação: {proibidas}"
    col_aparelho = cab.index("Você está respondendo em:")
    perguntas = [i for i, c in enumerate(cab) if c.startswith("Qual imagem")]
    assert len(perguntas) == 4, cab

    met = {}
    for r in csv.DictReader(open(os.path.join(CHK3, "resultados.csv"), encoding="utf-8")):
        if (r["cena"], r["seed"], r["papel"]) == ("1", "0", "base") and r["filtro"] in FILTROS:
            met[(int(r["spp"]), r["filtro"])] = (float(r["psnr_db"]), float(r["ssim"]))

    palpite = {}
    for linha in open(os.path.join(FORMS, "expectativa.md"), encoding="utf-8"):
        m = re.match(r"- (\d+) SPP: ([^(]+?) \(", linha)
        if m:
            p = m.group(2).strip()
            palpite[int(m.group(1))] = NAO_VEJO if p.startswith("não vejo") else p.replace(" ", "_")

    aparelhos = Counter(r[col_aparelho] for r in resp)
    saida = {"n_respostas": len(resp), "aparelhos": dict(aparelhos), "criterio_empate_votos": EMPATE_VOTOS,
             "primeira_resposta": resp[0][0], "ultima_resposta": resp[-1][0], "por_spp": {}}
    tabela = []
    for q, col in enumerate(perguntas, start=1):
        spp = gab[(q, "spp")]
        votos = Counter()
        por_aparelho = {a: Counter() for a in aparelhos}
        for r in resp:
            v = r[col].strip()
            op = NAO_VEJO if v.lower().startswith("não vejo") else gab[(q, v)]
            votos[op] += 1
            por_aparelho[r[col_aparelho]][op] += 1
        n = sum(votos.values())
        ordem = sorted(OPCOES, key=lambda o: -votos[o])
        primeiro, segundo = ordem[0], ordem[1]
        empate = votos[primeiro] - votos[segundo] <= EMPATE_VOTOS
        empatados = [o for o in ordem if votos[primeiro] - votos[o] <= EMPATE_VOTOS]
        melhor_psnr = max(FILTROS, key=lambda f: met[(spp, f)][0])
        melhor_ssim = max(FILTROS, key=lambda f: met[(spp, f)][1])
        if empate:
            concordou = "empate"
        elif primeiro == melhor_psnr and primeiro == melhor_ssim:
            concordou = "PSNR e SSIM"
        elif primeiro == melhor_psnr:
            concordou = "PSNR"
        elif primeiro == melhor_ssim:
            concordou = "SSIM"
        else:
            concordou = "nenhuma"
        saida["por_spp"][str(spp)] = {
            "pergunta": q, "n": n,
            "votos": {o: votos[o] for o in OPCOES},
            "percentual": {o: round(100 * votos[o] / n, 1) for o in OPCOES},
            "por_aparelho": {a: {o: c[o] for o in OPCOES} for a, c in por_aparelho.items()},
            "empate": empate, "empatados": empatados,
            "mais_votado": "empate" if empate else primeiro,
            "percentual_mais_votado": round(100 * votos[primeiro] / n, 1),
            "melhor_psnr": melhor_psnr, "melhor_ssim": melhor_ssim, "concordou_com": concordou,
            "palpite": palpite.get(spp), "palpite_confirmado": (not empate) and palpite.get(spp) == primeiro,
            "palpite_entre_empatados": empate and palpite.get(spp) in empatados,
        }
        for o in OPCOES:
            tabela.append({"spp": spp, "opcao": o, "votos": votos[o], "percentual": round(100 * votos[o] / n, 1),
                           **{f"votos_{a}": por_aparelho[a][o] for a in sorted(aparelhos)}})
    json.dump(saida, open(os.path.join(RES, "votos.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(RES, "votos.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(tabela[0].keys()))
        w.writeheader()
        w.writerows(tabela)
    print(f"[votos] {len(resp)} respostas · aparelhos {dict(aparelhos)}")
    for spp, d in saida["por_spp"].items():
        partes = " · ".join(f"{ROTULO[o]} {d['votos'][o]} ({d['percentual'][o]:.1f}%)" for o in OPCOES)
        print(f"  {spp:>2} SPP: {partes}")
        print(f"         mais votado: {d['mais_votado']} {('(' + ', '.join(d['empatados']) + ')') if d['empate'] else ''}"
              f" · melhor PSNR {d['melhor_psnr']} · melhor SSIM {d['melhor_ssim']} · concordou com {d['concordou_com']}"
              f" · palpite {d['palpite']}")


if __name__ == "__main__":
    main()
