# ¿Por qué Python es lento? · corrida 1

> 2026-12-09 11:16, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 1`. Orden: Python primero. CPU de Windows: 10 %; procesos Unity/Carrera: 0.


## A · CPU en un hilo: trabajo(0, 30,000,000) · --cpuset-cpus 0-3 --memory 1g · calentamiento + 5, mediana

<!-- ruido A: CPU de Windows 2 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: py → py-jit0 → py-jit1 → py-ft → numpy → go

| variante | resultado | mediana s | ns por vuelta | todas (s) | GIL | JIT activo |
|---|---:|---:|---:|---|---|---|
| Python 3.15.3 (imagen oficial) | 59999997 | 1.1993 | 39.98 | 1.2327 · 1.2008 · 1.1960 · 1.1977 · 1.1993 | True | False |
| CPython 3.15.3 compilado con JIT, JIT apagado | 59999997 | 1.2497 | 41.66 | 1.2501 · 1.2511 · 1.2497 · 1.2474 · 1.2438 | True | False |
| CPython 3.15.3 compilado con JIT, PYTHON_JIT=1 | 59999997 | 1.1152 | 37.17 | 1.1103 · 1.1192 · 1.1152 · 1.1128 · 1.1159 | True | True |
| CPython 3.15.3 free-threaded (sin GIL) | 59999997 | 1.1278 | 37.59 | 1.1293 · 1.1259 · 1.1278 · 1.1251 · 1.1292 | False | False |
| Python 3.15.3 + numpy (bucle en C) | 59999997 | 0.1463 | 4.88 | 0.2534 · 0.1460 · 0.1467 · 0.1450 · 0.1463 | — | — |
| Go 1.27.5 | 59999997 | 0.0172 | 0.57 | 0.0172 · 0.0169 · 0.0168 · 0.0173 · 0.0203 | — | — |

Todas dan el mismo resultado (comprobado; si no, para).

## B · Hilos de CPU: el mismo trabajo(0, 30,000,000) repartido en 1, 2 y 4 hilos · 4 CPU · mediana de 3

<!-- ruido B: CPU de Windows 2 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: py → py-ft → py-ft-gil → go

| variante | GIL | 1 hilo s | 2 hilos s | 4 hilos s | acelera con 4 (×) | resultado |
|---|---|---:|---:|---:|---:|---:|
| Python 3.15.3 oficial (con GIL) | True | 1.2107 | 1.2170 | 1.2296 | 0.98 | 59999997 |
| CPython 3.15.3 free-threaded, PYTHON_GIL=0 | False | 1.1313 | 0.5674 | 0.2887 | 3.92 | 59999997 |
| el mismo free-threaded con PYTHON_GIL=1 | True | 1.1255 | 1.1408 | 1.1485 | 0.98 | 59999997 |
| Go 1.27.5, gorrutinas | — | 0.0169 | 0.0098 | 0.0044 | 3.80 | 59999997 |

## C · Servidores: FastAPI + asyncpg contra net/http + pgx

<!-- ruido C: CPU de Windows 0 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: Python (FastAPI) → Go (net/http). Servidor --cpuset-cpus 0-1 --memory 1g; Postgres 18.7 en CPU 8-11 (2 GiB); cliente en CPU 4-7.

- Postgres: PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5)…; productos: 10000

### C1 · Imagen

| servidor | imagen sin comprimir MB (docker save) | versión |
|---|---:|---|
| Python (FastAPI) | 67.7 | Python 3.15.3 · asyncpg 0.32.0 · fastapi 0.166.0 · uvicorn 0.56.0 |
| Go (net/http) | 8.1 | /servidor: go1.27.5 · dep github.com/jackc/pgx/v5 v5.13.0 h1:Hl08k64maU0nrRyVUEbwCnK6/gT0EhMrtAqBHz9/gA4= |

### C2 · Una petición sola (c=1) y a tope, por ruta

| servidor | vuelta | ruta | a la vez | peticiones/s | p50 µs | p99 µs | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Python (FastAPI) | sola | espera | 1 | 48 | 20972 | 21619 | — | — |
| Python (FastAPI) | 1 | espera | 16 | 758 | 20975 | 22469 | 110.07 | 20.1 |
| Python (FastAPI) | 2 | espera | 16 | 756 | 21044 | 22299 | 110.52 | 18.8 |
| Python (FastAPI) | 3 | espera | 16 | 757 | 21011 | 22036 | 110.93 | 18.9 |
| Python (FastAPI) | sola | fila | 1 | 1930 | 488 | 949 | — | — |
| Python (FastAPI) | 1 | fila | 32 | 10669 | 2981 | 4127 | 117.14 | 185.8 |
| Python (FastAPI) | 2 | fila | 32 | 10430 | 3894 | 5322 | 118.78 | 189.9 |
| Python (FastAPI) | 3 | fila | 32 | 10637 | 2991 | 4013 | 122.15 | 186.4 |
| Python (FastAPI) | sola | calcula | 1 | 1258 | 768 | 1191 | — | — |
| Python (FastAPI) | 1 | calcula | 16 | 3138 | 5929 | 7914 | 122.77 | 194.2 |
| Python (FastAPI) | 2 | calcula | 16 | 2900 | 9118 | 10348 | 122.76 | 189.6 |
| Python (FastAPI) | 3 | calcula | 16 | 3148 | 5019 | 6075 | 122.56 | 193.8 |
| Python (FastAPI) | en vuelo | espera | 512 | 1501 | 303352 | 698231 | 133.46 | — |
<!-- py log:  -->
| Go (net/http) | sola | espera | 1 | 49 | 20571 | 21356 | — | — |
| Go (net/http) | 1 | espera | 16 | 772 | 20638 | 21643 | 9.06 | 3.2 |
| Go (net/http) | 2 | espera | 16 | 770 | 20686 | 21773 | 8.82 | 4.2 |
| Go (net/http) | 3 | espera | 16 | 768 | 20705 | 21646 | 8.88 | 4.1 |
| Go (net/http) | sola | fila | 1 | 5871 | 158 | 366 | — | — |
| Go (net/http) | 1 | fila | 32 | 76177 | 342 | 1498 | 10.57 | 93.3 |
| Go (net/http) | 2 | fila | 32 | 79796 | 319 | 1399 | 11.26 | 90.6 |
| Go (net/http) | 3 | fila | 32 | 83685 | 305 | 1297 | 10.45 | 98.4 |
| Go (net/http) | sola | calcula | 1 | 10274 | 82 | 277 | — | — |
| Go (net/http) | 1 | calcula | 16 | 68248 | 178 | 902 | 8.95 | 85.3 |
| Go (net/http) | 2 | calcula | 16 | 66409 | 182 | 976 | 10.36 | 85.3 |
| Go (net/http) | 3 | calcula | 16 | 69213 | 174 | 873 | 9.27 | 82.9 |
| Go (net/http) | en vuelo | espera | 512 | 760 | 664382 | 689039 | 31.26 | — |
<!-- go log:  -->

### C3 · ¿Responden lo mismo?

- Python (FastAPI): /fila/42 → `{"id": 42, "nombre": "Producto 42", "precio": "24.00"}` · /calcula → `{"s": 39998}`
- Go (net/http): /fila/42 → `{"id": 42, "nombre": "Producto 42", "precio": "24.00"}` · /calcula → `{"s": 39998}`
- iguales (comprobado; si no, para)

### Resumen C (mediana de 3 vueltas)

| ruta | Python peticiones/s | Go peticiones/s | Go/Python (×) | Python p50 sola µs | Go p50 sola µs | Python CPU % | Go CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|
| espera | 757 | 770 | 1.02 | 20972 | 20571 | 19 | 4 |
| fila | 10637 | 79796 | 7.50 | 488 | 158 | 186 | 93 |
| calcula | 3138 | 68248 | 21.75 | 768 | 82 | 194 | 85 |

| servidor | arranque ms (mediana de 5) | los 5 | memoria en reposo MiB | memoria con 512 en vuelo MiB | KiB por petición en vuelo | imagen MB |
|---|---:|---|---:|---:|---:|---:|
| Python (FastAPI) | 462 | 457 · 462 · 477 · 495 · 442 | 109.58 | 133.46 | 47.8 | 67.7 |
| Go (net/http) | 177 | 194 · 166 · 185 · 151 · 177 | 6.86 | 31.26 | 48.8 | 8.1 |

> Terminó 2026-12-09 11:19. Producir vivo al terminar: ninguno. CPU de Windows: 9 %; procesos Unity/Carrera: 0.
