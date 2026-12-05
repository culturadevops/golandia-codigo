source ../../comun.sh
construir
rgo flushdb > /dev/null; rrs flushdb > /dev/null
arrancar
curl -s localhost:8081/enlaces -d '{"url":"https://go.dev"}' > /dev/null
curl -s localhost:8082/enlaces -d '{"url":"https://go.dev"}' > /dev/null
x 'for i in 1 2 3; do curl -s -o /dev/null -w "%{http_code} " localhost:8081/ZRA12Rz; done; echo'
x 'for i in 1 2 3; do curl -s -o /dev/null -w "%{http_code} " localhost:8082/ZRA12Rz; done; echo'
x 'redis-cli -h gl-crg-redis -n 1 lrange corto:visitas 0 -1'
x 'redis-cli -h gl-crg-redis -n 2 lrange corto:visitas 0 -1'
x 'curl -s localhost:8081/enlaces/ZRA12Rz; curl -s localhost:8082/enlaces/ZRA12Rz'
parar
