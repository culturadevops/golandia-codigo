# SALIDA-extra — golandia 1013 (Clojure), medición 2

> 2026-12-02 15:30, con el candado tomado. Regenerable con `python investigacion/extra_ser_2026_12_02.py clojure 2`. Mismo banco (2 CPU, 1 GiB, hey -c 16). La imagen de clojure se reconstruye: el código ganó opciones (variables de entorno) que no cambian lo que hace por defecto.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `1.25 1.03 0.81 11/525 6`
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
| go | 480 | 482 | 25.9 ms | 124.4 ms | 32 MiB |
| clojure (por defecto) | 34 | 43 | 385.0 ms | 513.6 ms | 339 MiB |
| clojure, MaxRAMPercentage=75 | 33 | 41 | 388.4 ms | 600.7 ms | 796 MiB |
| clojure, comparador a mano | 55 | 71 | 215.0 ms | 386.5 ms | 336 MiB |
| clojure, comparador + MaxRAMPercentage=75 | 53 | 74 | 205.3 ms | 403.2 ms | 670 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.165 ms | 3.196 ms | 3.773 ms |
| clojure (por defecto) | 0.167 ms | 0.276 ms | 12.920 ms | 17.776 ms |
| clojure, MaxRAMPercentage=75 | 0.166 ms | 0.199 ms | 13.084 ms | 18.516 ms |
| clojure, comparador a mano | 0.203 ms | 0.279 ms | 8.948 ms | 11.697 ms |
| clojure, comparador + MaxRAMPercentage=75 | 0.170 ms | 0.308 ms | 10.423 ms | 24.077 ms |

## C · /trabajo partido en fases (ruta /fases, de una en una; mediana de 300 en ms)

| variante | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |
|---|---:|---:|---:|---:|
| clojure, sort-by + juxt (por defecto) | 1.771 | 0.874 | 7.912 | 0.025 |
| clojure, comparador a mano | 1.763 | 0.931 | 3.651 | 0.022 |

