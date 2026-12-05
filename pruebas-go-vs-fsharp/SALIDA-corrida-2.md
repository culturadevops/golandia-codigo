# SALIDA — ¿Go o F#? (golandia 1014), corrida 2, con el banco de la serie

> Corrida del 2026-12-02 16:09, con el candado `_logs/banco.lock` tomado. Regenerable con `python investigacion/pruebas_go_vs_x_2026_12_02.py fsharp 2` (mismo banco que 983-985, 1007, 902-905 y 865). ⛔ Ninguna cifra de blog: todo salió de aquí.

- go: `go version go1.27.2 linux/amd64` (net/http, solo librería estándar)
- fsharp: `11.0.100 · Microsoft.AspNetCore.App 11.0.0 [/usr/share/dotnet/shared/Microsoft.AspNetCore.App] · FSharp.Core/11.0.101`
- Docker `29.6.2`. Servidores con 2 CPU y 1g; `hey -c 16` con 4 CPU desde otro contenedor.

## 1 · Construir la imagen desde cero (`docker build --no-cache`, dependencias incluidas)

| lenguaje | qué se cronometra | segundos |
|---|---|---|
| go | go build | 7.5 |
| f# (JIT) | dotnet restore + dotnet publish -c Release (.NET 11, ASP.NET Core) | 6.6 |
| f# Native AOT | apt install clang + dotnet publish -p:PublishAot=true | 52.8 |

## 2 · Lo que despliegas

| imagen | base | tamaño |
|---|---|---|
| go | scratch + binario estático | 2.4 MiB |
| fsharp | mcr.microsoft.com/dotnet/aspnet:11.0 + servidor.dll | 108.3 MiB |
| fsharp-aot | mcr.microsoft.com/dotnet/runtime-deps:11.0 + binario nativo | 63.6 MiB |

El artefacto que se copia a la imagen: Go, 5.6 MiB; fsharp, 0.02 MiB; fsharp-aot, 12.61 MiB.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.48 1.26 0.84 13/526 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# (JIT, por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# (JIT), GC de estación: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# Native AOT: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## 3 · Arranque: contenedor nuevo → primera respuesta 200 (mediana de 8) y memoria en reposo

| variante | 1ª respuesta (docker incluido) | «listo» (su propio reloj) | memoria en reposo |
|---|---|---|---|
| go | 410 ms | 0.0 ms | 3.0 MiB |
| f# (JIT, por defecto) | 433 ms | 107.8 ms | 20.2 MiB |
| f# (JIT), GC de estación | 445 ms | 107.0 ms | 19.7 MiB |
| f# Native AOT | 280 ms | 9.9 ms | 12.3 MiB |

## 4 · Carga con memoria: /trabajo (objetos, mapa, orden, JSON), a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 482 | 483 | 25.8 ms | 121.9 ms | 41 MiB |
| f# (JIT, por defecto) | 342 | 397 | 38.8 ms | 84.0 ms | 99 MiB |
| f# (JIT), GC de estación | 305 | 326 | 48.6 ms | 99.9 ms | 90 MiB |
| f# Native AOT | 406 | 456 | 32.5 ms | 77.7 ms | 83 MiB |

## 5 · Carga de CPU pura: /suma, a tope

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14948 | 14781 | 1.0 ms | 2.7 ms | 11 MiB |
| f# (JIT, por defecto) | 13073 | 14531 | 0.8 ms | 2.2 ms | 33 MiB |
| f# (JIT), GC de estación | 13226 | 14447 | 0.8 ms | 2.3 ms | 48 MiB |
| f# Native AOT | 14233 | 14437 | 0.9 ms | 2.3 ms | 14 MiB |

## 6 · Latencia de una petición sola: /trabajo

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 8.30 ms | 12.10 ms |
| f# (JIT, por defecto) | 5 | 8.30 ms | 22.50 ms |
| f# (JIT), GC de estación | 5 | 7.40 ms | 31.60 ms |
| f# Native AOT | 5 | 7.90 ms | 16.70 ms |

## 7 · Latencia de una petición sola: /suma

Un solo cliente a 5 peticiones/s (`hey -c 1 -q 5`), 20 s, tras 10 s de calentamiento a tope. Cada petición llega sola: no hay cola, es lo que tarda el servidor en atender una.

| variante | peticiones/s logradas | p50 | p99 |
|---|---|---|---|
| go | 5 | 1.50 ms | 5.70 ms |
| f# (JIT, por defecto) | 5 | 1.90 ms | 5.70 ms |
| f# (JIT), GC de estación | 5 | 2.50 ms | 4.40 ms |
| f# Native AOT | 5 | 2.00 ms | 5.30 ms |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.224 ms | 3.770 ms | 5.402 ms |
| f# (JIT, por defecto) | 0.134 ms | 0.341 ms | 3.322 ms | 9.533 ms |
| f# (JIT), GC de estación | 0.132 ms | 0.234 ms | 2.433 ms | 8.098 ms |
| f# Native AOT | 0.124 ms | 0.280 ms | 2.391 ms | 8.773 ms |

Al terminar: /proc/loadavg `0.44 1.04 1.02 3/523 6`; ajenos: ninguno


Vigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: ninguno vivo (pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, 2026-12-02 16:21).
