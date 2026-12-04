#!/usr/bin/env bash
# CHK3 · Refaz tudo do zero: renders, filtros, métricas, tempos e figuras.
#
# Uso (Git Bash ou WSL, a partir da raiz do repositório):
#     bash chk3/scripts/refaz_tudo.sh            # todas as etapas
#     bash chk3/scripts/refaz_tudo.sh metricas   # a partir de uma etapa
#     bash chk3/scripts/refaz_tudo.sh seeds cena2 # de uma etapa até outra
#
# Variáveis: BLENDER (caminho do executável) e PY (Python do ambiente .venv).
# Etapas, em ordem: base, seeds, ajuste, cena2, tempos, tempo_igual, margem, metricas, formulario, figuras.
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$RAIZ"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
PY="${PY:-.venv/Scripts/python.exe}"
[ -x "$PY" ] || PY=".venv/bin/python"
export PYTHONIOENCODING=utf-8
LOGS=chk3/resultados
INICIO="${1:-base}"
FIM="${2:-figuras}"

ETAPAS=(base seeds ajuste cena2 tempos tempo_igual margem metricas formulario figuras)
rodar=0

render() {  # render <rotulo> <trabalhos> [args extras]
  local rotulo="$1" trabalhos="$2"; shift 2
  "$BLENDER" -b --factory-startup -P chk3/scripts/01_renders.py -- \
    --trabalhos "$trabalhos" --repeticoes "${REP:-3}" --rotulo "$rotulo" "$@" > "$LOGS/log_render_$rotulo.txt" 2>&1
  grep -q "\[render\] concluído" "$LOGS/log_render_$rotulo.txt" || { echo "falhou: render $rotulo"; exit 1; }
  echo "ok: render $rotulo"
}

lista() {  # lista <prefixo> <seeds...> -> trabalhos de 1, 4, 16, 64 e 256 SPP
  local pre="$1"; shift
  local out=""
  for s in "$@"; do
    for n in 1 4 16 64; do out+="${pre}teste_$(printf %04d $n)spp_s$s:$n:$s,"; done
    out+="${pre}extra_0256spp_s$s:256:$s,"
  done
  echo "${out%,}"
}

for etapa in "${ETAPAS[@]}"; do
  [ "$etapa" = "$INICIO" ] && rodar=1
  [ $rodar = 1 ] || continue
  case $etapa in
    base)         # cena 1: seed 0 (avaliada) e referência (seed 1)
      render base "$(lista "" 0),ref_4096spp_s1:4096:1" ;;
    seeds)        # cena 1: repetições (seeds 3 a 6)
      render seeds "$(lista "" 3 4 5 6)" ;;
    ajuste)       # pontos para t(N) = a + b·N, numa mesma sessão, uma vez por cena
      T=""; T2=""
      for n in 1 2 4 8 16 32 64 128 256 512 1024; do
        T+="ajuste_$(printf %04d $n)spp_s0:$n:0,"; T2+="cena2_ajuste_$(printf %04d $n)spp_s0:$n:0,"
      done
      render ajuste "${T%,}" --repetir-ate 1024
      render ajuste_cena2 "${T2%,}" --repetir-ate 1024 --cena 2 ;;
    cena2)        # segunda cena: seeds 0 e 3 a 6, referência própria (seed 1)
      render cena2 "$(lista cena2_ 0 3 4 5 6),cena2_ref_4096spp_s1:4096:1" --cena 2 ;;
    tempos)       # tempos dos filtros, ajuste t(N) e plano do tempo igual
      "$PY" chk3/scripts/04_tempos.py ;;
    tempo_igual)  # renders "N + extras" sem filtro e de novo N, na mesma sessão, por cena
      render tempo_igual "$(cat chk3/resultados/tempo_igual_trabalhos.txt)"
      render tempo_igual_cena2 "$(cat chk3/resultados/tempo_igual_cena2_trabalhos.txt)" --cena 2 ;;
    margem)       # "N + extras + k" sem filtro (k = diferença de tempo medida, em amostras); só a imagem importa
      "$PY" chk3/scripts/04_tempos.py margem
      REP=1 render margem "$(cat chk3/resultados/margem_trabalhos.txt)"
      REP=1 render margem_cena2 "$(cat chk3/resultados/margem_cena2_trabalhos.txt)" --cena 2 ;;
    metricas)
      "$PY" chk3/scripts/02_sanidade.py
      "$PY" chk3/scripts/05_metricas.py ;;
    formulario)   # imagens e gabarito; os votos só existem depois que a turma responde
      "$PY" chk3/scripts/03_formulario.py
      if [ -f chk3/forms/respostas.csv ]; then "$PY" chk3/scripts/08_votos.py; fi ;;
    figuras)
      "$PY" chk3/scripts/06_figuras.py
      "$PY" chk3/scripts/07_figuras_slides.py ;;
  esac
  [ "$etapa" = "$FIM" ] && break
done
echo "pronto"
