package migrations

import (
	"gofr.dev/pkg/gofr/migration"
)

func createProductos() migration.Migrate {
	return migration.Migrate{
		UP: func(d migration.Datasource) error {
			// write your migrations here

			return nil
		},
	}
}
