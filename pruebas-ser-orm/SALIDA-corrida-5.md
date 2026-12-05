# GORM (Go) contra SeaORM (Rust) · corrida 5

> 2026-12-03 14:20, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_orm.py 5`. Postgres 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 1 %.

## 0 · Versiones

- GORM: go 1.25.14 · gorm.io/driver/postgres v1.6.3 · gorm.io/gorm v1.31.2 · github.com/jackc/pgx/v5 v5.10.0 // indirect
- SeaORM: sea-orm 2.0.4 · sea-query 1.0.2 · sqlx-core 0.9.1 · sqlx-postgres 0.9.1 · tokio 1.54.1
- gorm: `COMPILAR_MS · 3777 · go · version · go1.25.14 · linux/amd64` (al construir la imagen)
- seaorm: `COMPILAR_MS · 13823 · rustc · 1.100.1 · (20ddd0171 · 2026-11-25)` (al construir la imagen)
- líneas de código de main.go (sin vacías ni comentarios de línea): **167**
- líneas de código de main.rs (sin vacías ni comentarios de línea): **195**

## 1 · Compilar (contenedor con 2 CPU y 4 GiB; dependencias ya descargadas)

| ORM | en limpio, s | tras cambiar una línea de main, s | binario, bytes |
|---|---:|---:|---:|
| gorm | 9.8 | 0.3 | 17759811 |
| seaorm | 40.7 | 4.9 | 5872400 |

- Postgres: `PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5) on x86_64-pc-linux-`
- orden: gorm → seaorm → gorm-sin-tx, 3 vueltas cada uno (la variante sin transacción, al final)


## gorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 6.740 | 1484 | 1.14 | 16.4 | 1.09 | 10004 | 0 | 0 | 4 |
| 1 | lote | 0.285 | 175322 | 0.08 | 44.9 | 0.22 | 5 | 0 | 0 | 5 |
| 1 | por_id | 2.373 | 84295 | 2.80 | 17.6 | 4.80 | 200050 | 11500000 | 0 | 4 |
| 1 | con_posts | 0.388 | 12896 | 0.74 | 18.4 | 0.48 | 10066 | 500000 | 0 | 4 |
| 1 | actualizar | 0.666 | 15011 | 0.51 | 16.6 | 1.10 | 10034 | 0 | 0 | 5 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 6.511 | 1536 | 1.16 | 15.8 | 1.03 | 10004 | 0 | 0 | 5 |
| 2 | lote | 0.272 | 183538 | 0.08 | 43.9 | 0.21 | 5 | 0 | 0 | 4 |
| 2 | por_id | 2.445 | 81800 | 2.78 | 17.3 | 4.75 | 200058 | 11500000 | 0 | 4 |
| 2 | con_posts | 0.380 | 13166 | 0.73 | 18.2 | 0.42 | 10066 | 500000 | 0 | 4 |
| 2 | actualizar | 0.699 | 14313 | 0.50 | 16.2 | 1.08 | 10034 | 0 | 0 | 5 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 7.034 | 1422 | 1.19 | 15.3 | 1.08 | 10004 | 0 | 0 | 4 |
| 3 | lote | 0.271 | 184764 | 0.08 | 43.4 | 0.21 | 5 | 0 | 0 | 4 |
| 3 | por_id | 2.444 | 81835 | 2.81 | 17.4 | 4.79 | 200050 | 11500000 | 0 | 4 |
| 3 | con_posts | 0.386 | 12963 | 0.74 | 18.3 | 0.50 | 10066 | 500000 | 0 | 4 |
| 3 | actualizar | 0.651 | 15365 | 0.50 | 16.3 | 1.08 | 10034 | 0 | 0 | 5 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## seaorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 6.362 | 1572 | 0.84 | 11.7 | 0.95 | 10005 | 0 | 0 | 4 |
| 1 | lote | 0.317 | 157743 | 0.06 | 24.4 | 0.22 | 55 | 0 | 0 | 4 |
| 1 | por_id | 5.074 | 39419 | 5.97 | 12.6 | 9.89 | 200033 | 11500000 | 0 | 17 |
| 1 | con_posts | 0.459 | 10893 | 0.81 | 12.2 | 0.65 | 10049 | 500000 | 0 | 18 |
| 1 | actualizar | 0.660 | 15161 | 0.37 | 12.5 | 0.93 | 10033 | 0 | 0 | 18 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 6.368 | 1570 | 0.92 | 12.1 | 1.01 | 10005 | 0 | 0 | 4 |
| 2 | lote | 0.307 | 162919 | 0.06 | 24.2 | 0.21 | 53 | 0 | 0 | 4 |
| 2 | por_id | 5.136 | 38941 | 5.88 | 12.0 | 9.81 | 200033 | 11500000 | 0 | 18 |
| 2 | con_posts | 0.455 | 10988 | 0.80 | 12.2 | 0.65 | 10049 | 500000 | 0 | 18 |
| 2 | actualizar | 0.727 | 13748 | 0.39 | 12.5 | 0.95 | 10033 | 0 | 0 | 18 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 6.458 | 1548 | 0.86 | 11.9 | 0.96 | 10018 | 0 | 0 | 4 |
| 3 | lote | 0.330 | 151650 | 0.06 | 24.5 | 0.21 | 55 | 0 | 0 | 4 |
| 3 | por_id | 5.157 | 38785 | 5.98 | 12.2 | 9.90 | 200033 | 11500000 | 0 | 18 |
| 3 | con_posts | 0.455 | 10992 | 0.80 | 12.0 | 0.62 | 10049 | 500000 | 0 | 16 |
| 3 | actualizar | 0.708 | 14126 | 0.38 | 12.4 | 0.94 | 10033 | 0 | 0 | 18 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## gorm-sin-tx

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 5.455 | 1833 | 0.50 | 15.6 | 0.70 | 10005 | 0 | 0 | 4 |
| 1 | lote | 0.313 | 159552 | 0.08 | 43.0 | 0.22 | 55 | 0 | 0 | 4 |
| 1 | por_id | 2.338 | 85534 | 2.72 | 17.4 | 4.82 | 200050 | 11500000 | 0 | 5 |
| 1 | con_posts | 0.386 | 12952 | 0.74 | 18.7 | 0.49 | 10066 | 500000 | 0 | 4 |
| 1 | actualizar | 0.676 | 14796 | 0.23 | 16.0 | 0.75 | 10050 | 0 | 0 | 4 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 5.766 | 1734 | 0.54 | 15.8 | 0.71 | 10005 | 0 | 0 | 4 |
| 2 | lote | 0.313 | 159882 | 0.08 | 43.0 | 0.22 | 55 | 0 | 0 | 5 |
| 2 | por_id | 2.352 | 85044 | 2.74 | 17.4 | 4.76 | 200050 | 11500000 | 0 | 5 |
| 2 | con_posts | 0.384 | 13030 | 0.74 | 18.7 | 0.51 | 10066 | 500000 | 0 | 4 |
| 2 | actualizar | 0.730 | 13703 | 0.24 | 16.6 | 0.75 | 10050 | 0 | 0 | 4 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 5.568 | 1796 | 0.54 | 15.8 | 0.71 | 10005 | 0 | 0 | 5 |
| 3 | lote | 0.307 | 162860 | 0.08 | 43.0 | 0.21 | 55 | 0 | 0 | 4 |
| 3 | por_id | 2.337 | 85569 | 2.71 | 17.4 | 4.78 | 200050 | 11500000 | 0 | 4 |
| 3 | con_posts | 0.388 | 12895 | 0.74 | 18.7 | 0.50 | 10066 | 500000 | 0 | 4 |
| 3 | actualizar | 0.670 | 14916 | 0.23 | 16.9 | 0.76 | 10050 | 0 | 0 | 4 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## Resumen (mediana de 3 vueltas)

✅ Mismo estado: tras cada vuelta, con los tres, `10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151`; por_id suma 11500000 edades y con_posts cuenta 500000 posts en los tres.

| fase | medida | GORM | SeaORM | GORM sin transacción |
|---|---|---:|---:|---:|
| insertar | ops/s | 1484 | 1570 | 1796 |
| insertar | CPU-s programa | 1.16 | 0.86 | 0.54 |
| insertar | memoria máx. programa MiB | 15.8 | 11.9 | 15.8 |
| insertar | CPU-s Postgres | 1.08 | 0.96 | 0.71 |
| insertar | transacciones | 10004 | 10005 | 10005 |
| lote | ops/s | 183538 | 157743 | 159882 |
| lote | CPU-s programa | 0.08 | 0.06 | 0.08 |
| lote | memoria máx. programa MiB | 43.9 | 24.4 | 43.0 |
| lote | CPU-s Postgres | 0.21 | 0.21 | 0.22 |
| lote | transacciones | 5 | 55 | 55 |
| por_id | ops/s | 81835 | 38941 | 85534 |
| por_id | CPU-s programa | 2.80 | 5.97 | 2.72 |
| por_id | memoria máx. programa MiB | 17.4 | 12.2 | 17.4 |
| por_id | CPU-s Postgres | 4.79 | 9.89 | 4.78 |
| por_id | transacciones | 200050 | 200033 | 200050 |
| con_posts | ops/s | 12963 | 10988 | 12952 |
| con_posts | CPU-s programa | 0.74 | 0.80 | 0.74 |
| con_posts | memoria máx. programa MiB | 18.3 | 12.2 | 18.7 |
| con_posts | CPU-s Postgres | 0.48 | 0.65 | 0.50 |
| con_posts | transacciones | 10066 | 10049 | 10066 |
| actualizar | ops/s | 15011 | 14126 | 14796 |
| actualizar | CPU-s programa | 0.50 | 0.38 | 0.23 |
| actualizar | memoria máx. programa MiB | 16.3 | 12.5 | 16.6 |
| actualizar | CPU-s Postgres | 1.08 | 0.94 | 0.75 |
| actualizar | transacciones | 10034 | 10033 | 10050 |

> Terminó 2026-12-03 14:24. Producir vivo al terminar: ninguno. CPU de Windows: 7 %.
