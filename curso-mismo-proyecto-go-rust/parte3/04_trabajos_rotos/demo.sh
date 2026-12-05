source ../../comun.sh
construir
rgo flushdb > /dev/null; rrs flushdb > /dev/null
x 'for n in 1 2; do redis-cli -h gl-crg-redis -n $n lpush corto:visitas "{\"codigo\":\"ZRA12Rz\"}" "no es json" "{\"codigo\":\"\"}" "{\"codigo\":\"ZRA12Rz\"}" > /dev/null; done; echo 4 trabajos en cada cola'
workers
esperar_colas
parar
x 'cat /tmp/wgo.log; cat /tmp/wrs.log'
x 'redis-cli -h gl-crg-redis -n 1 lrange corto:fallidas 0 -1'
x 'redis-cli -h gl-crg-redis -n 2 lrange corto:fallidas 0 -1'
x 'redis-cli -h gl-crg-redis -n 1 hget corto:conteo ZRA12Rz; redis-cli -h gl-crg-redis -n 2 hget corto:conteo ZRA12Rz'
