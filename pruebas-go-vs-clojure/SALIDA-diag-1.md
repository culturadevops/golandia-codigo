# SALIDA-diag — golandia 1013 (Clojure), diagnóstico 1

> 2026-12-02 15:34, candado tomado. Regenerable con `python investigacion/diag_clojure_2026_12_02.py 1`. Servidor con 2 CPU y 1 GiB; /trabajo?n=20000; cada medida 15 s tras 5 s de calentamiento.

## Estado de la máquina antes de medir

- /proc/loadavg (desde un contenedor alpine, VM de Docker con 24 hilos): `0.65 0.92 0.83 4/527 6`
- contenedores ajenos en marcha: ninguno

## 1 · Misma carga con 1, 2, 4 y 16 clientes

| servidor | clientes | pet/s | p50 |
|---|---:|---:|---:|
| go | 1 | 288 | 3.4 ms |
| go | 2 | 418 | 4.6 ms |
| go | 4 | 439 | 8.4 ms |
| go | 16 | 470 | 27.4 ms |
| clojure (por defecto) | 1 | 72 | 13.6 ms |
| clojure (por defecto) | 2 | 95 | 19.3 ms |
| clojure (por defecto) | 4 | 100 | 36.4 ms |
| clojure (por defecto) | 16 | 44 | 373.5 ms |
| clojure, comparador a mano | 1 | 108 | 9.3 ms |
| clojure, comparador a mano | 2 | 167 | 12.0 ms |
| clojure, comparador a mano | 4 | 130 | 27.4 ms |
| clojure, comparador a mano | 16 | 74 | 205.2 ms |

## 2 · El recolector durante 20 s de /trabajo a tope (16 clientes), con -Xlog:gc

| variante | recolector | pausas | suma de pausas | pet/s |
|---|---|---:|---:|---:|
| clojure (por defecto) | Serial | 990 | 11.86 s de 20 s | 44 |

```
[6.137s][info][gc] GC(766) Pause Young (Allocation Failure) 162M->100M(247M) 9.264ms
[6.191s][info][gc] GC(767) Pause Young (Allocation Failure) 169M->125M(247M) 49.680ms
[6.215s][info][gc] GC(768) Pause Young (Allocation Failure) 193M->135M(247M) 19.961ms
```

| clojure, G1 | G1 | 660 | 8.97 s de 20 s | 32 |

```
[8.427s][info][gc] GC(142) Pause Young (Normal) (G1 Evacuation Pause) 241M->206M(256M) 2.448ms
[8.429s][info][gc] GC(143) Pause Young (Normal) (G1 Evacuation Pause) 240M->207M(256M) 1.199ms
[8.433s][info][gc] GC(144) Pause Young (Normal) (G1 Evacuation Pause) 241M->208M(256M) 1.955ms
```

| clojure, comparador a mano | Serial | 804 | 13.70 s de 20 s | 74 |

```
[6.170s][info][gc] GC(429) Pause Young (Allocation Failure) 229M->172M(246M) 17.815ms
[6.271s][info][gc] GC(430) Pause Full (Allocation Failure) 240M->45M(243M) 97.465ms
[6.287s][info][gc] GC(431) Pause Young (Allocation Failure) 112M->53M(243M) 11.444ms
```

