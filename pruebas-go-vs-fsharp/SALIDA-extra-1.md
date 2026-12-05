# SALIDA-extra — golandia 1014 (F#), medición 1

> 2026-12-02 16:24, con el candado tomado. Regenerable con `python investigacion/extra_ser_2026_12_02.py fsharp 1`. Mismo banco (2 CPU, 1 GiB, hey -c 16). La imagen de fsharp se reconstruye: el código ganó opciones (variables de entorno) que no cambian lo que hace por defecto.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.26 0.96 0.98 11/518 6`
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
| go | 479 | 481 | 26.8 ms | 118.8 ms | 37 MiB |
| f# JIT, Dictionary (por defecto) | 373 | 396 | 39.4 ms | 87.2 ms | 91 MiB |
| f# JIT, Map de F# | 90 | 103 | 152.5 ms | 294.1 ms | 111 MiB |
| f# Native AOT, Dictionary | 384 | 373 | 40.6 ms | 91.4 ms | 90 MiB |
| f# Native AOT, Map de F# | 106 | 105 | 153.2 ms | 282.7 ms | 82 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.153 ms | 0.376 ms | 3.946 ms | 5.307 ms |
| f# JIT, Dictionary (por defecto) | 0.134 ms | 0.384 ms | 3.105 ms | 10.504 ms |
| f# JIT, Map de F# | 0.133 ms | 0.275 ms | 11.970 ms | 19.823 ms |
| f# Native AOT, Dictionary | 0.121 ms | 0.204 ms | 2.661 ms | 9.805 ms |
| f# Native AOT, Map de F# | 0.120 ms | 0.222 ms | 12.385 ms | 23.160 ms |

## C · /trabajo partido en fases (ruta /fases, de una en una; mediana de 300 en ms)

| variante | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |
|---|---:|---:|---:|---:|

