package productos

import (
	"context"
	"errors"
	"net/http"

	"go.laravel.com/db"
	"go.laravel.com/model"
	"go.laravel.com/queue"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"

	"app/jobs"
	"app/models"
)

const stockMinimo = 5

var errSinStock = errors.New("no hay stock suficiente")

type Venta struct {
	Cantidad int64 `json:"cantidad"`
}

func (f *Venta) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Cantidad, rule.Required, rule.Min(1)),
	)
}

// Vender descuenta stock dentro de una transacción: si el stock queda negativo,
// la función devuelve un error y PostgreSQL deshace el descuento.
func Vender(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	venta, err := r.Validate[Venta]()
	if err != nil {
		return web.Fail(err)
	}
	err = db.Transaction(r, func(ctx context.Context) error {
		if err := model.Decrement(ctx, &p, "stock", venta.Cantidad); err != nil {
			return err
		}
		if p.Stock < 0 {
			return errSinStock
		}
		return nil
	})
	if errors.Is(err, errSinStock) {
		return web.JSON(map[string]string{"error": errSinStock.Error()}).WithStatus(http.StatusConflict)
	}
	if err != nil {
		return web.Fail(err)
	}
	if p.Stock < stockMinimo {
		if _, err := queue.Dispatch(r, jobs.AvisarStockBajo{Producto: p}); err != nil {
			return web.Fail(err)
		}
	}
	return web.JSON(p)
}
