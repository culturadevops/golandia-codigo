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
