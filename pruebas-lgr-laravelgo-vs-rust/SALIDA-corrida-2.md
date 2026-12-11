# Laravel Go vs Laravel Rust · la misma app · corrida 2

> 2026-12-06 19:22, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_lgr.py 2`. Cada servidor y cada worker: --cpuset-cpus 0-1 --memory 1g. Postgres 18.7 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 12 %.

Orden de esta corrida: Laravel Rust → Laravel Go


## 1b · Compilar (constructor gl-lgr-constructor:1, --cpuset-cpus 0-3: 4 CPU; dependencias ya descargadas)

Go: `go build` (con `go clean -cache` antes). Rust: `cargo build --release` y `cargo build` (dev, lo que usa `laravel dev`), borrando target/ y ~/.cargo/build antes. «Tras cambiar» = una línea de comentario al final del handler.

| framework | release en limpio s | release tras cambiar s | dev en limpio s | dev tras cambiar s | módulos/crates |
|---|---:|---:|---:|---:|---:|
| Laravel Rust | 143.5 | 5.48 | 47.0 | 1.23 | 448 |
| Laravel Go | 20.5 | 0.24 | — | — | 116 |

## 0 · Base de datos: mismo Postgres, una base cada uno, migrada por su propio binario

- Laravel Rust (tienda_rs): tablas avisos, cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, productos, sessions, users; productos 10000
- Laravel Go (tienda_go): tablas avisos, cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, productos, sessions, users; productos 10000
- columnas de productos: Go `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone` · Rust `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone`

## 1 · Imagen y binario

| framework | imagen MB (comprimida) | binario MB | CPU que ve (nproc) | versión |
|---|---:|---:|---:|---|
| Laravel Rust | 50 | 60.1 | 2 | Laravel for Rust 0.2.0 |
| Laravel Go | 56 | 52.8 | 2 |  |

## 2 · Arranque, memoria y carga

| framework | vuelta | ruta | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Laravel Rust | 1 | hola | 153513 | 151 | 1012 | 16 | 0 | 27.16 | 96.5 |
| Laravel Rust | 1 | producto | 60812 | 476 | 1343 | 154 | 0 | 27.57 | 155.2 |
| Laravel Rust | 1 | crear | 12217 | 2524 | 3856 | 172 | 0 | 28.22 | 102.6 |
| Laravel Rust | 1 | invalido | 36188 | 756 | 3706 | 256 | 0 | 27.44 | 172.0 |
| Laravel Rust | 1 | avisar | 11552 | 2629 | 4518 | 33 | 0 | 28.19 | 101.4 |
| Laravel Rust | 1 | cola (worker --concurrency=4) | 612 trabajos/s | — | — | — | 20000 en cola | — | 27 |
| Laravel Rust | 2 | hola | 181585 | 129 | 856 | 16 | 0 | 28.05 | 90.5 |
| Laravel Rust | 2 | producto | 65024 | 457 | 1117 | 154 | 0 | 27.86 | 147.2 |
| Laravel Rust | 2 | crear | 12031 | 2568 | 3923 | 172 | 0 | 29.03 | 100.5 |
| Laravel Rust | 2 | invalido | 43667 | 703 | 1374 | 256 | 0 | 29.06 | 160.3 |
| Laravel Rust | 2 | avisar | 12347 | 2464 | 4100 | 33 | 0 | 29.61 | 101.8 |
| Laravel Rust | 2 | cola (worker --concurrency=4) | 824 trabajos/s | — | — | — | 20000 en cola | — | 34 |
| Laravel Rust | 3 | hola | 172422 | 137 | 873 | 16 | 0 | 29.48 | 96.3 |
| Laravel Rust | 3 | producto | 64266 | 460 | 1149 | 154 | 0 | 29.1 | 149.5 |
| Laravel Rust | 3 | crear | 11499 | 2575 | 6628 | 172 | 0 | 29.95 | 108.8 |
| Laravel Rust | 3 | invalido | 38399 | 772 | 1800 | 256 | 0 | 30.29 | 166.4 |
| Laravel Rust | 3 | avisar | 11676 | 2597 | 4816 | 33 | 0 | 30.07 | 104.1 |
| Laravel Rust | 3 | cola (worker --concurrency=4) | 803 trabajos/s | — | — | — | 20000 en cola | — | 34 |
| Laravel Rust | — | cola (worker --concurrency=1, por defecto) | 341 trabajos/s | — | — | — | 10000 en cola | — | 14 |
<!-- rust últimas líneas del log: Server running at `http://0.0.0.0:8000`. Press Ctrl+C to stop. -->
| Laravel Go | 1 | hola | 81412 | 221 | 2822 | 16 | 0 | 15.42 | 96.9 |
| Laravel Go | 1 | producto | 38105 | 635 | 3223 | 154 | 0 | 15.64 | 158.5 |
| Laravel Go | 1 | crear | 8879 | 3435 | 7715 | 172 | 0 | 17.5 | 151.3 |
| Laravel Go | 1 | invalido | 12141 | 2533 | 7448 | 256 | 0 | 18.58 | 175.9 |
| Laravel Go | 1 | avisar | 11866 | 2481 | 5602 | 33 | 0 | 17.32 | 105.5 |
| Laravel Go | 1 | cola (worker --concurrency=4) | 722 trabajos/s | — | — | — | 20000 en cola | — | 39 |
| Laravel Go | 2 | hola | 82886 | 246 | 2320 | 16 | 0 | 15.63 | 111.2 |
| Laravel Go | 2 | producto | 35561 | 658 | 4231 | 154 | 0 | 16.05 | 156.0 |
| Laravel Go | 2 | crear | 8385 | 3627 | 8298 | 172 | 0 | 17.68 | 153.8 |
| Laravel Go | 2 | invalido | 11581 | 2651 | 7385 | 256 | 0 | 20.2 | 175.8 |
| Laravel Go | 2 | avisar | 11602 | 2543 | 5986 | 33 | 0 | 15.96 | 110.6 |
| Laravel Go | 2 | cola (worker --concurrency=4) | 687 trabajos/s | — | — | — | 20000 en cola | — | 40 |
| Laravel Go | 3 | hola | 80843 | 249 | 2626 | 16 | 0 | 16.49 | 113.1 |
| Laravel Go | 3 | producto | 34060 | 696 | 4454 | 154 | 0 | 17.14 | 153.8 |
| Laravel Go | 3 | crear | 7912 | 3843 | 8889 | 172 | 0 | 17.42 | 156.3 |
| Laravel Go | 3 | invalido | 10290 | 2917 | 8951 | 256 | 0 | 19.53 | 176.3 |
| Laravel Go | 3 | avisar | 11278 | 2605 | 6445 | 33 | 0 | 16.05 | 120.3 |
| Laravel Go | 3 | cola (worker --concurrency=4) | 566 trabajos/s | — | — | — | 20000 en cola | — | 35 |
| Laravel Go | — | cola (worker --concurrency=1, por defecto) | 407 trabajos/s | — | — | — | 10000 en cola | — | 24 |
<!-- go últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->

## 3 · ¿Llegaron al mismo estado?

- Laravel Rust: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}` · /api/hola → `{"hola":"mundo"}`
- Laravel Go: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}` · /api/hola → `{"hola":"mundo"}`
- antes de medir: el producto 42 y `{"hola":"mundo"}` idénticos en los dos (comprobado; si no, para)
- al terminar, base de Laravel Rust: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- al terminar, base de Laravel Go: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- las dos bases terminaron IGUAL: 72000 productos (10.000 + 2000 + 3×20000 creados), 72000 avisos, 0 trabajos en cola, 0 fallidos

## Resumen (mediana de 3 vueltas)

| framework | ruta | peticiones/s | p50 µs | p99 µs | CPU s por 10.000 peticiones |
|---|---|---:|---:|---:|---:|
| Laravel Rust | hola | 172422 | 137 | 873 | 0.056 |
| Laravel Go | hola | 81412 | 246 | 2626 | 0.134 |
| Laravel Rust | producto | 64266 | 460 | 1149 | 0.233 |
| Laravel Go | producto | 35561 | 658 | 4231 | 0.439 |
| Laravel Rust | crear | 12031 | 2568 | 3923 | 0.840 |
| Laravel Go | crear | 8385 | 3627 | 8298 | 1.834 |
| Laravel Rust | invalido | 38399 | 756 | 1800 | 0.433 |
| Laravel Go | invalido | 11581 | 2651 | 7448 | 1.518 |
| Laravel Rust | avisar | 11676 | 2597 | 4518 | 0.878 |
| Laravel Go | avisar | 11602 | 2543 | 5986 | 0.953 |

| framework | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola trabajos/s (conc. 4, mediana) | cola trabajos/s (conc. 1) | imagen MB | binario MB | compilar release limpio s | release tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Laravel Rust | 175 | 18.27 | 30.29 | 803 | 341 | 50 | 60.1 | 143.5 | 5.48 |
| Laravel Go | 164 | 6.45 | 20.2 | 687 | 407 | 56 | 52.8 | 20.5 | 0.24 |

> Terminó 2026-12-06 19:32. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
