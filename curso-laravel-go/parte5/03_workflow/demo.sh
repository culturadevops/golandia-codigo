#!/usr/bin/env bash
# Lección 5.3 · Workflows: pasos que corren una vez, una espera que no ocupa al worker,
# y workflow:show para ver la corrida. Corren sobre la misma cola de la lección 5.1.
source /src/comun.sh
x 'laravel make:migration create_workflow_tables'
MIG=$(cd "$APP" && ls database/migrations/*_create_workflow_tables.go)
poner create_workflow_tables.go "$MIG"
ver "$MIG" 9 11
poner workflows.go workflows/workflows.go
poner reabastecer.go workflows/reabastecer.go
ver workflows/reabastecer.go 26 41
sed -i 's#^\t\tJobs:      jobs.All,#\t\tJobs:      jobs.All,\n\t\tWorkflows: workflows.All,#; s#^\t"app/services"#\t"app/services"\n\t"app/workflows"#' "$APP/bootstrap/app.go"
x 'grep -n "workflows" bootstrap/app.go'
poner reabastecer_handler.go handlers/productos/reabastecer.go
poner api.go routes/api.go
x 'laravel migrate'
arrancar
export TOKEN=$(curl -s -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{"email":"test@example.com","password":"password"}' | jq -r .token)
echo '$ TOKEN=...   (como en la parte 4)'
x "curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos/3/reabastecer -H \"Authorization: Bearer \$TOKEN\" -H 'Content-Type: application/json' -d '{\"cantidad\":20}'"
CORRIDA=$(psql -X "$DB_URL_CURSO" -Atc 'select id from workflow_runs order by created_at desc limit 1')
x './app queue:work --stop-when-empty'
x "./app workflow:show $CORRIDA"
echo '(el worker ya terminó; la espera sigue guardada en la base. Tres segundos después, otro worker:)'
sleep 4
x './app queue:work --stop-when-empty'
x "./app workflow:show $CORRIDA"
x './app workflow:list'
x 'curl -s localhost:8000/api/productos/3 | jq -c "{sku, stock}"'
parar
