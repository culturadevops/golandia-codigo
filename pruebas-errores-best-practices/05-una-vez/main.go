// 05 · Manejar el error UNA vez: o lo registras o lo devuelves. Las dos cosas = el mismo fallo tres veces en el log.
package main

import (
	"errors"
	"fmt"
	"log"
	"os"
)

var errBD = errors.New("conexión rechazada")

func consultarMal() error {
	log.Println("consultar:", errBD)
	return errBD
}

func servicioMal() error {
	if err := consultarMal(); err != nil {
		log.Println("servicio:", err)
		return err
	}
	return nil
}

func handlerMal() {
	if err := servicioMal(); err != nil {
		log.Println("handler:", err)
	}
}

func consultar() error { return fmt.Errorf("consultar pedidos: %w", errBD) }

func servicio() error {
	if err := consultar(); err != nil {
		return fmt.Errorf("listar pedidos del cliente 7: %w", err)
	}
	return nil
}

func handler() {
	if err := servicio(); err != nil {
		log.Println("GET /pedidos:", err) // un solo sitio decide: aquí se registra
	}
}

func main() {
	log.SetFlags(0)
	log.SetOutput(os.Stdout)
	fmt.Println("— registrar y devolver en cada capa:")
	handlerMal()
	fmt.Println("— envolver y registrar una vez, arriba:")
	handler()
}
