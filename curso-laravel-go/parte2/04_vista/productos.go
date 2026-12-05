// Package productos: los handlers del inventario. En la parte 2 el catálogo vive en memoria;
// en la parte 3 pasa a PostgreSQL.
package productos

import (
	"net/http"
	"strings"
	"sync"

	"go.laravel.com/urls"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"
)

type Producto struct {
	ID     int64  `json:"id"`
	Nombre string `json:"nombre"`
	SKU    string `json:"sku"`
	Stock  int    `json:"stock"`
}

var (
	mu        sync.Mutex
	siguiente int64 = 4
	catalogo  = []Producto{
		{ID: 1, Nombre: "Teclado mecánico", SKU: "TEC-001", Stock: 12},
		{ID: 2, Nombre: "Mouse inalámbrico", SKU: "MOU-002", Stock: 3},
		{ID: 3, Nombre: "Monitor 27 pulgadas", SKU: "MON-003", Stock: 0},
	}
)

// Filtros llega por la cadena de consulta: /api/productos?q=mo&max_stock=5
type Filtros struct {
	Q        string `json:"q"`
	MaxStock *int   `json:"max_stock"`
}

func (f *Filtros) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.MaxStock, rule.Min(0)),
	)
}

func Index(r *web.Request) *web.Response {
	var f Filtros
	if err := r.QueryInto(&f); err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	defer mu.Unlock()
	lista := []Producto{}
	for _, p := range catalogo {
		if f.Q != "" && !strings.Contains(strings.ToLower(p.Nombre), strings.ToLower(f.Q)) {
			continue
		}
		if f.MaxStock != nil && p.Stock > *f.MaxStock {
			continue
		}
		lista = append(lista, p)
	}
	return web.JSON(lista)
}

func Show(r *web.Request) *web.Response {
	id, err := r.PathInt("producto")
	if err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	defer mu.Unlock()
	for _, p := range catalogo {
		if p.ID == id {
			return web.JSON(p)
		}
	}
	return web.Abort(http.StatusNotFound)
}

// NuevoProducto es lo que acepta Store. Sin reglas todavía: la validación llega en la parte 4.
type NuevoProducto struct {
	Nombre string `json:"nombre"`
	SKU    string `json:"sku"`
	Stock  int    `json:"stock"`
}

func Store(r *web.Request) *web.Response {
	form, err := r.Bind[NuevoProducto]()
	if err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	p := Producto{ID: siguiente, Nombre: form.Nombre, SKU: form.SKU, Stock: form.Stock}
	siguiente++
	catalogo = append(catalogo, p)
	mu.Unlock()
	link, err := urls.Route(r, "productos.show", "producto", p.ID)
	if err != nil {
		return web.Fail(err)
	}
	return web.Created(p).WithHeader("Location", link)
}

func Destroy(r *web.Request) *web.Response {
	id, err := r.PathInt("producto")
	if err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	defer mu.Unlock()
	for i, p := range catalogo {
		if p.ID == id {
			catalogo = append(catalogo[:i], catalogo[i+1:]...)
			return web.NoContent()
		}
	}
	return web.Abort(http.StatusNotFound)
}

// Pagina es la misma lista en HTML, con la vista resources/views/productos.html.
func Pagina(r *web.Request) *web.Response {
	mu.Lock()
	defer mu.Unlock()
	return web.View("productos", map[string]any{"Productos": catalogo})
}
