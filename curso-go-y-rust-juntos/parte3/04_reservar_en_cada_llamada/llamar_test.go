package main

import (
	"testing"

	"github.com/tetratelabs/wazero/api"
)

var otro uint64

// La misma suma por wasm, de dos formas: Call (cómoda: reserva un slice para los resultados en cada llamada)
// y CallWithStack (reutiliza el mismo slice). -benchmem enseña las reservas de memoria por llamada.
func BenchmarkWasmCall(b *testing.B) {
	f := modulo(false).ExportedFunction("texto_sumar")
	for i := 0; b.Loop(); i++ {
		r, _ := f.Call(ctx, api.EncodeI64(int64(otro)), api.EncodeI64(int64(i)))
		otro = r[0]
	}
}

func BenchmarkWasmCallWithStack(b *testing.B) {
	f := modulo(false).ExportedFunction("texto_sumar")
	pila := make([]uint64, 2)
	for i := 0; b.Loop(); i++ {
		pila[0], pila[1] = otro, api.EncodeI64(int64(i))
		f.CallWithStack(ctx, pila)
		otro = pila[0]
	}
}

func BenchmarkCgo(b *testing.B) {
	for i := 0; b.Loop(); i++ {
		otro = uint64(sumarCgo(int64(otro), int64(i)))
	}
}
