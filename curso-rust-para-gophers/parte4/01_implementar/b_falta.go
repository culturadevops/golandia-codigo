package main

import "fmt"

type Forma interface {
	Area() float64
}

type Triangulo struct{ Base, Alto float64 }

func (t Triangulo) Superficie() float64 { return t.Base * t.Alto / 2 } // otro nombre

func imprimir(f Forma) { fmt.Println(f.Area()) }

func main() {
	imprimir(Triangulo{2, 3})
}
