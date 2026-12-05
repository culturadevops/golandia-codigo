package main

import (
	"context"
	_ "embed"
	"fmt"
	"hash/fnv"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

//go:embed lib/texto.wasm
var textoWasm []byte // el módulo va DENTRO del binario de Go

func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx) // wazero: un runtime de WebAssembly escrito en Go puro, sin cgo
	defer r.Close(ctx)
	mod, err := r.Instantiate(ctx, textoWasm)
	if err != nil {
		panic(err)
	}

	// Los argumentos y los resultados viajan como uint64; api.EncodeI64 y api.DecodeI64... convierten.
	res, err := mod.ExportedFunction("texto_sumar").Call(ctx, api.EncodeI64(40), api.EncodeI64(2))
	if err != nil {
		panic(err)
	}
	fmt.Println("texto_sumar(40, 2) =", int64(res[0]))

	// Para pasar bytes, se copian a la memoria del módulo: Rust no puede leer la memoria de Go.
	datos := []byte("https://go.dev")
	ptr, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(datos)))
	mod.Memory().Write(uint32(ptr[0]), datos)
	h, _ := mod.ExportedFunction("texto_fnv").Call(ctx, ptr[0], uint64(len(datos)))
	mod.ExportedFunction("texto_devolver").Call(ctx, ptr[0], uint64(len(datos)))
	g := fnv.New64a()
	g.Write(datos)
	fmt.Printf("FNV-1a en Rust (wasm): %x\n", h[0])
	fmt.Printf("FNV-1a en Go:          %x\n", g.Sum64())
}
