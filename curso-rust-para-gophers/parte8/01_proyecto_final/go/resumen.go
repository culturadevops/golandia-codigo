package main

import (
	"bufio"
	"cmp"
	"fmt"
	"os"
	"slices"
)

// Resumen junta lo que sale de uno o varios archivos.
type Resumen struct {
	Lineas, Errores int
	PrimerError     string
	PorEstado       map[int]int
	MsPorRuta       map[string]int
	PetPorRuta      map[string]int
}

func nuevoResumen() *Resumen {
	return &Resumen{PorEstado: map[int]int{}, MsPorRuta: map[string]int{}, PetPorRuta: map[string]int{}}
}

func leerArchivo(ruta string) (*Resumen, error) {
	f, err := os.Open(ruta)
	if err != nil {
		return nil, fmt.Errorf("leyendo %s: %w", ruta, err)
	}
	defer f.Close()
	r := nuevoResumen()
	sc := bufio.NewScanner(f)
	for num := 1; sc.Scan(); num++ {
		r.Lineas++
		l, err := Parsear(num, sc.Text())
		if err != nil {
			if r.Errores == 0 {
				r.PrimerError = ruta + ": " + err.Error()
			}
			r.Errores++
			continue
		}
		r.PorEstado[l.Estado]++
		r.MsPorRuta[l.Ruta] += l.Ms
		r.PetPorRuta[l.Ruta]++
	}
	return r, sc.Err()
}

func (r *Resumen) Unir(o *Resumen) {
	if r.PrimerError == "" {
		r.PrimerError = o.PrimerError
	}
	r.Lineas += o.Lineas
	r.Errores += o.Errores
	for k, v := range o.PorEstado {
		r.PorEstado[k] += v
	}
	for k, v := range o.MsPorRuta {
		r.MsPorRuta[k] += v
		r.PetPorRuta[k] += o.PetPorRuta[k]
	}
}

// Par y OrdenarPorValor: genéricos. Mayor valor primero; si empatan, por clave.
type Par[K cmp.Ordered, V cmp.Ordered] struct {
	Clave K
	Valor V
}

func OrdenarPorValor[K cmp.Ordered, V cmp.Ordered](m map[K]V) []Par[K, V] {
	pares := make([]Par[K, V], 0, len(m))
	for k, v := range m {
		pares = append(pares, Par[K, V]{k, v})
	}
	slices.SortFunc(pares, func(a, b Par[K, V]) int {
		return cmp.Or(cmp.Compare(b.Valor, a.Valor), cmp.Compare(a.Clave, b.Clave))
	})
	return pares
}
