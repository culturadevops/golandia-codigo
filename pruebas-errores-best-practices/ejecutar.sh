#!/bin/bash
# bash ejecutar.sh (Git Bash) → SALIDA.md
cd "$(dirname "$0")" || exit 1
export MSYS_NO_PATHCONV=1
AQUI=$(cygpath -w "$PWD")
{ echo "# SALIDA — Golang error handling: best practices (golandia)"; echo; echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal de correr.sh dentro de golang:1.27."; echo; echo '```'
  timeout 600 docker run --rm --name gl-gst-errores --ulimit core=1 -v "$AQUI:/t:ro" golang:1.27 bash /t/correr.sh 2>&1; echo '```'; } > SALIDA.md
