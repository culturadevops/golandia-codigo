// 01 · Envolver con contexto: el mismo fallo, contado mal y contado bien.
package main

import (
	"fmt"
	"os"
)

// Mal: cada capa repite «error al…» y ninguna dice QUÉ estaba haciendo con QUÉ.
func abrirMal(ruta string) error {
	_, err := os.ReadFile(ruta)
	if err != nil {
		return fmt.Errorf("error al abrir: %w", err)
	}
	return nil
}

func cargarMal() error {
	if err := abrirMal("/etc/tienda/config.yaml"); err != nil {
		return fmt.Errorf("error al cargar: %w", err)
	}
	return nil
}

// Bien: cada capa añade lo que solo ella sabe, sin «error» ni «falló».
func leerConfig(ruta string) error {
	_, err := os.ReadFile(ruta)
	if err != nil {
		return fmt.Errorf("leer configuración: %w", err) // os ya pone la ruta
	}
	return nil
}

func arrancar(entorno string) error {
	if err := leerConfig("/etc/tienda/" + entorno + ".yaml"); err != nil {
		return fmt.Errorf("arrancar en %q: %w", entorno, err)
	}
	return nil
}

func main() {
	fmt.Println("mal: ", cargarMal())
	fmt.Println("bien:", arrancar("produccion"))
}
