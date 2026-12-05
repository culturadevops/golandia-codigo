#!/usr/bin/env bash
# Lección 1.3 · La base de datos: DATABASE_URL en .env (PostgreSQL por defecto) y `laravel migrate`.
# En el curso, Postgres es el contenedor gl-clg-pg, con usuario y clave de desarrollo (postgres/postgres).
source /src/comun.sh
x 'grep DATABASE_URL .env'
sed -i 's#^DATABASE_URL=.*#DATABASE_URL=postgres://postgres:postgres@gl-clg-pg/inventario#' "$APP/.env"
echo '(apunto DATABASE_URL al Postgres del curso)'
x 'grep DATABASE_URL .env'
x 'laravel migrate'
x 'laravel migrate:status'
sql '\dt'
