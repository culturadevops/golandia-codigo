// Package productos: los handlers del inventario, ya contra PostgreSQL.
package productos

import (
	"go.laravel.com/model"
	"go.laravel.com/numeric"
	"go.laravel.com/urls"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"

	"app/models"
)

// Index está en consultas.go.

func Show(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(p)
}

// NuevoProducto es lo que acepta Store, con sus reglas.
type NuevoProducto struct {
	Nombre string          `json:"nombre"`
	SKU    string          `json:"sku" transform:"uppercase"`
	Stock  int             `json:"stock"`
	Precio numeric.Decimal `json:"precio"`
}

func (f *NuevoProducto) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Nombre,
			rule.Required.Message("Falta el :attribute."),
			rule.Max(100).Message("El :attribute admite :max caracteres como máximo."),
		),
		rule.Field(&f.SKU,
			rule.Required.Message("Falta el :attribute."),
			rule.Max(20).Message("El :attribute admite :max caracteres como máximo."),
			model.Unique[models.Producto]().Message("Ya existe un producto con ese :attribute."),
		).Label("código SKU"),
		rule.Field(&f.Stock,
			rule.Min(0).Message("El :attribute no puede ser negativo."),
		).Invalid("El stock tiene que ser un número entero."),
		rule.Field(&f.Precio,
			rule.Required.Message("Falta el :attribute."),
			rule.Decimal(2).Message("El :attribute lleva :decimal decimales, como 19.90."),
			rule.Min(0).Message("El :attribute no puede ser negativo."),
		),
	)
}

func Store(r *web.Request) *web.Response {
	form, err := r.Validate[NuevoProducto]()
	if err != nil {
		return web.Fail(err)
	}
	p := models.Producto{Nombre: form.Nombre, SKU: form.SKU, Stock: form.Stock, Precio: form.Precio}
	if err := model.Create(r, &p); err != nil {
		return web.Fail(err)
	}
	link, err := urls.Route(r, "productos.show", "producto", &p)
	if err != nil {
		return web.Fail(err)
	}
	return web.Created(p).WithHeader("Location", link)
}

func Destroy(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	if err := model.Delete(r, &p); err != nil {
		return web.Fail(err)
	}
	return web.NoContent()
}

// Pagina es la misma lista en HTML, con la vista resources/views/productos.html.
func Pagina(r *web.Request) *web.Response {
	lista, err := model.Query[models.Producto]().OrderBy("id").Get(r)
	if err != nil {
		return web.Fail(err)
	}
	return web.View("productos", map[string]any{"Productos": lista})
}
