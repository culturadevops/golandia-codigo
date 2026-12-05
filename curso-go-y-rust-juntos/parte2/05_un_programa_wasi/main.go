package main

import (
	"context"
	_ "embed"
	"os"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/imports/wasi_snapshot_preview1"
)

//go:embed lib/hola.wasm
var holaWasm []byte

// Corre un programa WASI. Solo ve lo que Go le da: su salida, sus argumentos y UNA carpeta, montada en /datos.
func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx)
	defer r.Close(ctx)
	wasi_snapshot_preview1.MustInstantiate(ctx, r)
	cfg := wazero.NewModuleConfig().
		WithStdout(os.Stdout).WithStderr(os.Stderr).
		WithArgs("hola", "--saludo").
		WithFSConfig(wazero.NewFSConfig().WithReadOnlyDirMount("./datos", "/datos"))
	if _, err := r.InstantiateWithConfig(ctx, holaWasm, cfg); err != nil {
		panic(err)
	}
}
