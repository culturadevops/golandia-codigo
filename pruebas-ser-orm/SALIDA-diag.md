# ¿Qué le manda cada ORM a Postgres en «por_id»?

> 2026-12-03 14:25, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_orm.py`. Postgres 18, 2 CPU y 1 GiB, con pg_stat_statements; cada programa 2 CPU y 512 MiB. Ajenos: ninguno; CPU de Windows: 6 %.

- datos: 10.000 usuarios insertados con GORM (7.2 s)


## gorm

- por_id: **38642 consultas/s** · 5.18 s · CPU programa 3.75 s · CPU Postgres 10.55 s · hilos del programa 5 · comprobación 11500000 · errores 0
- mensajes que registra Postgres durante la fase (`log_min_duration_statement = 0`, /tmp/pglog/pg-192536.log):
```
total 36255
parse  16
bind  18111
execute  18110
statement:  18
--- 3 líneas de ejemplo:
2026-12-03 19:25:38.334 UTC [152] LOG:  duration: 0.007 ms  bind stmtcache_dabd8415dc548c06dfb68fcd18ba7f27b35913301bd65dd1: SELECT * FROM "usuarios" WHERE "usuarios"."id" = $1 ORDER BY "usuarios"."id" LIMIT $2
2026-12-03 19:25:38.334 UTC [146] LOG:  duration: 0.006 ms  execute stmtcache_dabd8415dc548c06dfb68fcd18ba7f27b35913301bd65dd1: SELECT * FROM "usuarios" WHERE "usuarios"."id" = $1 ORDER BY "usuarios"."id" LIMIT $2
2026-12-03 19:25:38.334 UTC [152] LOG:  duration: 0.004 ms  execute stmtcache_dabd8415dc548c06dfb68fcd18ba7f27b35913301bd65dd1: SELECT * FROM "usuarios" WHERE "usuarios"."id" = $1 ORDER BY "usuarios"."id" LIMIT $2
```
- pg_stat_statements (llamadas · tiempo de ejecución · consulta):
```
200000 · 1003.6 ms · SELECT * FROM "usuarios" WHERE "usuarios"."id" = $1 ORDER BY "usuarios"."id" LIMIT $2
2 · 0.0 ms · SELECT pg_reload_conf()
1 · 4.8 ms · ALTER SYSTEM SET log_min_duration_statement = $1
1 · 2.6 ms · ALTER SYSTEM RESET log_min_duration_statement
```

## seaorm

- por_id: **25519 consultas/s** · 7.84 s · CPU programa 6.80 s · CPU Postgres 15.83 s · hilos del programa 17 · comprobación 11500000 · errores 0
- mensajes que registra Postgres durante la fase (`log_min_duration_statement = 0`, /tmp/pglog/pg-192545.log):
```
total 36367
parse  16
bind  18176
execute  18174
statement:  1
--- 3 líneas de ejemplo:
2026-12-03 19:25:47.477 UTC [248] LOG:  duration: 0.004 ms  execute sqlx_s_1: SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
2026-12-03 19:25:47.477 UTC [242] LOG:  duration: 0.007 ms  execute sqlx_s_1: SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
2026-12-03 19:25:47.477 UTC [249] LOG:  duration: 0.005 ms  bind sqlx_s_1: SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
```
- pg_stat_statements (llamadas · tiempo de ejecución · consulta):
```
200000 · 871.4 ms · SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
2 · 0.0 ms · SELECT pg_reload_conf()
1 · 3.8 ms · ALTER SYSTEM RESET log_min_duration_statement
1 · 0.1 ms · SELECT pg_stat_statements_reset()
```

## seaorm-2-hilos

- por_id: **25867 consultas/s** · 7.73 s · CPU programa 6.71 s · CPU Postgres 15.59 s · hilos del programa 15 · comprobación 11500000 · errores 0
- mensajes que registra Postgres durante la fase (`log_min_duration_statement = 0`, /tmp/pglog/pg-192557.log):
```
total 36367
parse  16
bind  18176
execute  18174
statement:  1
--- 3 líneas de ejemplo:
2026-12-03 19:25:59.195 UTC [343] LOG:  duration: 0.006 ms  bind sqlx_s_1: SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
2026-12-03 19:25:59.195 UTC [335] LOG:  duration: 0.006 ms  bind sqlx_s_1: SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
2026-12-03 19:25:59.195 UTC [343] LOG:  duration: 0.004 ms  execute sqlx_s_1: SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
```
- pg_stat_statements (llamadas · tiempo de ejecución · consulta):
```
200000 · 859.1 ms · SELECT "usuarios"."id", "usuarios"."nombre", "usuarios"."email", "usuarios"."edad" FROM "usuarios" WHERE "usuarios"."id" = $1 LIMIT $2
2 · 0.0 ms · SELECT pg_reload_conf()
1 · 3.8 ms · ALTER SYSTEM RESET log_min_duration_statement
1 · 0.1 ms · SELECT pg_stat_statements_reset()
```

> Terminó 2026-12-03 14:26. Producir vivo al terminar: ninguno. CPU de Windows: 6 %.
