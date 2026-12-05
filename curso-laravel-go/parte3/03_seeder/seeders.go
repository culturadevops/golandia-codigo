package seeders

import (
	"context"

	laravel "go.laravel.com"
	"go.laravel.com/model"
	"go.laravel.com/numeric"

	"app/database/factories"
	"app/models"
)

var All = []laravel.Seeder{
	{Name: "database", Run: database},
	{Name: "productos", Run: productos},
}

func database(ctx context.Context) error {
	_, err := factories.User.Create(ctx, func(user *models.User) {
		user.Name = "Test User"
		user.Email = "test@example.com"
	})

	return err
}

// productos deja un inventario de ejemplo. Corre dentro de la transacción de db:seed:
// si una fila falla, no queda ninguna.
func productos(ctx context.Context) error {
	lista := []models.Producto{
		{Nombre: "Teclado mecánico", SKU: "TEC-001", Stock: 12, Precio: numeric.MustParse("49.90")},
		{Nombre: "Mouse inalámbrico", SKU: "MOU-002", Stock: 3, Precio: numeric.MustParse("19.99")},
		{Nombre: "Monitor 27 pulgadas", SKU: "MON-003", Stock: 0, Precio: numeric.MustParse("229.00")},
		{Nombre: "Audífonos", SKU: "AUD-004", Stock: 7, Precio: numeric.MustParse("35.50")},
		{Nombre: "Cable USB-C", SKU: "CAB-005", Stock: 40, Precio: numeric.MustParse("6.25")},
	}
	for i := range lista {
		if err := model.Create(ctx, &lista[i]); err != nil {
			return err
		}
	}
	return nil
}
