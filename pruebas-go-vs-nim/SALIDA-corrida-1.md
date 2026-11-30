# SALIDA — ¿Go o Nim? (golandia 985), corrida 1, con el banco de la serie

> Corrida del 2026-11-28 12:49, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_11_28.py nim 1` (mismo banco que 902-905, 879 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- nim: `Nim Compiler Version 2.4.2 [Linux: amd64] · crunchy-0.1.11-d34f03fc0f6876dbf53f99601096728ec31f47a3 mummy-0.4.8-6f5f0ced69db80d3856368488a4ebff3690ecf0b nimsimd-1.3.2-5202ce48d46eaf593da54e884774cdb2a884e717 webby-0.2.1-1d9978ac16fdb56fad2ee9eaa0fcbb7860229d39 zippy-0.10.20-fae5430d597432ea2916a6d45dee53542784d51e`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 5.8 |
| nim -d:release | nim c -d:release (Nim 2.4.2, std/asynchttpserver) | 28.8 |
| nim (modo por defecto) | nim c (sin -d:release) | 29.6 |
| nim mummy -d:release | nimble install mummy + nim c -d:release --threads:on | 47.5 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| nim | debian:trixie-slim + binario de nim c -d:release | 28.6 MiB |
| nim-defecto | debian:trixie-slim + binario de nim c (sin -d:release) | 28.7 MiB |
| nim-mummy | debian:trixie-slim + binario de nim c -d:release (mummy) | 28.6 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; nim, 0.36 MiB; nim-defecto, 0.67 MiB; nim-mummy, 0.30 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.38 1.37 1.60 1/565 5`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- nim asynchttpserver (1 hilo): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- nim sin -d:release: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- nim mummy, HILOS=2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 195 ms | 0.0 ms | 2.8 MiB |
| nim asynchttpserver (1 hilo) | 211 ms | 0.1 ms | 1.7 MiB |
| nim sin -d:release | 217 ms | 0.1 ms | 1.7 MiB |
| nim mummy, HILOS=2 | 207 ms | 0.1 ms | 2.0 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 405 | 407 | 31.8 ms | 134.3 ms | 35 MiB |
| nim asynchttpserver (1 hilo) | 249 | 186 | 61.3 ms | 286.9 ms | 9 MiB |
| nim sin -d:release | 69 | 71 | 222.2 ms | 262.0 ms | 8 MiB |
| nim mummy, HILOS=2 | 584 | 475 | 29.4 ms | 185.4 ms | 11 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14285 | 14345 | 1.0 ms | 2.8 ms | 11 MiB |
| nim asynchttpserver (1 hilo) | 7869 | 7841 | 2.0 ms | 2.6 ms | 3 MiB |
| nim sin -d:release | 2951 | 2921 | 5.5 ms | 6.1 ms | 4 MiB |
| nim mummy, HILOS=2 | 15502 | 15494 | 0.9 ms | 7.2 ms | 5 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 4.20 ms | 5.30 ms |
| nim asynchttpserver (1 hilo) | 5 | 5.40 ms | 7.30 ms |
| nim sin -d:release | 5 | 15.80 ms | 36.70 ms |
| nim mummy, HILOS=2 | 5 | 4.90 ms | 11.70 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 0.50 ms | 2.60 ms |
| nim asynchttpserver (1 hilo) | 5 | 0.50 ms | 2.60 ms |
| nim sin -d:release | 5 | 0.80 ms | 2.50 ms |
| nim mummy, HILOS=2 | 5 | 0.60 ms | 2.50 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 1.217 ms | 3.393 ms | 9.886 ms |
| nim asynchttpserver (1 hilo) | 0.108 ms | 1.106 ms | 3.375 ms | 9.738 ms |
| nim sin -d:release | 0.296 ms | 1.362 ms | 11.943 ms | 14.266 ms |
| nim mummy, HILOS=2 | 0.108 ms | 0.476 ms | 3.805 ms | 4.906 ms |

Al terminar: /proc/loadavg `0.47 1.04 1.37 13/570 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_11_28.py, 2026-11-28 13:01).
