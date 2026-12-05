package main

import "fmt"

func (n int) Doble() int { return n * 2 } // un método en un tipo que no es mío

func main() {
	n := 21
	fmt.Println(n.Doble())
}
