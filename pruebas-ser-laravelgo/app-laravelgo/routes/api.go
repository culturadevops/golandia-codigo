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
