#!/usr/bin/env bash
# Lección 4.1 · Validación: un struct con Rules() y r.Validate. Un 422 con los errores en JSON.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
poner vender.go handlers/productos/vender.go
ver handlers/productos/productos.go 25 42
arrancar
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{}'"
x "curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Otro teclado\",\"sku\":\"tec-001\",\"precio\":\"10\"}' | jq ."
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Webcam\",\"sku\":\"web-006\",\"precio\":\"24.00\"}'"
x "curl -s -X POST localhost:8000/api/productos/2/vender -H 'Content-Type: application/json' -d '{\"cantidad\":-10}'; echo"
parar
