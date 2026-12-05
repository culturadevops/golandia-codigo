package main

import "fmt"

type Numero int // en Go hay que declarar un tipo nuevo

func (n Numero) Doble() Numero { return n * 2 }

func main() {
	fmt.Println(Numero(21).Doble())
}
