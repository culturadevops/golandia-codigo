package main

import (
	"fmt"
	"os"
)

type resultado struct {
	i   int
	r   *Resumen
	err error
}

func main() {
	rutas := os.Args[1:]
	ch := make(chan resultado)
	for i, ruta := range rutas { // un archivo por goroutine
		go func() {
			r, err := leerArchivo(ruta)
			ch <- resultado{i, r, err}
		}()
	}
	parciales := make([]*Resumen, len(rutas))
	for range rutas {
		res := <-ch
		if res.err != nil {
			fmt.Fprintln(os.Stderr, "error:", res.err)
			os.Exit(1)
		}
		parciales[res.i] = res.r
	}
	total := nuevoResumen()
	for _, p := range parciales { // en el orden de los argumentos
		total.Unir(p)
	}
	fmt.Printf("archivos: %d · líneas: %d · con error: %d\n", len(rutas), total.Lineas, total.Errores)
	fmt.Println("primer error:", total.PrimerError)
	for _, s := range []Seccion{PorEstado{}, MasLentas{}} {
		fmt.Println("==", s.Titulo(), "==")
		for _, f := range s.Filas(total) {
			fmt.Println(f)
		}
	}
}
