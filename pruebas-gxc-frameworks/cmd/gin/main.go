// Gin: gin.New() (sin Logger ni Recovery, para que solo haya NUESTRO middleware, igual que en los otros).
package main

import (
	"net/http"

	"banco/comun"

	"github.com/gin-gonic/gin"
)

func main() {
	gin.SetMode(gin.ReleaseMode)
	r := gin.New()
	r.Use(func(c *gin.Context) {
		comun.Contar()
		c.Header("X-Banco", "gin")
		c.Next()
	})
	r.GET("/salud", func(c *gin.Context) {
		c.JSON(200, gin.H{"ok": true})
	})
	r.GET("/usuarios/:id", func(c *gin.Context) {
		u, codigo := comun.Buscar(c.Param("id"))
		if codigo != 200 {
			c.JSON(codigo, comun.Error{Error: http.StatusText(codigo)})
			return
		}
		c.JSON(200, u)
	})
	r.GET("/usuarios", func(c *gin.Context) {
		c.JSON(200, comun.Lista(c.Query("limite")))
	})
	r.POST("/usuarios", func(c *gin.Context) {
		var u comun.Usuario
		if err := c.ShouldBindJSON(&u); err != nil {
			c.JSON(400, comun.Error{Error: "json inválido"})
			return
		}
		if campos := comun.Crear(&u); campos != nil {
			c.JSON(400, comun.Error{Error: "datos inválidos", Campos: campos})
			return
		}
		c.JSON(201, u)
	})
	r.GET("/contador", func(c *gin.Context) {
		c.JSON(200, comun.Peticiones())
	})
	r.Run(":8080")
}
