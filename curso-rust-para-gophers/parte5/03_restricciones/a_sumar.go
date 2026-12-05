package main

import "fmt"

type Numero interface {
	~int | ~int64 | ~float64 // un conjunto de tipos; ~ incluye los tipos que se basan en ellos
}

func Sumar[T Numero](v []T) T {
	var total T
	for _, x := range v {
		total += x
	}
	return total
}

type Pesos float64 // un tipo propio, basado en float64

func main() {
	fmt.Println(Sumar([]int{1, 2, 3}))
	fmt.Println(Sumar([]float64{0.5, 0.25}))
	fmt.Println(Sumar([]Pesos{10.5, 20}))
}
