# GORM (Go) contra SeaORM (Rust) · corrida 3

> 2026-12-03 14:15, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_orm.py 3`. Postgres 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 1 %.

## 0 · Versiones

- GORM: go 1.25.14 · gorm.io/driver/postgres v1.6.3 · gorm.io/gorm v1.31.2 · github.com/jackc/pgx/v5 v5.10.0 // indirect
- SeaORM: sea-orm 2.0.4 · sea-query 1.0.2 · sqlx-core 0.9.1 · sqlx-postgres 0.9.1 · tokio 1.54.1
- gorm: `COMPILAR_MS · 3784 · go · version · go1.25.14 · linux/amd64` (al construir la imagen)
- seaorm: `COMPILAR_MS · 13798 · rustc · 1.100.1 · (20ddd0171 · 2026-11-25)` (al construir la imagen)
- líneas de código de main.go (sin vacías ni comentarios de línea): **158**
- líneas de código de main.rs (sin vacías ni comentarios de línea): **189**

## 1 · Compilar (contenedor con 2 CPU y 4 GiB; dependencias ya descargadas)

| ORM | en limpio, s | tras cambiar una línea de main, s | binario, bytes |
|---|---:|---:|---:|
| gorm | 9.8 | 0.3 | 17759726 |
| seaorm | 40.8 | 4.9 | 5879544 |

- Postgres: `PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5) on x86_64-pc-linux-`
- orden: gorm → seaorm → gorm-sin-tx, 3 vueltas cada uno (la variante sin transacción, al final)


## gorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 6.793 | 1472 | 1.17 | 15.7 | 1.07 | 10004 | 0 | 0 |
| 1 | lote | 0.280 | 178356 | 0.08 | 43.3 | 0.22 | 5 | 0 | 0 |
| 1 | por_id | 0.217 | 92057 | 0.28 | 16.9 | 0.56 | 20050 | 1150000 | 0 |
| 1 | con_posts | 0.036 | 8276 | 0.07 | 18.4 | 0.00 | 666 | 30000 | 0 |
| 1 | actualizar | 0.691 | 14469 | 0.50 | 16.6 | 1.11 | 10034 | 0 | 0 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 7.142 | 1400 | 1.21 | 15.8 | 1.08 | 10004 | 0 | 0 |
| 2 | lote | 0.274 | 182509 | 0.09 | 43.1 | 0.21 | 5 | 0 | 0 |
| 2 | por_id | 0.205 | 97582 | 0.29 | 16.9 | 0.63 | 20050 | 1150000 | 0 |
| 2 | con_posts | 0.032 | 9373 | 0.06 | 18.0 | 0.00 | 666 | 30000 | 0 |
| 2 | actualizar | 0.693 | 14421 | 0.52 | 16.2 | 1.11 | 10034 | 0 | 0 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 7.158 | 1397 | 1.20 | 15.9 | 1.05 | 10004 | 0 | 0 |
| 3 | lote | 0.273 | 183085 | 0.09 | 43.2 | 0.21 | 5 | 0 | 0 |
| 3 | por_id | 0.227 | 88116 | 0.28 | 17.0 | 0.59 | 20050 | 1150000 | 0 |
| 3 | con_posts | 0.030 | 9894 | 0.06 | 17.8 | 0.00 | 666 | 30000 | 0 |
| 3 | actualizar | 0.707 | 14151 | 0.51 | 16.7 | 1.09 | 10034 | 0 | 0 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## seaorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 6.461 | 1548 | 0.87 | 12.1 | 0.97 | 10005 | 0 | 0 |
| 1 | lote | 0.327 | 152871 | 0.06 | 24.5 | 0.20 | 55 | 0 | 0 |
| 1 | por_id | 0.484 | 41351 | 0.60 | 11.7 | 0.78 | 20033 | 1150000 | 0 |
| 1 | con_posts | 0.037 | 8144 | 0.06 | 12.3 | 0.00 | 648 | 30000 | 0 |
| 1 | actualizar | 0.666 | 15020 | 0.37 | 11.9 | 0.93 | 10033 | 0 | 0 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 6.784 | 1474 | 0.91 | 12.2 | 0.99 | 10005 | 0 | 0 |
| 2 | lote | 0.318 | 157042 | 0.06 | 24.3 | 0.22 | 55 | 0 | 0 |
| 2 | por_id | 0.482 | 41467 | 0.57 | 12.2 | 0.72 | 20033 | 1150000 | 0 |
| 2 | con_posts | 0.037 | 8181 | 0.07 | 11.8 | 0.00 | 649 | 30000 | 0 |
| 2 | actualizar | 0.719 | 13902 | 0.38 | 11.9 | 0.96 | 10033 | 0 | 0 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 6.561 | 1524 | 0.91 | 12.6 | 0.95 | 10005 | 0 | 0 |
| 3 | lote | 0.311 | 160980 | 0.06 | 24.4 | 0.21 | 55 | 0 | 0 |
| 3 | por_id | 0.498 | 40181 | 0.60 | 12.2 | 0.81 | 20033 | 1150000 | 0 |
| 3 | con_posts | 0.037 | 8031 | 0.07 | 11.7 | 0.00 | 647 | 30000 | 0 |
| 3 | actualizar | 0.676 | 14785 | 0.37 | 11.8 | 0.93 | 10033 | 0 | 0 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## gorm-sin-tx

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 5.805 | 1723 | 0.54 | 15.9 | 0.72 | 10022 | 0 | 0 |
| 1 | lote | 0.318 | 157363 | 0.08 | 43.7 | 0.22 | 55 | 0 | 0 |
| 1 | por_id | 0.220 | 90801 | 0.28 | 16.9 | 0.58 | 20050 | 1150000 | 0 |
| 1 | con_posts | 0.032 | 9358 | 0.06 | 18.3 | 0.00 | 666 | 30000 | 0 |
| 1 | actualizar | 0.639 | 15645 | 0.23 | 16.1 | 0.38 | 10050 | 0 | 0 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 5.533 | 1807 | 0.54 | 15.7 | 0.71 | 10005 | 0 | 0 |
| 2 | lote | 0.319 | 156524 | 0.09 | 43.3 | 0.20 | 55 | 0 | 0 |
| 2 | por_id | 0.202 | 98980 | 0.29 | 16.7 | 0.59 | 20050 | 1150000 | 0 |
| 2 | con_posts | 0.034 | 8696 | 0.07 | 17.5 | 0.00 | 666 | 30000 | 0 |
| 2 | actualizar | 0.738 | 13557 | 0.24 | 16.7 | 0.81 | 10050 | 0 | 0 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 5.845 | 1711 | 0.52 | 15.7 | 0.60 | 10005 | 0 | 0 |
| 3 | lote | 0.308 | 162454 | 0.09 | 43.4 | 0.21 | 55 | 0 | 0 |
| 3 | por_id | 0.195 | 102347 | 0.29 | 16.8 | 0.63 | 20050 | 1150000 | 0 |
| 3 | con_posts | 0.033 | 9010 | 0.06 | 17.9 | 0.00 | 666 | 30000 | 0 |
| 3 | actualizar | 0.647 | 15457 | 0.23 | 16.5 | 0.75 | 10050 | 0 | 0 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## Resumen (mediana de 3 vueltas)

✅ Mismo estado: tras cada vuelta, con los tres, `10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151`; por_id suma 1150000 edades y con_posts cuenta 30000 posts en los tres.

| fase | medida | GORM | SeaORM | GORM sin transacción |
|---|---|---:|---:|---:|
| insertar | ops/s | 1400 | 1524 | 1723 |
| insertar | CPU-s programa | 1.20 | 0.91 | 0.54 |
| insertar | memoria máx. programa MiB | 15.8 | 12.2 | 15.7 |
| insertar | CPU-s Postgres | 1.07 | 0.97 | 0.71 |
| insertar | transacciones | 10004 | 10005 | 10005 |
| lote | ops/s | 182509 | 157042 | 157363 |
| lote | CPU-s programa | 0.09 | 0.06 | 0.09 |
| lote | memoria máx. programa MiB | 43.2 | 24.4 | 43.4 |
| lote | CPU-s Postgres | 0.21 | 0.21 | 0.21 |
| lote | transacciones | 5 | 55 | 55 |
| por_id | ops/s | 92057 | 41351 | 98980 |
| por_id | CPU-s programa | 0.28 | 0.60 | 0.29 |
| por_id | memoria máx. programa MiB | 16.9 | 12.2 | 16.8 |
| por_id | CPU-s Postgres | 0.59 | 0.78 | 0.59 |
| por_id | transacciones | 20050 | 20033 | 20050 |
| con_posts | ops/s | 9373 | 8144 | 9010 |
| con_posts | CPU-s programa | 0.06 | 0.07 | 0.06 |
| con_posts | memoria máx. programa MiB | 18.0 | 11.8 | 17.9 |
| con_posts | CPU-s Postgres | 0.00 | 0.00 | 0.00 |
| con_posts | transacciones | 666 | 648 | 666 |
| actualizar | ops/s | 14421 | 14785 | 15457 |
| actualizar | CPU-s programa | 0.51 | 0.37 | 0.23 |
| actualizar | memoria máx. programa MiB | 16.6 | 11.9 | 16.5 |
| actualizar | CPU-s Postgres | 1.11 | 0.93 | 0.75 |
| actualizar | transacciones | 10034 | 10033 | 10050 |

> Terminó 2026-12-03 14:19. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
