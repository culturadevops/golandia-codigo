package main

import "fmt"

type Forma interface {
	Area() float64
}

type Circulo struct{ Radio float64 }
type Rectangulo struct{ Ancho, Alto float64 }

// Nadie dice «implemento Forma»: basta con tener el método.
func (c Circulo) Area() float64    { return 3.14159 * c.Radio * c.Radio }
func (r Rectangulo) Area() float64 { return r.Ancho * r.Alto }

func imprimir(f Forma) { fmt.Printf("%T: %.2f\n", f, f.Area()) }

func main() {
	imprimir(Circulo{1})
	imprimir(Rectangulo{2, 3})
}
