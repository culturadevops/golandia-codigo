// ordenar.go — los mismos 5 millones de enteros, ordenados con slices.Sort.
package main

import (
	"fmt"
	"slices"
	"time"
)

const N = 5000000

func main() {
	v := make([]int32, N)
	var s uint32 = 12345
	for i := range v {
		s = s*1103515245 + 12345
		v[i] = int32(s >> 1)
	}
	a := time.Now()
	slices.Sort(v)
	ms := float64(time.Since(a).Microseconds()) / 1000
	fmt.Printf("Go slices.Sort  v[0]=%d v[mitad]=%d v[fin]=%d  tiempo %.0f ms\n", v[0], v[N/2], v[N-1], ms)
}
