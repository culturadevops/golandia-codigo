# GORM (Go) contra SeaORM (Rust) · corrida 1

> 2026-12-03 14:12, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_orm.py 1`. Postgres 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 4 %.

## 0 · Versiones

- GORM: go 1.25.14 · gorm.io/driver/postgres v1.6.3 · gorm.io/gorm v1.31.2 · github.com/jackc/pgx/v5 v5.10.0 // indirect
- SeaORM: sea-orm 2.0.4 · sea-query 1.0.2 · sqlx-core 0.9.1 · sqlx-postgres 0.9.1 · tokio 1.54.1
- gorm: `COMPILAR_MS · 4578 · go · version · go1.25.14 · linux/amd64` (al construir la imagen)
- seaorm: `COMPILAR_MS · 16931 · rustc · 1.100.1 · (20ddd0171 · 2026-11-25)` (al construir la imagen)
- líneas de código de main.go (sin vacías ni comentarios de línea): **158**
- líneas de código de main.rs (sin vacías ni comentarios de línea): **189**

## 1 · Compilar (contenedor con 2 CPU y 4 GiB; dependencias ya descargadas)

| ORM | en limpio, s | tras tocar main, s | binario, bytes |
|---|---:|---:|---:|
| gorm | 10.0 | 0.0 | 17759726 |
| seaorm | 40.6 | 4.8 | 5879528 |

- Postgres: `PostgreSQL 18.7 (Debian 18.7-1.pgdg13+5) on x86_64-pc-linux-`
- orden: gorm → seaorm → gorm-sin-tx, 3 vueltas cada uno (la variante sin transacción, al final)


## gorm

| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | insertar | 6.663 | 1501 | 1.18 | 15.8 | 1.05 | 10004 | 0 | 0 |
