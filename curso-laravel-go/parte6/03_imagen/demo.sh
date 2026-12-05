#!/usr/bin/env bash
# Lección 6.3 · La imagen: dos etapas (compilar y servir). Se construye con el Docker del anfitrión.
source /src/comun.sh
poner Dockerfile Dockerfile
poner dockerignore .dockerignore
ver Dockerfile 4 22
ver .dockerignore
x 'CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /tmp/app-estatico . && ls -l /tmp/app-estatico | awk "{print \$5, \"bytes\"}"'
x 'docker build -t gl-clg-inventario:1 . 2>&1 | grep -E "naming to|ERROR"'
x 'docker image ls gl-clg-inventario:1 --format "{{.Repository}}:{{.Tag}}  {{.Size}}"'
x 'docker run --rm gl-clg-inventario:1 ls -l app public storage | grep -vE "^total"'
x 'docker run --rm gl-clg-inventario:1 id'
