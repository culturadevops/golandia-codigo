#!/usr/bin/env bash
# Lección 2.2 · Parámetros: Where(routing.Number) en la ruta y filtros de la cadena de consulta con r.QueryInto.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
poner api.go routes/api.go
ver routes/api.go 15 17
ver handlers/productos/productos.go 29 63
arrancar
x 'curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/abc'
x 'curl -s "localhost:8000/api/productos?q=mo"; echo'
x 'curl -s "localhost:8000/api/productos?max_stock=5"; echo'
x 'curl -s "localhost:8000/api/productos?max_stock=-1"; echo'
x 'curl -s "localhost:8000/api/productos?max_stock=muchos"; echo'
parar
