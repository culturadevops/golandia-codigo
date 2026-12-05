# SALIDA — ¿Go o V? (golandia 1015), corrida 3, con el banco de la serie

> Corrida del 2026-12-02 17:14, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py v 3` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- v: `V 0.5.2 7647ce1 · gcc (Debian 14.2.0-19) 14.2.0`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.5 |
| v -prod | apt install gcc + v_linux.zip 0.5.2 + v -prod (gcc -O3) | 44.7 |
| v (sin -prod) | apt install gcc + v_linux.zip 0.5.2 + v (modo por defecto) | 25.4 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| v | debian:trixie-slim + binario de v -prod | 29.1 MiB |
| v-defecto | debian:trixie-slim + binario de v (sin -prod) | 29.8 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; v, 1.34 MiB; v-defecto, 4.80 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `2.35 1.46 1.41 2/523 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- v -prod, 1 hilo (por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- v -prod, HILOS=2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- v sin -prod, HILOS=2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 220 ms | 0.0 ms | 3.1 MiB |
| v -prod, 1 hilo (por defecto) | 230 ms | 0.0 ms | 24.6 MiB |
| v -prod, HILOS=2 | 231 ms | 0.0 ms | 24.5 MiB |
| v sin -prod, HILOS=2 | 235 ms | 0.0 ms | 25.7 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 396 | 389 | 34.1 ms | 134.1 ms | 35 MiB |
| v -prod, 1 hilo (por defecto) | 272 | 276 | 73.1 ms | 103.8 ms | 147 MiB |
| v -prod, HILOS=2 | 258 | 294 | 69.0 ms | 112.7 ms | 148 MiB |
| v sin -prod, HILOS=2 | 71 | 71 | 194.8 ms | 484.9 ms | 129 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 13481 | 13497 | 1.1 ms | 3.0 ms | 10 MiB |
| v -prod, 1 hilo (por defecto) | 9102 | 9970 | 0.3 ms | 70.7 ms | 91 MiB |
| v -prod, HILOS=2 | 9005 | 9583 | 0.3 ms | 72.2 ms | 92 MiB |
| v sin -prod, HILOS=2 | 3814 | 3754 | 0.7 ms | 82.5 ms | 96 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 4.50 ms | 10.80 ms |
| v -prod, 1 hilo (por defecto) | 5 | 6.80 ms | 14.90 ms |
| v -prod, HILOS=2 | 5 | 6.70 ms | 12.80 ms |
| v sin -prod, HILOS=2 | 5 | 11.30 ms | 19.00 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 1.60 ms | 3.90 ms |
| v -prod, 1 hilo (por defecto) | 5 | 1.50 ms | 3.20 ms |
| v -prod, HILOS=2 | 5 | 1.30 ms | 3.40 ms |
| v sin -prod, HILOS=2 | 5 | 3.20 ms | 5.70 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.207 ms | 3.259 ms | 3.897 ms |
| v -prod, 1 hilo (por defecto) | 0.120 ms | 0.214 ms | 2.359 ms | 7.525 ms |
| v -prod, HILOS=2 | 0.120 ms | 0.199 ms | 2.292 ms | 7.636 ms |
| v sin -prod, HILOS=2 | 0.419 ms | 0.721 ms | 6.862 ms | 11.589 ms |

Al terminar: /proc/loadavg `1.10 1.84 1.73 3/529 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 17:26).
