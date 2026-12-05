package main

import "fmt"

func total(v []int) int { // lee
	s := 0
	for _, x := range v {
		s += x
	}
	return s
}

func duplicar(v []int) { // escribe: el slice comparte el arreglo
	for i := range v {
		v[i] *= 2
	}
}

func agregar(v *[]int, x int) { // append puede cambiar el arreglo: hace falta el puntero
	*v = append(*v, x)
}

func main() {
	v := []int{1, 2, 3}
	duplicar(v)
	agregar(&v, 10)
	fmt.Println(v, "total:", total(v))
}
