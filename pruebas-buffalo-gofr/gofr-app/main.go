package main

import (
	"gofr.dev/pkg/gofr"

	"tienda/migrations"
)

type Producto struct {
	ID     int    `json:"id"`
	Nombre string `json:"nombre"`
	Precio int    `json:"precio"`
}

func main() {
	app := gofr.New()
	app.Migrate(migrations.All())

	app.GET("/productos", func(ctx *gofr.Context) (any, error) {
		filas, err := ctx.SQL.QueryContext(ctx, "SELECT id, nombre, precio FROM productos ORDER BY precio DESC")
		if err != nil {
			return nil, err
		}
		defer filas.Close()
		lista := []Producto{}
		for filas.Next() {
			var p Producto
			if err := filas.Scan(&p.ID, &p.Nombre, &p.Precio); err != nil {
				return nil, err
			}
			lista = append(lista, p)
		}
		return lista, filas.Err()
	})

	app.POST("/productos", func(ctx *gofr.Context) (any, error) {
		var p Producto
		if err := ctx.Bind(&p); err != nil {
			return nil, err
		}
		err := ctx.SQL.QueryRowContext(ctx, "INSERT INTO productos (nombre, precio) VALUES ($1, $2) RETURNING id",
			p.Nombre, p.Precio).Scan(&p.ID)
		return p, err
	})

	app.Run()
}
