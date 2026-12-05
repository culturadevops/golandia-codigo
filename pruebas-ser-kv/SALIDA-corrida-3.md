# etcd (Go) contra TiKV (Rust) · corrida 3

> 2026-12-03 13:42, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_kv.py 3`. etcd y TiKV: 2 CPU y 2g; PD: 1 CPU y 512 MiB; cliente: 4 CPU, 32 a la vez. Ajenos: ninguno; CPU de Windows: 1 %.

## 0 · Versiones e imágenes

- `gcr.io/etcd-development/etcd:v3.7.4`: **23070607 bytes** (22.0 MiB)
- `pingcap/pd:v8.5.8`: **255200463 bytes** (243.4 MiB)
- `pingcap/tikv:v8.5.8`: **845628336 bytes** (806.5 MiB)
- `gl-ser-kv-cliente:1`: **46510422 bytes** (44.4 MiB)
```
$ /usr/local/bin/etcd --version
etcd Version: 3.7.4
Git SHA: 2e8a5c9
Go Version: go1.26.11
Go OS/Arch: linux/amd64
```
```
$ /pd-server --version
Release Version: v8.5.8
Edition: Community
Git Commit Hash: 4ecadf2f59e4fa04fe0e611c6d7808e8b1806ce7
Git Branch: HEAD
UTC Build Time:  2026-08-24 08:56:05
```
```
$ /tikv-server --version
TiKV 
Release Version:   8.5.8
Edition:           Community
Git Commit Hash:   a1fdd6a59bb9c8a282c15677e1894501a52425cf
Git Commit Branch: HEAD
UTC Build Time:    2026-08-21 03:13:18
Rust Version:      rustc 1.95.0-nightly (842bd5be2 2026-01-29)
Enable Features:   memory-engine pprof-fp jemalloc mem-profiling portable sse test-engine-kv-rocksdb test-engine-raft-raft-engine trace-async-tasks openssl-vendored
Profile:           dist_release
```
- cliente: github.com/tikv/client-go/v2 v2.0.8-0.20260803075849-c3b50791b9fb · go.etcd.io/etcd/client/v3 v3.7.4

Orden de esta corrida: etcd → tikv

## etcd

- etcd: listo para leer y escribir a los **0.7 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-etcd: anon 7.3 MiB · caché de archivos 0.2 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 7.56 | 13231 | 2245 | 6204 | 0 | 0 | 4.15 | 65.1 | 234.1 | — | — |
| 1 | leer | 1.43 | 69910 | 397 | 1347 | 0 | 0 | 2.51 | 74.9 | 234.1 | — | — |
| 1 | escribir | 7.79 | 12841 | 2294 | 6199 | 0 | 0 | 4.77 | 72.6 | 468.1 | — | — |
| 1 | mixto | 7.38 | 13557 | 2256 | 5233 | 0 | 0 | 5.02 | 73.7 | 585.0 | — | — |
| 2 | leer | 1.48 | 67485 | 411 | 1445 | 0 | 0 | 2.51 | 82.8 | 585.1 | — | — |
| 2 | escribir | 8.50 | 11760 | 2537 | 6698 | 0 | 0 | 4.60 | 80.4 | 819.1 | — | — |
| 2 | mixto | 7.97 | 12553 | 2426 | 5693 | 0 | 0 | 4.80 | 81.3 | 937.0 | — | — |
| 3 | leer | 1.44 | 69307 | 402 | 1380 | 0 | 0 | 2.52 | 91.8 | 937.0 | — | — |
| 3 | escribir | 7.84 | 12762 | 2287 | 6001 | 0 | 0 | 4.58 | 89.7 | 987.2 | — | — |
| 3 | mixto | 7.93 | 12614 | 2427 | 5552 | 0 | 0 | 4.83 | 90.7 | 1103.9 | — | — |

- contar: 100000 claves, 100000000 bytes de valores, huella `87f20a195bae4fe7` (0.69 s)
- disco en gl-ser-kv-etcd:/etcd-data: **1211.4 MiB**
```
1240500	/etcd-data
total 12
drwxr-xr-x    3 root     root          4096 Dec  3 18:42 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:44 ..
drwx------    4 root     root          4096 Dec  3 18:42 member
```

## tikv

- tikv: listo para leer y escribir a los **4.1 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-tikv: anon 1989.2 MiB · caché de archivos 47.1 MiB
- en reposo, gl-ser-kv-pd: anon 34.2 MiB · caché de archivos 1.2 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 7.84 | 12758 | 2421 | 3875 | 0 | 0 | 4.65 | 1980.1 | 47.5 | 0.14 | 42.5 |
| 1 | leer | 0.92 | 109205 | 246 | 685 | 0 | 0 | 1.84 | 1962.0 | 50.1 | 0.03 | 45.6 |
| 1 | escribir | 7.99 | 12521 | 2479 | 4040 | 0 | 0 | 4.57 | 1931.8 | 86.7 | 0.15 | 52.2 |
| 1 | mixto | 4.15 | 24072 | 1487 | 3213 | 0 | 0 | 5.68 | 1886.0 | 136.7 | 0.09 | 52.3 |
| 2 | leer | 1.03 | 97130 | 237 | 700 | 0 | 0 | 2.08 | 1874.2 | 143.5 | 0.03 | 52.4 |
| 2 | escribir | 8.14 | 12287 | 2548 | 4036 | 0 | 0 | 4.82 | 1830.8 | 194.6 | 0.15 | 52.4 |
| 2 | mixto | 4.12 | 24249 | 1617 | 3384 | 0 | 0 | 5.54 | 1841.7 | 184.7 | 0.09 | 52.7 |
| 3 | leer | 1.12 | 89406 | 243 | 762 | 0 | 0 | 2.21 | 1779.5 | 205.5 | 0.03 | 53.1 |
| 3 | escribir | 7.71 | 12977 | 2398 | 3777 | 0 | 0 | 4.70 | 1849.2 | 177.4 | 0.14 | 53.1 |
| 3 | mixto | 4.29 | 23286 | 918 | 3438 | 0 | 0 | 6.16 | 1801.7 | 197.5 | 0.10 | 53.1 |

- contar: 100000 claves, 100000000 bytes de valores, huella `87f20a195bae4fe7` (0.19 s)
- disco en gl-ser-kv-tikv:/data: **11583.2 MiB**
```
11861188	/data
total 10557824
drwxr-xr-x    6 root     root          4096 Dec  3 18:44 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:45 ..
-rw-r--r--    1 root     root             0 Dec  3 18:44 LOCK
drwxr-xr-x    3 root     root          4096 Dec  3 18:45 db
drwxr-xr-x    4 root     root          4096 Dec  3 18:44 import
-rw-r--r--    1 root     root         22141 Dec  3 18:44 last_tikv.toml
drwxr-xr-x    2 root     root          4096 Dec  3 18:45 raft-engine
-rw-r--r--    1 root     root             0 Dec  3 18:44 raftdb.info
-rw-r--r--    1 root     root        139310 Dec  3 18:45 rocksdb.info
drwxr-xr-x    2 root     root          4096 Dec  3 18:44 snap
-rw-r--r--    1 root     root     10811011768 Dec  3 18:44 space_placeholder_file
```
- disco en gl-ser-kv-pd:/data: **122.3 MiB**
```
125216	/data
total 108
drwxr-xr-x    5 root     root          4096 Dec  3 18:45 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:45 ..
-rw-r--r--    1 root     root         86016 Dec  3 18:45 dashboard.sqlite.db
drwxr-xr-x    2 root     root          4096 Dec  3 18:44 hot-region
drwx------    4 root     root          4096 Dec  3 18:44 member
drwxr-xr-x    2 root     root          4096 Dec  3 18:44 region-meta
```

## Resumen (mediana de 3)

✅ Mismo estado: los dos terminan con 100000 claves y la misma huella `87f20a195bae4fe7`; todas las lecturas comprobadas byte a byte, 0 errores.

| medida | etcd | TiKV | unidad |
|---|---:|---:|---|
| carga 100.000 claves | 13231 | 12758 | ops/s |
| leer | 69307 | 97130 | ops/s |
| leer | 402 | 243 | µs p50 |
| leer | 1380 | 700 | µs p99 |
| leer | 2.51 | 2.08 | CPU-s servidor |
| escribir | 12762 | 12521 | ops/s |
| escribir | 2294 | 2479 | µs p50 |
| escribir | 6199 | 4036 | µs p99 |
| escribir | 4.60 | 4.70 | CPU-s servidor |
| mixto | 12614 | 24072 | ops/s |
| mixto | 2426 | 1487 | µs p50 |
| mixto | 5552 | 3384 | µs p99 |
| mixto | 4.83 | 5.68 | CPU-s servidor |
| CPU-s del PD por fase (mediana) | — | 0.09 | s |
| anon máx. (memoria propia) | 91.8 | 1980.1 | MiB |
| anon máx. del PD | — | 53.1 | MiB |
| listo tras docker run | 0.7 | 4.1 | s |
| disco | 1211.4 | 11583.2 (+ PD 122.3) | MiB |

> Terminó 2026-12-03 13:45. Producir vivo al terminar: ninguno. CPU de Windows: 6 %.
