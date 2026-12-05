// Genera los logs de prueba del proyecto final: siempre los mismos (semilla fija).
//   go run . <carpeta> <archivos> <líneas por archivo>
package main

import (
	"bufio"
	"fmt"
	"math/rand/v2"
	"os"
	"path/filepath"
	"strconv"
)

func main() {
	dir := os.Args[1]
	archivos, _ := strconv.Atoi(os.Args[2])
	lineas, _ := strconv.Atoi(os.Args[3])
	rutas := []string{"/", "/api/productos", "/api/ventas", "/api/reportes", "/up"}
	base := []int{8, 25, 40, 180, 1}
	os.MkdirAll(dir, 0o755)
	for a := 1; a <= archivos; a++ {
		r := rand.New(rand.NewPCG(uint64(a), 2026))
		f, _ := os.Create(filepath.Join(dir, fmt.Sprintf("%d.log", a)))
		w := bufio.NewWriter(f)
		for i := 1; i <= lineas; i++ {
			switch {
			case i%1000 == 0:
				fmt.Fprintln(w, "linea cortada")
				continue
			case i%1500 == 0:
				fmt.Fprintf(w, "10.0.0.%d GET /up OK 1ms\n", r.IntN(250))
				continue
			}
			k := r.IntN(len(rutas))
			metodo := "GET"
			if k == 1 || k == 2 {
				if r.IntN(4) == 0 {
					metodo = "POST"
				}
			}
			estado := 200
			switch p := r.IntN(100); {
			case p < 3:
				estado = 500
			case p < 10:
				estado = 404
			case p < 15 && metodo == "POST":
				estado = 201
			}
			ms := base[k] + r.IntN(base[k]+5)
			fmt.Fprintf(w, "10.0.%d.%d %s %s %d %dms\n", r.IntN(4), r.IntN(250), metodo, rutas[k], estado, ms)
		}
		w.Flush()
		f.Close()
	}
}
