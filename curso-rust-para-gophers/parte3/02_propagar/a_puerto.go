package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

func leerPuerto(ruta string) (int, error) {
	datos, err := os.ReadFile(ruta)
	if err != nil {
		return 0, fmt.Errorf("leyendo %s: %w", ruta, err)
	}
	puerto, err := strconv.Atoi(strings.TrimSpace(string(datos)))
	if err != nil {
		return 0, fmt.Errorf("el puerto de %s: %w", ruta, err)
	}
	return puerto, nil
}

func main() {
	os.WriteFile("bueno.txt", []byte("8080\n"), 0o644)
	os.WriteFile("malo.txt", []byte("ochenta\n"), 0o644)
	for _, ruta := range []string{"bueno.txt", "malo.txt", "no-existe.txt"} {
		puerto, err := leerPuerto(ruta)
		if err != nil {
			fmt.Println("error:", err)
			continue
		}
		fmt.Println("puerto:", puerto)
	}
}
