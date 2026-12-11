# SALIDA — Laravel Go vs Laravel Rust: crear, escribir la misma app, migrar, compilar y probar (golandia 1087)

> Corrida del 2026-12-06 19:06. Salida literal de crear.sh dentro de gl-lgr-constructor:1 (rust:1.100.1 + Go 1.27.4 + Node 24 + Git + CLI de Laravel), --cpus 4, con Postgres 18.7. La app la escriben app-go.sh y app-rust.sh.

```
### 1 · Versiones
$ laravel --version && go version && rustc --version && node --version
Laravel CLI 0.5.1
go version go1.27.4 linux/amd64
rustc 1.100.1 (20ddd0171 2026-11-25)
v24.23.0
$ psql -Atc 'show server_version'
18.7 (Debian 18.7-1.pgdg13+5)

### 2 · Crear las dos apps con el mismo CLI
$ time laravel new tienda --go
Starter app downloaded  17.60s
npm dependencies installed  10.22s
Application compiled  23.54s
Application ready
real 52.72
$ time laravel new tienda --rust
Starter app downloaded  1.74s
npm dependencies installed  3.68s
Application compiled  52.07s
Application ready
real 58.22
$ grep go.laravel.com go.mod                       # Go
require go.laravel.com v0.2.0
$ go list -m all | wc -l                            # módulos en el árbol
116
$ grep -A1 'name = "laravel-rust"' Cargo.lock     # Rust
name = "laravel-rust"
version = "0.2.0"
$ grep -c '^name = ' Cargo.lock                    # crates en el árbol
448
$ find . -name "*.go" -not -path "./node_modules/*" | wc -l   # archivos del esqueleto, Go
26
$ find . -name "*.rs" -not -path "./target/*" | wc -l         # archivos del esqueleto, Rust
30

### 3 · La misma app en los dos: generadores
$ laravel list | grep "make:"        # Go
  make:command          Create a command
  make:job              Create a queued job
  make:migration        Create a migration
$ laravel list | grep -c "^  [a-z]"  # comandos, Go
47
$ laravel list | grep "make:"        # Rust
  make:migration        Create a migration
$ laravel list | grep -c "^  [a-z]"  # comandos, Rust
37
$ bash app-go.sh     # make:migration ×2, make:job y los archivos de la app
Migration created at `database/migrations/2026_12_07_000803_create_productos_table.go`.
Migration created at `database/migrations/2026_12_07_000805_create_avisos_table.go`.
Job created at `jobs/avisar_stock_bajo.go`.
$ bash app-rust.sh   # make:migration ×2; el job y el modelo, a mano
Migration created at `database/migrations/2026_12_07_000807_create_productos_table.rs`.
Migration created at `database/migrations/2026_12_07_000808_create_avisos_table.rs`.

### 4 · Cuánto código escribí (líneas no vacías, sin comentarios)
$ contar (Go)
   15  database/migrations/create_productos_table.go
   13  database/migrations/create_avisos_table.go
   14  models/producto.go
    9  models/aviso.go
   17  jobs/avisar_stock_bajo.go
   56  handlers/productos/productos.go
   12  routes/api.go
  136  TOTAL
$ contar (Rust)
   13  database/migrations/create_productos_table.rs
   11  database/migrations/create_avisos_table.rs
   14  src/models/producto.rs
   10  src/models/aviso.rs
    6  src/models/mod.rs
   16  src/jobs/avisar_stock_bajo.rs
    2  src/jobs/mod.rs
   36  src/http/handlers/productos.rs
    9  src/routes/api.rs
  117  TOTAL
(y en Rust, una línea más en src/lib.rs: pub mod jobs;)

### 5 · Migrar, cada una en su base (mismo Postgres)
$ time laravel migrate           # Go
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
Migrating `2026_12_07_000803_create_productos_table`...
Migrating `2026_12_07_000805_create_avisos_table`...
5 migrations ran.
real 2.18
$ time laravel migrate           # Rust (compila en modo dev y migra)
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
Migrating `2026_12_07_000807_create_productos_table`...
Migrating `2026_12_07_000808_create_avisos_table`...
5 migrations ran.
real 2.29
$ psql tienda_go -c '\d productos'
                                          Table "public.productos"
   Column   |              Type              | Collation | Nullable |                Default                
------------+--------------------------------+-----------+----------+---------------------------------------
 id         | bigint                         |           | not null | nextval('productos_id_seq'::regclass)
 nombre     | character varying(255)         |           | not null | 
 sku        | character varying(255)         |           | not null | 
 stock      | integer                        |           | not null | 0
 precio     | numeric(10,2)                  |           | not null | 
 created_at | timestamp(6) without time zone |           |          | 
 updated_at | timestamp(6) without time zone |           |          | 
Indexes:
    "productos_pkey" PRIMARY KEY, btree (id)
    "productos_sku_unique" UNIQUE CONSTRAINT, btree (sku)
Referenced by:
    TABLE "avisos" CONSTRAINT "avisos_producto_id_foreign" FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE

$ psql tienda_rs -c '\d productos'
                                          Table "public.productos"
   Column   |              Type              | Collation | Nullable |                Default                
------------+--------------------------------+-----------+----------+---------------------------------------
 id         | bigint                         |           | not null | nextval('productos_id_seq'::regclass)
 nombre     | character varying(255)         |           | not null | 
 sku        | character varying(255)         |           | not null | 
 stock      | integer                        |           | not null | 0
 precio     | numeric(10,2)                  |           | not null | 
 created_at | timestamp(6) without time zone |           |          | 
 updated_at | timestamp(6) without time zone |           |          | 
Indexes:
    "productos_pkey" PRIMARY KEY, btree (id)
    "productos_sku_unique" UNIQUE CONSTRAINT, btree (sku)
Referenced by:
    TABLE "avisos" CONSTRAINT "avisos_producto_id_foreign" FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE

$ laravel route:list --path=api   # Go
Method    URI                               Handler
GET|HEAD  /api/hola                         productos.Hola
GET|HEAD  /api/productos/{producto}         productos.Show
POST      /api/productos                    productos.Store
POST      /api/productos/{producto}/avisar  productos.Avisar
ANY       /api/{fallback...}                go.laravel.com.notFound
$ laravel route:list --path=api   # Rust
Method    URI                               Handler
GET|HEAD  /api/hola                         productos::hola
GET|HEAD  /api/productos/{producto}         productos::show
POST      /api/productos                    productos::store
POST      /api/productos/{producto}/avisar  productos::avisar
ANY       /api/{fallback}                   Closure

### 6 · Compilar para producción: un binario cada una
$ time go build -o app .          # Go
real 0.06
$ time cargo build --release      # Rust
real 130.93
$ ls -l app target/release/tienda
52807029 bytes go:   app
60114080 bytes rust: tienda

### 7 · Las mismas peticiones a las dos (Go en :8000, Rust en :8001)
(10.000 productos iguales en las dos bases, con la misma fecha)
--- :8000
$ curl -s localhost:8000/api/hola
{"hola":"mundo"}
$ curl -s localhost:8000/api/productos/42
{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}
$ curl -s -X POST localhost:8000/api/productos -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
{"id":10001,"nombre":"Webcam","sku":"WEB-001","stock":5,"precio":"24.00","created_at":"2026-12-07T00:10:24.794722Z","updated_at":"2026-12-07T00:10:24.794722Z"} [201]
$ curl -s -X POST localhost:8000/api/productos -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
{"message":"The nombre field is required. (and 3 more errors)","errors":{"nombre":["The nombre field is required."],"sku":["The sku has already been taken."],"precio":["The precio field must have 2 decimal places.","The precio field must be at least 0."]}} [422]
$ curl -s -X POST localhost:8000/api/productos/42/avisar
{"producto":42,"encolado":true} [200]
$ curl -s localhost:8000/api/productos/99999
{"message":"Not Found"} [404]
--- :8001
$ curl -s localhost:8001/api/hola
{"hola":"mundo"}
$ curl -s localhost:8001/api/productos/42
{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}
$ curl -s -X POST localhost:8001/api/productos -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
{"id":10001,"nombre":"Webcam","sku":"WEB-001","stock":5,"precio":"24.00","created_at":"2026-12-07T00:10:24.828532Z","updated_at":"2026-12-07T00:10:24.828532Z"} [201]
$ curl -s -X POST localhost:8001/api/productos -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
{"message":"The nombre field is required. (and 3 more errors)","errors":{"nombre":["The nombre field is required."],"sku":["The sku has already been taken."],"precio":["The precio field must have 2 decimal places.","The precio field must be at least 0."]}} [422]
$ curl -s -X POST localhost:8001/api/productos/42/avisar
{"encolado":true,"producto":42} [200]
$ curl -s localhost:8001/api/productos/99999
{"message":"Not Found"} [404]
--- la cola: el trabajo está en la tabla jobs de cada base
$ psql tienda_go -Atc 'select payload from jobs'
{"version":1,"id":"01a24dd6-60a4-7e53-bac4-fe6739fa3f8a","job":"app/jobs.AvisarStockBajo","data":{"Producto":42},"dispatched_at":1796602224}
$ psql tienda_rs -Atc 'select payload from jobs'
{"version":1,"id":"01a24dd6-60c6-7b5e-adfd-2a2fb63d4ff3","job":"app::jobs::avisar_stock_bajo::AvisarStockBajo","data":{"producto":42},"dispatched_at":1796602224}
$ ./app queue:work --stop-when-empty                     # Go
Processing jobs from `database:default`. Press Ctrl+C to stop.
jobs.AvisarStockBajo  2.4ms
$ ./target/release/tienda queue:work --stop-when-empty   # Rust
Processing jobs from `database:default`. Press Ctrl+C to stop.
jobs::avisar_stock_bajo::AvisarStockBajo  2.8ms
$ psql tienda_go -Atc 'select producto_id, mensaje from avisos'
42|Quedan 3 unidades de SKU-000042
$ psql tienda_rs -Atc 'select producto_id, mensaje from avisos'
42|Quedan 3 unidades de SKU-000042
$ curl -sI localhost:8000/api/hola   # cabeceras, Go
HTTP/1.1 200 OK
Content-Length: 16
Content-Type: application/json
Vary: Origin
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
X-Request-Id: db21d8253a34ab4a16d26338ae2beaa0
$ curl -sI localhost:8001/api/hola   # cabeceras, Rust
HTTP/1.1 200 OK
content-type: application/json
content-length: 16
vary: access-control-request-method, access-control-request-headers
access-control-allow-origin: *
x-frame-options: SAMEORIGIN
x-content-type-options: nosniff

(apps copiadas a recursos/pruebas-lgr-laravelgo-vs-rust/app-go y app-rust para las imágenes)
```
