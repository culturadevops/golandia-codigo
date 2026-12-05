package main

import (
	"context"
	_ "embed"
	"fmt"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

//go:embed lib/texto.wasm
var textoWasm []byte

// Texto lleva bytes de Go a la memoria del módulo, y los devuelve al terminar.
type Texto struct {
	mod      api.Module
	ptr, len uint64
}

func Escribir(ctx context.Context, mod api.Module, b []byte) Texto {
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(b)))
	mod.Memory().Write(uint32(r[0]), b)
	return Texto{mod, r[0], uint64(len(b))}
}

func (t Texto) Devolver(ctx context.Context) {
	t.mod.ExportedFunction("texto_devolver").Call(ctx, t.ptr, t.len)
}

// leerCString lee un texto terminado en cero de la memoria del módulo.
func leerCString(mod api.Module, ptr uint32) string {
	var b []byte
	for {
		c, ok := mod.Memory().ReadByte(ptr)
		if !ok || c == 0 {
			return string(b)
		}
		b = append(b, c)
		ptr++
	}
}

func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx)
	defer r.Close(ctx)
	mod, _ := r.Instantiate(ctx, textoWasm)

	frase := Escribir(ctx, mod, []byte("go y rust juntos, por fin"))
	n, _ := mod.ExportedFunction("texto_contar_palabras").Call(ctx, frase.ptr, frase.len)
	frase.Devolver(ctx)
	fmt.Println("palabras:", n[0])

	entrada := Escribir(ctx, mod, []byte("¡Hola, Golandia! Go y Rust, juntos\x00")) // con el cero de C al final
	s, _ := mod.ExportedFunction("texto_slug").Call(ctx, entrada.ptr)
	fmt.Println(leerCString(mod, uint32(s[0])))
	mod.ExportedFunction("texto_liberar").Call(ctx, s[0])
	entrada.Devolver(ctx)

	fmt.Println("memoria del módulo:", mod.Memory().Size()/1024, "KiB")
}
