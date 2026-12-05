package main

import "fmt"

// Seccion es una parte del informe. Cada una sabe su título y sus filas.
type Seccion interface {
	Titulo() string
	Filas(r *Resumen) []string
}

type PorEstado struct{}

func (PorEstado) Titulo() string { return "por estado" }
func (PorEstado) Filas(r *Resumen) []string {
	var out []string
	for _, p := range OrdenarPorValor(r.PorEstado) {
		out = append(out, fmt.Sprintf("%d %d", p.Clave, p.Valor))
	}
	return out
}

type MasLentas struct{}

func (MasLentas) Titulo() string { return "rutas más lentas (ms promedio)" }
func (MasLentas) Filas(r *Resumen) []string {
	prom := map[string]float64{}
	for ruta, ms := range r.MsPorRuta {
		prom[ruta] = float64(ms) / float64(r.PetPorRuta[ruta])
	}
	var out []string
	for _, p := range OrdenarPorValor(prom) {
		out = append(out, fmt.Sprintf("%s %.1f", p.Clave, p.Valor))
	}
	return out
}
