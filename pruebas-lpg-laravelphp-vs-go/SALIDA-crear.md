# SALIDA — Laravel PHP contra Laravel Go: crear, escribir la misma app y migrar (golandia 1090)

> Corrida del 2026-12-09 08:01. Salida literal de crear-php.sh (gl-lpg-constructor-php:1: PHP 8.6.0 + Composer 2.11.3 + Node 24) y crear-go.sh (gl-lpg-constructor-go:1: Go 1.27.5 + Node 24 + CLI de Laravel), --cpus 4, con Postgres 18.7.

```
### P1 · Versiones (PHP)
$ php -v | head -1 && composer --version && node --version
PHP 8.6.0 (cli) (built: Nov 24 2026 04:19:47) (ZTS)
Composer version 2.11.3 2026-11-24 10:14:18
v24.23.0
$ php -m | grep -E '^(Zend OPcache|pdo_pgsql)$'
pdo_pgsql
Zend OPcache
Zend OPcache

### P2 · Crear la app
$ time composer create-project laravel/laravel tienda "^13"
Installing laravel/laravel (v13.11.0)
  - Installing laravel/laravel (v13.11.0): Extracting archive
  [37;44m INFO [39;49m Application key set successfully.  
real 12.99
$ php artisan --version
Laravel Framework 13.46.0
$ composer show | wc -l                   # paquetes en vendor/
110
$ composer require laravel/octane          # para el modo Octane
  - Locking laravel/octane (v2.27.0)
  - Downloading laravel/octane (v2.27.0)
versions : * v2.27.0
$ find . -name "*.php" -not -path "./vendor/*" | wc -l   # archivos del esqueleto
29
$ php artisan list --raw | wc -l                          # comandos de artisan
128
$ php artisan list --raw | grep -c "^make:"               # generadores
37

### P3 · La app con los generadores de artisan
$ bash app-php.sh   # install:api, make:model -m ×2, make:job, make:request, make:controller
$ ls app/Models app/Jobs app/Http/Requests app/Http/Controllers database/migrations
app/Http/Controllers:
Controller.php
ProductoController.php

app/Http/Requests:
GuardarProducto.php

app/Jobs:
AvisarStockBajo.php

app/Models:
Aviso.php
Producto.php
User.php

database/migrations:
…_create_users_table.php
…_create_cache_table.php
…_create_jobs_table.php
…_create_productos_table.php
…_create_personal_access_tokens_table.php
…_create_avisos_table.php

### P4 · Cuánto código escribí (líneas no vacías, sin comentarios)
$ contar (PHP)
   22  database/migrations/create_productos_table.php
   20  database/migrations/create_avisos_table.php
   11  app/Models/Producto.php
    7  app/Models/Aviso.php
   16  app/Jobs/AvisarStockBajo.php
   19  app/Http/Requests/GuardarProducto.php
   25  app/Http/Controllers/ProductoController.php
    7  routes/api.php
  127  TOTAL

### P5 · Migrar en Postgres
$ time php artisan migrate --force
   INFO  Preparing database.  
  Creating migration table ....................................... 5.14ms DONE
   INFO  Running migrations.  
  0001_01_01_000000_create_users_table ........................... 6.97ms DONE
  0001_01_01_000001_create_cache_table ........................... 4.01ms DONE
  0001_01_01_000002_create_jobs_table ............................ 5.80ms DONE
  2026_12_09_130209_create_productos_table ....................... 2.66ms DONE
  2026_12_09_130210_create_personal_access_tokens_table .......... 3.23ms DONE
  2026_12_09_130211_create_avisos_table .......................... 4.11ms DONE
real 0.15
$ psql tienda_php -c '\d productos'
                                          Table "public.productos"
   Column   |              Type              | Collation | Nullable |                Default                
------------+--------------------------------+-----------+----------+---------------------------------------
 id         | bigint                         |           | not null | nextval('productos_id_seq'::regclass)
 nombre     | character varying(255)         |           | not null | 
 sku        | character varying(255)         |           | not null | 
 stock      | integer                        |           | not null | 0
 precio     | numeric(10,2)                  |           | not null | 
 created_at | timestamp(0) without time zone |           |          | 
 updated_at | timestamp(0) without time zone |           |          | 
Indexes:
    "productos_pkey" PRIMARY KEY, btree (id)
    "productos_sku_unique" UNIQUE CONSTRAINT, btree (sku)
Referenced by:
    TABLE "avisos" CONSTRAINT "avisos_producto_id_foreign" FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE

$ php artisan route:list --path=api
  GET|HEAD   api/hola ................................ ProductoController@hola
  POST       api/productos .......................... ProductoController@store
  GET|HEAD   api/productos/{producto} ................ ProductoController@show
  POST       api/productos/{producto}/avisar ....... ProductoController@avisar
                                                            Showing [4] routes

(app copiada a recursos/pruebas-lpg-laravelphp-vs-go/app-php para las imágenes)

### G1 · Versiones (Go)
$ laravel --version && go version && node --version
Laravel CLI 0.5.2
go version go1.27.5 linux/amd64
v24.23.0

### G2 · Crear la app
$ time laravel new tienda --go
Starter app downloaded  17.12s
npm dependencies installed  5.64s
Application compiled  26.14s
Application ready
real 50.38
$ grep go.laravel.com go.mod
require go.laravel.com v0.3.0
$ go list -m all | wc -l                            # módulos en el árbol
116
$ find . -name "*.go" -not -path "./node_modules/*" | wc -l   # archivos del esqueleto
26
$ laravel list | grep -c "^  [a-z]"   # comandos
45
$ laravel list | grep "make:"
  make:command          Create a command
  make:job              Create a queued job
  make:migration        Create a migration

### G3 · La misma app
$ bash app-go.sh   # make:migration ×2, make:job y los archivos de la app
Migration created at `database/migrations/2026_12_09_130304_create_productos_table.go`.
Migration created at `database/migrations/2026_12_09_130306_create_avisos_table.go`.
Job created at `jobs/avisar_stock_bajo.go`.

### G4 · Cuánto código escribí (líneas no vacías, sin comentarios)
$ contar (Go)
   15  database/migrations/create_productos_table.go
   13  database/migrations/create_avisos_table.go
   14  models/producto.go
    9  models/aviso.go
   17  jobs/avisar_stock_bajo.go
   56  handlers/productos/productos.go
   12  routes/api.go
  136  TOTAL

### G5 · Migrar en Postgres
$ time laravel migrate
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
Migrating `2026_12_09_130304_create_productos_table`...
Migrating `2026_12_09_130306_create_avisos_table`...
5 migrations ran.
real 2.56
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

$ laravel route:list --path=api
Method    URI                               Handler
GET|HEAD  /api/hola                         productos.Hola
GET|HEAD  /api/productos/{producto}         productos.Show
POST      /api/productos                    productos.Store
POST      /api/productos/{producto}/avisar  productos.Avisar
GET|HEAD  /api/{fallback...}                go.laravel.com.notFound
$ time go build -o app .
real 0.07
$ ls -l app
53123664 bytes app

(app copiada a recursos/pruebas-lpg-laravelphp-vs-go/app-go para las imágenes)
```
