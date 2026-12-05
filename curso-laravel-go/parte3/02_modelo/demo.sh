#!/usr/bin/env bash
# Lección 3.2 · El modelo (un struct) y los handlers con model.Query, FromRoute, Create y Delete.
source /src/comun.sh
poner producto.go models/producto.go
poner productos.go handlers/productos/productos.go
ver models/producto.go 9 19
ver handlers/productos/productos.go 13 27
arrancar
x 'curl -s localhost:8000/api/productos; echo'
x "curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Teclado mecánico\",\"sku\":\"TEC-001\",\"stock\":12,\"precio\":\"49.90\"}'; echo"
x "curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Mouse inalámbrico\",\"sku\":\"MOU-002\",\"precio\":\"19.99\"}'; echo"
x 'curl -s localhost:8000/api/productos/2; echo'
sql 'select id, nombre, sku, stock, precio from productos'
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Otro teclado\",\"sku\":\"TEC-001\",\"precio\":\"10\"}'"
x 'curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8000/api/productos/2'
x 'curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/2'
parar
