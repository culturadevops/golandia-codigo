package pedidos

import "testing"

type clientesFalsos map[int]bool

func (c clientesFalsos) Existe(id int) bool { return c[id] }

func TestPedidoDeClienteQueNoExiste(t *testing.T) {
	l := NuevoLibro(clientesFalsos{})
	if _, err := l.crear(99, 100); err != ErrClienteNoExiste {
		t.Fatalf("err = %v", err)
	}
}

func TestDescuentoAlCuartoPedido(t *testing.T) {
	l := NuevoLibro(clientesFalsos{1: true})
	for i := 0; i < 3; i++ {
		l.crear(1, 1000)
	}
	p, _ := l.crear(1, 1000)
	if p.Total != 900 || p.Descuento != 100 {
		t.Fatalf("cuarto pedido = %+v", p)
	}
}
