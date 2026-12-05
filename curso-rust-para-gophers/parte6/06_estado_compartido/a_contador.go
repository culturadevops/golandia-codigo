package main

import (
	"fmt"
	"sync"
)

type Visitas struct {
	mu     sync.Mutex
	porRuta map[string]int
}

func (v *Visitas) Sumar(ruta string) {
	v.mu.Lock()
	defer v.mu.Unlock()
	v.porRuta[ruta]++
}

func main() {
	v := &Visitas{porRuta: map[string]int{}}
	var wg sync.WaitGroup
	for i := range 1000 {
		wg.Go(func() {
			if i%2 == 0 {
				v.Sumar("/")
			} else {
				v.Sumar("/api")
			}
		})
	}
	wg.Wait()
	fmt.Println(v.porRuta)
}
