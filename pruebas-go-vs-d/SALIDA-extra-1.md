# SALIDA-extra — golandia 984 (D), medición 1

> 2026-11-29 17:19, con el candado tomado. Regenerable con `python investigacion/extra_go_vs_x_2026_11_28.py d 1`. Mismo banco (2 CPU, 1 GiB, hey -c 16).

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.79 1.21 0.91 15/524 6`
- contenedores ajenos en marcha: ninguno

## 0 · ¿Hacen lo mismo? (antes de medir)

- go: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2 (por defecto): total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2, gcopt parallel:0: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2, gcopt parallel:1: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2, gcopt minPoolSize:64: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go
- d ldc2, HILOS=2 + parallel:0: total 9990000, primeros ids [0, 1000, 2000, 3000, 4000]…, suma 99863963591 → igual que Go

## A · /trabajo a tope con cada opción

`hey -c 16` desde otro contenedor; servidor con 2 CPU y 1g. «En frío»: los primeros 10 s tras arrancar. «Templado»: los 20 s siguientes.

| variante | peticiones/s en frío | peticiones/s templado | p50 | p99 | memoria máx. bajo carga |
|---|---|---|---|---|---|
| go | 460 | 456 | 28.2 ms | 126.3 ms | 31 MiB |
| d ldc2 (por defecto) | 40 | 38 | 398.8 ms | 701.5 ms | 19 MiB |
| d ldc2, gcopt parallel:0 | 318 | 316 | 50.2 ms | 59.2 ms | 18 MiB |
| d ldc2, gcopt parallel:1 | 286 | 281 | 56.6 ms | 68.0 ms | 17 MiB |
| d ldc2, gcopt minPoolSize:64 | 257 | 233 | 59.7 ms | 162.1 ms | 99 MiB |
| d ldc2, HILOS=2 + parallel:0 | 143 | 148 | 106.7 ms | 173.2 ms | 29 MiB |

## 8 · Cómputo puro: el reloj del propio proceso, sin red

50 peticiones de calentamiento y 300 medidas, de una en una; el tiempo es el campo «ns» que mide cada servidor alrededor de su propio cálculo.

| variante | /suma?n=200000 mediana | p99 | /trabajo?n=20000 mediana | p99 |
|---|---|---|---|---|
| go | 0.122 ms | 0.697 ms | 3.292 ms | 4.716 ms |
| d ldc2 (por defecto) | 0.107 ms | 0.151 ms | 3.043 ms | 89.162 ms |
| d ldc2, gcopt parallel:0 | 0.107 ms | 0.942 ms | 2.978 ms | 4.828 ms |
| d ldc2, gcopt parallel:1 | 0.107 ms | 0.869 ms | 3.050 ms | 6.009 ms |
| d ldc2, gcopt minPoolSize:64 | 0.107 ms | 0.761 ms | 3.031 ms | 35.481 ms |
| d ldc2, HILOS=2 + parallel:0 | 0.107 ms | 0.747 ms | 3.060 ms | 7.524 ms |

## Perfil del recolector: 10 s de /trabajo a tope y se para el servidor (lo imprime el runtime al salir)

**d ldc2 (por defecto)** (`DRT_GCOPT=profile:1`): lo leyó `docker logs` antes de que --rm borrara el contenedor:

```
Received signal 15. Shutting down.
Warning (thread: main): leaking eventcore driver because there are still active handles
  FD 6 (streamListen)
Use '-debug=EventCoreLeakTrace' to show where the instantiation happened
Warning (thread: main): leaking eventcore driver because there are still active handles
  FD 6 (streamListen)
Use '-debug=EventCoreLeakTrace' to show where the instantiation happened
	Number of collections:  121
	Total GC prep time:  2 milliseconds
	Total mark time:  8432 milliseconds
	Total sweep time:  3 milliseconds
	Max Pause Time:  168 milliseconds
	Grand total GC time:  8438 milliseconds
GC summary:   12 MB,  121 GC 8438 ms, Pauses 8434 ms <  168 ms
```

**d ldc2, parallel:0** (`DRT_GCOPT=profile:1 parallel:0`): lo leyó `docker logs` antes de que --rm borrara el contenedor:

```
Received signal 15. Shutting down.
Warning (thread: main): leaking eventcore driver because there are still active handles
  FD 6 (streamListen)
Use '-debug=EventCoreLeakTrace' to show where the instantiation happened
Warning (thread: main): leaking eventcore driver because there are still active handles
  FD 6 (streamListen)
Use '-debug=EventCoreLeakTrace' to show where the instantiation happened
	Number of collections:  1053
	Total GC prep time:  3 milliseconds
	Total mark time:  1044 milliseconds
	Total sweep time:  19 milliseconds
	Max Pause Time:  1 milliseconds
	Grand total GC time:  1067 milliseconds
GC summary:   12 MB, 1053 GC 1067 ms, Pauses 1048 ms <    1 ms
```

