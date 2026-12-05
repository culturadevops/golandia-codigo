package workflows

import (
	"context"
	"fmt"
	"time"

	"go.laravel.com/model"
	"go.laravel.com/workflow"

	"app/models"
)

// Reabastecer pide mercancía, espera la entrega y suma el stock. Cada paso corre una sola vez:
// Laravel guarda lo que devolvió, y si el worker se reinicia, la corrida sigue donde iba.
type Reabastecer struct {
	ProductoID int64 `json:"producto_id"`
	Cantidad   int64 `json:"cantidad"`
}

type Resultado struct {
	Pedido string `json:"pedido"`
	Stock  int    `json:"stock"`
}

func (w Reabastecer) Handle(run *workflow.Run) (Resultado, error) {
	pedido, err := run.Step("pedir al proveedor", w.pedir)
	if err != nil {
		return Resultado{}, err
	}
	run.SetAttribute("pedido", pedido)
	if err := run.Sleep(3*time.Second, workflow.Named("esperar la entrega")); err != nil {
		return Resultado{}, err
	}
	stock, err := run.Step("recibir la mercancía", w.recibir)
	if err != nil {
		return Resultado{}, err
	}
	return Resultado{Pedido: pedido, Stock: stock}, nil
}

func (w Reabastecer) pedir(ctx context.Context) (string, error) {
	// Aquí iría la llamada a la API del proveedor.
	return fmt.Sprintf("PED-%d-%d", w.ProductoID, w.Cantidad), nil
}

func (w Reabastecer) recibir(ctx context.Context) (int, error) {
	p, err := model.Find[models.Producto](ctx, w.ProductoID)
	if err != nil {
		return 0, err
	}
	if err := model.Increment(ctx, &p, "stock", w.Cantidad); err != nil {
		return 0, err
	}
	return p.Stock, nil
}
