# MinIO contra Garage · diagnóstico de escritura (fsync)

> 2026-12-03 12:35, candado tomado, producir vivo: ninguno. Mismas imágenes, mismos límites y mismo cliente que la corrida.


## minio

- minio: `docker run` volvió en 0.21 s; el puerto S3 respondió a los **0.41 s**

### A · minio: strace -c durante 200 PUT de 1 MiB (resultado del cliente: 0.63 s, 0 errores)

```
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 17.64    3.359681       16798       200           fdatasync
 13.54    2.579933        2572      1003           write
  4.81    0.916087        1143       801       401 openat
------ ----------- ----------- --------- --------- ----------------
100.00   19.050559        1189     16018      4175 total
```

### B · minio: subir, 3 veces

| rep | fase | s | obj/s | MiB/s | errores |
|---|---|---:|---:|---:|---:|
| 1 | chicos-put | 2.198 | 1819.9 | 7.11 | 0 |
| 1 | medianos-put | 0.514 | 389.2 | 389.16 | 0 |
| 1 | grande-put | 0.487 |  | 526.06 | 0 |
| 2 | chicos-put | 2.194 | 1823.0 | 7.12 | 0 |
| 2 | medianos-put | 1.660 | 120.5 | 120.48 | 0 |
| 2 | grande-put | 2.821 |  | 90.76 | 0 |
| 3 | chicos-put | 3.466 | 1154.2 | 4.51 | 0 |
| 3 | medianos-put | 1.712 | 116.8 | 116.79 | 0 |
| 3 | grande-put | 1.887 |  | 135.67 | 0 |

## garage

- garage: `docker run` volvió en 0.65 s; el puerto S3 respondió a los **0.67 s**
```
$ garage status
==== HEALTHY NODES ====
ID                Hostname      Address         Tags  Zone  Capacity          DataAvail  ResyncQueue  Version
07855508c1e71855  de9821d59c8d  127.0.0.1:3901              NO ROLE ASSIGNED             0            v2.6.0
```
```
$ garage layout assign -z dc1 -c 10G 07855508c1e71855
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
  07855508c1e71855  []    256 (256 new)     9.3 GiB   9.3 GiB (100.0%)
  TOTAL                   256 (256 unique)  9.3 GiB   9.3 GiB (100.0%)


New cluster layout with updated role assignment has been applied in cluster.
Data will now be moved around between nodes accordingly.
```
```
$ garage key create banco
==== ACCESS KEY INFORMATION ====
Key ID:              GKf8a6945e970acdc621e60f72
Key name:            banco
Secret key:          178f681f33935a66c6026e767ac2f20998b0c9166a34dead4267f7157b2eca09
Created:             2026-12-03 17:36:01.522 +00:00
Validity:            valid
Expiration:          never

Can create buckets:  false

==== BUCKETS FOR THIS KEY ====
Permissions  ID  Global aliases  Local aliases
```
```
$ garage bucket create banco
==== BUCKET INFORMATION ====
Bucket:          f22af1bbec7ef2fe81d6149f0a043da233a22b2c740f82aa4084207af7be6d11
Created:         2026-12-03 17:36:01.651 +00:00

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
Bucket:          f22af1bbec7ef2fe81d6149f0a043da233a22b2c740f82aa4084207af7be6d11
Created:         2026-12-03 17:36:01.651 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key                         Local aliases
RWO          GKf8a6945e970acdc621e60f72  banco
```

- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en 0.85 s

### A · garage: strace -c durante 200 PUT de 1 MiB (resultado del cliente: 2.06 s, 0 errores)

```
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
  3.05    0.360192          22     15866           pwrite64
  1.29    0.152353         360       423           write
  0.41    0.048626          30      1615           writev
------ ----------- ----------- --------- --------- ----------------
100.00   11.808542         232     50877      3511 total
```

### B · garage: subir, 3 veces

| rep | fase | s | obj/s | MiB/s | errores |
|---|---|---:|---:|---:|---:|
| 1 | chicos-put | 2.341 | 1708.8 | 6.67 | 0 |
| 1 | medianos-put | 0.869 | 230.1 | 230.09 | 0 |
| 1 | grande-put | 0.995 |  | 257.2 | 0 |
| 2 | chicos-put | 2.204 | 1814.6 | 7.09 | 0 |
| 2 | medianos-put | 0.739 | 270.7 | 270.66 | 0 |
| 2 | grande-put | 0.923 |  | 277.24 | 0 |
| 3 | chicos-put | 2.264 | 1766.9 | 6.9 | 0 |
| 3 | medianos-put | 0.792 | 252.4 | 252.41 | 0 |
| 3 | grande-put | 0.874 |  | 292.79 | 0 |

## garage-fsync

- garage: `docker run` volvió en 0.20 s; el puerto S3 respondió a los **0.25 s**
```
$ garage status
==== HEALTHY NODES ====
ID                Hostname      Address         Tags  Zone  Capacity          DataAvail  ResyncQueue  Version
ff030d24d7a73ea6  f93712e8ba5e  127.0.0.1:3901              NO ROLE ASSIGNED             0            v2.6.0
```
```
$ garage layout assign -z dc1 -c 10G ff030d24d7a73ea6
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
  ff030d24d7a73ea6  []    256 (256 new)     9.3 GiB   9.3 GiB (100.0%)
  TOTAL                   256 (256 unique)  9.3 GiB   9.3 GiB (100.0%)


New cluster layout with updated role assignment has been applied in cluster.
Data will now be moved around between nodes accordingly.
```
```
$ garage key create banco
==== ACCESS KEY INFORMATION ====
Key ID:              GKcbb07e83b2628e55cf81bbae
Key name:            banco
Secret key:          88d550fd0325b7cf2345a3950386f4b3de71668c97d00c0221a44ac3d832974c
Created:             2026-12-03 17:36:30.248 +00:00
Validity:            valid
Expiration:          never

Can create buckets:  false

==== BUCKETS FOR THIS KEY ====
Permissions  ID  Global aliases  Local aliases
```
```
$ garage bucket create banco
==== BUCKET INFORMATION ====
Bucket:          b9fb94f6288640e53bbaf7fd1f3984862d86c222f0b6a52c51f23ab827d4a41b
Created:         2026-12-03 17:36:30.376 +00:00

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
Bucket:          b9fb94f6288640e53bbaf7fd1f3984862d86c222f0b6a52c51f23ab827d4a41b
Created:         2026-12-03 17:36:30.376 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key                         Local aliases
RWO          GKcbb07e83b2628e55cf81bbae  banco
```

- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en 0.86 s

### B · garage-fsync: subir, 3 veces

| rep | fase | s | obj/s | MiB/s | errores |
|---|---|---:|---:|---:|---:|
| 1 | chicos-put | 58.954 | 67.8 | 0.27 | 0 |
| 1 | medianos-put | 1.910 | 104.7 | 104.73 | 0 |
| 1 | grande-put | 1.260 |  | 203.16 | 0 |
| 2 | chicos-put | 38.077 | 105.0 | 0.41 | 0 |
| 2 | medianos-put | 1.905 | 105.0 | 104.98 | 0 |
| 2 | grande-put | 1.440 |  | 177.84 | 0 |
| 3 | chicos-put | 39.991 | 100.0 | 0.39 | 0 |
| 3 | medianos-put | 1.802 | 111.0 | 110.97 | 0 |
| 3 | grande-put | 1.536 |  | 166.72 | 0 |

## B · resumen (mediana de 3)

| fase | MinIO | Garage por defecto | Garage con fsync | unidad |
|---|---:|---:|---:|---|
| chicos-put | 1819.9 | 1766.9 | 100.0 | ops/s |
| medianos-put | 120.48 | 252.41 | 104.98 | mib/s |
| grande-put | 135.67 | 277.24 | 177.84 | mib/s |

> Terminó 2026-12-03 12:39. Producir vivo: ninguno.
