package main

import "fmt"

type Forma interface {
	Area() float64
	Nombre() string
}

// Go no tiene métodos por defecto en una interfaz: se escribe una función aparte.
func Describir(f Forma) string {
	return fmt.Sprintf("%s de área %.2f", f.Nombre(), f.Area())
}

type Cuadrado struct{ Lado float64 }

func (c Cuadrado) Area() float64  { return c.Lado * c.Lado }
func (c Cuadrado) Nombre() string { return "cuadrado" }

func main() {
	fmt.Println(Describir(Cuadrado{3}))
}
