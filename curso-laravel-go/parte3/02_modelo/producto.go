package models

import (
	"time"

	"go.laravel.com/numeric"
)

// Producto es una fila de la tabla productos. El nombre de la tabla y de cada columna salen del
// nombre del struct y de sus campos, en snake_case y en plural.
type Producto struct {
	ID        int64           `json:"id"`
	Nombre    string          `json:"nombre"`
	SKU       string          `json:"sku"`
	Stock     int             `json:"stock" db:",default"`
	Precio    numeric.Decimal `json:"precio"`
	CreatedAt time.Time       `json:"created_at"`
	UpdatedAt time.Time       `json:"updated_at"`
}
