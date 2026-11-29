// 03 · Centinela cuando basta saber QUÉ pasó; tipo propio cuando hace falta un DATO. errors.As y errors.AsType.
package main

import (
	"errors"
	"fmt"
)

var ErrNoEncontrado = errors.New("no encontrado")

type ValidacionError struct {
	Campo  string
	Motivo string
}

func (e *ValidacionError) Error() string { return e.Campo + ": " + e.Motivo }

func buscar(id int) error {
	return fmt.Errorf("buscar pedido %d: %w", id, ErrNoEncontrado)
}

func crear(total int) error {
	if total <= 0 {
		return fmt.Errorf("crear pedido: %w", &ValidacionError{Campo: "total", Motivo: "debe ser mayor que cero"})
	}
	return nil
}

func main() {
	err := buscar(42)
	fmt.Println(err, "→ errors.Is:", errors.Is(err, ErrNoEncontrado))

	err = crear(0)
	var ev *ValidacionError
	if errors.As(err, &ev) {
		fmt.Println("errors.As     → campo:", ev.Campo, "· motivo:", ev.Motivo)
	}
	if ev, ok := errors.AsType[*ValidacionError](err); ok { // Go 1.26+: sin variable previa
		fmt.Println("errors.AsType → campo:", ev.Campo)
	}
	_, ok := errors.AsType[*ValidacionError](buscar(1))
	fmt.Println("AsType sobre un no encontrado:", ok)
}
