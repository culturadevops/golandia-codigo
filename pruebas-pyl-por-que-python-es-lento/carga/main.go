// carga — golandia 1091 (copia del de golandia 1090 y 1087). El cliente de carga de los bancos de Laravel (1022/1025) con POST:
// golpea una URL n veces con c peticiones a la vez (keep-alive), lee la respuesta entera y cuenta como error todo lo que
// no tenga el código esperado. Imprime «RES {json}»: ops/s, p50/p99 en µs, bytes por respuesta, errores y el primer error.
//
//	carga -url http://gl-lgr-go:8000/api/productos/{id} -ids 10000 -n 50000 -c 32
//	carga -url http://gl-lgr-go:8000/api/productos -metodo POST -estado 201 \
//	      -cuerpo '{"nombre":"Producto {n}","sku":"B-{n}","stock":10,"precio":"24.00"}' -base 1000000 -n 20000 -c 32
//
// «{id}» (en la URL o el cuerpo) = 1 + (número de petición mod ids); «{n}» = base + número de petición (único).
package main

import (
	"bytes"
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
	metodo := flag.String("metodo", "GET", "GET o POST")
	cuerpo := flag.String("cuerpo", "", "cuerpo JSON (POST), con {n} y {id}")
	base := flag.Int64("base", 0, "{n} = base + i")
	estado := flag.Int("estado", 200, "código HTTP esperado")
	flag.Parse()
	tr := &http.Transport{MaxIdleConnsPerHost: *c, DisableCompression: true}
	cl := &http.Client{Transport: tr, Timeout: 30 * time.Second}
	var sig, errores, nbytes atomic.Int64
	var primerError atomic.Value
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
				rep := func(s string) string {
					if *ids > 0 {
						s = strings.ReplaceAll(s, "{id}", strconv.FormatInt(1+i%int64(*ids), 10))
					}
					return strings.ReplaceAll(s, "{n}", strconv.FormatInt(*base+i, 10))
				}
				var body io.Reader
				if *cuerpo != "" {
					body = bytes.NewBufferString(rep(*cuerpo))
				}
				req, _ := http.NewRequest(*metodo, rep(*url), body)
				if body != nil {
					req.Header.Set("Content-Type", "application/json")
				}
				req.Header.Set("Accept", "application/json")
				t := time.Now()
				r, err := cl.Do(req)
				if err != nil {
					errores.Add(1)
					primerError.CompareAndSwap(nil, err.Error())
					continue
				}
				b, err := io.ReadAll(r.Body)
				r.Body.Close()
				if err != nil || r.StatusCode != *estado {
					errores.Add(1)
					primerError.CompareAndSwap(nil, fmt.Sprintf("%d %s", r.StatusCode, string(b[:min(len(b), 200)])))
					continue
				}
				lats[w] = append(lats[w], time.Since(t))
				nbytes.Add(int64(len(b)))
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
		"bytes_resp": float64(nbytes.Load()) / float64(max(ok, 1)), "errores": errores.Load(),
		"primer_error": fmt.Sprint(primerError.Load())}
	b, _ := json.Marshal(res)
	fmt.Println("RES " + string(b))
}
