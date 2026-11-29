#!/bin/bash
# ejecutar.sh — regenera SALIDA.md desde el anfitrión (Git Bash). Toma antes _logs/banco.lock.
set -e
cd "$(dirname "$0")"
docker build -t gl-cmp-banco:1 .
MSYS_NO_PATHCONV=1 timeout 900 docker run --rm --name gl-cmp-banco --ulimit core=1 --cpuset-cpus=2 \
  -v "$(pwd -W 2>/dev/null || pwd):/banco:ro" gl-cmp-banco:1 bash /banco/correr.sh
