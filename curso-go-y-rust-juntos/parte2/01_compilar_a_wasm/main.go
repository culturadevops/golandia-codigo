package main

import (
	"context"
	_ "embed"
	"fmt"
	"sort"

	"github.com/tetratelabs/wazero"
)

//go:embed lib/texto.wasm
var textoWasm []byte

// Lista lo que el módulo exporta y lo que importa: lo que le pide al mundo de fuera.
func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx)
	defer r.Close(ctx)
	compilado, err := r.CompileModule(ctx, textoWasm)
	if err != nil {
		panic(err)
	}
	var nombres []string
	for nombre, f := range compilado.ExportedFunctions() {
		nombres = append(nombres, fmt.Sprintf("%s%v -> %v", nombre, f.ParamTypes(), f.ResultTypes()))
	}
	sort.Strings(nombres)
	fmt.Println("exporta", len(nombres), "funciones:")
	for _, n := range nombres {
		fmt.Println(" ", n)
	}
	fmt.Println("importa", len(compilado.ImportedFunctions()), "funciones")
}
