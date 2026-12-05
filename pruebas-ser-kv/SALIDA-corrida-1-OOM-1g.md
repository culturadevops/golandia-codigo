# etcd (Go) contra TiKV (Rust) · corrida 1

> 2026-12-03 12:51, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_kv.py 1`. etcd y TiKV: 2 CPU y 1 GiB; PD: 1 CPU y 512 MiB; cliente: 4 CPU, 32 a la vez. Ajenos: ninguno; CPU de Windows: 28 %.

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

Orden de esta corrida: etcd → tikv

## etcd

- etcd: listo para leer y escribir a los **1.7 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-etcd: anon 7.2 MiB · caché de archivos 0.0 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | carga | 9.82 | 10180 | 2636 | 9851 | 0 | 0 | 6.32 | 63.7 | 232.8 | — | — |
| 1 | leer | 1.69 | 59067 | 462 | 1669 | 0 | 0 | 3.18 | 72.7 | 233.3 | — | — |
| 1 | escribir | 8.16 | 12255 | 2328 | 7299 | 0 | 0 | 5.54 | 73.2 | 444.4 | — | — |
| 1 | mixto | 16.88 | 5926 | 2766 | 60642 | 0 | 0 | 7.76 | 74.9 | 557.3 | — | — |
| 2 | leer | 1.72 | 58062 | 469 | 1705 | 0 | 0 | 3.03 | 83.9 | 562.6 | — | — |
| 2 | escribir | 7.40 | 13521 | 2190 | 6409 | 0 | 0 | 5.07 | 80.1 | 749.6 | — | — |
| 2 | mixto | 7.45 | 13420 | 2249 | 5974 | 0 | 0 | 5.53 | 81.9 | 866.8 | — | — |
| 3 | leer | 1.69 | 59263 | 458 | 1674 | 0 | 0 | 3.12 | 94.0 | 868.4 | — | — |
| 3 | escribir | 7.59 | 13178 | 2256 | 6536 | 0 | 0 | 4.99 | 90.9 | 903.5 | — | — |
| 3 | mixto | 15.14 | 6606 | 2345 | 60166 | 0 | 0 | 5.82 | 90.2 | 875.7 | — | — |

- contar: 100000 claves, 100000000 bytes de valores, huella `57f9c24cb81ba19b` (1.36 s)
- disco en gl-ser-kv-etcd:/etcd-data: **1150.8 MiB**
```
1178388	/etcd-data
total 12
drwxr-xr-x    3 root     root          4096 Dec  3 17:52 .
drwxr-xr-x    1 root     root          4096 Dec  3 17:53 ..
drwx------    4 root     root          4096 Dec  3 17:52 member
```

## tikv

- tikv: listo para leer y escribir a los **1.9 s** de `docker run` (1 intentos; cada intento arranca el contenedor del cliente)
- en reposo, gl-ser-kv-tikv: anon 1011.5 MiB · caché de archivos 0.0 MiB
- en reposo, gl-ser-kv-pd: anon 32.7 MiB · caché de archivos 0.2 MiB

| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
