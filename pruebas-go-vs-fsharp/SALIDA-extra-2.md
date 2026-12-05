# SALIDA-extra — golandia 1014 (F#), medición 2

> 2026-12-02 16:28, con el candado tomado. Regenerable con `python investigacion/extra_ser_2026_12_02.py fsharp 2`. Mismo banco (2 CPU, 1 GiB, hey -c 16). La imagen de fsharp se reconstruye: el código ganó opciones (variables de entorno) que no cambian lo que hace por defecto.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.85 1.08 1.04 9/527 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# JIT, Dictionary (por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# JIT, Map de F#: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# Native AOT, Dictionary: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- f# Native AOT, Map de F#: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## A · /trabajo a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 483 | 483 | 25.8 ms | 125.0 ms | 36 MiB |
| f# JIT, Dictionary (por defecto) | 358 | 388 | 40.1 ms | 89.9 ms | 85 MiB |
| f# JIT, Map de F# | 90 | 102 | 157.7 ms | 298.3 ms | 116 MiB |
| f# Native AOT, Dictionary | 381 | 382 | 40.7 ms | 81.0 ms | 81 MiB |
| f# Native AOT, Map de F# | 105 | 105 | 150.8 ms | 281.4 ms | 74 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.128 ms | 0.275 ms | 3.233 ms | 4.378 ms |
| f# JIT, Dictionary (por defecto) | 0.133 ms | 0.189 ms | 2.850 ms | 10.733 ms |
| f# JIT, Map de F# | 0.133 ms | 0.232 ms | 11.886 ms | 20.348 ms |
| f# Native AOT, Dictionary | 0.119 ms | 0.209 ms | 2.453 ms | 8.687 ms |
| f# Native AOT, Map de F# | 0.120 ms | 0.187 ms | 12.277 ms | 22.113 ms |

## C · /trabajo partido en fases (ruta /fases, de una en una; mediana de 300 en ms)

| variante | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |
|---|---:|---:|---:|---:|

