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
	p := models.Pedido{ClienteID: clienteID, Total: total}
	if s.Pedidos.ContarDeCliente(clienteID) >= 3 {
		p.Descuento = total / 10
		p.Total = total - p.Descuento
	}
	return s.Pedidos.Guardar(p), nil
}
