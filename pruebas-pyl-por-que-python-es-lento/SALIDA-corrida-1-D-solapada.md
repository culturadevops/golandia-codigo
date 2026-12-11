# ¿Por qué Python es lento? · corrida 1

> 2026-12-09 11:32, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 1`. Orden: Python primero. CPU de Windows: 2 %; procesos Unity/Carrera: 0.


## D · Multiplicar matrices 1000×1000 (float64) · --cpuset-cpus 0-3 --memory 1g · un núcleo de cálculo

<!-- ruido D: CPU de Windows 10 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: numpy → puro → go

| variante | mediana s | todas (s) | suma de C |
|---|---:|---|---:|
| Python 3.15.3 + numpy (A @ B, BLAS, 1 hilo) | 0.0276 | 0.0293 · 0.0282 · 0.0276 · 0.0272 · 0.0270 | 5141138000 |
| Python 3.15.3 puro (3 bucles, 1 vez) | 20.7914 | 20.7914 | 5141138000 |
| Go 1.27.5 a mano (3 bucles, sin biblioteca) | 0.2913 | 0.2904 · 0.2965 · 0.2913 · 0.2931 · 0.2784 | 5141138000 |

Las tres dan la misma suma (comprobado; si no, para).

> Terminó 2026-12-09 11:33. Producir vivo al terminar: ninguno. CPU de Windows: 8 %; procesos Unity/Carrera: 0.
