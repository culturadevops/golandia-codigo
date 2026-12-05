package main

import (
	"fmt"
	"iter"
	"slices"
)

// Go 1.23+: un iterador es una función que llama a yield por cada valor.
func Pares(v []int) iter.Seq[int] {
	return func(yield func(int) bool) {
		for _, x := range v {
			if x%2 == 0 && !yield(x) {
				return
			}
		}
	}
}

func main() {
	v := []int{1, 2, 3, 4, 5, 6}
	suma := 0
	for x := range Pares(v) {
		suma += x * x
	}
	fmt.Println("suma de cuadrados de pares:", suma)
	fmt.Println(slices.Collect(Pares(v)))
}
