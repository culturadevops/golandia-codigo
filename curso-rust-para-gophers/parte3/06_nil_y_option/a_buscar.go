package main

import "fmt"

type Config struct{ Puerto int }

func buscar(nombre string) *Config {
	if nombre == "api" {
		return &Config{8080}
	}
	return nil // no lo encontré
}

func main() {
	anios := map[string]int{"go": 2009, "rust": 2015}
	fmt.Println("zig:", anios["zig"]) // no está: el valor cero, sin aviso
	if _, ok := anios["zig"]; !ok {
		fmt.Println("zig no está")
	}
	fmt.Println("api:", buscar("api").Puerto)
	fmt.Println("web:", buscar("web").Puerto) // nil: pánico
}
