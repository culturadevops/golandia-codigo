package main

import (
	"fmt"
	"runtime"
	"sync"
	"time"
)

func main() {
	runtime.GOMAXPROCS(1) // un solo hilo para ejecutar goroutines
	inicio := time.Now()
	var wg sync.WaitGroup
	for range 3 {
		wg.Go(func() { time.Sleep(time.Second) }) // time.Sleep no bloquea el hilo: aparca la goroutine
	}
	wg.Wait()
	fmt.Println("3 esperas de 1 s en", time.Since(inicio).Round(100*time.Millisecond))
}
