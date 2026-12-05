package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"errors"
	"fmt"
	"os"
)

func dividirSeguro(a, b int64) (int64, error) {
	var r C.int64_t
	if C.texto_dividir_seguro(C.int64_t(a), C.int64_t(b), &r) != 0 {
		return 0, errors.New("texto_dividir_seguro: la división falló en Rust")
	}
	return int64(r), nil
}

func main() {
	if len(os.Args) > 1 && os.Args[1] == "seguro" {
		fmt.Println(dividirSeguro(10, 2))
		fmt.Println(dividirSeguro(1, 0))
		fmt.Println("el programa sigue")
		return
	}
	defer func() { fmt.Println("recover:", recover()) }() // ¿lo atrapa recover? No.
	fmt.Println("10 / 2 =", C.texto_dividir(10, 2))
	fmt.Println("1 / 0 =", C.texto_dividir(1, 0))
	fmt.Println("nunca llego aquí")
}
