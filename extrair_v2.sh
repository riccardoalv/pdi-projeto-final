#!/usr/bin/env bash
# Extracao completa (todas as bases + degradacoes), em blocos paralelos.
set -eu; cd "$(dirname "$0")"; T=$(mktemp -d); C=resultados/csv2; rm -rf $C; mkdir -p $C $T/o
find "$PWD/dados" -name '*.png' | sort -R --random-source=<(yes) > $T/todas
# subconjunto para degradacoes: 120 imagens por gerador e 200 por base real
for d in dados/sbp_* dados/real_raise dados/real_div2k dados/real_clic; do n=120; [[ $d == *real_* ]] && n=200; grep "/$(basename $d)/" $T/todas | sort | awk 'NR%2==1' | head -$n; done > $T/sub
corta() { split -l 60 -d -a 4 "$1" "$T/$2."; }
corta $T/todas limpo; for c in q95 q90 q85 q75 q50 d75 g75 r75; do corta $T/sub $c; done
export T
ls $T/*.[0-9]* | sort -R | OMP_NUM_THREADS=1 xargs -P "$(nproc)" -I{} bash -c 'b=$(basename {}); octave --no-gui -q --eval "warning(\"off\",\"all\"); pkg load image; addpath(\"src\"); extrair_lista(\"{}\",\"$T/o/$b.csv\",\"${b%%.*}\")" 2>/dev/null || echo FALHA $b'
for c in limpo q95 q90 q85 q75 q50 d75 g75 r75; do cat $T/o/$c.*.csv > $C/$c.csv; done; wc -l $C/*.csv; echo FIM
