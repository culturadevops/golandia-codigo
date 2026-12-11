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
