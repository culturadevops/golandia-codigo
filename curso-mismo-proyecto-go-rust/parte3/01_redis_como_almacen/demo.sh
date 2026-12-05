source ../../comun.sh
construir
rgo flushdb > /dev/null; rrs flushdb > /dev/null
x 'cd go && grep -A3 "^require" go.mod | head -3; go list -m all | wc -l'
x 'cd rust && grep redis Cargo.toml; cargo tree --prefix none -e normal | sort -u | wc -l'
arrancar
for u in https://go.dev https://www.rust-lang.org https://docs.rs; do
	curl -s localhost:8081/enlaces -d "{\"url\":\"$u\"}" > /dev/null
	curl -s localhost:8082/enlaces -d "{\"url\":\"$u\"}" > /dev/null
done
x 'redis-cli -h gl-crg-redis -n 1 hgetall corto:enlaces'
x 'diff <(rgo hgetall corto:enlaces | paste - - | sort) <(rrs hgetall corto:enlaces | paste - - | sort) && echo iguales'
echo "# el servidor se reinicia y los enlaces siguen ahí"
parar; arrancar
x 'curl -s localhost:8081/enlaces | jq length; curl -s localhost:8082/enlaces | jq length'
echo "# y si Redis no está"
parar
x 'REDIS_URL=redis://no-existe:6379 CORTO_PUERTO=8083 corto-go servir; echo "[codigo de salida: $?]"'
x 'REDIS_URL=redis://no-existe:6379 CORTO_PUERTO=8084 corto-rs servir; echo "[codigo de salida: $?]"'
