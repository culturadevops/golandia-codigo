source ../../comun.sh
construir
arrancar
x 'kill -TERM $(cat /tmp/go.pid) $(cat /tmp/rs.pid); sleep 1; cat /tmp/go.log; echo ---; cat /tmp/rs.log'
x 'curl -s -o /dev/null -w "%{http_code}\n" localhost:8081/salud; curl -s -o /dev/null -w "%{http_code}\n" localhost:8082/salud'
rm -f /tmp/go.pid /tmp/rs.pid
