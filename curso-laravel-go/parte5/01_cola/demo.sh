#!/usr/bin/env bash
# Lección 5.1 · Colas: make:job, queue.Dispatch y el worker (queue:work), con la cola en PostgreSQL.
source /src/comun.sh
x 'laravel make:migration create_avisos_table'
MIG=$(cd "$APP" && ls database/migrations/*_create_avisos_table.go)
poner create_avisos_table.go "$MIG"
poner aviso.go models/aviso.go
x 'laravel make:job AvisarStockBajo'
poner avisar_stock_bajo.go jobs/avisar_stock_bajo.go
ver jobs/avisar_stock_bajo.go 12 24
x 'cat jobs/jobs.go'
poner vender.go handlers/productos/vender.go
ver handlers/productos/vender.go 59 64
x 'laravel migrate'
arrancar
export TOKEN=$(curl -s -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{"email":"test@example.com","password":"password"}' | jq -r .token)
echo '$ TOKEN=...   (como en la parte 4)'
x "curl -s -X POST localhost:8000/api/productos/4/vender -H \"Authorization: Bearer \$TOKEN\" -H 'Content-Type: application/json' -d '{\"cantidad\":5}' | jq -c '{sku, stock}'"
sql 'select id, queue, attempts from jobs'
echo '$ psql -Atc "select payload from jobs" | jq -c .'
psql -X "$DB_URL_CURSO" -Atc 'select payload from jobs' | jq -c .
x './app queue:work --stop-when-empty'
sql 'select id, producto_id, mensaje from avisos'
sql 'select count(*) as en_cola from jobs'
parar
