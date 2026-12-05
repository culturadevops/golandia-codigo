source ../../comun.sh
construir
arrancar
echo "# 2.000 POST a la vez (50 en paralelo), con 1.000 URLs distintas, a cada servidor"
seq 1 2000 | awk '{print "https://ejemplo.com/" ($1 % 1000)}' > /tmp/urls.txt
for p in 8081 8082; do
	x "cat /tmp/urls.txt | xargs -P 50 -I{} curl -s -o /dev/null -w '%{http_code}\n' localhost:$p/enlaces -d '{\"url\":\"{}\"}' | sort | uniq -c"
	x "curl -s localhost:$p/enlaces | jq length"
done
x 'diff <(curl -s localhost:8081/enlaces) <(curl -s localhost:8082/enlaces) && echo iguales'
parar
