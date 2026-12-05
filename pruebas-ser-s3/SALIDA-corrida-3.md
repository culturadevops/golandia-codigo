# MinIO (Go) contra Garage (Rust) · corrida 3

> 2026-12-03 12:39, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_s3.py 3`. Servidor: 2 CPU y 1 GiB; cliente boto3: 4 CPU y 2 GiB, 32 peticiones a la vez. Ajenos: ninguno; CPU de Windows: 8 %.

## 0 · Versiones e imágenes

- minio: imagen `gl-ser-1018-minio:1` **39575932 bytes** (37.7 MiB) · `minio version DEVELOPMENT.2025-10-15T17-29-55Z (commit-id=9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a)`
- garage: imagen `dxflrs/garage:v2.6.0` **28221494 bytes** (26.9 MiB) · `garage v2.6.0 [features: bundled-libs, consul-discovery, fjall, journald, k2v, kubernetes-discovery, lmdb, metrics, sqlite, syslog, telemetry-otlp, webadmin]`

Orden de esta corrida: minio → garage

## minio

- minio: `docker run` volvió en 0.18 s; el puerto S3 respondió a los **0.38 s**
- MinIO: bucket por S3: `{'fase': 'bucket', 'rep': '0', 'creado': True}`
- memoria en reposo (tras 5 s, máx. de 3 s): **67.2 MiB**

| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB | anon MiB | caché archivos MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | chicos-put | 2.236 | 1789.2 | 6.99 | 0 | 0 | 4.32 | 244.2 | 207.0 | 48.9 |
| 1 | chicos-get | 1.038 | 3854.8 | 15.06 | 0 | 0 | 1.38 | 253.0 | 218.3 | 48.9 |
| 1 | chicos-list | 0.186 |  |  | 0 | 0 | 0.05 | 275.5 | 225.6 | 49.2 |
| 1 | medianos-put | 0.600 | 333.1 | 333.15 | 0 | 0 | 1.20 | 396.8 | 334.2 | 252.6 |
| 1 | medianos-get | 0.229 | 872.2 | 872.23 | 0 | 0 | 0.26 | 482.9 | 445.4 | 252.6 |
| 1 | grande-put | 0.481 |  | 532.48 | 0 | 0 | 0.59 | 530.9 | 461.4 | 508.7 |
| 1 | grande-get | 0.256 |  | 999.65 | 0 | 0 | 0.13 | 544.1 | 477.4 | 485.0 |
| 1 | chicos-del | 0.937 |  |  | 0 | 0 | 0.48 | 564.6 | 486.8 | 500.9 |
| 2 | chicos-put | 2.410 | 1659.5 | 6.48 | 0 | 0 | 4.74 | 646.1 | 555.4 | 428.3 |
| 2 | chicos-get | 1.159 | 3451.2 | 13.48 | 0 | 0 | 1.50 | 649.9 | 534.4 | 425.3 |
| 2 | chicos-list | 0.183 |  |  | 0 | 0 | 0.05 | 640.4 | 534.4 | 425.6 |
| 2 | medianos-put | 0.804 | 248.9 | 248.87 | 0 | 0 | 1.10 | 648.8 | 537.8 | 442.6 |
| 2 | medianos-get | 0.207 | 967.1 | 967.1 | 0 | 0 | 0.29 | 783.9 | 676.9 | 308.1 |
| 2 | grande-put | 1.521 |  | 168.35 | 0 | 0 | 0.41 | 796.0 | 689.9 | 297.0 |
| 2 | grande-get | 0.288 |  | 887.31 | 0 | 0 | 0.27 | 869.2 | 705.9 | 274.5 |
| 2 | chicos-del | 2.029 |  |  | 0 | 0 | 0.66 | 795.3 | 611.5 | 308.4 |
| 3 | chicos-put | 2.188 | 1827.8 | 7.14 | 0 | 0 | 4.32 | 794.2 | 541.9 | 308.0 |
| 3 | chicos-get | 1.024 | 3905.7 | 15.26 | 0 | 0 | 1.30 | 663.2 | 523.9 | 308.0 |
| 3 | chicos-list | 0.187 |  |  | 0 | 0 | 0.05 | 656.4 | 523.9 | 308.2 |
| 3 | medianos-put | 0.564 | 354.8 | 354.8 | 0 | 0 | 1.04 | 662.6 | 524.0 | 453.8 |
| 3 | medianos-get | 0.210 | 953.7 | 953.71 | 0 | 0 | 0.24 | 694.9 | 627.1 | 346.3 |
| 3 | grande-put | 0.476 |  | 537.7 | 0 | 0 | 0.67 | 782.0 | 639.1 | 338.6 |
| 3 | grande-get | 0.263 |  | 973.22 | 0 | 0 | 0.11 | 871.4 | 655.1 | 298.5 |
| 3 | chicos-del | 0.863 |  |  | 0 | 0 | 0.36 | 942.0 | 655.1 | 314.4 |

- listado final: 603 objetos, 1434451968 bytes, huella `0a7f5a7d6c3c4b30`
- disco usado en /data: **1473.3 MiB** (los datos suman 1368.0 MiB)
- `docker stop`: 0.30 s

## garage

- garage: `docker run` volvió en 0.24 s; el puerto S3 respondió a los **0.28 s**
```
$ garage status
==== HEALTHY NODES ====
ID                Hostname      Address         Tags  Zone  Capacity          DataAvail  ResyncQueue  Version
9be827fe4fb37b81  b06521df7ecb  127.0.0.1:3901              NO ROLE ASSIGNED             0            v2.6.0
```
```
$ garage layout assign -z dc1 -c 10G 9be827fe4fb37b81
Role changes are staged but not yet committed.
Use `garage layout show` to view staged role changes,
and `garage layout apply` to enact staged changes.
```
```
$ garage layout apply --version 1
==== COMPUTATION OF A NEW PARTITION ASSIGNATION ====

Partitions are replicated 1 times on at least 1 distinct zones.

Optimal partition size:                     37.3 MiB
Usable capacity / total cluster capacity:   9.3 GiB / 9.3 GiB (100.0 %)
Effective capacity (replication factor 1):  9.3 GiB

dc1                 Tags  Partitions        Capacity  Usable capacity
  9be827fe4fb37b81  []    256 (256 new)     9.3 GiB   9.3 GiB (100.0%)
  TOTAL                   256 (256 unique)  9.3 GiB   9.3 GiB (100.0%)


New cluster layout with updated role assignment has been applied in cluster.
Data will now be moved around between nodes accordingly.
```
```
$ garage key create banco
==== ACCESS KEY INFORMATION ====
Key ID:              GK3621a473fdb8aae3a35bad1e
Key name:            banco
Secret key:          0f58fb6893a31b2a81023397c100806dc65c2ff8258f6b0bc4df4c81b4c63330
Created:             2026-12-03 17:40:22.248 +00:00
Validity:            valid
Expiration:          never

Can create buckets:  false

==== BUCKETS FOR THIS KEY ====
Permissions  ID  Global aliases  Local aliases
```
```
$ garage bucket create banco
==== BUCKET INFORMATION ====
Bucket:          ee0f642138f4dba323d4495a8a125ced162ae75c36195947ef2b05276a730f0c
Created:         2026-12-03 17:40:22.380 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key    Local aliases
```
```
$ garage bucket allow --read --write --owner banco --key banco
==== BUCKET INFORMATION ====
Bucket:          ee0f642138f4dba323d4495a8a125ced162ae75c36195947ef2b05276a730f0c
Created:         2026-12-03 17:40:22.380 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key                         Local aliases
RWO          GK3621a473fdb8aae3a35bad1e  banco
```

- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en 0.89 s
- memoria en reposo (tras 5 s, máx. de 3 s): **8.3 MiB**

| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB | anon MiB | caché archivos MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | chicos-put | 2.126 | 1881.6 | 7.35 | 0 | 0 | 4.15 | 23.7 | 6.5 | 24.6 |
| 1 | chicos-get | 1.111 | 3602.1 | 14.07 | 0 | 0 | 1.81 | 25.8 | 6.5 | 24.6 |
| 1 | chicos-list | 0.190 |  |  | 0 | 0 | 0.02 | 21.5 | 6.5 | 24.6 |
| 1 | medianos-put | 0.748 | 267.5 | 267.51 | 0 | 0 | 1.39 | 75.9 | 6.5 | 224.9 |
| 1 | medianos-get | 0.274 | 730.6 | 730.57 | 0 | 0 | 0.19 | 40.8 | 6.6 | 225.1 |
| 1 | grande-put | 0.908 |  | 281.78 | 0 | 0 | 1.68 | 62.2 | 6.6 | 481.6 |
| 1 | grande-get | 0.281 |  | 909.85 | 0 | 0 | 0.55 | 40.8 | 6.7 | 481.9 |
| 1 | chicos-del | 0.735 |  |  | 0 | 0 | 0.83 | 39.2 | 6.7 | 483.5 |
| 2 | chicos-put | 2.177 | 1837.6 | 7.18 | 0 | 0 | 4.23 | 63.4 | 7.3 | 518.1 |
| 2 | chicos-get | 1.104 | 3624.4 | 14.16 | 0 | 0 | 1.82 | 63.5 | 7.3 | 518.3 |
| 2 | chicos-list | 0.190 |  |  | 0 | 0 | 0.03 | 59.4 | 7.4 | 518.3 |
| 2 | medianos-put | 0.786 | 254.5 | 254.53 | 0 | 0 | 1.25 | 98.2 | 7.3 | 719.1 |
| 2 | medianos-get | 0.300 | 667.1 | 667.08 | 0 | 0 | 0.23 | 77.8 | 7.4 | 719.3 |
| 2 | grande-put | 0.933 |  | 274.38 | 0 | 0 | 1.73 | 111.4 | 7.4 | 945.8 |
| 2 | grande-get | 0.290 |  | 883.32 | 0 | 0 | 0.16 | 81.5 | 7.3 | 942.2 |
| 2 | chicos-del | 1.001 |  |  | 0 | 0 | 1.12 | 81.1 | 7.4 | 949.1 |
| 3 | chicos-put | 2.147 | 1863.4 | 7.28 | 0 | 0 | 4.22 | 105.2 | 8.0 | 945.4 |
| 3 | chicos-get | 1.120 | 3571.1 | 13.95 | 0 | 0 | 1.82 | 107.0 | 8.0 | 945.4 |
| 3 | chicos-list | 0.199 |  |  | 0 | 0 | 0.03 | 102.8 | 8.0 | 945.5 |
| 3 | medianos-put | 0.808 | 247.5 | 247.54 | 0 | 0 | 1.21 | 145.9 | 8.0 | 935.0 |
| 3 | medianos-get | 0.302 | 662.8 | 662.81 | 0 | 0 | 0.24 | 112.5 | 8.1 | 931.3 |
| 3 | grande-put | 0.907 |  | 282.35 | 0 | 0 | 1.68 | 128.2 | 8.1 | 939.6 |
| 3 | grande-get | 0.292 |  | 877.96 | 0 | 0 | 0.56 | 107.1 | 8.1 | 930.6 |
| 3 | chicos-del | 1.584 |  |  | 0 | 0 | 1.33 | 110.7 | 8.1 | 941.7 |

- listado final: 603 objetos, 1434451968 bytes, huella `0a7f5a7d6c3c4b30`
- disco usado en /var/lib/garage: **1499.6 MiB** (los datos suman 1368.0 MiB)
- `docker stop`: 0.43 s

## Resumen (mediana de 3)

✅ Mismo estado: los dos terminan con 603 objetos y 1434451968 bytes, huella `0a7f5a7d6c3c4b30`; todos los GET comprobados byte a byte (sha256), 0 errores.

| fase | MinIO | Garage | unidad |
|---|---:|---:|---|
| chicos-put | 1789.2 | 1863.4 | ops/s |
| chicos-get | 3854.8 | 3602.1 | ops/s |
| chicos-list | 0.1856 | 0.1895 | s |
| medianos-put | 333.15 | 254.53 | mib/s |
| medianos-get | 953.71 | 667.08 | mib/s |
| grande-put | 532.48 | 281.78 | mib/s |
| grande-get | 973.22 | 883.32 | mib/s |
| chicos-del | 0.9369 | 1.0013 | s |
| chicos-put · CPU-s servidor | 4.32 | 4.22 | s |
| chicos-get · CPU-s servidor | 1.38 | 1.82 | s |
| chicos-list · CPU-s servidor | 0.05 | 0.03 | s |
| medianos-put · CPU-s servidor | 1.10 | 1.25 | s |
| medianos-get · CPU-s servidor | 0.26 | 0.23 | s |
| grande-put · CPU-s servidor | 0.59 | 1.68 | s |
| grande-get · CPU-s servidor | 0.13 | 0.55 | s |
| chicos-del · CPU-s servidor | 0.48 | 1.12 | s |
| memoria máx. en toda la corrida | 942.0 | 145.9 | MiB |
| anon máx. (memoria propia, tras cada fase) | 705.9 | 8.1 | MiB |
| memoria en reposo | 67.2 | 8.3 | MiB |
| arranque hasta responder | 0.38 | 0.28 | s |
| disco usado | 1473.3 | 1499.6 | MiB |

> Terminó 2026-12-03 12:41. Producir vivo al terminar: ninguno. CPU de Windows: 6 %.
