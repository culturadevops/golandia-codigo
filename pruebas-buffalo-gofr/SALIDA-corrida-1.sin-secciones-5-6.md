# SALIDA — Buffalo contra GoFr (y Goravel), corrida 1 (golandia)

> 2026-11-28 12:26. Salida literal de banco.sh dentro de golang:1.27 (--cpus 4 --memory 2g), con Postgres 18.6-alpine (--cpus 2 --memory 1g) en la misma red. hey corre DENTRO del mismo contenedor que el servidor.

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
./migrations/20261128172755_create_productos.down.fizz
./migrations/20261128172755_create_productos.up.fizz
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
info - 0.0141 seconds
módulos en el árbol: 129
$ go clean -cache && time go build -o /tmp/buffalo ./cmd/app
COMPILAR buffalo: 10.53 s
BINARIO buffalo: 27259551 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"id":"9a35a011-b37c-4c29-81bc-204f6761176a","nombre":"Teclado","precio":450,"created_at":"2026-11-28T17:28:26.763444Z","updated_at":"2026-11-28T17:28:26.763444Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"id":"8be30691-f10a-48e9-b7be-e1e9029ae9aa","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T17:28:26.769466Z","updated_at":"2026-11-28T17:28:26.769466Z"}

$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"id":"c536a263-2d60-4a58-8ac1-80736624645b","nombre":"Mouse","precio":180,"created_at":"2026-11-28T17:28:26.775156Z","updated_at":"2026-11-28T17:28:26.775156Z"}

$ curl -s localhost:3000/productos
[{"id":"8be30691-f10a-48e9-b7be-e1e9029ae9aa","nombre":"Monitor","precio":3200,"created_at":"2026-11-28T17:28:26.769466Z","updated_at":"2026-11-28T17:28:26.769466Z"},{"id":"9a35a011-b37c-4c29-81bc-204f6761176a","nombre":"Teclado","precio":450,"created_at":"2026-11-28T17:28:26.763444Z","updated_at":"2026-11-28T17:28:26.763444Z"},{"id":"c536a263-2d60-4a58-8ac1-80736624645b","nombre":"Mouse","precio":180,"created_at":"2026-11-28T17:28:26.775156Z","updated_at":"2026-11-28T17:28:26.775156Z"}]
ORDEN buffalo: Monitor Teclado Mouse 
MEMORIA buffalo en reposo: VmRSS:	   23908 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	12812.1665
--
  99% in 0.0096 secs
--
Status code distribution:
  [200]	128151 responses
MEMORIA buffalo tras la carga: VmHWM:	   29604 kB VmRSS:	   29604 kB
LOG buffalo (líneas que escribió el servidor): 640787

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
./migrations/20261128172837_createProductos.go
./migrations/all.go
$ go get gofr.dev@v1.63.1   # la versión actual; init dejó la v1.17.0
require gofr.dev v1.63.1
$ wc -l main.go migrations/*_createProductos.go   # lo que escribí yo
  47 main.go
  17 migrations/20261128164429_createProductos.go
  64 total
módulos en el árbol: 255
$ go clean -cache && time go build -o /tmp/gofr .
COMPILAR gofr: 29.64 s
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
MEMORIA gofr en reposo: VmRSS:	   38900 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	854.6630
--
  99% in 0.1955 secs
--
Status code distribution:
  [200]	8565 responses
$ curl -s localhost:3000/.well-known/health
{"data":{"name":"tienda","status":"UP"}}

$ curl -s localhost:2121/metrics | grep -c '^app_'   # métricas propias de GoFr
221
MEMORIA gofr tras la carga: VmHWM:	   44580 kB VmRSS:	   44580 kB
LOG gofr (líneas que escribió el servidor): 8581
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
  INFO    Running: 20261128172954_create_productos_table
 SUCCESS  Migration success
$ wc -l app/models/producto.go app/http/controllers/producto_controller.go   # lo que escribí yo (+2 líneas en la migración y 3 en routes/web.go)
  11 app/models/producto.go
  30 app/http/controllers/producto_controller.go
  41 total
módulos en el árbol: 240
$ go clean -cache && time go build -o /tmp/goravel .
COMPILAR goravel: 37.85 s
BINARIO goravel: 87896144 bytes
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'
{"created_at":"2026-11-28 17:30:34","updated_at":"2026-11-28 17:30:34","id":1,"nombre":"Teclado","precio":450}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Monitor","precio":3200}'
{"created_at":"2026-11-28 17:30:34","updated_at":"2026-11-28 17:30:34","id":2,"nombre":"Monitor","precio":3200}
$ curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse","precio":180}'
{"created_at":"2026-11-28 17:30:34","updated_at":"2026-11-28 17:30:34","id":3,"nombre":"Mouse","precio":180}
$ curl -s localhost:3000/productos
[{"created_at":"2026-11-28 17:30:35","updated_at":"2026-11-28 17:30:35","id":2,"nombre":"Monitor","precio":3200},{"created_at":"2026-11-28 17:30:35","updated_at":"2026-11-28 17:30:35","id":1,"nombre":"Teclado","precio":450},{"created_at":"2026-11-28 17:30:35","updated_at":"2026-11-28 17:30:35","id":3,"nombre":"Mouse","precio":180}]
ORDEN goravel: Monitor Teclado Mouse 
MEMORIA goravel en reposo: VmRSS:	   46692 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	3911.4583
--
  99% in 0.0880 secs
--
Status code distribution:
  [200]	39209 responses
MEMORIA goravel tras la carga: VmHWM:	   58660 kB VmRSS:	   58312 kB
LOG goravel (líneas que escribió el servidor): 39223

### 4 · Sin framework: net/http + pgx
$ wc -l main.go
52 main.go
módulos en el árbol: 20
$ go clean -cache && time go build -o /tmp/nethttp .
COMPILAR nethttp: 6.78 s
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
MEMORIA nethttp en reposo: VmRSS:	   12188 kB
$ hey -z 10s -c 32 http://127.0.0.1:3000/productos
  Requests/sec:	805.2116
--
  99% in 0.1998 secs
--
Status code distribution:
  [200]	8135 responses
MEMORIA nethttp tras la carga: VmHWM:	   18596 kB VmRSS:	   18596 kB
LOG nethttp (líneas que escribió el servidor): 0

FIN
```
