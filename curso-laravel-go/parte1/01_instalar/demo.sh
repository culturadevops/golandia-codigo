#!/usr/bin/env bash
# Lección 1.1 · Lo que pide la guía (Go 1.27+, Node LTS, Git) y crear la app con `laravel new --go`.
# El CLI ya está en la imagen: se instaló con `curl -fsSL https://laravel.com/install.sh | sh` (docker/Dockerfile).
source /src/comun.sh
cd /w
echo '$ go version && node --version && git --version'
go version && node --version && git --version
echo '$ laravel --version'
laravel --version
echo '$ laravel new inventario --go'
laravel new inventario --go </dev/null 2>&1 | grep -v '^\s*$'
x 'grep go.laravel.com go.mod'
x 'head -3 go.mod'
x 'ls'
