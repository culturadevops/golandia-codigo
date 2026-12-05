// carga — golandia, «Laravel Go». Golpea una URL n veces con c peticiones a la vez (keep-alive) y lee la respuesta entera.
// Imprime «RES {json}»: ops/s, p50/p99 en µs, bytes por respuesta (cuerpo), Content-Type y errores.
//
//	carga -url http://gl-ser-lg-srv:8000/api/tareas/{id} -ids 10000 -n 50000 -c 32
//
// Con -ids N, «{id}» en la URL se cambia en cada petición por 1 + (número de petición mod N).
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net/http"
	"slices"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

func main() {
	url := flag.String("url", "", "URL")
	n := flag.Int("n", 20000, "peticiones")
	c := flag.Int("c", 16, "a la vez")
	ids := flag.Int("ids", 0, "cambiar {id} por 1 + (i mod ids)")
	flag.Parse()
	tr := &http.Transport{MaxIdleConnsPerHost: *c, DisableCompression: true}
	cl := &http.Client{Transport: tr, Timeout: 30 * time.Second}
	var sig, errores, bytes atomic.Int64
	var tipo atomic.Value
	lats := make([][]time.Duration, *c)
	var wg sync.WaitGroup
	t0 := time.Now()
	for w := 0; w < *c; w++ {
		wg.Add(1)
		go func(w int) {
			defer wg.Done()
			for {
				i := sig.Add(1)
				if i > int64(*n) {
					break
				}
				u := *url
				if *ids > 0 {
					u = strings.Replace(u, "{id}", strconv.FormatInt(1+i%int64(*ids), 10), 1)
				}
				t := time.Now()
				r, err := cl.Get(u)
				if err != nil {
					errores.Add(1)
					continue
				}
				b, err := io.ReadAll(r.Body)
				r.Body.Close()
				if err != nil || r.StatusCode != 200 {
					errores.Add(1)
					continue
				}
				lats[w] = append(lats[w], time.Since(t))
				bytes.Add(int64(len(b)))
				tipo.CompareAndSwap(nil, r.Header.Get("Content-Type"))
			}
		}(w)
	}
	wg.Wait()
	s := time.Since(t0).Seconds()
	var todas []time.Duration
	for _, l := range lats {
		todas = append(todas, l...)
	}
	slices.Sort(todas)
	ok := len(todas)
	p := func(q float64) int64 {
		if ok == 0 {
			return 0
		}
		return todas[int(float64(ok-1)*q)].Microseconds()
	}
	res := map[string]any{"ops": ok, "s": s, "ops_s": float64(ok) / s, "p50_us": p(0.5), "p99_us": p(0.99),
		"bytes_resp": float64(bytes.Load()) / float64(max(ok, 1)), "tipo": fmt.Sprint(tipo.Load()), "errores": errores.Load()}
	b, _ := json.Marshal(res)
	fmt.Println("RES " + string(b))
}
