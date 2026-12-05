package feature_test

import (
	"fmt"
	"testing"

	"go.laravel.com/db"
	"go.laravel.com/model"
	"go.laravel.com/numeric"
	"go.laravel.com/queuetest"

	"app/database/factories"
	"app/jobs"
	"app/models"
	"app/tests"
)

func TestLeerEsPublico(t *testing.T) {
	client := tests.New(t)
	client.GetJSON("/api/productos").AssertOK().AssertJSONPath("total", 0)
}

func TestCrearPideToken(t *testing.T) {
	client := tests.New(t)
	client.PostJSON("/api/productos", map[string]any{"nombre": "Hub USB", "sku": "HUB-007", "precio": "15.00"}).
		AssertStatus(401)
}

func TestCrearValidaEnEspanol(t *testing.T) {
	client := tests.New(t)
	user := client.Create(factories.User)
	client.ActingAs(&user).PostJSON("/api/productos", map[string]any{"sku": "HUB-007"}).
		AssertStatus(422).
		AssertJSONPath("errors.nombre.0", "Falta el nombre.")
}

func TestCrearGuardaElSKUEnMayusculas(t *testing.T) {
	client := tests.New(t)
	user := client.Create(factories.User)
	client.ActingAs(&user).PostJSON("/api/productos", map[string]any{"nombre": "Hub USB", "sku": "hub-007", "precio": "15.00"}).
		AssertStatus(201).
		AssertJSONPath("sku", "HUB-007")
	client.AssertDatabaseHas("productos", db.Values{"sku": "HUB-007"})
}

func TestVenderConStockBajoEncolaUnAviso(t *testing.T) {
	client := tests.New(t)
	cola := queuetest.New(client)
	user := client.Create(factories.User)
	p := models.Producto{Nombre: "Mouse", SKU: "MOU-002", Stock: 6, Precio: numeric.MustParse("19.99")}
	if err := model.Create(client.Context(), &p); err != nil {
		t.Fatal(err)
	}
	client.ActingAs(&user).PostJSON(fmt.Sprintf("/api/productos/%d/vender", p.ID), map[string]any{"cantidad": 2}).
		AssertOK().
		AssertJSONPath("stock", 4)
	cola.AssertPushedTimes[jobs.AvisarStockBajo](1)
}

func TestNoSeVendeMasDeLoQueHay(t *testing.T) {
	client := tests.New(t)
	user := client.Create(factories.User)
	p := models.Producto{Nombre: "Mouse", SKU: "MOU-002", Stock: 1, Precio: numeric.MustParse("19.99")}
	if err := model.Create(client.Context(), &p); err != nil {
		t.Fatal(err)
	}
	client.ActingAs(&user).PostJSON(fmt.Sprintf("/api/productos/%d/vender", p.ID), map[string]any{"cantidad": 5}).
		AssertStatus(409)
	client.AssertDatabaseHas("productos", db.Values{"id": p.ID, "stock": 1})
}
