# SALIDA — ¿Go o Lua? (golandia 1012), corrida 2, con el banco de la serie

> Corrida del 2026-12-02 14:28, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py lua 2` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- lua: `nginx version: openresty/1.31.9.1 LuaJIT 2.1.ROLLING -- Copyright (C) 2005-2026 Mike Pall. https://luajit.org/`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.4 |
| lua (OpenResty) | FROM openresty:1.31.9.1-alpine + COPY del servidor (nada que compilar) | 2.4 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| lua | openresty/openresty:1.31.9.1-alpine (nginx + LuaJIT) + servidor.lua | 64.1 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.55 1.03 0.79 16/495 6`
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
| go | 331 ms | 0.0 ms | 2.9 MiB |
| lua, 1 proceso (por defecto) | 280 ms | — | 6.2 MiB |
| lua, 2 procesos | 332 ms | — | 8.9 MiB |
| lua, worker_processes auto | 217 ms | — | 66.4 MiB |
| lua, 2 procesos, JIT apagado | 216 ms | — | 8.9 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 479 | 481 | 26.3 ms | 123.5 ms | 36 MiB |
| lua, 1 proceso (por defecto) | 101 | 101 | 158.4 ms | 173.2 ms | 24 MiB |
| lua, 2 procesos | 199 | 199 | 83.7 ms | 96.5 ms | 42 MiB |
| lua, worker_processes auto | 111 | 129 | 99.6 ms | 297.8 ms | 335 MiB |
| lua, 2 procesos, JIT apagado | 160 | 158 | 88.0 ms | 133.2 ms | 38 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 15034 | 15016 | 1.0 ms | 2.6 ms | 11 MiB |
| lua, 1 proceso (por defecto) | 4753 | 4735 | 3.4 ms | 3.7 ms | 8 MiB |
| lua, 2 procesos | 9551 | 9491 | 1.9 ms | 2.3 ms | 11 MiB |
| lua, worker_processes auto | 5612 | 5430 | 0.4 ms | 82.5 ms | 72 MiB |
| lua, 2 procesos, JIT apagado | 1029 | 1030 | 8.4 ms | 24.6 ms | 12 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 6.90 ms | 11.40 ms |
| lua, 1 proceso (por defecto) | 5 | 13.40 ms | 17.30 ms |
| lua, 2 procesos | 5 | 13.40 ms | 17.70 ms |
| lua, worker_processes auto | 5 | 14.80 ms | 18.50 ms |
| lua, 2 procesos, JIT apagado | 5 | 16.60 ms | 21.10 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 1.30 ms | 3.50 ms |
| lua, 1 proceso (por defecto) | 5 | 1.70 ms | 4.70 ms |
| lua, 2 procesos | 5 | 1.60 ms | 3.40 ms |
| lua, worker_processes auto | 5 | 1.60 ms | 3.80 ms |
| lua, 2 procesos, JIT apagado | 5 | 4.90 ms | 9.00 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.155 ms | 3.257 ms | 3.598 ms |
| lua, 1 proceso (por defecto) | 0.200 ms | 0.317 ms | 10.209 ms | 12.244 ms |
| lua, 2 procesos | 0.203 ms | 0.309 ms | 10.237 ms | 12.152 ms |
| lua, worker_processes auto | 0.207 ms | 0.309 ms | 10.762 ms | 12.388 ms |
| lua, 2 procesos, JIT apagado | 1.941 ms | 2.733 ms | 12.537 ms | 14.628 ms |

Al terminar: /proc/loadavg `0.63 0.90 0.94 14/497 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 14:42).
