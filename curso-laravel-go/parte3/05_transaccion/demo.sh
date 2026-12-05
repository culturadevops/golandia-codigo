#!/usr/bin/env bash
# Lección 3.5 · Transacciones: db.Transaction + model.Decrement; si algo falla, no se descuenta nada.
source /src/comun.sh
poner vender.go handlers/productos/vender.go
poner api.go routes/api.go
ver handlers/productos/vender.go 21 47
ver routes/api.go 21 21
arrancar
x "curl -s -X POST localhost:8000/api/productos/2/vender -H 'Content-Type: application/json' -d '{\"cantidad\":2}' | jq -c '{sku, stock}'"
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos/2/vender -H 'Content-Type: application/json' -d '{\"cantidad\":5}'"
sql "select sku, stock from productos where id = 2"
parar
