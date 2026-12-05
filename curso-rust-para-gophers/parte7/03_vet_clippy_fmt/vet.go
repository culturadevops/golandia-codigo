package main

import "fmt"

func main() {
	nombre, edad := "Ana", 30
	fmt.Printf("%s tiene %d años\n", edad, nombre) // los argumentos al revés: compila
	x := 5
	x = x // asignarse a sí mismo
	fmt.Println(x)
}
