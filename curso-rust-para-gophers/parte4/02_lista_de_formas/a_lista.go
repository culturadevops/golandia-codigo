package main

import (
	"fmt"
	"unsafe"
)

type Forma interface{ Area() float64 }
type Circulo struct{ Radio float64 }
type Cuadrado struct{ Lado float64 }

func (c Circulo) Area() float64  { return 3.14159 * c.Radio * c.Radio }
func (c Cuadrado) Area() float64 { return c.Lado * c.Lado }

func main() {
	formas := []Forma{Circulo{1}, Cuadrado{2}, Circulo{0.5}}
	total := 0.0
	for _, f := range formas {
		total += f.Area()
	}
	fmt.Printf("%d formas, área total %.2f\n", len(formas), total)
	var f Forma = Circulo{1}
	fmt.Println("una interfaz ocupa", unsafe.Sizeof(f), "bytes: tipo + datos")
}
