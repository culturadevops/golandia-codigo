package main

import (
	"fmt"
	"sync"
	"sync/atomic"
)

func main() {
	var contador atomic.Int64
	var wg sync.WaitGroup
	for range 8 {
		wg.Go(func() {
			for range 100_000 {
				contador.Add(1)
			}
		})
	}
	wg.Wait()
	fmt.Println("esperaba 800000, salió", contador.Load())
}
