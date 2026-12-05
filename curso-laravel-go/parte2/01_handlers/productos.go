// Package productos: los handlers del inventario. En la parte 2 el catálogo vive en memoria;
// en la parte 3 pasa a PostgreSQL.
package productos

import (
	"net/http"
	"sync"

	"go.laravel.com/web"
)

type Producto struct {
	ID     int64  `json:"id"`
	Nombre string `json:"nombre"`
	SKU    string `json:"sku"`
	Stock  int    `json:"stock"`
}

var (
	mu       sync.Mutex
	catalogo = []Producto{
		{ID: 1, Nombre: "Teclado mecánico", SKU: "TEC-001", Stock: 12},
		{ID: 2, Nombre: "Mouse inalámbrico", SKU: "MOU-002", Stock: 3},
		{ID: 3, Nombre: "Monitor 27 pulgadas", SKU: "MON-003", Stock: 0},
	}
)

func Index(r *web.Request) *web.Response {
	mu.Lock()
	defer mu.Unlock()
	return web.JSON(catalogo)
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
