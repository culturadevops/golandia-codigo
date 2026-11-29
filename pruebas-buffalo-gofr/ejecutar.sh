#!/bin/bash
# ejecutar.sh N [prueba] — corre banco.sh en golang:1.27 junto a Postgres 18.6 y deja SALIDA-corrida-N.md.
# Desde Git Bash. Con «prueba» no hay carga (hey) ni candado: solo comprueba que todo funciona.
cd "$(dirname "$0")" || exit 1
export MSYS_NO_PATHCONV=1
N=${1:-1}; MODO=${2:-}
AQUI=$(cygpath -w "$PWD"); GRV=$(cygpath -w "$PWD/../pruebas-goravel/esqueleto")
docker rm -f gl-gst-pg >/dev/null 2>&1
docker run -d --rm --name gl-gst-pg --cpus 2 --memory 1g --ulimit core=1 -e POSTGRES_USER=tienda -e POSTGRES_PASSWORD=tienda -e POSTGRES_DB=tienda postgres:18.6-alpine >/dev/null
until docker exec gl-gst-pg pg_isready -U tienda >/dev/null 2>&1; do sleep 1; done; sleep 3
for d in buffalo gofr goravel nethttp gofr2 nethttp2 gofr3 nethttp3; do docker exec gl-gst-pg psql -U tienda -d tienda -qc "create database $d"; done
ENVS=""; [ "$MODO" = "prueba" ] && ENVS="-e SINCARGA=1"
OUT=SALIDA-corrida-$N.md; [ "$MODO" = "prueba" ] && OUT=_prueba.md
{
  echo "# SALIDA — Buffalo contra GoFr (y Goravel), corrida $N (golandia)"
  echo
  echo "> $(date '+%Y-%m-%d %H:%M'). Salida literal de banco.sh dentro de golang:1.27 (--cpus 4 --memory 2g), con Postgres 18.6-alpine (--cpus 2 --memory 1g) en la misma red. hey corre DENTRO del mismo contenedor que el servidor."
  echo
  echo '```'
  timeout 2400 docker run --rm --name gl-gst-banco --cpus 4 --memory 2g --ulimit core=1 --network container:gl-gst-pg $ENVS \
    -v "$AQUI:/t:ro" -v "$GRV:/g:ro" -v gl-gst-gomod:/go/pkg/mod golang:1.27 bash /t/banco.sh 2>&1 | sed 's/\x1b\[[0-9;]*m//g'
  echo
  echo "### 7 · Sesiones que abrió Postgres en cada base durante toda la corrida (pg_stat_database.sessions)"
  echo '$ psql -c "select datname, sessions from pg_stat_database where datname in (...) order by sessions desc"'
  docker exec gl-gst-pg psql -U tienda -d tienda -c "select datname, sessions from pg_stat_database where datname in ('buffalo','gofr','goravel','nethttp','gofr2','nethttp2','gofr3','nethttp3') order by sessions desc"
  echo '```'
} > $OUT
docker rm -f gl-gst-pg >/dev/null 2>&1
tail -5 $OUT
