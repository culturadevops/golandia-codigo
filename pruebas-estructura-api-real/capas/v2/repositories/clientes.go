package repositories

import (
	"sync"

	"tienda/models"
)

type ClientesRepo struct {
	mu       sync.Mutex
	clientes map[int]models.Cliente
}

func NewClientesRepo() *ClientesRepo {
	return &ClientesRepo{clientes: map[int]models.Cliente{}}
}

func (r *ClientesRepo) Guardar(c models.Cliente) models.Cliente {
	r.mu.Lock()
	defer r.mu.Unlock()
	c.ID = len(r.clientes) + 1
	r.clientes[c.ID] = c
	return c
}

func (r *ClientesRepo) Buscar(id int) (models.Cliente, bool) {
	r.mu.Lock()
	defer r.mu.Unlock()
	c, ok := r.clientes[id]
	return c, ok
}
