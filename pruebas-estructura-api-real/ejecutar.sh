#!/bin/bash
# bash ejecutar.sh  (desde Git Bash) → SALIDA.md
cd "$(dirname "$0")" || exit 1
export MSYS_NO_PATHCONV=1
python generar.py >/dev/null || exit 1
AQUI=$(cygpath -w "$PWD")
{
  echo "# SALIDA — Golang project structure: la misma API por capas y por funcionalidad (golandia)"
  echo
  echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal de correr.sh dentro de golang:1.27."
  echo
  echo '```'
  timeout 900 docker run --rm --name gl-gst-estructura --ulimit core=1 -v "$AQUI:/t:ro" golang:1.27 bash /t/correr.sh 2>&1
  echo '```'
} > SALIDA.md
wc -l SALIDA.md
