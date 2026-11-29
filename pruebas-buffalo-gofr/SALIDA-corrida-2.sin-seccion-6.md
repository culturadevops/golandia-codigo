# SALIDA — Buffalo contra GoFr (y Goravel), corrida 2 (golandia)

> 2026-11-28 13:02. Salida literal de banco.sh dentro de golang:1.27 (--cpus 4 --memory 2g), con Postgres 18.6-alpine (--cpus 2 --memory 1g) en la misma red. hey corre DENTRO del mismo contenedor que el servidor.

```
go version go1.27.4 linux/amd64
límite del contenedor: 400000 100000 (cuota/periodo = 4 CPU)

### 1 · Buffalo: buffalo new + generate resource
$ buffalo version
"Buffalo version is: v0.18.14"
$ buffalo new tienda --api --db-type postgres --skip-docker --vcs none
Please read the README.md file in your new application for next steps on running your application.
archivos .go del esqueleto: 11
$ buffalo generate resource productos nombre precio:int
archivos nuevos:
./actions/productos.go
./actions/productos_test.go
./migrations/20261128180324_create_productos.down.fizz
./migrations/20261128180324_create_productos.up.fizz
./models/producto.go
./models/producto_test.go
archivos .go tras generar: 15
$ wc -l actions/productos.go   # el controlador que escribió el generador
233 actions/productos.go
$ grep -n '^func' actions/productos.go
33:func (v ProductosResource) List(c buffalo.Context) error {
66:func (v ProductosResource) Show(c buffalo.Context) error {
94:func (v ProductosResource) Create(c buffalo.Context) error {
147:func (v ProductosResource) Update(c buffalo.Context) error {
203:func (v ProductosResource) Destroy(c buffalo.Context) error {
$ cat migrations/*_create_productos.up.fizz
create_table("productos") {
	t.Column("id", "uuid", {primary: true})
	t.Column("nombre", "string", {})
	t.Column("precio", "integer", {})
	t.Timestamps()
}
$ grep pool database.yml   # el pool que deja el generador
  pool: 5
$ grep -n 'Order' actions/productos.go   # la única línea de Go que cambié
44:	q := tx.PaginateFromParams(c.Params()).Order("precio desc")
$ buffalo routes
# tienda/grifts
grifts/init.go:10:10: undefined: buffalo.Grifts
$ go build ./... ; echo $?
# tienda/grifts
grifts/init.go:10:10: undefined: buffalo.Grifts
1
$ go doc github.com/gobuffalo/buffalo Grifts
doc: no symbol Grifts in package github.com/gobuffalo/buffalo
$ soda migrate
pop v6.1.1

info - > create_productos
info - Successfully applied 1 migrations.
info - 0.0154 seconds
módulos en el árbol: 129
$ go clean -cache && time go build -o /tmp/buffalo ./cmd/app
COMPILAR buffalo: 11.78 s
BINARIO buffalo: 27259551 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":"53273ec3-6508-47dc-a02c-c6cf1aed68a4","nombre":"Teclado","precio":450,"created_at":"2026-11-28T18:03:58.266094Z","updated_at":"2026-11-28T18:03:58.266094Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":"090cc54b-fe8d-4009-9930-f7c385d73504","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T18:03:58.271848Z","updated_at":"2026-11-28T18:03:58.271848Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":"d3267746-c197-4b29-9a4f-dc86790fcee5","nombre":"Mouse","precio":180,"created_at":"2026-11-28T18:03:58.277063Z","updated_at":"2026-11-28T18:03:58.277063Z"}

$ curl -s localhost:3000/productos
[{"id":"090cc54b-fe8d-4009-9930-f7c385d73504","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T18:03:58.271848Z","updated_at":"2026-11-28T18:03:58.271848Z"},{"id":"53273ec3-6508-47dc-a02c-c6cf1aed68a4","nombre":"Teclado","precio":450,"created_at":"2026-11-28T18:03:58.266094Z","updated_at":"2026-11-28T18:03:58.266094Z"},{"id":"d3267746-c197-4b29-9a4f-dc86790fcee5","nombre":"Mouse","precio":180,"created_at":"2026-11-28T18:03:58.277063Z","updated_at":"2026-11-28T18:03:58.277063Z"}]
ORDEN buffalo: Monitor Teclado Mouse 
MEMORIA buffalo en reposo: VmRSS:	   23944 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	12155.4830
--
  99% in 0.0101 secs
--
Status code distribution:
  [200]	121592 responses
MEMORIA buffalo tras la carga: VmHWM:	   29216 kB VmRSS:	   29216 kB
LOG buffalo (líneas que escribió el servidor): 607992

### 2 · GoFr: gofr init + migrate create
$ gofr version
v0.7.1
$ gofr init -name=tienda
Successfully initialized project tienda
$ cat go.mod   # lo que deja gofr init
module tienda

go 1.22.4

require gofr.dev v1.17.0
$ find . -type f
./go.mod
./main.go
$ gofr migrate create -name=create_productos
Successfully created migration createProductos
./go.mod
./main.go
./migrations/20261128180409_createProductos.go
./migrations/all.go
$ go get gofr.dev@v1.63.1   # la versión actual; init dejó la v1.17.0
require gofr.dev v1.63.1
$ wc -l main.go migrations/*_createProductos.go   # lo que escribí yo
  47 main.go
  17 migrations/20261128164429_createProductos.go
  64 total
módulos en el árbol: 255
$ go clean -cache && time go build -o /tmp/gofr .
COMPILAR gofr: 30.36 s
BINARIO gofr: 65097071 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"data":{"id":1,"nombre":"Teclado","precio":450}}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"data":{"id":2,"nombre":"Monitor","precio":3200}}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"data":{"id":3,"nombre":"Mouse","precio":180}}

$ curl -s localhost:3000/productos
{"data":[{"id":2,"nombre":"Monitor","precio":3200},{"id":1,"nombre":"Teclado","precio":450},{"id":3,"nombre":"Mouse","precio":180}]}
ORDEN gofr: Monitor Teclado Mouse 
MEMORIA gofr en reposo: VmRSS:	   39384 kB
$ curl -s localhost:3000/.well-known/health
{"data":{"name":"tienda","status":"UP"}}

$ curl -s localhost:2121/metrics | grep -c '^app_'   # métricas propias de GoFr
221
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	736.6725
--
  99% in 0.2005 secs
--
Status code distribution:
  [200]	7454 responses
MEMORIA gofr tras la carga: VmHWM:	   44220 kB VmRSS:	   44220 kB
LOG gofr (líneas que escribió el servidor): 7470
$ head -c 300 /tmp/gofr.log   # lo primero que dice al arrancar
"message":"Loaded config from file: ./configs/.env"
"message":"connected to 'tienda' user to 'gofr' database at '127.0.0.1:5432'"
"message":"running migration 20261128164429"
"message":"Migration 20261128164429 ran successfully"
"message":"Registered HTTP server on port: 3000"
"message":"GoFr records the number of active servers. Set GOFR_TELEMETRY=false in configs to disable it."
"message":"Starting metrics server on port: 2121"
"message":"Starting server on port: 3000"

### 3 · Goravel v1.18.0 (el esqueleto del vídeo anterior)
  INFO    Running: 20210101000002_create_jobs_table
  INFO    Running: 20261128180529_create_productos_table
 SUCCESS  Migration success
$ wc -l app/models/producto.go app/http/controllers/producto_controller.go   # lo que escribí yo (+2 líneas en la migración y 3 en routes/web.go)
  11 app/models/producto.go
  30 app/http/controllers/producto_controller.go
  41 total
$ grep -n 'max_idle_conns\|max_open_conns' config/database.go
40:			"max_idle_conns": 10,
48:			"max_open_conns": 100,
módulos en el árbol: 240
$ go clean -cache && time go build -o /tmp/goravel .
COMPILAR goravel: 39.53 s
BINARIO goravel: 87896144 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"created_at":"2026-11-28 18:06:10","updated_at":"2026-11-28 18:06:10","id":1,"nombre":"Teclado","precio":450}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"created_at":"2026-11-28 18:06:10","updated_at":"2026-11-28 18:06:10","id":2,"nombre":"Monitor","precio":3200}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"created_at":"2026-11-28 18:06:10","updated_at":"2026-11-28 18:06:10","id":3,"nombre":"Mouse","precio":180}
$ curl -s localhost:3000/productos
[{"created_at":"2026-11-28 18:06:11","updated_at":"2026-11-28 18:06:11","id":2,"nombre":"Monitor","precio":3200},{"created_at":"2026-11-28 18:06:11","updated_at":"2026-11-28 18:06:11","id":1,"nombre":"Teclado","precio":450},{"created_at":"2026-11-28 18:06:11","updated_at":"2026-11-28 18:06:11","id":3,"nombre":"Mouse","precio":180}]
ORDEN goravel: Monitor Teclado Mouse 
MEMORIA goravel en reposo: VmRSS:	   46936 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	2690.0033
--
  99% in 0.0937 secs
--
Status code distribution:
  [200]	26944 responses
MEMORIA goravel tras la carga: VmHWM:	   57676 kB VmRSS:	   56564 kB
LOG goravel (líneas que escribió el servidor): 26958

### 4 · Sin framework: net/http + pgx
$ wc -l main.go
52 main.go
módulos en el árbol: 20
$ go clean -cache && time go build -o /tmp/nethttp .
COMPILAR nethttp: 7.47 s
BINARIO nethttp: 15886717 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":1,"nombre":"Teclado","precio":450}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":2,"nombre":"Monitor","precio":3200}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":3,"nombre":"Mouse","precio":180}

$ curl -s localhost:3000/productos
[{"id":2,"nombre":"Monitor","precio":3200},{"id":1,"nombre":"Teclado","precio":450},{"id":3,"nombre":"Mouse","precio":180}]
ORDEN nethttp: Monitor Teclado Mouse 
MEMORIA nethttp en reposo: VmRSS:	   12060 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	675.9019
--
  99% in 0.2086 secs
--
Status code distribution:
  [200]	6887 responses
MEMORIA nethttp tras la carga: VmHWM:	   18756 kB VmRSS:	   18756 kB
LOG nethttp (líneas que escribió el servidor): 0

### 5 · ¿Es el framework o el pool? Lo mismo con 10 conexiones ociosas (database/sql deja 2 por defecto)
$ tail -2 configs/.env
DB_DIALECT=postgres
DB_MAX_IDLE_CONNECTION=10
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"data":{"id":1,"nombre":"Teclado","precio":450}}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"data":{"id":2,"nombre":"Monitor","precio":3200}}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"data":{"id":3,"nombre":"Mouse","precio":180}}

$ curl -s localhost:3000/productos
{"data":[{"id":2,"nombre":"Monitor","precio":3200},{"id":1,"nombre":"Teclado","precio":450},{"id":3,"nombre":"Mouse","precio":180}]}
ORDEN gofr10: Monitor Teclado Mouse 
MEMORIA gofr10 en reposo: VmRSS:	   39344 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	2526.2181
--
  99% in 0.0986 secs
--
Status code distribution:
  [200]	25393 responses
MEMORIA gofr10 tras la carga: VmHWM:	   45348 kB VmRSS:	   45348 kB
LOG gofr10 (líneas que escribió el servidor): 25408
$ grep -n 'SetMaxIdleConns\|nethttp2' main.go
18:	db, err := sql.Open("pgx", "postgres://tienda:tienda@127.0.0.1:5432/nethttp2")
22:	db.SetMaxIdleConns(10)
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":1,"nombre":"Teclado","precio":450}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":2,"nombre":"Monitor","precio":3200}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":3,"nombre":"Mouse","precio":180}

$ curl -s localhost:3000/productos
[{"id":2,"nombre":"Monitor","precio":3200},{"id":1,"nombre":"Teclado","precio":450},{"id":3,"nombre":"Mouse","precio":180}]
ORDEN nethttp10: Monitor Teclado Mouse 
MEMORIA nethttp10 en reposo: VmRSS:	   12084 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	2460.0667
--
  99% in 0.1047 secs
--
Status code distribution:
  [200]	24633 responses
MEMORIA nethttp10 tras la carga: VmHWM:	   19024 kB VmRSS:	   19024 kB
LOG nethttp10 (líneas que escribió el servidor): 0

FIN
```
