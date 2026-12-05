# etcd (Go) contra TiKV (Rust) · corrida 2

> 2026-12-03 13:15, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_kv.py 2`. etcd y TiKV: 2 CPU y 2g; PD: 1 CPU y 512 MiB; cliente: 4 CPU, 32 a la vez. Ajenos: ninguno; CPU de Windows: 91 %.

## 0 · Versiones e imágenes

- `gcr.io/etcd-development/etcd:v3.7.4`: **23070607 bytes** (22.0 MiB)
- `pingcap/pd:v8.5.8`: **255200463 bytes** (243.4 MiB)
- `pingcap/tikv:v8.5.8`: **845628336 bytes** (806.5 MiB)
- `gl-ser-kv-cliente:1`: **46510500 bytes** (44.4 MiB)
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

- tikv: listo para leer y escribir a los **4.2 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-tikv: anon 1990.9 MiB · caché de archivos 42.3 MiB
- en reposo, gl-ser-kv-pd: anon 33.4 MiB · caché de archivos 0.5 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 11.54 | 8663 | 3491 | 6628 | 0 | 0 | 8.59 | 1977.1 | 50.2 | 0.51 | 50.6 |
| 1 | leer | 1.40 | 71537 | 283 | 1065 | 0 | 0 | 2.85 | 1962.9 | 53.7 | 0.08 | 50.6 |
| 1 | escribir | 17.21 | 5810 | 3241 | 42355 | 0 | 0 | 8.50 | 1917.5 | 114.1 | 0.67 | 50.8 |
| 1 | mixto | 5.42 | 18447 | 1924 | 4811 | 0 | 0 | 9.25 | 1889.3 | 141.5 | 0.25 | 51.6 |
| 2 | leer | 1.60 | 62392 | 290 | 1116 | 0 | 0 | 3.02 | 1876.3 | 141.0 | 0.09 | 51.6 |
| 2 | escribir | 10.58 | 9453 | 3251 | 5637 | 0 | 0 | 8.57 | 1844.0 | 178.3 | 0.43 | 51.6 |
| 2 | mixto | 5.44 | 18398 | 1903 | 4715 | 0 | 0 | 9.23 | 1826.0 | 197.8 | 0.23 | 51.7 |
| 3 | leer | 1.53 | 65207 | 289 | 1013 | 0 | 0 | 3.02 | 1754.9 | 202.3 | 0.09 | 51.7 |
| 3 | escribir | 19.92 | 5021 | 3855 | 47958 | 0 | 0 | 12.31 | 1822.0 | 205.2 | 0.97 | 51.8 |
| 3 | mixto | 7.01 | 14267 | 2103 | 8313 | 0 | 0 | 12.89 | 1807.2 | 190.9 | 0.39 | 56.2 |

- contar: 100000 claves, 100000000 bytes de valores, huella `86f01a3b7ad1fa19` (0.31 s)
- disco en gl-ser-kv-tikv:/data: **11583.2 MiB**
```
11861172	/data
total 10557824
drwxr-xr-x    6 root     root          4096 Dec  3 18:15 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:17 ..
-rw-r--r--    1 root     root             0 Dec  3 18:15 LOCK
drwxr-xr-x    3 root     root          4096 Dec  3 18:17 db
drwxr-xr-x    4 root     root          4096 Dec  3 18:15 import
-rw-r--r--    1 root     root         22141 Dec  3 18:15 last_tikv.toml
drwxr-xr-x    2 root     root          4096 Dec  3 18:17 raft-engine
-rw-r--r--    1 root     root             0 Dec  3 18:15 raftdb.info
-rw-r--r--    1 root     root        139318 Dec  3 18:17 rocksdb.info
drwxr-xr-x    2 root     root          4096 Dec  3 18:15 snap
-rw-r--r--    1 root     root     10811011768 Dec  3 18:15 space_placeholder_file
```
- disco en gl-ser-kv-pd:/data: **122.3 MiB**
```
125228	/data
total 108
drwxr-xr-x    5 root     root          4096 Dec  3 18:16 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:17 ..
-rw-r--r--    1 root     root         86016 Dec  3 18:16 dashboard.sqlite.db
drwxr-xr-x    2 root     root          4096 Dec  3 18:15 hot-region
drwx------    4 root     root          4096 Dec  3 18:15 member
drwxr-xr-x    2 root     root          4096 Dec  3 18:15 region-meta
```

## etcd

- etcd: listo para leer y escribir a los **0.9 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-etcd: anon 7.2 MiB · caché de archivos 0.2 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 15.72 | 6361 | 3453 | 29135 | 0 | 0 | 10.19 | 62.2 | 234.2 | — | — |
| 1 | leer | 6.31 | 15860 | 908 | 26609 | 0 | 0 | 9.98 | 72.6 | 234.2 | — | — |
| 1 | escribir | 10.61 | 9423 | 2951 | 11260 | 0 | 0 | 9.21 | 73.4 | 468.2 | — | — |
| 1 | mixto | 10.16 | 9846 | 3015 | 7829 | 0 | 0 | 9.85 | 73.3 | 584.9 | — | — |
| 2 | leer | 2.28 | 43842 | 610 | 2484 | 0 | 0 | 4.29 | 84.4 | 585.4 | — | — |
| 2 | escribir | 17.47 | 5724 | 3212 | 54380 | 0 | 0 | 8.73 | 79.1 | 819.4 | — | — |
| 2 | mixto | 12.82 | 7800 | 3077 | 29487 | 0 | 0 | 10.36 | 80.0 | 814.6 | — | — |
| 3 | leer | 2.26 | 44169 | 613 | 2342 | 0 | 0 | 4.28 | 90.7 | 814.6 | — | — |
| 3 | escribir | 10.65 | 9394 | 3112 | 9020 | 0 | 0 | 8.73 | 88.4 | 1048.6 | — | — |
| 3 | mixto | 9.83 | 10172 | 2958 | 6977 | 0 | 0 | 8.56 | 89.4 | 1043.4 | — | — |

- contar: 100000 claves, 100000000 bytes de valores, huella `c9248f6c895a4bef` (1.19 s)
- disco en gl-ser-kv-etcd:/etcd-data: **1150.8 MiB**
```
1178424	/etcd-data
total 12
drwxr-xr-x    3 root     root          4096 Dec  3 18:17 .
drwxr-xr-x    1 root     root          4096 Dec  3 18:19 ..
drwx------    4 root     root          4096 Dec  3 18:17 member
```

## Resumen (mediana de 3)

⛔ los dos NO terminan con las mismas claves y valores: se para.
