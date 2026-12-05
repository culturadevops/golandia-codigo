package main

import "fmt"

func main() {
	v := make([]int, 3, 3) // capacidad justa
	v[0] = 1
	p := &v[0]       // un puntero al primer elemento
	v = append(v, 4) // no cabe: append copia todo a un arreglo nuevo
	*p = 100         // escribe en el arreglo VIEJO
	fmt.Println("v[0] =", v[0], " *p =", *p)
}
