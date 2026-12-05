#!/usr/bin/env bash
# Lección 1.4 · La primera ruta: dos funciones en routes/api.go y `laravel route:list`.
source /src/comun.sh
poner api.go routes/api.go
ver routes/api.go 10 20
x 'laravel route:list --path=api'
