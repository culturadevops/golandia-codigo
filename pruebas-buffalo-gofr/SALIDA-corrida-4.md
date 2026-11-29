# SALIDA — Buffalo contra GoFr (y Goravel), corrida 4 (golandia)

> 2026-11-28 13:33. Salida literal de banco.sh dentro de golang:1.27 (--cpus 4 --memory 2g), con Postgres 18.6-alpine (--cpus 2 --memory 1g) en la misma red. hey corre DENTRO del mismo contenedor que el servidor.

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
./migrations/20261128183439_create_productos.down.fizz
./migrations/20261128183439_create_productos.up.fizz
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
info - 0.0139 seconds
módulos en el árbol: 129
$ go clean -cache && time go build -o /tmp/buffalo ./cmd/app
COMPILAR buffalo: 10.76 s
BINARIO buffalo: 27259551 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":"7dc57ef6-db96-4521-b035-1c814ae2b72c","nombre":"Teclado","precio":450,"created_at":"2026-11-28T18:35:11.377237Z","updated_at":"2026-11-28T18:35:11.377237Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":"67d42cdf-301c-4cc4-8427-67edd388cd9c","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T18:35:11.382713Z","updated_at":"2026-11-28T18:35:11.382713Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":"c790bb90-1ced-409b-89ca-085c782f8ad7","nombre":"Mouse","precio":180,"created_at":"2026-11-28T18:35:11.387474Z","updated_at":"2026-11-28T18:35:11.387474Z"}

$ curl -s localhost:3000/productos
[{"id":"67d42cdf-301c-4cc4-8427-67edd388cd9c","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T18:35:11.382713Z","updated_at":"2026-11-28T18:35:11.382713Z"},{"id":"7dc57ef6-db96-4521-b035-1c814ae2b72c","nombre":"Teclado","precio":450,"created_at":"2026-11-28T18:35:11.377237Z","updated_at":"2026-11-28T18:35:11.377237Z"},{"id":"c790bb90-1ced-409b-89ca-085c782f8ad7","nombre":"Mouse","precio":180,"created_at":"2026-11-28T18:35:11.387474Z","updated_at":"2026-11-28T18:35:11.387474Z"}]
ORDEN buffalo: Monitor Teclado Mouse 
MEMORIA buffalo en reposo: VmRSS:	   23860 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	11394.3389
--
  99% in 0.0109 secs
--
Status code distribution:
  [200]	113988 responses
MEMORIA buffalo tras la carga: VmHWM:	   29716 kB VmRSS:	   29716 kB
LOG buffalo (líneas que escribió el servidor): 569972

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
./migrations/20261128183522_createProductos.go
./migrations/all.go
$ go get gofr.dev@v1.63.1   # la versión actual; init dejó la v1.17.0
require gofr.dev v1.63.1
$ wc -l main.go migrations/*_createProductos.go   # lo que escribí yo
  47 main.go
  17 migrations/20261128164429_createProductos.go
  64 total
módulos en el árbol: 255
$ go clean -cache && time go build -o /tmp/gofr .
COMPILAR gofr: 30.25 s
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
MEMORIA gofr en reposo: VmRSS:	   46860 kB
$ curl -s localhost:3000/.well-known/health
{"data":{"name":"tienda","status":"UP"}}

$ curl -s localhost:2121/metrics | grep -c '^app_'   # métricas propias de GoFr
221
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	1125.5134
--
  99% in 0.1012 secs
--
Status code distribution:
  [200]	11359 responses
MEMORIA gofr tras la carga: VmHWM:	   51612 kB VmRSS:	   51612 kB
LOG gofr (líneas que escribió el servidor): 11375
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
  INFO    Running: 20261128183642_create_productos_table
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
COMPILAR goravel: 35.77 s
BINARIO goravel: 87896144 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"created_at":"2026-11-28 18:37:19","updated_at":"2026-11-28 18:37:19","id":1,"nombre":"Teclado","precio":450}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"created_at":"2026-11-28 18:37:19","updated_at":"2026-11-28 18:37:19","id":2,"nombre":"Monitor","precio":3200}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"created_at":"2026-11-28 18:37:19","updated_at":"2026-11-28 18:37:19","id":3,"nombre":"Mouse","precio":180}
$ curl -s localhost:3000/productos
[{"created_at":"2026-11-28 18:37:20","updated_at":"2026-11-28 18:37:20","id":2,"nombre":"Monitor","precio":3200},{"created_at":"2026-11-28 18:37:20","updated_at":"2026-11-28 18:37:20","id":1,"nombre":"Teclado","precio":450},{"created_at":"2026-11-28 18:37:20","updated_at":"2026-11-28 18:37:20","id":3,"nombre":"Mouse","precio":180}]
ORDEN goravel: Monitor Teclado Mouse 
MEMORIA goravel en reposo: VmRSS:	   48488 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	4102.0350
--
  99% in 0.0863 secs
--
Status code distribution:
  [200]	41344 responses
MEMORIA goravel tras la carga: VmHWM:	   58968 kB VmRSS:	   57344 kB
LOG goravel (líneas que escribió el servidor): 41358

### 4 · Sin framework: net/http + pgx
$ wc -l main.go
52 main.go
módulos en el árbol: 20
$ go clean -cache && time go build -o /tmp/nethttp .
COMPILAR nethttp: 6.99 s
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
MEMORIA nethttp en reposo: VmRSS:	   12128 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	879.8454
--
  99% in 0.1965 secs
--
Status code distribution:
  [200]	8937 responses
MEMORIA nethttp tras la carga: VmHWM:	   18800 kB VmRSS:	   18800 kB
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
MEMORIA gofr10 en reposo: VmRSS:	   39108 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	3081.6814
--
  99% in 0.0960 secs
--
Status code distribution:
  [200]	30984 responses
MEMORIA gofr10 tras la carga: VmHWM:	   44464 kB VmRSS:	   44464 kB
LOG gofr10 (líneas que escribió el servidor): 30999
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
MEMORIA nethttp10 en reposo: VmRSS:	   12164 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	3283.4732
--
  99% in 0.1004 secs
--
Status code distribution:
  [200]	33080 responses
MEMORIA nethttp10 tras la carga: VmHWM:	   18836 kB VmRSS:	   18836 kB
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
MEMORIA gofr1010 en reposo: VmRSS:	   39008 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	38415.6003
--
  99% in 0.0183 secs
--
Status code distribution:
  [200]	385493 responses
MEMORIA gofr1010 tras la carga: VmHWM:	   44932 kB VmRSS:	   44932 kB
LOG gofr1010 (líneas que escribió el servidor): 385508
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
MEMORIA nethttp1010 en reposo: VmRSS:	   11900 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	33343.6065
--
  99% in 0.0028 secs
--
Status code distribution:
  [200]	335053 responses
MEMORIA nethttp1010 tras la carga: VmHWM:	   18972 kB VmRSS:	   18972 kB
LOG nethttp1010 (líneas que escribió el servidor): 0

FIN

### 7 · Sesiones que abrió Postgres en cada base durante toda la corrida (pg_stat_database.sessions)
$ psql -c "select datname, sessions from pg_stat_database where datname in (...) order by sessions desc"
 datname  | sessions 
----------+----------
 gofr     |     3917
 goravel  |     2812
 gofr2    |     2619
 nethttp  |     2461
 nethttp2 |     1995
 nethttp3 |       10
 gofr3    |       10
 buffalo  |        6
(8 rows)

```
