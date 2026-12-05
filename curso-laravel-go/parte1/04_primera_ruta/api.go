package routes

import (
	laravel "go.laravel.com"
	"go.laravel.com/config"
	"go.laravel.com/routing"
	"go.laravel.com/web"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/version", version)

	route.Get("/hola", func(r *web.Request) *web.Response {
		return web.JSON(map[string]string{"hola": "Golandia"})
	})

	route.Get("/hola/{nombre}", func(r *web.Request) *web.Response {
		return web.Text("Hola, " + r.PathValue("nombre") + "\n")
	})
}

func version(*web.Request) *web.Response {
	return web.JSON(map[string]string{"laravel": laravel.Version})
}
