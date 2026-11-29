set -u
cp -r /t/explora/buffalo-tienda /tmp/tienda && cd /tmp/tienda
cat > database.yml <<'Y'
development:
  dialect: postgres
  database: tienda
  user: tienda
  password: tienda
  host: 127.0.0.1
  pool: 5
Y
go install github.com/gobuffalo/pop/v6/soda@v6.4.1 2>&1 | tail -3
soda migrate 2>&1 | tail -6
sed -i 's/q := tx.PaginateFromParams(c.Params())/q := tx.PaginateFromParams(c.Params()).Order("precio desc")/' actions/productos.go
cat cmd/app/main.go
time go build -o /tmp/app ./cmd/app
ls -l /tmp/app
(PORT=3000 ADDR=0.0.0.0 /tmp/app > /tmp/app.log 2>&1 &) ; sleep 3
curl -s -X POST localhost:3000/productos -d nombre=Teclado -d precio=450; echo
curl -s -X POST -H 'Content-Type: application/json' localhost:3000/productos -d '{"nombre":"Monitor","precio":3200}'; echo
curl -s localhost:3000/productos; echo
tail -5 /tmp/app.log
grep VmRSS /proc/$(pgrep -f /tmp/app)/status
