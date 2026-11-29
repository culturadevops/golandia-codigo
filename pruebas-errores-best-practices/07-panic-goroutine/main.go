// 07 · recover solo sirve en la MISMA goroutine. Uso: go run . salva | tumba
package main

import (
	"fmt"
	"os"
	"sync"
)

func trabajo(n int) int {
	var m map[string]int
	if n == 3 {
		m["x"] = 1 // panic: escribir en un mapa nil
	}
	return n * 2
}

// seguro convierte un panic de esta goroutine en un error normal.
func seguro(n int) (res int, err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("trabajo %d: panic: %v", n, r)
		}
	}()
	return trabajo(n), nil
}

func main() {
	defer func() {
		if r := recover(); r != nil {
			fmt.Println("main recuperó:", r)
		}
	}()
	var wg sync.WaitGroup
	if os.Args[1] == "tumba" {
		for i := 1; i <= 4; i++ {
			wg.Add(1)
			go func() { trabajo(i); wg.Done() }() // el recover de main NO ve este panic
		}
		wg.Wait()
		return
	}
	res := make([]string, 5)
	for i := 1; i <= 4; i++ {
		wg.Go(func() {
			r, err := seguro(i)
			if err != nil {
				res[i] = "error: " + err.Error()
				return
			}
			res[i] = fmt.Sprint("ok: ", i, " → ", r)
		})
	}
	wg.Wait()
	for _, l := range res[1:] {
		fmt.Println(l)
	}
	fmt.Println("el programa sigue vivo")
}
