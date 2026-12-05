package routes

import (
	laravel "go.laravel.com"
	"go.laravel.com/auth"
	"go.laravel.com/config"
	"go.laravel.com/routing"
	"go.laravel.com/web"

	"app/handlers/apitokens"
	"app/handlers/productos"
	"app/handlers/tokens"
	"app/models"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/version", version)
	route.Post("/tokens", tokens.Store).Name("tokens.store")

	// Leer es público.
	publico := route.Where("producto", routing.Number)
	publico.Get("/productos/resumen", productos.Resumen).Name("productos.resumen")
	publico.Resource("productos", routing.Resource{
		Index: productos.Index,
		Show:  productos.Show,
	})

	// Escribir pide un token.
	privado := route.Where("producto", routing.Number).Middleware(auth.Via(apitokens.User))
	privado.Resource("productos", routing.Resource{
		Store:   productos.Store,
		Update:  productos.Update,
		Destroy: productos.Destroy,
	})
	privado.Post("/productos/{producto}/vender", productos.Vender).Name("productos.vender")
	privado.Post("/productos/{producto}/reabastecer", productos.Reabastecer).Name("productos.reabastecer")
	privado.Get("/yo", func(r *web.Request) *web.Response {
		return web.JSON(r.User[models.User]())
	})
}

func version(*web.Request) *web.Response {
	return web.JSON(map[string]string{"laravel": laravel.Version})
}
