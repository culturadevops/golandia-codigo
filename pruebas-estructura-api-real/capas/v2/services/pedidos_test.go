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

func TestDescuentoAlCuartoPedido(t *testing.T) {
	clientes := repositories.NewClientesRepo()
	c := (&ClientesService{Repo: clientes}).Crear
	cli, _ := c("Ana")
	s := &PedidosService{Pedidos: repositories.NewPedidosRepo(), Clientes: clientes}
	for i := 0; i < 3; i++ {
		s.Crear(cli.ID, 1000)
	}
	p, _ := s.Crear(cli.ID, 1000)
	if p.Total != 900 || p.Descuento != 100 {
		t.Fatalf("cuarto pedido = %+v", p)
	}
}
