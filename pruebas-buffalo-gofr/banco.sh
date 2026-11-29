#!/bin/bash
# Banco del vídeo «El Rails de Go: Buffalo contra GoFr (y Goravel)» — golandia, 2026-11-28.
# Corre DENTRO de golang:1.27 (--cpus 4 --memory 2g) compartiendo la red de un Postgres 18.6 (contenedor gl-gst-pg).
# La misma tarea en los cuatro: tabla productos (nombre, precio), POST que crea y GET que lista por precio de mayor a menor.
# Todo lo que sale en el vídeo se copia de SALIDA-corrida-N.md, que es la salida literal de esto.
set -u
export GOFLAGS=-mod=mod
HERR=/go/bin

preparar() {
  go install github.com/gobuffalo/cli/cmd/buffalo@v0.18.14 >/dev/null 2>&1 || { echo "FALLO instalar buffalo"; exit 1; }
  go install github.com/gobuffalo/pop/v6/soda@v6.4.1 >/dev/null 2>&1 || { echo "FALLO instalar soda"; exit 1; }
  go install gofr.dev/cli/gofr@latest >/dev/null 2>&1 || { echo "FALLO instalar gofr cli"; exit 1; }
  go install github.com/rakyll/hey@v0.1.4 >/dev/null 2>&1 || { echo "FALLO instalar hey"; exit 1; }
}

# medir NOMBRE BINARIO  — arranca, 3 POST, GET, comprueba el orden, memoria y carga
medir() {
  local n=$1 bin=$2
  "$bin" > /tmp/$n.log 2>&1 &
  local PID=$!
  for i in $(seq 1 200); do curl -s -o /dev/null http://127.0.0.1:3000/productos && break; sleep 0.1; done
  for p in "Teclado:450" "Monitor:3200" "Mouse:180"; do
    echo "\$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"${p%%:*}\",\"precio\":${p##*:}}'"
    curl -s -X POST http://127.0.0.1:3000/productos -H 'Content-Type: application/json' -d "{\"nombre\":\"${p%%:*}\",\"precio\":${p##*:}}"; echo
  done
  echo "\$ curl -s localhost:3000/productos"
  local R; R=$(curl -s http://127.0.0.1:3000/productos); echo "$R"
  local ORDEN; ORDEN=$(echo "$R" | grep -o '"nombre":"[A-Za-z]*"' | cut -d'"' -f4 | tr '\n' ' ')
  echo "ORDEN $n: $ORDEN"
  if [ "$ORDEN" != "Monitor Teclado Mouse " ]; then echo "⛔ $n NO llegó al mismo estado"; kill $PID; exit 1; fi
  sleep 1
  echo "MEMORIA $n en reposo: $(grep VmRSS /proc/$PID/status)"
  if [ "$n" = gofr ]; then
    echo "\$ curl -s localhost:3000/.well-known/health"; curl -s http://127.0.0.1:3000/.well-known/health | head -c 400; echo
    echo "\$ curl -s localhost:2121/metrics | grep -c '^app_'   # métricas propias de GoFr"; curl -s http://127.0.0.1:2121/metrics | grep -c '^app_'
  fi
  if [ -z "${SINCARGA:-}" ]; then
  echo "\$ hey -z 10s -c 32 http://127.0.0.1:3000/productos"
  $HERR/hey -z 10s -c 32 http://127.0.0.1:3000/productos > /tmp/hey-$n.txt 2>&1
  grep -E "Requests/sec|99% in|Status code distribution" -A0 /tmp/hey-$n.txt
  grep -E "^\s+\[[0-9]+\]" /tmp/hey-$n.txt
  fi
  echo "MEMORIA $n tras la carga: $(grep VmHWM /proc/$PID/status) $(grep VmRSS /proc/$PID/status)"
  kill $PID; wait $PID 2>/dev/null
  echo "LOG $n (líneas que escribió el servidor): $(wc -l < /tmp/$n.log)"
}

compilar() {  # compilar NOMBRE PAQUETE
  go clean -cache
  echo "\$ go clean -cache && time go build -o /tmp/$1 $2"
  local T0 T1; T0=$(date +%s.%N); go build -o /tmp/$1 $2 || { echo "FALLO compilar $1"; exit 1; }; T1=$(date +%s.%N)
  echo "COMPILAR $1: $(awk -v a=$T0 -v b=$T1 'BEGIN{printf "%.2f", b-a}') s"
  echo "BINARIO $1: $(stat -c %s /tmp/$1) bytes"
}

preparar
go version
echo "límite del contenedor: $(cat /sys/fs/cgroup/cpu.max) (cuota/periodo = 4 CPU)"

echo
echo "### 1 · Buffalo: buffalo new + generate resource"
rm -rf /w && mkdir -p /w && cd /w
echo "\$ buffalo version"; buffalo version 2>&1 | sed 's/.*msg=//'
echo "\$ buffalo new tienda --api --db-type postgres --skip-docker --vcs none"
buffalo new tienda --api --db-type postgres --skip-docker --vcs none > /tmp/new.log 2>&1 || { echo FALLO; tail /tmp/new.log; exit 1; }
tail -1 /tmp/new.log | sed 's/.*\] //'
cd tienda
echo "archivos .go del esqueleto: $(find . -name '*.go' | wc -l)"
echo "\$ buffalo generate resource productos nombre precio:int"
find . -type f | sort > /tmp/antes.txt
buffalo generate resource productos nombre precio:int > /tmp/gen.log 2>&1 || { echo FALLO; tail /tmp/gen.log; exit 1; }
find . -type f | sort > /tmp/despues.txt
echo "archivos nuevos:"; comm -13 /tmp/antes.txt /tmp/despues.txt
echo "archivos .go tras generar: $(find . -name '*.go' | wc -l)"
echo "\$ wc -l actions/productos.go   # el controlador que escribió el generador"
wc -l actions/productos.go
echo "\$ grep -n '^func' actions/productos.go"
grep -n '^func' actions/productos.go
echo "\$ cat migrations/*_create_productos.up.fizz"
cat migrations/*_create_productos.up.fizz; echo
# lo único que toco: el orden y la base de datos
cp database.yml /tmp/database.yml.orig
sed -i 's/q := tx.PaginateFromParams(c.Params())/q := tx.PaginateFromParams(c.Params()).Order("precio desc")/' actions/productos.go
cat > database.yml <<'Y'
development:
  dialect: postgres
  database: buffalo
  user: tienda
  password: tienda
  host: 127.0.0.1
  pool: 5
Y
echo "\$ grep pool database.yml   # el pool que deja el generador"; grep pool /tmp/database.yml.orig
echo "\$ grep -n 'Order' actions/productos.go   # la única línea de Go que cambié"
grep -n 'Order' actions/productos.go
echo "\$ buffalo routes"; buffalo routes 2>&1 | head -2
echo "\$ go build ./... ; echo \$?"; go build ./... 2>&1 | head -2; echo "${PIPESTATUS[0]}"
echo "\$ go doc github.com/gobuffalo/buffalo Grifts"; go doc github.com/gobuffalo/buffalo Grifts 2>&1 | head -1
echo "\$ soda migrate"
soda migrate 2>&1 | grep -v pg_dump | sed 's/^\[POP\] [0-9/: ]*//'
echo "módulos en el árbol: $(go list -m all | wc -l)"
compilar buffalo ./cmd/app
medir buffalo /tmp/buffalo

echo
echo "### 2 · GoFr: gofr init + migrate create"
mkdir -p /w/gofr-init && cd /w/gofr-init
echo "\$ gofr version"; gofr version 2>&1
echo "\$ gofr init -name=tienda"
gofr init -name=tienda 2>&1 | tail -1
echo "\$ cat go.mod   # lo que deja gofr init"
cat go.mod
echo "\$ find . -type f"
find . -type f | sort
echo "\$ gofr migrate create -name=create_productos"
gofr migrate create -name=create_productos 2>&1 | tail -1
find . -type f | sort
# el proyecto de verdad: el mismo esqueleto con lo que escribí a mano (gofr-app/)
cp -r /t/gofr-app /w/gofr && cd /w/gofr
echo "\$ go get gofr.dev@v1.63.1   # la versión actual; init dejó la v1.17.0"
go get gofr.dev@v1.63.1 >/dev/null 2>&1 && go mod tidy >/dev/null 2>&1 && grep 'gofr.dev ' go.mod
echo "\$ wc -l main.go migrations/*_createProductos.go   # lo que escribí yo"
wc -l main.go migrations/*_createProductos.go
echo "módulos en el árbol: $(go list -m all | wc -l)"
compilar gofr .
medir gofr /tmp/gofr
echo "\$ head -c 300 /tmp/gofr.log   # lo primero que dice al arrancar"
grep -o '"message":"[^"]*"' /tmp/gofr.log | head -8

echo
echo "### 3 · Goravel v1.18.0 (el esqueleto del vídeo anterior)"
cp -r /g /w/goravel && cd /w/goravel && rm -rf .git .agents
cp .env.example .env
sed -i 's/^DB_HOST=.*/DB_HOST=127.0.0.1/; s/^DB_PORT=.*/DB_PORT=5432/; s/^DB_DATABASE=.*/DB_DATABASE=goravel/; s/^DB_USERNAME=.*/DB_USERNAME=tienda/; s/^DB_PASSWORD=.*/DB_PASSWORD=tienda/' .env
go run . artisan key:generate >/dev/null 2>&1
go run . artisan make:controller ProductoController >/dev/null 2>&1
go run . artisan make:model Producto >/dev/null 2>&1
go run . artisan make:migration create_productos_table >/dev/null 2>&1
MIG=$(ls database/migrations/*_create_productos_table.go)
sed -i 's/table.ID()/table.ID()\n\t\t\ttable.String("nombre")\n\t\t\ttable.Integer("precio")/' "$MIG"
cp /t/goravel-codigo/producto.go app/models/producto.go
cp /t/goravel-codigo/producto_controller.go app/http/controllers/producto_controller.go
sed -i 's#facades.Route().Get("/users", userController.Index)#facades.Route().Get("/users", userController.Index)\n\n\tproductos := controllers.NewProductoController()\n\tfacades.Route().Get("/productos", productos.Index)\n\tfacades.Route().Post("/productos", productos.Store)#' routes/web.go
go run . artisan migrate 2>&1 | tail -3
echo "\$ wc -l app/models/producto.go app/http/controllers/producto_controller.go   # lo que escribí yo (+2 líneas en la migración y 3 en routes/web.go)"
wc -l app/models/producto.go app/http/controllers/producto_controller.go
echo "\$ grep -n 'max_idle_conns\|max_open_conns' config/database.go"; grep -n '"max_idle_conns"\|"max_open_conns"' config/database.go
echo "módulos en el árbol: $(go list -m all | wc -l)"
compilar goravel .
medir goravel /tmp/goravel

echo
echo "### 4 · Sin framework: net/http + pgx"
cp -r /t/nethttp-app /w/nethttp && cd /w/nethttp
go mod init sinframework >/dev/null 2>&1; go get github.com/jackc/pgx/v5@v5.7.6 >/dev/null 2>&1; go mod tidy >/dev/null 2>&1
echo "\$ wc -l main.go"; wc -l main.go
echo "módulos en el árbol: $(go list -m all | wc -l)"
compilar nethttp .
medir nethttp /tmp/nethttp
echo
echo "### 5 · ¿Es el framework o el pool? Lo mismo con 10 conexiones ociosas (database/sql deja 2 por defecto)"
cd /w/gofr && sed -i 's/^DB_NAME=gofr$/DB_NAME=gofr2/' configs/.env && echo "DB_MAX_IDLE_CONNECTION=10" >> configs/.env
echo "\$ tail -2 configs/.env"; tail -2 configs/.env
medir gofr10 /tmp/gofr
cd /w/nethttp && sed -i 's#/nethttp")#/nethttp2")#; s#^\t\tpanic(err)\n\t}#&#' main.go
sed -i 's#^\tdb.Exec(#\tdb.SetMaxIdleConns(10)\n\tdb.Exec(#' main.go
echo "\$ grep -n 'SetMaxIdleConns\|nethttp2' main.go"; grep -n 'SetMaxIdleConns\|nethttp2' main.go
go build -o /tmp/nethttp10 . || { echo "FALLO compilar nethttp10"; exit 1; }
medir nethttp10 /tmp/nethttp10
echo
echo "### 6 · Y con el tope de conexiones abiertas igual al de ociosas (10 y 10), como hace Buffalo con pool: 5"
cd /w/gofr && sed -i 's/^DB_NAME=gofr2$/DB_NAME=gofr3/' configs/.env && echo "DB_MAX_OPEN_CONNECTION=10" >> configs/.env
echo "\$ tail -3 configs/.env"; tail -3 configs/.env
medir gofr1010 /tmp/gofr
cd /w/nethttp && sed -i 's#/nethttp2")#/nethttp3")#' main.go
sed -i 's#^\tdb.SetMaxIdleConns(10)#\tdb.SetMaxIdleConns(10)\n\tdb.SetMaxOpenConns(10)#' main.go
echo "\$ grep -n 'SetMax\|nethttp3' main.go"; grep -n 'SetMax\|nethttp3' main.go
go build -o /tmp/nethttp1010 . || { echo "FALLO compilar nethttp1010"; exit 1; }
medir nethttp1010 /tmp/nethttp1010
echo
echo "FIN"
