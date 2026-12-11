package main

import (
	"encoding/json"
	"fmt"
	"runtime"
	"time"
)

// matmul N R — lo mismo que py/matmul.py: tres bucles i-k-j, float64, escrito a mano (sin biblioteca), un núcleo.
func matmul(n, r int) {
	a := make([][]float64, n)
	b := make([][]float64, n)
	for i := range n {
		a[i], b[i] = make([]float64, n), make([]float64, n)
		for j := range n {
			a[i][j] = float64((i * j) % 7)
			b[i][j] = float64((i + j) % 5)
		}
	}
	f := func() float64 {
		c := make([][]float64, n)
		for i := range n {
			c[i] = make([]float64, n)
			ai, ci := a[i], c[i]
			for k := range n {
				x, bk := ai[k], b[k]
				for j := range n {
					ci[j] += x * bk[j]
				}
			}
		}
		s := 0.0
		for i := range n {
			for j := range n {
				s += c[i][j]
			}
		}
		return s
	}
	f()
	var ts []float64
	var suma float64
	for range r {
		t := time.Now()
		suma = f()
		ts = append(ts, time.Since(t).Seconds())
	}
	bs, _ := json.Marshal(map[string]any{"version": runtime.Version(), "modo": "go", "n": n, "suma": suma, "s": ts,
		"mediana_s": mediana(ts)})
	fmt.Println("RES " + string(bs))
}
