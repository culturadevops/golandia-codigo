// 02 · Comparar errores: por texto, con ==, y con errors.Is. Y la diferencia entre %w y %v.
package main

import (
	"errors"
	"fmt"
)

var ErrSinStock = errors.New("sin stock")

func reservar(producto string) error {
	return fmt.Errorf("reservar %s: %w", producto, ErrSinStock)
}

func reservarOculto(producto string) error {
	return fmt.Errorf("reservar %s: %v", producto, ErrSinStock) // %v: copia el texto, corta la cadena
}

func main() {
	err := reservar("teclado")
	fmt.Println("err:                        ", err)
	fmt.Println(`err.Error() == "sin stock": `, err.Error() == "sin stock")
	fmt.Println("err == ErrSinStock:         ", err == ErrSinStock)
	fmt.Println("errors.Is(err, ErrSinStock):", errors.Is(err, ErrSinStock))

	oculto := reservarOculto("teclado")
	fmt.Println()
	fmt.Println("oculto:                     ", oculto)
	fmt.Println("errors.Is(oculto, ErrSinStock):", errors.Is(oculto, ErrSinStock))
	fmt.Println("errors.Unwrap(oculto) == nil:  ", errors.Unwrap(oculto) == nil)
}
