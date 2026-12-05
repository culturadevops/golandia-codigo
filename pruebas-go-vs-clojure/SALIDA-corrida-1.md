# SALIDA — ¿Go o Clojure? (golandia 1013), corrida 1, con el banco de la serie

> Corrida del 2026-12-02 15:02, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py clojure 1` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- clojure: `Clojure CLI version 1.12.7.1681 · openjdk version "25.0.5.1" 2026-11-17 LTS · Clojure 1.12.8 · ring-jetty-adapter 1.15.6 · runtime eclipse-temurin:25-jre`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 5.3 |
| clojure (uberjar AOT) | clojure -P + tools.build: compile-clj + uber (Clojure 1.12.8, Ring + Jetty) | 14.4 |
| clojure sin AOT | clojure -P (solo bajar dependencias; compila al arrancar) | 5.4 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| clojure | eclipse-temurin:25-jre + servidor.jar (Clojure, Ring y Jetty dentro) | 121.3 MiB |
| clojure-src | clojure:temurin-25-tools-deps (JDK + CLI de Clojure + dependencias) + código fuente | 191.3 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; clojure, 10.36 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.18 0.05 0.01 1/521 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure (uberjar AOT, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure, G1: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure sin AOT (clojure -M): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 190 ms | 0.0 ms | 2.8 MiB |
| clojure (uberjar AOT, por defecto) | 635 ms | 413.5 ms | 69.4 MiB |
| clojure, G1 | 629 ms | 412.5 ms | 79.5 MiB |
| clojure sin AOT (clojure -M) | 983 ms | 772.5 ms | 87.7 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 480 | 483 | 25.8 ms | 123.9 ms | 34 MiB |
| clojure (uberjar AOT, por defecto) | 37 | 45 | 343.3 ms | 537.4 ms | 338 MiB |
| clojure, G1 | 24 | 33 | 490.2 ms | 702.6 ms | 352 MiB |
| clojure sin AOT (clojure -M) | 41 | 43 | 385.4 ms | 513.8 ms | 350 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14995 | 15010 | 1.0 ms | 2.6 ms | 11 MiB |
| clojure (uberjar AOT, por defecto) | 2732 | 4994 | 0.4 ms | 83.8 ms | 116 MiB |
| clojure, G1 | 2451 | 4331 | 0.5 ms | 84.7 ms | 125 MiB |
| clojure sin AOT (clojure -M) | 2173 | 4574 | 0.5 ms | 83.9 ms | 127 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 7.90 ms | 11.00 ms |
| clojure (uberjar AOT, por defecto) | 5 | 17.30 ms | 23.20 ms |
| clojure, G1 | 5 | 21.80 ms | 36.70 ms |
| clojure sin AOT (clojure -M) | 5 | 18.00 ms | 23.20 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 1.80 ms | 4.60 ms |
| clojure (uberjar AOT, por defecto) | 5 | 2.20 ms | 5.20 ms |
| clojure, G1 | 5 | 2.20 ms | 5.60 ms |
| clojure sin AOT (clojure -M) | 5 | 1.80 ms | 4.60 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.280 ms | 3.222 ms | 3.632 ms |
| clojure (uberjar AOT, por defecto) | 0.287 ms | 0.414 ms | 12.726 ms | 16.825 ms |
| clojure, G1 | 0.157 ms | 0.284 ms | 12.608 ms | 15.447 ms |
| clojure sin AOT (clojure -M) | 0.292 ms | 0.422 ms | 13.034 ms | 16.703 ms |

Al terminar: /proc/loadavg `0.89 0.73 0.42 12/522 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 15:14).
