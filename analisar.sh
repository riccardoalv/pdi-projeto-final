#!/usr/bin/env bash
# Uso: ./analisar.sh imagem.png [outra.jpg ...]   (minimo 256x256)
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
for f in "$@"; do
  ARQ=$(realpath "$f") RAIZ=$aqui octave --no-gui -q --eval "warning('off','all'); addpath(fullfile(getenv('RAIZ'),'src')); analisar_imagem(getenv('ARQ'));" 2> >(grep -i error >&2)
done
