package controllers

import (
	"github.com/goravel/framework/contracts/http"

	"goravel/app/facades"
	"goravel/app/models"
)

type TareaController struct{}

func NewTareaController() *TareaController { return &TareaController{} }

func (r *TareaController) Hola(ctx http.Context) http.Response {
	return ctx.Response().Success().Json(http.Json{"hola": "mundo"})
}

func (r *TareaController) Show(ctx http.Context) http.Response {
	var t models.Tarea
	if err := facades.Orm().Query().Where("id", ctx.Request().RouteInt64("id")).First(&t); err != nil {
		return ctx.Response().Json(http.StatusInternalServerError, http.Json{"error": err.Error()})
	}
	if t.ID == 0 {
		return ctx.Response().Json(http.StatusNotFound, http.Json{"error": "no existe"})
	}
	return ctx.Response().Success().Json(t)
}
