package routes

import (
	"github.com/goravel/framework/contracts/http"
	"github.com/goravel/framework/support"

	"goravel/app/http/controllers"
	"goravel/app/facades"
)

func Web() {
	facades.Route().Get("/", func(ctx http.Context) http.Response {
		return ctx.Response().View().Make("welcome.tmpl", map[string]any{
			"version": support.Version,
		})
	})

	facades.Route().Static("public", "./public")

	userController := controllers.NewUserController()
	facades.Route().Get("/users", userController.Index)

	tareas := controllers.NewTareaController()
	facades.Route().Get("/up", func(ctx http.Context) http.Response { return ctx.Response().Success().String("") })
	facades.Route().Get("/api/hola", tareas.Hola)
	facades.Route().Get("/api/tareas/{id}", tareas.Show)
}
