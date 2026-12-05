package jobs

import (
	"context"
	"fmt"

	"go.laravel.com/model"

	"app/models"
)

// AvisarStockBajo deja un aviso cuando a un producto le quedan pocas unidades. Con queue:"model"
// la cola guarda solo el id del producto, y el worker vuelve a leer la fila antes de Handle.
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
