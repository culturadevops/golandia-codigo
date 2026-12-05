source ../../comun.sh
construir
arrancar
for p in 8081 8082; do
	echo "# puerto $p"
	x "curl -si localhost:$p/enlaces -d '{\"url\":\"https://go.dev\"}' | grep -E 'HTTP|Location|^\{'"
	x "curl -s -w ' %{http_code}\n' localhost:$p/enlaces -d '{\"url\":\"https://go.dev\"}'"
	x "curl -s -w ' %{http_code}\n' localhost:$p/enlaces -d '{\"url\":\"ftp://go.dev\"}'"
	x "curl -s -w ' %{http_code}\n' localhost:$p/enlaces -d '{\"url\":'"
	x "curl -s -w ' %{http_code}\n' localhost:$p/enlaces -d \"{\\\"url\\\":\\\"https://x.com/\$(head -c 5000 /dev/zero | tr '\\0' a)\\\"}\""
done
echo "# las respuestas, comparadas"
x "diff <(curl -s localhost:8081/enlaces -d '{\"url\":\"https://docs.rs\"}') <(curl -s localhost:8082/enlaces -d '{\"url\":\"https://docs.rs\"}') && echo iguales"
parar
