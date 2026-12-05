# SALIDA — extras: comandos de consola (golandia, Laravel Go)

> Corrida del 2026-12-03 16:26. Salida literal; imágenes gl-ser-lg-laravelgo:1 y gl-ser-lg-php:1 de pruebas_ser_lg.py.

```
$ ./app list | grep -c "^  [a-z]"          # Laravel Go v0.1.2 (no tiene list --raw)
47
$ ./app list | grep "^  make:"
  make:command          Create a command
  make:job              Create a queued job
  make:migration        Create a migration
$ php artisan list --raw | wc -l    # Laravel 13 + Octane
126
$ php artisan list --raw | grep -c "^make:"
37
$ ./app queue:work --help | head -12
Process jobs on the queue

Usage: app queue:work [OPTIONS] [CONNECTION]

Arguments:
  [CONNECTION]
          The connection to work; omit it for the default connection

Options:
      --concurrency <COUNT>
          The count of jobs to run at the same time

```
$ python derivados.py 2 3

## corrida 2 · CPU (s) por cada 10.000 peticiones, mediana de 3 vueltas

| servidor | hola | tarea |
|---|---:|---:|
| Laravel PHP + Octane | 4.032 | 7.604 |
| net/http + pgx | 0.055 | 0.123 |
| Laravel Go | 0.125 | 0.320 |
| Goravel | 0.139 | 0.500 |

## corrida 3 · CPU (s) por cada 10.000 peticiones, mediana de 3 vueltas

| servidor | hola | tarea |
|---|---:|---:|
| net/http + pgx | 0.054 | 0.117 |
| Laravel Go | 0.128 | 0.320 |
| Goravel | 0.135 | 0.504 |
| Laravel PHP + Octane | 4.061 | 7.597 |
