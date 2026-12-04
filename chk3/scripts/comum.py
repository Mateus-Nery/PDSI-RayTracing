"""CHK3 · Funções compartilhadas.

Filtros, métricas e cronometragem vêm SEM alteração de
chk2/scripts/02_filtros_e_metricas.py (o código do CHK2 é a fonte da verdade).
Os parâmetros dos filtros vêm de chk2/resultados/parametros_congelados.json
e não são recalibrados.
"""
import importlib.util
import json
import os

import cv2
import numpy as np

RAIZ_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHK2 = os.path.join(RAIZ_REPO, "chk2")
CHK3 = os.path.join(RAIZ_REPO, "chk3")
RENDERS = os.path.join(CHK3, "renders")
FILTRADOS = os.path.join(RENDERS, "filtrados")
RESULTADOS = os.path.join(CHK3, "resultados")
FIGURAS = os.path.join(CHK3, "figuras")
for _p in (FILTRADOS, RESULTADOS, FIGURAS):
    os.makedirs(_p, exist_ok=True)

_spec = importlib.util.spec_from_file_location(
    "chk2_filtros", os.path.join(CHK2, "scripts", "02_filtros_e_metricas.py"))
chk2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(chk2)

aplicar = chk2.aplicar
metricas = chk2.metricas
cronometrar = chk2.cronometrar
ssim = chk2.ssim
salvar = chk2.salvar
REGIOES = chk2.REGIOES
FILTROS = chk2.FILTROS
SPP_TESTE = chk2.SPP_TESTE

with open(os.path.join(CHK2, "resultados", "parametros_congelados.json"), encoding="utf-8") as _f:
    CONGELADOS = {k: v["parametros"] for k, v in json.load(_f)["filtros"].items()}
CONGELADOS["sem_filtro"] = {}

# Conferência explícita dos valores congelados pedidos nas instruções do CHK3.
assert CONGELADOS["gaussiano"] == {"sigma": 0.75}, CONGELADOS
assert CONGELADOS["mediana"] == {"janela": 3}, CONGELADOS
assert CONGELADOS["bilateral"] == {"sigma_espacial": 3.0, "sigma_cor": 0.3}, CONGELADOS


def ler(caminho):
    """Mesmo procedimento de leitura do CHK2 (OpenCV, 16 bits -> [0, 1])."""
    if not os.path.isabs(caminho):
        caminho = os.path.join(RENDERS, caminho)
    img = cv2.imread(caminho, cv2.IMREAD_UNCHANGED)
    assert img is not None, caminho
    assert img.dtype == np.uint16, f"{caminho}: esperado PNG de 16 bits, veio {img.dtype}"
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 65535.0
