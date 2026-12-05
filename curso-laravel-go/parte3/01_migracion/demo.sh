#!/usr/bin/env bash
# Lección 3.1 · Migraciones: make:migration, el schema builder y laravel migrate.
source /src/comun.sh
x 'laravel make:migration create_productos_table'
MIG=$(cd "$APP" && ls database/migrations/*_create_productos_table.go)
echo "(lo que genera)"
ver "$MIG"
x 'tail -3 database/migrations/migrations.go'
poner create_productos_table.go "$MIG"
echo "(con nuestras columnas)"
ver "$MIG" 9 18
x 'laravel migrate'
sql '\d productos'
