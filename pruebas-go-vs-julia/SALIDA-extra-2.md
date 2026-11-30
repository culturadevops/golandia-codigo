# SALIDA-extra — golandia 1007 (Julia), medición 2

> 2026-11-29 18:35, con el candado tomado. Regenerable con `python investigacion/extra_go_vs_x_2026_11_28.py julia 2`. Mismo banco (2 CPU, 1 GiB, hey -c 16).

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `2.38 1.75 1.22 38/531 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- julia, -t 2: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- julia, -t 1,2 (2 interactivos): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## A · /trabajo a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 477 | 479 | 26.6 ms | 120.9 ms | 30 MiB |
| julia, -t 2 | 575 | 571 | 27.7 ms | 35.8 ms | 218 MiB |
| julia, -t 1,2 (2 interactivos) | 998 | 1005 | 8.2 ms | 166.3 ms | 248 MiB |

## A · /suma a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 15049 | 15078 | 1.0 ms | 2.6 ms | 10 MiB |
| julia, -t 2 | 8701 | 8685 | 1.8 ms | 2.1 ms | 202 MiB |
| julia, -t 1,2 (2 interactivos) | 16885 | 16880 | 0.5 ms | 8.8 ms | 211 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.193 ms | 3.228 ms | 3.894 ms |
| julia, -t 2 | 0.105 ms | 0.183 ms | 1.570 ms | 3.847 ms |
| julia, -t 1,2 (2 interactivos) | 0.106 ms | 0.175 ms | 2.054 ms | 3.439 ms |

