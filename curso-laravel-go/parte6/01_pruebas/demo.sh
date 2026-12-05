#!/usr/bin/env bash
# Lección 6.1 · Pruebas: tests.New levanta la app sin servidor, cada prueba en su propia base
# (inventario_test_N) y dentro de una transacción que nunca se confirma.
source /src/comun.sh
poner productos_test.go tests/feature/productos_test.go
ver tests/feature/productos_test.go 36 58
x 'go test ./tests/... -v -count=1 2>&1 | grep -E "^(--- |ok|FAIL|PASS)"'
sql "select datname from pg_database where datname like 'inventario%' order by 1"
