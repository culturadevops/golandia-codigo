package productos

import (
	"go.laravel.com/db"
	"go.laravel.com/model"
	"go.laravel.com/numeric"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"

	"app/models"
)

// EditarProducto acepta solo lo que el cliente quiera cambiar. Un campo que no llega
// queda con Present en false y no se toca.
type EditarProducto struct {
	Nombre validation.Sometimes[string]          `json:"nombre"`
	Precio validation.Sometimes[numeric.Decimal] `json:"precio"`
}

func (f *EditarProducto) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Nombre, rule.Required, rule.Max(100)),
		rule.Field(&f.Precio, rule.Required, rule.Decimal(2), rule.Min(0)),
	)
}

func Update(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	form, err := r.Validate[EditarProducto]()
	if err != nil {
		return web.Fail(err)
	}
	if err := model.Update(r, &p, db.Values{"nombre": form.Nombre, "precio": form.Precio}); err != nil {
		return web.Fail(err)
	}
	return web.JSON(p)
}
