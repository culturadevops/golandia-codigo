package main

import "fmt"

type Config struct{ puerto int }

func nueva() *Config {
	c := Config{puerto: 8080} // una variable local...
	return &c                 // ...y devuelvo su dirección
}

func main() {
	c := nueva()
	fmt.Println("puerto", c.puerto)
}
