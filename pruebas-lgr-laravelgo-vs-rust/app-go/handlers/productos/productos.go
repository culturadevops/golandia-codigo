package productos

import (
	"go.laravel.com/model"
	"go.laravel.com/numeric"
	"go.laravel.com/queue"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"

	"app/jobs"
	"app/models"
)

func Hola(r *web.Request) *web.Response {
	return web.JSON(map[string]string{"hola": "mundo"})
}

func Show(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(p)
}

type NuevoProducto struct {
	Nombre string          `json:"nombre"`
	SKU    string          `json:"sku" transform:"uppercase"`
	Stock  int             `json:"stock"`
	Precio numeric.Decimal `json:"precio"`
}

func (f *NuevoProducto) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Nombre, rule.Required, rule.Max(100)),
		rule.Field(&f.SKU, rule.Required, rule.Max(20), model.Unique[models.Producto]()),
		rule.Field(&f.Stock, rule.Min(0)),
		rule.Field(&f.Precio, rule.Required, rule.Decimal(2), rule.Min(0)),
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
	return web.Created(p)
}

func Avisar(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	if _, err := queue.Dispatch(r, jobs.AvisarStockBajo{Producto: p}); err != nil {
		return web.Fail(err)
	}
	return web.JSON(map[string]any{"encolado": true, "producto": p.ID})
}
