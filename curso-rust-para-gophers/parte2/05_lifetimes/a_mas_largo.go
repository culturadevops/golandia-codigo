package main

import "fmt"

func masLargo(a, b string) string {
	if len(a) >= len(b) {
		return a
	}
	return b
}

func main() {
	a := "gopher"
	var resultado string
	{
		b := "ferris el cangrejo"
		resultado = masLargo(a, b)
	}
	fmt.Println(resultado) // b ya salió de su bloque, pero el recolector lo mantiene vivo
}
