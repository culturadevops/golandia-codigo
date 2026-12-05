#!/usr/bin/env bash
# Lección 4.4 · Usuarios y tokens de API: una columna nueva con schema.Alter, hash.Check y un token
# del que solo se guarda el SHA-256. El usuario de prueba lo crea el seeder (contraseña «password»).
source /src/comun.sh
x 'laravel make:migration add_api_token_to_users_table'
MIG=$(cd "$APP" && ls database/migrations/*_add_api_token_to_users_table.go)
poner add_api_token_to_users_table.go "$MIG"
ver "$MIG" 9 13
poner user.go models/user.go
x "grep -n APIToken models/user.go"
poner tokens.go handlers/tokens/tokens.go
poner api.go routes/api.go
ver handlers/tokens/tokens.go 33 52
x 'laravel migrate'
sql 'select id, email, left(password, 7) as password, api_token from users'
arrancar
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{\"email\":\"test@example.com\",\"password\":\"otra\"}'"
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{\"email\":\"Test@Example.com\",\"password\":\"password\"}'"
sql 'select id, email, api_token from users'
parar
