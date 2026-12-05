# SALIDA-clientes — golandia 1015 (V), medición 2

> 2026-12-02 17:36, candado tomado. Regenerable con `python investigacion/diag_clientes_2026_12_02.py v 2`. Servidor con 2 CPU y 1 GiB; /trabajo?n=20000; cada medida 15 s tras 5 s de calentamiento; memoria = docker stats al final.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `2.83 2.41 1.91 25/524 6`
- contenedores ajenos en marcha: ninguno

| servidor | clientes | pet/s | p50 | memoria al final |
|---|---:|---:|---:|---:|
| go | 1 | 292 | 3.4 ms | 6 MiB |
| go | 2 | 424 | 4.6 ms | 8 MiB |
| go | 4 | 450 | 8.1 ms | 19 MiB |
| go | 16 | 481 | 26.3 ms | 13 MiB |
| v -prod, 1 hilo | 1 | 366 | 2.4 ms | 71 MiB |
| v -prod, 1 hilo | 2 | 643 | 2.5 ms | 87 MiB |
| v -prod, 1 hilo | 4 | 707 | 3.1 ms | 95 MiB |
| v -prod, 1 hilo | 16 | 313 | 24.0 ms | 136 MiB |
| v -prod, 2 hilos | 1 | 367 | 2.4 ms | 79 MiB |
| v -prod, 2 hilos | 2 | 641 | 2.5 ms | 87 MiB |
| v -prod, 2 hilos | 4 | 707 | 3.2 ms | 95 MiB |
| v -prod, 2 hilos | 16 | 254 | 82.8 ms | 153 MiB |
| v -prod, 4 hilos | 1 | 369 | 2.4 ms | 79 MiB |
| v -prod, 4 hilos | 2 | 639 | 2.6 ms | 87 MiB |
| v -prod, 4 hilos | 4 | 658 | 3.3 ms | 104 MiB |
| v -prod, 4 hilos | 16 | 355 | 22.9 ms | 136 MiB |

