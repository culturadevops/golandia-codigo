#!/bin/bash
# crear-correr.sh — levanta Postgres 18 en la red gl-ser-lg y corre crear.sh en el constructor. → SALIDA-crear.md
# Desde Git Bash: MSYS_NO_PATHCONV=1 bash recursos/pruebas-ser-laravelgo/crear-correr.sh
set -u
cd "$(dirname "$0")"
D=$(pwd -W 2>/dev/null || pwd)
docker rm -f gl-ser-lg-crear gl-ser-lg-pg >/dev/null 2>&1
docker network inspect gl-ser-lg >/dev/null 2>&1 || docker network create --subnet 10.90.23.0/24 gl-ser-lg >/dev/null
docker run -d --name gl-ser-lg-pg --network gl-ser-lg -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=tareas postgres:18.6 >/dev/null
until docker exec gl-ser-lg-pg pg_isready -U app -d tareas >/dev/null 2>&1; do sleep 0.5; done
sleep 2
{
  echo "# SALIDA — Laravel Go: crear, migrar, compilar y probar (golandia)"
  echo
  echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal de crear.sh dentro de gl-ser-lg-constructor:1 (golang:1.27 + Node 24 + Git), con Postgres 18.6."
  echo
  echo '```'
  docker run --rm --name gl-ser-lg-crear --network gl-ser-lg --cpus 4 -v "$D/crear.sh:/crear.sh:ro" -v "$D:/salida" \
    gl-ser-lg-constructor:1 bash -c 'mkdir -p /w && bash /crear.sh' 2>&1 | sed -E 's/(APP_KEY|base64:)[A-Za-z0-9+\/=:]{20,}/\1(oculta)/g'
  echo '```'
} > SALIDA-crear.md
docker rm -f gl-ser-lg-pg >/dev/null
echo "hecho: $(wc -l < SALIDA-crear.md) líneas"
