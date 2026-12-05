# SALIDA — Laravel Go: crear, migrar, compilar y probar (golandia)

> Corrida del 2026-12-03 15:55. Salida literal de crear.sh dentro de gl-ser-lg-constructor:1 (golang:1.27 + Node 24 + Git), con Postgres 18.6.

```
### 1 · Instalar el CLI de Laravel
$ curl -fsSL https://laravel.com/install.sh | sh
installing to /root/.laravel/bin
  laravel
everything's installed!
$ laravel --version
Laravel CLI 0.4.0
$ go version && node --version
go version go1.27.4 linux/amd64
v24.22.3

### 2 · Crear la aplicación
$ time laravel new tareas --go
Starter app downloaded  24.94s
npm dependencies installed  6.01s
Application compiled  23.74s
Application ready
You can start your local development using:
1. cd tareas
2. laravel migrate
3. laravel dev
New to Laravel? Check out the documentation:
https://laravel.com/go/docs
Build something amazing!
real 55.23
$ grep go.laravel.com go.mod
require go.laravel.com v0.1.2
$ head -3 go.mod
module app

go 1.27
$ find . -name '*.go' -not -path './node_modules/*' | wc -l
26
$ go list -m all | wc -l   # módulos en el árbol de dependencias
116
$ ls
AGENTS.md
CLAUDE.md
LICENSE.md
README.md
app
bootstrap
commands
database
events
go.mod
go.sum
handlers
jobs
listeners
main.go
models
node_modules
package-lock.json
package.json
public
resources
routes
services
storage
tests
tsconfig.json
vite.config.ts

### 3 · Migración, modelo y cola
$ laravel make:migration create_tareas_table
Migration created at `database/migrations/2026_12_03_205636_create_tareas_table.go`.
$ cat database/migrations/2026_12_03_205636_create_tareas_table.go   # lo que genera
package migrations

import (
	"context"

	"go.laravel.com/schema"
)

func createTareasTable(ctx context.Context) error {
	return schema.Create(ctx, "tareas", func(table *schema.Blueprint) {
		table.ID()
		table.Timestamps()
	})
}
$ cat database/migrations/2026_12_03_205636_create_tareas_table.go   # con dos columnas nuestras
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
$ cat models/tarea.go   # el modelo se escribe a mano: no hay make:model
package models

import "time"

type Tarea struct {
	ID        int64     `json:"id"`
	Titulo    string    `json:"titulo"`
	Estado    string    `json:"estado" db:",default"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}
$ laravel make:job ProcesarTarea
Job created at `jobs/procesar_tarea.go`.
$ cat jobs/procesar_tarea.go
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
$ cat jobs/jobs.go
package jobs

var All = []any{
	ProcesarTarea{},
}
$ cat handlers/tareas/tareas.go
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
$ cat routes/api.go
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

### 4 · Migrar contra Postgres
$ grep DATABASE_URL .env
DATABASE_URL=postgres://app:app@gl-ser-lg-pg/tareas
$ laravel migrate
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
Migrating `2026_12_03_205636_create_tareas_table`...
4 migrations ran.
$ laravel migrate:status
Migration                              Batch  Status
0001_01_01_000000_create_users_table   1      ran
0001_01_01_000001_create_cache_table   1      ran
0001_01_01_000002_create_jobs_table    1      ran
2026_12_03_205636_create_tareas_table  1      ran
$ laravel route:list --path=api
Method    URI                  Handler
GET|HEAD  /api/hola            tareas.Hola
GET|HEAD  /api/tareas/{tarea}  tareas.Show
POST      /api/tareas          tareas.Store
GET|HEAD  /api/resumen         tareas.Resumen
ANY       /api/{fallback...}   go.laravel.com.notFound

### 5 · Compilar para producción: un binario
$ npm run build
✓ built in 473ms
$ time go build -o app .
real 0.07
$ ls -l app
52628881 bytes
$ ./app list | grep -c "^  [a-z]"   # comandos dentro del mismo binario
47

### 6 · Probarla: servidor, petición, cola
$ curl -s localhost:8000/api/hola
{"hola":"mundo"}
$ curl -s -X POST localhost:8000/api/tareas -H 'Content-Type: application/json' -d '{"titulo":"grabar el vídeo"}'
{"id":1,"titulo":"grabar el vídeo","estado":"pendiente","created_at":"2026-12-03T20:56:41.705953Z","updated_at":"2026-12-03T20:56:41.705953Z"}
$ psql -c "select id, queue, attempts from jobs"
 id |  queue  | attempts 
----+---------+----------
  1 | default |        0
(1 row)

$ ./app queue:work --stop-when-empty
Processing jobs from `database:default`. Press Ctrl+C to stop.
jobs.ProcesarTarea  3.7ms
$ curl -s localhost:8000/api/tareas/1
{"id":1,"titulo":"grabar el vídeo","estado":"procesada","created_at":"2026-12-03T20:56:41.705953Z","updated_at":"2026-12-03T20:56:41.765118Z"}
$ curl -s localhost:8000/api/resumen
{"pendientes":0,"procesadas":1}
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/tareas/999
404

(app copiada a recursos/pruebas-ser-laravelgo/app-laravelgo para la imagen)
```
