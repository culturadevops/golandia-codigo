# SALIDA — ¿Go o Lua? (golandia 1012), corrida 1, con el banco de la serie

> Corrida del 2026-12-02 14:14, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py lua 1` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- lua: `nginx version: openresty/1.31.9.1 LuaJIT 2.1.ROLLING -- Copyright (C) 2005-2026 Mike Pall. https://luajit.org/`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.5 |
| lua (OpenResty) | FROM openresty:1.31.9.1-alpine + COPY del servidor (nada que compilar) | 1.0 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| lua | openresty/openresty:1.31.9.1-alpine (nginx + LuaJIT) + servidor.lua | 64.1 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.83 0.24 0.07 1/506 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- lua, 1 proceso (por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- lua, 2 procesos: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- lua, worker_processes auto: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- lua, 2 procesos, JIT apagado: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 203 ms | 0.0 ms | 2.6 MiB |
| lua, 1 proceso (por defecto) | 206 ms | — | 6.3 MiB |
| lua, 2 procesos | 205 ms | — | 8.6 MiB |
| lua, worker_processes auto | 207 ms | — | 66.5 MiB |
| lua, 2 procesos, JIT apagado | 208 ms | — | 8.7 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 483 | 483 | 26.1 ms | 121.3 ms | 37 MiB |
| lua, 1 proceso (por defecto) | 101 | 102 | 156.6 ms | 171.5 ms | 24 MiB |
| lua, 2 procesos | 200 | 198 | 78.3 ms | 101.9 ms | 44 MiB |
| lua, worker_processes auto | 107 | 103 | 108.8 ms | 388.4 ms | 348 MiB |
| lua, 2 procesos, JIT apagado | 156 | 157 | 100.2 ms | 122.7 ms | 44 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 15053 | 15027 | 1.0 ms | 2.6 ms | 10 MiB |
| lua, 1 proceso (por defecto) | 4743 | 4732 | 3.4 ms | 3.6 ms | 9 MiB |
| lua, 2 procesos | 9555 | 9440 | 1.7 ms | 2.0 ms | 12 MiB |
| lua, worker_processes auto | 6854 | 5846 | 0.4 ms | 81.0 ms | 72 MiB |
| lua, 2 procesos, JIT apagado | 1040 | 1040 | 16.6 ms | 17.9 ms | 12 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 6.70 ms | 11.80 ms |
| lua, 1 proceso (por defecto) | 5 | 14.40 ms | 17.50 ms |
| lua, 2 procesos | 5 | 13.70 ms | 16.90 ms |
| lua, worker_processes auto | 5 | 13.80 ms | 21.20 ms |
| lua, 2 procesos, JIT apagado | 5 | 16.40 ms | 21.50 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 1.10 ms | 3.10 ms |
| lua, 1 proceso (por defecto) | 5 | 1.60 ms | 4.00 ms |
| lua, 2 procesos | 5 | 1.50 ms | 3.80 ms |
| lua, worker_processes auto | 5 | 1.80 ms | 4.20 ms |
| lua, 2 procesos, JIT apagado | 5 | 6.10 ms | 9.60 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.188 ms | 3.229 ms | 3.668 ms |
| lua, 1 proceso (por defecto) | 0.199 ms | 0.280 ms | 10.016 ms | 11.662 ms |
| lua, 2 procesos | 0.200 ms | 0.327 ms | 10.274 ms | 12.136 ms |
| lua, worker_processes auto | 0.214 ms | 0.312 ms | 10.678 ms | 12.066 ms |
| lua, 2 procesos, JIT apagado | 1.948 ms | 2.637 ms | 12.701 ms | 15.083 ms |

Al terminar: /proc/loadavg `0.87 1.20 0.83 4/496 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 14:28).
