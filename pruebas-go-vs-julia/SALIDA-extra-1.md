# SALIDA-extra — golandia 1007 (Julia), medición 1

> 2026-11-29 18:31, con el candado tomado. Regenerable con `python investigacion/extra_go_vs_x_2026_11_28.py julia 1`. Mismo banco (2 CPU, 1 GiB, hey -c 16).

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.40 0.97 0.88 12/528 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- julia, -t 2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- julia, -t 1,2 (2 interactivos): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## A · /trabajo a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 478 | 476 | 27.0 ms | 121.4 ms | 33 MiB |
| julia, -t 2 | 563 | 566 | 28.0 ms | 36.1 ms | 220 MiB |
| julia, -t 1,2 (2 interactivos) | 1007 | 1010 | 8.3 ms | 147.9 ms | 250 MiB |

## A · /suma a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 14940 | 14957 | 1.0 ms | 2.6 ms | 10 MiB |
| julia, -t 2 | 8645 | 8693 | 1.8 ms | 2.1 ms | 208 MiB |
| julia, -t 1,2 (2 interactivos) | 16864 | 16835 | 0.5 ms | 8.7 ms | 211 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.165 ms | 3.248 ms | 3.587 ms |
| julia, -t 2 | 0.106 ms | 0.153 ms | 1.567 ms | 3.765 ms |
| julia, -t 1,2 (2 interactivos) | 0.106 ms | 0.143 ms | 2.093 ms | 3.565 ms |

