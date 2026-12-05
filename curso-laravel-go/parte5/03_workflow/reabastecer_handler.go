package productos

import (
	"net/http"

	"go.laravel.com/model"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"
	"go.laravel.com/workflow"

	"app/models"
	"app/workflows"
)

type Pedido struct {
	Cantidad int64 `json:"cantidad"`
}

func (f *Pedido) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Cantidad, rule.Required, rule.Between(1, 500)),
	)
}

// Reabastecer arranca el workflow y responde enseguida con 202: el trabajo sigue en el worker.
func Reabastecer(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	form, err := r.Validate[Pedido]()
	if err != nil {
		return web.Fail(err)
	}
	id, err := workflow.Start(r, workflows.Reabastecer{ProductoID: p.ID, Cantidad: form.Cantidad})
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(map[string]any{"corrida": id}).WithStatus(http.StatusAccepted)
}
