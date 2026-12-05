# ¿Cuántos paquetes cuesta cada búsqueda por id?

> 2026-12-03 14:28, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_orm_red.py`. Postgres 18 de fábrica, 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 1 %.

| vuelta | ORM | consultas/s | CPU-s programa | CPU-s Postgres | paquetes a Postgres | paquetes de Postgres | paquetes por consulta (ida + vuelta) | bytes por consulta (ida + vuelta) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | gorm | 85181 | 2.74 | 4.75 | 200165 | 200180 | 2.00 | 349 |
| 1 | seaorm | 40176 | 5.75 | 9.89 | 600133 | 600232 | 6.00 | 589 |
| 1 | seaorm-sin-ping | 53952 | 4.09 | 7.58 | 400148 | 400827 | 4.00 | 446 |
| 1 | seaorm-ping-si-inactiva | 54347 | 4.09 | 6.87 | 400148 | 400855 | 4.01 | 446 |
| 2 | gorm | 85430 | 2.71 | 4.78 | 200165 | 200220 | 2.00 | 349 |
| 2 | seaorm | 40525 | 5.65 | 9.92 | 600133 | 600214 | 6.00 | 589 |
| 2 | seaorm-sin-ping | 51379 | 4.31 | 7.86 | 400148 | 400563 | 4.00 | 446 |
| 2 | seaorm-ping-si-inactiva | 53919 | 4.07 | 7.49 | 400148 | 400813 | 4.00 | 446 |
| 3 | gorm | 85697 | 2.72 | 4.74 | 200165 | 200176 | 2.00 | 349 |
| 3 | seaorm | 39745 | 5.77 | 9.84 | 600133 | 600224 | 6.00 | 589 |
| 3 | seaorm-sin-ping | 54077 | 4.11 | 7.60 | 400148 | 400867 | 4.01 | 446 |
| 3 | seaorm-ping-si-inactiva | 54587 | 4.06 | 7.49 | 400148 | 400873 | 4.01 | 446 |

(Los paquetes incluyen la conexión inicial de cada programa: 16 conexiones, despreciable frente a 200.000 consultas.)

> Terminó 2026-12-03 14:29. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
