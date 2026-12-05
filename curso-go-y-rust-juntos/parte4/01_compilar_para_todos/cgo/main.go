package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"fmt"
	"hash/fnv"
	"unsafe"
)

func main() {
	// Los tipos de C se escriben C.int64_t, C.uint64_t...: Go no convierte solo.
	suma := C.texto_sumar(C.int64_t(40), C.int64_t(2))
	fmt.Println("texto_sumar(40, 2) =", int64(suma))

	datos := []byte("https://go.dev")
	h := C.texto_fnv((*C.uint8_t)(unsafe.Pointer(&datos[0])), C.uintptr_t(len(datos)))
	g := fnv.New64a()
	g.Write(datos)
	fmt.Printf("FNV-1a en Rust: %x\n", uint64(h))
	fmt.Printf("FNV-1a en Go:   %x\n", g.Sum64())
}
