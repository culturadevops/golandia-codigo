# ¿Por qué Python es lento? · corrida 1

> 2026-12-11 13:27, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 1`. Orden: Python primero. CPU de Windows: 4 %; procesos Unity/Carrera: 0.


## D · Multiplicar matrices 1000×1000 (float64) · --cpuset-cpus 0-3 --memory 1g · un núcleo de cálculo

<!-- ruido D: CPU de Windows 0 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: numpy → puro → go

| variante | mediana s | todas (s) | suma de C |
|---|---:|---|---:|
| Python 3.15.3 + numpy (A @ B, BLAS, 1 hilo) | 0.0274 | 0.0288 · 0.0273 · 0.0275 · 0.0274 · 0.0274 | 5141138000 |
| Python 3.15.3 puro (3 bucles, 1 vez) | 20.9080 | 20.9080 | 5141138000 |
| Go 1.27.5 a mano (3 bucles, sin biblioteca) | 0.2727 | 0.2747 · 0.2727 · 0.2719 · 0.2728 · 0.2676 | 5141138000 |

Las tres dan la misma suma (comprobado; si no, para).

> Terminó 2026-12-11 13:28. Producir vivo al terminar: ninguno. CPU de Windows: 4 %; procesos Unity/Carrera: 0.
