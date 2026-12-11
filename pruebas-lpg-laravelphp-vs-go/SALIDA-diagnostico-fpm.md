# SALIDA — la trampa de PHP-FPM sin conexiones persistentes (golandia 1090), 2026-12-09 08:08

> Candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_lpg_fpm.py`. Imagen gl-lpg-fpm:1, --cpuset-cpus 0-1 --memory 1g; Postgres 18.7 en CPU 8-11 (base tienda_fpm, 10.000 productos); cliente en CPU 4-7, 32 a la vez.


## a) configuración por defecto: una conexión nueva por petición (DB_PERSISTENT=false)

```
$ docker exec gl-lpg-fpm php artisan tinker --execute 'echo var_export(config("database.connections.pgsql.options"), true);'
{"12":false}   # 12 = PDO::ATTR_PERSISTENT
$ carga -url http://gl-lpg-fpm:8000/api/hola -n 20000 -c 32
RES {"bytes_resp":16,"errores":0,"ops":20000,"ops_s":1245.3703453150756,"p50_us":22356,"p99_us":54230,"primer_error":"\u003cnil\u003e","s":16.059479877}
$ carga -url http://gl-lpg-fpm:8000/api/productos/{id} -ids 10000 -n 30000 -c 32
RES {"bytes_resp":167.7788,"errores":0,"ops":30000,"ops_s":346.9736134716324,"p50_us":88575,"p99_us":149710,"primer_error":"\u003cnil\u003e","s":86.461906137}
$ carga -url http://gl-lpg-fpm:8000/api/productos/{id} -ids 10000 -n 30000 -c 32
RES {"bytes_resp":167.7788,"errores":0,"ops":30000,"ops_s":378.497233433789,"p50_us":83226,"p99_us":122190,"primer_error":"\u003cnil\u003e","s":79.260817121}
$ docker logs gl-lpg-fpm 2>&1 | grep -o "SQLSTATE.*address" | sort | uniq -c
(ninguno)
$ docker exec gl-lpg-pg psql -U app -Atc "select count(*) from pg_stat_activity where datname='tienda_fpm'"
1
```

## b) conexiones persistentes de PDO (DB_PERSISTENT=true, la imagen tal cual)

```
$ docker exec gl-lpg-fpm php artisan tinker --execute 'echo var_export(config("database.connections.pgsql.options"), true);'
{"12":true}   # 12 = PDO::ATTR_PERSISTENT
$ carga -url http://gl-lpg-fpm:8000/api/hola -n 20000 -c 32
RES {"bytes_resp":16,"errores":0,"ops":20000,"ops_s":1483.5968422133767,"p50_us":19965,"p99_us":39526,"primer_error":"\u003cnil\u003e","s":13.48075126}
$ carga -url http://gl-lpg-fpm:8000/api/productos/{id} -ids 10000 -n 30000 -c 32
RES {"bytes_resp":167.7788,"errores":0,"ops":30000,"ops_s":944.4924387035339,"p50_us":32415,"p99_us":59050,"primer_error":"\u003cnil\u003e","s":31.763091763}
$ carga -url http://gl-lpg-fpm:8000/api/productos/{id} -ids 10000 -n 30000 -c 32
RES {"bytes_resp":167.7788,"errores":0,"ops":30000,"ops_s":1028.8949165079541,"p50_us":29987,"p99_us":56712,"primer_error":"\u003cnil\u003e","s":29.157496571}
$ docker logs gl-lpg-fpm 2>&1 | grep -o "SQLSTATE.*address" | sort | uniq -c
(ninguno)
$ docker exec gl-lpg-pg psql -U app -Atc "select count(*) from pg_stat_activity where datname='tienda_fpm'"
17
```

> Terminó 2026-12-09 08:13.
