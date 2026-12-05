package main

import (
	"fmt"
	"strconv"
	"strings"
)

// Linea es una petición del log: «IP MÉTODO RUTA ESTADO DURACIÓNms».
type Linea struct {
	IP, Metodo, Ruta string
	Estado, Ms       int
}

// ErrLinea dice qué línea no se pudo leer y por qué.
type ErrLinea struct {
	Num    int
	Motivo string
}

func (e *ErrLinea) Error() string { return fmt.Sprintf("línea %d: %s", e.Num, e.Motivo) }

func Parsear(num int, s string) (Linea, error) {
	c := strings.Fields(s)
	if len(c) != 5 {
		return Linea{}, &ErrLinea{num, fmt.Sprintf("%d campos, quiero 5", len(c))}
	}
	estado, err := strconv.Atoi(c[3])
	if err != nil {
		return Linea{}, &ErrLinea{num, "estado no numérico: " + c[3]}
	}
	ms, err := strconv.Atoi(strings.TrimSuffix(c[4], "ms"))
	if err != nil {
		return Linea{}, &ErrLinea{num, "duración no numérica: " + c[4]}
	}
	return Linea{c[0], c[1], c[2], estado, ms}, nil
}
