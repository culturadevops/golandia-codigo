package services

import (
	"errors"

	"tienda/models"
	"tienda/repositories"
)

var ErrClienteNoExiste = errors.New("el cliente no existe")

type PedidosService struct {
	Pedidos  *repositories.PedidosRepo
	Clientes *repositories.ClientesRepo
}

func (s *PedidosService) Crear(clienteID, total int) (models.Pedido, error) {
	if _, ok := s.Clientes.Buscar(clienteID); !ok {
		return models.Pedido{}, ErrClienteNoExiste
	}
	return s.Pedidos.Guardar(models.Pedido{ClienteID: clienteID, Total: total}), nil
}
