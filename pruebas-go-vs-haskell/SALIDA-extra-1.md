# SALIDA-extra — golandia 983 (Haskell), medición 1

> 2026-11-29 16:54, con el candado tomado. Regenerable con `python investigacion/extra_go_vs_x_2026_11_28.py haskell 1`. Mismo banco (2 CPU, 1 GiB, hey -c 16).

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.62 1.30 1.11 18/492 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- haskell, +RTS -N2, SUMA=rem: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## A · /suma a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14710 | 14804 | 1.0 ms | 2.7 ms | 10 MiB |
| haskell, +RTS -N2 | 4879 | 4865 | 3.3 ms | 6.9 ms | 27 MiB |
| haskell, +RTS -N2, SUMA=rem | 4821 | 4812 | 3.2 ms | 6.9 ms | 27 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 1.178 ms | 3.402 ms | 7.105 ms |
| haskell, +RTS -N2 | 0.391 ms | 1.749 ms | 12.601 ms | 14.799 ms |
| haskell, +RTS -N2, SUMA=rem | 0.392 ms | 0.439 ms | 12.482 ms | 13.870 ms |

