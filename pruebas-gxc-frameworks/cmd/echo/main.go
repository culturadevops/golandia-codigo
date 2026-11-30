// Echo v5: echo.New(), sin middleware de fábrica; solo el nuestro.
package main

import (
	"net/http"

	"banco/comun"

	"github.com/labstack/echo/v5"
)

func main() {
	e := echo.New()
	e.Use(func(siguiente echo.HandlerFunc) echo.HandlerFunc {
		return func(c *echo.Context) error {
			comun.Contar()
			c.Response().Header().Set("X-Banco", "echo")
			return siguiente(c)
		}
	})
	e.GET("/salud", func(c *echo.Context) error {
		return c.JSON(200, map[string]bool{"ok": true})
	})
	e.GET("/usuarios/:id", func(c *echo.Context) error {
		u, codigo := comun.Buscar(c.Param("id"))
		if codigo != 200 {
			return c.JSON(codigo, comun.Error{Error: http.StatusText(codigo)})
		}
		return c.JSON(200, u)
	})
	e.GET("/usuarios", func(c *echo.Context) error {
		return c.JSON(200, comun.Lista(c.QueryParam("limite")))
	})
	e.POST("/usuarios", func(c *echo.Context) error {
		var u comun.Usuario
		if err := c.Bind(&u); err != nil {
			return c.JSON(400, comun.Error{Error: "json inválido"})
		}
		if campos := comun.Crear(&u); campos != nil {
			return c.JSON(400, comun.Error{Error: "datos inválidos", Campos: campos})
		}
		return c.JSON(201, u)
	})
	e.GET("/contador", func(c *echo.Context) error {
		return c.JSON(200, comun.Peticiones())
	})
	e.Start(":8080")
}
