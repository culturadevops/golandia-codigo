package main

import (
	"fmt"
	"sync"
)

func main() {
	ch := make(chan int, 16)
	var wg sync.WaitGroup
	for p := range 4 { // cuatro productores
		wg.Go(func() {
			for i := 1; i <= 25; i++ {
				ch <- p*25 + i
			}
		})
	}
	go func() { wg.Wait(); close(ch) }() // cuando terminan todos, cierro el canal

	suma, n := 0, 0
	for x := range ch { // el range termina cuando el canal se cierra
		suma += x
		n++
	}
	fmt.Println("recibí", n, "números, suma", suma)
}
