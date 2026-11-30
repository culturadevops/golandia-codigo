# SALIDA — ¿Go o Julia? (golandia 1007), corrida 2, con el banco de la serie

> Corrida del 2026-11-29 18:21, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_11_28.py julia 2` (mismo banco que 902-905, 879 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- julia: `julia version 1.13.4 · Status `~/.julia/environments/v1.13/Project.toml`   [cd3eb016] HTTP v2.16.0`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 5.6 |
| julia | Pkg.add(HTTP) + precompilar (Julia 1.13.4) | 38.4 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| julia | julia:1.13.4 (runtime completo) + HTTP.jl precompilado | 347.7 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.86 1.05 0.72 2/531 5`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- julia (1 hilo, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- julia, -t 2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 201 ms | 0.0 ms | 2.7 MiB |
| julia (1 hilo, por defecto) | 1937 ms | 126.2 ms | 193.2 MiB |
| julia, -t 2 | 1924 ms | 132.1 ms | 191.1 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 466 | 462 | 27.7 ms | 125.2 ms | 31 MiB |
| julia (1 hilo, por defecto) | 556 | 555 | 28.5 ms | 42.4 ms | 208 MiB |
| julia, -t 2 | 560 | 556 | 28.5 ms | 37.4 ms | 215 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14610 | 14519 | 1.0 ms | 2.8 ms | 10 MiB |
| julia (1 hilo, por defecto) | 8595 | 8593 | 1.8 ms | 2.4 ms | 206 MiB |
| julia, -t 2 | 8576 | 8599 | 1.8 ms | 2.4 ms | 202 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 4.60 ms | 10.00 ms |
| julia (1 hilo, por defecto) | 5 | 2.20 ms | 5.80 ms |
| julia, -t 2 | 5 | 2.40 ms | 11.30 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 0.50 ms | 1.30 ms |
| julia (1 hilo, por defecto) | 5 | 0.60 ms | 2.10 ms |
| julia, -t 2 | 5 | 0.60 ms | 2.20 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.153 ms | 3.303 ms | 3.615 ms |
| julia (1 hilo, por defecto) | 0.105 ms | 0.174 ms | 1.550 ms | 2.942 ms |
| julia, -t 2 | 0.105 ms | 0.142 ms | 1.617 ms | 4.057 ms |

Al terminar: /proc/loadavg `0.66 1.07 0.91 3/527 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_11_28.py, 2026-11-29 18:31).
