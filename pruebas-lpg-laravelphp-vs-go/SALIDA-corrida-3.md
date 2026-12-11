# Laravel PHP contra Laravel Go · la misma app · corrida 3

> 2026-12-09 09:17, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_lpg.py 3`. Cada servidor y cada worker: --cpuset-cpus 0-1 --memory 1g. Postgres 18.7 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 3 %.

Orden de esta corrida: PHP-FPM + nginx → Octane + FrankenPHP → Laravel Go


## 1b · Construir (constructores con --cpuset-cpus 0-3: 4 CPU; cachés de paquetes ya llenas)

PHP: `composer install --no-dev -o --classmap-authoritative && php artisan optimize` sin vendor/; «tras cambiar» = solo `php artisan optimize`. Go: `go build` con `go clean -cache` antes (como en golandia 1087); «tras cambiar» = una línea de comentario al final del handler/controlador.

| framework | producción en limpio s | tras cambiar s | paquetes/módulos |
|---|---:|---:|---:|
| Laravel PHP | 1.7 | 0.09 | 81 |
| Laravel Go | 20.7 | 0.24 | 116 |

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
| PHP-FPM + nginx | 1 | hola | 1749 | 17126 | 36652 | 16 | 0 | 150.77 | 198.1 |
| PHP-FPM + nginx | 1 | producto | 962 | 32898 | 49693 | 168 | 0 | 150.89 | 199.0 |
| PHP-FPM + nginx | 1 | crear | 703 | 45163 | 64696 | 172 | 0 | 150.75 | 197.3 |
| PHP-FPM + nginx | 1 | invalido | 823 | 38379 | 56765 | 256 | 0 | 151.44 | 198.9 |
| PHP-FPM + nginx | 1 | avisar | 793 | 39863 | 58095 | 33 | 0 | 151.15 | 198.1 |
| PHP-FPM + nginx | 1 | cola (4 workers) | 560 trabajos/s | — | — | — | 20000 en cola | — | 106 |
| PHP-FPM + nginx | 2 | hola | 1547 | 19356 | 38482 | 16 | 0 | 151.62 | 198.7 |
| PHP-FPM + nginx | 2 | producto | 852 | 36723 | 59015 | 168 | 0 | 151.82 | 199.2 |
| PHP-FPM + nginx | 2 | crear | 596 | 52638 | 80390 | 172 | 0 | 151.54 | 198.3 |
| PHP-FPM + nginx | 2 | invalido | 757 | 41205 | 67983 | 256 | 0 | 151.79 | 199.2 |
| PHP-FPM + nginx | 2 | avisar | 719 | 43605 | 67214 | 33 | 0 | 151.64 | 198.1 |
| PHP-FPM + nginx | 2 | cola (4 workers) | 520 trabajos/s | — | — | — | 20000 en cola | — | 111 |
| PHP-FPM + nginx | 3 | hola | 1485 | 19536 | 41803 | 16 | 0 | 151.96 | 198.8 |
| PHP-FPM + nginx | 3 | producto | 851 | 36915 | 57648 | 168 | 0 | 152.16 | 198.9 |
| PHP-FPM + nginx | 3 | crear | 632 | 49632 | 73254 | 172 | 0 | 152.34 | 198.4 |
| PHP-FPM + nginx | 3 | invalido | 1002 | 31078 | 52328 | 256 | 0 | 152.47 | 198.8 |
| PHP-FPM + nginx | 3 | avisar | 1027 | 30706 | 45240 | 33 | 0 | 152.02 | 196.6 |
| PHP-FPM + nginx | 3 | cola (4 workers) | 622 trabajos/s | — | — | — | 20000 en cola | — | 91 |
| PHP-FPM + nginx | — | cola (1 worker) | 200 trabajos/s | — | — | — | 10000 en cola | — | 28 |
<!-- fpm últimas líneas del log: [09-Dec-2026 14:17:59] NOTICE: fpm is running, pid 8 / [09-Dec-2026 14:17:59] NOTICE: ready to handle connections -->
| Octane + FrankenPHP | 1 | hola | 4600 | 6870 | 14373 | 16 | 0 | 120.3 | 183.2 |
| Octane + FrankenPHP | 1 | producto | 2409 | 13058 | 18316 | 168 | 0 | 115.88 | 184.5 |
| Octane + FrankenPHP | 1 | crear | 1288 | 24369 | 32983 | 172 | 0 | 115.01 | 157.3 |
| Octane + FrankenPHP | 1 | invalido | 1703 | 18457 | 26398 | 256 | 0 | 115.93 | 186.9 |
| Octane + FrankenPHP | 1 | avisar | 1538 | 20245 | 31010 | 33 | 0 | 131.09 | 153.1 |
| Octane + FrankenPHP | 1 | cola (4 workers) | 595 trabajos/s | — | — | — | 20000 en cola | — | 94 |
| Octane + FrankenPHP | 2 | hola | 3745 | 8413 | 17632 | 16 | 0 | 129.2 | 182.1 |
| Octane + FrankenPHP | 2 | producto | 1926 | 16403 | 23037 | 168 | 0 | 115.87 | 186.4 |
| Octane + FrankenPHP | 2 | crear | 1029 | 30626 | 40505 | 172 | 0 | 115.64 | 166.1 |
| Octane + FrankenPHP | 2 | invalido | 1402 | 22554 | 31001 | 256 | 0 | 115.85 | 189.6 |
| Octane + FrankenPHP | 2 | avisar | 1328 | 23569 | 33172 | 33 | 0 | 131.39 | 160.2 |
| Octane + FrankenPHP | 2 | cola (4 workers) | 563 trabajos/s | — | — | — | 20000 en cola | — | 102 |
| Octane + FrankenPHP | 3 | hola | 4019 | 7869 | 16238 | 16 | 0 | 127.55 | 186.7 |
| Octane + FrankenPHP | 3 | producto | 2089 | 15118 | 20816 | 168 | 0 | 116.68 | 185.7 |
| Octane + FrankenPHP | 3 | crear | 1135 | 28089 | 36898 | 172 | 0 | 115.81 | 165.5 |
| Octane + FrankenPHP | 3 | invalido | 1786 | 17718 | 23289 | 256 | 0 | 115.85 | 185.8 |
| Octane + FrankenPHP | 3 | avisar | 1635 | 19284 | 24524 | 33 | 0 | 131.87 | 150.2 |
| Octane + FrankenPHP | 3 | cola (4 workers) | 637 trabajos/s | — | — | — | 20000 en cola | — | 86 |
| Octane + FrankenPHP | — | cola (1 worker) | 228 trabajos/s | — | — | — | 10000 en cola | — | 26 |
<!-- octane últimas líneas del log: WARN  HTTP/2 skipped because it requires TLS. / WARN  HTTP/3 skipped because it requires TLS. -->
| Laravel Go | 1 | hola | 92348 | 207 | 2802 | 16 | 0 | 14.93 | 113.3 |
| Laravel Go | 1 | producto | 45055 | 512 | 3406 | 154 | 0 | 15.09 | 139.4 |
| Laravel Go | 1 | crear | 11086 | 2655 | 6192 | 172 | 0 | 15.7 | 119.0 |
| Laravel Go | 1 | invalido | 27902 | 876 | 4177 | 256 | 0 | 15.54 | 162.7 |
| Laravel Go | 1 | avisar | 12634 | 2325 | 5568 | 33 | 0 | 15.34 | 100.1 |
| Laravel Go | 1 | cola (4 workers) | 804 trabajos/s | — | — | — | 20000 en cola | — | 31 |
| Laravel Go | 2 | hola | 91041 | 207 | 2316 | 16 | 0 | 15.2 | 111.7 |
| Laravel Go | 2 | producto | 45196 | 521 | 2786 | 154 | 0 | 15.41 | 137.4 |
| Laravel Go | 2 | crear | 10831 | 2746 | 6249 | 172 | 0 | 16.14 | 121.1 |
| Laravel Go | 2 | invalido | 27682 | 874 | 4954 | 256 | 0 | 15.78 | 159.7 |
| Laravel Go | 2 | avisar | 11866 | 2436 | 6449 | 33 | 0 | 15.22 | 93.2 |
| Laravel Go | 2 | cola (4 workers) | 833 trabajos/s | — | — | — | 20000 en cola | — | 32 |
| Laravel Go | 3 | hola | 91497 | 203 | 2601 | 16 | 0 | 15.02 | 118.2 |
| Laravel Go | 3 | producto | 37714 | 558 | 4927 | 154 | 0 | 16.9 | 147.9 |
| Laravel Go | 3 | crear | 10990 | 2688 | 6727 | 172 | 0 | 16.06 | 123.9 |
| Laravel Go | 3 | invalido | 27227 | 876 | 4965 | 256 | 0 | 16.83 | 162.4 |
| Laravel Go | 3 | avisar | 12561 | 2344 | 5450 | 33 | 0 | 15.18 | 100.9 |
| Laravel Go | 3 | cola (4 workers) | 772 trabajos/s | — | — | — | 20000 en cola | — | 33 |
| Laravel Go | — | cola (1 worker) | 443 trabajos/s | — | — | — | 10000 en cola | — | 21 |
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
| PHP-FPM + nginx | hola | 1547 | 19356 | 38482 | 12.840 |
| Octane + FrankenPHP | hola | 4019 | 7869 | 16238 | 4.646 |
| Laravel Go | hola | 91497 | 207 | 2601 | 0.123 |
| PHP-FPM + nginx | producto | 852 | 36723 | 57648 | 23.374 |
| Octane + FrankenPHP | producto | 2089 | 15118 | 20816 | 8.890 |
| Laravel Go | producto | 45055 | 521 | 3406 | 0.309 |
| PHP-FPM + nginx | crear | 632 | 49632 | 73254 | 31.404 |
| Octane + FrankenPHP | crear | 1135 | 28089 | 36898 | 14.583 |
| Laravel Go | crear | 10990 | 2688 | 6249 | 1.118 |
| PHP-FPM + nginx | invalido | 823 | 38379 | 56765 | 24.175 |
| Octane + FrankenPHP | invalido | 1703 | 18457 | 26398 | 10.977 |
| Laravel Go | invalido | 27682 | 876 | 4954 | 0.583 |
| PHP-FPM + nginx | avisar | 793 | 39863 | 58095 | 24.967 |
| Octane + FrankenPHP | avisar | 1538 | 20245 | 31010 | 9.953 |
| Laravel Go | avisar | 12561 | 2344 | 5568 | 0.792 |

| servidor | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola trabajos/s (4 workers, mediana) | cola trabajos/s (1 worker) | imagen MB | /srv MB | construir en limpio s | tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PHP-FPM + nginx | 356 | 101.62 | 152.47 | 560 | 200 | 190 | 52 | 1.7 | 0.09 |
| Octane + FrankenPHP | 518 | 112.72 | 131.87 | 595 | 228 | 219 | 52 | 1.7 | 0.09 |
| Laravel Go | 156 | 6.24 | 16.9 | 804 | 443 | 56 | 52 | 20.7 | 0.24 |

> Terminó 2026-12-09 09:42. Producir vivo al terminar: ninguno. CPU de Windows: 8 %.
