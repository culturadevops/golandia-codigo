# Laravel PHP contra Laravel Go · la misma app · corrida 4

> 2026-12-09 09:42, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_lpg.py 4`. Cada servidor y cada worker: --cpuset-cpus 0-1 --memory 1g. Postgres 18.7 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 10 %.

Orden de esta corrida: Laravel Go → Octane + FrankenPHP → PHP-FPM + nginx


## 1b · Construir (constructores con --cpuset-cpus 0-3: 4 CPU; cachés de paquetes ya llenas)

PHP: `composer install --no-dev -o --classmap-authoritative && php artisan optimize` sin vendor/; «tras cambiar» = solo `php artisan optimize`. Go: `go build` con `go clean -cache` antes (como en golandia 1087); «tras cambiar» = una línea de comentario al final del handler/controlador.

| framework | producción en limpio s | tras cambiar s | paquetes/módulos |
|---|---:|---:|---:|
| Laravel Go | 19.0 | 0.22 | 116 |
| Laravel PHP | 1.8 | 0.10 | 81 |

## 0 · Base de datos: mismo Postgres, una base cada uno, migrada por su propia app

- Laravel Go (tienda_go): tablas avisos, cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, productos, sessions, users; productos 10000
- Octane + FrankenPHP (tienda_oct): tablas avisos, cache, cache_locks, failed_jobs, job_batches, jobs, migrations, password_reset_tokens, personal_access_tokens, productos, sessions, users; productos 10000
- PHP-FPM + nginx (tienda_fpm): tablas avisos, cache, cache_locks, failed_jobs, job_batches, jobs, migrations, password_reset_tokens, personal_access_tokens, productos, sessions, users; productos 10000
- columnas de productos: PHP `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone` · Go `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone`

## 1 · Imagen y app en disco

| servidor | imagen MB (comprimida) | /srv en disco MB | CPU que ve (nproc) | versión |
|---|---:|---:|---:|---|
| Laravel Go | 56 | 52 | 2 | Laravel Go go1.27.5 go.laravel.com v0.3.0 |
| Octane + FrankenPHP | 219 | 52 | 2 | Laravel Framework 13.46.0 · FrankenPHP v1.14.1 PHP 8.6.0 Caddy v2.11 |
| PHP-FPM + nginx | 190 | 52 | 2 | Laravel Framework 13.46.0 · PHP 8.6.0 (cli) (built: Nov 24 2026 04:19:52) (ZTS) |

## 2 · Arranque, memoria y carga

| servidor | vuelta | ruta | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 1 | hola | 93227 | 195 | 2483 | 16 | 0 | 15.04 | 99.4 |
| Laravel Go | 1 | producto | 43301 | 533 | 3592 | 154 | 0 | 15.48 | 129.0 |
| Laravel Go | 1 | crear | 8428 | 2778 | 15316 | 172 | 0 | 15.63 | 96.2 |
| Laravel Go | 1 | invalido | 27307 | 884 | 4958 | 256 | 0 | 15.91 | 163.2 |
| Laravel Go | 1 | avisar | 12200 | 2407 | 5626 | 33 | 0 | 15.33 | 92.6 |
| Laravel Go | 1 | cola (4 workers) | 855 trabajos/s | — | — | — | 20000 en cola | — | 31 |
| Laravel Go | 2 | hola | 94729 | 201 | 2305 | 16 | 0 | 15.38 | 101.7 |
| Laravel Go | 2 | producto | 41848 | 532 | 4687 | 154 | 0 | 15.14 | 129.2 |
| Laravel Go | 2 | crear | 11800 | 2505 | 6093 | 172 | 0 | 15.96 | 115.4 |
| Laravel Go | 2 | invalido | 28979 | 841 | 4230 | 256 | 0 | 15.72 | 155.5 |
| Laravel Go | 2 | avisar | 12623 | 2337 | 5216 | 33 | 0 | 15.25 | 99.4 |
| Laravel Go | 2 | cola (4 workers) | 862 trabajos/s | — | — | — | 20000 en cola | — | 32 |
| Laravel Go | 3 | hola | 98270 | 189 | 2338 | 16 | 0 | 14.53 | 100.7 |
| Laravel Go | 3 | producto | 43826 | 525 | 3702 | 154 | 0 | 15.17 | 126.2 |
| Laravel Go | 3 | crear | 11463 | 2580 | 5917 | 172 | 0 | 16.15 | 118.4 |
| Laravel Go | 3 | invalido | 28680 | 852 | 4205 | 256 | 0 | 17.02 | 157.2 |
| Laravel Go | 3 | avisar | 12793 | 2269 | 5606 | 33 | 0 | 15.69 | 98.6 |
| Laravel Go | 3 | cola (4 workers) | 849 trabajos/s | — | — | — | 20000 en cola | — | 32 |
| Laravel Go | — | cola (1 worker) | 434 trabajos/s | — | — | — | 10000 en cola | — | 21 |
<!-- go últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->
| Octane + FrankenPHP | 1 | hola | 4588 | 6909 | 14322 | 16 | 0 | 119.32 | 181.7 |
| Octane + FrankenPHP | 1 | producto | 2452 | 12860 | 17590 | 168 | 0 | 114.8 | 183.3 |
| Octane + FrankenPHP | 1 | crear | 1242 | 25444 | 32571 | 172 | 0 | 113.21 | 160.6 |
| Octane + FrankenPHP | 1 | invalido | 1689 | 18753 | 24332 | 256 | 0 | 114.11 | 186.9 |
| Octane + FrankenPHP | 1 | avisar | 1574 | 20019 | 26252 | 33 | 0 | 129.85 | 155.2 |
| Octane + FrankenPHP | 1 | cola (4 workers) | 614 trabajos/s | — | — | — | 20000 en cola | — | 91 |
| Octane + FrankenPHP | 2 | hola | 4828 | 6540 | 13753 | 16 | 0 | 125.84 | 183.5 |
| Octane + FrankenPHP | 2 | producto | 2326 | 13158 | 24752 | 168 | 0 | 114.17 | 178.1 |
| Octane + FrankenPHP | 2 | crear | 1279 | 24684 | 31544 | 172 | 0 | 112.99 | 159.8 |
| Octane + FrankenPHP | 2 | invalido | 1782 | 17794 | 22879 | 256 | 0 | 114.24 | 186.3 |
| Octane + FrankenPHP | 2 | avisar | 1632 | 19258 | 25407 | 33 | 0 | 129.07 | 150.9 |
| Octane + FrankenPHP | 2 | cola (4 workers) | 623 trabajos/s | — | — | — | 20000 en cola | — | 89 |
| Octane + FrankenPHP | 3 | hola | 4605 | 6887 | 14076 | 16 | 0 | 126.43 | 181.3 |
| Octane + FrankenPHP | 3 | producto | 2450 | 12876 | 17266 | 168 | 0 | 114.46 | 183.4 |
| Octane + FrankenPHP | 3 | crear | 1273 | 24816 | 32113 | 172 | 0 | 113.5 | 160.8 |
| Octane + FrankenPHP | 3 | invalido | 1747 | 18070 | 24782 | 256 | 0 | 113.65 | 186.8 |
| Octane + FrankenPHP | 3 | avisar | 1556 | 19383 | 45505 | 33 | 0 | 129.89 | 145.5 |
| Octane + FrankenPHP | 3 | cola (4 workers) | 645 trabajos/s | — | — | — | 20000 en cola | — | 87 |
| Octane + FrankenPHP | — | cola (1 worker) | 236 trabajos/s | — | — | — | 10000 en cola | — | 26 |
<!-- octane últimas líneas del log: WARN  HTTP/2 skipped because it requires TLS. / WARN  HTTP/3 skipped because it requires TLS. -->
| PHP-FPM + nginx | 1 | hola | 1883 | 16465 | 30651 | 16 | 0 | 149.62 | 198.3 |
| PHP-FPM + nginx | 1 | producto | 1093 | 28826 | 44008 | 168 | 0 | 150.03 | 198.8 |
| PHP-FPM + nginx | 1 | crear | 855 | 36997 | 52700 | 172 | 0 | 149.97 | 196.6 |
| PHP-FPM + nginx | 1 | invalido | 970 | 32476 | 49311 | 256 | 0 | 150.41 | 198.9 |
| PHP-FPM + nginx | 1 | avisar | 852 | 34170 | 78809 | 33 | 0 | 150.42 | 196.5 |
| PHP-FPM + nginx | 1 | cola (4 workers) | 645 trabajos/s | — | — | — | 20000 en cola | — | 92 |
| PHP-FPM + nginx | 2 | hola | 1826 | 16882 | 30394 | 16 | 0 | 150.74 | 198.8 |
| PHP-FPM + nginx | 2 | producto | 1033 | 30602 | 45379 | 168 | 0 | 150.86 | 199.0 |
| PHP-FPM + nginx | 2 | crear | 726 | 42143 | 96531 | 172 | 0 | 150.8 | 197.7 |
| PHP-FPM + nginx | 2 | invalido | 908 | 34221 | 70903 | 256 | 0 | 151.03 | 199.1 |
| PHP-FPM + nginx | 2 | avisar | 922 | 34143 | 51306 | 33 | 0 | 151.04 | 197.7 |
| PHP-FPM + nginx | 2 | cola (4 workers) | 605 trabajos/s | — | — | — | 20000 en cola | — | 94 |
| PHP-FPM + nginx | 3 | hola | 1861 | 16590 | 30321 | 16 | 0 | 151.19 | 198.5 |
| PHP-FPM + nginx | 3 | producto | 1047 | 30034 | 46038 | 168 | 0 | 151.33 | 198.8 |
| PHP-FPM + nginx | 3 | crear | 811 | 38645 | 59263 | 172 | 0 | 151.47 | 197.9 |
| PHP-FPM + nginx | 3 | invalido | 943 | 33059 | 54761 | 256 | 0 | 151.39 | 199.0 |
| PHP-FPM + nginx | 3 | avisar | 985 | 32076 | 46976 | 33 | 0 | 151.08 | 197.2 |
| PHP-FPM + nginx | 3 | cola (4 workers) | 625 trabajos/s | — | — | — | 20000 en cola | — | 89 |
| PHP-FPM + nginx | — | cola (1 worker) | 191 trabajos/s | — | — | — | 10000 en cola | — | 27 |
<!-- fpm últimas líneas del log: [09-Dec-2026 14:52:35] NOTICE: fpm is running, pid 8 / [09-Dec-2026 14:52:35] NOTICE: ready to handle connections -->

## 3 · ¿Llegaron al mismo estado?

- Laravel Go: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}` · /api/hola → `{"hola":"mundo"}`
- Octane + FrankenPHP: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00.000000Z","updated_at":"2026-12-06T12:00:00.000000Z"}` · /api/hola → `{"hola":"mundo"}`
- PHP-FPM + nginx: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00.000000Z","updated_at":"2026-12-06T12:00:00.000000Z"}` · /api/hola → `{"hola":"mundo"}`
- antes de medir: el producto 42 (comparando la fecha, no los microsegundos) y `{"hola":"mundo"}` iguales en los tres (comprobado; si no, para)
- al terminar, base de Laravel Go: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- al terminar, base de Octane + FrankenPHP: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- al terminar, base de PHP-FPM + nginx: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- las tres bases terminaron IGUAL: 72000 productos (10.000 + 2000 + 3×20000 creados), 72000 avisos, 0 trabajos en cola, 0 fallidos

## Resumen (mediana de 3 vueltas)

| servidor | ruta | peticiones/s | p50 µs | p99 µs | CPU s por 10.000 peticiones |
|---|---|---:|---:|---:|---:|
| Laravel Go | hola | 94729 | 195 | 2338 | 0.107 |
| Octane + FrankenPHP | hola | 4605 | 6887 | 14076 | 3.937 |
| PHP-FPM + nginx | hola | 1861 | 16590 | 30394 | 10.664 |
| Laravel Go | producto | 43301 | 532 | 3702 | 0.298 |
| Octane + FrankenPHP | producto | 2450 | 12876 | 17590 | 7.485 |
| PHP-FPM + nginx | producto | 1047 | 30034 | 45379 | 18.979 |
| Laravel Go | crear | 11463 | 2580 | 6093 | 1.033 |
| Octane + FrankenPHP | crear | 1273 | 24816 | 32113 | 12.632 |
| PHP-FPM + nginx | crear | 811 | 38645 | 59263 | 24.396 |
| Laravel Go | invalido | 28680 | 852 | 4230 | 0.548 |
| Octane + FrankenPHP | invalido | 1747 | 18070 | 24332 | 10.690 |
| PHP-FPM + nginx | invalido | 943 | 33059 | 54761 | 21.099 |
| Laravel Go | avisar | 12623 | 2337 | 5606 | 0.771 |
| Octane + FrankenPHP | avisar | 1574 | 19383 | 26252 | 9.350 |
| PHP-FPM + nginx | avisar | 922 | 34143 | 51306 | 21.453 |

| servidor | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola trabajos/s (4 workers, mediana) | cola trabajos/s (1 worker) | imagen MB | /srv MB | construir en limpio s | tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 177 | 5.99 | 17.02 | 855 | 434 | 56 | 52 | 19.0 | 0.22 |
| Octane + FrankenPHP | 496 | 110.43 | 129.89 | 623 | 236 | 219 | 52 | 1.8 | 0.10 |
| PHP-FPM + nginx | 305 | 101.43 | 151.47 | 625 | 191 | 190 | 52 | 1.8 | 0.10 |

> Terminó 2026-12-09 10:04. Producir vivo al terminar: ninguno. CPU de Windows: 3 %.
