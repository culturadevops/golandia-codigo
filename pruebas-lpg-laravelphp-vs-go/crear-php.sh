#!/bin/bash
# crear-php.sh — golandia 1090. Corre DENTRO de gl-lpg-constructor-php:1 (PHP 8.6.0 + Composer + Node 24), en la red
# gl-lpg con Postgres 18.7 (gl-lpg-pg, base tienda_php). Crea la app con Composer, le escribe la app (app-php.sh), cuenta
# líneas, migra y lista rutas. Al final copia la app (sin vendor ni node_modules) a /salida/app-php.
set -u
contar() {  # líneas no vacías y sin comentarios, por archivo y en total
	awk 'FNR==1{if(f)printf "%5d  %s\n", n, f; f=FILENAME; n=0} !/^[[:space:]]*$/ && !/^[[:space:]]*(\/\/|\/\*|\*)/ {n++; t++} END{printf "%5d  %s\n%5d  TOTAL\n", n, f, t}' "$@"
}
mkdir -p /w && cd /w
echo "### P1 · Versiones (PHP)"
echo '$ php -v | head -1 && composer --version && node --version'
php -v | head -1; composer --version 2>/dev/null; node --version
echo "\$ php -m | grep -E '^(Zend OPcache|pdo_pgsql)$'"
php -m | grep -i -E '^(Zend OPcache|pdo_pgsql)$'

echo
echo "### P2 · Crear la app"
echo '$ time composer create-project laravel/laravel tienda "^13"'
{ time -p composer create-project --no-interaction --prefer-dist laravel/laravel tienda "^13" ; } > /tmp/new.log 2>&1
grep -E "^real|Installing laravel/laravel|Application key set" /tmp/new.log
cd /w/tienda
echo '$ php artisan --version'
php artisan --version
echo '$ composer show | wc -l                   # paquetes en vendor/'
composer show 2>/dev/null | wc -l
echo '$ composer require laravel/octane          # para el modo Octane'
composer require --no-interaction laravel/octane 2>&1 | grep -E "laravel/octane \(|Using version" | head -2
composer show laravel/octane 2>/dev/null | grep -E "^versions"
echo '$ find . -name "*.php" -not -path "./vendor/*" | wc -l   # archivos del esqueleto'
find . -name "*.php" -not -path "./vendor/*" -not -path "./node_modules/*" | wc -l
echo '$ php artisan list --raw | wc -l                          # comandos de artisan'
php artisan list --raw | wc -l
echo '$ php artisan list --raw | grep -c "^make:"               # generadores'
php artisan list --raw | grep -c "^make:"

echo
echo "### P3 · La app con los generadores de artisan"
echo '$ bash app-php.sh   # install:api, make:model -m ×2, make:job, make:request, make:controller'
bash /src/app-php.sh 2>&1
echo '$ ls app/Models app/Jobs app/Http/Requests app/Http/Controllers database/migrations'
ls app/Models app/Jobs app/Http/Requests app/Http/Controllers database/migrations | sed 's/^[0-9_]*_create_/…_create_/'

echo
echo "### P4 · Cuánto código escribí (líneas no vacías, sin comentarios)"
echo '$ contar (PHP)'
contar database/migrations/*_create_productos_table.php database/migrations/*_create_avisos_table.php app/Models/Producto.php app/Models/Aviso.php app/Jobs/AvisarStockBajo.php app/Http/Requests/GuardarProducto.php app/Http/Controllers/ProductoController.php routes/api.php | sed -E 's/[0-9]{4}_[0-9]{2}_[0-9]{2}_[0-9]{6}_//'

echo
echo "### P5 · Migrar en Postgres"
sed -i 's/^# *DB_/DB_/; s/^DB_CONNECTION=.*/DB_CONNECTION=pgsql/; s/^DB_HOST=.*/DB_HOST=gl-lpg-pg/; s/^DB_PORT=.*/DB_PORT=5432/; s/^DB_DATABASE=.*/DB_DATABASE=tienda_php/; s/^DB_USERNAME=.*/DB_USERNAME=app/; s/^DB_PASSWORD=.*/DB_PASSWORD=app/' .env
echo '$ time php artisan migrate --force'
{ time -p php artisan migrate --force ; } 2>&1 | grep -v "^\s*$" | grep -v "^user\|^sys"
echo "\$ psql tienda_php -c '\d productos'"
psql -X postgres://app:app@gl-lpg-pg/tienda_php -c '\d productos'
echo '$ php artisan route:list --path=api'
php artisan route:list --path=api 2>&1 | grep -v "^\s*$"

rm -rf /salida/app-php && mkdir -p /salida/app-php
tar --exclude=./vendor --exclude=./node_modules --exclude=./.git --exclude=./public/build --exclude=./database/database.sqlite -cf - . | tar -xf - -C /salida/app-php
echo
echo "(app copiada a recursos/pruebas-lpg-laravelphp-vs-go/app-php para las imágenes)"
