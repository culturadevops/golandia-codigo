#!/bin/bash
# crear-correr.sh — levanta Postgres 18.7 (bases tienda_go y tienda_rs) en la red gl-lgr y corre crear.sh en el constructor
# (--cpus 4). → SALIDA-crear.md.  Desde Git Bash: MSYS_NO_PATHCONV=1 bash crear-correr.sh
set -u
cd "$(dirname "$0")"
D=$(pwd -W 2>/dev/null || pwd)
docker rm -f gl-lgr-crear gl-lgr-pg >/dev/null 2>&1
docker network inspect gl-lgr >/dev/null 2>&1 || docker network create --subnet 10.231.78.0/24 gl-lgr >/dev/null
docker run -d --rm --name gl-lgr-pg --network gl-lgr -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=tienda_go postgres:18.7 >/dev/null
until docker exec gl-lgr-pg pg_isready -U app -d tienda_go >/dev/null 2>&1; do sleep 0.5; done
sleep 2
docker exec gl-lgr-pg psql -U app -d tienda_go -qc "create database tienda_rs"
{
  echo "# SALIDA — Laravel Go vs Laravel Rust: crear, escribir la misma app, migrar, compilar y probar (golandia 1087)"
  echo
  echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal de crear.sh dentro de gl-lgr-constructor:1 (rust:1.100.1 + Go 1.27.4 + Node 24 + Git + CLI de Laravel), --cpus 4, con Postgres 18.7. La app la escriben app-go.sh y app-rust.sh."
  echo
  echo '```'
  docker run --rm --name gl-lgr-crear --network gl-lgr --cpus 4 -v "$D:/src:ro" -v "$D:/salida" \
    -v gl-lgr-cargo-registro:/usr/local/cargo/registry \
    gl-lgr-constructor:1 bash -c 'mkdir -p /w && bash /src/crear.sh' 2>&1 | sed -E 's/(APP_KEY=|base64:)[A-Za-z0-9+\/=:]{20,}/\1(oculta)/g'
  echo '```'
} > SALIDA-crear.md
docker rm -f gl-lgr-pg >/dev/null
echo "hecho: $(wc -l < SALIDA-crear.md) líneas"
