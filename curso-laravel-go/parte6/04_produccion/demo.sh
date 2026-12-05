#!/usr/bin/env bash
# Lección 6.4 · En producción: base nueva, APP_KEY nueva, migrate --force, servidor, worker y la trampa de APP_URL.
# Todo con contenedores gl-clg-*; gl-clg-app se borra al final, por su nombre.
source /src/comun.sh
sql 'create database produccion'
echo '$ export APP_KEY=$(./app key:generate --show)'
export APP_KEY=$(cd "$APP" && ./app key:generate --show)
export DATABASE_URL=postgres://postgres:postgres@gl-clg-pg/produccion
echo '$ export DATABASE_URL=postgres://postgres:postgres@gl-clg-pg/produccion'
x 'docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app migrate'
x 'docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app migrate --force'
x 'docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app db:seed productos --force'
x 'docker run -d --name gl-clg-app --network gl-clg -e APP_KEY -e DATABASE_URL -e APP_URL=http://gl-clg-app:8000 gl-clg-inventario:1 >/dev/null && echo arrancado'
for _ in $(seq 1 100); do curl -fs gl-clg-app:8000/up >/dev/null 2>&1 && break; sleep 0.1; done
x 'curl -s -o /dev/null -w "%{http_code}\n" gl-clg-app:8000/up'
x 'curl -s gl-clg-app:8000/api/productos/resumen; echo'
x 'curl -s -H "Host: otro-dominio.com" gl-clg-app:8000/api/productos/resumen | grep -o "<title>[^<]*</title>"'
x 'curl -s gl-clg-app:8000/api/productos/999; echo'
x 'docker exec gl-clg-app ./app migrate:status | tail -4'
x 'docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app queue:work --stop-when-empty'
x 'docker stats --no-stream --format "{{.Name}}  {{.MemUsage}}" gl-clg-app'
x 'docker rm -f gl-clg-app'
