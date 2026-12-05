#!/usr/bin/env bash
# Lección 4.5 · Proteger rutas: una guardia de petición (request guard) con auth.Via.
source /src/comun.sh
poner apitokens.go handlers/apitokens/apitokens.go
poner api.go routes/api.go
ver handlers/apitokens/apitokens.go 16 24
ver routes/api.go 20 38
x 'laravel route:list --path=api | grep -E "Method|productos|yo"'
arrancar
x 'curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/productos/1'
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{\"nombre\":\"Hub USB\",\"sku\":\"HUB-007\",\"precio\":\"15.00\"}'"
echo "\$ TOKEN=\$(curl -s -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{\"email\":\"test@example.com\",\"password\":\"password\"}' | jq -r .token)"
export TOKEN=$(curl -s -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{"email":"test@example.com","password":"password"}' | jq -r .token)
x 'curl -s -H "Authorization: Bearer $TOKEN" localhost:8000/api/yo | jq -c "{id, name, email}"'
x "curl -s -X POST localhost:8000/api/productos -H \"Authorization: Bearer \$TOKEN\" -H 'Content-Type: application/json' -d '{\"nombre\":\"Hub USB\",\"sku\":\"HUB-007\",\"precio\":\"15.00\"}' | jq -c '{id, sku, precio}'"
x 'curl -s -w " [%{http_code}]\n" -H "Authorization: Bearer token-inventado" localhost:8000/api/yo'
parar
