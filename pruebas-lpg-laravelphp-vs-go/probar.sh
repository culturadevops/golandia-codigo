#!/bin/bash
# probar.sh — golandia 1090. Las tres imágenes de producción (gl-lpg-fpm, gl-lpg-octane, gl-lpg-go) contra el mismo
# Postgres 18.7, cada una en su base, migrada por su propia app y sembrada con los mismos 10.000 productos; las mismas
# peticiones a las tres y la cola. → SALIDA-probar.md.  Desde Git Bash: MSYS_NO_PATHCONV=1 bash probar.sh
set -u
cd "$(dirname "$0")"
C="docker run --rm --network gl-lpg curlimages/curl:8.17.0 -s"
SEMILLA="insert into productos (nombre, sku, stock, precio, created_at, updated_at) select 'Producto ' || g, 'SKU-' || lpad(g::text, 6, '0'), 3, 24.00, '2026-12-06 12:00:00', '2026-12-06 12:00:00' from generate_series(1, 10000) g"
docker rm -f gl-lpg-pg gl-lpg-fpm gl-lpg-octane gl-lpg-go >/dev/null 2>&1
docker network inspect gl-lpg >/dev/null 2>&1 || docker network create --subnet 10.231.80.0/24 gl-lpg >/dev/null
docker run -d --rm --name gl-lpg-pg --network gl-lpg -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=tienda_fpm postgres:18.7 >/dev/null
until docker exec gl-lpg-pg pg_isready -U app -d tienda_fpm >/dev/null 2>&1; do sleep 0.5; done; sleep 2
for db in tienda_oct tienda_go; do docker exec gl-lpg-pg psql -U app -d tienda_fpm -qc "create database $db"; done
{
echo "# SALIDA — las tres imágenes, las mismas peticiones (golandia 1090)"
echo
echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal de probar.sh. PHP-FPM y Octane en :8000 de gl-lpg-fpm y gl-lpg-octane; Laravel Go en :8000 de gl-lpg-go."
echo
echo '```'
echo '$ docker run gl-lpg-fpm:1 php -v | head -1; php artisan --version'
docker run --rm gl-lpg-fpm:1 sh -c 'php -v | head -1; php artisan --version; php -i | grep -E "^opcache.jit =>|^opcache.enable =>"'
echo '$ docker run gl-lpg-octane:1 frankenphp -v; php artisan --version'
docker run --rm gl-lpg-octane:1 sh -c 'frankenphp -v; php artisan --version; composer show laravel/octane 2>/dev/null | grep ^versions || grep -A2 "\"name\": \"laravel/octane\"" vendor/composer/installed.json | grep version'
echo '$ docker run gl-lpg-go:1 cat /srv/version.txt   # go version -m app, leído en la compilación'
docker run --rm gl-lpg-go:1 cat /srv/version.txt
for m in fpm:tienda_fpm octane:tienda_oct go:tienda_go; do
  s=${m%%:*}; db=${m##*:}
  if [ $s = go ]; then cmd="/srv/app migrate --force"; else cmd="php artisan migrate --force"; fi
  echo "\$ docker run gl-lpg-$s:1 $cmd     # base $db"
  docker run --rm --network gl-lpg gl-lpg-$s:1 $cmd 2>&1 | grep -v "^\s*$" | sed -E 's/[0-9.]+ms DONE/DONE/' | tail -3
  docker exec gl-lpg-pg psql -U app -d $db -qc "$SEMILLA"
done
echo '(10.000 productos iguales en las tres bases, con la misma fecha)'
for s in fpm octane go; do docker run -d --rm --name gl-lpg-$s --network gl-lpg gl-lpg-$s:1 >/dev/null; done
for s in fpm octane go; do for i in $(seq 1 200); do $C -o /dev/null -f http://gl-lpg-$s:8000/up && break; sleep 0.2; done; done
for s in fpm octane go; do
  echo "--- $s"
  echo "\$ curl -s gl-lpg-$s:8000/api/hola"
  $C http://gl-lpg-$s:8000/api/hola; echo
  echo "\$ curl -s gl-lpg-$s:8000/api/productos/42"
  $C http://gl-lpg-$s:8000/api/productos/42; echo
  echo "\$ curl -s -X POST gl-lpg-$s:8000/api/productos -d '{\"nombre\":\"Webcam\",\"sku\":\"web-001\",\"stock\":5,\"precio\":\"24.00\"}'"
  $C -w " [%{http_code}]\n" -X POST http://gl-lpg-$s:8000/api/productos -H 'Content-Type: application/json' -H 'Accept: application/json' -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
  echo "\$ curl -s -X POST gl-lpg-$s:8000/api/productos -d '{\"nombre\":\"\",\"sku\":\"sku-000001\",\"precio\":\"-1\"}'"
  $C -w " [%{http_code}]\n" -X POST http://gl-lpg-$s:8000/api/productos -H 'Content-Type: application/json' -H 'Accept: application/json' -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
  echo "\$ curl -s -X POST gl-lpg-$s:8000/api/productos/42/avisar"
  $C -w " [%{http_code}]\n" -X POST -H 'Accept: application/json' http://gl-lpg-$s:8000/api/productos/42/avisar
  echo "\$ curl -s gl-lpg-$s:8000/api/productos/99999"
  $C -w " [%{http_code}]\n" -H 'Accept: application/json' http://gl-lpg-$s:8000/api/productos/99999
done
echo '--- la cola: el trabajo queda en la tabla jobs de cada base'
for db in tienda_fpm tienda_go; do
  echo "\$ psql $db -Atc 'select payload from jobs'"
  docker exec gl-lpg-pg psql -U app -d $db -Atc 'select payload from jobs' | cut -c1-400
done
echo '$ php artisan queue:work --stop-when-empty            # PHP'
docker run --rm --network gl-lpg gl-lpg-fpm:1 php artisan queue:work --stop-when-empty 2>&1 | grep -v "^\s*$" | sed -E 's/[0-9.]+ms DONE/… DONE/'
echo '$ /srv/app queue:work --stop-when-empty              # Go'
docker run --rm --network gl-lpg gl-lpg-go:1 /srv/app queue:work --stop-when-empty 2>&1 | grep -v "^\s*$"
for db in tienda_fpm tienda_go; do
  echo "\$ psql $db -Atc 'select producto_id, mensaje from avisos'"
  docker exec gl-lpg-pg psql -U app -d $db -Atc 'select producto_id, mensaje from avisos'
done
echo '```'
} > SALIDA-probar.md 2>&1
docker rm -f gl-lpg-pg gl-lpg-fpm gl-lpg-octane gl-lpg-go >/dev/null 2>&1
echo "hecho: $(wc -l < SALIDA-probar.md) líneas"
