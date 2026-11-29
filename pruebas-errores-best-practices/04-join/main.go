// 04 · Varios errores a la vez: errors.Join y fmt.Errorf con dos %w (Go 1.20+).
package main

import (
	"errors"
	"fmt"
)

var (
	ErrNombreVacio  = errors.New("nombre vacío")
	ErrCorreoMalo   = errors.New("correo sin @")
	ErrEdadNegativa = errors.New("edad negativa")
	ErrTimeout      = errors.New("tiempo agotado")
)

type Alta struct {
	Nombre, Correo string
	Edad           int
}

// validar devuelve TODOS los fallos, no solo el primero.
func validar(a Alta) error {
	var errs []error
	if a.Nombre == "" {
		errs = append(errs, ErrNombreVacio)
	}
	if !contiene(a.Correo, '@') {
		errs = append(errs, ErrCorreoMalo)
	}
	if a.Edad < 0 {
		errs = append(errs, ErrEdadNegativa)
	}
	return errors.Join(errs...) // nil si la lista está vacía
}

func contiene(s string, c rune) bool {
	for _, r := range s {
		if r == c {
			return true
		}
	}
	return false
}

func main() {
	err := validar(Alta{Nombre: "", Correo: "ana.ejemplo.com", Edad: -3})
	fmt.Printf("%v\n---\n", err)
	fmt.Println("Is nombre vacío:", errors.Is(err, ErrNombreVacio))
	fmt.Println("Is edad negativa:", errors.Is(err, ErrEdadNegativa))
	fmt.Println("validar(bien) == nil:", validar(Alta{Nombre: "Ana", Correo: "ana@ejemplo.com", Edad: 30}) == nil)

	doble := fmt.Errorf("guardar pedido: %w (y al deshacer: %w)", ErrTimeout, ErrCorreoMalo)
	fmt.Println()
	fmt.Println(doble)
	fmt.Println("Is timeout:", errors.Is(doble, ErrTimeout), "· Is correo:", errors.Is(doble, ErrCorreoMalo))
	fmt.Println("errors.Unwrap(doble) == nil:", errors.Unwrap(doble) == nil)
}
