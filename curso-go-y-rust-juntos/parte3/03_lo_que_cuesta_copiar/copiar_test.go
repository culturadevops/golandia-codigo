package main

import (
	"fmt"
	"testing"
)

var total uint64

// ¿Desde qué tamaño compensa cruzar? El mismo FNV con 16 bytes, 1 KiB y 64 KiB, por cgo y por wasm.
func BenchmarkCruzar(b *testing.B) {
	mod := modulo(false)
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, 1<<16)
	f := mod.ExportedFunction("texto_fnv")
	for _, n := range []int{16, 1 << 10, 1 << 16} {
		datos := make([]byte, n)
		b.Run(fmt.Sprintf("cgo/%d", n), func(b *testing.B) {
			for b.Loop() {
				total += fnvCgo(datos)
			}
		})
		b.Run(fmt.Sprintf("wasm/%d", n), func(b *testing.B) {
			for b.Loop() {
				mod.Memory().Write(uint32(r[0]), datos)
				res, _ := f.Call(ctx, r[0], uint64(n))
				total += res[0]
			}
		})
	}
}
