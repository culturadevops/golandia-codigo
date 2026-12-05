#!/usr/bin/env bash
# Lección 2.4 · Una vista en HTML (html/template) desde una ruta web, y el escapado automático.
source /src/comun.sh
poner productos.go handlers/productos/productos.go
poner web.go routes/web.go
poner productos.html resources/views/productos.html
ver routes/web.go 14 16
ver handlers/productos/productos.go 120 125
ver resources/views/productos.html
arrancar
x "curl -s localhost:8000/productos | grep -E '<h1>|<li>'"
x "curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"<b>Oferta</b>\",\"sku\":\"OFE-005\",\"stock\":1}'"
x "curl -s localhost:8000/productos | grep -E 'OFE'"
x "curl -s -D - -o /dev/null localhost:8000/productos | grep -iE '^(HTTP|content-type|set-cookie)' | cut -c1-60"
parar
