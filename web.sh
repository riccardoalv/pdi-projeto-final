#!/usr/bin/env bash
# Abre a pagina de teste. Uso: ./web.sh
cd "$(dirname "$0")"
if command -v python3 >/dev/null; then exec python3 web/servidor.py; fi
exec nix shell nixpkgs#python3 -c python3 web/servidor.py
