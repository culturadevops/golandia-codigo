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

	route.Where("producto", routing.Number).Resource("productos", routing.Resource{
		Index:   productos.Index,
		Store:   productos.Store,
		Show:    productos.Show,
		Update:  productos.Update,
		Destroy: productos.Destroy,
	})
	route.Post("/productos/{producto}/vender", productos.Vender).Name("productos.vender")
}

func version(*web.Request) *web.Response {
	return web.JSON(map[string]string{"laravel": laravel.Version})
}
