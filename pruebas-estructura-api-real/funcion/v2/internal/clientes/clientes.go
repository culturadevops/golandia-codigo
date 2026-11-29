// Package clientes da de alta clientes y responde si existen.
package clientes

import (
	"errors"
	"sync"
)

var ErrNombreVacio = errors.New("el nombre no puede estar vacío")

type Cliente struct {
	ID     int    `json:"id"`
	Nombre string `json:"nombre"`
}

type Registro struct {
	mu       sync.Mutex
	clientes map[int]Cliente
}

func NuevoRegistro() *Registro {
	return &Registro{clientes: map[int]Cliente{}}
}

func (r *Registro) crear(nombre string) (Cliente, error) {
	if nombre == "" {
		return Cliente{}, ErrNombreVacio
	}
	r.mu.Lock()
	defer r.mu.Unlock()
	c := Cliente{ID: len(r.clientes) + 1, Nombre: nombre}
	r.clientes[c.ID] = c
	return c, nil
}

// Existe lo usan otros paquetes (pedidos) a través de una interfaz suya.
func (r *Registro) Existe(id int) bool {
	r.mu.Lock()
	defer r.mu.Unlock()
	_, ok := r.clientes[id]
	return ok
}
