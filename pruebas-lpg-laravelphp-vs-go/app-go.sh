#!/bin/bash
# app-go.sh — golandia 1087 (reusado en 1090). Escribe la app «tienda» encima del esqueleto de `laravel new tienda --go` (Laravel Go v0.2.0):
# dos migraciones, dos modelos, un trabajo de cola, un handler con 4 acciones y sus rutas. Lo llama crear.sh desde la app.
# La MISMA app que app-rust.sh: mismas tablas, mismas reglas de validación, mismas rutas, mismas respuestas.
set -eu
laravel make:migration create_productos_table >/dev/null
laravel make:migration create_avisos_table >/dev/null
laravel make:job AvisarStockBajo >/dev/null

cat > "$(ls database/migrations/*_create_productos_table.go)" <<'EOF'
package migrations

import (
	"context"

	"go.laravel.com/schema"
)

func createProductosTable(ctx context.Context) error {
	return schema.Create(ctx, "productos", func(table *schema.Blueprint) {
		table.ID()
		table.String("nombre")
		table.String("sku").Unique()
		table.Integer("stock").Default(0)
		table.Decimal("precio", 10, 2)
		table.Timestamps()
	})
}
EOF
cat > "$(ls database/migrations/*_create_avisos_table.go)" <<'EOF'
package migrations

import (
	"context"

	"go.laravel.com/schema"
)

func createAvisosTable(ctx context.Context) error {
	return schema.Create(ctx, "avisos", func(table *schema.Blueprint) {
		table.ID()
		table.ForeignID("producto_id").Constrained().CascadeOnDelete()
		table.String("mensaje")
		table.Timestamps()
	})
}
EOF

cat > models/producto.go <<'EOF'
package models

import (
	"time"

	"go.laravel.com/numeric"
)

type Producto struct {
	ID        int64           `json:"id"`
	Nombre    string          `json:"nombre"`
	SKU       string          `json:"sku"`
	Stock     int             `json:"stock" db:",default"`
	Precio    numeric.Decimal `json:"precio"`
	CreatedAt time.Time       `json:"created_at"`
	UpdatedAt time.Time       `json:"updated_at"`
}
EOF
cat > models/aviso.go <<'EOF'
package models

import "time"

type Aviso struct {
	ID         int64     `json:"id"`
	ProductoID int64     `json:"producto_id"`
	Mensaje    string    `json:"mensaje"`
	CreatedAt  time.Time `json:"created_at"`
	UpdatedAt  time.Time `json:"updated_at"`
}
EOF

cat > jobs/avisar_stock_bajo.go <<'EOF'
package jobs

import (
	"context"
	"fmt"

	"go.laravel.com/model"

	"app/models"
)

type AvisarStockBajo struct {
	Producto models.Producto `queue:"model"`
}

func (j AvisarStockBajo) Handle(ctx context.Context) error {
	aviso := models.Aviso{
		ProductoID: j.Producto.ID,
		Mensaje:    fmt.Sprintf("Quedan %d unidades de %s", j.Producto.Stock, j.Producto.SKU),
	}
	return model.Create(ctx, &aviso)
}
EOF

mkdir -p handlers/productos
cat > handlers/productos/productos.go <<'EOF'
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
EOF

cat > routes/api.go <<'EOF'
package routes

import (
	"go.laravel.com/config"
	"go.laravel.com/routing"

	"app/handlers/productos"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/hola", productos.Hola)
	route.Get("/productos/{producto}", productos.Show)
	route.Post("/productos", productos.Store)
	route.Post("/productos/{producto}/avisar", productos.Avisar)
}
EOF
