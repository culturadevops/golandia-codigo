package main

import (
	"hash/fnv"
	"testing"
)

// Un mega de datos: el trabajo dentro de la función pesa más que cruzar la frontera.
var datos = func() []byte {
	b := make([]byte, 1<<20)
	for i := range b {
		b[i] = byte(i * 31)
	}
	return b
}()

var resultado uint64

func BenchmarkFnvGo(b *testing.B) {
	b.SetBytes(int64(len(datos)))
	for b.Loop() {
		h := fnv.New64a()
		h.Write(datos)
		resultado = h.Sum64()
	}
}

func BenchmarkFnvCgo(b *testing.B) {
	b.SetBytes(int64(len(datos)))
	for b.Loop() {
		resultado = fnvCgo(datos) // Rust lee la memoria de Go: sin copiar
	}
}

func BenchmarkFnvWasm(b *testing.B) {
	mod := modulo(false)
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(datos)))
	f := mod.ExportedFunction("texto_fnv")
	b.SetBytes(int64(len(datos)))
	for b.Loop() {
		mod.Memory().Write(uint32(r[0]), datos) // hay que copiar el mega a la memoria del módulo, cada vez
		res, _ := f.Call(ctx, r[0], uint64(len(datos)))
		resultado = res[0]
	}
}

func TestLosTresDanLoMismo(t *testing.T) {
	h := fnv.New64a()
	h.Write(datos)
	mod := modulo(false)
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(datos)))
	mod.Memory().Write(uint32(r[0]), datos)
	w, _ := mod.ExportedFunction("texto_fnv").Call(ctx, r[0], uint64(len(datos)))
	if h.Sum64() != fnvCgo(datos) || h.Sum64() != w[0] {
		t.Fatalf("Go %x · cgo %x · wasm %x", h.Sum64(), fnvCgo(datos), w[0])
	}
	t.Logf("los tres: %x", h.Sum64())
}
