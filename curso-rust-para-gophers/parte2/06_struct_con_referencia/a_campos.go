package main

import (
	"fmt"
	"strings"
)

type Linea struct {
	metodo, ruta string // en Go, subcadenas del texto original: comparten memoria
}

func leer(texto string) []Linea {
	var out []Linea
	for _, l := range strings.Split(texto, "\n") {
		m, r, _ := strings.Cut(l, " ")
		out = append(out, Linea{m, r})
	}
	return out
}

func main() {
	log := "GET /\nPOST /api/productos\nGET /up"
	for _, l := range leer(log) {
		fmt.Printf("%-4s %s\n", l.metodo, l.ruta)
	}
}
