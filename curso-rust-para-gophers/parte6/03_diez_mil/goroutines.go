package main

import (
	"fmt"
	"sync"
	"time"
)

func main() {
	var wg sync.WaitGroup
	for range 10_000 {
		wg.Go(func() { time.Sleep(time.Second) }) // diez mil goroutines esperando a la vez
	}
	wg.Wait()
	fmt.Println("10000 goroutines terminadas")
}
