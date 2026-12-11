#!/bin/bash
# comandos.sh — golandia 1090. Cuenta comandos y generadores (make:) en las imágenes medidas. → SALIDA-comandos.md
# Desde Git Bash: MSYS_NO_PATHCONV=1 bash comandos.sh
cd "$(dirname "$0")"
{
echo "# SALIDA — comandos y generadores (golandia 1090), $(date '+%Y-%m-%d %H:%M')"
echo; echo '```'
echo '$ docker run gl-lpg-fpm:1 php artisan list --raw | wc -l              # comandos de artisan (PHP)'
docker run --rm gl-lpg-fpm:1 sh -c 'php artisan list --raw | wc -l'
echo '$ docker run gl-lpg-fpm:1 php artisan list --raw | grep -c "^make:"   # generadores (PHP)'
docker run --rm gl-lpg-fpm:1 sh -c 'php artisan list --raw | grep -c "^make:"'
echo '$ docker run gl-lpg-go:1 /srv/app list | grep -c "^  [a-z]"           # comandos (Go)'
docker run --rm gl-lpg-go:1 sh -c '/srv/app list 2>&1 | grep -c "^  [a-z]"'
echo '$ docker run gl-lpg-go:1 /srv/app list | grep "make:"                # generadores (Go)'
docker run --rm gl-lpg-go:1 sh -c '/srv/app list 2>&1 | grep "make:"'
echo '```'
} > SALIDA-comandos.md
cat SALIDA-comandos.md
