#!/usr/bin/env bash
# Lección 1.5 · Un solo binario: npm run build + go build, y el binario sirve, migra y tiene sus comandos.
source /src/comun.sh
x 'npm run build 2>&1 | grep -E "built in|error"'
x 'go build -o app .'
x "ls -l app | awk '{print \$5, \"bytes\"}'"
x './app list | grep -c "^  [a-z]"'
x './app list | grep -E "^  (migrate |queue:work|route:list|make:)"'
arrancar
echo '$ ./app        (en segundo plano, escuchando en :8000)'
x 'curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/up'
x 'curl -s localhost:8000/api/version; echo'
x 'go list -m go.laravel.com'
x 'curl -s localhost:8000/api/hola; echo'
x 'curl -s localhost:8000/api/hola/Ana'
x 'curl -s localhost:8000/api/adios; echo'
parar
