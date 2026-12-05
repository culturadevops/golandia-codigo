#!/bin/bash
# crear.sh — golandia, «Laravel Go». Corre DENTRO de gl-ser-lg-constructor:1 (golang:1.27 + Node 24 LTS + Git), en la red
# gl-ser-lg junto a un Postgres 18 (gl-ser-lg-pg). Todo lo que sale en el vídeo se copia de SALIDA-crear.md, que es la
# salida literal de esto. Al final copia la app (sin node_modules) a /salida/app-laravelgo para construir la imagen.
set -u
export LARAVEL_CLI_NO_MODIFY_PATH=1
cd /w

echo "### 1 · Instalar el CLI de Laravel"
echo '$ curl -fsSL https://laravel.com/install.sh | sh'
curl -fsSL https://laravel.com/install.sh | sh 2>&1 | grep -v "^$" | tail -3
export PATH=$HOME/.laravel/bin:$PATH
echo '$ laravel --version'
laravel --version
echo '$ go version && node --version'
go version && node --version

echo
echo "### 2 · Crear la aplicación"
echo '$ time laravel new tareas --go'
{ time -p laravel new tareas --go </dev/null ; } > /tmp/new.log 2>&1
grep -v "^\s*$" /tmp/new.log | grep -v "^real\|^user\|^sys" | tail -12
grep "^real" /tmp/new.log
cd /w/tareas
echo '$ grep go.laravel.com go.mod'
grep go.laravel.com go.mod
echo '$ head -3 go.mod'
head -3 go.mod
echo "\$ find . -name '*.go' -not -path './node_modules/*' | wc -l"
find . -name '*.go' -not -path './node_modules/*' | wc -l
echo '$ go list -m all | wc -l   # módulos en el árbol de dependencias'
go list -m all | wc -l
echo '$ ls'
ls

echo
echo "### 3 · Migración, modelo y cola"
echo '$ laravel make:migration create_tareas_table'
laravel make:migration create_tareas_table 2>&1
MIG=$(ls database/migrations/*create_tareas_table.go)
echo "\$ cat $MIG   # lo que genera"
cat "$MIG"
cat > "$MIG" <<'EOF'
package migrations

import (
	"context"

	"go.laravel.com/schema"
)

func createTareasTable(ctx context.Context) error {
	return schema.Create(ctx, "tareas", func(table *schema.Blueprint) {
		table.ID()
		table.String("titulo")
		table.String("estado").Default("pendiente")
		table.Timestamps()
	})
}
EOF
echo "\$ cat $MIG   # con dos columnas nuestras"
cat "$MIG"

mkdir -p models
cat > models/tarea.go <<'EOF'
package models

import "time"

type Tarea struct {
	ID        int64     `json:"id"`
	Titulo    string    `json:"titulo"`
	Estado    string    `json:"estado" db:",default"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}
EOF
echo '$ cat models/tarea.go   # el modelo se escribe a mano: no hay make:model'
cat models/tarea.go

echo '$ laravel make:job ProcesarTarea'
laravel make:job ProcesarTarea 2>&1
JOB=$(ls jobs/*procesar_tarea*.go)
cat > "$JOB" <<'EOF'
package jobs

import (
	"context"

	"go.laravel.com/db"
	"go.laravel.com/model"

	"app/models"
)

type ProcesarTarea struct {
	TareaID int64
}

func (j ProcesarTarea) Handle(ctx context.Context) error {
	tarea, err := model.Find[models.Tarea](ctx, j.TareaID)
	if err != nil {
		return err
	}
	return model.Update(ctx, &tarea, db.Values{"estado": "procesada"})
}
EOF
echo "\$ cat $JOB"
cat "$JOB"
echo '$ cat jobs/jobs.go'
cat jobs/jobs.go

mkdir -p handlers/tareas
cat > handlers/tareas/tareas.go <<'EOF'
package tareas

import (
	"context"
	"net/http"

	"go.laravel.com/db"
	"go.laravel.com/model"
	"go.laravel.com/queue"
	"go.laravel.com/task"
	"go.laravel.com/web"

	"app/jobs"
	"app/models"
)

func Hola(r *web.Request) *web.Response {
	return web.JSON(map[string]string{"hola": "mundo"})
}

func Show(r *web.Request) *web.Response {
	tarea, err := model.FromRoute[models.Tarea](r, "tarea")
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(tarea)
}

func Store(r *web.Request) *web.Response {
	form, err := r.Bind[struct {
		Titulo string `json:"titulo"`
	}]()
	if err != nil {
		return web.Fail(err)
	}
	tarea := models.Tarea{Titulo: form.Titulo}
	if err := model.Create(r, &tarea); err != nil {
		return web.Fail(err)
	}
	if _, err := queue.Dispatch(r, jobs.ProcesarTarea{TareaID: tarea.ID}); err != nil {
		return web.Fail(err)
	}
	return web.JSON(tarea).WithStatus(http.StatusCreated)
}

// Resumen cuenta pendientes y procesadas a la vez, en dos goroutines.
func Resumen(r *web.Request) *web.Response {
	pendientes, procesadas, err := task.Both(r,
		func(ctx context.Context) (int, error) { return db.Table("tareas").WhereEq("estado", "pendiente").Count(ctx) },
		func(ctx context.Context) (int, error) { return db.Table("tareas").WhereEq("estado", "procesada").Count(ctx) },
	)
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(map[string]int{"pendientes": pendientes, "procesadas": procesadas})
}
EOF
echo '$ cat handlers/tareas/tareas.go'
cat handlers/tareas/tareas.go

cat > routes/api.go <<'EOF'
package routes

import (
	"go.laravel.com/config"
	"go.laravel.com/routing"

	"app/handlers/tareas"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/hola", tareas.Hola)
	route.Get("/tareas/{tarea}", tareas.Show)
	route.Post("/tareas", tareas.Store)
	route.Get("/resumen", tareas.Resumen)
}
EOF
echo '$ cat routes/api.go'
cat routes/api.go

echo
echo "### 4 · Migrar contra Postgres"
sed -i "s#^DATABASE_URL=.*#DATABASE_URL=postgres://app:app@gl-ser-lg-pg/tareas#" .env
echo '$ grep DATABASE_URL .env'
grep DATABASE_URL .env
echo '$ laravel migrate'
laravel migrate 2>&1 | grep -v "^\s*$"
echo '$ laravel migrate:status'
laravel migrate:status 2>&1 | grep -v "^\s*$"
echo '$ laravel route:list --path=api'
laravel route:list --path=api 2>&1 | grep -v "^\s*$" || laravel route:list 2>&1 | grep -v "^\s*$"

echo
echo "### 5 · Compilar para producción: un binario"
echo '$ npm run build'
npm run build 2>&1 | grep -E "built in|error" | tail -3
echo '$ time go build -o app .'
{ time -p go build -o app . ; } 2>&1 | grep "^real\|error"
echo '$ ls -l app'
ls -l app | awk '{print $5, "bytes"}'
echo '$ ./app list | grep -c "^  [a-z]"   # comandos dentro del mismo binario'
./app list 2>&1 | grep -c "^  [a-z]"

echo
echo "### 6 · Probarla: servidor, petición, cola"
SERVER_HOST=0.0.0.0 SERVER_PORT=8000 APP_ENV=production APP_DEBUG=false ./app > /tmp/srv.log 2>&1 &
for i in $(seq 1 100); do curl -fs localhost:8000/up >/dev/null && break; sleep 0.1; done
echo '$ curl -s localhost:8000/api/hola'
curl -s localhost:8000/api/hola; echo
echo "\$ curl -s -X POST localhost:8000/api/tareas -H 'Content-Type: application/json' -d '{\"titulo\":\"grabar el vídeo\"}'"
curl -s -X POST localhost:8000/api/tareas -H 'Content-Type: application/json' -d '{"titulo":"grabar el vídeo"}'; echo
echo '$ psql -c "select id, queue, attempts from jobs"'
psql postgres://app:app@gl-ser-lg-pg/tareas -c "select id, queue, attempts from jobs"
echo '$ ./app queue:work --stop-when-empty'
./app queue:work --stop-when-empty 2>&1 | grep -v "^\s*$"
echo '$ curl -s localhost:8000/api/tareas/1'
curl -s localhost:8000/api/tareas/1; echo
echo '$ curl -s localhost:8000/api/resumen'
curl -s localhost:8000/api/resumen; echo
echo '$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/tareas/999'
curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/tareas/999
kill %1 2>/dev/null; wait 2>/dev/null

rm -rf /salida/app-laravelgo && mkdir -p /salida/app-laravelgo
tar --exclude=./node_modules --exclude=./app --exclude=./.git -cf - . | tar -xf - -C /salida/app-laravelgo
echo
echo "(app copiada a recursos/pruebas-ser-laravelgo/app-laravelgo para la imagen)"
