#!/bin/bash
# extras.sh — golandia, «Laravel Go». Comandos de consola de cada uno y cómo se arranca cada pieza en producción.
# Desde Git Bash: bash recursos/pruebas-ser-laravelgo/extras.sh → SALIDA-extras.md (salida literal)
cd "$(dirname "$0")"
{
echo "# SALIDA — extras: comandos de consola (golandia, Laravel Go)"
echo
echo "> Corrida del $(date '+%Y-%m-%d %H:%M'). Salida literal; imágenes gl-ser-lg-laravelgo:1 y gl-ser-lg-php:1 de pruebas_ser_lg.py."
echo
echo '```'
echo '$ ./app list | grep -c "^  [a-z]"          # Laravel Go v0.1.2 (no tiene list --raw)'
docker run --rm --name gl-ser-lg-extra --entrypoint sh gl-ser-lg-laravelgo:1 -c 'cd /srv && ./app list | grep -c "^  [a-z]"'
echo '$ ./app list | grep "^  make:"'
docker run --rm --name gl-ser-lg-extra --entrypoint sh gl-ser-lg-laravelgo:1 -c 'cd /srv && ./app list | grep "^  make:"'
echo '$ php artisan list --raw | wc -l    # Laravel 13 + Octane'
docker run --rm --name gl-ser-lg-extra --entrypoint sh gl-ser-lg-php:1 -c 'php artisan list --raw | wc -l'
echo '$ php artisan list --raw | grep -c "^make:"'
docker run --rm --name gl-ser-lg-extra --entrypoint sh gl-ser-lg-php:1 -c 'php artisan list --raw | grep -c "^make:"'
echo '$ ./app queue:work --help | head -12'
docker run --rm --name gl-ser-lg-extra --entrypoint sh gl-ser-lg-laravelgo:1 -c 'cd /srv && ./app queue:work --help 2>&1 | head -12'
echo '```'
echo '$ python derivados.py 2 3'
PYTHONUTF8=1 python derivados.py 2 3
} > SALIDA-extras.md 2>&1
cat SALIDA-extras.md
