# SALIDA — Buffalo contra GoFr (y Goravel), corrida 3 (golandia)

> 2026-11-28 13:08. Salida literal de banco.sh dentro de golang:1.27 (--cpus 4 --memory 2g), con Postgres 18.6-alpine (--cpus 2 --memory 1g) en la misma red. hey corre DENTRO del mismo contenedor que el servidor.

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
./migrations/20261128180911_create_productos.down.fizz
./migrations/20261128180911_create_productos.up.fizz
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
info - 0.0170 seconds
módulos en el árbol: 129
$ go clean -cache && time go build -o /tmp/buffalo ./cmd/app
COMPILAR buffalo: 11.60 s
BINARIO buffalo: 27259551 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":"0d82c5a8-e30a-4f53-ae20-09beef9606bd","nombre":"Teclado","precio":450,"created_at":"2026-11-28T18:09:44.434738Z","updated_at":"2026-11-28T18:09:44.434738Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":"eb0d5f6f-b806-4be4-afa6-1a905d262473","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T18:09:44.441313Z","updated_at":"2026-11-28T18:09:44.441313Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":"1dd8d759-8a7a-4503-9a95-acc516fc1cc2","nombre":"Mouse","precio":180,"created_at":"2026-11-28T18:09:44.446512Z","updated_at":"2026-11-28T18:09:44.446512Z"}

$ curl -s localhost:3000/productos
[{"id":"eb0d5f6f-b806-4be4-afa6-1a905d262473","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T18:09:44.441313Z","updated_at":"2026-11-28T18:09:44.441313Z"},{"id":"0d82c5a8-e30a-4f53-ae20-09beef9606bd","nombre":"Teclado","precio":450,"created_at":"2026-11-28T18:09:44.434738Z","updated_at":"2026-11-28T18:09:44.434738Z"},{"id":"1dd8d759-8a7a-4503-9a95-acc516fc1cc2","nombre":"Mouse","precio":180,"created_at":"2026-11-28T18:09:44.446512Z","updated_at":"2026-11-28T18:09:44.446512Z"}]
ORDEN buffalo: Monitor Teclado Mouse 
MEMORIA buffalo en reposo: VmRSS:	   23168 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	10831.4122
--
  99% in 0.0116 secs
--
Status code distribution:
  [200]	108345 responses
MEMORIA buffalo tras la carga: VmHWM:	   29588 kB VmRSS:	   29588 kB
LOG buffalo (líneas que escribió el servidor): 541757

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
./migrations/20261128180955_createProductos.go
./migrations/all.go
$ go get gofr.dev@v1.63.1   # la versión actual; init dejó la v1.17.0
require gofr.dev v1.63.1
$ wc -l main.go migrations/*_createProductos.go   # lo que escribí yo
  47 main.go
  17 migrations/20261128164429_createProductos.go
  64 total
módulos en el árbol: 255
$ go clean -cache && time go build -o /tmp/gofr .
COMPILAR gofr: 31.35 s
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
MEMORIA gofr en reposo: VmRSS:	   40760 kB
$ curl -s localhost:3000/.well-known/health
{"data":{"name":"tienda","status":"UP"}}

$ curl -s localhost:2121/metrics | grep -c '^app_'   # métricas propias de GoFr
221
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	828.3989
--
  99% in 0.1968 secs
--
Status code distribution:
  [200]	8420 responses
MEMORIA gofr tras la carga: VmHWM:	   46332 kB VmRSS:	   46332 kB
LOG gofr (líneas que escribió el servidor): 8436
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
  INFO    Running: 20261128181114_create_productos_table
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
COMPILAR goravel: 38.04 s
BINARIO goravel: 87896144 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"created_at":"2026-11-28 18:11:54","updated_at":"2026-11-28 18:11:54","id":1,"nombre":"Teclado","precio":450}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"created_at":"2026-11-28 18:11:54","updated_at":"2026-11-28 18:11:54","id":2,"nombre":"Monitor","precio":3200}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"created_at":"2026-11-28 18:11:54","updated_at":"2026-11-28 18:11:54","id":3,"nombre":"Mouse","precio":180}
$ curl -s localhost:3000/productos
[{"created_at":"2026-11-28 18:11:55","updated_at":"2026-11-28 18:11:55","id":2,"nombre":"Monitor","precio":3200},{"created_at":"2026-11-28 18:11:55","updated_at":"2026-11-28 18:11:55","id":1,"nombre":"Teclado","precio":450},{"created_at":"2026-11-28 18:11:55","updated_at":"2026-11-28 18:11:55","id":3,"nombre":"Mouse","precio":180}]
ORDEN goravel: Monitor Teclado Mouse 
MEMORIA goravel en reposo: VmRSS:	   48724 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	2851.6708
--
  99% in 0.0939 secs
--
Status code distribution:
  [200]	28585 responses
MEMORIA goravel tras la carga: VmHWM:	   62136 kB VmRSS:	   59632 kB
LOG goravel (líneas que escribió el servidor): 28599

### 4 · Sin framework: net/http + pgx
$ wc -l main.go
52 main.go
módulos en el árbol: 20
$ go clean -cache && time go build -o /tmp/nethttp .
COMPILAR nethttp: 7.41 s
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
MEMORIA nethttp en reposo: VmRSS:	   12364 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	649.9700
--
  99% in 0.2071 secs
--
Status code distribution:
  [200]	6617 responses
MEMORIA nethttp tras la carga: VmHWM:	   18684 kB VmRSS:	   18684 kB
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
MEMORIA gofr10 en reposo: VmRSS:	   39316 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	2868.3731
--
  99% in 0.0980 secs
--
Status code distribution:
  [200]	28837 responses
MEMORIA gofr10 tras la carga: VmHWM:	   43968 kB VmRSS:	   43968 kB
LOG gofr10 (líneas que escribió el servidor): 28852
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
MEMORIA nethttp10 en reposo: VmRSS:	   12068 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	2449.9475
--
  99% in 0.1055 secs
--
Status code distribution:
  [200]	24766 responses
MEMORIA nethttp10 tras la carga: VmHWM:	   18856 kB VmRSS:	   18856 kB
LOG nethttp10 (líneas que escribió el servidor): 0

### 6 · Y con el tope de conexiones abiertas igual al de ociosas (10 y 10), como hace Buffalo con pool: 5
$ tail -3 configs/.env
DB_DIALECT=postgres
DB_MAX_IDLE_CONNECTION=10
DB_MAX_OPEN_CONNECTION=10
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"data":{"id":1,"nombre":"Teclado","precio":450}}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"data":{"id":2,"nombre":"Monitor","precio":3200}}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"data":{"id":3,"nombre":"Mouse","precio":180}}

$ curl -s localhost:3000/productos
{"data":[{"id":2,"nombre":"Monitor","precio":3200},{"id":1,"nombre":"Teclado","precio":450},{"id":3,"nombre":"Mouse","precio":180}]}
ORDEN gofr1010: Monitor Teclado Mouse 
MEMORIA gofr1010 en reposo: VmRSS:	   39428 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	35765.7894
--
  99% in 0.0147 secs
--
Status code distribution:
  [200]	357932 responses
MEMORIA gofr1010 tras la carga: VmHWM:	   44952 kB VmRSS:	   44952 kB
LOG gofr1010 (líneas que escribió el servidor): 357947
$ grep -n 'SetMax\|nethttp3' main.go
18:	db, err := sql.Open("pgx", "postgres://tienda:tienda@127.0.0.1:5432/nethttp3")
22:	db.SetMaxIdleConns(10)
23:	db.SetMaxOpenConns(10)
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":1,"nombre":"Teclado","precio":450}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":2,"nombre":"Monitor","precio":3200}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":3,"nombre":"Mouse","precio":180}

$ curl -s localhost:3000/productos
[{"id":2,"nombre":"Monitor","precio":3200},{"id":1,"nombre":"Teclado","precio":450},{"id":3,"nombre":"Mouse","precio":180}]
ORDEN nethttp1010: Monitor Teclado Mouse 
MEMORIA nethttp1010 en reposo: VmRSS:	   11996 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	30167.6308
--
  99% in 0.0439 secs
--
Status code distribution:
  [200]	303176 responses
MEMORIA nethttp1010 tras la carga: VmHWM:	   19160 kB VmRSS:	   19160 kB
LOG nethttp1010 (líneas que escribió el servidor): 0

FIN

### 7 · Sesiones que abrió Postgres en cada base durante toda la corrida (pg_stat_database.sessions)
$ psql -c "select datname, sessions from pg_stat_database where datname in (...) order by sessions desc"
 datname  | sessions 
----------+----------
 gofr     |     2927
 goravel  |     2348
 gofr2    |     2343
 nethttp  |     1885
 nethttp2 |     1632
 nethttp3 |       10
 gofr3    |       10
 buffalo  |        6
(8 rows)

```
