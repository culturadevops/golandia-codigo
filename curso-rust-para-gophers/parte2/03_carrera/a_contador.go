package main

import (
	"fmt"
	"sync"
)

func main() {
	contador := 0
	var wg sync.WaitGroup
	for range 8 {
		wg.Go(func() {
			for range 100_000 {
				contador++ // ocho goroutines escriben a la vez
			}
		})
	}
	wg.Wait()
	fmt.Println("esperaba 800000, salió", contador)
}
