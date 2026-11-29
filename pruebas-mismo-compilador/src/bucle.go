// bucle.go — el mismo bucle de bucle.c, en Go: 10.000 enteros, 200.000 veces.
package main

import (
	"fmt"
	"time"
)

const N = 10000
const VUELTAS = 200000

//go:noinline
func suma(v []int32) int64 {
	var total int64
	for _, x := range v {
		total += int64(x)
	}
	return total
}

func main() {
	v := make([]int32, N)
	for i := range v {
		v[i] = int32(i % 7)
	}
	a := time.Now()
	var acumulado int64
	for r := 0; r < VUELTAS; r++ {
		v[r%N]++
		acumulado += suma(v)
	}
	ms := time.Since(a).Milliseconds()
	fmt.Printf("resultado %d  tiempo %d ms\n", acumulado, ms)
}
