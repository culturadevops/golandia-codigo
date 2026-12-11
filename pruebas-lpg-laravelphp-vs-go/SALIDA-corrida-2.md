# Laravel PHP contra Laravel Go · la misma app · corrida 2

> 2026-12-09 08:39, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_lpg.py 2`. Cada servidor y cada worker: --cpuset-cpus 0-1 --memory 1g. Postgres 18.7 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 43 %.

Orden de esta corrida: Laravel Go → Octane + FrankenPHP → PHP-FPM + nginx


## 1b · Construir (constructores con --cpuset-cpus 0-3: 4 CPU; cachés de paquetes ya llenas)

PHP: `composer install --no-dev -o --classmap-authoritative && php artisan optimize` sin vendor/; «tras cambiar» = solo `php artisan optimize`. Go: `go build` con `go clean -cache` antes (como en golandia 1087); «tras cambiar» = una línea de comentario al final del handler/controlador.

| framework | producción en limpio s | tras cambiar s | paquetes/módulos |
|---|---:|---:|---:|
| Laravel Go | 22.8 | 0.26 | 116 |
| Laravel PHP | 1.8 | 0.11 | 81 |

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
| Laravel Go | 1 | hola | 74910 | 259 | 2898 | 16 | 0 | 15.1 | 116.9 |
| Laravel Go | 1 | producto | 30512 | 768 | 5077 | 154 | 0 | 15.51 | 143.5 |
| Laravel Go | 1 | crear | 9772 | 2924 | 8202 | 172 | 0 | 15.95 | 138.9 |
| Laravel Go | 1 | invalido | 21090 | 1204 | 5426 | 256 | 0 | 16.06 | 169.0 |
| Laravel Go | 1 | avisar | 11825 | 2457 | 5662 | 33 | 0 | 15.34 | 111.5 |
| Laravel Go | 1 | cola (4 workers) | 794 trabajos/s | — | — | — | 20000 en cola | — | 40 |
| Laravel Go | 2 | hola | 70918 | 256 | 3249 | 16 | 0 | 15.25 | 119.7 |
| Laravel Go | 2 | producto | 30634 | 784 | 4642 | 154 | 0 | 15.18 | 143.6 |
| Laravel Go | 2 | crear | 9606 | 3038 | 7574 | 172 | 0 | 16.2 | 142.0 |
| Laravel Go | 2 | invalido | 18856 | 1344 | 6243 | 256 | 0 | 16.39 | 160.8 |
| Laravel Go | 2 | avisar | 11227 | 2604 | 6126 | 33 | 0 | 16.22 | 121.5 |
| Laravel Go | 2 | cola (4 workers) | 755 trabajos/s | — | — | — | 20000 en cola | — | 38 |
| Laravel Go | 3 | hola | 70902 | 255 | 3154 | 16 | 0 | 14.98 | 124.1 |
| Laravel Go | 3 | producto | 30499 | 781 | 4590 | 154 | 0 | 15.53 | 157.7 |
| Laravel Go | 3 | crear | 9808 | 2940 | 7651 | 172 | 0 | 16.05 | 142.6 |
| Laravel Go | 3 | invalido | 18436 | 1344 | 6612 | 256 | 0 | 16.2 | 163.2 |
| Laravel Go | 3 | avisar | 10804 | 2690 | 6704 | 33 | 0 | 16.11 | 123.3 |
| Laravel Go | 3 | cola (4 workers) | 827 trabajos/s | — | — | — | 20000 en cola | — | 42 |
| Laravel Go | — | cola (1 worker) | 394 trabajos/s | — | — | — | 10000 en cola | — | 27 |
<!-- go últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->
| Octane + FrankenPHP | 1 | hola | 3630 | 8634 | 18472 | 16 | 0 | 118.72 | 185.7 |
| Octane + FrankenPHP | 1 | producto | 1719 | 18432 | 26067 | 168 | 0 | 114.22 | 187.9 |
| Octane + FrankenPHP | 1 | crear | 890 | 35413 | 48176 | 172 | 0 | 113.47 | 170.9 |
| Octane + FrankenPHP | 1 | invalido | 1220 | 25695 | 36805 | 256 | 0 | 114.5 | 189.6 |
| Octane + FrankenPHP | 1 | avisar | 1114 | 28301 | 38812 | 33 | 0 | 130.02 | 165.7 |
| Octane + FrankenPHP | 1 | cola (4 workers) | 502 trabajos/s | — | — | — | 20000 en cola | — | 114 |
| Octane + FrankenPHP | 2 | hola | 4859 | 6503 | 13407 | 16 | 0 | 126.29 | 182.6 |
| Octane + FrankenPHP | 2 | producto | 2396 | 12975 | 21162 | 168 | 0 | 114.68 | 182.9 |
| Octane + FrankenPHP | 2 | crear | 1269 | 24731 | 34022 | 172 | 0 | 113.84 | 158.0 |
| Octane + FrankenPHP | 2 | invalido | 1766 | 17893 | 24017 | 256 | 0 | 113.72 | 187.2 |
| Octane + FrankenPHP | 2 | avisar | 1393 | 21859 | 35448 | 33 | 0 | 129.66 | 145.2 |
| Octane + FrankenPHP | 2 | cola (4 workers) | 556 trabajos/s | — | — | — | 20000 en cola | — | 94 |
| Octane + FrankenPHP | 3 | hola | 4514 | 7017 | 14525 | 16 | 0 | 126.19 | 184.1 |
| Octane + FrankenPHP | 3 | producto | 2407 | 13046 | 18140 | 168 | 0 | 114.55 | 184.5 |
| Octane + FrankenPHP | 3 | crear | 1181 | 25911 | 51454 | 172 | 0 | 113.5 | 152.6 |
| Octane + FrankenPHP | 3 | invalido | 1719 | 18394 | 24358 | 256 | 0 | 114.32 | 187.5 |
| Octane + FrankenPHP | 3 | avisar | 1574 | 19898 | 28054 | 33 | 0 | 129.43 | 154.4 |
| Octane + FrankenPHP | 3 | cola (4 workers) | 632 trabajos/s | — | — | — | 20000 en cola | — | 90 |
| Octane + FrankenPHP | — | cola (1 worker) | 197 trabajos/s | — | — | — | 10000 en cola | — | 25 |
<!-- octane últimas líneas del log: WARN  HTTP/2 skipped because it requires TLS. / WARN  HTTP/3 skipped because it requires TLS. -->
| PHP-FPM + nginx | 1 | hola | 1846 | 16800 | 30561 | 16 | 0 | 148.15 | 198.5 |
| PHP-FPM + nginx | 1 | producto | 1079 | 29158 | 45446 | 168 | 0 | 148.42 | 198.9 |
| PHP-FPM + nginx | 1 | crear | 769 | 40679 | 64628 | 172 | 0 | 148.69 | 197.5 |
| PHP-FPM + nginx | 1 | invalido | 856 | 35491 | 65903 | 256 | 0 | 148.88 | 199.1 |
| PHP-FPM + nginx | 1 | avisar | 692 | 45200 | 70319 | 33 | 0 | 148.66 | 197.2 |
| PHP-FPM + nginx | 1 | cola (4 workers) | 526 trabajos/s | — | — | — | 20000 en cola | — | 112 |
| PHP-FPM + nginx | 2 | hola | 1436 | 20588 | 41659 | 16 | 0 | 149.24 | 197.0 |
| PHP-FPM + nginx | 2 | producto | 1011 | 29786 | 55731 | 168 | 0 | 148.86 | 198.9 |
| PHP-FPM + nginx | 2 | crear | 860 | 36902 | 51015 | 172 | 0 | 148.89 | 197.8 |
| PHP-FPM + nginx | 2 | invalido | 1015 | 31116 | 46309 | 256 | 0 | 149.3 | 198.7 |
| PHP-FPM + nginx | 2 | avisar | 1015 | 31151 | 45125 | 33 | 0 | 149.11 | 197.1 |
| PHP-FPM + nginx | 2 | cola (4 workers) | 558 trabajos/s | — | — | — | 20000 en cola | — | 105 |
| PHP-FPM + nginx | 3 | hola | 1333 | 21381 | 47559 | 16 | 0 | 149.51 | 198.1 |
| PHP-FPM + nginx | 3 | producto | 751 | 41133 | 71126 | 168 | 0 | 149.2 | 199.4 |
| PHP-FPM + nginx | 3 | crear | 615 | 51745 | 82903 | 172 | 0 | 149.21 | 197.8 |
| PHP-FPM + nginx | 3 | invalido | 725 | 43043 | 68199 | 256 | 0 | 149.84 | 199.3 |
| PHP-FPM + nginx | 3 | avisar | 725 | 43365 | 65937 | 33 | 0 | 149.82 | 198.3 |
| PHP-FPM + nginx | 3 | cola (4 workers) | 540 trabajos/s | — | — | — | 20000 en cola | — | 109 |
| PHP-FPM + nginx | — | cola (1 worker) | 176 trabajos/s | — | — | — | 10000 en cola | — | 32 |
<!-- fpm últimas líneas del log: [09-Dec-2026 13:51:42] NOTICE: fpm is running, pid 7 / [09-Dec-2026 13:51:42] NOTICE: ready to handle connections -->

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
| Laravel Go | hola | 70918 | 256 | 3154 | 0.169 |
| Octane + FrankenPHP | hola | 4514 | 7017 | 14525 | 4.079 |
| PHP-FPM + nginx | hola | 1436 | 20588 | 41659 | 13.718 |
| Laravel Go | producto | 30512 | 781 | 4642 | 0.470 |
| Octane + FrankenPHP | producto | 2396 | 13046 | 21162 | 7.664 |
| PHP-FPM + nginx | producto | 1011 | 29786 | 55731 | 19.680 |
| Laravel Go | crear | 9772 | 2940 | 7651 | 1.454 |
| Octane + FrankenPHP | crear | 1181 | 25911 | 48176 | 12.923 |
| PHP-FPM + nginx | crear | 769 | 40679 | 64628 | 25.690 |
| Laravel Go | invalido | 18856 | 1344 | 6243 | 0.853 |
| Octane + FrankenPHP | invalido | 1719 | 18394 | 24358 | 10.907 |
| PHP-FPM + nginx | invalido | 856 | 35491 | 65903 | 23.247 |
| Laravel Go | avisar | 11227 | 2604 | 6126 | 1.082 |
| Octane + FrankenPHP | avisar | 1393 | 21859 | 35448 | 10.422 |
| PHP-FPM + nginx | avisar | 725 | 43365 | 65937 | 27.347 |

| servidor | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola trabajos/s (4 workers, mediana) | cola trabajos/s (1 worker) | imagen MB | /srv MB | construir en limpio s | tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 169 | 6.0 | 16.39 | 794 | 394 | 56 | 52 | 22.8 | 0.26 |
| Octane + FrankenPHP | 488 | 109.43 | 130.02 | 556 | 197 | 219 | 52 | 1.8 | 0.11 |
| PHP-FPM + nginx | 338 | 101.56 | 149.84 | 540 | 176 | 190 | 52 | 1.8 | 0.11 |

> Terminó 2026-12-09 09:05. Producir vivo al terminar: ninguno. CPU de Windows: 59 %.
