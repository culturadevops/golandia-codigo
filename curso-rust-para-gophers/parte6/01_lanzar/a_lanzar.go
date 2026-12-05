package main

import (
	"fmt"
	"sync"
	"time"
)

func trabajo(id int) int {
	time.Sleep(100 * time.Millisecond) // como si esperara una respuesta de red
	return id * id
}

func main() {
	inicio := time.Now()
	resultados := make([]int, 4)
	var wg sync.WaitGroup
	for i := range 4 {
		wg.Go(func() { resultados[i] = trabajo(i) }) // go trabajo(i), y wg.Done al terminar
	}
	wg.Wait()
	fmt.Println(resultados, "en", time.Since(inicio).Round(10*time.Millisecond))
}
