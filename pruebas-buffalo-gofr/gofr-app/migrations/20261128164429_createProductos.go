package migrations

import (
	"gofr.dev/pkg/gofr/migration"
)

func createProductos() migration.Migrate {
	return migration.Migrate{
		UP: func(d migration.Datasource) error {
			_, err := d.SQL.Exec(`CREATE TABLE IF NOT EXISTS productos (
				id SERIAL PRIMARY KEY,
				nombre TEXT NOT NULL,
				precio INTEGER NOT NULL)`)
			return err
		},
	}
}
