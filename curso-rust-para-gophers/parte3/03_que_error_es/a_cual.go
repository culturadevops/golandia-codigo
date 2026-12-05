package main

import (
	"errors"
	"fmt"
	"io/fs"
	"os"
	"strconv"
	"strings"
)

type ErrFueraDeRango struct{ Puerto int }

func (e *ErrFueraDeRango) Error() string {
	return fmt.Sprintf("el puerto %d está fuera de rango", e.Puerto)
}

func leerPuerto(ruta string) (int, error) {
	datos, err := os.ReadFile(ruta)
	if err != nil {
		return 0, fmt.Errorf("leyendo %s: %w", ruta, err)
	}
	p, err := strconv.Atoi(strings.TrimSpace(string(datos)))
	if err != nil {
		return 0, fmt.Errorf("el puerto de %s: %w", ruta, err)
	}
	if p < 1024 {
		return 0, &ErrFueraDeRango{p}
	}
	return p, nil
}

func main() {
	os.WriteFile("bueno.txt", []byte("8080\n"), 0o644)
	os.WriteFile("bajo.txt", []byte("80\n"), 0o644)
	os.WriteFile("malo.txt", []byte("ochenta\n"), 0o644)
	for _, ruta := range []string{"bueno.txt", "bajo.txt", "malo.txt", "no-existe.txt"} {
		p, err := leerPuerto(ruta)
		var rango *ErrFueraDeRango
		switch {
		case err == nil:
			fmt.Println(ruta, "-> puerto", p)
		case errors.Is(err, fs.ErrNotExist):
			fmt.Println(ruta, "-> no existe: uso el 8080")
		case errors.As(err, &rango):
			fmt.Println(ruta, "-> puerto reservado:", rango.Puerto)
		default:
			fmt.Println(ruta, "-> otro error:", err)
		}
	}
}
