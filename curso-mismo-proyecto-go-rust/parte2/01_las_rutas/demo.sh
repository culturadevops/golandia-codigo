source ../../comun.sh
construir
x 'sed -n "/dependencies/,\$p" rust/Cargo.toml'
x 'cd rust && cargo tree --prefix none -e normal | sort -u | wc -l'
arrancar
x 'cat /tmp/go.log /tmp/rs.log'
x 'curl -s localhost:8081/salud; curl -s localhost:8082/salud'
x 'curl -s -o /dev/null -w "%{http_code}\n" localhost:8081/no/existe'
x 'curl -s -o /dev/null -w "%{http_code}\n" localhost:8082/no/existe'
x 'curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8081/enlaces'
x 'curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8082/enlaces'
parar
