# ¿Por qué Python es lento? · corrida 2

> 2026-12-09 11:12, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 2`. Orden: Go primero. CPU de Windows: 0 %; procesos Unity/Carrera: 0.


## A · CPU en un hilo: trabajo(0, 1,500,000) · --cpuset-cpus 0-3 --memory 1g · calentamiento + 2, mediana

<!-- ruido A: CPU de Windows 5 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: go → py → py-jit0 → py-jit1 → py-ft → numpy

| variante | resultado | mediana s | ns por vuelta | todas (s) | GIL | JIT activo |
|---|---:|---:|---:|---|---|---|
| Go 1.27.5 | 2999999 | 0.0009 | 0.59 | 0.0009 · 0.0009 | — | — |
| Python 3.15.3 (imagen oficial) | 2999999 | 0.0639 | 42.57 | 0.0618 · 0.0659 | True | False |
| CPython 3.15.3 compilado con JIT, JIT apagado | 2999999 | 0.0635 | 42.35 | 0.0622 · 0.0648 | True | False |
| CPython 3.15.3 compilado con JIT, PYTHON_JIT=1 | 2999999 | 0.0551 | 36.71 | 0.0547 · 0.0554 | True | True |
| CPython 3.15.3 free-threaded (sin GIL) | 2999999 | 0.0577 | 38.50 | 0.0591 · 0.0564 | False | False |
| Python 3.15.3 + numpy (bucle en C) | 2999999 | 0.0112 | 7.47 | 0.0138 · 0.0085 | — | — |

Todas dan el mismo resultado (comprobado; si no, para).

## B · Hilos de CPU: el mismo trabajo(0, 1,500,000) repartido en 1, 2 y 4 hilos · 4 CPU · mediana de 1

<!-- ruido B: CPU de Windows 2 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: go → py → py-ft → py-ft-gil

| variante | GIL | 1 hilo s | 2 hilos s | 4 hilos s | acelera con 4 (×) | resultado |
|---|---|---:|---:|---:|---:|---:|
| Go 1.27.5, gorrutinas | — | 0.001 | 0.001 | 0.000 | 3.80 | 2999999 |
| Python 3.15.3 oficial (con GIL) | True | 0.063 | 0.062 | 0.062 | 1.02 | 2999999 |
| CPython 3.15.3 free-threaded, PYTHON_GIL=0 | False | 0.057 | 0.030 | 0.015 | 3.74 | 2999999 |
| el mismo free-threaded con PYTHON_GIL=1 | True | 0.058 | 0.059 | 0.058 | 1.00 | 2999999 |

> Terminó 2026-12-09 11:13. Producir vivo al terminar: ninguno. CPU de Windows: 1 %; procesos Unity/Carrera: 0.
