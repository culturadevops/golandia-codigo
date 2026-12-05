# SALIDA-extra — golandia 1013 (Clojure), medición 1

> 2026-12-02 15:26, con el candado tomado. Regenerable con `python investigacion/extra_ser_2026_12_02.py clojure 1`. Mismo banco (2 CPU, 1 GiB, hey -c 16). La imagen de clojure se reconstruye: el código ganó opciones (variables de entorno) que no cambian lo que hace por defecto.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.74 0.85 0.69 1/522 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure (por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure, MaxRAMPercentage=75: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure, comparador a mano: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- clojure, comparador + MaxRAMPercentage=75: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## A · /trabajo a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 484 | 483 | 26.0 ms | 120.7 ms | 33 MiB |
| clojure (por defecto) | 34 | 44 | 376.2 ms | 502.3 ms | 340 MiB |
| clojure, MaxRAMPercentage=75 | 34 | 43 | 373.1 ms | 583.4 ms | 795 MiB |
| clojure, comparador a mano | 58 | 72 | 211.9 ms | 372.7 ms | 332 MiB |
| clojure, comparador + MaxRAMPercentage=75 | 49 | 72 | 208.7 ms | 403.5 ms | 712 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.200 ms | 3.208 ms | 3.538 ms |
| clojure (por defecto) | 0.166 ms | 0.255 ms | 12.656 ms | 15.494 ms |
| clojure, MaxRAMPercentage=75 | 0.172 ms | 0.274 ms | 13.476 ms | 17.408 ms |
| clojure, comparador a mano | 0.167 ms | 0.274 ms | 8.671 ms | 12.301 ms |
| clojure, comparador + MaxRAMPercentage=75 | 0.168 ms | 0.267 ms | 10.378 ms | 23.707 ms |

## C · /trabajo partido en fases (ruta /fases, de una en una; mediana de 300 en ms)

| variante | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |
|---|---:|---:|---:|---:|
| clojure, sort-by + juxt (por defecto) | 1.760 | 2.185 | 6.675 | 0.027 |
| clojure, comparador a mano | 1.787 | 0.943 | 3.415 | 0.022 |

