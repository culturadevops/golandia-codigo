package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"fmt"
	"os"
	"strings"
	"sync"
	"time"
)

func hilos() string {
	datos, _ := os.ReadFile("/proc/self/status")
	for _, l := range strings.Split(string(datos), "\n") {
		if strings.HasPrefix(l, "Threads:") {
			return strings.TrimSpace(strings.TrimPrefix(l, "Threads:"))
		}
	}
	return "?"
}

// 200 goroutines esperan 300 ms cada una: primero con time.Sleep, después dentro de una llamada de cgo.
func main() {
	fmt.Println("hilos al empezar:", hilos())
	for _, modo := range []string{"time.Sleep", "cgo"} {
		var wg sync.WaitGroup
		inicio := time.Now()
		for range 200 {
			wg.Go(func() {
				if modo == "cgo" {
					C.texto_dormir(300) // la goroutine se queda con su hilo mientras C no vuelve
				} else {
					time.Sleep(300 * time.Millisecond) // la goroutine se aparca y el hilo queda libre
				}
			})
		}
		time.Sleep(150 * time.Millisecond)
		fmt.Printf("%-10s hilos a mitad: %s\n", modo, hilos())
		wg.Wait()
		fmt.Printf("%-10s terminó en %v\n", modo, time.Since(inicio).Round(10*time.Millisecond))
	}
	fmt.Println("hilos al final:", hilos())
}
