#!/usr/bin/env bash
# Lección 3.4 · Consultas: WhereLike, WhereLe, OrderBy y Paginate con r.Page.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
poner consultas.go handlers/productos/consultas.go
ver handlers/productos/consultas.go 24 42
arrancar
x 'curl -s localhost:8000/api/productos | jq -c "{total, current_page, last_page, per_page, data: [.data[].sku]}"'
x 'curl -s "localhost:8000/api/productos?page=3" | jq -c "{current_page, data: [.data[].sku]}"'
x 'curl -s "localhost:8000/api/productos?q=MO" | jq -c "{total, data: [.data[].nombre]}"'
x 'curl -s "localhost:8000/api/productos?max_stock=5" | jq -c "{total, data: [.data[] | {sku, stock}]}"'
x 'curl -s localhost:8000/api/productos | jq -c "del(.data, .links)"'
parar
