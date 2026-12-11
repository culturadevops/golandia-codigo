# ¿Por qué Python es lento? · corrida 2

> 2026-12-11 13:30, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 2`. Orden: Go primero. CPU de Windows: 8 %; procesos Unity/Carrera: 0.


## D · Multiplicar matrices 1000×1000 (float64) · --cpuset-cpus 0-3 --memory 1g · un núcleo de cálculo

<!-- ruido D: CPU de Windows 3 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: go → puro → numpy

| variante | mediana s | todas (s) | suma de C |
|---|---:|---|---:|
| Go 1.27.5 a mano (3 bucles, sin biblioteca) | 0.2768 | 0.2806 · 0.2768 · 0.2753 · 0.2773 · 0.2734 | 5141138000 |
| Python 3.15.3 puro (3 bucles, 1 vez) | 20.8483 | 20.8483 | 5141138000 |
| Python 3.15.3 + numpy (A @ B, BLAS, 1 hilo) | 0.0273 | 0.0283 · 0.0272 · 0.0273 · 0.0279 · 0.0272 | 5141138000 |

Las tres dan la misma suma (comprobado; si no, para).

> Terminó 2026-12-11 13:31. Producir vivo al terminar: ninguno. CPU de Windows: 2 %; procesos Unity/Carrera: 0.
