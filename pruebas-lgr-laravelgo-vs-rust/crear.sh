#!/bin/bash
# crear.sh — golandia 1087, «Laravel Go vs Laravel Rust». Corre DENTRO de gl-lgr-constructor:1, en la red gl-lgr junto a un
# Postgres 18.7 (gl-lgr-pg, bases tienda_go y tienda_rs). Crea las dos apps con el CLI oficial, les escribe la MISMA app
# (app-go.sh / app-rust.sh), las migra, compila y prueba con las mismas peticiones. Todo lo que sale en el vídeo se copia de
# SALIDA-crear.md, que es la salida literal de esto. Al final copia las dos apps (sin node_modules ni target) a /salida.
set -u
cd /w
contar() {  # líneas no vacías y sin comentarios de línea, por archivo y en total
	awk 'FNR==1{if(f)printf "%5d  %s\n", n, f; f=FILENAME; n=0} !/^[[:space:]]*$/ && !/^[[:space:]]*\/\// {n++; t++} END{printf "%5d  %s\n%5d  TOTAL\n", n, f, t}' "$@"
}

echo "### 1 · Versiones"
echo '$ laravel --version && go version && rustc --version && node --version'
laravel --version && go version && rustc --version && node --version
echo "\$ psql -Atc 'show server_version'"
psql -X postgres://app:app@gl-lgr-pg/tienda_go -Atc 'show server_version'

echo
echo "### 2 · Crear las dos apps con el mismo CLI"
mkdir -p /w/go /w/rust
cd /w/go
echo '$ time laravel new tienda --go'
{ time -p laravel new tienda --go </dev/null ; } > /tmp/new.log 2>&1
grep -v "^\s*$" /tmp/new.log | grep -E "downloaded|installed|compiled|ready|^real"
cd /w/rust
echo '$ time laravel new tienda --rust'
{ time -p laravel new tienda --rust </dev/null ; } > /tmp/new.log 2>&1
grep -v "^\s*$" /tmp/new.log | grep -E "downloaded|installed|compiled|ready|^real"
cd /w/go/tienda
echo '$ grep go.laravel.com go.mod                       # Go'
grep go.laravel.com go.mod
echo '$ go list -m all | wc -l                            # módulos en el árbol'
go list -m all | wc -l
cd /w/rust/tienda
echo "\$ grep -A1 'name = \"laravel-rust\"' Cargo.lock     # Rust"
grep -A1 'name = "laravel-rust"' Cargo.lock
echo "\$ grep -c '^name = ' Cargo.lock                    # crates en el árbol"
grep -c '^name = ' Cargo.lock
echo '$ find . -name "*.go" -not -path "./node_modules/*" | wc -l   # archivos del esqueleto, Go'
(cd /w/go/tienda && find . -name "*.go" -not -path "./node_modules/*" | wc -l)
echo '$ find . -name "*.rs" -not -path "./target/*" | wc -l         # archivos del esqueleto, Rust'
find . -name "*.rs" -not -path "./target/*" | wc -l

echo
echo "### 3 · La misma app en los dos: generadores"
cd /w/go/tienda
echo '$ laravel list | grep "make:"        # Go'
laravel list 2>&1 | grep "^  make:"
echo '$ laravel list | grep -c "^  [a-z]"  # comandos, Go'
laravel list 2>&1 | grep -c "^  [a-z]"
cd /w/rust/tienda
echo '$ laravel list | grep "make:"        # Rust'
laravel list 2>&1 | grep "^  make:"
echo '$ laravel list | grep -c "^  [a-z]"  # comandos, Rust'
laravel list 2>&1 | grep -c "^  [a-z]"
cd /w/go/tienda
echo '$ bash app-go.sh     # make:migration ×2, make:job y los archivos de la app'
bash /src/app-go.sh 2>&1
cd /w/rust/tienda
echo '$ bash app-rust.sh   # make:migration ×2; el job y el modelo, a mano'
bash /src/app-rust.sh 2>&1

echo
echo "### 4 · Cuánto código escribí (líneas no vacías, sin comentarios)"
cd /w/go/tienda
echo '$ contar (Go)'
contar database/migrations/*_create_productos_table.go database/migrations/*_create_avisos_table.go models/producto.go models/aviso.go jobs/avisar_stock_bajo.go handlers/productos/productos.go routes/api.go | sed -E 's/[0-9]{4}_[0-9]{2}_[0-9]{2}_[0-9]{6}_//'
cd /w/rust/tienda
echo '$ contar (Rust)'
contar database/migrations/*_create_productos_table.rs database/migrations/*_create_avisos_table.rs src/models/producto.rs src/models/aviso.rs src/models/mod.rs src/jobs/avisar_stock_bajo.rs src/jobs/mod.rs src/http/handlers/productos.rs src/routes/api.rs | sed -E 's/[0-9]{4}_[0-9]{2}_[0-9]{2}_[0-9]{6}_//'
echo "(y en Rust, una línea más en src/lib.rs: pub mod jobs;)"

echo
echo "### 5 · Migrar, cada una en su base (mismo Postgres)"
cd /w/go/tienda
sed -i "s#^DATABASE_URL=.*#DATABASE_URL=postgres://app:app@gl-lgr-pg/tienda_go#" .env
echo '$ time laravel migrate           # Go'
{ time -p laravel migrate ; } 2>&1 | grep -v "^\s*$" | grep -v "^user\|^sys"
cd /w/rust/tienda
sed -i "s#^DATABASE_URL=.*#DATABASE_URL=postgres://app:app@gl-lgr-pg/tienda_rs#" .env
echo '$ time laravel migrate           # Rust (compila en modo dev y migra)'
{ time -p laravel migrate ; } 2>&1 | grep -v "^\s*$" | grep -v "^user\|^sys" | grep -v "Compiling\|Building"
for db in tienda_go tienda_rs; do
	echo "\$ psql $db -c '\d productos'"
	psql -X postgres://app:app@gl-lgr-pg/$db -c '\d productos'
done
echo '$ laravel route:list --path=api   # Go'
(cd /w/go/tienda && laravel route:list --path=api 2>&1 | grep -v "^\s*$")
echo '$ laravel route:list --path=api   # Rust'
laravel route:list --path=api 2>&1 | grep -v "^\s*$"

echo
echo "### 6 · Compilar para producción: un binario cada una"
cd /w/go/tienda
echo '$ time go build -o app .          # Go'
{ time -p go build -o app . ; } 2>&1 | grep -E "^real|error"
cd /w/rust/tienda
echo '$ time cargo build --release      # Rust'
{ time -p cargo build --release -q ; } 2>&1 | grep -E "^real|^error"
echo '$ ls -l app target/release/tienda'
ls -l /w/go/tienda/app /w/rust/tienda/target/release/tienda | awk '{print $5, "bytes", $9}' | sed 's#/w/go/tienda/#go:   #; s#/w/rust/tienda/target/release/#rust: #'

echo
echo "### 7 · Las mismas peticiones a las dos (Go en :8000, Rust en :8001)"
SEMILLA="insert into productos (nombre, sku, stock, precio, created_at, updated_at) select 'Producto ' || g, 'SKU-' || lpad(g::text, 6, '0'), 3, 24.00, '2026-12-06 12:00:00+00', '2026-12-06 12:00:00+00' from generate_series(1, 10000) g"
for db in tienda_go tienda_rs; do psql -X postgres://app:app@gl-lgr-pg/$db -qc "$SEMILLA"; done
echo '(10.000 productos iguales en las dos bases, con la misma fecha)'
(cd /w/go/tienda && SERVER_HOST=0.0.0.0 SERVER_PORT=8000 APP_ENV=production APP_DEBUG=false ./app > /tmp/go.log 2>&1 &)
(cd /w/rust/tienda && SERVER_HOST=0.0.0.0 SERVER_PORT=8001 APP_ENV=production APP_DEBUG=false ./target/release/tienda > /tmp/rs.log 2>&1 &)
for p in 8000 8001; do for i in $(seq 1 100); do curl -fs localhost:$p/up >/dev/null && break; sleep 0.1; done; done
for p in 8000 8001; do
	echo "--- :$p"
	echo "\$ curl -s localhost:$p/api/hola"
	curl -s localhost:$p/api/hola; echo
	echo "\$ curl -s localhost:$p/api/productos/42"
	curl -s localhost:$p/api/productos/42; echo
	echo "\$ curl -s -X POST localhost:$p/api/productos -d '{\"nombre\":\"Webcam\",\"sku\":\"web-001\",\"stock\":5,\"precio\":\"24.00\"}'"
	curl -s -w " [%{http_code}]\n" -X POST localhost:$p/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
	echo "\$ curl -s -X POST localhost:$p/api/productos -d '{\"nombre\":\"\",\"sku\":\"sku-000001\",\"precio\":\"-1\"}'"
	curl -s -w " [%{http_code}]\n" -X POST localhost:$p/api/productos -H 'Content-Type: application/json' -H 'Accept: application/json' -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
	echo "\$ curl -s -X POST localhost:$p/api/productos/42/avisar"
	curl -s -w " [%{http_code}]\n" -X POST localhost:$p/api/productos/42/avisar
	echo "\$ curl -s localhost:$p/api/productos/99999"
	curl -s -w " [%{http_code}]\n" localhost:$p/api/productos/99999
done
echo '--- la cola: el trabajo está en la tabla jobs de cada base'
for db in tienda_go tienda_rs; do
	echo "\$ psql $db -Atc 'select payload from jobs'"
	psql -X postgres://app:app@gl-lgr-pg/$db -Atc 'select payload from jobs'
done
echo '$ ./app queue:work --stop-when-empty                     # Go'
(cd /w/go/tienda && ./app queue:work --stop-when-empty 2>&1 | grep -v "^\s*$")
echo '$ ./target/release/tienda queue:work --stop-when-empty   # Rust'
(cd /w/rust/tienda && ./target/release/tienda queue:work --stop-when-empty 2>&1 | grep -v "^\s*$")
for db in tienda_go tienda_rs; do
	echo "\$ psql $db -Atc 'select producto_id, mensaje from avisos'"
	psql -X postgres://app:app@gl-lgr-pg/$db -Atc 'select producto_id, mensaje from avisos'
done
echo '$ curl -sI localhost:8000/api/hola   # cabeceras, Go'
curl -sI localhost:8000/api/hola | grep -v "^date\|^x-request-id\|^Date" | tr -d '\r' | grep -v "^$"
echo '$ curl -sI localhost:8001/api/hola   # cabeceras, Rust'
curl -sI localhost:8001/api/hola | grep -v "^date\|^x-request-id" | tr -d '\r' | grep -v "^$"
pkill -x app; pkill -x tienda

for l in go rust; do
	rm -rf /salida/app-$l && mkdir -p /salida/app-$l
	(cd /w/$l/tienda && tar --exclude=./node_modules --exclude=./target --exclude=./.git --exclude=./public/build --exclude=./app -cf - . | tar -xf - -C /salida/app-$l)
done
echo
echo "(apps copiadas a recursos/pruebas-lgr-laravelgo-vs-rust/app-go y app-rust para las imágenes)"
