// Package pedidos registra pedidos de clientes que existen.
package pedidos

import (
	"errors"
	"sync"
)

var ErrClienteNoExiste = errors.New("el cliente no existe")

// clientes es lo único que pedidos necesita saber de los clientes. La define quien la usa.
type clientes interface {
	Existe(id int) bool
}

type Pedido struct {
	ID        int `json:"id"`
	ClienteID int `json:"cliente_id"`
	Total     int `json:"total"`
}

type Libro struct {
	mu       sync.Mutex
	pedidos  []Pedido
	clientes clientes
}

func NuevoLibro(c clientes) *Libro {
	return &Libro{clientes: c}
}

func (l *Libro) crear(clienteID, total int) (Pedido, error) {
	if !l.clientes.Existe(clienteID) {
		return Pedido{}, ErrClienteNoExiste
	}
	l.mu.Lock()
	defer l.mu.Unlock()
	p := Pedido{ID: len(l.pedidos) + 1, ClienteID: clienteID, Total: total}
	l.pedidos = append(l.pedidos, p)
	return p, nil
}
