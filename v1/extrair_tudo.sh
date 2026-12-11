#!/usr/bin/env bash
# Extrai os descritores de todas as bases em paralelo: ./extrair_tudo.sh <dir_dados>
set -euo pipefail
cd "$(dirname "$0")"
D=$(realpath "${1:-dados}"); C=resultados/csv; mkdir -p "$C"
roda() { octave --no-gui --quiet --eval "pkg load image; warning('off','all'); addpath('src'); $1" 2>/dev/null; }
export -f roda
{
  for d in "$D"/*/; do
    c=$(basename "$d")
    for q in 0 95 85 75 50; do
      [[ $c == real_kodak || $c == real_div2k ]] && [[ $q != 0 && $q != 75 ]] && continue
      echo "extrair_diretorio('$d','$C/${c}_q$q.csv',$q)"
    done
    [[ $c == real_kodak || $c == real_div2k ]] && continue
    for k in 2 4 5; do echo "extrair_diretorio('$d','$C/${c}_k$k.csv',0,'k',$k)"; done
    for r in 1 2 5; do echo "extrair_diretorio('$d','$C/${c}_r$r.csv',0,'raio',$r)"; done
  done
} | OMP_NUM_THREADS=1 xargs -d '\n' -P "$(nproc)" -I{} bash -c 'roda "$1"' _ {}
