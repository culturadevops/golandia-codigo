# Laravel Go contra Laravel PHP, Goravel y net/http · corrida 2

> 2026-12-03 16:15, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_lg.py 2`. Cada servidor: --cpuset-cpus 0-1 --memory 1g. Postgres 18.6 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 1 %.

## 0 · Base de datos

- tablas creadas por `./app migrate --force` de Laravel Go: cache, cache_locks, failed_jobs, job_batch_jobs, job_batches, jobs, migrations, sessions, tareas, users
- filas en tareas: 10000
<!-- migrate:  -->

## 1 · Imagen, binario y versiones

| servidor | imagen MB | binario MB | CPU que ve (nproc) |
|---|---:|---:|---:|
| Laravel Go | 55 | 52.6 | 2 |
| Goravel | 68 | 87.9 | 2 |
| Laravel PHP + Octane | 244 | — | 2 |
| net/http + pgx | 38 | 16.0 | 2 |

- PHP: Laravel Framework 13.45.0 · PHP 8.5.13 (cli) (built: Nov 24 2026 04:22:12) (ZTS) · 51M · 

## 1b · Compilar (golang:1.27, --cpus 2, módulos ya descargados)

| servidor | en limpio s | tras cambiar main.go s | módulos en el árbol | archivos .go |
|---|---:|---:|---:|---:|
| Laravel Go | 32.7 | 1.49 | 116 | 30 |
| Goravel | 54.4 | 1.73 | 240 | 58 |
| net/http + pgx | 11.1 | 0.33 | 16 | 1 |

Orden de esta corrida: php → nethttp → laravelgo → goravel

## 2 · Arranque, memoria y carga

| servidor | vuelta | endpoint | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Laravel PHP + Octane | 1 | hola | 4601 | 6904 | 14123 | 16 | 0 | 97.03 | 186.6 |
| Laravel PHP + Octane | 1 | tarea | 2407 | 13136 | 17228 | 140 | 0 | 93.54 | 183.6 |
| Laravel PHP + Octane | 2 | hola | 4608 | 6926 | 14097 | 16 | 0 | 92.41 | 185.8 |
| Laravel PHP + Octane | 2 | tarea | 2403 | 13164 | 17169 | 140 | 0 | 93.74 | 181.4 |
| Laravel PHP + Octane | 3 | hola | 4613 | 6864 | 14237 | 16 | 0 | 92.33 | 185.6 |
| Laravel PHP + Octane | 3 | tarea | 2404 | 13129 | 17946 | 140 | 0 | 93.84 | 182.8 |
<!-- php últimas líneas del log: WARN  HTTP/2 skipped because it requires TLS. / WARN  HTTP/3 skipped because it requires TLS. -->
| net/http + pgx | 1 | hola | 151840 | 139 | 1108 | 17 | 0 | 10.07 | 88.6 |
| net/http + pgx | 1 | tarea | 78250 | 332 | 1390 | 141 | 0 | 10.29 | 97.8 |
| net/http + pgx | 2 | hola | 161368 | 135 | 925 | 17 | 0 | 9.43 | 85.6 |
| net/http + pgx | 2 | tarea | 79158 | 331 | 1354 | 141 | 0 | 10.35 | 97.2 |
| net/http + pgx | 3 | hola | 157793 | 140 | 951 | 17 | 0 | 11.04 | 86.8 |
| net/http + pgx | 3 | tarea | 76781 | 335 | 1787 | 141 | 0 | 10.28 | 91.8 |
<!-- nethttp últimas líneas del log:  -->
| Laravel Go | 1 | hola | 88474 | 220 | 2553 | 16 | 0 | 14.75 | 120.5 |
| Laravel Go | 1 | tarea | 40824 | 571 | 3952 | 140 | 0 | 15.59 | 133.8 |
| Laravel Go | 2 | hola | 89181 | 228 | 2394 | 16 | 0 | 14.57 | 106.9 |
| Laravel Go | 2 | tarea | 41951 | 561 | 3495 | 140 | 0 | 15.18 | 134.2 |
| Laravel Go | 3 | hola | 87370 | 231 | 2477 | 16 | 0 | 14.47 | 109.1 |
| Laravel Go | 3 | tarea | 41974 | 561 | 3472 | 140 | 0 | 15.94 | 133.9 |
<!-- laravelgo últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->
| Goravel | 1 | hola | 81918 | 252 | 2725 | 16 | 0 | 16.66 | 113.6 |
| Goravel | 1 | tarea | 29353 | 822 | 4373 | 140 | 0 | 16.92 | 150.5 |
| Goravel | 2 | hola | 80570 | 261 | 2809 | 16 | 0 | 16.84 | 115.8 |
| Goravel | 2 | tarea | 29716 | 810 | 4124 | 140 | 0 | 17.59 | 148.6 |
| Goravel | 3 | hola | 82239 | 252 | 2784 | 16 | 0 | 16.41 | 114.7 |
| Goravel | 3 | tarea | 30491 | 805 | 3615 | 140 | 0 | 18.25 | 146.6 |
<!-- goravel últimas líneas del log: [32m[HTTP] Listening on: http://0.0.0.0:8000[0m -->

## 3 · Lo que responde cada uno (GET /api/tareas/42 y /api/hola)

- Laravel Go: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:15:07.786998Z","updated_at":"2026-12-03T21:15:07.786998Z"}` · `{"hola":"mundo"}`
- Goravel: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:15:07.786998Z","updated_at":"2026-12-03T21:15:07.786998Z"}` · `{"hola":"mundo"}`
- Laravel PHP + Octane: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:15:07.786998Z","updated_at":"2026-12-03T21:15:07.786998Z"}` · `{"hola":"mundo"}`
- net/http + pgx: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:15:07.786998Z","updated_at":"2026-12-03T21:15:07.786998Z"}` · `{"hola":"mundo"}`

## Resumen (mediana de 3 vueltas)

| servidor | arranque ms | memoria en reposo MiB | hola req/s | tarea req/s | tarea p99 µs | memoria máx bajo carga MiB | imagen MB | binario MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 170 | 5.76 | 88474 | 41951 | 3495 | 15.94 | 55 | 52.6 |
| Goravel | 198 | 9.4 | 81918 | 29716 | 4124 | 18.25 | 68 | 87.9 |
| Laravel PHP + Octane | 412 | 93.8 | 4608 | 2404 | 17228 | 97.03 | 244 | — |
| net/http + pgx | 147 | 3.02 | 157793 | 78250 | 1390 | 11.04 | 38 | 16.0 |

> Terminó 2026-12-03 16:20. Producir vivo al terminar: ninguno. CPU de Windows: 1 %.
