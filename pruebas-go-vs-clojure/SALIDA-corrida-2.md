# SALIDA — ¿Go o Clojure? (golandia 1013), corrida 2, con el banco de la serie

> Corrida del 2026-12-02 15:14, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py clojure 2` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- clojure: `Clojure CLI version 1.12.7.1681 · openjdk version "25.0.5.1" 2026-11-17 LTS · Clojure 1.12.8 · ring-jetty-adapter 1.15.6 · runtime eclipse-temurin:25-jre`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 5.3 |
| clojure (uberjar AOT) | clojure -P + tools.build: compile-clj + uber (Clojure 1.12.8, Ring + Jetty) | 13.7 |
| clojure sin AOT | clojure -P (solo bajar dependencias; compila al arrancar) | 5.6 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| clojure | eclipse-temurin:25-jre + servidor.jar (Clojure, Ring y Jetty dentro) | 121.3 MiB |
| clojure-src | clojure:temurin-25-tools-deps (JDK + CLI de Clojure + dependencias) + código fuente | 191.3 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; clojure, 10.36 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.79 0.72 0.43 3/521 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure (uberjar AOT, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure, G1: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure sin AOT (clojure -M): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 271 ms | 0.0 ms | 3.0 MiB |
| clojure (uberjar AOT, por defecto) | 711 ms | 401.5 ms | 68.6 MiB |
| clojure, G1 | 804 ms | 413.0 ms | 79.9 MiB |
| clojure sin AOT (clojure -M) | 1094 ms | 758.0 ms | 88.5 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 481 | 480 | 26.2 ms | 123.7 ms | 26 MiB |
| clojure (uberjar AOT, por defecto) | 35 | 42 | 388.7 ms | 520.3 ms | 353 MiB |
| clojure, G1 | 28 | 33 | 494.0 ms | 679.0 ms | 354 MiB |
| clojure sin AOT (clojure -M) | 37 | 43 | 384.9 ms | 519.3 ms | 351 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 15047 | 15078 | 1.0 ms | 2.6 ms | 10 MiB |
| clojure (uberjar AOT, por defecto) | 2138 | 4878 | 0.4 ms | 83.8 ms | 110 MiB |
| clojure, G1 | 2738 | 4327 | 0.5 ms | 84.7 ms | 131 MiB |
| clojure sin AOT (clojure -M) | 2703 | 4484 | 0.5 ms | 84.3 ms | 123 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 7.50 ms | 11.30 ms |
| clojure (uberjar AOT, por defecto) | 5 | 18.10 ms | 22.50 ms |
| clojure, G1 | 5 | 22.90 ms | 30.90 ms |
| clojure sin AOT (clojure -M) | 5 | 18.30 ms | 23.10 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 2.00 ms | 4.00 ms |
| clojure (uberjar AOT, por defecto) | 5 | 2.30 ms | 5.20 ms |
| clojure, G1 | 5 | 2.20 ms | 4.50 ms |
| clojure sin AOT (clojure -M) | 5 | 1.80 ms | 4.80 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.178 ms | 3.227 ms | 3.663 ms |
| clojure (uberjar AOT, por defecto) | 0.168 ms | 0.277 ms | 12.444 ms | 16.459 ms |
| clojure, G1 | 0.163 ms | 0.240 ms | 12.744 ms | 15.074 ms |
| clojure sin AOT (clojure -M) | 0.169 ms | 0.270 ms | 13.108 ms | 16.417 ms |

Al terminar: /proc/loadavg `0.55 0.82 0.68 17/524 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 15:26).
