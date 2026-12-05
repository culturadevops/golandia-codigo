# GORM (Go) contra SeaORM (Rust) · corrida 6

> 2026-12-03 14:31, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_orm.py 6`. Postgres 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 1 %.

## 0 · Versiones

- GORM: go 1.25.14 · gorm.io/driver/postgres v1.6.3 · gorm.io/gorm v1.31.2 · github.com/jackc/pgx/v5 v5.10.0 // indirect
- SeaORM: sea-orm 2.0.4 · sea-query 1.0.2 · sqlx-core 0.9.1 · sqlx-postgres 0.9.1 · tokio 1.54.1
- gorm: `COMPILAR_MS · 3777 · go · version · go1.25.14 · linux/amd64` (al construir la imagen)
- seaorm: `COMPILAR_MS · 13792 · rustc · 1.100.1 · (20ddd0171 · 2026-11-25)` (al construir la imagen)
- líneas de código de main.go (sin vacías ni comentarios de línea): **167**
- líneas de código de main.rs (sin vacías ni comentarios de línea): **203**

## 1 · Compilar (contenedor con 2 CPU y 4 GiB; dependencias ya descargadas)

| ORM | en limpio, s | tras cambiar una línea de main, s | binario, bytes |
|---|---:|---:|---:|
| gorm | 9.8 | 0.3 | 17759811 |
| seaorm | 40.8 | 4.8 | 5874912 |

- Postgres: `PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5) on x86_64-pc-linux-`
- orden: seaorm → gorm → gorm-sin-tx, 3 vueltas cada uno (la variante sin transacción, al final)


## seaorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 5.965 | 1676 | 0.85 | 11.5 | 0.90 | 10005 | 0 | 0 | 4 |
| 1 | lote | 0.331 | 151182 | 0.06 | 23.9 | 0.21 | 53 | 0 | 0 | 4 |
| 1 | por_id | 5.170 | 38681 | 6.03 | 12.0 | 9.87 | 200033 | 11500000 | 0 | 14 |
| 1 | con_posts | 0.457 | 10952 | 0.81 | 12.0 | 0.65 | 10049 | 500000 | 0 | 16 |
| 1 | actualizar | 0.678 | 14757 | 0.38 | 11.9 | 0.93 | 10033 | 0 | 0 | 17 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 6.301 | 1587 | 0.88 | 11.6 | 0.99 | 10005 | 0 | 0 | 4 |
| 2 | lote | 0.306 | 163353 | 0.06 | 23.9 | 0.21 | 53 | 0 | 0 | 4 |
| 2 | por_id | 5.077 | 39390 | 5.73 | 12.5 | 9.91 | 200041 | 11500000 | 0 | 17 |
| 2 | con_posts | 0.456 | 10972 | 0.80 | 12.2 | 0.54 | 10049 | 500000 | 0 | 18 |
| 2 | actualizar | 0.705 | 14185 | 0.38 | 11.8 | 0.93 | 10033 | 0 | 0 | 17 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 6.475 | 1544 | 0.92 | 12.2 | 0.98 | 10007 | 0 | 0 | 4 |
| 3 | lote | 0.298 | 167966 | 0.06 | 24.1 | 0.21 | 53 | 0 | 0 | 4 |
| 3 | por_id | 5.005 | 39961 | 5.77 | 11.4 | 9.81 | 200033 | 11500000 | 0 | 16 |
| 3 | con_posts | 0.452 | 11071 | 0.80 | 11.9 | 0.70 | 10049 | 500000 | 0 | 16 |
| 3 | actualizar | 0.665 | 15028 | 0.37 | 12.5 | 0.92 | 10033 | 0 | 0 | 17 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## gorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 6.607 | 1514 | 1.16 | 15.8 | 0.96 | 10004 | 0 | 0 | 4 |
| 1 | lote | 0.271 | 184638 | 0.08 | 42.9 | 0.17 | 5 | 0 | 0 | 5 |
| 1 | por_id | 2.344 | 85324 | 2.74 | 16.9 | 4.77 | 200050 | 11500000 | 0 | 5 |
| 1 | con_posts | 0.383 | 13063 | 0.73 | 17.9 | 0.46 | 10066 | 500000 | 0 | 4 |
| 1 | actualizar | 0.675 | 14815 | 0.50 | 16.1 | 1.09 | 10034 | 0 | 0 | 5 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 6.832 | 1464 | 1.14 | 15.8 | 1.08 | 10004 | 0 | 0 | 4 |
| 2 | lote | 0.270 | 184984 | 0.09 | 44.5 | 0.21 | 5 | 0 | 0 | 4 |
| 2 | por_id | 2.355 | 84937 | 2.73 | 17.6 | 4.77 | 200050 | 11500000 | 0 | 5 |
| 2 | con_posts | 0.383 | 13063 | 0.74 | 18.9 | 0.50 | 10066 | 500000 | 0 | 4 |
| 2 | actualizar | 0.668 | 14959 | 0.50 | 16.6 | 1.08 | 10034 | 0 | 0 | 5 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 6.882 | 1453 | 1.12 | 15.7 | 1.03 | 10017 | 0 | 0 | 4 |
| 3 | lote | 0.266 | 187686 | 0.08 | 42.7 | 0.21 | 5 | 0 | 0 | 5 |
| 3 | por_id | 2.497 | 80097 | 2.86 | 17.2 | 4.81 | 200050 | 11500000 | 0 | 5 |
| 3 | con_posts | 0.381 | 13137 | 0.73 | 18.3 | 0.49 | 10066 | 500000 | 0 | 4 |
| 3 | actualizar | 0.728 | 13735 | 0.51 | 16.6 | 1.08 | 10034 | 0 | 0 | 5 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## gorm-sin-tx

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 5.514 | 1813 | 0.55 | 15.7 | 0.68 | 10005 | 0 | 0 | 4 |
| 1 | lote | 0.325 | 153744 | 0.08 | 45.1 | 0.21 | 55 | 0 | 0 | 4 |
| 1 | por_id | 2.494 | 80196 | 2.87 | 17.0 | 4.81 | 200050 | 11500000 | 0 | 5 |
| 1 | con_posts | 0.383 | 13053 | 0.73 | 18.5 | 0.50 | 10066 | 500000 | 0 | 4 |
| 1 | actualizar | 0.667 | 14995 | 0.23 | 16.6 | 0.74 | 10050 | 0 | 0 | 4 |
| 1 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 2 | insertar | 5.782 | 1729 | 0.52 | 15.4 | 0.67 | 10005 | 0 | 0 | 4 |
| 2 | lote | 0.310 | 161547 | 0.08 | 43.5 | 0.22 | 55 | 0 | 0 | 5 |
| 2 | por_id | 2.382 | 83962 | 2.78 | 17.5 | 4.79 | 200050 | 11500000 | 0 | 4 |
| 2 | con_posts | 0.384 | 13022 | 0.74 | 18.7 | 0.49 | 10066 | 500000 | 0 | 4 |
| 2 | actualizar | 0.656 | 15242 | 0.23 | 16.8 | 0.75 | 10050 | 0 | 0 | 4 |
| 2 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 
| 3 | insertar | 5.278 | 1895 | 0.49 | 16.1 | 0.61 | 10005 | 0 | 0 | 4 |
| 3 | lote | 0.310 | 161098 | 0.08 | 44.9 | 0.21 | 55 | 0 | 0 | 4 |
| 3 | por_id | 2.410 | 82981 | 2.79 | 17.1 | 4.76 | 200050 | 11500000 | 0 | 4 |
| 3 | con_posts | 0.379 | 13205 | 0.73 | 18.6 | 0.50 | 10066 | 500000 | 0 | 4 |
| 3 | actualizar | 0.685 | 14607 | 0.23 | 16.4 | 0.76 | 10050 | 0 | 0 | 4 |
| 3 | **huella** | 10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151 |||||||| 

## Resumen (mediana de 3 vueltas)

✅ Mismo estado: tras cada vuelta, con los tres, `10000 usuarios · 585000 suma de edades · 50000 posts · md5 207c3e7459f30151`; por_id suma 11500000 edades y con_posts cuenta 500000 posts en los tres.

| fase | medida | GORM | SeaORM | GORM sin transacción |
|---|---|---:|---:|---:|
| insertar | ops/s | 1464 | 1587 | 1813 |
| insertar | CPU-s programa | 1.14 | 0.88 | 0.52 |
| insertar | memoria máx. programa MiB | 15.8 | 11.6 | 15.7 |
| insertar | CPU-s Postgres | 1.03 | 0.98 | 0.67 |
| insertar | transacciones | 10004 | 10005 | 10005 |
| lote | ops/s | 184984 | 163353 | 161098 |
| lote | CPU-s programa | 0.08 | 0.06 | 0.08 |
| lote | memoria máx. programa MiB | 42.9 | 23.9 | 44.9 |
| lote | CPU-s Postgres | 0.21 | 0.21 | 0.21 |
| lote | transacciones | 5 | 53 | 55 |
| por_id | ops/s | 84937 | 39390 | 82981 |
| por_id | CPU-s programa | 2.74 | 5.77 | 2.79 |
| por_id | memoria máx. programa MiB | 17.2 | 12.0 | 17.1 |
| por_id | CPU-s Postgres | 4.77 | 9.87 | 4.79 |
| por_id | transacciones | 200050 | 200033 | 200050 |
| con_posts | ops/s | 13063 | 10972 | 13053 |
| con_posts | CPU-s programa | 0.73 | 0.80 | 0.73 |
| con_posts | memoria máx. programa MiB | 18.3 | 12.0 | 18.6 |
| con_posts | CPU-s Postgres | 0.49 | 0.65 | 0.50 |
| con_posts | transacciones | 10066 | 10049 | 10066 |
| actualizar | ops/s | 14815 | 14757 | 14995 |
| actualizar | CPU-s programa | 0.50 | 0.38 | 0.23 |
| actualizar | memoria máx. programa MiB | 16.6 | 11.9 | 16.6 |
| actualizar | CPU-s Postgres | 1.08 | 0.93 | 0.75 |
| actualizar | transacciones | 10034 | 10033 | 10050 |

> Terminó 2026-12-03 14:34. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
