#!/usr/bin/env bash
# Lección 6.2 · Una prueba que falla: quito transform:"uppercase" del SKU y la prueba lo caza.
source /src/comun.sh
cp "$APP/handlers/productos/productos.go" /tmp/productos.go.bak
sed -i 's/`json:"sku" transform:"uppercase"`/`json:"sku"`/' "$APP/handlers/productos/productos.go"
x 'grep -n "json:\"sku\"" handlers/productos/productos.go'
x 'go test ./tests/... -count=1 2>&1 | grep -vE "^\s*$|^(=== |    [a-z_]+\.go:[0-9]+: (GET|POST|INFO|DEBUG))" | head -14'
cp /tmp/productos.go.bak "$APP/handlers/productos/productos.go"
echo '(devuelvo el transform:"uppercase")'
x 'go test ./tests/... -count=1'
