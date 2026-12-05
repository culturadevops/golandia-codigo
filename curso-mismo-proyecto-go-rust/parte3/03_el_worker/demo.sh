source ../../comun.sh
construir
rgo flushdb > /dev/null; rrs flushdb > /dev/null
arrancar
for u in https://go.dev https://www.rust-lang.org https://docs.rs https://pkg.go.dev; do
	curl -s localhost:8081/enlaces -d "{\"url\":\"$u\"}" > /dev/null
	curl -s localhost:8082/enlaces -d "{\"url\":\"$u\"}" > /dev/null
done
echo "# 4.000 visitas a cada servidor (1.000 por enlace), 20 a la vez, sin workers todavía"
for p in 8081 8082; do
	for c in ZRA12Rz CLYAKSq kydmnAV n8POYGC; do yes "localhost:$p/$c" | head -1000; done | xargs -P 20 -I{} curl -s -o /dev/null {}
done
x 'redis-cli -h gl-crg-redis -n 1 llen corto:visitas; redis-cli -h gl-crg-redis -n 2 llen corto:visitas'
echo "# arranco los dos workers"
workers
esperar_colas
x 'redis-cli -h gl-crg-redis -n 1 hgetall corto:conteo | paste - - | sort'
x 'redis-cli -h gl-crg-redis -n 2 hgetall corto:conteo | paste - - | sort'
x 'curl -s localhost:8081/enlaces/ZRA12Rz; curl -s localhost:8082/enlaces/ZRA12Rz'
parar
x 'cat /tmp/wgo.log; cat /tmp/wrs.log'
echo "# el límite de espera del crate redis: 500 ms por defecto, menos que el BRPOP de 1 s"
x 'REDIS_URL=$REDIS_RS CORTO_REDIS_ESPERA_MS=500 timeout 5 corto-rs worker; echo "[codigo de salida: $?]"'
