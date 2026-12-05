# ¿Cuántos paquetes cuesta cada búsqueda por id?

> 2026-12-03 14:26, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_orm_red.py`. Postgres 18 de fábrica, 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 0 %.

| vuelta | ORM | consultas/s | CPU-s programa | CPU-s Postgres | paquetes a Postgres | paquetes de Postgres | paquetes por consulta (ida + vuelta) | bytes por consulta (ida + vuelta) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | gorm | 83274 | 2.84 | 4.85 | 200165 | 200386 | 2.00 | 349 |
| 1 | seaorm | 40442 | 5.65 | 9.84 | 600133 | 600782 | 6.00 | 589 |
| 2 | gorm | 85333 | 2.72 | 4.81 | 200165 | 200502 | 2.00 | 349 |
| 2 | seaorm | 40706 | 5.66 | 9.81 | 600133 | 600490 | 6.00 | 589 |
| 3 | gorm | 82958 | 2.77 | 4.74 | 200165 | 200446 | 2.00 | 349 |
| 3 | seaorm | 39014 | 6.02 | 9.82 | 600133 | 600390 | 6.00 | 589 |

(Los paquetes incluyen la conexión inicial de cada programa: 16 conexiones, despreciable frente a 200.000 consultas.)

> Terminó 2026-12-03 14:27. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
