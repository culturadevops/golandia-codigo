# etcd: ¿por qué la fase mixta no es más rápida que la de escrituras?

> 2026-12-03 13:49, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_kv.py`. etcd v3.7.4, 2 CPU y 2g; cliente gl-ser-kv-cliente:2, 4 CPU, 32 a la vez. Ajenos: ninguno; CPU de Windows: 2 %.

- etcd: listo para leer y escribir a los **1.3 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- carga de 100000 claves: 6479 ops/s

| rep | fase | lecturas | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s etcd |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | leer | linealizable | 1.46 | 68366 | 404 | 1353 | 0 | 0 | 2.44 |
| 1 | leer | serializable | 1.34 | 74628 | 379 | 1251 | 0 | 0 | 2.45 |
| 1 | mixto | linealizable | 7.62 | 13123 | 2333 | 5477 | 0 | 0 | 4.93 |
| 1 | mixto | serializable | 4.29 | 23308 | 1475 | 5279 | 0 | 0 | 5.09 |
| 2 | leer | linealizable | 1.47 | 67929 | 407 | 1396 | 0 | 0 | 2.48 |
| 2 | leer | serializable | 1.36 | 73514 | 381 | 1277 | 0 | 0 | 2.42 |
| 2 | mixto | linealizable | 7.42 | 13473 | 2259 | 5305 | 0 | 0 | 5.07 |
| 2 | mixto | serializable | 4.27 | 23420 | 1587 | 5454 | 0 | 0 | 4.85 |
| 3 | leer | linealizable | 1.47 | 68113 | 406 | 1446 | 0 | 0 | 2.47 |
| 3 | leer | serializable | 1.35 | 73883 | 381 | 1272 | 0 | 0 | 2.45 |
| 3 | mixto | linealizable | 7.43 | 13454 | 2273 | 5232 | 0 | 0 | 5.01 |
| 3 | mixto | serializable | 4.25 | 23510 | 895 | 5263 | 0 | 0 | 4.87 |

## Mediana de 3

| fase | lecturas | ops/s | p50 µs | p99 µs |
|---|---|---:|---:|---:|
| leer | linealizable | 68113 | 406 | 1396 |
| leer | serializable | 73883 | 381 | 1272 |
| mixto | linealizable | 13454 | 2273 | 5305 |
| mixto | serializable | 23420 | 1475 | 5279 |

> Terminó 2026-12-03 13:50. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
