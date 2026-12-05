# Laravel Go contra Laravel PHP, Goravel y net/http · corrida 3

> 2026-12-03 16:20, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_lg.py 3`. Cada servidor: --cpuset-cpus 0-1 --memory 1g. Postgres 18.6 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 13 %.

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
| Laravel Go | 32.4 | 1.42 | 116 | 30 |
| Goravel | 54.0 | 1.71 | 240 | 58 |
| net/http + pgx | 11.1 | 0.34 | 16 | 1 |

Orden de esta corrida: nethttp → laravelgo → goravel → php

## 2 · Arranque, memoria y carga

| servidor | vuelta | endpoint | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| net/http + pgx | 1 | hola | 166865 | 130 | 914 | 17 | 0 | 10.51 | 85.6 |
| net/http + pgx | 1 | tarea | 82824 | 313 | 1283 | 139 | 0 | 10.29 | 96.6 |
| net/http + pgx | 2 | hola | 158912 | 132 | 968 | 17 | 0 | 10.42 | 89.3 |
| net/http + pgx | 2 | tarea | 81515 | 316 | 1302 | 139 | 0 | 10.68 | 92.5 |
| net/http + pgx | 3 | hola | 160427 | 133 | 976 | 17 | 0 | 10.56 | 86.7 |
| net/http + pgx | 3 | tarea | 80201 | 324 | 1348 | 139 | 0 | 10.24 | 97.6 |
<!-- nethttp últimas líneas del log:  -->
| Laravel Go | 1 | hola | 88560 | 218 | 2472 | 16 | 0 | 15.32 | 113.0 |
| Laravel Go | 1 | tarea | 40290 | 581 | 3944 | 138 | 0 | 16.71 | 134.8 |
| Laravel Go | 2 | hola | 83946 | 240 | 2728 | 16 | 0 | 14.59 | 116.5 |
| Laravel Go | 2 | tarea | 42057 | 545 | 4321 | 138 | 0 | 14.82 | 133.7 |
| Laravel Go | 3 | hola | 83568 | 240 | 2695 | 16 | 0 | 15.07 | 105.2 |
| Laravel Go | 3 | tarea | 42034 | 556 | 3710 | 138 | 0 | 14.61 | 134.5 |
<!-- laravelgo últimas líneas del log: Server running at `http://[::]:8000`. Press Ctrl+C to stop. -->
| Goravel | 1 | hola | 81370 | 257 | 2807 | 16 | 0 | 18.2 | 109.6 |
| Goravel | 1 | tarea | 29482 | 816 | 4245 | 138 | 0 | 17.18 | 148.5 |
| Goravel | 2 | hola | 82126 | 255 | 2757 | 16 | 0 | 17.3 | 112.2 |
| Goravel | 2 | tarea | 29877 | 808 | 4264 | 138 | 0 | 17.57 | 157.6 |
| Goravel | 3 | hola | 83159 | 256 | 2801 | 16 | 0 | 17.88 | 112.5 |
| Goravel | 3 | tarea | 29828 | 823 | 3852 | 138 | 0 | 19.66 | 149.3 |
<!-- goravel últimas líneas del log: [32m[HTTP] Listening on: http://0.0.0.0:8000[0m -->
| Laravel PHP + Octane | 1 | hola | 4568 | 6939 | 14304 | 16 | 0 | 96.74 | 185.3 |
| Laravel PHP + Octane | 1 | tarea | 2423 | 13026 | 17258 | 140 | 0 | 93.55 | 184.1 |
| Laravel PHP + Octane | 2 | hola | 4497 | 7021 | 14779 | 16 | 0 | 91.62 | 184.3 |
| Laravel PHP + Octane | 2 | tarea | 2422 | 13051 | 17158 | 140 | 0 | 94.05 | 184.0 |
| Laravel PHP + Octane | 3 | hola | 4533 | 6964 | 14491 | 16 | 0 | 91.79 | 184.1 |
| Laravel PHP + Octane | 3 | tarea | 2421 | 13066 | 17132 | 140 | 0 | 93.82 | 183.0 |
<!-- php últimas líneas del log: WARN  HTTP/2 skipped because it requires TLS. / WARN  HTTP/3 skipped because it requires TLS. -->

## 3 · Lo que responde cada uno (GET /api/tareas/42 y /api/hola)

- Laravel Go: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:20:26.10044Z","updated_at":"2026-12-03T21:20:26.10044Z"}` · `{"hola":"mundo"}`
- Goravel: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:20:26.10044Z","updated_at":"2026-12-03T21:20:26.10044Z"}` · `{"hola":"mundo"}`
- Laravel PHP + Octane: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:20:26.100440Z","updated_at":"2026-12-03T21:20:26.100440Z"}` · `{"hola":"mundo"}`
- net/http + pgx: `{"id":42,"titulo":"tarea 42","estado":"pendiente","created_at":"2026-12-03T21:20:26.10044Z","updated_at":"2026-12-03T21:20:26.10044Z"}` · `{"hola":"mundo"}`

## Resumen (mediana de 3 vueltas)

| servidor | arranque ms | memoria en reposo MiB | hola req/s | tarea req/s | tarea p99 µs | memoria máx bajo carga MiB | imagen MB | binario MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Laravel Go | 174 | 5.5 | 83946 | 42034 | 3944 | 16.71 | 55 | 52.6 |
| Goravel | 199 | 10.17 | 82126 | 29828 | 4245 | 19.66 | 68 | 87.9 |
| Laravel PHP + Octane | 464 | 89.59 | 4533 | 2422 | 17158 | 96.74 | 244 | — |
| net/http + pgx | 147 | 2.91 | 160427 | 81515 | 1302 | 10.68 | 38 | 16.0 |

> Terminó 2026-12-03 16:25. Producir vivo al terminar: ninguno. CPU de Windows: 3 %.
