# GORM (Go) contra SeaORM (Rust) · corrida 2

> 2026-12-03 14:14, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_orm.py 2`. Postgres 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 5 %.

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
| gorm | 9.8 | 0.0 | 17759726 |
