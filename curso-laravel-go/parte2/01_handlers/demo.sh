#!/usr/bin/env bash
# Lección 2.1 · Handlers: funciones func(r *web.Request) *web.Response en un paquete por recurso.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
poner api.go routes/api.go
ver handlers/productos/productos.go 12 46
ver routes/api.go 12 17
x 'laravel route:list --path=api/productos'
arrancar
x 'curl -s localhost:8000/api/productos; echo'
x 'curl -s localhost:8000/api/productos/2; echo'
x 'curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/99'
x 'curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/abc'
parar
