package main

import (
	"gofr.dev/pkg/gofr"
)

func main() {
	app := gofr.New()

	app.GET("/hello", func(ctx *gofr.Context) (any, error) {
		return "Hello World!", nil
	})

	app.Run()
}
