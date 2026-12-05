#!/usr/bin/env bash
# Lección 1.2 · Dónde está cada cosa: main.go, bootstrap/app.go, routes/, handlers/, models/, database/.
source /src/comun.sh
ver main.go
x "grep -n 'Routes:' -A 6 bootstrap/app.go"
ver routes/api.go
x 'ls routes handlers handlers/welcome models jobs database/migrations'
x "find . -name '*.go' -not -path './node_modules/*' | wc -l"
