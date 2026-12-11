# ¿Por qué Python es lento? · corrida 2

> 2026-12-09 11:25, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 2`. Orden: Go primero. CPU de Windows: 7 %; procesos Unity/Carrera: 0.


## A · CPU en un hilo: trabajo(0, 30,000,000) · --cpuset-cpus 0-3 --memory 1g · calentamiento + 5, mediana

<!-- ruido A: CPU de Windows 17 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: go → py → py-jit0 → py-jit1 → py-ft → numpy

| variante | resultado | mediana s | ns por vuelta | todas (s) | GIL | JIT activo |
|---|---:|---:|---:|---|---|---|
| Go 1.27.5 | 59999997 | 0.0169 | 0.56 | 0.0174 · 0.0169 · 0.0171 · 0.0167 · 0.0166 | — | — |
| Python 3.15.3 (imagen oficial) | 59999997 | 1.2126 | 40.42 | 1.2390 · 1.2126 · 1.2118 · 1.2121 · 1.2177 | True | False |
| CPython 3.15.3 compilado con JIT, JIT apagado | 59999997 | 1.2569 | 41.90 | 1.2531 · 1.2427 · 1.2569 · 1.2831 · 1.2729 | True | False |
| CPython 3.15.3 compilado con JIT, PYTHON_JIT=1 | 59999997 | 1.1077 | 36.92 | 1.1077 · 1.1094 · 1.1075 · 1.1030 · 1.1104 | True | True |
| CPython 3.15.3 free-threaded (sin GIL) | 59999997 | 1.1438 | 38.13 | 1.1400 · 1.1438 · 1.1416 · 1.1446 · 1.1439 | False | False |
| Python 3.15.3 + numpy (bucle en C) | 59999997 | 0.1487 | 4.96 | 0.2492 · 0.1522 · 0.1487 · 0.1487 · 0.1472 | — | — |

Todas dan el mismo resultado (comprobado; si no, para).

## B · Hilos de CPU: el mismo trabajo(0, 30,000,000) repartido en 1, 2 y 4 hilos · 4 CPU · mediana de 3

<!-- ruido B: CPU de Windows 7 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: go → py → py-ft → py-ft-gil

| variante | GIL | 1 hilo s | 2 hilos s | 4 hilos s | acelera con 4 (×) | resultado |
|---|---|---:|---:|---:|---:|---:|
| Go 1.27.5, gorrutinas | — | 0.0171 | 0.0096 | 0.0050 | 3.46 | 59999997 |
| Python 3.15.3 oficial (con GIL) | True | 1.2242 | 1.2423 | 1.2258 | 1.00 | 59999997 |
| CPython 3.15.3 free-threaded, PYTHON_GIL=0 | False | 1.1449 | 0.5733 | 0.2923 | 3.92 | 59999997 |
| el mismo free-threaded con PYTHON_GIL=1 | True | 1.1420 | 1.1505 | 1.1502 | 0.99 | 59999997 |

## C · Servidores: FastAPI + asyncpg contra net/http + pgx

<!-- ruido C: CPU de Windows 7 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: Go (net/http) → Python (FastAPI). Servidor --cpuset-cpus 0-1 --memory 1g; Postgres 18.7 en CPU 8-11 (2 GiB); cliente en CPU 4-7.

- Postgres: PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5)…; productos: 10000

### C1 · Imagen

| servidor | imagen sin comprimir MB (docker save) | versión |
|---|---:|---|
| Go (net/http) | 8.1 | /servidor: go1.27.5 · dep github.com/jackc/pgx/v5 v5.13.0 h1:Hl08k64maU0nrRyVUEbwCnK6/gT0EhMrtAqBHz9/gA4= |
| Python (FastAPI) | 67.7 | Python 3.15.3 · asyncpg 0.32.0 · fastapi 0.166.0 · uvicorn 0.56.0 |

### C2 · Una petición sola (c=1) y a tope, por ruta

| servidor | vuelta | ruta | a la vez | peticiones/s | p50 µs | p99 µs | memoria máx MiB | CPU media % |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Go (net/http) | sola | espera | 1 | 48 | 20654 | 21120 | — | — |
| Go (net/http) | 1 | espera | 16 | 772 | 20641 | 21413 | 9.07 | 3.6 |
| Go (net/http) | 2 | espera | 16 | 772 | 20649 | 21444 | 9.1 | 4.0 |
| Go (net/http) | 3 | espera | 16 | 771 | 20664 | 21391 | 9.1 | 3.8 |
| Go (net/http) | sola | fila | 1 | 5811 | 153 | 464 | — | — |
| Go (net/http) | 1 | fila | 32 | 79420 | 330 | 1314 | 10.34 | 97.6 |
| Go (net/http) | 2 | fila | 32 | 76350 | 333 | 1592 | 10.42 | 95.2 |
| Go (net/http) | 3 | fila | 32 | 79065 | 324 | 1421 | 9.95 | 87.4 |
| Go (net/http) | sola | calcula | 1 | 10517 | 81 | 301 | — | — |
| Go (net/http) | 1 | calcula | 16 | 68152 | 179 | 982 | 9.0 | 87.3 |
| Go (net/http) | 2 | calcula | 16 | 67952 | 179 | 918 | 9.19 | 87.9 |
| Go (net/http) | 3 | calcula | 16 | 70385 | 171 | 842 | 9.11 | 84.9 |
| Go (net/http) | en vuelo | espera | 512 | 773 | 654811 | 666070 | 31.36 | — |
<!-- go log:  -->
| Python (FastAPI) | sola | espera | 1 | 47 | 21267 | 23320 | — | — |
| Python (FastAPI) | 1 | espera | 16 | 757 | 20996 | 22711 | 110.11 | 20.2 |
| Python (FastAPI) | 2 | espera | 16 | 756 | 21052 | 22355 | 110.07 | 20.2 |
| Python (FastAPI) | 3 | espera | 16 | 758 | 20991 | 22008 | 110.96 | 19.5 |
| Python (FastAPI) | sola | fila | 1 | 2264 | 424 | 814 | — | — |
| Python (FastAPI) | 1 | fila | 32 | 10455 | 3101 | 4376 | 118.29 | 189.6 |
| Python (FastAPI) | 2 | fila | 32 | 10662 | 2913 | 3747 | 122.55 | 185.8 |
| Python (FastAPI) | 3 | fila | 32 | 10249 | 3060 | 4674 | 124.73 | 192.7 |
| Python (FastAPI) | sola | calcula | 1 | 1261 | 767 | 1304 | — | — |
| Python (FastAPI) | 1 | calcula | 16 | 3132 | 5371 | 6488 | 124.7 | 194.5 |
| Python (FastAPI) | 2 | calcula | 16 | 3161 | 4997 | 5733 | 124.52 | 193.0 |
| Python (FastAPI) | 3 | calcula | 16 | 3177 | 5342 | 6188 | 124.72 | 192.1 |
| Python (FastAPI) | en vuelo | espera | 512 | 1482 | 307308 | 721067 | 135.28 | — |
<!-- py log:  -->

### C3 · ¿Responden lo mismo?

- Go (net/http): /fila/42 → `{"id": 42, "nombre": "Producto 42", "precio": "24.00"}` · /calcula → `{"s": 39998}`
- Python (FastAPI): /fila/42 → `{"id": 42, "nombre": "Producto 42", "precio": "24.00"}` · /calcula → `{"s": 39998}`
- iguales (comprobado; si no, para)

### Resumen C (mediana de 3 vueltas)

| ruta | Python peticiones/s | Go peticiones/s | Go/Python (×) | Python p50 sola µs | Go p50 sola µs | Python CPU % | Go CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|
| espera | 757 | 772 | 1.02 | 21267 | 20654 | 20 | 4 |
| fila | 10455 | 79065 | 7.56 | 424 | 153 | 190 | 95 |
| calcula | 3161 | 68152 | 21.56 | 767 | 81 | 193 | 87 |

| servidor | arranque ms (mediana de 5) | los 5 | memoria en reposo MiB | memoria con 512 en vuelo MiB | KiB por petición en vuelo | imagen MB |
|---|---:|---|---:|---:|---:|---:|
| Go (net/http) | 153 | 164 · 161 · 150 · 148 · 153 | 6.13 | 31.36 | 50.5 | 8.1 |
| Python (FastAPI) | 476 | 642 · 466 · 467 · 476 · 476 | 109.2 | 135.28 | 52.2 | 67.7 |

## D · Multiplicar matrices 1000×1000 (float64) · --cpuset-cpus 0-3 --memory 1g · un núcleo de cálculo

<!-- ruido D: CPU de Windows 10 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
Orden: go → puro → numpy

| variante | mediana s | todas (s) | suma de C |
|---|---:|---|---:|
