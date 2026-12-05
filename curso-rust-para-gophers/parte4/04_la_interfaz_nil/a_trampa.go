package main

import "fmt"

type ErrValidacion struct{ Campo string }

func (e *ErrValidacion) Error() string { return "campo inválido" }

func validar(nombre string) error {
	var err *ErrValidacion // nil... de tipo *ErrValidacion
	if nombre == "" {
		err = &ErrValidacion{"nombre"}
	}
	return err // una interfaz con tipo y sin valor: NO es nil
}

func main() {
	err := validar("Ana")
	fmt.Println("¿err es nil?", err == nil)
	fmt.Printf("lo que hay dentro: %T, %v\n", err, err == (*ErrValidacion)(nil))
	if err != nil {
		fmt.Println("¡error!", err)
	}
}
