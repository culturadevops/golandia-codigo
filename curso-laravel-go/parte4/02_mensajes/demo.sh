#!/usr/bin/env bash
# Lección 4.2 · Los mensajes vienen en inglés: Label y Message los dejan en español.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
ver handlers/productos/productos.go 33 53
arrancar
x "curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{}' | jq .errors"
x "curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Otro teclado\",\"sku\":\"tec-001\",\"stock\":\"diez\",\"precio\":\"10\"}' | jq ."
parar
