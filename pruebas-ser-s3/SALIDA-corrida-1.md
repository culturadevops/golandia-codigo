# MinIO (Go) contra Garage (Rust) · corrida 1

> 2026-12-03 12:20, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_s3.py 1`. Servidor: 2 CPU y 1 GiB; cliente boto3: 4 CPU y 2 GiB, 32 peticiones a la vez. Ajenos: ninguno; CPU de Windows: 5 %.

## 0 · Versiones e imágenes

- minio: imagen `gl-ser-1018-minio:1` **39575932 bytes** (37.7 MiB) · `minio version DEVELOPMENT.2025-10-15T17-29-55Z (commit-id=9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a)`
- garage: imagen `dxflrs/garage:v2.6.0` **28221494 bytes** (26.9 MiB) · `garage v2.6.0 [features: bundled-libs, consul-discovery, fjall, journald, k2v, kubernetes-discovery, lmdb, metrics, sqlite, syslog, telemetry-otlp, webadmin]`

Orden de esta corrida: minio → garage

## minio

- minio: `docker run` volvió en 0.26 s; el puerto S3 respondió a los **0.46 s**
- MinIO: bucket por S3: `{'fase': 'bucket', 'rep': '0', 'creado': True}`
- memoria en reposo (tras 5 s, máx. de 3 s): **70.9 MiB**

| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | chicos-put | 2.584 | 1547.8 | 6.05 | 0 | 0 | 5.06 | 265.1 |
| 1 | chicos-get | 1.093 | 3660.6 | 14.3 | 0 | 0 | 1.45 | 274.6 |
| 1 | chicos-list | 0.196 |  |  | 0 | 0 | 0.05 | 303.8 |
| 1 | medianos-put | 1.885 | 106.1 | 106.12 | 0 | 0 | 1.29 | 414.8 |
| 1 | medianos-get | 0.248 | 807.5 | 807.47 | 0 | 0 | 0.53 | 601.4 |
| 1 | grande-put | 3.125 |  | 81.92 | 0 | 0 | 0.65 | 622.0 |
| 1 | grande-get | 0.282 |  | 908.79 | 0 | 0 | 0.21 | 637.1 |
| 1 | chicos-del | 1.486 |  |  | 0 | 0 | 0.46 | 654.0 |
| 2 | chicos-put | 4.218 | 948.2 | 3.7 | 0 | 0 | 4.43 | 692.8 |
| 2 | chicos-get | 1.044 | 3831.0 | 14.96 | 0 | 0 | 1.41 | 690.5 |
| 2 | chicos-list | 0.182 |  |  | 0 | 0 | 0.05 | 617.2 |
| 2 | medianos-put | 2.588 | 77.3 | 77.27 | 0 | 0 | 1.20 | 626.2 |
| 2 | medianos-get | 0.211 | 948.5 | 948.52 | 0 | 0 | 0.32 | 706.4 |
| 2 | grande-put | 0.808 |  | 316.82 | 0 | 0 | 0.76 | 721.1 |
| 2 | grande-get | 0.272 |  | 939.97 | 0 | 0 | 0.14 | 746.9 |
| 2 | chicos-del | 1.303 |  |  | 0 | 0 | 0.55 | 735.9 |
| 3 | chicos-put | 4.580 | 873.4 | 3.41 | 0 | 0 | 5.43 | 751.9 |
| 3 | chicos-get | 1.269 | 3152.6 | 12.32 | 0 | 0 | 1.62 | 748.4 |
| 3 | chicos-list | 0.199 |  |  | 0 | 0 | 0.06 | 756.9 |
| 3 | medianos-put | 3.922 | 51.0 | 51.0 | 0 | 0 | 1.67 | 763.3 |
| 3 | medianos-get | 0.304 | 656.8 | 656.82 | 0 | 0 | 0.40 | 798.7 |
| 3 | grande-put | 3.787 |  | 67.59 | 0 | 0 | 0.73 | 810.6 |
| 3 | grande-get | 0.407 |  | 629.32 | 0 | 0 | 0.41 | 1008.8 |
| 3 | chicos-del | 5.935 |  |  | 0 | 0 | 0.94 | 1024.0 |

- listado final: 603 objetos, 1434451968 bytes, huella `0a7f5a7d6c3c4b30`
- disco usado en /data: **1473.3 MiB** (los datos suman 1368.0 MiB)
- `docker stop`: 0.47 s

## garage

- garage: `docker run` volvió en 0.93 s; el puerto S3 respondió a los **0.97 s**
```
$ garage status
==== HEALTHY NODES ====
ID                Hostname      Address         Tags  Zone  Capacity          DataAvail  ResyncQueue  Version
ad2a0ecc49ea6470  94fedd2054d7  127.0.0.1:3901              NO ROLE ASSIGNED             0            v2.6.0
```
```
$ garage layout assign -z dc1 -c 10G ad2a0ecc49ea6470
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
  ad2a0ecc49ea6470  []    256 (256 new)     9.3 GiB   9.3 GiB (100.0%)
  TOTAL                   256 (256 unique)  9.3 GiB   9.3 GiB (100.0%)


New cluster layout with updated role assignment has been applied in cluster.
Data will now be moved around between nodes accordingly.
```
```
$ garage key create banco
==== ACCESS KEY INFORMATION ====
Key ID:              GKc34b3632b33956223eccd0d4
Key name:            banco
Secret key:          d4da0405b0a4b8561bc61819af6efc18cdc6cf27d8831a14b613ca1c7d263a7e
Created:             2026-12-03 17:22:35.294 +00:00
Validity:            valid
Expiration:          never

Can create buckets:  false

==== BUCKETS FOR THIS KEY ====
Permissions  ID  Global aliases  Local aliases
```
```
$ garage bucket create banco
==== BUCKET INFORMATION ====
Bucket:          4658a63c68dae7864cb1cabcbc290196ee88a096c6cfbd68d58677a3c96744b2
Created:         2026-12-03 17:22:35.435 +00:00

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
Bucket:          4658a63c68dae7864cb1cabcbc290196ee88a096c6cfbd68d58677a3c96744b2
Created:         2026-12-03 17:22:35.435 +00:00

Size:            0 B (0 B)
Objects:         0

Website access:  false

Global alias:    banco

==== KEYS FOR THIS BUCKET ====
Permissions  Access key                         Local aliases
RWO          GKc34b3632b33956223eccd0d4  banco
```

- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en 0.95 s
- memoria en reposo (tras 5 s, máx. de 3 s): **8.6 MiB**

| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | chicos-put | 2.429 | 1647.0 | 6.43 | 0 | 0 | 4.70 | 26.0 |
| 1 | chicos-get | 2.346 | 1705.0 | 6.66 | 0 | 0 | 4.16 | 26.9 |
| 1 | chicos-list | 0.205 |  |  | 0 | 0 | 0.03 | 21.8 |
| 1 | medianos-put | 1.632 | 122.6 | 122.58 | 0 | 0 | 2.91 | 62.7 |
| 1 | medianos-get | 0.960 | 208.3 | 208.31 | 0 | 0 | 1.77 | 39.7 |
| 1 | grande-put | 2.597 |  | 98.59 | 0 | 0 | 4.42 | 80.3 |
| 1 | grande-get | 0.735 |  | 348.16 | 0 | 0 | 1.47 | 43.1 |
| 1 | chicos-del | 0.967 |  |  | 0 | 0 | 1.26 | 41.1 |
| 2 | chicos-put | 3.098 | 1291.2 | 5.04 | 0 | 0 | 6.08 | 62.8 |
| 2 | chicos-get | 1.658 | 2413.1 | 9.43 | 0 | 0 | 2.94 | 64.8 |
| 2 | chicos-list | 0.227 |  |  | 0 | 0 | 0.03 | 60.6 |
| 2 | medianos-put | 1.603 | 124.7 | 124.72 | 0 | 0 | 2.13 | 98.4 |
| 2 | medianos-get | 0.514 | 389.3 | 389.26 | 0 | 0 | 0.87 | 77.3 |
| 2 | grande-put | 2.577 |  | 99.36 | 0 | 0 | 3.34 | 113.0 |
| 2 | grande-get | 0.348 |  | 736.39 | 0 | 0 | 0.69 | 81.1 |
| 2 | chicos-del | 1.847 |  |  | 0 | 0 | 1.57 | 82.5 |
| 3 | chicos-put | 2.779 | 1439.6 | 5.62 | 0 | 0 | 5.35 | 104.8 |
| 3 | chicos-get | 2.726 | 1467.3 | 5.73 | 0 | 0 | 4.76 | 109.7 |
| 3 | chicos-list | 0.243 |  |  | 0 | 0 | 0.02 | 105.7 |
| 3 | medianos-put | 2.177 | 91.9 | 91.85 | 0 | 0 | 4.13 | 140.7 |
| 3 | medianos-get | 0.502 | 398.7 | 398.68 | 0 | 0 | 0.91 | 110.7 |
| 3 | grande-put | 3.001 |  | 85.31 | 0 | 0 | 4.34 | 147.1 |
| 3 | grande-get | 0.509 |  | 503.14 | 0 | 0 | 0.99 | 113.8 |
| 3 | chicos-del | 2.179 |  |  | 0 | 0 | 2.02 | 111.4 |

- listado final: 603 objetos, 1434451968 bytes, huella `0a7f5a7d6c3c4b30`
- disco usado en /var/lib/garage: **1497.1 MiB** (los datos suman 1368.0 MiB)
- `docker stop`: 0.70 s

## Resumen (mediana de 3)

✅ Mismo estado: los dos terminan con 603 objetos y 1434451968 bytes, huella `0a7f5a7d6c3c4b30`; todos los GET comprobados byte a byte (sha256), 0 errores.

| fase | MinIO | Garage | unidad |
|---|---:|---:|---|
| chicos-put | 948.2 | 1439.6 | ops/s |
| chicos-get | 3660.6 | 1705.0 | ops/s |
| chicos-list | 0.1963 | 0.227 | s |
| medianos-put | 77.27 | 122.58 | mib/s |
| medianos-get | 807.47 | 389.26 | mib/s |
| grande-put | 81.92 | 98.59 | mib/s |
| grande-get | 908.79 | 503.14 | mib/s |
| chicos-del | 1.4856 | 1.8465 | s |
| chicos-put · CPU-s servidor | 5.06 | 5.35 | s |
| chicos-get · CPU-s servidor | 1.45 | 4.16 | s |
| chicos-list · CPU-s servidor | 0.05 | 0.03 | s |
| medianos-put · CPU-s servidor | 1.29 | 2.91 | s |
| medianos-get · CPU-s servidor | 0.40 | 0.91 | s |
| grande-put · CPU-s servidor | 0.73 | 4.34 | s |
| grande-get · CPU-s servidor | 0.21 | 0.99 | s |
| chicos-del · CPU-s servidor | 0.55 | 1.57 | s |
| memoria máx. en toda la corrida | 1024.0 | 147.1 | MiB |
| memoria en reposo | 70.9 | 8.6 | MiB |
| arranque hasta responder | 0.46 | 0.97 | s |
| disco usado | 1473.3 | 1497.1 | MiB |

> Terminó 2026-12-03 12:24. Producir vivo al terminar: ninguno. CPU de Windows: 35 %.
