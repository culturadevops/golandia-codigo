package services

import (
	"testing"

	"tienda/repositories"
)

func TestPedidoDeClienteQueNoExiste(t *testing.T) {
	s := &PedidosService{Pedidos: repositories.NewPedidosRepo(), Clientes: repositories.NewClientesRepo()}
	if _, err := s.Crear(99, 100); err != ErrClienteNoExiste {
		t.Fatalf("err = %v", err)
	}
}
