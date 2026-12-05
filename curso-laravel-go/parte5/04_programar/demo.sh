#!/usr/bin/env bash
# Lección 5.4 · Tareas programadas: commands/schedule.go, schedule:list y una sola línea de cron.
source /src/comun.sh
poner schedule.go commands/schedule.go
ver commands/schedule.go 13 28
x 'laravel schedule:list'
x 'laravel list | grep -E "^  schedule:"'
