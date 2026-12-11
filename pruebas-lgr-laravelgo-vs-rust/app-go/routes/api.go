package routes

import (
	"go.laravel.com/config"
	"go.laravel.com/routing"

	"app/handlers/productos"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/hola", productos.Hola)
	route.Get("/productos/{producto}", productos.Show)
	route.Post("/productos", productos.Store)
	route.Post("/productos/{producto}/avisar", productos.Avisar)
}
