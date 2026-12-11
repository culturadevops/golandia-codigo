# SALIDA — las tres imágenes, las mismas peticiones (golandia 1090)

> Corrida del 2026-12-09 08:07. Salida literal de probar.sh. PHP-FPM y Octane en :8000 de gl-lpg-fpm y gl-lpg-octane; Laravel Go en :8000 de gl-lpg-go.

```
$ docker run gl-lpg-fpm:1 php -v | head -1; php artisan --version
PHP 8.6.0 (cli) (built: Nov 24 2026 04:19:52) (ZTS)
Laravel Framework 13.46.0
opcache.enable => On => On
opcache.jit => tracing => tracing
$ docker run gl-lpg-octane:1 frankenphp -v; php artisan --version
FrankenPHP v1.14.1 PHP 8.6.0 Caddy v2.11.9 h1:bhZtcRKQOq0fuLvEgCdPYvUxXyGn9kzjG4lh2332DTE=
Laravel Framework 13.46.0
            "version": "v2.27.0",
            "version_normalized": "2.27.0.0",
$ docker run gl-lpg-go:1 cat /srv/version.txt   # go version -m app, leído en la compilación
go1.27.5 go.laravel.com v0.3.0
$ docker run gl-lpg-fpm:1 php artisan migrate --force     # base tienda_fpm
  2026_12_09_130209_create_productos_table ....................... DONE
  2026_12_09_130210_create_personal_access_tokens_table .......... DONE
  2026_12_09_130211_create_avisos_table .......................... DONE
$ docker run gl-lpg-octane:1 php artisan migrate --force     # base tienda_oct
  2026_12_09_130209_create_productos_table ....................... DONE
  2026_12_09_130210_create_personal_access_tokens_table .......... DONE
  2026_12_09_130211_create_avisos_table .......................... DONE
$ docker run gl-lpg-go:1 /srv/app migrate --force     # base tienda_go
Migrating `2026_12_09_130304_create_productos_table`...
Migrating `2026_12_09_130306_create_avisos_table`...
5 migrations ran.
(10.000 productos iguales en las tres bases, con la misma fecha)
--- fpm
$ curl -s gl-lpg-fpm:8000/api/hola
{"hola":"mundo"}
$ curl -s gl-lpg-fpm:8000/api/productos/42
{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00.000000Z","updated_at":"2026-12-06T12:00:00.000000Z"}
$ curl -s -X POST gl-lpg-fpm:8000/api/productos -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
{"nombre":"Webcam","sku":"WEB-001","stock":5,"precio":"24.00","updated_at":"2026-12-09T13:07:08.000000Z","created_at":"2026-12-09T13:07:08.000000Z","id":10001} [201]
$ curl -s -X POST gl-lpg-fpm:8000/api/productos -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
{"message":"The nombre field is required. (and 3 more errors)","errors":{"nombre":["The nombre field is required."],"sku":["The sku has already been taken."],"precio":["The precio field must have 2 decimal places.","The precio field must be at least 0."]}} [422]
$ curl -s -X POST gl-lpg-fpm:8000/api/productos/42/avisar
{"encolado":true,"producto":42} [200]
$ curl -s gl-lpg-fpm:8000/api/productos/99999
{
    "message": "No query results for model [App\\Models\\Producto] 99999"
} [404]
--- octane
$ curl -s gl-lpg-octane:8000/api/hola
{"hola":"mundo"}
$ curl -s gl-lpg-octane:8000/api/productos/42
{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00.000000Z","updated_at":"2026-12-06T12:00:00.000000Z"}
$ curl -s -X POST gl-lpg-octane:8000/api/productos -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
{"nombre":"Webcam","sku":"WEB-001","stock":5,"precio":"24.00","updated_at":"2026-12-09T13:07:11.000000Z","created_at":"2026-12-09T13:07:11.000000Z","id":10001} [201]
$ curl -s -X POST gl-lpg-octane:8000/api/productos -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
{"message":"The nombre field is required. (and 3 more errors)","errors":{"nombre":["The nombre field is required."],"sku":["The sku has already been taken."],"precio":["The precio field must have 2 decimal places.","The precio field must be at least 0."]}} [422]
$ curl -s -X POST gl-lpg-octane:8000/api/productos/42/avisar
{"encolado":true,"producto":42} [200]
$ curl -s gl-lpg-octane:8000/api/productos/99999
{
    "message": "No query results for model [App\\Models\\Producto] 99999"
} [404]
--- go
$ curl -s gl-lpg-go:8000/api/hola
{"hola":"mundo"}
$ curl -s gl-lpg-go:8000/api/productos/42
{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}
$ curl -s -X POST gl-lpg-go:8000/api/productos -d '{"nombre":"Webcam","sku":"web-001","stock":5,"precio":"24.00"}'
{"id":10001,"nombre":"Webcam","sku":"WEB-001","stock":5,"precio":"24.00","created_at":"2026-12-09T13:07:13.797058Z","updated_at":"2026-12-09T13:07:13.797058Z"} [201]
$ curl -s -X POST gl-lpg-go:8000/api/productos -d '{"nombre":"","sku":"sku-000001","precio":"-1"}'
{"message":"The nombre field is required. (and 3 more errors)","errors":{"nombre":["The nombre field is required."],"sku":["The sku has already been taken."],"precio":["The precio field must have 2 decimal places.","The precio field must be at least 0."]}} [422]
$ curl -s -X POST gl-lpg-go:8000/api/productos/42/avisar
{"producto":42,"encolado":true} [200]
$ curl -s gl-lpg-go:8000/api/productos/99999
{"message":"Not Found"} [404]
--- la cola: el trabajo queda en la tabla jobs de cada base
$ psql tienda_fpm -Atc 'select payload from jobs'
{"uuid":"36c19aa2-5024-4124-896c-7e40e7e0db27","displayName":"App\\Jobs\\AvisarStockBajo","job":"Illuminate\\Queue\\CallQueuedHandler@call","maxTries":null,"maxExceptions":null,"failOnTimeout":false,"countCrashesAsExceptions":false,"backoff":null,"timeout":null,"retryUntil":null,"deleteWhenMissingModels":false,"data":{"commandName":"App\\Jobs\\AvisarStockBajo","command":"O:24:\"App\\Jobs\\AvisarSt
$ psql tienda_go -Atc 'select payload from jobs'
{"version":1,"id":"01a25aea-4e8d-73f0-a6b1-488e3f796a97","job":"app/jobs.AvisarStockBajo","data":{"Producto":42},"dispatched_at":1796821634}
$ php artisan queue:work --stop-when-empty            # PHP
  2026-12-09 13:07:16 App\Jobs\AvisarStockBajo ....................... RUNNING
  2026-12-09 13:07:16 App\Jobs\AvisarStockBajo ................... … DONE
  2026-12-09 13:07:19 Worker STOPPED Queue empty
$ /srv/app queue:work --stop-when-empty              # Go
Processing jobs from `database:default`. Press Ctrl+C to stop.
jobs.AvisarStockBajo  2.8ms
$ psql tienda_fpm -Atc 'select producto_id, mensaje from avisos'
42|Quedan 3 unidades de SKU-000042
$ psql tienda_go -Atc 'select producto_id, mensaje from avisos'
42|Quedan 3 unidades de SKU-000042
```
