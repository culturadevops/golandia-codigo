package productos

import (
	"go.laravel.com/model"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"

	"app/models"
)

// Filtros llega por la cadena de consulta: /api/productos?q=mo&max_stock=5&page=2
type Filtros struct {
	Q        string `json:"q"`
	MaxStock *int   `json:"max_stock"`
}

func (f *Filtros) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.MaxStock, rule.Min(0)),
	)
}

// Index lista los productos de 2 en 2, con los filtros que lleguen.
func Index(r *web.Request) *web.Response {
	var f Filtros
	if err := r.QueryInto(&f); err != nil {
		return web.Fail(err)
	}
	q := model.Query[models.Producto]().OrderBy("id")
	if f.Q != "" {
		q = q.WhereLike("nombre", "%"+f.Q+"%", false)
	}
	if f.MaxStock != nil {
		q = q.WhereLe("stock", *f.MaxStock)
	}
	pagina, err := q.Paginate(r, r.Page(2))
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(pagina)
}
