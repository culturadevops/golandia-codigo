package repositories

import (
	"sync"

	"tienda/models"
)

type PedidosRepo struct {
	mu      sync.Mutex
	pedidos []models.Pedido
}

func NewPedidosRepo() *PedidosRepo {
	return &PedidosRepo{}
}

func (r *PedidosRepo) Guardar(p models.Pedido) models.Pedido {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = len(r.pedidos) + 1
	r.pedidos = append(r.pedidos, p)
	return p
}

func (r *PedidosRepo) ContarDeCliente(clienteID int) int {
	r.mu.Lock()
	defer r.mu.Unlock()
	n := 0
	for _, p := range r.pedidos {
		if p.ClienteID == clienteID {
			n++
		}
	}
	return n
}
