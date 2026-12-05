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

func main() {
	ctx := context.Background()

	// 1 · Un pánico de Rust dentro de wasm: el módulo «revienta», pero Go recibe un error y sigue.
	r := wazero.NewRuntime(ctx)
	mod, _ := r.Instantiate(ctx, textoWasm)
	dividir := mod.ExportedFunction("texto_dividir")
	res, err := dividir.Call(ctx, api.EncodeI64(10), api.EncodeI64(2))
	fmt.Println("10 / 2 =", int64(res[0]), err)
	_, err = dividir.Call(ctx, api.EncodeI64(1), api.EncodeI64(0))
	fmt.Println("1 / 0 → error:", err)
	fmt.Println("el programa de Go sigue")
	r.Close(ctx)

	// 2 · Un límite de memoria: el módulo no puede pasar de 64 páginas de 64 KiB (4 MiB).
	limitado := wazero.NewRuntimeWithConfig(ctx, wazero.NewRuntimeConfig().WithMemoryLimitPages(64))
	defer limitado.Close(ctx)
	mod2, _ := limitado.Instantiate(ctx, textoWasm)
	_, err = mod2.ExportedFunction("texto_reservar").Call(ctx, 1<<20) // 1 MiB: cabe
	fmt.Println("reservar 1 MiB:", err)
	_, err = mod2.ExportedFunction("texto_reservar").Call(ctx, 16<<20) // 16 MiB: no cabe
	fmt.Println("reservar 16 MiB →", err)
}
