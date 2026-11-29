package controllers

import (
	"github.com/goravel/framework/contracts/http"

	"goravel/app/facades"
	"goravel/app/models"
)

type ProductoController struct{}

func NewProductoController() *ProductoController {
	return &ProductoController{}
}

func (r *ProductoController) Index(ctx http.Context) http.Response {
	var productos []models.Producto
	if err := facades.Orm().Query().OrderByDesc("precio").Find(&productos); err != nil {
		return ctx.Response().Json(http.StatusInternalServerError, http.Json{"error": err.Error()})
	}
	return ctx.Response().Success().Json(productos)
}

func (r *ProductoController) Store(ctx http.Context) http.Response {
	p := models.Producto{Nombre: ctx.Request().Input("nombre"), Precio: ctx.Request().InputInt("precio")}
	if err := facades.Orm().Query().Create(&p); err != nil {
		return ctx.Response().Json(http.StatusInternalServerError, http.Json{"error": err.Error()})
	}
	return ctx.Response().Success().Json(p)
}
