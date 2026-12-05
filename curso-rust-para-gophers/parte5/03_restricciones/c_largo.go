package main

import "fmt"

// ¿Un genérico sobre el LARGO de un arreglo? En Go, un parámetro de tipo no puede ser un número.
func Suma[N int](a [N]int) int {
	t := 0
	for _, x := range a {
		t += x
	}
	return t
}

func main() {
	fmt.Println(Suma([3]int{1, 2, 3}))
}
