package numeros_test

import (
	"fmt"

	"ejemplo.com/numeros"
)

// Un Example es documentación Y prueba: go test compara lo que imprime con el comentario Output.
func ExamplePromedio() {
	p, ok := numeros.Promedio([]float64{1, 2, 3, 4})
	fmt.Println(p, ok)
	// Output: 2.5 true
}
