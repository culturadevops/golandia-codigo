# MinIO contra Garage · diagnóstico de escritura (fsync)

> 2026-12-03 12:29, candado tomado, producir vivo: ninguno. Mismas imágenes, mismos límites y mismo cliente que la corrida.


## minio

- minio: `docker run` volvió en 0.48 s; el puerto S3 respondió a los **1.39 s**

### A · minio: strace -c durante 200 PUT de 1 MiB (resultado del cliente: 0.99 s, 0 errores)

```
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 16.09    4.910737       24553       200           fdatasync
 14.21    4.336914        4328      1002           write
  2.30    0.703528         878       801       401 openat
------ ----------- ----------- --------- --------- ----------------
100.00   30.526843        1774     17201      4394 total
```

### B · minio: subir, 3 veces

| rep | fase | s | obj/s | MiB/s | errores |
|---|---|---:|---:|---:|---:|
| 1 | chicos-put | 2.797 | 1430.2 | 5.59 | 0 |
| 1 | medianos-put | 0.780 | 256.4 | 256.38 | 0 |
| 1 | grande-put | 1.837 |  | 139.35 | 0 |
| 2 | chicos-put | 3.642 | 1098.3 | 4.29 | 0 |
| 2 | medianos-put | 0.546 | 366.2 | 366.24 | 0 |
| 2 | grande-put | 0.484 |  | 528.65 | 0 |
| 3 | chicos-put | 2.426 | 1648.8 | 6.44 | 0 |
| 3 | medianos-put | 0.536 | 373.0 | 372.98 | 0 |
| 3 | grande-put | 0.485 |  | 527.68 | 0 |

## garage

- garage: `docker run` volvió en 0.21 s; el puerto S3 respondió a los **0.26 s**
```
$ garage status
==== HEALTHY NODES ====
ID                Hostname      Address         Tags  Zone  Capacity          DataAvail  ResyncQueue  Version
ea0f8c0caf369e3c  743f3d035a8b  127.0.0.1:3901              NO ROLE ASSIGNED             0            v2.6.0
```
```
$ garage layout assign -z dc1 -c 10G ea0f8c0caf369e3c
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
  ea0f8c0caf369e3c  []    256 (256 new)     9.3 GiB   9.3 GiB (100.0%)
  TOTAL                   256 (256 unique)  9.3 GiB   9.3 GiB (100.0%)


New cluster layout with updated role assignment has been applied in cluster.
Data will now be moved around between nodes accordingly.
```
```
$ garage key create banco
==== ACCESS KEY INFORMATION ====
Key ID:              GKcd7fbb28fbbfc60a6d8ad0b4
Key name:            banco
Secret key:          09e4c8689ac180783f018a6a0c268b6710c090e59c5ea15ee040c32a2c599b39
Created:             2026-12-03 17:30:12.477 +00:00
Validity:            valid
Expiration:          never

Can create buckets:  false

==== BUCKETS FOR THIS KEY ====
Permissions  ID  Global aliases  Local aliases
```
```
$ garage bucket create banco
==== BUCKET INFORMATION ====
Bucket:          1b5c5e0ef3d8d98b27a57a032f98339f6fd6a916f46a194b1c993fa3d9bc7d0e
Created:         2026-12-03 17:30:12.618 +00:00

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
Bucket:          1b5c5e0ef3d8d98b27a57a032f98339f6fd6a916f46a194b1c993fa3d9bc7d0e
Created:         2026-12-03 17:30:12.618 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key                         Local aliases
RWO          GKcd7fbb28fbbfc60a6d8ad0b4  banco
```

- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en 0.90 s

### A · garage: strace -c durante 200 PUT de 1 MiB (resultado del cliente: 1.69 s, 0 errores)

```
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
  3.63    0.247783          15     15935           pwrite64
  1.58    0.108052         255       423           write
  0.53    0.036107          21      1693           writev
------ ----------- ----------- --------- --------- ----------------
100.00    6.820606         129     52502      3879 total
```

### B · garage: subir, 3 veces

| rep | fase | s | obj/s | MiB/s | errores |
|---|---|---:|---:|---:|---:|
| 1 | chicos-put | 2.924 | 1367.8 | 5.34 | 0 |
| 1 | medianos-put | 0.929 | 215.2 | 215.24 | 0 |
| 1 | grande-put | 0.965 |  | 265.35 | 0 |
| 2 | chicos-put | 2.327 | 1718.8 | 6.71 | 0 |
| 2 | medianos-put | 0.802 | 249.2 | 249.24 | 0 |
| 2 | grande-put | 0.923 |  | 277.36 | 0 |
| 3 | chicos-put | 2.514 | 1591.0 | 6.21 | 0 |
| 3 | medianos-put | 0.786 | 254.4 | 254.41 | 0 |
| 3 | grande-put | 0.905 |  | 282.84 | 0 |

## garage-fsync

