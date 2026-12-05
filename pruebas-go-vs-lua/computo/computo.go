// Cómputo puro de «¿Go o Lua?», FUERA del servidor: las mismas suma y trabajo que main.go del servidor de la serie,
// medidas igual que computo.lua (50 de calentamiento, 300 medidas, mediana y p99 en ms).
package main

import (
	"fmt"
	"sort"
	"strconv"
	"strings"
	"time"
)

type item struct {
	ID     int
	Nombre string
	Valor  int
}

func suma(n int) uint64 {
	var s uint64
	for i := 1; i <= n; i++ {
		s += uint64(i) * uint64(i) % 1000003
	}
	return s
}

func trabajo(n int) (string, int, int) {
	m := make(map[string]*item, n)
	for i := 0; i < n; i++ {
		it := &item{ID: i, Nombre: "item-" + strconv.Itoa(i), Valor: (i * 7919) % 1000}
		m[it.Nombre] = it
	}
	lista := make([]*item, 0, len(m))
	total := 0
	for _, it := range m {
		lista = append(lista, it)
		total += it.Valor
	}
	sort.Slice(lista, func(a, b int) bool {
		if lista[a].Valor != lista[b].Valor {
			return lista[a].Valor < lista[b].Valor
		}
		return lista[a].ID < lista[b].ID
	})
	var b strings.Builder
	b.WriteString(`{"n":` + strconv.Itoa(n) + `,"total":` + strconv.Itoa(total) + `,"primeros":[`)
	for i := 0; i < 50 && i < len(lista); i++ {
		if i > 0 {
			b.WriteByte(',')
		}
		b.WriteString(`{"id":` + strconv.Itoa(lista[i].ID) + `,"nombre":"` + lista[i].Nombre + `","valor":` + strconv.Itoa(lista[i].Valor) + `}`)
	}
	b.WriteString("]}")
	return b.String(), total, lista[1].ID
}

// fases: trabajo partido en sus cuatro fases (mapa, recorrer, ordenar, JSON), mismo código que trabajo
func fases(n int) [4]float64 {
	t0 := time.Now()
	m := make(map[string]*item, n)
	for i := 0; i < n; i++ {
		it := &item{ID: i, Nombre: "item-" + strconv.Itoa(i), Valor: (i * 7919) % 1000}
		m[it.Nombre] = it
	}
	t1 := time.Now()
	lista := make([]*item, 0, len(m))
	total := 0
	for _, it := range m {
		lista = append(lista, it)
		total += it.Valor
	}
	t2 := time.Now()
	sort.Slice(lista, func(a, b int) bool {
		if lista[a].Valor != lista[b].Valor {
			return lista[a].Valor < lista[b].Valor
		}
		return lista[a].ID < lista[b].ID
	})
	t3 := time.Now()
	var b strings.Builder
	b.WriteString(`{"n":` + strconv.Itoa(n) + `,"total":` + strconv.Itoa(total) + `,"primeros":[`)
	for i := 0; i < 50 && i < len(lista); i++ {
		if i > 0 {
			b.WriteByte(',')
		}
		b.WriteString(`{"id":` + strconv.Itoa(lista[i].ID) + `,"nombre":"` + lista[i].Nombre + `","valor":` + strconv.Itoa(lista[i].Valor) + `}`)
	}
	b.WriteString("]}")
	sumidero += uint64(b.Len())
	t4 := time.Now()
	ms := func(a, b time.Time) float64 { return float64(b.Sub(a).Nanoseconds()) / 1e6 }
	return [4]float64{ms(t0, t1), ms(t1, t2), ms(t2, t3), ms(t3, t4)}
}

var sumidero uint64

func medir(f func()) (float64, float64) {
	var t []float64
	for i := 0; i < 350; i++ {
		t0 := time.Now()
		f()
		d := time.Since(t0)
		if i >= 50 {
			t = append(t, float64(d.Nanoseconds())/1e6)
		}
	}
	sort.Float64s(t)
	return t[149], t[296]
}

func main() {
	_, total, id2 := trabajo(20000)
	fmt.Printf("Go · suma(200000) = %d · total = %d · 2.º id = %d\n", suma(200000), total, id2)
	s50, s99 := medir(func() { sumidero += suma(200000) })
	t50, t99 := medir(func() { s, _, _ := trabajo(20000); sumidero += uint64(len(s)) })
	fmt.Printf("RESULTADO|Go|%.3f|%.3f|%.3f|%.3f\n", s50, s99, t50, t99)
	var cols [4][]float64
	for i := 0; i < 350; i++ {
		f := fases(20000)
		if i >= 50 {
			for j := 0; j < 4; j++ {
				cols[j] = append(cols[j], f[j])
			}
		}
	}
	for j := 0; j < 4; j++ {
		sort.Float64s(cols[j])
	}
	fmt.Printf("FASES|Go|%.3f|%.3f|%.3f|%.3f\n", cols[0][149], cols[1][149], cols[2][149], cols[3][149])
}
