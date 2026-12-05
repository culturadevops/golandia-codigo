package main

import "fmt"

func main() {
	a := []string{"Go", "Rust"}
	b := a // copia la cabecera del slice: a y b apuntan al mismo arreglo
	b[0] = "Zig"
	fmt.Println("a:", a)
	fmt.Println("b:", b)
}
