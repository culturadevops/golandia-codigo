package jobs

import (
	"context"

	"go.laravel.com/db"
	"go.laravel.com/model"

	"app/models"
)

type ProcesarTarea struct {
	TareaID int64
}

func (j ProcesarTarea) Handle(ctx context.Context) error {
	tarea, err := model.Find[models.Tarea](ctx, j.TareaID)
	if err != nil {
		return err
	}
	return model.Update(ctx, &tarea, db.Values{"estado": "procesada"})
}
