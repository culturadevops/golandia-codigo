# etcd (Go) contra TiKV (Rust) · corrida 4

> 2026-12-03 13:45, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_kv.py 4`. etcd y TiKV: 2 CPU y 2g; PD: 1 CPU y 512 MiB; cliente: 4 CPU, 32 a la vez. Ajenos: ninguno; CPU de Windows: 1 %.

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

Orden de esta corrida: tikv → etcd

## tikv

- tikv: listo para leer y escribir a los **3.7 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-tikv: anon 1991.2 MiB · caché de archivos 43.3 MiB
- en reposo, gl-ser-kv-pd: anon 40.9 MiB · caché de archivos 0.2 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 9.22 | 10849 | 2596 | 4341 | 0 | 0 | 4.95 | 2018.5 | 4.4 | 0.19 | 46.6 |
| 1 | leer | 0.91 | 109994 | 243 | 674 | 0 | 0 | 1.31 | 1998.2 | 4.4 | 0.02 | 48.9 |
| 1 | escribir | 8.19 | 12213 | 2386 | 3876 | 0 | 0 | 4.83 | 1992.0 | 29.4 | 0.17 | 54.4 |
| 1 | mixto | 4.15 | 24111 | 1499 | 3253 | 0 | 0 | 5.79 | 1924.1 | 99.8 | 0.09 | 54.5 |
| 2 | leer | 1.02 | 97631 | 236 | 686 | 0 | 0 | 2.12 | 1920.4 | 104.8 | 0.04 | 54.6 |
| 2 | escribir | 7.94 | 12593 | 2439 | 3967 | 0 | 0 | 4.71 | 1887.6 | 142.4 | 0.15 | 54.8 |
| 2 | mixto | 4.06 | 24656 | 1580 | 3248 | 0 | 0 | 5.65 | 1874.6 | 154.6 | 0.10 | 54.9 |
| 3 | leer | 1.15 | 87302 | 245 | 879 | 0 | 0 | 2.28 | 1802.0 | 176.4 | 0.04 | 54.9 |
| 3 | escribir | 7.73 | 12942 | 2403 | 3754 | 0 | 0 | 4.77 | 1881.6 | 146.2 | 0.15 | 54.9 |
| 3 | mixto | 11.42 | 8759 | 1640 | 39490 | 0 | 0 | 6.41 | 1777.7 | 172.7 | 0.23 | 63.6 |

- contar: 100000 claves, 100000000 bytes de valores, huella `87f20a195bae4fe7` (0.19 s)
- disco en gl-ser-kv-tikv:/data: **11583.2 MiB**
```
11861200	/data
total 10557824
drwxr-xr-x    6 root     root          4096 Dec  3 18:45 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:47 ..
-rw-r--r--    1 root     root             0 Dec  3 18:45 LOCK
drwxr-xr-x    3 root     root          4096 Dec  3 18:46 db
drwxr-xr-x    4 root     root          4096 Dec  3 18:45 import
-rw-r--r--    1 root     root         22141 Dec  3 18:45 last_tikv.toml
drwxr-xr-x    2 root     root          4096 Dec  3 18:46 raft-engine
-rw-r--r--    1 root     root             0 Dec  3 18:45 raftdb.info
-rw-r--r--    1 root     root        139315 Dec  3 18:46 rocksdb.info
drwxr-xr-x    2 root     root          4096 Dec  3 18:45 snap
-rw-r--r--    1 root     root     10811011768 Dec  3 18:45 space_placeholder_file
```
- disco en gl-ser-kv-pd:/data: **122.3 MiB**
```
125216	/data
total 108
drwxr-xr-x    5 root     root          4096 Dec  3 18:46 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:47 ..
-rw-r--r--    1 root     root         86016 Dec  3 18:46 dashboard.sqlite.db
drwxr-xr-x    2 root     root          4096 Dec  3 18:45 hot-region
drwx------    4 root     root          4096 Dec  3 18:45 member
drwxr-xr-x    2 root     root          4096 Dec  3 18:45 region-meta
```

## etcd

- etcd: listo para leer y escribir a los **0.8 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-etcd: anon 7.3 MiB · caché de archivos 0.0 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 7.89 | 12677 | 2339 | 6980 | 0 | 0 | 4.35 | 64.8 | 234.0 | — | — |
| 1 | leer | 1.43 | 69877 | 396 | 1343 | 0 | 0 | 2.53 | 76.0 | 234.0 | — | — |
| 1 | escribir | 8.01 | 12477 | 2353 | 6957 | 0 | 0 | 4.71 | 71.6 | 468.0 | — | — |
| 1 | mixto | 8.31 | 12028 | 2548 | 6426 | 0 | 0 | 5.05 | 74.3 | 585.0 | — | — |
| 2 | leer | 1.46 | 68654 | 407 | 1362 | 0 | 0 | 2.56 | 85.2 | 585.0 | — | — |
| 2 | escribir | 8.29 | 12060 | 2460 | 7056 | 0 | 0 | 4.81 | 81.9 | 819.0 | — | — |
| 2 | mixto | 7.65 | 13080 | 2325 | 6517 | 0 | 0 | 4.81 | 81.7 | 936.9 | — | — |
| 3 | leer | 1.45 | 69085 | 403 | 1401 | 0 | 0 | 2.52 | 93.9 | 936.9 | — | — |
| 3 | escribir | 8.00 | 12496 | 2356 | 6935 | 0 | 0 | 4.59 | 89.7 | 1048.7 | — | — |
| 3 | mixto | 27.58 | 3626 | 2368 | 74188 | 0 | 0 | 5.66 | 90.5 | 981.6 | — | — |

- contar: 100000 claves, 100000000 bytes de valores, huella `87f20a195bae4fe7` (0.69 s)
- disco en gl-ser-kv-etcd:/etcd-data: **1089.3 MiB**
```
1115404	/etcd-data
total 12
drwxr-xr-x    3 root     root          4096 Dec  3 18:47 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:48 ..
drwx------    4 root     root          4096 Dec  3 18:47 member
```

## Resumen (mediana de 3)

✅ Mismo estado: los dos terminan con 100000 claves y la misma huella `87f20a195bae4fe7`; todas las lecturas comprobadas byte a byte, 0 errores.

| medida | etcd | TiKV | unidad |
|---|---:|---:|---|
| carga 100.000 claves | 12677 | 10849 | ops/s |
| leer | 69085 | 97631 | ops/s |
| leer | 403 | 243 | µs p50 |
| leer | 1362 | 686 | µs p99 |
| leer | 2.53 | 2.12 | CPU-s servidor |
| escribir | 12477 | 12593 | ops/s |
| escribir | 2356 | 2403 | µs p50 |
| escribir | 6957 | 3876 | µs p99 |
| escribir | 4.71 | 4.77 | CPU-s servidor |
| mixto | 12028 | 24111 | ops/s |
| mixto | 2368 | 1580 | µs p50 |
| mixto | 6517 | 3253 | µs p99 |
| mixto | 5.05 | 5.79 | CPU-s servidor |
| CPU-s del PD por fase (mediana) | — | 0.10 | s |
| anon máx. (memoria propia) | 93.9 | 2018.5 | MiB |
| anon máx. del PD | — | 63.6 | MiB |
| listo tras docker run | 0.8 | 3.7 | s |
| disco | 1089.3 | 11583.2 (+ PD 122.3) | MiB |

> Terminó 2026-12-03 13:48. Producir vivo al terminar: ninguno. CPU de Windows: 1 %.
