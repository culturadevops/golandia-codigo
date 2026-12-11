// demos — lo mismo que las demos de Python: tamanos, cpu N R, hilos N R (gorrutinas).
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"runtime"
	"slices"
	"strconv"
	"sync"
	"time"
	"unsafe"
)

func mediana(xs []float64) float64 {
	s := slices.Clone(xs)
	slices.Sort(s)
	n := len(s)
	if n%2 == 1 {
		return s[n/2]
	}
	return (s[n/2-1] + s[n/2]) / 2
}

func heap() uint64 {
	runtime.GC()
	var m runtime.MemStats
	runtime.ReadMemStats(&m)
	return m.HeapAlloc
}

var guarda any

func tamanos() {
	fmt.Println(runtime.Version())
	var i int
	var f float64
	var b bool
	fmt.Printf("unsafe.Sizeof(int) = %d\n", unsafe.Sizeof(i))
	fmt.Printf("unsafe.Sizeof(float64) = %d\n", unsafe.Sizeof(f))
	fmt.Printf("unsafe.Sizeof(bool) = %d\n", unsafe.Sizeof(b))
	const N = 1_000_000
	h0 := heap()
	xs := make([]int, N)
	for k := range xs {
		xs[k] = k + 1000
	}
	guarda = xs
	h1 := heap()
	fmt.Printf("[]int de %d: %.1f MB (%.1f bytes por número)\n", N, float64(h1-h0)/1e6, float64(h1-h0)/N)
	guarda = nil
	h0 = heap()
	as := make([]any, N)
	for k := range as {
		as[k] = k + 1000
	}
	guarda = as
	h1 = heap()
	fmt.Printf("[]any de %d (cada int en su caja): %.1f MB (%.1f bytes por número)\n", N, float64(h1-h0)/1e6, float64(h1-h0)/N)
}

func cpu(n, r int) {
	trabajo(0, n/10)
	var ts []float64
	res := 0
	for k := 0; k < r; k++ {
		t := time.Now()
		res = trabajo(0, n)
		ts = append(ts, time.Since(t).Seconds())
	}
	m := mediana(ts)
	b, _ := json.Marshal(map[string]any{"version": runtime.Version(), "n": n, "resultado": res, "s": ts, "mediana_s": m,
		"ns_por_vuelta": m / float64(n) * 1e9, "GOMAXPROCS": runtime.GOMAXPROCS(0)})
	fmt.Println("RES " + string(b))
}

func correr(n, k int) (float64, int) {
	partes := make([]int, k)
	paso := n / k
	var wg sync.WaitGroup
	t := time.Now()
	for j := 0; j < k; j++ {
		hasta := (j + 1) * paso
		if j == k-1 {
			hasta = n
		}
		wg.Add(1)
		go func(j, desde, hasta int) {
			defer wg.Done()
			partes[j] = trabajo(desde, hasta)
		}(j, j*paso, hasta)
	}
	wg.Wait()
	s := 0
	for _, p := range partes {
		s += p
	}
	return time.Since(t).Seconds(), s
}

func hilos(n, r int) {
	correr(n, 1)
	out := map[string]any{"version": runtime.Version(), "n": n, "GOMAXPROCS": runtime.GOMAXPROCS(0)}
	for _, k := range []int{1, 2, 4} {
		var ts []float64
		res := 0
		for x := 0; x < r; x++ {
			s, v := correr(n, k)
			ts = append(ts, s)
			res = v
		}
		out[strconv.Itoa(k)] = map[string]any{"mediana_s": mediana(ts), "s": ts, "resultado": res}
	}
	b, _ := json.Marshal(out)
	fmt.Println("RES " + string(b))
}

func main() {
	a := func(i int) int { v, _ := strconv.Atoi(os.Args[i]); return v }
	switch os.Args[1] {
	case "tamanos":
		tamanos()
	case "cpu":
		cpu(a(2), a(3))
	case "hilos":
		hilos(a(2), a(3))
	case "matmul":
		matmul(a(2), a(3))
	}
}
