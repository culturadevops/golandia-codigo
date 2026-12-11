# Laravel PHP contra Laravel Go · la misma app · corrida 1

> 2026-12-09 08:13, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_lpg.py 1`. Cada servidor y cada worker: --cpuset-cpus 0-1 --memory 1g. Postgres 18.7 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 45 %.

Orden de esta corrida: PHP-FPM + nginx → Octane + FrankenPHP → Laravel Go


## 1b · Construir (constructores con --cpuset-cpus 0-3: 4 CPU; cachés de paquetes ya llenas)

PHP: `composer install --no-dev -o --classmap-authoritative && php artisan optimize` sin vendor/; «tras cambiar» = solo `php artisan optimize`. Go: `go build` con `go clean -cache` antes (como en golandia 1087); «tras cambiar» = una línea de comentario al final del handler/controlador.

| framework | producción en limpio s | tras cambiar s | paquetes/módulos |
|---|---:|---:|---:|
| Laravel PHP | 2.0 | 0.13 | 81 |
| Laravel Go | 25.4 | 0.24 | 116 |

## 0 · Base de datos: mismo Postgres, una base cada uno, migrada por su propia app

- PHP-FPM + nginx (tienda_fpm): tablas avisos, cache, cache_locks, failed_jobs, job_batches, jobs, migrations, password_reset_tokens, personal_access_tokens, productos, sessions, users; productos 10000
- Octane + FrankenPHP (tienda_oct): tablas avisos, cache, cache_locks, failed_jobs, job_batches, jobs, migrations, password_reset_tokens, personal_access_tokens, productos, sessions, users; productos 10000
- Laravel Go (tienda_go): tablas avisos, cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, productos, sessions, users; productos 10000
- columnas de productos: PHP `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone` · Go `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone`

## 1 · Imagen y app en disco

| servidor | imagen MB (comprimida) | /srv en disco MB | CPU que ve (nproc) | versión |
|---|---:|---:|---:|---|
| PHP-FPM + nginx | 190 | 52 | 2 | Laravel Framework 13.46.0 · PHP 8.6.0 (cli) (built: Nov 24 2026 04:19:52) (ZTS) |
| Octane + FrankenPHP | 219 | 52 | 2 | Laravel Framework 13.46.0 · FrankenPHP v1.14.1 PHP 8.6.0 Caddy v2.11 |
| Laravel Go | 56 | 52 | 2 | Laravel Go go1.27.5 go.laravel.com v0.3.0 |

## 2 · Arranque, memoria y carga

| servidor | vuelta | ruta | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| PHP-FPM + nginx | 1 | hola | 1382 | 21073 | 49893 | 16 | 0 | 149.4 | 198.7 |
| PHP-FPM + nginx | 1 | producto | 1012 | 30909 | 50210 | 168 | 0 | 149.95 | 198.9 |
| PHP-FPM + nginx | 1 | crear | 727 | 43523 | 61964 | 172 | 0 | 149.78 | 197.8 |
| PHP-FPM + nginx | 1 | invalido | 866 | 36130 | 54992 | 256 | 0 | 149.59 | 198.7 |
| PHP-FPM + nginx | 1 | avisar | 738 | 41743 | 79645 | 33 | 0 | 150.64 | 198.1 |
| PHP-FPM + nginx | 1 | cola (4 workers) | 515 trabajos/s | — | — | — | 20000 en cola | — | 112 |
| PHP-FPM + nginx | 2 | hola | 1457 | 20321 | 41473 | 16 | 0 | 150.24 | 198.7 |
| PHP-FPM + nginx | 2 | producto | 836 | 37571 | 58268 | 168 | 0 | 150.49 | 199.1 |
| PHP-FPM + nginx | 2 | crear | 631 | 50048 | 73456 | 172 | 0 | 150.15 | 198.6 |
| PHP-FPM + nginx | 2 | invalido | 750 | 41802 | 64970 | 256 | 0 | 150.37 | 199.3 |
| PHP-FPM + nginx | 2 | avisar | 731 | 42984 | 64419 | 33 | 0 | 150.43 | 196.7 |
| PHP-FPM + nginx | 2 | cola (4 workers) | 526 trabajos/s | — | — | — | 20000 en cola | — | 112 |
| PHP-FPM + nginx | 3 | hola | 1593 | 18263 | 42376 | 16 | 0 | 150.49 | 198.7 |
| PHP-FPM + nginx | 3 | producto | 942 | 33530 | 52734 | 168 | 0 | 150.83 | 199.1 |
| PHP-FPM + nginx | 3 | crear | 690 | 45879 | 64390 | 172 | 0 | 150.62 | 197.9 |
| PHP-FPM + nginx | 3 | invalido | 801 | 39400 | 57783 | 256 | 0 | 151.08 | 199.2 |
| PHP-FPM + nginx | 3 | avisar | 787 | 40193 | 58419 | 33 | 0 | 150.42 | 197.2 |
| PHP-FPM + nginx | 3 | cola (4 workers) | 555 trabajos/s | — | — | — | 20000 en cola | — | 108 |
| PHP-FPM + nginx | — | cola (1 worker) | 186 trabajos/s | — | — | — | 10000 en cola | — | 32 |
<!-- fpm últimas líneas del log: [09-Dec-2026 13:14:43] NOTICE: fpm is running, pid 8 / [09-Dec-2026 13:14:43] NOTICE: ready to handle connections -->
| Octane + FrankenPHP | 1 | hola | 4010 | 7878 | 16307 | 16 | 0 | 118.86 | 187.6 |
| Octane + FrankenPHP | 1 | producto | 2059 | 15339 | 20865 | 168 | 0 | 113.93 | 186.7 |
| Octane + FrankenPHP | 1 | crear | 1190 | 26410 | 36626 | 172 | 0 | 113.34 | 160.6 |
| Octane + FrankenPHP | 1 | invalido | 1753 | 18067 | 23279 | 256 | 0 | 114.31 | 186.2 |
| Octane + FrankenPHP | 1 | avisar | 1596 | 19731 | 25758 | 33 | 0 | 129.93 | 151.6 |
| Octane + FrankenPHP | 1 | cola (4 workers) | 591 trabajos/s | — | — | — | 20000 en cola | — | 96 |
| Octane + FrankenPHP | 2 | hola | 3888 | 8058 | 16888 | 16 | 0 | 127.82 | 186.2 |
| Octane + FrankenPHP | 2 | producto | 2054 | 15364 | 21041 | 168 | 0 | 114.47 | 185.1 |
| Octane + FrankenPHP | 2 | crear | 1062 | 29586 | 39778 | 172 | 0 | 113.87 | 166.2 |
| Octane + FrankenPHP | 2 | invalido | 1431 | 22044 | 29625 | 256 | 0 | 114.73 | 188.6 |
| Octane + FrankenPHP | 2 | avisar | 1344 | 23442 | 30632 | 33 | 0 | 129.56 | 161.0 |
| Octane + FrankenPHP | 2 | cola (4 workers) | 550 trabajos/s | — | — | — | 20000 en cola | — | 106 |
| Octane + FrankenPHP | 3 | hola | 4301 | 7245 | 15786 | 16 | 0 | 125.7 | 179.5 |
| Octane + FrankenPHP | 3 | producto | 2439 | 12616 | 19677 | 168 | 0 | 113.93 | 184.1 |
| Octane + FrankenPHP | 3 | crear | 1063 | 29519 | 39480 | 172 | 0 | 113.63 | 165.0 |
| Octane + FrankenPHP | 3 | invalido | 1441 | 21775 | 32766 | 256 | 0 | 114.98 | 188.1 |
| Octane + FrankenPHP | 3 | avisar | 1328 | 23685 | 32081 | 33 | 0 | 129.18 | 160.5 |
| Octane + FrankenPHP | 3 | cola (4 workers) | 554 trabajos/s | — | — | — | 20000 en cola | — | 105 |
| Octane + FrankenPHP | — | cola (1 worker) | 183 trabajos/s | — | — | — | 10000 en cola | — | 31 |
<!-- octane últimas líneas del log: WARN  HTTP/2 skipped because it requires TLS. / WARN  HTTP/3 skipped because it requires TLS. -->
| Laravel Go | 1 | hola | 94903 | 203 | 2250 | 16 | 0 | 15.63 | 107.7 |
| Laravel Go | 1 | producto | 44906 | 516 | 3437 | 154 | 0 | 15.53 | 124.0 |
| Laravel Go | 1 | crear | 9335 | 2699 | 14941 | 172 | 0 | 15.66 | 96.8 |
| Laravel Go | 1 | invalido | 27990 | 863 | 4572 | 256 | 0 | 16.6 | 159.8 |
| Laravel Go | 1 | avisar | 13011 | 2261 | 5093 | 33 | 0 | 15.64 | 104.3 |
| Laravel Go | 1 | cola (4 workers) | 799 trabajos/s | — | — | — | 20000 en cola | — | 34 |
| Laravel Go | 2 | hola | 90630 | 207 | 2541 | 16 | 0 | 15.68 | 107.6 |
| Laravel Go | 2 | producto | 41740 | 560 | 3332 | 154 | 0 | 16.29 | 139.1 |
| Laravel Go | 2 | crear | 11249 | 2647 | 6221 | 172 | 0 | 15.83 | 122.1 |
| Laravel Go | 2 | invalido | 24045 | 947 | 6405 | 256 | 0 | 15.78 | 163.6 |
| Laravel Go | 2 | avisar | 11953 | 2443 | 6119 | 33 | 0 | 15.11 | 98.8 |
| Laravel Go | 2 | cola (4 workers) | 807 trabajos/s | — | — | — | 20000 en cola | — | 37 |
| Laravel Go | 3 | hola | 72880 | 257 | 3111 | 16 | 0 | 14.17 | 117.9 |
| Laravel Go | 3 | producto | 31369 | 746 | 4805 | 154 | 0 | 15.08 | 155.3 |
| Laravel Go | 3 | crear | 10045 | 2919 | 6921 | 172 | 0 | 15.56 | 142.3 |
| Laravel Go | 3 | invalido | 20181 | 1257 | 5802 | 256 | 0 | 15.64 | 168.8 |
| Laravel Go | 3 | avisar | 11558 | 2538 | 5822 | 33 | 0 | 15.24 | 117.8 |
| Laravel Go | 3 | cola (4 workers) | 832 trabajos/s | — | — | — | 20000 en cola | — | 41 |
| Laravel Go | — | cola (1 worker) | 390 trabajos/s | — | — | — | 10000 en cola | — | 26 |
<!-- go últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->

## 3 · ¿Llegaron al mismo estado?

- PHP-FPM + nginx: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00.000000Z","updated_at":"2026-12-06T12:00:00.000000Z"}` · /api/hola → `{"hola":"mundo"}`
- Octane + FrankenPHP: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00.000000Z","updated_at":"2026-12-06T12:00:00.000000Z"}` · /api/hola → `{"hola":"mundo"}`
- Laravel Go: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}` · /api/hola → `{"hola":"mundo"}`
- antes de medir: el producto 42 (comparando la fecha, no los microsegundos) y `{"hola":"mundo"}` iguales en los tres (comprobado; si no, para)
- al terminar, base de PHP-FPM + nginx: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- al terminar, base de Octane + FrankenPHP: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- al terminar, base de Laravel Go: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- las tres bases terminaron IGUAL: 72000 productos (10.000 + 2000 + 3×20000 creados), 72000 avisos, 0 trabajos en cola, 0 fallidos

## Resumen (mediana de 3 vueltas)

| servidor | ruta | peticiones/s | p50 µs | p99 µs | CPU s por 10.000 peticiones |
|---|---|---:|---:|---:|---:|
| PHP-FPM + nginx | hola | 1457 | 20321 | 42376 | 13.640 |
| Octane + FrankenPHP | hola | 4010 | 7878 | 16307 | 4.678 |
| Laravel Go | hola | 90630 | 207 | 2541 | 0.119 |
| PHP-FPM + nginx | producto | 942 | 33530 | 52734 | 21.145 |
| Octane + FrankenPHP | producto | 2059 | 15339 | 20865 | 9.010 |
| Laravel Go | producto | 41740 | 560 | 3437 | 0.333 |
| PHP-FPM + nginx | crear | 690 | 45879 | 64390 | 28.698 |
| Octane + FrankenPHP | crear | 1063 | 29519 | 39480 | 15.522 |
| Laravel Go | crear | 10045 | 2699 | 6921 | 1.085 |
| PHP-FPM + nginx | invalido | 801 | 39400 | 57783 | 24.855 |
| Octane + FrankenPHP | invalido | 1441 | 21775 | 29625 | 13.049 |
| Laravel Go | invalido | 24045 | 947 | 5802 | 0.680 |
| PHP-FPM + nginx | avisar | 738 | 41743 | 64419 | 26.847 |
| Octane + FrankenPHP | avisar | 1344 | 23442 | 30632 | 11.981 |
| Laravel Go | avisar | 11953 | 2443 | 5822 | 0.827 |

| servidor | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola trabajos/s (4 workers, mediana) | cola trabajos/s (1 worker) | imagen MB | /srv MB | construir en limpio s | tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PHP-FPM + nginx | 365 | 101.2 | 151.08 | 526 | 186 | 190 | 52 | 2.0 | 0.13 |
| Octane + FrankenPHP | 535 | 108.95 | 129.93 | 554 | 183 | 219 | 52 | 2.0 | 0.13 |
| Laravel Go | 144 | 5.87 | 16.6 | 807 | 390 | 56 | 52 | 25.4 | 0.24 |

> Terminó 2026-12-09 08:39. Producir vivo al terminar: ninguno. CPU de Windows: 48 %.
