"""CHK3 · Teste de sanidade: 16 condições com seed 0 contra a tabela do CHK2.

Critério das instruções: diferença acima de 0,5 dB de PSNR ou 0,02 de SSIM -> parar e investigar.
Saída: chk3/resultados/sanidade.csv
"""
import csv
import os

from comum import CHK2, CONGELADOS, FILTROS, RESULTADOS, SPP_TESTE, aplicar, ler, metricas


def main():
    ref = ler("ref_4096spp_s1.png")
    antigos = {}
    with open(os.path.join(CHK2, "resultados", "metricas_16_condicoes.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            antigos[(int(r["spp"]), r["filtro"])] = (float(r["psnr_db"]), float(r["ssim"]))

    linhas, alertas = [], 0
    for spp in SPP_TESTE:
        img = ler(f"teste_{spp:04d}spp_s0.png")
        for filtro in FILTROS:
            m = metricas(aplicar(filtro, img, CONGELADOS[filtro]), ref)
            p2, s2 = antigos[(spp, filtro)]
            dp, ds = m["psnr_db"] - p2, m["ssim"] - s2
            fora = abs(dp) > 0.5 or abs(ds) > 0.02
            alertas += fora
            linhas.append({"spp": spp, "filtro": filtro,
                           "psnr_chk3": round(m["psnr_db"], 3), "psnr_chk2": round(p2, 3), "dif_psnr": round(dp, 3),
                           "ssim_chk3": round(m["ssim"], 4), "ssim_chk2": round(s2, 4), "dif_ssim": round(ds, 4),
                           "fora_da_tolerancia": fora})
            print(f"{spp:>2} SPP {filtro:<10} PSNR {m['psnr_db']:6.2f} (CHK2 {p2:6.2f}, {dp:+.2f})  "
                  f"SSIM {m['ssim']:.3f} (CHK2 {s2:.3f}, {ds:+.3f}){'  <-- FORA' if fora else ''}")

    with open(os.path.join(RESULTADOS, "sanidade.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print(f"\ncondições fora da tolerância (0,5 dB / 0,02 SSIM): {alertas} de {len(linhas)}")


if __name__ == "__main__":
    main()
