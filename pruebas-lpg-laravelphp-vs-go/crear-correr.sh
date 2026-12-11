#!/bin/bash
# crear-correr.sh — golandia 1090. Levanta Postgres 18.7 (bases tienda_php y tienda_go) en la red gl-lpg y corre
# crear-php.sh y crear-go.sh en sus constructores (--cpus 4). → SALIDA-crear.md.  Desde Git Bash: MSYS_NO_PATHCONV=1 bash crear-correr.sh
set -u
cd "$(dirname "$0")"
D=$(pwd -W 2>/dev/null || pwd)
docker rm -f gl-lpg-crear gl-lpg-pg >/dev/null 2>&1
docker network inspect gl-lpg >/dev/null 2>&1 || docker network create --subnet 10.231.80.0/24 gl-lpg >/dev/null
docker run -d --rm --name gl-lpg-pg --network gl-lpg -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=tienda_php postgres:18.7 >/dev/null
until docker exec gl-lpg-pg pg_isready -U app -d tienda_php >/dev/null 2>&1; do sleep 0.5; done
sleep 2
docker exec gl-lpg-pg psql -U app -d tienda_php -qc "create database tienda_go"
{
  echo "# SALIDA — Laravel PHP contra Laravel Go: crear, escribir la misma app y migrar (golandia 1090)"
  echo
  echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal de crear-php.sh (gl-lpg-constructor-php:1: PHP 8.6.0 + Composer 2.11.3 + Node 24) y crear-go.sh (gl-lpg-constructor-go:1: Go 1.27.5 + Node 24 + CLI de Laravel), --cpus 4, con Postgres 18.7."
  echo
  echo '```'
  docker run --rm --name gl-lpg-crear --network gl-lpg --cpus 4 -v "$D:/src:ro" -v "$D:/salida" \
    -v gl-lpg-composer:/root/.composer/cache gl-lpg-constructor-php:1 bash /src/crear-php.sh 2>&1 | sed -E 's/(APP_KEY=|base64:)[A-Za-z0-9+\/=:]{20,}/\1(oculta)/g'
  echo
  docker run --rm --name gl-lpg-crear --network gl-lpg --cpus 4 -v "$D:/src:ro" -v "$D:/salida" \
    -v gl-lpg-go-mod:/go/pkg/mod gl-lpg-constructor-go:1 bash /src/crear-go.sh 2>&1 | sed -E 's/(APP_KEY=|base64:)[A-Za-z0-9+\/=:]{20,}/\1(oculta)/g'
  echo '```'
} > SALIDA-crear.md
docker rm -f gl-lpg-pg >/dev/null
echo "hecho: $(wc -l < SALIDA-crear.md) líneas"
