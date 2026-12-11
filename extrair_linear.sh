#!/usr/bin/env bash
# Extrai o detector linear (Mandelli et al.) para todas as bases e degradacoes.
set -eu; cd "$(dirname "$0")"; W=$(mktemp -d); export W; mkdir -p "$W/o" resultados/v2/linear
find "$PWD/dados" -name '*.png' | sort > $W/todas
for d in dados/sbp_* dados/real_raise dados/real_div2k dados/real_clic; do n=120; [[ $d == *real_* ]] && n=200; grep -F "/$(basename $d)/" $W/todas | sort | awk 'NR%2==1' | head -$n; done > $W/sub
split -l 100 -d -a 4 $W/todas $W/limpo.; for c in q95 q90 q85 q75 q50 d75 g75 r75; do split -l 100 -d -a 4 $W/sub $W/$c.; done
ls $W/*.[0-9]* | OMP_NUM_THREADS=1 xargs -P 16 -I{} bash -c 'b=$(basename {}); octave --no-gui -q --eval "warning(\"off\",\"all\"); pkg load image; addpath(\"src\"); extrair_linear(\"{}\",\"$W/o/$b\",\"${b%%.*}\")" 2>/dev/null || echo FALHA $b'
for c in limpo q95 q90 q85 q75 q50 d75 g75 r75; do cat $W/o/$c.* > resultados/v2/linear/$c.csv; done; wc -l resultados/v2/linear/*.csv
