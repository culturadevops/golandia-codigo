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
