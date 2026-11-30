# SALIDA — ¿Go o D? (golandia 984), corrida 2, con el banco de la serie

> Corrida del 2026-11-29 17:05, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_11_28.py d 2` (mismo banco que 902-905, 879 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- d: `LDC - the LLVM D compiler (1.43.0): · based on DMD v2.113.0 and LLVM 22.1.8 · "diet-ng": "1.8.4" "during": "0.6.0" "eventcore": "0.9.41" "mir-linux-kernel": "1.2.1" "openssl": "3.4.0" "silly": "1.1.1" "stdx-allocator": "2.77.5" "taggedalgebraic": "1.0.1" "vibe-container": "1.7.2" "vibe-core": "2.15.1" "vibe-http": "1.5.1" "vibe-inet": "1.3.1" "vibe-serialization": "1.2.1" "vibe-stream": "1.5.1" · DMD64 D Compiler v2.114.0`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.0 |
| d con ldc2 | dub build -b release --compiler=ldc2 (LDC 1.43.0, vibe-http) | 110.6 |
| d con dmd | dub build -b release --compiler=dmd (DMD 2.114.0, vibe-http) | 69.2 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| d-ldc | debian:trixie-slim + binario de ldc2 -O (vibe-http) | 29.6 MiB |
| d-dmd | debian:trixie-slim + binario de dmd -O (vibe-http) | 31.2 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; d-ldc, 3.12 MiB; d-dmd, 8.24 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.65 0.69 0.27 1/526 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2 (1 hilo, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2, HILOS=2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d dmd (1 hilo): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 204 ms | 0.0 ms | 2.4 MiB |
| d ldc2 (1 hilo, por defecto) | 202 ms | 0.1 ms | 3.1 MiB |
| d ldc2, HILOS=2 | 200 ms | 0.2 ms | 4.3 MiB |
| d dmd (1 hilo) | 203 ms | 0.4 ms | 3.7 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 462 | 463 | 27.6 ms | 122.2 ms | 32 MiB |
| d ldc2 (1 hilo, por defecto) | 49 | 51 | 302.7 ms | 483.3 ms | 19 MiB |
| d ldc2, HILOS=2 | 39 | 48 | 308.1 ms | 677.9 ms | 38 MiB |
| d dmd (1 hilo) | 44 | 45 | 378.3 ms | 490.3 ms | 20 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14857 | 14762 | 1.0 ms | 2.7 ms | 11 MiB |
| d ldc2 (1 hilo, por defecto) | 8310 | 8330 | 1.9 ms | 2.5 ms | 10 MiB |
| d ldc2, HILOS=2 | 16375 | 16667 | 1.1 ms | 1.6 ms | 58 MiB |
| d dmd (1 hilo) | 7806 | 7839 | 2.0 ms | 2.5 ms | 11 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 3.90 ms | 8.40 ms |
| d ldc2 (1 hilo, por defecto) | 5 | 3.70 ms | 95.00 ms |
| d ldc2, HILOS=2 | 5 | 3.60 ms | 9.60 ms |
| d dmd (1 hilo) | 5 | 4.70 ms | 70.50 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 0.50 ms | 3.20 ms |
| d ldc2 (1 hilo, por defecto) | 5 | 0.50 ms | 1.40 ms |
| d ldc2, HILOS=2 | 5 | 0.50 ms | 1.40 ms |
| d dmd (1 hilo) | 5 | 0.50 ms | 2.30 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 1.057 ms | 3.350 ms | 5.911 ms |
| d ldc2 (1 hilo, por defecto) | 0.107 ms | 0.629 ms | 3.170 ms | 101.529 ms |
| d ldc2, HILOS=2 | 0.107 ms | 0.653 ms | 3.152 ms | 186.642 ms |
| d dmd (1 hilo) | 0.112 ms | 1.030 ms | 4.097 ms | 85.240 ms |

Al terminar: /proc/loadavg `0.79 1.21 0.91 3/524 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_11_28.py, 2026-11-29 17:19).
