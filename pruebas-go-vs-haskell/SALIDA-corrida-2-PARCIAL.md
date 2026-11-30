# ⚠️ PARCIAL — esta corrida NO cuenta

- cortada por el reinicio del PC (2026-11-28, empezó 15:53); se repite como corrida 2

# SALIDA — ¿Go o Haskell? (golandia 983), corrida 2, con el banco de la serie

> Corrida del 2026-11-28 16:00, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_11_28.py haskell 2` (mismo banco que 902-905, 879 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- haskell: `The Glorious Glasgow Haskell Compilation System, version 9.14.1 · "pkg-name":"text","pkg-version":"2.1.3" "pkg-name":"unordered-containers","pkg-version":"0.2.21" "pkg-name":"wai","pkg-version":"3.2.5" "pkg-name":"warp","pkg-version":"3.4.22"`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 6.2 |
| haskell | cabal update + cabal build, optimization: 2 (GHC 9.14.1, warp + wai) | 115.1 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| haskell | debian:bookworm-slim + libgmp + binario de GHC 9.14.1 (-O2 -threaded) | 29.5 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; haskell, 8.77 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `2.05 1.07 0.42 1/533 6`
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
| go | 232 ms | 0.0 ms | 2.8 MiB |
| haskell (1 capacidad, por defecto) | 226 ms | 0.2 ms | 3.3 MiB |
| haskell, +RTS -N2 | 262 ms | 0.3 ms | 3.9 MiB |
| haskell, +RTS -N (los que ve) | 270 ms | 0.3 ms | 10.8 MiB |
| haskell, +RTS -N2 -A64m | 192 ms | 0.2 ms | 5.9 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 467 | 466 | 27.2 ms | 123.8 ms | 34 MiB |
| haskell (1 capacidad, por defecto) | 78 | 78 | 178.3 ms | 503.8 ms | 71 MiB |
| haskell, +RTS -N2 | 125 | 122 | 103.0 ms | 439.5 ms | 95 MiB |
| haskell, +RTS -N (los que ve) | 33 | 36 | 411.6 ms | 1040.0 ms | 231 MiB |
| haskell, +RTS -N2 -A64m | 121 | 119 | 104.0 ms | 459.5 ms | 208 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14898 | 14942 | 1.0 ms | 2.6 ms | 10 MiB |
| haskell (1 capacidad, por defecto) | 2465 | 2473 | 6.4 ms | 12.5 ms | 16 MiB |
| haskell, +RTS -N2 | 4898 | 4918 | 3.3 ms | 6.8 ms | 27 MiB |
| haskell, +RTS -N (los que ve) | 3158 | 3166 | 0.7 ms | 85.2 ms | 131 MiB |
| haskell, +RTS -N2 -A64m | 4947 | 4949 | 3.9 ms | 9.9 ms | 143 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 6.60 ms | 9.10 ms |
