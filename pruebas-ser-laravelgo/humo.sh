#!/bin/bash
# humo.sh — prueba de humo de los 4 servidores (no mide nada). Desde Git Bash.
set -u
docker rm -f gl-ser-lg-pg gl-ser-lg-h >/dev/null 2>&1
docker network inspect gl-ser-lg >/dev/null 2>&1 || docker network create --subnet 10.90.23.0/24 gl-ser-lg >/dev/null
docker run -d --name gl-ser-lg-pg --network gl-ser-lg -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=tareas postgres:18.6 >/dev/null
until docker exec gl-ser-lg-pg pg_isready -U app -d tareas >/dev/null 2>&1; do sleep 0.5; done; sleep 3
docker run --rm --name gl-ser-lg-migrar --network gl-ser-lg gl-ser-lg-laravelgo:1 /srv/app migrate --force 2>&1 | tail -2
docker exec gl-ser-lg-pg psql -U app -d tareas -tAc "insert into tareas (titulo, estado, created_at, updated_at) select 'tarea ' || g, 'pendiente', now(), now() from generate_series(1, 100) g"
for s in laravelgo; do
  docker run -d --name gl-ser-lg-laravelgo --network gl-ser-lg --cpuset-cpus 0-1 --memory 1g gl-ser-lg-$s:1 >/dev/null
  ok=no; for i in $(seq 1 100); do if docker run --rm --name gl-ser-lg-hc --network gl-ser-lg curlimages/curl:8.17.0 -fs -o /dev/null http://gl-ser-lg-laravelgo:8000/up 2>/dev/null; then ok=yes; break; fi; sleep 0.5; done
  echo "== $s up=$ok"
  docker run --rm --name gl-ser-lg-hc --network gl-ser-lg curlimages/curl:8.17.0 -s -w ' [%{http_code}]\n' http://gl-ser-lg-laravelgo:8000/api/hola http://gl-ser-lg-laravelgo:8000/api/tareas/42 http://gl-ser-lg-laravelgo:8000/api/tareas/999
  [ $ok = no ] && docker logs --tail 8 gl-ser-lg-laravelgo 2>&1
  docker rm -f gl-ser-lg-laravelgo >/dev/null
done
docker rm -f gl-ser-lg-pg >/dev/null; docker network rm gl-ser-lg >/dev/null
