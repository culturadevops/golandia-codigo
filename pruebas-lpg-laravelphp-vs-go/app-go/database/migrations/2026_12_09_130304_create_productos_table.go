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
