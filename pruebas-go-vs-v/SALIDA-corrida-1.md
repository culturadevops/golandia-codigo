# SALIDA — ¿Go o V? (golandia 1015), corrida 1, con el banco de la serie

> Corrida del 2026-12-02 16:49, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py v 1` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- v: `V 0.5.2 7647ce1 · gcc (Debian 14.2.0-19) 14.2.0`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.5 |
| v -prod | apt install gcc + v_linux.zip 0.5.2 + v -prod (gcc -O3) | 44.8 |
| v (sin -prod) | apt install gcc + v_linux.zip 0.5.2 + v (modo por defecto) | 25.4 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| v | debian:trixie-slim + binario de v -prod | 29.1 MiB |
| v-defecto | debian:trixie-slim + binario de v (sin -prod) | 29.8 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; v, 1.34 MiB; v-defecto, 4.80 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.87 0.97 0.37 5/542 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- v -prod, 1 hilo (por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- v -prod, HILOS=2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- v sin -prod, HILOS=2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 218 ms | 0.0 ms | 2.9 MiB |
| v -prod, 1 hilo (por defecto) | 229 ms | 0.0 ms | 24.9 MiB |
| v -prod, HILOS=2 | 221 ms | 0.0 ms | 24.9 MiB |
| v sin -prod, HILOS=2 | 231 ms | 0.0 ms | 26.0 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 400 | 399 | 33.7 ms | 128.6 ms | 34 MiB |
| v -prod, 1 hilo (por defecto) | 285 | 282 | 72.0 ms | 167.6 ms | 147 MiB |
| v -prod, HILOS=2 | 259 | 247 | 77.1 ms | 167.5 ms | 156 MiB |
| v sin -prod, HILOS=2 | 68 | 64 | 202.8 ms | 469.7 ms | 146 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 13389 | 13420 | 1.1 ms | 3.1 ms | 11 MiB |
| v -prod, 1 hilo (por defecto) | 9066 | 9381 | 0.3 ms | 73.3 ms | 92 MiB |
| v -prod, HILOS=2 | 9206 | 9598 | 0.3 ms | 72.8 ms | 91 MiB |
| v sin -prod, HILOS=2 | 3637 | 3786 | 0.7 ms | 81.6 ms | 96 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 4.20 ms | 6.10 ms |
| v -prod, 1 hilo (por defecto) | 5 | 3.00 ms | 11.00 ms |
| v -prod, HILOS=2 | 5 | 3.10 ms | 10.60 ms |
| v sin -prod, HILOS=2 | 5 | 7.90 ms | 21.20 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 0.50 ms | 2.20 ms |
| v -prod, 1 hilo (por defecto) | 5 | 0.50 ms | 1.30 ms |
| v -prod, HILOS=2 | 5 | 0.60 ms | 2.10 ms |
| v sin -prod, HILOS=2 | 5 | 0.80 ms | 1.60 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.272 ms | 3.658 ms | 4.265 ms |
| v -prod, 1 hilo (por defecto) | 0.119 ms | 0.259 ms | 2.566 ms | 9.864 ms |
| v -prod, HILOS=2 | 0.119 ms | 0.259 ms | 2.575 ms | 9.673 ms |
| v sin -prod, HILOS=2 | 0.393 ms | 0.474 ms | 7.440 ms | 12.571 ms |

Al terminar: /proc/loadavg `1.73 2.62 1.70 2/526 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 17:02).
