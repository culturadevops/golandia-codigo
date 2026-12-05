package main

import (
	"testing"

	"github.com/tetratelabs/wazero/api"
)

var sumidero int64

// Lo mismo cuatro veces: sumar dos enteros. Lo que cambia es la frontera que se cruza.
func BenchmarkSumarGo(b *testing.B) {
	for i := 0; b.Loop(); i++ {
		sumidero = sumarGo(sumidero, int64(i))
	}
}

func BenchmarkSumarCgo(b *testing.B) {
	for i := 0; b.Loop(); i++ {
		sumidero = sumarCgo(sumidero, int64(i))
	}
}

func BenchmarkSumarWasm(b *testing.B) {
	f := modulo(false).ExportedFunction("texto_sumar")
	pila := make([]uint64, 2) // CallWithStack no reserva memoria en cada llamada
	for i := 0; b.Loop(); i++ {
		pila[0], pila[1] = api.EncodeI64(sumidero), api.EncodeI64(int64(i))
		f.CallWithStack(ctx, pila)
		sumidero = int64(pila[0])
	}
}

func BenchmarkSumarWasmInterprete(b *testing.B) {
	f := modulo(true).ExportedFunction("texto_sumar")
	pila := make([]uint64, 2)
	for i := 0; b.Loop(); i++ {
		pila[0], pila[1] = api.EncodeI64(sumidero), api.EncodeI64(int64(i))
		f.CallWithStack(ctx, pila)
		sumidero = int64(pila[0])
	}
}

func TestLosCuatroSumanIgual(t *testing.T) {
	f := modulo(false).ExportedFunction("texto_sumar")
	r, _ := f.Call(ctx, api.EncodeI64(40), api.EncodeI64(2))
	if sumarGo(40, 2) != 42 || sumarCgo(40, 2) != 42 || int64(r[0]) != 42 {
		t.Fatal("no suman lo mismo")
	}
}
