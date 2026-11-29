// nuevo.go — Go moderno (range sobre un entero de Go 1.22, min de 1.21, paquete slices de 1.21): ¿lo compila gccgo?
package main

import (
	"fmt"
	"slices"
)

func main() {
	for i := range 3 {
		fmt.Println(i, min(i, 1))
	}
	fmt.Println(slices.Max([]int{1, 5, 2}))
}
