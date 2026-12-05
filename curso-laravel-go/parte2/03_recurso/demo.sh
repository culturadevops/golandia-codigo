#!/usr/bin/env bash
# Lección 2.3 · Rutas de recurso (route.Resource), Created con Location (urls.Route) y NoContent.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
poner api.go routes/api.go
ver routes/api.go 15 20
ver handlers/productos/productos.go 80 118
x 'laravel route:list --path=api/productos'
arrancar
x "curl -s -i -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Audífonos\",\"sku\":\"AUD-004\",\"stock\":7}' | grep -iE '^(HTTP|location|content-type)|^\{'"
x 'curl -s localhost:8000/api/productos/4; echo'
x 'curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8000/api/productos/4'
x 'curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/productos/4'
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Cable\",\"stock\":\"diez\"}'"
parar
