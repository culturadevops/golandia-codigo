package routes

import (
	laravel "go.laravel.com"
	"go.laravel.com/config"
	"go.laravel.com/routing"
	"go.laravel.com/web"

	"app/handlers/productos"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/version", version)

	route.Get("/productos", productos.Index).Name("productos.index")
	route.Get("/productos/{producto}", productos.Show).Name("productos.show").
		Where("producto", routing.Number)
}

func version(*web.Request) *web.Response {
	return web.JSON(map[string]string{"laravel": laravel.Version})
}
