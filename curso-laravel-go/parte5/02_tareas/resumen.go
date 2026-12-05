package productos

import (
	"context"

	"go.laravel.com/db"
	"go.laravel.com/model"
	"go.laravel.com/numeric"
	"go.laravel.com/task"
	"go.laravel.com/web"

	"app/models"
)

// Resumen hace cuatro consultas a la vez, cada una en su goroutine, con task.Run.
// Si una falla, las demás se cancelan por su ctx.
func Resumen(r *web.Request) *web.Response {
	var productos, agotados, avisos int
	var unidades int64
	err := task.Run(r,
		func(ctx context.Context) (err error) {
			productos, err = model.Query[models.Producto]().Count(ctx)
			return err
		},
		func(ctx context.Context) (err error) {
			agotados, err = model.Query[models.Producto]().WhereEq("stock", 0).Count(ctx)
			return err
		},
		func(ctx context.Context) (err error) {
			unidades, err = model.Query[models.Producto]().Sum[int64](ctx, "stock")
			return err
		},
		func(ctx context.Context) (err error) {
			avisos, err = db.Table("avisos").Count(ctx)
			return err
		},
	)
	if err != nil {
		return web.Fail(err)
	}
	valor, err := db.SelectOne[numeric.Decimal](r, "select coalesce(sum(stock * precio), 0) from productos")
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(map[string]any{
		"productos": productos, "agotados": agotados, "unidades": unidades,
		"avisos": avisos, "valor_inventario": valor,
	})
}
