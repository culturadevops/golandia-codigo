// Fiber v3: va sobre fasthttp, NO sobre net/http. Configuración de fábrica (sin prefork).
package main

import (
	"net/http"

	"banco/comun"

	"github.com/gofiber/fiber/v3"
)

func main() {
	app := fiber.New()
	app.Use(func(c fiber.Ctx) error {
		comun.Contar()
		c.Set("X-Banco", "fiber")
		return c.Next()
	})
	app.Get("/salud", func(c fiber.Ctx) error {
		return c.JSON(fiber.Map{"ok": true})
	})
	app.Get("/usuarios/:id", func(c fiber.Ctx) error {
		u, codigo := comun.Buscar(c.Params("id"))
		if codigo != 200 {
			return c.Status(codigo).JSON(comun.Error{Error: http.StatusText(codigo)})
		}
		return c.JSON(u)
	})
	app.Get("/usuarios", func(c fiber.Ctx) error {
		return c.JSON(comun.Lista(c.Query("limite")))
	})
	app.Post("/usuarios", func(c fiber.Ctx) error {
		var u comun.Usuario
		if err := c.Bind().JSON(&u); err != nil {
			return c.Status(400).JSON(comun.Error{Error: "json inválido"})
		}
		if campos := comun.Crear(&u); campos != nil {
			return c.Status(400).JSON(comun.Error{Error: "datos inválidos", Campos: campos})
		}
		return c.Status(201).JSON(u)
	})
	app.Get("/contador", func(c fiber.Ctx) error {
		return c.JSON(comun.Peticiones())
	})
	app.Listen(":8080", fiber.ListenConfig{DisableStartupMessage: true})
}
