package main

import "fmt"

type Forma interface{ isForma() }
type Circulo struct{ Radio float64 }
type Cuadrado struct{ Lado float64 }
type Triangulo struct{ Base, Alto float64 } // nueva, y el switch no se enteró

func (Circulo) isForma()   {}
func (Cuadrado) isForma()  {}
func (Triangulo) isForma() {}

func area(f Forma) float64 {
	switch f := f.(type) {
	case Circulo:
		return 3.14159 * f.Radio * f.Radio
	case Cuadrado:
		return f.Lado * f.Lado
	}
	return 0 // el triángulo cae aquí, en silencio
}

func main() {
	for _, f := range []Forma{Circulo{1}, Cuadrado{2}, Triangulo{2, 3}} {
		fmt.Printf("%T: %.2f\n", f, area(f))
	}
}
