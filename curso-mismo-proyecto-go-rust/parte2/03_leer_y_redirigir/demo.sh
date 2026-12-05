source ../../comun.sh
construir
arrancar
for u in https://go.dev https://www.rust-lang.org https://pkg.go.dev https://docs.rs; do
	curl -s localhost:8081/enlaces -d "{\"url\":\"$u\"}" > /dev/null
	curl -s localhost:8082/enlaces -d "{\"url\":\"$u\"}" > /dev/null
done
x 'curl -s localhost:8081/enlaces | jq -c ".[]"'
x 'diff <(curl -s localhost:8081/enlaces) <(curl -s localhost:8082/enlaces) && echo iguales'
x 'curl -s localhost:8081/enlaces/ZRA12Rz; curl -s localhost:8082/enlaces/ZRA12Rz'
x 'curl -si localhost:8081/ZRA12Rz | grep -E "HTTP|Location|Content-Length"'
x 'curl -si localhost:8082/ZRA12Rz | grep -E "HTTP|location|content-length"'
x 'curl -s localhost:8081/ZRA12Rz'
x 'curl -s -w " %{http_code}\n" localhost:8081/NOEXIST; curl -s -w " %{http_code}\n" localhost:8082/NOEXIST'
parar
