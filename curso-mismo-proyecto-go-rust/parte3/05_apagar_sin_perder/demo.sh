source ../../comun.sh
construir
rgo flushdb > /dev/null; rrs flushdb > /dev/null
echo "# 200.000 visitas en cada cola, cargadas directo en Redis"
for n in 1 2; do
	yes "LPUSH corto:visitas '{\"codigo\":\"ZRA12Rz\"}'" | head -200000 | redis-cli -h gl-crg-redis -n $n > /dev/null
done
x 'redis-cli -h gl-crg-redis -n 1 llen corto:visitas; redis-cli -h gl-crg-redis -n 2 llen corto:visitas'
echo "# arranco los workers y les mando SIGTERM a los 2 segundos"
workers
sleep 2
x 'kill -TERM $(cat /tmp/wgo.pid) $(cat /tmp/wrs.pid); sleep 1.5; cat /tmp/wgo.log; cat /tmp/wrs.log'
echo "# lo que queda en la cola, más lo contado, tiene que dar 200.000 en cada uno"
for n in 1 2; do
	x "echo \$(( \$(redis-cli -h gl-crg-redis -n $n llen corto:visitas) + \$(redis-cli -h gl-crg-redis -n $n hget corto:conteo ZRA12Rz) ))"
done
echo "# vuelvo a arrancarlos: terminan lo que quedó"
workers
esperar_colas
parar
x 'redis-cli -h gl-crg-redis -n 1 hget corto:conteo ZRA12Rz; redis-cli -h gl-crg-redis -n 2 hget corto:conteo ZRA12Rz'
