package main

import (
	"fmt"
	"runtime"
	"time"
)

type Recurso struct{ nombre string }

func nuevo(nombre string) *Recurso {
	r := &Recurso{nombre}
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
	runtime.GC() // le pido al recolector que pase YA
	time.Sleep(50 * time.Millisecond)
	fmt.Println("fin de main")
	runtime.KeepAlive(a)
}
