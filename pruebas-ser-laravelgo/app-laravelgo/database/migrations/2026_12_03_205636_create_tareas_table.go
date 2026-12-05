package migrations

import (
	"context"

	"go.laravel.com/schema"
)

func createTareasTable(ctx context.Context) error {
	return schema.Create(ctx, "tareas", func(table *schema.Blueprint) {
		table.ID()
		table.String("titulo")
		table.String("estado").Default("pendiente")
		table.Timestamps()
	})
}
