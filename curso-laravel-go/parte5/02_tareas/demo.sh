#!/usr/bin/env bash
# Lección 5.2 · Tareas: task.Run lanza varias consultas a la vez dentro de una petición.
source /src/comun.sh
poner resumen.go handlers/productos/resumen.go
poner api.go routes/api.go
ver handlers/productos/resumen.go 15 39
ver routes/api.go 22 22
arrancar
x 'curl -s localhost:8000/api/productos/resumen | jq .'
parar
