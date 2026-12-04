"""CHK3 · Imagens do formulário da turma e gabarito.

Uma imagem por pergunta (1, 4, 16 e 64 SPP, seed 0):
  - topo: referência (4096 SPP, seed 1), rotulada "Referência";
  - grade 2x2 com A, B, C, D = sem filtro, gaussiano, mediana e bilateral, em ordem
    embaralhada diferente em cada pergunta (semente registrada no gabarito);
  - cada painel mostra a imagem inteira em 960x540 (sem redimensionar: reduzir já
    suavizaria o ruído) e, abaixo, o mesmo recorte ampliado 4x por vizinho mais próximo.
Nenhum nome de filtro, SPP ou métrica aparece na imagem. Saída em PNG (sem JPEG).

Saídas: chk3/forms/pergunta_<n>.png e chk3/forms/gabarito.csv (NÃO vai no formulário).
"""
import csv
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from comum import CHK3, CONGELADOS, FILTRADOS, aplicar, ler, salvar

FORMS = os.path.join(CHK3, "forms")
os.makedirs(FORMS, exist_ok=True)

SEMENTE = 20261203                 # semente do embaralhamento das letras
PERGUNTAS = [1, 4, 16, 64]         # pergunta n -> SPP
FILTROS = ["sem_filtro", "gaussiano", "mediana", "bilateral"]
LETRAS = "ABCD"

# Recorte (y0, y1, x0, x1) em 960x540, idêntico nas quatro perguntas.
# Proporção 16:9 para que, ampliado 4x, tenha a largura da imagem inteira.
RECORTE = tuple(int(v) for v in os.environ.get("RECORTE", "370,505,245,485").split(","))
ZOOM = 4

W, H = 960, 540
MARGEM, ROTULO_H, VAO = 24, 84, 36
FUNDO = (255, 255, 255)
TEXTO = (20, 20, 20)
MOLDURA = (0, 0, 0)


def para_8bits(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def painel(img):
    """Imagem inteira (960x540) + recorte ampliado (vizinho mais próximo), empilhados."""
    y0, y1, x0, x1 = RECORTE
    inteira = para_8bits(img)
    recorte = inteira[y0:y1, x0:x1]
    recorte = np.repeat(np.repeat(recorte, ZOOM, axis=0), ZOOM, axis=1)
    assert recorte.shape[1] == W, f"recorte ampliado deve ter {W} px de largura, tem {recorte.shape[1]}"
    gap = np.full((12, W, 3), 255, np.uint8)
    return np.concatenate([inteira, gap, recorte], axis=0)


def fonte(tam):
    for nome in ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(nome, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def compor(ref_painel, paineis_por_letra):
    ph, pw = ref_painel.shape[:2]
    largura = 2 * pw + VAO + 2 * MARGEM
    altura = MARGEM + ROTULO_H + ph + VAO + 2 * (ROTULO_H + ph) + VAO + MARGEM
    tela = Image.new("RGB", (largura, altura), FUNDO)
    d = ImageDraw.Draw(tela)
    f = fonte(64)

    def colar(arr, x, y, rotulo):
        d.text((x + pw // 2, y + ROTULO_H // 2), rotulo, font=f, fill=TEXTO, anchor="mm")
        tela.paste(Image.fromarray(arr), (x, y + ROTULO_H))
        d.rectangle([x - 2, y + ROTULO_H - 2, x + pw + 1, y + ROTULO_H + ph + 1], outline=MOLDURA, width=2)

    colar(ref_painel, (largura - pw) // 2, MARGEM, "Referência")
    y = MARGEM + ROTULO_H + ph + VAO
    for i, letra in enumerate(LETRAS):
        lin, col = divmod(i, 2)
        colar(paineis_por_letra[letra], MARGEM + col * (pw + VAO), y + lin * (ROTULO_H + ph), letra)
    return tela


def main():
    ref = ler("ref_4096spp_s1.png")
    ref_p = painel(ref)
    rng = random.Random(SEMENTE)
    vistas = set()
    gabarito = []
    for n, spp in enumerate(PERGUNTAS, start=1):
        img = ler(f"teste_{spp:04d}spp_s0.png")
        saidas = {}
        for filtro in FILTROS:
            out = aplicar(filtro, img, CONGELADOS[filtro])
            if filtro != "sem_filtro":
                salvar(out, os.path.join(FILTRADOS, f"teste_{spp:04d}spp_s0_{filtro}.png"))
            saidas[filtro] = out
        # ordem diferente em cada pergunta
        while True:
            ordem = FILTROS[:]
            rng.shuffle(ordem)
            if tuple(ordem) not in vistas:
                vistas.add(tuple(ordem))
                break
        por_letra = {}
        for letra, filtro in zip(LETRAS, ordem):
            por_letra[letra] = painel(saidas[filtro])
            gabarito.append({"pergunta": n, "spp": spp, "seed_render": 0, "letra": letra,
                             "filtro": filtro, "semente_embaralhamento": SEMENTE,
                             "recorte_y0_y1_x0_x1": "-".join(map(str, RECORTE)), "zoom": ZOOM})
        caminho = os.path.join(FORMS, f"pergunta_{n}.png")
        compor(ref_p, por_letra).save(caminho, optimize=True)
        print(f"pergunta {n} ({spp} SPP): " + ", ".join(f"{l}={f}" for l, f in zip(LETRAS, ordem)) + f" -> {caminho}")

    with open(os.path.join(FORMS, "gabarito.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(gabarito[0]))
        w.writeheader()
        w.writerows(gabarito)


if __name__ == "__main__":
    main()
