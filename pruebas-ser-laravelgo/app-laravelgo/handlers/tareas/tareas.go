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
