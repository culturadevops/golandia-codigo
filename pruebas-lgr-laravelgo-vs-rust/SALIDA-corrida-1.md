# Laravel Go vs Laravel Rust · la misma app · corrida 1

> 2026-12-06 19:12, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_lgr.py 1`. Cada servidor y cada worker: --cpuset-cpus 0-1 --memory 1g. Postgres 18.7 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 20 %.

Orden de esta corrida: Laravel Go → Laravel Rust


## 1b · Compilar (constructor gl-lgr-constructor:1, --cpuset-cpus 0-3: 4 CPU; dependencias ya descargadas)

Go: `go build` (con `go clean -cache` antes). Rust: `cargo build --release` y `cargo build` (dev, lo que usa `laravel dev`), borrando target/ y ~/.cargo/build antes. «Tras cambiar» = una línea de comentario al final del handler.

| framework | release en limpio s | release tras cambiar s | dev en limpio s | dev tras cambiar s | módulos/crates |
|---|---:|---:|---:|---:|---:|
| Laravel Go | 21.6 | 0.26 | — | — | 116 |
| Laravel Rust | 144.7 | 4.82 | 50.1 | 1.32 | 448 |

## 0 · Base de datos: mismo Postgres, una base cada uno, migrada por su propio binario

- Laravel Go (tienda_go): tablas avisos, cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, productos, sessions, users; productos 10000
- Laravel Rust (tienda_rs): tablas avisos, cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, productos, sessions, users; productos 10000
- columnas de productos: Go `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone` · Rust `id:bigint, nombre:character varying, sku:character varying, stock:integer, precio:numeric, created_at:timestamp without time zone, updated_at:timestamp without time zone`

## 1 · Imagen y binario

| framework | imagen MB (comprimida) | binario MB | CPU que ve (nproc) | versión |
|---|---:|---:|---:|---|
| Laravel Go | 56 | 52.8 | 2 |  |
| Laravel Rust | 50 | 60.1 | 2 | Laravel for Rust 0.2.0 |

## 2 · Arranque, memoria y carga

| framework | vuelta | ruta | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 1 | hola | 81896 | 240 | 2733 | 16 | 0 | 15.67 | 107.2 |
| Laravel Go | 1 | producto | 36205 | 653 | 3817 | 154 | 0 | 15.67 | 153.7 |
| Laravel Go | 1 | crear | 8536 | 3586 | 7787 | 172 | 0 | 17.43 | 157.3 |
| Laravel Go | 1 | invalido | 11895 | 2597 | 7203 | 256 | 0 | 21.37 | 170.1 |
| Laravel Go | 1 | avisar | 11709 | 2493 | 5790 | 33 | 0 | 16.62 | 106.2 |
| Laravel Go | 1 | cola (worker --concurrency=4) | 605 trabajos/s | — | — | — | 20000 en cola | — | 37 |
| Laravel Go | 2 | hola | 74377 | 256 | 2938 | 16 | 0 | 16.93 | 77.2 |
| Laravel Go | 2 | producto | 31969 | 705 | 4978 | 154 | 0 | 16.88 | 110.4 |
| Laravel Go | 2 | crear | 2402 | 4834 | 64666 | 172 | 0 | 17.96 | 52.1 |
| Laravel Go | 2 | invalido | 11347 | 2695 | 7603 | 256 | 0 | 19.79 | 161.4 |
| Laravel Go | 2 | avisar | 11993 | 2449 | 5893 | 33 | 0 | 15.86 | 105.9 |
| Laravel Go | 2 | cola (worker --concurrency=4) | 709 trabajos/s | — | — | — | 20000 en cola | — | 40 |
| Laravel Go | 3 | hola | 77911 | 238 | 3236 | 16 | 0 | 15.35 | 107.1 |
| Laravel Go | 3 | producto | 35560 | 669 | 3875 | 154 | 0 | 15.8 | 156.1 |
| Laravel Go | 3 | crear | 8573 | 3551 | 8107 | 172 | 0 | 17.51 | 154.4 |
| Laravel Go | 3 | invalido | 11854 | 2606 | 7146 | 256 | 0 | 19.0 | 171.7 |
| Laravel Go | 3 | avisar | 11609 | 2527 | 6138 | 33 | 0 | 15.63 | 109.1 |
| Laravel Go | 3 | cola (worker --concurrency=4) | 705 trabajos/s | — | — | — | 20000 en cola | — | 39 |
| Laravel Go | — | cola (worker --concurrency=1, por defecto) | 383 trabajos/s | — | — | — | 10000 en cola | — | 26 |
<!-- go últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->
| Laravel Rust | 1 | hola | 184019 | 130 | 839 | 16 | 0 | 25.93 | 44.0 |
| Laravel Rust | 1 | producto | 56496 | 477 | 2086 | 154 | 0 | 27.8 | 113.5 |
| Laravel Rust | 1 | crear | 11002 | 2534 | 19262 | 172 | 0 | 26.45 | 87.1 |
| Laravel Rust | 1 | invalido | 40970 | 712 | 2121 | 256 | 0 | 27.36 | 152.2 |
| Laravel Rust | 1 | avisar | 12796 | 2378 | 3782 | 33 | 0 | 27.01 | 103.8 |
| Laravel Rust | 1 | cola (worker --concurrency=4) | 816 trabajos/s | — | — | — | 20000 en cola | — | 32 |
| Laravel Rust | 2 | hola | 185963 | 126 | 836 | 16 | 0 | 25.74 | 86.8 |
| Laravel Rust | 2 | producto | 68128 | 440 | 1060 | 154 | 0 | 26.41 | 140.7 |
| Laravel Rust | 2 | crear | 12527 | 2430 | 3858 | 172 | 0 | 27.36 | 113.3 |
| Laravel Rust | 2 | invalido | 43941 | 695 | 1470 | 256 | 0 | 27.31 | 161.7 |
| Laravel Rust | 2 | avisar | 12894 | 2368 | 3640 | 33 | 0 | 27.43 | 99.1 |
| Laravel Rust | 2 | cola (worker --concurrency=4) | 813 trabajos/s | — | — | — | 20000 en cola | — | 33 |
| Laravel Rust | 3 | hola | 188256 | 126 | 836 | 16 | 0 | 25.85 | 85.8 |
| Laravel Rust | 3 | producto | 67267 | 441 | 1105 | 154 | 0 | 26.96 | 141.9 |
| Laravel Rust | 3 | crear | 12241 | 2515 | 3865 | 172 | 0 | 27.64 | 98.2 |
| Laravel Rust | 3 | invalido | 45834 | 669 | 1320 | 256 | 0 | 27.61 | 159.1 |
| Laravel Rust | 3 | avisar | 12665 | 2408 | 3833 | 33 | 0 | 27.64 | 97.2 |
| Laravel Rust | 3 | cola (worker --concurrency=4) | 850 trabajos/s | — | — | — | 20000 en cola | — | 33 |
| Laravel Rust | — | cola (worker --concurrency=1, por defecto) | 400 trabajos/s | — | — | — | 10000 en cola | — | 18 |
<!-- rust últimas líneas del log: Server running at `http://0.0.0.0:8000`. Press Ctrl+C to stop. -->

## 3 · ¿Llegaron al mismo estado?

- Laravel Go: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}` · /api/hola → `{"hola":"mundo"}`
- Laravel Rust: GET /api/productos/42 → `{"id":42,"nombre":"Producto 42","sku":"SKU-000042","stock":3,"precio":"24.00","created_at":"2026-12-06T12:00:00Z","updated_at":"2026-12-06T12:00:00Z"}` · /api/hola → `{"hola":"mundo"}`
- antes de medir: el producto 42 y `{"hola":"mundo"}` idénticos en los dos (comprobado; si no, para)
- al terminar, base de Laravel Go: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- al terminar, base de Laravel Rust: {'productos': 72000, 'avisos': 72000, 'jobs': 0, 'failed_jobs': 0, 'avisos_distintos': 10000}
- las dos bases terminaron IGUAL: 72000 productos (10.000 + 2000 + 3×20000 creados), 72000 avisos, 0 trabajos en cola, 0 fallidos

## Resumen (mediana de 3 vueltas)

| framework | ruta | peticiones/s | p50 µs | p99 µs | CPU s por 10.000 peticiones |
|---|---|---:|---:|---:|---:|
| Laravel Go | hola | 77911 | 240 | 2938 | 0.131 |
| Laravel Rust | hola | 185963 | 126 | 836 | 0.046 |
| Laravel Go | producto | 35560 | 669 | 3875 | 0.425 |
| Laravel Rust | producto | 67267 | 441 | 1105 | 0.207 |
| Laravel Go | crear | 8536 | 3586 | 8107 | 1.843 |
| Laravel Rust | crear | 12241 | 2515 | 3865 | 0.802 |
| Laravel Go | invalido | 11854 | 2606 | 7203 | 1.430 |
| Laravel Rust | invalido | 43941 | 695 | 1470 | 0.368 |
| Laravel Go | avisar | 11709 | 2493 | 5893 | 0.907 |
| Laravel Rust | avisar | 12796 | 2378 | 3782 | 0.769 |

| framework | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola trabajos/s (conc. 4, mediana) | cola trabajos/s (conc. 1) | imagen MB | binario MB | compilar release limpio s | release tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 288 | 6.48 | 21.37 | 705 | 383 | 56 | 52.8 | 21.6 | 0.26 |
| Laravel Rust | 158 | 17.89 | 27.8 | 816 | 400 | 50 | 60.1 | 144.7 | 4.82 |

> Terminó 2026-12-06 19:22. Producir vivo al terminar: ninguno. CPU de Windows: 17 %.
