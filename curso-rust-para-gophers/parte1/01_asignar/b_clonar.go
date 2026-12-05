package main

import (
	"fmt"
	"slices"
)

func main() {
	a := []string{"Go", "Rust"}
	b := slices.Clone(a) // copia de verdad
	b[0] = "Zig"
	fmt.Println("a:", a)
	fmt.Println("b:", b)
}
