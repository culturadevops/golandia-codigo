#!/bin/bash
# crear-go.sh — golandia 1090. Corre DENTRO de gl-lpg-constructor-go:1 (Go + Node 24 + CLI de Laravel), en la red gl-lpg con
# Postgres 18.7 (gl-lpg-pg, base tienda_go). Crea la app con el CLI oficial, le escribe la MISMA app (app-go.sh, la de golandia
# 1087), cuenta líneas, migra, lista rutas y compila. Al final copia la app (sin node_modules) a /salida/app-go.
set -u
contar() {
	awk 'FNR==1{if(f)printf "%5d  %s\n", n, f; f=FILENAME; n=0} !/^[[:space:]]*$/ && !/^[[:space:]]*(\/\/|\/\*|\*)/ {n++; t++} END{printf "%5d  %s\n%5d  TOTAL\n", n, f, t}' "$@"
}
mkdir -p /w && cd /w
echo "### G1 · Versiones (Go)"
echo '$ laravel --version && go version && node --version'
laravel --version && go version && node --version

echo
echo "### G2 · Crear la app"
echo '$ time laravel new tienda --go'
{ time -p laravel new tienda --go </dev/null ; } > /tmp/new.log 2>&1
grep -v "^\s*$" /tmp/new.log | grep -E "downloaded|installed|compiled|ready|^real|rror"
cd /w/tienda
echo '$ grep go.laravel.com go.mod'
grep go.laravel.com go.mod
echo '$ go list -m all | wc -l                            # módulos en el árbol'
go list -m all | wc -l
echo '$ find . -name "*.go" -not -path "./node_modules/*" | wc -l   # archivos del esqueleto'
find . -name "*.go" -not -path "./node_modules/*" | wc -l
echo '$ laravel list | grep -c "^  [a-z]"   # comandos'
laravel list 2>&1 | grep -c "^  [a-z]"
echo '$ laravel list | grep "make:"'
laravel list 2>&1 | grep "^  make:"

echo
echo "### G3 · La misma app"
echo '$ bash app-go.sh   # make:migration ×2, make:job y los archivos de la app'
bash /src/app-go.sh 2>&1

echo
echo "### G4 · Cuánto código escribí (líneas no vacías, sin comentarios)"
echo '$ contar (Go)'
contar database/migrations/*_create_productos_table.go database/migrations/*_create_avisos_table.go models/producto.go models/aviso.go jobs/avisar_stock_bajo.go handlers/productos/productos.go routes/api.go | sed -E 's/[0-9]{4}_[0-9]{2}_[0-9]{2}_[0-9]{6}_//'

echo
echo "### G5 · Migrar en Postgres"
sed -i "s#^DATABASE_URL=.*#DATABASE_URL=postgres://app:app@gl-lpg-pg/tienda_go#" .env
echo '$ time laravel migrate'
{ time -p laravel migrate ; } 2>&1 | grep -v "^\s*$" | grep -v "^user\|^sys"
echo "\$ psql tienda_go -c '\d productos'"
psql -X postgres://app:app@gl-lpg-pg/tienda_go -c '\d productos'
echo '$ laravel route:list --path=api'
laravel route:list --path=api 2>&1 | grep -v "^\s*$"
echo '$ time go build -o app .'
{ time -p go build -o app . ; } 2>&1 | grep -E "^real|error"
echo '$ ls -l app'
ls -l app | awk '{print $5, "bytes", $9}'
rm -f app

rm -rf /salida/app-go && mkdir -p /salida/app-go
tar --exclude=./node_modules --exclude=./.git --exclude=./public/build -cf - . | tar -xf - -C /salida/app-go
echo
echo "(app copiada a recursos/pruebas-lpg-laravelphp-vs-go/app-go para las imágenes)"
