package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include <stdlib.h>
#include "lib/texto.h"
*/
import "C"

import (
	"fmt"
	"os"
	"strings"
	"unsafe"
)

// slug: Go → C → Rust → C → Go. Dos copias y dos memorias distintas que liberar.
func slug(s string) string {
	cs := C.CString(s)          // copia el texto a memoria de C (malloc)...
	defer C.free(unsafe.Pointer(cs)) // ...que libera C
	r := C.texto_slug(cs)       // Rust devuelve memoria de Rust...
	defer C.texto_liberar(r)    // ...que libera Rust, con su función
	return C.GoString(r)        // copia el resultado a un string de Go
}

// slugSinLiberar olvida devolverle la memoria a Rust.
func slugSinLiberar(s string) string {
	cs := C.CString(s)
	defer C.free(unsafe.Pointer(cs))
	return C.GoString(C.texto_slug(cs))
}

// contar pasa un []byte de Go sin copiarlo: Rust lee directo de la memoria de Go durante la llamada.
func contar(b []byte) uint64 {
	if len(b) == 0 {
		return 0
	}
	return uint64(C.texto_contar_palabras((*C.uint8_t)(unsafe.Pointer(&b[0])), C.uintptr_t(len(b))))
}

func rssMB() string {
	datos, _ := os.ReadFile("/proc/self/status")
	for _, l := range strings.Split(string(datos), "\n") {
		if strings.HasPrefix(l, "VmRSS:") {
			return strings.TrimSpace(strings.TrimPrefix(l, "VmRSS:"))
		}
	}
	return "?"
}

func main() {
	fmt.Println(slug("¡Hola, Golandia! Go y Rust, juntos"))
	fmt.Println("palabras:", contar([]byte("go y rust juntos, por fin")))
	fmt.Println("al empezar:", rssMB())
	texto := strings.Repeat("Un texto bastante largo para el slug ", 20)
	for range 200_000 {
		slug(texto)
	}
	fmt.Println("200.000 slugs liberando:", rssMB())
	for range 200_000 {
		slugSinLiberar(texto)
	}
	fmt.Println("200.000 slugs sin liberar:", rssMB())
}
