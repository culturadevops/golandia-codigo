package commands

import (
	"context"
	"log/slog"

	"go.laravel.com/model"
	"go.laravel.com/schedule"

	"app/models"
)

func Schedule(ctx context.Context, s *schedule.Schedule) {
	// Lo que recomienda la guía de workflows: rescatar corridas varadas y limpiar las viejas.
	s.Command("workflow:recover").EveryFiveMinutes()
	s.Command("workflow:prune").Daily()

	// Una función nuestra: cuenta los productos agotados y lo deja en el log.
	s.Call("contar-agotados", func(ctx context.Context) error {
		n, err := model.Query[models.Producto]().WhereEq("stock", 0).Count(ctx)
		if err != nil {
			return err
		}
		slog.InfoContext(ctx, "productos agotados", "total", n)
		return nil
	}).Hourly()
}
