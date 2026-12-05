package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"context"
	_ "embed"
	"unsafe"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

// cgo no se puede usar en los archivos _test.go: los puentes a Rust viven aquí.

//go:embed lib/texto.wasm
var textoWasm []byte

var ctx = context.Background()

//go:noinline
func sumarGo(a, b int64) int64 { return a + b }

func sumarCgo(a, b int64) int64 { return int64(C.texto_sumar(C.int64_t(a), C.int64_t(b))) }

func fnvCgo(b []byte) uint64 {
	return uint64(C.texto_fnv((*C.uint8_t)(unsafe.Pointer(&b[0])), C.uintptr_t(len(b))))
}

// modulo instancia texto.wasm con el compilador de wazero (por defecto) o con su intérprete.
func modulo(interprete bool) api.Module {
	cfg := wazero.NewRuntimeConfigCompiler()
	if interprete {
		cfg = wazero.NewRuntimeConfigInterpreter()
	}
	mod, err := wazero.NewRuntimeWithConfig(ctx, cfg).Instantiate(ctx, textoWasm)
	if err != nil {
		panic(err)
	}
	return mod
}

func main() {}
