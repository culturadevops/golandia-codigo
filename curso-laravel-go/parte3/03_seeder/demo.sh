#!/usr/bin/env bash
# Lección 3.3 · Seeders: datos de ejemplo con db:seed, y migrate:fresh --seed para empezar de cero.
source /src/comun.sh
poner seeders.go database/seeders/seeders.go
ver database/seeders/seeders.go 14 17
ver database/seeders/seeders.go 27 44
x 'laravel migrate:fresh --seed'
sql 'select id, nombre, sku, stock, precio from productos order by id'
