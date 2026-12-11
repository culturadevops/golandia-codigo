# ¿Por qué Python es lento? · corrida 1

> 2026-12-09 11:03, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_pyl.py 1`. Orden: Python primero. CPU de Windows: 37 %; procesos Unity/Carrera: 0.


## C · Servidores: FastAPI + asyncpg contra net/http + pgx

<!-- ruido C: CPU de Windows 25 %, procesos Unity/Carrera: 0, contenedores ajenos: ninguno -->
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
| Python (FastAPI) | sola | espera | 1 | 47 | 21267 | 21945 | — | — |
| Python (FastAPI) | 1 | espera | 16 | 733 | 21314 | 25239 | 108.5 | 13.5 |
| Python (FastAPI) | 2 | espera | 16 | 553 | 21800 | 43271 | 108.73 | 12.5 |
| Python (FastAPI) | 3 | espera | 16 | 375 | 41894 | 62795 | 108.93 | 13.6 |
| Python (FastAPI) | sola | fila | 1 | 508 | 1212 | 10797 | — | — |
| Python (FastAPI) | 1 | fila | 32 | 1159 | 21082 | 88906 | 109.78 | 82.1 |
| Python (FastAPI) | 2 | fila | 32 | 1617 | 15761 | 67403 | 110.93 | 59.1 |
| Python (FastAPI) | 3 | fila | 32 | 4348 | 6543 | 16418 | 111.36 | 73.9 |
| Python (FastAPI) | sola | calcula | 1 | 582 | 1273 | 5869 | — | — |
| Python (FastAPI) | 1 | calcula | 16 | 1744 | 8915 | 19736 | 111.39 | 74.3 |
| Python (FastAPI) | 2 | calcula | 16 | 979 | 16227 | 22100 | 111.92 | 66.9 |
| Python (FastAPI) | 3 | calcula | 16 | 2452 | 6484 | 8383 | 111.67 | 61.8 |
| Python (FastAPI) | en vuelo | espera | 512 | 734 | 608547 | 1466361 | 123.42 | — |
<!-- py log:  -->
| Go (net/http) | sola | espera | 1 | 48 | 20675 | 21160 | — | — |
| Go (net/http) | 1 | espera | 16 | 754 | 20796 | 24095 | 7.41 | 3.8 |
| Go (net/http) | 2 | espera | 16 | 749 | 20944 | 23338 | 8.27 | 3.6 |
| Go (net/http) | 3 | espera | 16 | 752 | 20924 | 22321 | 8.43 | 2.6 |
| Go (net/http) | sola | fila | 1 | 3041 | 289 | 553 | — | — |
| Go (net/http) | 1 | fila | 32 | 38792 | 547 | 7120 | 9.29 | 11.5 |
| Go (net/http) | 2 | fila | 32 | 44239 | 522 | 5024 | 9.29 | None |
| Go (net/http) | 3 | fila | 32 | 31599 | 617 | 6768 | 9.38 | 15.8 |
| Go (net/http) | sola | calcula | 1 | 6699 | 102 | 1407 | — | — |
| Go (net/http) | 1 | calcula | 16 | 33863 | 257 | 4491 | 9.57 | None |
| Go (net/http) | 2 | calcula | 16 | 52789 | 203 | 2872 | 8.82 | None |
| Go (net/http) | 3 | calcula | 16 | 46852 | 213 | 3593 | 10.07 | None |
| Go (net/http) | en vuelo | espera | 512 | 777 | 653091 | 688791 | 31.17 | — |
<!-- go log:  -->

### C3 · ¿Responden lo mismo?

- Python (FastAPI): /fila/42 → `{"id": 42, "nombre": "Producto 42", "precio": "24.00"}` · /calcula → `{"s": 39998}`
- Go (net/http): /fila/42 → `{"id": 42, "nombre": "Producto 42", "precio": "24.00"}` · /calcula → `{"s": 39998}`
- iguales (comprobado; si no, para)

### Resumen C (mediana de 3 vueltas)

| ruta | Python peticiones/s | Go peticiones/s | Go/Python (×) | Python p50 sola µs | Go p50 sola µs | Python CPU % | Go CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|
| espera | 553 | 752 | 1.36 | 21267 | 20675 | 14 | 4 |
| fila | 1617 | 38792 | 24.00 | 1212 | 289 | 74 | 12 |
| calcula | 1744 | 46852 | 26.86 | 1273 | 102 | 67 | 0 |

| servidor | arranque ms (mediana de 5) | los 5 | memoria en reposo MiB | memoria con 512 en vuelo MiB | KiB por petición en vuelo | imagen MB |
|---|---:|---|---:|---:|---:|---:|
| Python (FastAPI) | 523 | 517 · 523 · 557 · 510 · 533 | 107.14 | 123.42 | 32.6 | 67.7 |
| Go (net/http) | 178 | 182 · 178 · 157 · 163 · 190 | 6.96 | 31.17 | 48.4 | 8.1 |

> Terminó 2026-12-09 11:04. Producir vivo al terminar: ninguno. CPU de Windows: 1 %; procesos Unity/Carrera: 0.
