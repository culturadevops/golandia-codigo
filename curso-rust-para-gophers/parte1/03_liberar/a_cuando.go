package main

import (
	"fmt"
	"runtime"
	"time"
)

type Recurso struct{ nombre string }

func nuevo(nombre string) *Recurso {
	r := &Recurso{nombre}
	// Go 1.24+: la función corre cuando el recolector decide que r ya no se usa.
	runtime.AddCleanup(r, func(n string) { fmt.Println("libero", n) }, nombre)
	return r
}

func main() {
	a := nuevo("a")
	{
		b := nuevo("b")
		_ = b
		fmt.Println("fin del bloque interno")
	}
	time.Sleep(50 * time.Millisecond)
	fmt.Println("fin de main")
	runtime.KeepAlive(a)
}
