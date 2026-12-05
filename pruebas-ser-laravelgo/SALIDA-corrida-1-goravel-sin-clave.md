# Laravel Go contra Laravel PHP, Goravel y net/http · corrida 1

> 2026-12-03 16:08, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_lg.py 1`. Cada servidor: --cpuset-cpus 0-1 --memory 1g. Postgres 18.6 en CPU 8-11; cliente en CPU 4-7, 32 a la vez. Ajenos: ninguno; CPU de Windows: 7 %.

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
| Laravel Go | 33.6 | 1.50 | 116 | 30 |
| Goravel | 55.2 | 1.79 | 240 | 58 |
| net/http + pgx | 11.4 | 0.35 | 16 | 1 |

Orden de esta corrida: goravel → php → nethttp → laravelgo

## 2 · Arranque, memoria y carga

| servidor | vuelta | endpoint | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
