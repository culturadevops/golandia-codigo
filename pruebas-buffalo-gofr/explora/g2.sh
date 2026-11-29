set -u
cp -r /t/gofr-app /tmp/tienda && cd /tmp/tienda
docker_note=1
go get gofr.dev@v1.63.1 2>&1 | tail -2; go mod tidy 2>&1 | tail -2
go list -m all | wc -l
go clean -cache; time go build -o /tmp/app .
ls -l /tmp/app
(cd /tmp/tienda && /tmp/app > /tmp/app.log 2>&1 &) ; sleep 4
curl -s -X POST localhost:3000/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado","precio":450}'; echo
curl -s -X POST localhost:3000/productos -d nombre=Mouse -d precio=180; echo
curl -s localhost:3000/productos; echo
head -30 /tmp/app.log
grep VmRSS /proc/$(pgrep -f /tmp/app)/status
