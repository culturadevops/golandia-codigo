# SALIDA — ¿Go o Haskell? (golandia 983), corrida 2, con el banco de la serie

> Corrida del 2026-11-29 16:38, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_11_28.py haskell 2` (mismo banco que 902-905, 879 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- haskell: `The Glorious Glasgow Haskell Compilation System, version 9.14.1 · "pkg-name":"text","pkg-version":"2.1.3" "pkg-name":"unordered-containers","pkg-version":"0.2.21" "pkg-name":"wai","pkg-version":"3.2.5" "pkg-name":"warp","pkg-version":"3.4.22"`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.7 |
| haskell | cabal update + cabal build, optimization: 2 (GHC 9.14.1, warp + wai) | 120.9 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| haskell | debian:bookworm-slim + libgmp + binario de GHC 9.14.1 (-O2 -threaded) | 29.5 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; haskell, 8.77 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `2.41 1.17 0.46 1/502 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell (1 capacidad, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N (los que ve): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N2 -A64m: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 206 ms | 0.0 ms | 2.9 MiB |
| haskell (1 capacidad, por defecto) | 195 ms | 0.2 ms | 2.9 MiB |
| haskell, +RTS -N2 | 207 ms | 0.2 ms | 3.9 MiB |
| haskell, +RTS -N (los que ve) | 212 ms | 0.2 ms | 10.8 MiB |
| haskell, +RTS -N2 -A64m | 206 ms | 0.2 ms | 5.6 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 457 | 448 | 28.7 ms | 128.9 ms | 34 MiB |
| haskell (1 capacidad, por defecto) | 77 | 78 | 218.9 ms | 494.3 ms | 76 MiB |
| haskell, +RTS -N2 | 110 | 88 | 123.6 ms | 662.4 ms | 98 MiB |
| haskell, +RTS -N (los que ve) | 32 | 35 | 479.6 ms | 799.2 ms | 234 MiB |
| haskell, +RTS -N2 -A64m | 99 | 106 | 114.2 ms | 474.6 ms | 210 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14395 | 14419 | 1.0 ms | 2.9 ms | 10 MiB |
| haskell (1 capacidad, por defecto) | 2470 | 2471 | 6.4 ms | 12.5 ms | 16 MiB |
| haskell, +RTS -N2 | 4922 | 4919 | 3.3 ms | 6.8 ms | 24 MiB |
| haskell, +RTS -N (los que ve) | 3735 | 4623 | 0.5 ms | 83.3 ms | 133 MiB |
| haskell, +RTS -N2 -A64m | 4864 | 4782 | 3.2 ms | 7.0 ms | 144 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 4.00 ms | 7.70 ms |
| haskell (1 capacidad, por defecto) | 5 | 12.40 ms | 17.50 ms |
| haskell, +RTS -N2 | 5 | 13.90 ms | 33.90 ms |
| haskell, +RTS -N (los que ve) | 5 | 21.40 ms | 28.80 ms |
| haskell, +RTS -N2 -A64m | 5 | 12.70 ms | 16.90 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 0.50 ms | 2.00 ms |
| haskell (1 capacidad, por defecto) | 5 | 0.80 ms | 1.40 ms |
| haskell, +RTS -N2 | 5 | 0.90 ms | 2.40 ms |
| haskell, +RTS -N (los que ve) | 5 | 0.90 ms | 4.00 ms |
| haskell, +RTS -N2 -A64m | 5 | 1.00 ms | 2.00 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.383 ms | 3.397 ms | 4.708 ms |
| haskell (1 capacidad, por defecto) | 0.390 ms | 2.401 ms | 11.568 ms | 16.635 ms |
| haskell, +RTS -N2 | 0.390 ms | 1.468 ms | 12.479 ms | 16.797 ms |
| haskell, +RTS -N (los que ve) | 0.390 ms | 1.614 ms | 17.285 ms | 23.137 ms |
| haskell, +RTS -N2 -A64m | 0.394 ms | 1.657 ms | 11.427 ms | 18.612 ms |

Al terminar: /proc/loadavg `0.68 1.32 1.12 1/492 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_11_28.py, 2026-11-29 16:54).
