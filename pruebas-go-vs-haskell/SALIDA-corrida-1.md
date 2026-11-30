# SALIDA — ¿Go o Haskell? (golandia 983), corrida 1, con el banco de la serie

> Corrida del 2026-11-28 12:31, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_11_28.py haskell 1` (mismo banco que 902-905, 879 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- haskell: `The Glorious Glasgow Haskell Compilation System, version 9.14.1 · "pkg-name":"text","pkg-version":"2.1.3" "pkg-name":"unordered-containers","pkg-version":"0.2.21" "pkg-name":"wai","pkg-version":"3.2.5" "pkg-name":"warp","pkg-version":"3.4.22"`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 5.6 |
| haskell | cabal update + cabal build, optimization: 2 (GHC 9.14.1, warp + wai) | 108.2 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| haskell | debian:bookworm-slim + libgmp + binario de GHC 9.14.1 (-O2 -threaded) | 29.5 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; haskell, 8.77 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.88 2.51 2.01 3/576 6`
- contenedores ajenos en marcha (CPU en ese momento): cd-tnd-act 0.00%

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell (1 capacidad, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N (los que ve): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N2 -A64m: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 196 ms | 0.0 ms | 2.8 MiB |
| haskell (1 capacidad, por defecto) | 201 ms | 0.3 ms | 3.3 MiB |
| haskell, +RTS -N2 | 193 ms | 0.2 ms | 3.8 MiB |
| haskell, +RTS -N (los que ve) | 231 ms | 0.3 ms | 10.7 MiB |
| haskell, +RTS -N2 -A64m | 206 ms | 0.2 ms | 6.0 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 460 | 472 | 26.7 ms | 127.8 ms | 35 MiB |
| haskell (1 capacidad, por defecto) | 77 | 78 | 223.6 ms | 500.9 ms | 76 MiB |
| haskell, +RTS -N2 | 120 | 119 | 133.9 ms | 372.6 ms | 93 MiB |
| haskell, +RTS -N (los que ve) | 34 | 35 | 429.3 ms | 842.5 ms | 233 MiB |
| haskell, +RTS -N2 -A64m | 113 | 107 | 143.4 ms | 347.3 ms | 207 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14941 | 14945 | 1.0 ms | 2.6 ms | 12 MiB |
| haskell (1 capacidad, por defecto) | 2447 | 2448 | 6.4 ms | 12.6 ms | 16 MiB |
| haskell, +RTS -N2 | 4882 | 4891 | 3.3 ms | 9.2 ms | 21 MiB |
| haskell, +RTS -N (los que ve) | 3685 | 3792 | 0.6 ms | 83.8 ms | 132 MiB |
| haskell, +RTS -N2 -A64m | 4903 | 4870 | 3.3 ms | 6.8 ms | 144 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 5.20 ms | 10.20 ms |
| haskell (1 capacidad, por defecto) | 5 | 14.20 ms | 19.40 ms |
| haskell, +RTS -N2 | 5 | 14.30 ms | 17.40 ms |
| haskell, +RTS -N (los que ve) | 5 | 20.70 ms | 26.70 ms |
| haskell, +RTS -N2 -A64m | 5 | 12.60 ms | 16.30 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 0.80 ms | 2.30 ms |
| haskell (1 capacidad, por defecto) | 5 | 1.40 ms | 3.50 ms |
| haskell, +RTS -N2 | 5 | 1.20 ms | 3.30 ms |
| haskell, +RTS -N (los que ve) | 5 | 1.50 ms | 4.40 ms |
| haskell, +RTS -N2 -A64m | 5 | 1.40 ms | 4.30 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.189 ms | 3.287 ms | 3.918 ms |
| haskell (1 capacidad, por defecto) | 0.393 ms | 0.534 ms | 11.597 ms | 13.370 ms |
| haskell, +RTS -N2 | 0.398 ms | 0.553 ms | 12.516 ms | 14.852 ms |
| haskell, +RTS -N (los que ve) | 0.394 ms | 0.523 ms | 15.581 ms | 18.615 ms |
| haskell, +RTS -N2 -A64m | 0.399 ms | 0.605 ms | 10.784 ms | 14.397 ms |

Al terminar: /proc/loadavg `1.74 1.52 1.71 1/583 6`; ajenos: cd-tnd-act 0.00%


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_11_28.py, 2026-11-28 12:47).
