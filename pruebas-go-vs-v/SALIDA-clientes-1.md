# SALIDA-clientes — golandia 1015 (V), medición 1

> 2026-12-02 17:30, candado tomado. Regenerable con `python investigacion/diag_clientes_2026_12_02.py v 1`. Servidor con 2 CPU y 1 GiB; /trabajo?n=20000; cada medida 15 s tras 5 s de calentamiento; memoria = docker stats al final.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.17 1.07 1.45 10/515 6`
- contenedores ajenos en marcha: ninguno

| servidor | clientes | pet/s | p50 | memoria al final |
|---|---:|---:|---:|---:|
| go | 1 | 292 | 3.4 ms | 7 MiB |
| go | 2 | 426 | 4.5 ms | 8 MiB |
| go | 4 | 449 | 8.1 ms | 16 MiB |
| go | 16 | 483 | 25.9 ms | 19 MiB |
| v -prod, 1 hilo | 1 | 371 | 2.4 ms | 79 MiB |
| v -prod, 1 hilo | 2 | 657 | 2.6 ms | 95 MiB |
| v -prod, 1 hilo | 4 | 647 | 3.3 ms | 104 MiB |
| v -prod, 1 hilo | 16 | 270 | 79.8 ms | 153 MiB |
| v -prod, 2 hilos | 1 | 372 | 2.4 ms | 79 MiB |
| v -prod, 2 hilos | 2 | 649 | 2.5 ms | 87 MiB |
| v -prod, 2 hilos | 4 | 651 | 3.2 ms | 104 MiB |
| v -prod, 2 hilos | 16 | 271 | 79.5 ms | 153 MiB |
| v -prod, 4 hilos | 1 | 370 | 2.4 ms | 79 MiB |
| v -prod, 4 hilos | 2 | 648 | 2.6 ms | 87 MiB |
| v -prod, 4 hilos | 4 | 654 | 3.2 ms | 103 MiB |
| v -prod, 4 hilos | 16 | 295 | 76.4 ms | 153 MiB |

