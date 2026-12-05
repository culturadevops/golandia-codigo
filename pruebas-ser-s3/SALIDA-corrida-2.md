# MinIO (Go) contra Garage (Rust) · corrida 2

> 2026-12-03 12:32, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_s3.py 2`. Servidor: 2 CPU y 1 GiB; cliente boto3: 4 CPU y 2 GiB, 32 peticiones a la vez. Ajenos: ninguno; CPU de Windows: 2 %.

## 0 · Versiones e imágenes

- minio: imagen `gl-ser-1018-minio:1` **39575932 bytes** (37.7 MiB) · `minio version DEVELOPMENT.2025-10-15T17-29-55Z (commit-id=9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a)`
- garage: imagen `dxflrs/garage:v2.6.0` **28221494 bytes** (26.9 MiB) · `garage v2.6.0 [features: bundled-libs, consul-discovery, fjall, journald, k2v, kubernetes-discovery, lmdb, metrics, sqlite, syslog, telemetry-otlp, webadmin]`

Orden de esta corrida: garage → minio

## garage

- garage: `docker run` volvió en 0.20 s; el puerto S3 respondió a los **0.26 s**
```
$ garage status
==== HEALTHY NODES ====
ID                Hostname      Address         Tags  Zone  Capacity          DataAvail  ResyncQueue  Version
3f2b0b7cabcef1de  dbf8e4821b0e  127.0.0.1:3901              NO ROLE ASSIGNED             0            v2.6.0
```
```
$ garage layout assign -z dc1 -c 10G 3f2b0b7cabcef1de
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
  3f2b0b7cabcef1de  []    256 (256 new)     9.3 GiB   9.3 GiB (100.0%)
  TOTAL                   256 (256 unique)  9.3 GiB   9.3 GiB (100.0%)


New cluster layout with updated role assignment has been applied in cluster.
Data will now be moved around between nodes accordingly.
```
```
$ garage key create banco
==== ACCESS KEY INFORMATION ====
Key ID:              GKe73f1667ef0b1b034c9b03c3
Key name:            banco
Secret key:          61489affee921b29c27e1d38b740a6bf8c680357a1e1647dee3faeb98a90b55d
Created:             2026-12-03 17:32:48.847 +00:00
Validity:            valid
Expiration:          never

Can create buckets:  false

==== BUCKETS FOR THIS KEY ====
Permissions  ID  Global aliases  Local aliases
```
```
$ garage bucket create banco
==== BUCKET INFORMATION ====
Bucket:          4f0230bea3a0fcfad0cb17252508b4e3afd0340915b1915342ed793e9ad1de62
Created:         2026-12-03 17:32:48.979 +00:00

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
Bucket:          4f0230bea3a0fcfad0cb17252508b4e3afd0340915b1915342ed793e9ad1de62
Created:         2026-12-03 17:32:48.979 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key                         Local aliases
RWO          GKe73f1667ef0b1b034c9b03c3  banco
```

- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en 0.91 s
- memoria en reposo (tras 5 s, máx. de 3 s): **9.2 MiB**

| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB | anon MiB | caché archivos MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | chicos-put | 2.279 | 1755.3 | 6.86 | 0 | 0 | 4.14 | 43.0 | 6.1 | 42.3 |
| 1 | chicos-get | 1.139 | 3511.5 | 13.72 | 0 | 0 | 1.84 | 43.7 | 6.2 | 42.4 |
| 1 | chicos-list | 0.187 |  |  | 0 | 0 | 0.02 | 39.3 | 6.3 | 42.4 |
| 1 | medianos-put | 0.771 | 259.4 | 259.4 | 0 | 0 | 1.40 | 66.0 | 6.2 | 243.2 |
| 1 | medianos-get | 0.307 | 650.4 | 650.38 | 0 | 0 | 0.26 | 53.5 | 6.3 | 243.4 |
| 1 | grande-put | 0.897 |  | 285.39 | 0 | 0 | 1.71 | 85.8 | 6.4 | 500.2 |
| 1 | grande-get | 0.305 |  | 838.57 | 0 | 0 | 0.16 | 58.7 | 6.4 | 500.5 |
| 1 | chicos-del | 0.772 |  |  | 0 | 0 | 0.81 | 58.2 | 6.4 | 502.1 |
| 2 | chicos-put | 2.221 | 1800.6 | 7.03 | 0 | 0 | 4.29 | 88.7 | 7.0 | 541.4 |
| 2 | chicos-get | 1.093 | 3657.9 | 14.29 | 0 | 0 | 1.79 | 88.0 | 7.0 | 541.8 |
| 2 | chicos-list | 0.188 |  |  | 0 | 0 | 0.02 | 83.4 | 7.1 | 541.8 |
| 2 | medianos-put | 0.796 | 251.4 | 251.37 | 0 | 0 | 1.22 | 125.5 | 7.0 | 742.7 |
| 2 | medianos-get | 0.300 | 666.4 | 666.37 | 0 | 0 | 0.54 | 108.1 | 7.1 | 743.0 |
| 2 | grande-put | 1.983 |  | 129.1 | 0 | 0 | 1.77 | 118.7 | 7.2 | 947.1 |
| 2 | grande-get | 0.340 |  | 752.41 | 0 | 0 | 0.67 | 104.0 | 7.2 | 947.1 |
| 2 | chicos-del | 1.220 |  |  | 0 | 0 | 1.23 | 104.5 | 7.3 | 953.6 |
| 3 | chicos-put | 2.345 | 1705.9 | 6.66 | 0 | 0 | 4.25 | 132.8 | 7.8 | 946.2 |
| 3 | chicos-get | 1.159 | 3452.1 | 13.48 | 0 | 0 | 1.82 | 132.7 | 7.8 | 944.8 |
| 3 | chicos-list | 0.192 |  |  | 0 | 0 | 0.03 | 128.8 | 7.9 | 944.9 |
| 3 | medianos-put | 0.791 | 252.9 | 252.95 | 0 | 0 | 1.21 | 165.7 | 7.9 | 930.5 |
| 3 | medianos-get | 0.300 | 666.2 | 666.24 | 0 | 0 | 0.22 | 139.6 | 8.0 | 930.7 |
| 3 | grande-put | 0.869 |  | 294.55 | 0 | 0 | 1.67 | 168.8 | 8.0 | 932.8 |
| 3 | grande-get | 0.289 |  | 884.35 | 0 | 0 | 0.56 | 139.7 | 7.9 | 928.3 |
| 3 | chicos-del | 1.109 |  |  | 0 | 0 | 1.18 | 136.3 | 8.0 | 936.4 |

- listado final: 603 objetos, 1434451968 bytes, huella `0a7f5a7d6c3c4b30`
- disco usado en /var/lib/garage: **1496.0 MiB** (los datos suman 1368.0 MiB)
- `docker stop`: 0.44 s

## minio

- minio: `docker run` volvió en 0.39 s; el puerto S3 respondió a los **0.57 s**
- MinIO: bucket por S3: `{'fase': 'bucket', 'rep': '0', 'creado': True}`
- memoria en reposo (tras 5 s, máx. de 3 s): **69.2 MiB**

| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB | anon MiB | caché archivos MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | chicos-put | 2.228 | 1795.6 | 7.01 | 0 | 0 | 4.33 | 241.2 | 221.8 | 31.4 |
| 1 | chicos-get | 1.050 | 3809.4 | 14.88 | 0 | 0 | 1.41 | 288.2 | 271.4 | 31.4 |
| 1 | chicos-list | 0.186 |  |  | 0 | 0 | 0.05 | 305.9 | 271.9 | 31.7 |
| 1 | medianos-put | 0.678 | 295.0 | 295.05 | 0 | 0 | 1.22 | 414.1 | 363.5 | 233.2 |
| 1 | medianos-get | 0.258 | 776.2 | 776.18 | 0 | 0 | 0.13 | 494.7 | 563.8 | 233.2 |
| 1 | grande-put | 2.535 |  | 100.96 | 0 | 0 | 0.66 | 624.3 | 577.7 | 415.3 |
| 1 | grande-get | 0.266 |  | 962.81 | 0 | 0 | 0.21 | 646.2 | 593.8 | 372.0 |
| 1 | chicos-del | 1.089 |  |  | 0 | 0 | 0.51 | 651.4 | 594.3 | 387.9 |
| 2 | chicos-put | 3.004 | 1331.7 | 5.2 | 0 | 0 | 4.57 | 667.3 | 540.9 | 393.8 |
| 2 | chicos-get | 1.060 | 3773.3 | 14.74 | 0 | 0 | 1.35 | 614.8 | 520.4 | 393.8 |
| 2 | chicos-list | 0.184 |  |  | 0 | 0 | 0.05 | 605.5 | 520.4 | 394.1 |
| 2 | medianos-put | 0.575 | 347.8 | 347.8 | 0 | 0 | 1.03 | 617.3 | 520.5 | 460.1 |
| 2 | medianos-get | 0.210 | 950.7 | 950.68 | 0 | 0 | 0.23 | 625.0 | 553.4 | 424.0 |
| 2 | grande-put | 0.474 |  | 540.26 | 0 | 0 | 0.58 | 648.0 | 561.4 | 421.9 |
| 2 | grande-get | 0.291 |  | 879.49 | 0 | 0 | 0.19 | 672.0 | 572.4 | 382.6 |
| 2 | chicos-del | 0.855 |  |  | 0 | 0 | 0.32 | 667.7 | 572.4 | 398.5 |
| 3 | chicos-put | 2.177 | 1837.7 | 7.18 | 0 | 0 | 4.35 | 705.7 | 594.5 | 381.3 |
| 3 | chicos-get | 1.107 | 3614.2 | 14.12 | 0 | 0 | 1.43 | 707.4 | 554.2 | 380.8 |
| 3 | chicos-list | 0.183 |  |  | 0 | 0 | 0.08 | 683.1 | 554.2 | 381.7 |
| 3 | medianos-put | 1.195 | 167.3 | 167.32 | 0 | 0 | 1.41 | 683.7 | 552.2 | 421.4 |
| 3 | medianos-get | 0.236 | 845.9 | 845.93 | 0 | 0 | 0.43 | 855.2 | 730.4 | 244.2 |
| 3 | grande-put | 0.523 |  | 489.18 | 0 | 0 | 0.49 | 861.2 | 741.4 | 238.1 |
| 3 | grande-get | 0.388 |  | 660.46 | 0 | 0 | 0.48 | 1016.3 | 637.5 | 336.9 |
| 3 | chicos-del | 1.872 |  |  | 0 | 0 | 0.71 | 1020.0 | 678.5 | 308.7 |

- listado final: 603 objetos, 1434451968 bytes, huella `0a7f5a7d6c3c4b30`
- disco usado en /data: **1473.4 MiB** (los datos suman 1368.0 MiB)
- `docker stop`: 0.30 s

## Resumen (mediana de 3)

✅ Mismo estado: los dos terminan con 603 objetos y 1434451968 bytes, huella `0a7f5a7d6c3c4b30`; todos los GET comprobados byte a byte (sha256), 0 errores.

| fase | MinIO | Garage | unidad |
|---|---:|---:|---|
| chicos-put | 1795.6 | 1755.3 | ops/s |
| chicos-get | 3773.3 | 3511.5 | ops/s |
| chicos-list | 0.1842 | 0.1877 | s |
| medianos-put | 295.05 | 252.95 | mib/s |
| medianos-get | 845.93 | 666.24 | mib/s |
| grande-put | 489.18 | 285.39 | mib/s |
| grande-get | 879.49 | 838.57 | mib/s |
| chicos-del | 1.0889 | 1.1087 | s |
| chicos-put · CPU-s servidor | 4.35 | 4.25 | s |
| chicos-get · CPU-s servidor | 1.41 | 1.82 | s |
| chicos-list · CPU-s servidor | 0.05 | 0.02 | s |
| medianos-put · CPU-s servidor | 1.22 | 1.22 | s |
| medianos-get · CPU-s servidor | 0.23 | 0.26 | s |
| grande-put · CPU-s servidor | 0.58 | 1.71 | s |
| grande-get · CPU-s servidor | 0.21 | 0.56 | s |
| chicos-del · CPU-s servidor | 0.51 | 1.18 | s |
| memoria máx. en toda la corrida | 1020.0 | 168.8 | MiB |
| anon máx. (memoria propia, tras cada fase) | 741.4 | 8.0 | MiB |
| memoria en reposo | 69.2 | 9.2 | MiB |
| arranque hasta responder | 0.57 | 0.26 | s |
| disco usado | 1473.4 | 1496.0 | MiB |

> Terminó 2026-12-03 12:35. Producir vivo al terminar: ninguno. CPU de Windows: 3 %.
