#!/usr/bin/env bash
# Lección 4.3 · PATCH: validation.Sometimes distingue «no lo mandó» de «lo mandó vacío».
source /src/comun.sh
poner editar.go handlers/productos/editar.go
poner api.go routes/api.go
ver handlers/productos/editar.go 14 41
arrancar
x 'curl -s localhost:8000/api/productos/4 | jq -c "{nombre, precio, updated_at}"'
x "curl -s -X PATCH localhost:8000/api/productos/4 -H 'Content-Type: application/json' -d '{\"precio\":\"32.00\"}' | jq -c '{nombre, precio, updated_at}'"
x "curl -s -X PATCH localhost:8000/api/productos/4 -H 'Content-Type: application/json' -d '{\"nombre\":\"\"}'; echo"
x "curl -s -X PATCH localhost:8000/api/productos/4 -H 'Content-Type: application/json' -d '{}' | jq -c '{nombre, precio, updated_at}'"
parar
