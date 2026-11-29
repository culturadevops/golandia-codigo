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
	Descuento int `json:"descuento"`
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
	if l.contarDe(clienteID) >= 3 {
		p.Descuento = total / 10
		p.Total = total - p.Descuento
	}
	l.pedidos = append(l.pedidos, p)
	return p, nil
}

func (l *Libro) contarDe(clienteID int) int {
	n := 0
	for _, p := range l.pedidos {
		if p.ClienteID == clienteID {
			n++
		}
	}
	return n
}
